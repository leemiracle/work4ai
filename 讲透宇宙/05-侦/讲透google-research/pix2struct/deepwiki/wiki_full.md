# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pix2struct/preprocessing/convert_refexp.py](pix2struct/preprocessing/convert_refexp.py)
- [setup.py](setup.py)

</details>



This page provides instructions for installing and setting up the Pix2Struct environment. Pix2Struct is a framework for screenshot parsing and visual language understanding that requires specific dependencies and environment configurations to run properly. For information about data processing after installation, see [Data Processing Pipeline](#3).

## System Requirements

Before installing Pix2Struct, ensure your system meets the following requirements:

- Python 3.9 (recommended)
- Java Runtime Environment (for Apache Beam)
- Sufficient disk space for datasets and model checkpoints
- Optional: Access to Google Cloud Platform (GCP) for distributed data processing and TPU training

```mermaid
flowchart TD
    A["System Requirements"] --> B["Python 3.9"]
    A --> C["Java Runtime Environment"]
    A --> D["Storage Space"]
    A --> E["GCP Account (Optional)"]
    E --> F["GCS Bucket"]
    E --> G["Dataflow API"]
    E --> H["TPU Resources"]
```

Sources: [README.md:24-26]()

## Basic Installation

The installation process uses conda for environment management and pip for package installation.

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Create Conda Environment"]
    B --> C["Activate Environment"]
    C --> D["Install Dependencies"]
    D --> E["Verify Installation"]
```

### Step 1: Clone the Repository

```bash
git clone https://github.com/google-research/pix2struct.git
cd pix2struct
```

### Step 2: Set Up Conda Environment

If you don't have conda installed, [download and install it first](https://conda.io/projects/conda/en/latest/user-guide/install/index.html).

```bash
conda create -n pix2struct python=3.9
conda activate pix2struct
```

### Step 3: Install Dependencies

Install the Pix2Struct package and its dependencies:

```bash
pip install -e ."[dev]" -f https://storage.googleapis.com/jax-releases/libtpu_releases.html
```

This command installs Pix2Struct in development mode with all required dependencies specified in the `[dev]` extras section.

### Step 4: Install Java (if not already installed)

Apache Beam requires Java:

```bash
sudo apt install default-jre
```

### Step 5: Verify Installation

Run the tests to ensure everything was installed correctly:

```bash
pytest
```

Sources: [README.md:12-26](), [setup.py:18-35]()

## Dependency Structure

Pix2Struct has several key dependencies that are automatically installed:

| Dependency | Purpose | Source |
|------------|---------|--------|
| `t5x` | Provides the training and evaluation framework | GitHub (google-research/t5x) |
| `flaxformer` | Implements transformer models in Flax/JAX | GitHub (google/flaxformer) |
| `gin-config` | Handles configuration | PyPI |
| `apache-beam[gcp]` | Supports data processing pipelines | PyPI |
| `pycocoevalcap` | Evaluation metrics for image captioning | PyPI |
| `jinja2` & `tornado` | Web demo interface | PyPI |

```mermaid
graph TD
    subgraph "Pix2Struct Package Dependencies"
        Pix2Struct --> T5X["t5x (Training Framework)"]
        Pix2Struct --> Flaxformer["flaxformer (Model Implementation)"]
        Pix2Struct --> Gin["gin-config (Configuration)"]
        Pix2Struct --> Beam["apache-beam (Data Processing)"]
        Pix2Struct --> PyCOCO["pycocoevalcap (Evaluation)"]
        Pix2Struct --> WebDeps["jinja2 & tornado (Demo)"]
    end
    
    T5X --> JAX["JAX/Flax"]
    Flaxformer --> JAX
    Beam --> Java["Java Runtime"]
```

Sources: [setup.py:24-33](), [pix2struct/preprocessing/convert_refexp.py:18-29]()

## Setting Up Cloud Storage

Pix2Struct uses Google Cloud Storage (GCS) for data and model storage. Set up your environment variable to point to your GCS bucket:

```bash
export PIX2STRUCT_DIR="gs://<your_bucket>/<path_to_pix2struct_dir>"
```

This environment variable is used by the data processing scripts and training code to locate and store data.

Sources: [README.md:28-37]()

## Setting Up Google Cloud Platform (Optional)

For distributed data processing with Apache Beam and Dataflow, you'll need to set up GCP credentials and environment variables:

```bash
export GCP_PROJECT=<your_project_id>
export GCP_REGION=<your_region>
```

These variables are used by the data preprocessing scripts to submit jobs to Dataflow.

Sources: [README.md:41-55]()

## Setting Up TPU for Training (Optional)

For training on TPU VM, follow these steps:

```mermaid
flowchart TD
    A["Create TPU VM"] --> B["SSH into TPU VM"]
    B --> C["Install Pix2Struct"]
    C --> D["Run Training"]
    D --> E["Delete TPU VM\nwhen finished"]
```

### Create a TPU VM:

```bash
TPU_TYPE=v3-8
TPU_NAME=pix2struct-$TPU_TYPE
TPU_ZONE=europe-west4-a
gcloud compute tpus tpu-vm create $TPU_NAME \
  --zone=$TPU_ZONE \
  --accelerator-type=$TPU_TYPE \
  --version=tpu-vm-base
```

### Connect to the TPU VM:

```bash
gcloud compute tpus tpu-vm ssh $TPU_NAME --zone=$TPU_ZONE
```

### After connection, follow the basic installation steps mentioned above.

### Clean up when finished:

```bash
gcloud compute tpus tpu-vm delete $TPU_NAME --zone=$TPU_ZONE
```

Sources: [README.md:307-323](), [README.md:442-446]()

## Running on CPU (For Testing)

For testing and demos on CPU instead of TPU/GPU, set the JAX_PLATFORMS environment variable:

```bash
export JAX_PLATFORMS=cpu
```

This allows you to run inference without specialized hardware.

Sources: [README.md:390-393]()

## Troubleshooting

If you encounter issues during installation:

1. **Dependency Conflicts**: Ensure you're using Python 3.9 as recommended
2. **JAX Installation Issues**: JAX installation can be complex; follow the [official JAX installation guide](https://github.com/google/jax#installation) if needed
3. **GCP Authentication**: Verify your GCP authentication is set up correctly with `gcloud auth login`
4. **TPU Connectivity**: If TPU connection fails, check your GCP permissions and quotas

## Next Steps

After successful installation, you can:

1. Preprocess datasets as described in [Data Processing Pipeline](#3)
2. Train models using the T5X framework as described in [Training and Evaluation](#6)
3. Run inference using the command-line tool or web demo as described in [Inference System](#5)

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pix2struct/configs/models/pix2struct.gin](pix2struct/configs/models/pix2struct.gin)
- [pix2struct/configs/sizes/tiny.gin](pix2struct/configs/sizes/tiny.gin)
- [pix2struct/models.py](pix2struct/models.py)
- [pix2struct/models_test.py](pix2struct/models_test.py)

</details>



This page documents the architecture of the Pix2Struct model, focusing on its encoder-decoder structure and how it processes images to generate text. For information on data preprocessing before the model ingests it, see [Data Processing Pipeline](#3).

## Overview

Pix2Struct implements an image-to-text model architecture based on an encoder-decoder design. The model takes screenshot images as input and generates structured text outputs, enabling tasks like chart question answering, UI captioning, and visual language understanding.

```mermaid
graph TD
    subgraph "Pix2Struct Architecture"
        Input["Input Image"] --> PatchEmbed["PatchEmbed"]
        PatchEmbed --> ImageEncoder["ImageEncoder"]
        ImageEncoder --> Latent["Latent Representation"]
        Latent --> TextDecoder["Text Decoder"]
        TextDecoder --> Output["Text Output"]
    end
```

Sources: [pix2struct/models.py:49-52](), [pix2struct/models.py:55-82](), [pix2struct/models.py:85-107]()

## Core Components

The Pix2Struct model consists of three main components:

1. **Patch Embedding** - Converts image pixels into embedded representations
2. **Image Encoder** - Processes embedded patches to create a latent representation
3. **Text Decoder** - Converts the encoder's output into text

### Feature Conversion

Before processing, the model uses a specialized feature converter to handle the image-to-text pipeline:

```mermaid
graph LR
    subgraph "ImageToTextFeatureConverter"
        TaskFeatures["Task Features
        - inputs: float32 tensor
        - targets: int32 tensor"] --> ModelFeatures["Model Features
        - encoder_input_tokens: float32 tensor
        - decoder_target_tokens: int32 tensor
        - decoder_input_tokens: int32 tensor
        - decoder_loss_weights: int32 tensor"]
    end
```

Sources: [pix2struct/models.py:30-46]()

The `ImageToTextFeatureConverter` class handles the conversion between task features (model inputs/outputs) and the internal tensor representations required by the model components.

## Patch Embedding

The first step in processing an image is patch embedding, which occurs in the `PatchEmbed` class:

```mermaid
graph TD
    subgraph "PatchEmbed"
        Input["Image Input
        [batch, height*width, channels]"] --> Split["Split Input Channels"]
        Split --> |"First num_extra_embedders channels"| PositionalEmbeddings["Positional Embeddings
        (row/column information)"]
        Split --> |"Remaining channels"| PatchProjection["Patch Projection
        (Dense projection of pixels)"]
        PositionalEmbeddings --> Sum["Sum"]
        PatchProjection --> Sum
        Sum --> EmbeddedPatches["Embedded Patches
        [batch, height*width, embed_dim]"]
    end
```

Sources: [pix2struct/models.py:110-135]()

Key aspects of the patch embedding:

- Takes image pixels and extracts both the pixel information and positional information
- First `num_extra_embedders` (typically 2) channels contain metadata like row/column positions
- The remaining channels contain the actual pixel values
- The position information is embedded using `PositionEmbed`
- The pixel information is projected using a `DenseGeneral` layer
- The resulting embeddings are summed to form the final patch representation

## Image Encoder

The `ImageEncoder` processes the embedded patches:

```mermaid
graph TD
    subgraph "ImageEncoder"
        PatchEmbeddings["Patch Embeddings"] --> InputDropout["Input Dropout"]
        InputDropout --> EncoderLayers["Encoder Layers (Transformer)"]
        EncoderLayers --> OutputDropout["Output Dropout"]
        OutputDropout --> EncoderOutput["Encoder Output"]
    end
```

Sources: [pix2struct/models.py:55-82]()

The encoder uses a standard Transformer architecture with:
- Self-attention to capture relationships between patches
- Feed-forward networks to process features
- Dropout for regularization
- Layer normalization for stability

In the configuration, the number of encoder layers is controlled by `NUM_ENCODER_LAYERS`.

## Text Decoder

The text decoder portion of the model follows a standard Transformer decoder architecture:

```mermaid
graph TD
    subgraph "Text Decoder"
        DecoderInput["Decoder Input Tokens"] --> TokenEmbedder["Token Embedder"]
        TokenEmbedder --> DecoderLayers["Decoder Layers (Transformer)"]
        EncoderOutput["Encoder Output"] --> DecoderLayers
        DecoderLayers --> OutputProjection["Output Projection"]
        OutputProjection --> VocabularyLogits["Vocabulary Logits"]
    end
```

Sources: [pix2struct/models.py:85-107]()

The decoder:
- Takes tokenized text as input
- Uses cross-attention to attend to the encoder's representation
- Generates output tokens autoregressively
- Projects the final representation to vocabulary logits

## Full Architecture Pipeline

The complete image-to-text pipeline combines these components:

```mermaid
graph TD
    Input["Input Image"] --> |"Flattened to sequence of patches"| PatchEmbed["PatchEmbed"]
    PatchEmbed --> ImageEncoder["ImageEncoder"]
    
    subgraph "ImageEncoderTextDecoder"
        ImageEncoder --> EncoderOutput["Encoder Output"]
        EncoderOutput --> CrossAttention["Cross-Attention"]
        DecoderInput["Decoder Input Tokens"] --> TokenEmbeddings["Token Embeddings"]
        TokenEmbeddings --> SelfAttention["Self-Attention"]
        SelfAttention --> CrossAttention
        CrossAttention --> FFN["Feed-Forward Networks"]
        FFN --> DecoderOutput["Decoder Output"]
    end
    
    DecoderOutput --> LogitProjection["Logit Projection"]
    LogitProjection --> TextOutput["Text Output"]
```

Sources: [pix2struct/models.py:85-107](), [pix2struct/configs/models/pix2struct.gin:59-65]()

## Model Configuration

The model architecture is highly configurable through Gin configuration files:

```mermaid
graph LR
    subgraph "Configuration Files"
        ModelConfig["models/pix2struct.gin
        - Architecture definition
        - Component factories"]
        SizeConfig["sizes/*.gin
        - Model dimensions
        - Layer counts"]
    end
    
    ModelConfig --> ModelArchitecture["Model Architecture"]
    SizeConfig --> ModelArchitecture
```

Sources: [pix2struct/configs/models/pix2struct.gin:1-66](), [pix2struct/configs/sizes/tiny.gin:1-7]()

Key configuration parameters include:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `NUM_ENCODER_LAYERS` | Number of transformer layers in encoder | 2 (tiny) |
| `NUM_DECODER_LAYERS` | Number of transformer layers in decoder | 2 (tiny) |
| `NUM_HEADS` | Number of attention heads | 2 (tiny) |
| `HEAD_DIM` | Dimension of each attention head | 2 (tiny) |
| `MLP_DIM` | Dimension of feed-forward networks | 2 (tiny) |
| `EMBED_DIM` | Dimension of embeddings | 2 (tiny) |

These parameters define different model sizes (tiny, base, large, etc.) with varying computational requirements and capabilities.

## Code Structure Mapping

```mermaid
classDiagram
    class ImageToTextModel {
        +module: ImageEncoderTextDecoder
        +input_vocabulary: PassThroughVocabulary
        +output_vocabulary: SentencePieceVocabulary
        +predict_batch()
    }
    
    class ImageEncoderTextDecoder {
        +encoder: ImageEncoder
        +decoder: Decoder
        +setup()
        +_make_padding_attention_mask()
    }
    
    class ImageEncoder {
        +num_layers: int
        +embedder: PatchEmbed
        +__call__()
    }
    
    class PatchEmbed {
        +num_extra_embedders: int
        +patch_projection: DenseGeneral
        +embedders: List[PositionEmbed]
        +__call__()
    }
    
    ImageToTextModel --> ImageEncoderTextDecoder : contains
    ImageEncoderTextDecoder --> ImageEncoder : contains
    ImageEncoderTextDecoder --> "t5_architecture.Decoder" : contains
    ImageEncoder --> PatchEmbed : uses
```

Sources: [pix2struct/models.py:49-135](), [pix2struct/configs/models/pix2struct.gin:19-65]()

## Usage in Training and Inference

The model is initialized and used through the T5X framework:

```mermaid
graph TD
    subgraph "Training Flow"
        Config["Gin Configuration"] --> ModelInit["Model Initialization"]
        ModelInit --> TrainState["Train State Creation"]
        TrainState --> Trainer["T5X Trainer"]
        Trainer --> TrainStep["Training Step"]
    end
    
    subgraph "Inference Flow"
        ModelCheckpoint["Model Checkpoint"] --> LoadModel["Load Model"]
        InputImage["Input Image"] --> Preprocess["Preprocess"]
        Preprocess --> ModelPredict["model.predict_batch()"]
        ModelPredict --> PostProcess["Postprocess"]
        PostProcess --> TextOutput["Text Output"]
    end
```

Sources: [pix2struct/models_test.py:25-80]()

The model architecture is tested by creating an instance with a tiny configuration and verifying both training and inference paths.

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pix2struct/preprocessing/__init__.py](pix2struct/preprocessing/__init__.py)
- [pix2struct/preprocessing/preprocessing_utils.py](pix2struct/preprocessing/preprocessing_utils.py)
- [pix2struct/tasks.py](pix2struct/tasks.py)

</details>



## Purpose and Scope

This document describes the data processing pipeline used in Pix2Struct to convert various raw datasets into standardized formats suitable for model training and evaluation. It covers the workflow from raw data acquisition through conversion, preprocessing, and task definition. For information about the specific preprocessing utilities used in this pipeline, see [Preprocessing Utilities](#3.1). For details on specific dataset converters, see [Dataset Converters](#3.2).

## Pipeline Overview

The Pix2Struct data processing pipeline transforms diverse input datasets (charts, screenshots, documents) into a consistent format that the model can process. The pipeline leverages Apache Beam for scalable data processing and integrates with SeqIO for task definition and feature specification.

```mermaid
graph LR
    RawData["Raw Datasets"] --> Converters["Dataset Converters"]
    Converters --> TFRecords["TFRecord Files"]
    TFRecords --> Tasks["SeqIO Tasks"]
    Tasks --> Training["Model Training"]
    
    PrepUtils["Preprocessing Utilities"] --> Converters
    PrepUtils["Preprocessing Utilities"] --> Tasks
```

**Diagram: Data Processing Pipeline Overview**

Sources: [pix2struct/tasks.py:15-190](), [pix2struct/preprocessing/preprocessing_utils.py:15-251]()

## Key Components

### 1. TFRecord Generation

The pipeline starts by converting dataset-specific formats into standardized TFRecord files, which contain serialized TensorFlow Example protocol buffers. Each example contains:

- Image data (as encoded bytes)
- Target text (parse sequences)
- Identifiers (id, group_id)

```mermaid
graph TD
    RawData["Raw Dataset Files"] --> Parse["Parse Dataset Format"]
    Parse --> ProcessImg["Process Images"]
    ProcessImg --> CreateExamples["Create TF Examples"]
    CreateExamples --> Split["Split Train/Val/Test"]
    Split --> WriteTFR["Write TFRecords"]
    
    subgraph "Preprocessing Utilities"
        ImgUtils["Image Utilities"]
        TFUtils["TFRecord Utilities"]
    end
    
    ImgUtils --> ProcessImg
    TFUtils --> CreateExamples
    TFUtils --> WriteTFR
```

**Diagram: TFRecord Generation Process**

Sources: [pix2struct/preprocessing/preprocessing_utils.py:32-67](), [pix2struct/preprocessing/preprocessing_utils.py:178-234]()

### 2. Task Definition

After generating TFRecords, the pipeline defines SeqIO tasks that specify:
- Data sources (pointing to TFRecord files)
- Preprocessing steps
- Output features
- Evaluation metrics

```mermaid
graph LR
    TFRecords["TFRecord Files"] --> Source["TFExampleDataSource"]
    Source --> TaskRegistry["SeqIO TaskRegistry"]
    
    Preprocessors["PREPROCESSORS"] --> TaskRegistry
    OutputFeatures["OUTPUT_FEATURES"] --> TaskRegistry
    MetricFns["Metric Functions"] --> TaskRegistry
    
    TaskRegistry --> ModelReady["Model-Ready Data"]
```

**Diagram: Task Definition Flow**

Sources: [pix2struct/tasks.py:41-48](), [pix2struct/tasks.py:59-83]()

## Feature Representation

Each TFRecord example has a specific structure defined in the `FEATURE_DESCRIPTION`:

| Feature | Type | Description |
|---------|------|-------------|
| id | string | Unique identifier for the example |
| image | string | Encoded image bytes |
| parse | string sequence | Target text sequence(s) |
| group_id | string | Identifier for grouping related examples |

Sources: [pix2struct/tasks.py:50-56]()

## Preprocessing Pipeline

The standard preprocessing steps applied to all examples:

```mermaid
graph TD
    TFExample["TF Example"] --> Rekey["Rekey Fields"]
    Rekey --> SampleOne["Sample One Target"]
    SampleOne --> DecodeImg["Decode Image"]
    DecodeImg --> NormalizeImg["Normalize Image"]
    NormalizeImg --> Patches["Convert to Patches"]
    Patches --> Tokenize["Tokenize & Append EOS"]
    Tokenize --> ModelInput["Model Input"]
```

**Diagram: Preprocessing Steps**

Sources: [pix2struct/tasks.py:41-48]()

## Data Splitting

The pipeline includes utilities for splitting datasets into training, validation, and test sets:

```mermaid
graph TD
    Examples["TF Examples"] --> Shuffle["Shuffle"]
    Shuffle --> Partition["Partition by Hash"]
    
    Partition --> Train["Training Set"]
    Partition --> Val["Validation Set"] 
    Partition --> Test["Test Set"]
    
    Train --> WriteTrain["Write Train TFRecord"]
    Val --> WriteVal["Write Validation TFRecord"]
    Test --> WriteTest["Write Test TFRecord"]
```

**Diagram: Data Splitting Process**

Sources: [pix2struct/preprocessing/preprocessing_utils.py:178-234]()

## Task Registration

The pipeline concludes by registering tasks for each dataset using the `add_pix2struct_task` function:

```mermaid
graph LR
    TaskFn["add_pix2struct_task()"] --> DefineSource["Define Data Source"]
    DefineSource --> SetPaths["Set File Paths"]
    SetPaths --> Register["Register with SeqIO"]
    Register --> AvailTask["Available Task"]
```

**Diagram: Task Registration Process**

Sources: [pix2struct/tasks.py:59-83](), [pix2struct/tasks.py:105-187]()

## Supported Datasets

The pipeline currently supports processing the following datasets:

| Dataset | Description | Task Type |
|---------|-------------|-----------|
| TextCaps | Image captioning with text focus | Caption generation |
| Screen2Words | Mobile UI screenshot captioning | Caption generation |
| DocVQA | Document visual question answering | Question answering |
| InfographicVQA | Infographic question answering | Question answering |
| OCRVQA | OCR-based visual question answering | Question answering |
| ChartQA | Chart question answering | Question answering |
| AI2D | Diagram understanding | Question answering |
| RefExp | Referring expression | Instance ranking |
| Widget Captioning | UI widget captioning | Caption generation |

Sources: [pix2struct/tasks.py:105-189]()

## Implementation Details

### TFRecord Feature Handling

The preprocessing utilities module provides functions for adding and retrieving features from TF Examples:

- `add_int_feature`, `add_bytes_feature`, `add_text_feature`: Add features to examples
- `get_bytes_feature`, `get_text_feature`, `get_int_feature`: Extract features from examples

Sources: [pix2struct/preprocessing/preprocessing_utils.py:32-67]()

### Image Processing

The pipeline includes utilities for image manipulation:

- `render_text`: Renders text as an image
- `render_header`: Adds a text header to an image
- `image_to_bytes`: Converts PIL images to bytes for storage

Sources: [pix2struct/preprocessing/preprocessing_utils.py:81-171]()

### Data Distribution

The `SplitAndWriteTFRecords` transform handles partitioning data into training, validation, and test sets based on hashing of example identifiers, ensuring consistency across runs.

Sources: [pix2struct/preprocessing/preprocessing_utils.py:178-234]()

## Extending the Pipeline

To add a new dataset to the pipeline:

1. Create a dataset converter that transforms raw data into TF Examples
2. Register the task using `add_pix2struct_task`
3. Optionally define custom metrics or postprocessing functions

```mermaid
graph TD
    NewData["New Dataset"] --> CreateConverter["Create Converter Script"]
    CreateConverter --> GenerateTFR["Generate TFRecords"]
    GenerateTFR --> RegisterTask["Register Task with add_pix2struct_task"]
    RegisterTask --> UseTask["Use Task for Training"]
```

**Diagram: Adding a New Dataset**

Sources: [pix2struct/tasks.py:59-83]()

---

# Page: Preprocessing Utilities

# Preprocessing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pix2struct/preprocessing/__init__.py](pix2struct/preprocessing/__init__.py)
- [pix2struct/preprocessing/preprocessing_utils.py](pix2struct/preprocessing/preprocessing_utils.py)
- [pix2struct/preprocessors.py](pix2struct/preprocessors.py)
- [pix2struct/preprocessors_test.py](pix2struct/preprocessors_test.py)

</details>



This document details the preprocessing utilities provided by the Pix2Struct framework for transforming raw datasets into the standardized format required for model training and evaluation. These utilities handle image manipulation, text rendering, TensorFlow Example creation, and Apache Beam pipeline components for dataset partitioning.

For information about specific dataset converters, see [Dataset Converters](#3.2).

## Overview

The preprocessing utilities serve as the foundational layer of the Pix2Struct data processing pipeline. They provide functions for creating and manipulating TensorFlow Example features, image processing, and Apache Beam transformations to efficiently process large datasets.

```mermaid
graph TD
    subgraph "Preprocessing Functions"
        Feature["TensorFlow Example Features"]
        Image["Image Processing"]
        Beam["Apache Beam Components"]
    end

    Raw["Raw Dataset Files"] --> Converters["Dataset Converters"]
    Converters --> TFRecord["TFRecord Files"]
    
    Feature --> Converters
    Image --> Converters
    Beam --> Converters
    
    TFRecord --> SeqIO["SeqIO Tasks"]
    SeqIO --> Train["Model Training"]
    
    subgraph "Key Components" 
        direction LR
        Add["add_*_feature()"]
        Get["get_*_feature()"]
        Render["render_*()"]
        Split["SplitAndWriteTFRecords"]
    end
    
    Add --> Feature
    Get --> Feature
    Render --> Image
    Split --> Beam
```

**Preprocessing Workflow Diagram**

Sources: [pix2struct/preprocessing/preprocessing_utils.py:15-32](), [pix2struct/preprocessing/preprocessing_utils.py:81-142](), [pix2struct/preprocessing/preprocessing_utils.py:178-234]()

## TensorFlow Example Feature Utilities

The preprocessing utilities provide functions for adding features to and retrieving features from TensorFlow Example objects, which are the standard format for Pix2Struct's training data.

```mermaid
classDiagram
    class "FeatureAddFunctions" {
        add_int_feature(example, key, value)
        add_bytes_feature(example, key, value)
        add_text_feature(example, key, value)
    }
    
    class "FeatureGetFunctions" {
        get_bytes_feature(example, key)
        get_text_feature(example, key)
        get_text_features(example, key)
        get_int_feature(example, key)
        get_float_feature(example, key)
    }
    
    class "TFExample" {
        features: Features
    }
    
    "FeatureAddFunctions" --> "TFExample" : Adds features
    "TFExample" --> "FeatureGetFunctions" : Retrieves features
```

**TensorFlow Example Feature Utilities Diagram**

Sources: [pix2struct/preprocessing/preprocessing_utils.py:32-66]()

### Adding Features

The library provides functions to add different types of features to TensorFlow Examples:

| Function | Purpose | Usage Example |
|----------|---------|---------------|
| `add_int_feature` | Adds integer values | `add_int_feature(example, "height", 300)` |
| `add_bytes_feature` | Adds raw byte values | `add_bytes_feature(example, "image_raw", img_bytes)` |
| `add_text_feature` | Adds UTF-8 encoded text | `add_text_feature(example, "caption", "A chart showing sales data")` |

Sources: [pix2struct/preprocessing/preprocessing_utils.py:32-45]()

### Retrieving Features

Complementary functions extract features from TensorFlow Examples:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_bytes_feature` | Retrieves raw byte values | `bytes` |
| `get_text_feature` | Retrieves UTF-8 decoded text | `str` |
| `get_text_features` | Retrieves multiple text values | `List[str]` |
| `get_int_feature` | Retrieves integer values | `int` |
| `get_float_feature` | Retrieves float values | `float` |

Sources: [pix2struct/preprocessing/preprocessing_utils.py:48-66]()

## Image Processing Utilities

The image processing utilities handle operations like converting images to bytes, rendering text, and adding headers to images. These are essential for manipulating image data during preprocessing.

```mermaid
graph LR
    subgraph "Image Processing Utilities"
        Bytes["image_to_bytes()"]
        Header["render_header()"]
        Text["render_text()"]
        BBox["render_text_on_bounding_box()"]
    end
    
    Image["PIL.Image"] --> Bytes --> BytesOutput["PNG Bytes"]
    
    Image --> Header
    HeaderText["String Header"] --> Header --> HeaderImage["Combined Image"]
    
    TextInput["Text String"] --> Text --> TextImage["Text as Image"]
    FontSpec["Font Specification"] --> Text
    
    Image --> BBox
    BBoxCoords["Bounding Box Coordinates"] --> BBox
    BBoxText["Text to Render"] --> BBox
```

**Image Processing Utilities Diagram**

Sources: [pix2struct/preprocessing/preprocessing_utils.py:81-170]()

### Key Image Processing Functions

- **`image_to_bytes(image)`**: Converts a PIL image to PNG bytes, useful for storing images in TensorFlow Examples.
  
- **`render_header(image, header)`**: Renders text above an image and returns the combined image. This is useful for adding captions or questions to images during preprocessing.
  
- **`render_text(text, text_size, text_color, background_color, ...)`**: Renders text on a new image with customizable font size, colors, and padding. The function wraps text to avoid lines longer than 80 characters.
  
- **`render_text_on_bounding_box(text, bounding_box, image)`**: Renders text directly on an image at a specified bounding box. The function automatically sizes the text to fit the bounds.

Sources: [pix2struct/preprocessing/preprocessing_utils.py:81-170]()

## Apache Beam Pipeline Components

The preprocessing utilities include Apache Beam components for efficient processing of large datasets. These components handle operations like dataset splitting, deterministic sampling, and writing TFRecord files.

```mermaid
graph TD
    subgraph "SplitAndWriteTFRecords"
        Input["Input PCollection"] --> Shuffle["Shuffle"]
        Shuffle --> Partition["Partition"]
        Partition --> Train["Train Examples"]
        Partition --> Val["Validation Examples"]
        Partition --> Test["Test Examples"]
        Train --> CountTrain["Count Train Examples"]
        Val --> CountVal["Count Validation Examples"]
        Test --> CountTest["Count Test Examples"]
        CountTrain --> WriteTrain["Write Train TFRecord"]
        CountVal --> WriteVal["Write Validation TFRecord"]
        CountTest --> WriteTest["Write Test TFRecord"]
    end
    
    subgraph "DeterministicSamplePerKey"
        InputDS["Input PCollection"] --> AddKeys["Add Keys"]
        AddKeys --> Sample["Sample One Per Key"]
        Sample --> DropKeys["Drop Keys"]
        DropKeys --> Output["Output PCollection"]
    end
```

**Apache Beam Components Diagram**

Sources: [pix2struct/preprocessing/preprocessing_utils.py:173-250]()

### SplitAndWriteTFRecords

This Apache Beam PTransform splits a dataset into training, validation, and optional test sets, and writes each to TFRecord files. The split is deterministically based on a hash of a specified key feature.

```python
# Example usage
_ = (
    examples
    | "Split" >> preprocessing_utils.SplitAndWriteTFRecords(
        output_dir="/path/to/output",
        key="image_id",
        validation_percent=10,
        is_test=lambda x: x.startswith("test_")
    )
)
```

Key parameters:
- `output_dir`: Directory to write TFRecord files
- `key`: Feature key used for deterministic splitting
- `validation_percent`: Percentage of data to allocate to validation set
- `is_test`: Optional function to identify test examples

Sources: [pix2struct/preprocessing/preprocessing_utils.py:178-234]()

### DeterministicSamplePerKey

This PTransform selects one item per key in a deterministic manner, useful for deduplication or representative sampling of a dataset.

```python
# Example usage
deduplicated = (
    examples
    | "Deduplicate" >> preprocessing_utils.DeterministicSamplePerKey(
        key_fn=lambda ex: get_text_feature(ex, "image_id"),
        value_fn=lambda ex: get_text_feature(ex, "text")
    )
)
```

Key parameters:
- `key_fn`: Function to extract the key for grouping
- `value_fn`: Function to extract a value used for deterministic selection within a group

Sources: [pix2struct/preprocessing/preprocessing_utils.py:236-250]()

## Utility Functions

Several utility functions support the main preprocessing components:

| Function | Purpose |
|----------|---------|
| `get_hash(key)` | Generates a deterministic integer hash from a string key |
| `keep_every(_, ratio)` | Random sampling helper that keeps items with probability `ratio` |
| `deterministic_sample(items, value_fn)` | Selects an item deterministically based on a hash of `value_fn(item)` |
| `increment_counter(item, counter)` | Increments a Beam counter and returns the item (for metrics) |

Sources: [pix2struct/preprocessing/preprocessing_utils.py:69-78](), [pix2struct/preprocessing/preprocessing_utils.py:173-175]()

## Relationship to Image Patching

The Pix2Struct model operates on patches of images rather than whole images. While the core patching functionality is defined in `preprocessors.py` rather than `preprocessing_utils.py`, it's a critical part of the preprocessing pipeline. The patching system converts images into sequences of fixed-size patches that can be processed by the model.

```mermaid
graph TD
    Image["Input Image"] --> PatchSequence["patch_sequence()"]
    PatchSequence --> Reshape["Resize Image"]
    Reshape --> Extract["Extract Patches"]
    Extract --> Position["Add Position Information"]
    Position --> Pad["Pad to Max Patches"]
    Pad --> Output["Patch Sequence"]
    
    subgraph "ImageToPatches Preprocessor"
        ImageInput["Image Input"] --> PatchPreprocessor["image_to_patches()"]
        PatchPreprocessor --> PatchOutput["Patches + Shape Info"]
    end
    
    Image --> PatchPreprocessor
```

**Image Patching Workflow Diagram**

Sources: [pix2struct/preprocessors.py:59-155]()

For more details on how these patched images are used in the model architecture, see [Model Architecture](#2).

---

# Page: Dataset Converters

# Dataset Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pix2struct/preprocessing/convert_ai2d.py](pix2struct/preprocessing/convert_ai2d.py)
- [pix2struct/preprocessing/convert_chartqa.py](pix2struct/preprocessing/convert_chartqa.py)
- [pix2struct/preprocessing/convert_docvqa.py](pix2struct/preprocessing/convert_docvqa.py)
- [pix2struct/preprocessing/convert_ocrvqa.py](pix2struct/preprocessing/convert_ocrvqa.py)
- [pix2struct/preprocessing/convert_refexp.py](pix2struct/preprocessing/convert_refexp.py)
- [pix2struct/preprocessing/convert_screen2words.py](pix2struct/preprocessing/convert_screen2words.py)
- [pix2struct/preprocessing/convert_textcaps.py](pix2struct/preprocessing/convert_textcaps.py)
- [pix2struct/preprocessing/convert_widget_captioning.py](pix2struct/preprocessing/convert_widget_captioning.py)

</details>



## Purpose and Scope

This document describes the dataset converter utilities in the Pix2Struct system. These converters transform various source datasets into a standardized format (TFRecord files) that can be consumed by the Pix2Struct model. Each converter handles the specific requirements and peculiarities of its source dataset while producing consistent output files compatible with the downstream task system.

For information on how these processed datasets are used in tasks, see [Task System](#4). For details on the preprocessing utilities used by these converters, see [Preprocessing Utilities](#3.1).

## Converter Architecture

Dataset converters in Pix2Struct follow a common architecture based on Apache Beam pipelines. Each converter reads its source dataset, transforms the data according to task-specific requirements, and outputs standardized TFRecord files.

```mermaid
graph TD
    subgraph "Input Data"
        RawData["Raw Dataset Files"]
        Images["Image Files"]
    end

    subgraph "Converter Pipeline"
        Load["Load Dataset"]
        Process["Process Examples"]
        Transform["Transform Images"]
        Render["Render Text/Questions"]
        Format["Format as TFRecord"]
    end

    subgraph "Output"
        Train["train.tfr"]
        Val["val.tfr/dev.tfr"]
        Test["test.tfr"]
    end

    RawData --> Load
    Images --> Transform
    Load --> Process
    Process --> Transform
    Transform --> Render
    Render --> Format
    Format --> Train
    Format --> Val
    Format --> Test

    class Transform,Render,Format emphasis
```

Sources: [pix2struct/preprocessing/convert_chartqa.py](), [pix2struct/preprocessing/convert_docvqa.py]()

### Common Processing Flow

Most dataset converters share a similar processing flow:

1. **Dataset Loading**: Read dataset-specific format (JSON, CSV, TFRecord)
2. **Image Processing**: Load images, potentially with dataset-specific manipulations
3. **Data Augmentation**: Some converters add questions as headers, highlight UI elements, or draw bounding boxes
4. **TFRecord Creation**: Convert to standardized TFRecord format with common feature names
5. **Split Processing**: Generate separate files for train/validation/test splits

### Standard Apache Beam Pattern

Most converters implement a `ProcessSplit` class that inherits from `beam.PTransform`. This pattern enables efficient parallel processing of large datasets.

```mermaid
classDiagram
    class ProcessSplit {
        +__init__(split: str)
        +expand(root)
        +convert_to_tf_examples(...)
        +read_image(...)
    }
    
    class beam.PTransform {
        +expand(pcoll)
    }
    
    ProcessSplit --|> beam.PTransform
    
    class pipeline {
        +pipeline(root)
    }
    
    pipeline --> ProcessSplit : creates instances for splits
```

Sources: [pix2struct/preprocessing/convert_chartqa.py:33-88](), [pix2struct/preprocessing/convert_docvqa.py:35-88]()

## Available Dataset Converters

Pix2Struct provides converters for nine different datasets, each with unique characteristics and processing requirements:

### TextCaps Converter

Processes the TextCaps dataset, which contains images with captions describing text visible in the images.

**Input**: JSON annotations + JPEG images
**Output**: TFRecord files with image bytes and caption text

```python
python -m pix2struct.preprocessing.convert_textcaps \
  --textcaps_dir=$PIX2STRUCT_DIR/data/textcaps \
  --output_dir=$PIX2STRUCT_DIR/data/textcaps/processed
```

Sources: [pix2struct/preprocessing/convert_textcaps.py](), [README.md:57-83]()

### ChartQA Converter

Processes the ChartQA dataset, which contains charts with questions and answers about the chart data.

**Input**: JSON annotations + PNG chart images
**Output**: TFRecord files with image bytes (with question rendered as header) and answer text

```python
python -m pix2struct.preprocessing.convert_chartqa \
  --data_dir=$PIX2STRUCT_DIR/data/chartqa
```

Sources: [pix2struct/preprocessing/convert_chartqa.py](), [README.md:85-104]()

### RefExp Converter

Processes the Referring Expressions dataset, which contains mobile UI screenshots with expressions referring to specific UI elements.

**Input**: TFRecord data + RICO screenshot images
**Output**: TFRecord files with image bytes (with bounding box and query rendered) and boolean parse values

```python
python -m pix2struct.preprocessing.convert_refexp \
  --data_dir=$PIX2STRUCT_DIR/data/refexp \
  --image_dir=$PIX2STRUCT_DIR/data/rico_images
```

Sources: [pix2struct/preprocessing/convert_refexp.py](), [README.md:165-188]()

### DocVQA and InfographicVQA Converters

Processes document visual question answering datasets, which contain documents or infographics with questions and answers about their content.

**Input**: JSON annotations + document/infographic images
**Output**: TFRecord files with image bytes (with question rendered as header) and answer text

```python
python -m pix2struct.preprocessing.convert_docvqa \
  --data_dir=$PIX2STRUCT_DIR/data/docvqa
```

Sources: [pix2struct/preprocessing/convert_docvqa.py](), [README.md:190-249]()

### OCR-VQA Converter

Processes the OCR-VQA dataset, which contains book cover images with questions and answers about text on the covers.

**Input**: JSON annotations + JPEG images
**Output**: TFRecord files with image bytes (with question rendered as header) and answer text

```python
python -m pix2struct.preprocessing.convert_ocrvqa \
  --data_dir=$PIX2STRUCT_DIR/data/ocrvqa
```

Sources: [pix2struct/preprocessing/convert_ocrvqa.py](), [README.md:252-275]()

### AI2D Converter

Processes the AI2D dataset, which contains diagram images with questions and multiple-choice answers.

**Input**: JSON annotations + diagram images
**Output**: TFRecord files with image bytes (with question and options rendered) and answer text

```python
python -m pix2struct.preprocessing.convert_ai2d \
  --data_dir=$PIX2STRUCT_DIR/data/ai2d \
  --test_ids_path=gs://pix2struct-data/ai2d_test_ids.csv
```

Sources: [pix2struct/preprocessing/convert_ai2d.py](), [README.md:277-296]()

### Screen2Words Converter

Processes the Screen2Words dataset, which contains mobile UI screenshots with natural language descriptions.

**Input**: CSV annotations + RICO screenshot images
**Output**: TFRecord files with image bytes and description text

```python
python -m pix2struct.preprocessing.convert_screen2words \
  --screen2words_dir=$PIX2STRUCT_DIR/data/screen2words \
  --rico_dir=$PIX2STRUCT_DIR/data/rico_images
```

Sources: [pix2struct/preprocessing/convert_screen2words.py](), [README.md:145-163]()

### Widget Captioning Converter

Processes the Widget Captioning dataset, which contains mobile UI screenshots with captions for individual UI elements.

**Input**: CSV annotations + RICO screenshot images + JSON layout information
**Output**: TFRecord files with image bytes (with UI element highlighted) and caption text

```python
python -m pix2struct.preprocessing.convert_widget_captioning \
  --data_dir=$PIX2STRUCT_DIR/data/widget_captioning \
  --image_dir=$PIX2STRUCT_DIR/data/rico_images
```

Sources: [pix2struct/preprocessing/convert_widget_captioning.py](), [README.md:119-143]()

## Dataset-Specific Processing

Different datasets require special processing techniques to prepare them for the model:

```mermaid
graph TD
    subgraph "Dataset Preprocessing Techniques"
        render["Render Question Headers"]
        bbox["Draw Bounding Boxes"]
        replace["Replace Text"]
        options["Render Multiple Choice Options"]
        highlight["Highlight UI Elements"]
    end

    subgraph "Datasets"
        chartqa["ChartQA"]
        docvqa["DocVQA/InfographicVQA"]
        ocrvqa["OCR-VQA"]
        refexp["RefExp"]
        widget["Widget Captioning"]
        ai2d["AI2D"]
        textcaps["TextCaps"]
        screen2words["Screen2Words"]
    end

    render --> chartqa
    render --> docvqa
    render --> ocrvqa
    
    bbox --> refexp
    
    replace --> ai2d
    
    options --> ai2d
    
    highlight --> widget
    
    chartqa --> TFRecord["TFRecord Files"]
    docvqa --> TFRecord
    ocrvqa --> TFRecord
    refexp --> TFRecord
    widget --> TFRecord
    ai2d --> TFRecord
    textcaps --> TFRecord
    screen2words --> TFRecord
```

Sources: [pix2struct/preprocessing/convert_ai2d.py:41-78](), [pix2struct/preprocessing/convert_refexp.py:52-120](), [pix2struct/preprocessing/convert_chartqa.py:41-66](), [pix2struct/preprocessing/convert_widget_captioning.py:62-100]()

## Standardized Output Format

All converters produce TFRecord files with a consistent set of features, enabling seamless integration with the Pix2Struct model pipeline:

| Feature   | Type          | Description                                             |
|-----------|---------------|---------------------------------------------------------|
| `image`   | bytes         | Encoded image data (PNG or JPEG)                        |
| `parse`   | text          | Target output text (answer, caption, description, etc.) |
| `id`      | text          | Unique identifier for the example                       |

Additional features may be included for specific datasets:
- `group_id` - For grouped examples (RefExp)
- `candidate_id` - For candidate selection (RefExp)
- `image_id` - For dataset splitting (AI2D)

The standardized format ensures that all datasets can be processed by the common task system, which defines the downstream models' input-output behavior.

Sources: [pix2struct/preprocessing/convert_chartqa.py:52-66](), [pix2struct/preprocessing/convert_docvqa.py:57-68](), [pix2struct/preprocessing/convert_refexp.py:107-119]()

## Using Dataset Converters

To process a dataset for use with Pix2Struct:

1. **Download the raw dataset** following the instructions in the [README.md:39-296]()
2. **Run the appropriate converter** with the required flags
3. **Set environment variables** to specify the data location
   ```bash
   export PIX2STRUCT_DIR="gs://<your_bucket>/<path_to_pix2struct_dir>"
   ```
4. **Configure Apache Beam pipeline** options for local or distributed processing
   ```bash
   # For local processing, omit these flags
   --runner=DataflowRunner \
   --save_main_session \
   --project=$GCP_PROJECT \
   --region=$GCP_REGION \
   --temp_location=$PIX2STRUCT_DIR/data/temp \
   --staging_location=$PIX2STRUCT_DIR/data/staging \
   --setup_file=./setup.py
   ```

The converters will process the data and write the TFRecord files to the specified output directory, typically in a `processed` subdirectory under the dataset directory. These processed files can then be used by the Pix2Struct Task System to feed data to the model during training and evaluation.

Sources: [README.md:39-56](), [README.md:57-296]()

---

# Page: Task System

# Task System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pix2struct/preprocessing/convert_refexp.py](pix2struct/preprocessing/convert_refexp.py)
- [pix2struct/tasks.py](pix2struct/tasks.py)

</details>



## Purpose and Scope

This document describes the Task System in Pix2Struct, which defines how different visual language tasks and datasets are configured, processed, and consumed by the model. The Task System provides a standardized interface for registering tasks, specifying data sources, defining preprocessing pipelines, and configuring evaluation metrics across a variety of vision-language tasks. For information about data preprocessing utilities used by these tasks, see [Data Processing Pipeline](#3).

## Task System Overview

The Pix2Struct Task System is built on top of [SeqIO](https://github.com/google/seqio), a library for processing sequential data for language models. It provides a unified framework for defining tasks across different visual language understanding scenarios such as image captioning, visual question answering, UI understanding, and more.

```mermaid
graph TB
    subgraph "Task System"
        TaskRegistry["SeqIO TaskRegistry"]
        MixtureRegistry["SeqIO MixtureRegistry"]
        TaskDef["Task Definitions"]
        PREPROC["Standard Preprocessors"]
        POSTPROC["Postprocessors"]
        METRICS["Evaluation Metrics"]
    end

    TFRecs["TFRecord Files"] --> TaskRegistry
    TaskDef --> TaskRegistry
    PREPROC --> TaskDef
    POSTPROC --> TaskDef
    METRICS --> TaskDef
    TaskRegistry --> MixtureRegistry
    
    TaskRegistry --> TrainingLoop["Training Loop"]
    TaskRegistry --> EvalLoop["Evaluation Loop"]
    TaskRegistry --> InferenceSystem["Inference System"]

    class TaskRegistry,TaskDef emphasis
```

Sources: [pix2struct/tasks.py:74-83]()

## Task Definition Components

Each task in Pix2Struct is defined with standardized components that control how data is processed and evaluated.

```mermaid
graph TD
    subgraph "Task Definition"
        TaskName["Task Name"]
        DataSource["TFExampleDataSource"]
        Preprocessors["Standard Preprocessors"]
        OutputFeatures["Output Features"]
        PostprocessFn["Postprocess Function"]
        MetricFns["Metric Functions"]
    end

    TFRecords["TFRecord Files"] --> DataSource
    DataSource --> Preprocessors
    Preprocessors --> Model["Pix2Struct Model"]
    Model --> Predictions["Model Predictions"]
    Predictions --> PostprocessFn
    PostprocessFn --> MetricFns

    class TaskName,Preprocessors,PostprocessFn,MetricFns emphasis
```

Sources: [pix2struct/tasks.py:59-83]()

### Key Components

1. **Task Name**: Unique identifier for the task
2. **Data Source**: Points to TFRecord files for different splits (train/validation/test)
3. **Preprocessors**: Standard pipeline for processing images and text
4. **Output Features**: Defines input and target feature specifications
5. **Postprocess Function**: Transforms model outputs for evaluation
6. **Metric Functions**: Defines how task performance is measured

## Standard Output Features and Key Mappings

The Task System defines standard output features and key mappings that are used across all tasks.

```python
OUTPUT_FEATURES = dict(
    inputs=seqio.ContinuousFeature(rank=2, dtype=tf.float32),
    targets=seqio.Feature(
        vocabulary=seqio.SentencePieceVocabulary(
            "gs://pix2struct-data/sentencepiece.model")))

KEY_MAP = dict(
    inputs="image",
    targets="parse",
    parse="parse",
    image="image",
    id="id",
    group_id="group_id")
```

Sources: [pix2struct/tasks.py:27-39]()

## Standard Preprocessors

All tasks use a standardized set of preprocessors to transform raw data into model-ready format:

```python
PREPROCESSORS = [
    functools.partial(seqio.preprocessors.rekey, key_map=KEY_MAP),
    preprocessors.sample_one(key="targets"),
    preprocessors.image_decoder(key="inputs", channels=3),
    preprocessors.normalize_image(key="inputs"),
    preprocessors.image_to_patches(key="inputs"),
    seqio.preprocessors.tokenize_and_append_eos,
]
```

Sources: [pix2struct/tasks.py:41-48]()

The preprocessing pipeline handles:
1. Key standardization
2. Sampling from multiple possible target texts when available
3. Image decoding
4. Image normalization
5. Converting images to patches for the model
6. Text tokenization

## TFRecord Feature Specification

The Task System expects TFRecord files with the following feature specification:

```python
FEATURE_DESCRIPTION = {
    "id": tf.io.FixedLenFeature([], tf.string, default_value="no-id"),
    "image": tf.io.FixedLenFeature([], tf.string),
    "parse": tf.io.FixedLenSequenceFeature([], tf.string, allow_missing=True),
    "group_id": tf.io.FixedLenFeature(
        [], tf.string, default_value="no-group-id"),
}
```

Sources: [pix2struct/tasks.py:50-56]()

## Task Registration Flow

The `add_pix2struct_task` function provides a standardized way to register tasks:

```mermaid
graph LR
    TaskName["Task Name"] --> AddTask["add_pix2struct_task()"]
    BaseDir["Base Directory"] --> AddTask
    FilePatterns["File Patterns"] --> AddTask
    MetricFns["Metric Functions"] --> AddTask
    PostprocessFn["Postprocess Function"] --> AddTask
    
    AddTask --> BuildPaths["Build File Paths"]
    BuildPaths --> RegisterTask["seqio.TaskRegistry.add()"]
    RegisterTask --> DataSource["Configure TFExampleDataSource"]
    RegisterTask --> SetPreprocessors["Set Standard Preprocessors"]
    RegisterTask --> SetOutputFeatures["Set Output Features"]
    RegisterTask --> SetPostprocess["Set Postprocess Function"]
    RegisterTask --> SetMetrics["Set Metric Functions"]
    
    class AddTask,RegisterTask emphasis
```

Sources: [pix2struct/tasks.py:59-83]()

## Supported Tasks

The Pix2Struct Task System supports various tasks:

| Task Name | Purpose | Special Configuration |
|-----------|---------|------------------------|
| `textcaps` | Image captioning with text focus | Default configuration |
| `screen2words` | UI screenshot captioning | Default configuration |
| `docvqa` | Document visual question answering | Default configuration |
| `infographicvqa` | Infographic VQA | Default configuration |
| `ocrvqa` | OCR-based VQA | Default configuration |
| `chartqa` | Chart question answering | Mixture of human and augmented data |
| `ai2d` | AI2D diagram question answering | Default configuration |
| `refexp` | Referring expressions | Custom metrics and postprocessing |
| `widget_captioning` | UI widget captioning | Default configuration |

Sources: [pix2struct/tasks.py:106-189]()

## Task Mixtures

Tasks can be combined into mixtures for joint training. For example, the `chartqa` task is defined as a mixture of human-created and automatically augmented data:

```python
seqio.MixtureRegistry.add(
    "chartqa",
    ["chartqa_human", "chartqa_augmented"],
    default_rate=1.0)
```

Sources: [pix2struct/tasks.py:158-161]()

## Special Task Configurations

Some tasks require special configurations:

### RefExp Task

The `refexp` task uses specialized metrics for instance ranking and a group target postprocessor:

```python
add_pix2struct_task(
    name="refexp",
    # ...
    metric_fns=[functools.partial(
        metrics.instance_ranking_metrics,
        group_fn=lambda t: t["group_id"],
        correct_fn=lambda t: t["parse"][0] == "true",
        ranking_fn=lambda p, s: (p == "true", s * (1 if p == "true" else -1))
    )],
    postprocess_fn=postprocessors.group_target)
```

Sources: [pix2struct/tasks.py:170-182]()

### Placeholder Task

A special placeholder task is defined for demo purposes:

```python
placeholder_bytes = io.BytesIO()
PIL.Image.new("RGB", size=(1, 1)).save(placeholder_bytes, "png")
placeholder_dataset = tf.data.Dataset.from_tensors({
    "image": placeholder_bytes.getvalue(),
    "parse": [""],
    "id": "",
    "group_id": "",
})
seqio.TaskRegistry.add(
    name="placeholder_pix2struct",
    source=seqio.FunctionDataSource(
        dataset_fn=lambda split, shuffle_files: placeholder_dataset,
        splits=("placeholder",),
    ),
    preprocessors=PREPROCESSORS,
    output_features=OUTPUT_FEATURES,
)
```

Sources: [pix2struct/tasks.py:86-103]()

## Data Flow Through the Task System

The following diagram illustrates how data flows through the Task System:

```mermaid
graph TD
    subgraph "Raw Data Processing"
        RawData["Raw Dataset Files"] --> Converter["Dataset Converter"]
        Converter --> TFRecords["TFRecord Files"]
    end

    subgraph "Task System"
        TFRecords --> TaskRegistration["Task Registration"]
        TaskRegistration --> DataSource["TFExampleDataSource"]
        DataSource --> Preprocessors["Standard Preprocessors"]
        Preprocessors --> ModelReady["Model-Ready Data"]
    end

    subgraph "Training and Evaluation"
        ModelReady --> TrainingLoop["T5X Training Loop"]
        TrainingLoop --> ModelOutputs["Model Outputs"]
        ModelOutputs --> PostprocessFn["Postprocess Function"]
        PostprocessFn --> MetricFns["Metric Functions"]
    end

    class TFRecords,TaskRegistration,Preprocessors,PostprocessFn emphasis
```

Sources: [pix2struct/tasks.py:59-83](), [README.md:38-56]()

## Task System Integration with Preprocessing

The Task System integrates with preprocessing pipelines that convert raw datasets into the standardized TFRecord format:

```mermaid
graph TD
    subgraph "Data Preprocessing"
        RawData["Raw Dataset"] --> Converter["Dataset Converter"]
        RicoImages["RICO Images Repository"] --> Converter
        Converter --> TFRecords["TFRecord Files"]
    end

    subgraph "Task System"
        TFRecords --> add_pix2struct_task["add_pix2struct_task()"]
        add_pix2struct_task --> TaskRegistry["SeqIO TaskRegistry"]
    end

    subgraph "Usage"
        TaskRegistry --> TrainingCommand["T5X Training Command"]
        TaskRegistry --> EvalCommand["T5X Eval Command"]
        TaskRegistry --> InferenceUtils["inference_utils.py"]
    end

    class Converter,add_pix2struct_task,TaskRegistry emphasis
```

Sources: [pix2struct/tasks.py:59-83](), [README.md:38-56](), [pix2struct/preprocessing/convert_refexp.py:46-137]()

## Usage Examples

The Task System is used in various scenarios:

### Training

```bash
python -m t5x.train \
  --gin_search_paths="pix2struct/configs" \
  --gin_file="models/pix2struct.gin" \
  --gin_file="runs/train.gin" \
  --gin_file="sizes/base.gin" \
  --gin_file="optimizers/adafactor.gin" \
  --gin_file="schedules/screen2words.gin" \
  --gin_file="init/pix2struct_base_init.gin" \
  --gin.MIXTURE_OR_TASK_NAME="'screen2words'" \
  --gin.MODEL_DIR="'$PIX2STRUCT_DIR/experiments/screen2words_base'" \
  --gin.TASK_FEATURE_LENGTHS="{'inputs': 4096, 'targets': 128}" \
  --gin.BATCH_SIZE=32
```

Sources: [README.md:333-344]()

### Evaluation

```bash
python -m t5x.eval \
  --gin_search_paths="pix2struct/configs" \
  --gin_file="models/pix2struct.gin" \
  --gin_file="runs/eval.gin" \
  --gin_file="sizes/base.gin" \
  --gin.MIXTURE_OR_TASK_NAME="'screen2words'" \
  --gin.CHECKPOINT_PATH="'$PIX2STRUCT_DIR/experiments/screen2words_base/checkpoint_286600'" \
  --gin.EVAL_OUTPUT_DIR="'$PIX2STRUCT_DIR/experiments/test_exp/test_eval'" \
  --gin.EVAL_SPLIT="'test'" \
  --gin.TASK_FEATURE_LENGTHS="{'inputs': 4096, 'targets': 128}" \
  --gin.BATCH_SIZE=32
```

Sources: [README.md:353-364]()

## Conclusion

The Pix2Struct Task System provides a standardized way to define, register, and configure tasks for visual language understanding. It ensures that diverse datasets can be processed through a common pipeline, enabling consistent training, evaluation, and inference across different visual understanding tasks.

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pix2struct/configs/runs/inference.gin](pix2struct/configs/runs/inference.gin)
- [pix2struct/demo.py](pix2struct/demo.py)
- [pix2struct/demo_utils.py](pix2struct/demo_utils.py)
- [pix2struct/example_inference.py](pix2struct/example_inference.py)
- [pix2struct/inference_utils.py](pix2struct/inference_utils.py)
- [pix2struct/web/static/style.css](pix2struct/web/static/style.css)
- [pix2struct/web/templates/demo_screenshot.html](pix2struct/web/templates/demo_screenshot.html)

</details>



## Purpose and Scope

The Inference System in Pix2Struct provides functionality for using trained models to make predictions on images. This system handles loading model checkpoints, applying preprocessing, and serving inference capabilities through both command-line and web interfaces. The system focuses on extracting structured text from images, with optional support for answering questions about image content.

For information about using web and command-line demo applications, see [Demo Applications](#5.1).

Sources: [pix2struct/inference_utils.py:15-26](), [pix2struct/demo.py:15-19](), [pix2struct/example_inference.py:15-16]()

## System Architecture

The Inference System consists of several components working together to provide inference capabilities. The diagram below illustrates the high-level architecture:

```mermaid
graph TD
    subgraph "Inference Core"
        InferenceUtils["inference_utils.py<br/>get_inference_fns()"]
        ModelCheckpoint[("Model Checkpoint")]
        Tasks["SeqIO Tasks"]
        InferenceFunctions["Inference Functions<br/>{predict, intermediates}"]
    end
    
    subgraph "User Interfaces"
        WebDemo["demo.py<br/>ScreenshotHandler"]
        CLI["example_inference.py"]
    end
    
    subgraph "Utilities"
        DemoUtils["demo_utils.py<br/>{maybe_add_question, apply_single_inference}"]
        GinConfig["Gin Configuration<br/>runs/inference.gin"]
    end
    
    ModelCheckpoint --> InferenceUtils
    Tasks --> InferenceUtils
    GinConfig --> InferenceUtils
    GinConfig --> WebDemo
    GinConfig --> CLI
    
    InferenceUtils --> InferenceFunctions
    InferenceFunctions --> WebDemo
    InferenceFunctions --> CLI
    DemoUtils --> WebDemo
    DemoUtils --> CLI
    
    User(["User"]) --> WebDemo
    User --> CLI
```

The Inference System loads model checkpoints and provides inference functions through `inference_utils.py`. These functions can be accessed through either a web-based interface (`demo.py`) or a command-line interface (`example_inference.py`). Both interfaces use utilities from `demo_utils.py` for preprocessing inputs.

Sources: [pix2struct/inference_utils.py:26-95](), [pix2struct/demo.py:19-108](), [pix2struct/example_inference.py:16-51](), [pix2struct/demo_utils.py:15-43]()

## Core Inference Utilities

The main entry point for the inference system is the `get_inference_fns` function in `inference_utils.py`. This function loads a trained model from a checkpoint and provides functions for running inference.

```mermaid
flowchart TD
    A["get_inference_fns()"] --> B["Load SeqIO Task"]
    A --> C["Create Feature Converter"]
    B --> D["Initialize Train State"]
    C --> D
    D --> E["Restore from Checkpoint"]
    E --> F["Create Inference Functions"]
    F --> G["Return {predict, intermediates}"]
    
    subgraph "Input Parameters"
        Task["task_name"]
        BatchSize["batch_size"]
        SeqLength["sequence_length"]
        Model["model"]
        CheckpointPath["checkpoint_path"]
        Partitioner["partitioner"]
    end
    
    Task --> A
    BatchSize --> A
    SeqLength --> A
    Model --> A
    CheckpointPath --> A
    Partitioner --> A
```

The `get_inference_fns` function performs the following steps:

1. Loads the specified SeqIO task
2. Creates a feature converter for processing input data
3. Initializes the model's training state
4. Restores the model parameters from the checkpoint
5. Creates JIT-compiled functions for prediction and scoring
6. Returns a dictionary with the inference functions:
   - `predict`: Generates model predictions as decoded text
   - `intermediates`: Returns intermediate model states during inference

These functions accept a TensorFlow dataset as input and return an iterable of results.

Sources: [pix2struct/inference_utils.py:26-95]()

## Inference Interfaces

The Inference System provides two interfaces for users to interact with trained models:

### Web Demo Interface

The web demo in `demo.py` provides a user-friendly interface for uploading images, optionally providing questions, and viewing the model's predictions.

```mermaid
sequenceDiagram
    actor User
    participant WebUI as "Web UI<br/>(demo.py)"
    participant DemoUtils as "demo_utils.py"
    participant Inference as "inference_utils.py"
    
    User->>WebUI: Upload image
    User->>WebUI: Enter question (optional)
    WebUI->>DemoUtils: maybe_add_question()
    DemoUtils->>DemoUtils: Render question on image (if provided)
    WebUI->>DemoUtils: apply_single_inference()
    DemoUtils->>Inference: Call predict_fn with image
    Inference->>DemoUtils: Return prediction
    DemoUtils->>WebUI: Return prediction
    WebUI->>User: Display image and prediction
```

The web demo is implemented using Tornado and provides a simple HTML interface. Users can upload an image, optionally enter a question, and submit the form. The image is processed using `demo_utils.py` to add the question as a header (if provided), and the model generates a prediction that is displayed alongside the image.

Sources: [pix2struct/demo.py:19-108](), [pix2struct/web/templates/demo_screenshot.html:1-56](), [pix2struct/web/static/style.css:1-16]()

### Command-Line Interface

The command-line interface in `example_inference.py` provides a simple way to run inference on an image file with an optional text query.

```mermaid
flowchart TD
    A["example_inference.py"] --> B["Parse command-line arguments"]
    B --> C["Load Gin configuration"]
    C --> D["Get inference functions"]
    D --> E["Read image file"]
    E --> F["Add question (if provided)"]
    F --> G["Run inference"]
    G --> H["Print prediction"]
    
    subgraph "Command-Line Arguments"
        GinFile["--gin_file"]
        GinBindings["--gin_bindings"]
        GinSearchPaths["--gin_search_paths"]
        Image["--image"]
        Text["--text"]
    end
    
    GinFile --> B
    GinBindings --> B
    GinSearchPaths --> B
    Image --> E
    Text --> F
```

The command-line interface provides a simple way to:

1. Specify configuration through Gin files and bindings
2. Point to an image file for inference
3. Optionally provide a text query (e.g., a question about the image)
4. Get the model's prediction as console output

Sources: [pix2struct/example_inference.py:16-51]()

## Preprocessing for Inference

Before running inference, images and optional questions need to be processed to match the format expected by the model. The `demo_utils.py` module provides two key functions for this purpose:

1. `maybe_add_question`: If a question is provided, this function renders it as a header on the image.

2. `apply_single_inference`: Wraps an image in a TensorFlow dataset format expected by the inference functions.

```mermaid
flowchart TD
    A["maybe_add_question()"] --> B{Question provided?}
    B -->|Yes| C["Open image with PIL"]
    C --> D["Render question as header"]
    D --> E["Convert to bytes"]
    B -->|No| F["Return original image bytes"]
    E --> G["Return modified image bytes"]
    
    H["apply_single_inference()"] --> I["Create TF dataset with image"]
    I --> J["Call inference function"]
    J --> K["Return first result"]
```

The `maybe_add_question` function uses `preprocessing_utils.render_header` to add the question text to the top of the image. This allows the model to process the question and image together, enabling visual question answering capabilities.

Sources: [pix2struct/demo_utils.py:15-43]()

## Configuration System

The Inference System uses Gin for configuration, allowing flexible experimentation without code changes. The key configuration file for inference is `runs/inference.gin`.

| Configuration Parameter | Description |
|-------------------------|-------------|
| `TASK_FEATURE_LENGTHS`  | Dictionary specifying maximum sequence lengths for input features |
| `BATCH_SIZE`            | Number of examples processed at once |
| `CHECKPOINT_PATH`       | Path to the trained model checkpoint |
| `MIXTURE_OR_TASK_NAME`  | Name of the SeqIO task or mixture for inference |
| `MODEL`                 | The model architecture to use |

The Gin configuration system integrates with both the web demo and command-line interface, allowing users to specify different models, tasks, and parameters without changing code.

Example configuration usage:

```
inference_utils.get_inference_fns:
  task_name = %MIXTURE_OR_TASK_NAME
  batch_size = %BATCH_SIZE
  sequence_length = %TASK_FEATURE_LENGTHS
  model = %MODEL
  checkpoint_path = %CHECKPOINT_PATH
  partitioner = @partitioning.PjitPartitioner()
```

Sources: [pix2struct/configs/runs/inference.gin:1-21](), [pix2struct/demo.py:34-37](), [pix2struct/example_inference.py:23-25]()

## Inference Flow Example

The following example illustrates a typical inference flow using the command-line interface:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "example_inference.py"
    participant GinConfig as "inference.gin"
    participant Utils as "inference_utils.py"
    participant DemoUtils as "demo_utils.py"
    participant Model as "Loaded Model"
    
    User->>CLI: Run with image path and question
    CLI->>GinConfig: Load configuration
    CLI->>Utils: get_inference_fns_using_gin()
    Utils->>Model: Load checkpoint
    Utils->>CLI: Return predict_fn
    CLI->>CLI: Read image file
    CLI->>DemoUtils: maybe_add_question()
    DemoUtils->>CLI: Return processed image
    CLI->>DemoUtils: apply_single_inference()
    DemoUtils->>Model: Run inference
    Model->>DemoUtils: Return prediction
    DemoUtils->>CLI: Return prediction
    CLI->>User: Print prediction
```

This flow demonstrates how the various components of the Inference System work together to process an image, apply a model, and return predictions.

Sources: [pix2struct/example_inference.py:32-48](), [pix2struct/inference_utils.py:26-95](), [pix2struct/demo_utils.py:15-43]()

---

# Page: Demo Applications

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pix2struct/configs/runs/inference.gin](pix2struct/configs/runs/inference.gin)
- [pix2struct/demo.py](pix2struct/demo.py)
- [pix2struct/demo_utils.py](pix2struct/demo_utils.py)
- [pix2struct/example_inference.py](pix2struct/example_inference.py)
- [pix2struct/inference_utils.py](pix2struct/inference_utils.py)
- [pix2struct/preprocessing/convert_refexp.py](pix2struct/preprocessing/convert_refexp.py)
- [pix2struct/web/static/style.css](pix2struct/web/static/style.css)
- [pix2struct/web/templates/demo_screenshot.html](pix2struct/web/templates/demo_screenshot.html)

</details>



This document describes the demo applications provided in the Pix2Struct repository. These applications allow users to interact with trained Pix2Struct models through both command-line and web-based interfaces. The demos enable users to upload images (screenshots, charts, documents, etc.) and optionally provide text prompts (such as questions) to generate model predictions.

For information about the underlying inference system, see [Inference System](#5).

## Overview

The Pix2Struct repository provides two demo applications:

1. **Command-line Interface (CLI)**: A simple script for running inference on a single image with optional text prompt
2. **Web-based Demo**: An interactive web application that allows users to upload images and enter text prompts

Both demos leverage the same underlying inference utilities and model checkpoint handling, providing different interfaces to the same functionality.

### Demo Applications Architecture

```mermaid
graph TD
    subgraph "User Interfaces"
        WebDemo["demo.py\nTornado Web Server"]
        CLI["example_inference.py\nCommand-Line Interface"]
    end
    
    subgraph "Shared Utilities"
        DemoUtils["demo_utils.py\n- maybe_add_question()\n- apply_single_inference()"]
        InferenceUtils["inference_utils.py\n- get_inference_fns()"]
    end
    
    subgraph "Model & Configuration"
        Checkpoint["Model Checkpoint"]
        GinConfig["Gin Configuration\nruns/inference.gin"]
    end
    
    subgraph "Web Resources"
        HTMLTemplate["demo_screenshot.html"]
        CSSStyles["style.css"]
    end
    
    User(("User")) --> WebDemo
    User --> CLI
    
    WebDemo --> DemoUtils
    CLI --> DemoUtils
    DemoUtils --> InferenceUtils
    InferenceUtils --> Checkpoint
    GinConfig --> InferenceUtils
    
    WebDemo --> HTMLTemplate
    HTMLTemplate --> CSSStyles
    
    class WebDemo,CLI,DemoUtils,InferenceUtils emphasis
```

Sources: [pix2struct/demo.py](), [pix2struct/example_inference.py](), [pix2struct/demo_utils.py](), [pix2struct/inference_utils.py]()

## Command-line Demo

The command-line demo (`example_inference.py`) provides a straightforward way to run inference on a single image file.

### Usage

```
python -m pix2struct.example_inference \
  --gin_search_paths="pix2struct/configs" \
  --gin_file=models/pix2struct.gin \
  --gin_file=runs/inference.gin \
  --gin_file=sizes/base.gin \
  --gin.MIXTURE_OR_TASK_NAME="'placeholder_pix2struct'" \
  --gin.TASK_FEATURE_LENGTHS="{'inputs': 2048, 'targets': 128}" \
  --gin.BATCH_SIZE=1 \
  --gin.CHECKPOINT_PATH="'path/to/checkpoint'" \
  --image=/path/to/image.jpg \
  --text="Optional question or prompt"
```

### Implementation

The CLI demo follows this execution flow:

1. Parse command-line arguments and Gin configuration
2. Load the model checkpoint via `get_inference_fns_using_gin()`
3. Read the image file as bytes
4. If text is provided, render it onto the image using `maybe_add_question()`
5. Run inference using `apply_single_inference()` and print the result

```mermaid
sequenceDiagram
    participant User
    participant CLI as "example_inference.py"
    participant Utils as "demo_utils.py"
    participant Inference as "inference_utils.py"
    participant Model as "Pix2Struct Model"
    
    User->>CLI: Run with image path and optional text
    CLI->>Inference: Call get_inference_fns()
    Inference->>Model: Load model checkpoint
    Inference-->>CLI: Return inference functions
    CLI->>Utils: Call maybe_add_question()
    Note over Utils: Add text to image if provided
    Utils-->>CLI: Return processed image
    CLI->>Utils: Call apply_single_inference()
    Utils->>Inference: Run prediction function
    Inference->>Model: Forward pass through model
    Model-->>Inference: Generate text prediction
    Inference-->>Utils: Return prediction
    Utils-->>CLI: Return prediction
    CLI->>User: Print prediction result
```

Sources: [pix2struct/example_inference.py](), [pix2struct/demo_utils.py:37-43]()

## Web-based Demo

The web-based demo (`demo.py`) provides an interactive interface for users to upload images and optionally provide text prompts.

### User Interface

The web interface includes:
- A form for uploading images (screenshots, charts, documents, etc.)
- A text field for entering questions or prompts (optional)
- A display area showing the uploaded image and the model's prediction

### Implementation

The web demo is built using:
- **Tornado**: Web server framework
- **Jinja2**: HTML templating engine
- **WSGI**: Web Server Gateway Interface for Python

The main handler (`ScreenshotHandler`) processes both GET and POST requests:
- GET: Displays the initial form
- POST: Processes uploaded image and optional question, runs inference, and displays results

```mermaid
graph TD
    subgraph "Web Demo Components"
        MainHandler["ScreenshotHandler"]
        StaticHandler["StaticFileHandler"]
        Templates["Jinja2 Templates\ndemo_screenshot.html"]
        Static["Static Files\nstyle.css"]
    end
    
    subgraph "Request Processing"
        ParseRequest["Parse Request\nFile Upload + Question"]
        ProcessImage["Process Image\nmaybe_add_question()"]
        RunInference["Run Inference\napply_single_inference()"]
        RenderResponse["Render Template\nWith Image + Prediction"]
    end
    
    User(("User")) -->|"HTTP Request"| MainHandler
    User -->|"Static Assets Request"| StaticHandler
    
    MainHandler -->|"GET/POST"| ParseRequest
    ParseRequest --> ProcessImage
    ProcessImage --> RunInference
    RunInference --> RenderResponse
    RenderResponse -->|"Uses"| Templates
    StaticHandler -->|"Serves"| Static
    
    RenderResponse -->|"HTTP Response"| User
    
    class MainHandler,ParseRequest,RunInference emphasis
```

Sources: [pix2struct/demo.py:43-77](), [pix2struct/web/templates/demo_screenshot.html](), [pix2struct/web/static/style.css]()

### Running the Web Demo

To start the web demo server:

```
python -m pix2struct.demo \
  --gin_search_paths="pix2struct/configs" \
  --gin_file=models/pix2struct.gin \
  --gin_file=runs/inference.gin \
  --gin_file=sizes/base.gin \
  --gin.MIXTURE_OR_TASK_NAME="'placeholder_pix2struct'" \
  --gin.TASK_FEATURE_LENGTHS="{'inputs': 2048, 'targets': 128}" \
  --gin.BATCH_SIZE=1 \
  --gin.CHECKPOINT_PATH="'path/to/checkpoint'" \
  --port=8080
```

Once started, the web demo can be accessed at `localhost:8080` (or the specified port).

Sources: [pix2struct/demo.py:80-108](), [README.md:430-438]()

## Shared Utilities

Both demo applications share common utilities for processing images and performing inference.

### Key Utility Functions

| Function | Module | Purpose | 
|----------|--------|---------|
| `maybe_add_question()` | `demo_utils.py` | Adds a text prompt as a header to an input image |
| `apply_single_inference()` | `demo_utils.py` | Applies inference to a single image |
| `get_inference_fns()` | `inference_utils.py` | Creates inference functions from model checkpoint |

### Inference Process

The inference process follows these steps:

1. **Model Loading**: `get_inference_fns()` loads a trained model from a checkpoint and initializes the required functions
2. **Image Preprocessing**:
   - If there's a question/prompt, it's rendered onto the image using `maybe_add_question()`
   - The image is converted to bytes for input to the model
3. **Inference**: `apply_single_inference()` creates a TensorFlow dataset with a single example and applies the inference function
4. **Result Handling**: The model prediction is converted to text and displayed to the user

```mermaid
graph LR
    subgraph "Inference Flow"
        LoadModel["Load Model\nget_inference_fns()"]
        ProcessImage["Process Image\nmaybe_add_question()"]
        CreateDataset["Create TF Dataset\napply_single_inference()"]
        RunModel["Run Model Prediction"]
        DecodeOutput["Decode Output Tokens"]
    end
    
    LoadModel --> ProcessImage
    ProcessImage --> CreateDataset
    CreateDataset --> RunModel
    RunModel --> DecodeOutput
    
    CheckpointPath["Checkpoint Path"] --> LoadModel
    ImageBytes["Image Bytes"] --> ProcessImage
    Question["Optional Question"] --> ProcessImage
    
    class LoadModel,RunModel,DecodeOutput emphasis
```

Sources: [pix2struct/demo_utils.py](), [pix2struct/inference_utils.py:26-95]()

## Configuration System

Both demo applications use Gin for configuration, which provides a flexible way to specify model parameters without changing the code.

### Key Configuration Parameters

| Parameter | Description | 
|-----------|-------------|
| `MIXTURE_OR_TASK_NAME` | Name of the task (e.g., `"placeholder_pix2struct"`) |
| `CHECKPOINT_PATH` | Path to the model checkpoint |
| `TASK_FEATURE_LENGTHS` | Dictionary specifying input and output lengths |
| `BATCH_SIZE` | Batch size for inference (typically 1 for demos) |

### Configuration Files

The demos use several Gin configuration files:
- `models/pix2struct.gin`: Defines the model architecture
- `runs/inference.gin`: Configures the inference process
- `sizes/*.gin`: Specifies model size (base, large, etc.)

Sources: [pix2struct/configs/runs/inference.gin](), [README.md:430-438]()

## Available Checkpoints

The README lists several finetuned checkpoints that can be used with the demo applications:

| Task | Base Model Checkpoint Path | Large Model Checkpoint Path |
|------|----------------------------|----------------------------|
| TextCaps | `gs://pix2struct-data/textcaps_base/checkpoint_280400` | `gs://pix2struct-data/textcaps_large/checkpoint_180600` |
| ChartQA | `gs://pix2struct-data/chartqa_base/checkpoint_287600` | `gs://pix2struct-data/charqa_large/checkpoint_182600` |
| WidgetCaptioning | `gs://pix2struct-data/widget_captioning_base/checkpoint_281600` | `gs://pix2struct-data/widget_captioning_large/checkpoint_181600` |
| Screen2Words | `gs://pix2struct-data/screen2words_base/checkpoint_282600` | `gs://pix2struct-data/screen2words_large/checkpoint_183000` |
| RefExp | `gs://pix2struct-data/refexp_base/checkpoint_290000` | `gs://pix2struct-data/refexp_large/checkpoint_187800` |
| DocVQA | `gs://pix2struct-data/docvqa_base/checkpoint_284400` | `gs://pix2struct-data/docvqa_large/checkpoint_184000` |
| InfographicVQA | `gs://pix2struct-data/infographicvqa_base/checkpoint_284000` | `gs://pix2struct-data/infographicvqa_large/checkpoint_182000` |
| OCR-VQA | `gs://pix2struct-data/ocrvqa_base/checkpoint_290000` | `gs://pix2struct-data/ocrvqa_large/checkpoint_188400` |
| AI2D | `gs://pix2struct-data/ai2d_base/checkpoint_284400` | `gs://pix2struct-data/ai2d_large/checkpoint_184000` |

Different checkpoints are specialized for different tasks. For example, TextCaps checkpoints are trained for image captioning while ChartQA checkpoints are optimized for answering questions about charts.

Sources: [README.md:366-382]()

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pix2struct/metrics.py](pix2struct/metrics.py)
- [pix2struct/metrics_test.py](pix2struct/metrics_test.py)
- [pix2struct/models_test.py](pix2struct/models_test.py)
- [pix2struct/preprocessing/convert_refexp.py](pix2struct/preprocessing/convert_refexp.py)

</details>



This document outlines the process of training and evaluating Pix2Struct models. It covers the training pipeline, evaluation metrics, available checkpoints, and instructions for running training and evaluation commands. For information about using pretrained models for inference, see the [Inference System](#5).

## Training Pipeline Overview

Pix2Struct implements training as a lightweight wrapper around the [T5X](https://github.com/google-research/t5x) library, which handles the core training loop. The pipeline follows a standard machine learning workflow with training steps interleaved with evaluations on a validation set.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        Config["Gin Configuration Files"] --> Train["t5x.train"]
        Dataset["Preprocessed TFRecord Data"] --> Train
        Train --> Checkpoint["Model Checkpoints"]
        Train -- "Validation Metrics" --> EarlyStop["Early Stopping Logic"]
        EarlyStop -- "Controls" --> Train
    end

    Checkpoint --> Eval["t5x.eval"]
    Dataset --> Eval
    Eval --> Metrics["Evaluation Metrics"]
```

Sources: [README.md:299-345]()

## Training Configuration

The training process is highly configurable using Gin configuration files located in the `configs/` directory. These files specify model architecture, size, optimization parameters, and other training settings.

Key configuration files for training include:
- `models/pix2struct.gin`: Defines the model architecture
- `runs/train.gin`: Configuration for the training loop
- `sizes/*.gin`: Specifies model sizes (tiny, base, large)
- `optimizers/*.gin`: Defines optimization algorithms (e.g., Adafactor)
- `schedules/*.gin`: Sets learning rate schedules
- `init/*.gin`: Specifies weight initialization methods (e.g., from pretrained checkpoints)

```mermaid
flowchart TD
    subgraph "Configuration System"
        ModelConfig["models/pix2struct.gin"] -- "Defines" --> Architecture["Model Architecture"]
        RunConfig["runs/train.gin"] -- "Configures" --> TrainLoop["Training Loop"]
        SizeConfig["sizes/base.gin"] -- "Sets" --> ModelSize["Model Parameters"]
        OptimizerConfig["optimizers/adafactor.gin"] -- "Controls" --> Optimization["Optimization Process"]
        ScheduleConfig["schedules/*.gin"] -- "Defines" --> LRSchedule["Learning Rate Schedule"]
        InitConfig["init/*.gin"] -- "Specifies" --> Initialization["Weight Initialization"]
    end

    Architecture --> Train["Training Command"]
    TrainLoop --> Train
    ModelSize --> Train
    Optimization --> Train
    LRSchedule --> Train
    Initialization --> Train
```

Sources: [README.md:332-344](), [models_test.py:30-36]()

## Running Training

To run a training job, use the `t5x.train` command with appropriate Gin configurations. The following example shows how to finetune a pretrained base Pix2Struct model on the Screen2Words dataset:

```
python -m t5x.train \
  --gin_search_paths="pix2struct/configs" \
  --gin_file="models/pix2struct.gin" \
  --gin_file="runs/train.gin" \
  --gin_file="sizes/base.gin" \
  --gin_file="optimizers/adafactor.gin" \
  --gin_file="schedules/screen2words.gin" \
  --gin_file="init/pix2struct_base_init.gin" \
  --gin.MIXTURE_OR_TASK_NAME="'screen2words'" \
  --gin.MODEL_DIR="'$PIX2STRUCT_DIR/experiments/screen2words_base'" \
  --gin.TASK_FEATURE_LENGTHS="{'inputs': 4096, 'targets': 128}" \
  --gin.BATCH_SIZE=32
```

This command:
1. Specifies the model architecture (`models/pix2struct.gin`)
2. Sets the training configuration (`runs/train.gin`)
3. Selects the model size (`sizes/base.gin`)
4. Configures the optimizer (`optimizers/adafactor.gin`)
5. Sets the learning rate schedule (`schedules/screen2words.gin`)
6. Initializes from a pretrained checkpoint (`init/pix2struct_base_init.gin`)
7. Specifies the task name (`screen2words`)
8. Sets the output directory for model checkpoints
9. Defines input and target sequence lengths
10. Sets the batch size

Sources: [README.md:332-344](), [models_test.py:37-42]()

## Evaluation Process

Evaluation in Pix2Struct is performed using the `t5x.eval` command, which assesses model performance on a specified split (typically the test set). The evaluation process loads a trained checkpoint and computes various metrics to measure performance.

```mermaid
flowchart LR
    subgraph "Evaluation System"
        Checkpoint["Model Checkpoint"] --> Eval["t5x.eval"]
        TestData["Test Dataset"] --> Eval
        Eval --> MetricsCalc["metrics.py"]
        MetricsCalc --> Results["Evaluation Results"]
    end

    subgraph "Available Metrics"
        EM["Exact Match"]
        ANLS["ANLS (DocVQA)"]
        Relaxed["Relaxed Accuracy"]
        CIDEr["CIDEr Score"]
        Ranking["Instance Ranking"]
    end

    MetricsCalc --> EM
    MetricsCalc --> ANLS
    MetricsCalc --> Relaxed
    MetricsCalc --> CIDEr
    MetricsCalc --> Ranking
```

Sources: [README.md:348-363](), [metrics.py:15-151]()

## Evaluation Metrics

Pix2Struct employs a variety of evaluation metrics tailored to different tasks:

| Metric | Description | Use Case |
|--------|-------------|----------|
| Exact Match | Percentage of predictions that exactly match one of the targets | General text generation |
| ANLS | Average Normalized Levenshtein Similarity | Document VQA tasks |
| Relaxed Accuracy | Allows minor inaccuracy (±5%) for numeric answers | Chart QA, numeric answers |
| CIDEr | Consensus-based Image Description Evaluation | Image captioning tasks |
| Instance Ranking | Accuracy of ranking instances within a group | UI element reference |

These metrics are implemented in the `metrics.py` file, with the main function `pix2struct_metrics` combining multiple metrics into a single evaluation dictionary.

Sources: [metrics.py:15-151](), [metrics_test.py:90-118]()

### ANLS Metric

The ANLS (Average Normalized Levenshtein Similarity) metric is particularly important for document visual question answering tasks. It calculates a normalized edit distance between the prediction and target, with a threshold parameter θ (set to 0.5 for DocVQA):

```
ANLS = 1 - (edit_distance / max(len(target), len(prediction))) if normalized_ld < θ else 0
```

Where edit_distance is the Levenshtein distance between the target and prediction strings.

Sources: [metrics.py:58-78]()

### Instance Ranking Metrics

For tasks like UI element reference (RefExp), where the model must identify the correct element from multiple candidates, instance ranking metrics are used. These measure whether the model correctly ranks the true instance highest among a group:

```mermaid
flowchart TD
    subgraph "Instance Ranking Evaluation"
        Candidates["Multiple UI Element Candidates"] --> Model["Pix2Struct Model"]
        Model --> Scores["Prediction + Confidence Scores"]
        Scores --> Ranking["Ranking Function"]
        Ranking --> HighestRanked["Highest Ranked Element"]
        HighestRanked --> Comparison["Compare with Ground Truth"]
        Comparison --> Accuracy["Group Accuracy"]
    end
```

Sources: [metrics.py:153-203](), [metrics_test.py:22-88](), [preprocessing/convert_refexp.py:44-114]()

## Running Evaluation

To evaluate a trained model, use the `t5x.eval` command with the appropriate checkpoint path. For example:

```
python -m t5x.eval \
  --gin_search_paths="pix2struct/configs" \
  --gin_file="models/pix2struct.gin" \
  --gin_file="runs/eval.gin" \
  --gin_file="sizes/base.gin" \
  --gin.MIXTURE_OR_TASK_NAME="'screen2words'" \
  --gin.CHECKPOINT_PATH="'$PIX2STRUCT_DIR/experiments/screen2words_base/checkpoint_286600'" \
  --gin.EVAL_OUTPUT_DIR="'$PIX2STRUCT_DIR/experiments/test_exp/test_eval'" \
  --gin.EVAL_SPLIT="'test'" \
  --gin.TASK_FEATURE_LENGTHS="{'inputs': 4096, 'targets': 128}" \
  --gin.BATCH_SIZE=32
```

This command:
1. Loads the model architecture and size configurations
2. Specifies the evaluation configuration
3. Identifies the dataset to evaluate on
4. Points to the checkpoint path to load model weights
5. Sets the output directory for evaluation results
6. Specifies the split to evaluate on (test)
7. Defines input and target sequence lengths
8. Sets the batch size for evaluation

Sources: [README.md:348-363]()

## Available Checkpoints

Pix2Struct provides both pretrained and finetuned checkpoints for various tasks.

### Finetuned Checkpoints

The following table shows the available finetuned checkpoints for both base and large model sizes:

| Task | Base Model Checkpoint | Large Model Checkpoint |
|------|------------------------|------------------------|
| TextCaps | `gs://pix2struct-data/textcaps_base/checkpoint_280400` | `gs://pix2struct-data/textcaps_large/checkpoint_180600` |
| ChartQA | `gs://pix2struct-data/chartqa_base/checkpoint_287600` | `gs://pix2struct-data/charqa_large/checkpoint_182600` |
| WidgetCaptioning | `gs://pix2struct-data/widget_captioning_base/checkpoint_281600` | `gs://pix2struct-data/widget_captioning_large/checkpoint_181600` |
| Screen2Words | `gs://pix2struct-data/screen2words_base/checkpoint_282600` | `gs://pix2struct-data/screen2words_large/checkpoint_183000` |
| RefExp | `gs://pix2struct-data/refexp_base/checkpoint_290000` | `gs://pix2struct-data/refexp_large/checkpoint_187800` |
| DocVQA | `gs://pix2struct-data/docvqa_base/checkpoint_284400` | `gs://pix2struct-data/docvqa_large/checkpoint_184000` |
| InfographicVQA | `gs://pix2struct-data/infographicvqa_base/checkpoint_284000` | `gs://pix2struct-data/infographicvqa_large/checkpoint_182000` |
| OCR-VQA | `gs://pix2struct-data/ocrvqa_base/checkpoint_290000` | `gs://pix2struct-data/ocrvqa_large/checkpoint_188400` |
| AI2D | `gs://pix2struct-data/ai2d_base/checkpoint_284400` | `gs://pix2struct-data/ai2d_large/checkpoint_184000` |

These checkpoints can be used for evaluation or as starting points for further finetuning. When using these checkpoints, ensure that the size configuration (`sizes/base.gin` or `sizes/large.gin`) matches the checkpoint size.

Sources: [README.md:366-385]()

## Training Environment

Pix2Struct training is designed to run on TPU hardware. Google Cloud TPU VMs are recommended for training larger models.

```mermaid
flowchart TD
    subgraph "Training Environment Setup"
        CreateTPU["Create TPU VM"] --> InstallEnv["Install Pix2Struct"]
        InstallEnv --> ConfigureGCS["Configure GCS Access"]
        ConfigureGCS --> RunTraining["Run Training Command"]
        RunTraining --> MonitorMetrics["Monitor Training Metrics"]
        MonitorMetrics --> Checkpoint["Save Checkpoints"]
        Checkpoint --> Evaluate["Run Evaluation"]
    end
```

To set up a TPU for training:

1. Create a TPU VM:
   ```
   TPU_TYPE=v3-8
   TPU_NAME=pix2struct-$TPU_TYPE
   TPU_ZONE=europe-west4-a
   gcloud compute tpus tpu-vm create $TPU_NAME \
     --zone=$TPU_ZONE \
     --accelerator-type=$TPU_TYPE \
     --version=tpu-vm-base
   gcloud compute tpus tpu-vm ssh $TPU_NAME --zone=$TPU_ZONE
   ```

2. Install the Pix2Struct package as described in the [Installation](#1.1) page.

3. Run the training command as described in the "Running Training" section.

4. When done, clean up the TPU VM:
   ```
   gcloud compute tpus tpu-vm delete $TPU_NAME --zone=$TPU_ZONE
   ```

Sources: [README.md:307-321](), [README.md:442-446]()

## Testing the Training Pipeline

For development purposes, you can test the training pipeline with minimal resources using the `ModelsTest` in `models_test.py`. This test initializes a tiny model and runs a single training step to verify that the training pipeline is functioning correctly.

The test:
1. Loads the model configuration from `models/pix2struct.gin`
2. Initializes a small model with random weights
3. Creates a trainer with a single batch
4. Runs one training step

This test can be useful for verifying changes to the model architecture or training pipeline without requiring extensive computational resources.

Sources: [models_test.py:25-80]()

## Conclusion

Training and evaluating Pix2Struct models involves configuring the model architecture, size, and training parameters using Gin configuration files, then using the T5X library's training and evaluation commands. The system provides a flexible framework for experimenting with different model configurations and finetuning for various visual language understanding tasks.

For using trained models in applications, refer to the [Inference System](#5) documentation, which explains how to load trained checkpoints and perform inference on new images.

---

# Page: Transfer Learning

# Transfer Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pix2struct/preprocessing/convert_refexp.py](pix2struct/preprocessing/convert_refexp.py)
- [pix2struct/transfer_utils.py](pix2struct/transfer_utils.py)

</details>



This page documents the transfer learning capabilities in Pix2Struct, explaining how to leverage pretrained models for downstream tasks. Pix2Struct provides utilities and workflows for efficiently transferring knowledge from pretrained checkpoints to new target tasks, allowing you to benefit from models already trained on large datasets.

## Overview

Transfer learning in Pix2Struct enables you to:

1. Use pretrained Base and Large models as starting points for new tasks
2. Configure custom learning rate schedules for effective knowledge transfer
3. Specify which parts of a pretrained model to restore
4. Fine-tune models on task-specific datasets

The transfer learning workflow connects pretrained models to downstream tasks through a configurable pipeline that manages checkpoint restoration and training optimization.

```mermaid
flowchart LR
    PretrainedModel["Pretrained Model\n(Base/Large)"] --> TransferConfig["Transfer Configuration"]
    TransferConfig --> Finetuning["Finetuning Process"]
    TaskData["Task-Specific Dataset"] --> Finetuning
    Finetuning --> FinetuneModel["Finetuned Model"]
    
    subgraph "Transfer Configuration Components"
        RestoreConfig["TransferRestoreCheckpointConfig"]
        LRSchedule["Learning Rate Schedule"]
        InitConfig["Initialization Config"]
    end
    
    TransferConfig --- RestoreConfig
    TransferConfig --- LRSchedule
    TransferConfig --- InitConfig
```

**Transfer Learning Workflow in Pix2Struct**

Sources: [pix2struct/transfer_utils.py](), [README.md:300-345]()

## Available Pretrained Models

Pix2Struct provides two pretrained model sizes that can be used as starting points for transfer learning:

| Model Size | Description | GCS Path for Checkpoint |
|------------|-------------|-------------------------|
| Base | Smaller model, faster inference | Referenced in configs/init/pix2struct_base_init.gin |
| Large | Larger model, better accuracy | Referenced in configs/init/pix2struct_large_init.gin |

The model checkpoints are configured via Gin configuration files in the `configs/init` directory, which specify the paths to the pretrained model weights.

Sources: [README.md:300-345]()

## Transfer Learning Components

### TransferRestoreCheckpointConfig

The `TransferRestoreCheckpointConfig` class extends T5X's `RestoreCheckpointConfig` to provide specific functionality for transfer learning scenarios:

```mermaid
classDiagram
    class RestoreCheckpointConfig {
        +str path
        +str mode
        +dict[str, str] path_map
        +__post_init__()
    }
    
    class TransferRestoreCheckpointConfig {
        +str path
        +str mode
        +dict[str, str] path_map
        +Optional[int] steps
        +__post_init__()
    }
    
    RestoreCheckpointConfig <|-- TransferRestoreCheckpointConfig
```

**TransferRestoreCheckpointConfig Inheritance**

The `TransferRestoreCheckpointConfig` adds a `steps` parameter that allows you to specify a particular checkpoint step, automatically constructing the full checkpoint path.

```python
@dataclasses.dataclass
class TransferRestoreCheckpointConfig(utils.RestoreCheckpointConfig):
  """Transfer restore checkpoint config."""
  steps: Optional[int] = None

  def __post_init__(self):
    super().__post_init__()
    if self.steps is not None:
      assert self.mode == "specific"
      self.path = os.path.join(self.path, f"checkpoint_{self.steps}")
```

Sources: [pix2struct/transfer_utils.py:25-35]()

### Learning Rate Schedule

Transfer learning often benefits from specialized learning rate schedules. Pix2Struct provides the `transfer_warmup_cosine_decay_schedule` function, which creates a learning rate schedule with:

1. A fixed period of zero learning rate
2. A warmup phase
3. A cosine decay phase

```mermaid
graph LR
    subgraph "transfer_warmup_cosine_decay_schedule"
        direction TB
        Start["Start Step"] --> ZeroLR["Zero Learning Rate"]
        ZeroLR --> Warmup["Warmup Phase"]
        Warmup --> Decay["Cosine Decay"]
        Decay --> End["End Step"]
    end
    
    Input1["peak_value"] --> Warmup
    Input2["warmup_steps"] --> Warmup
    Input3["start_step"] --> Start
    Input4["end_step"] --> End
    Input5["end_value"] --> Decay
    Input6["cycle_length_ratio"] --> Decay
    
    Warmup --> PeakLR["Peak Learning Rate"]
    PeakLR --> Decay
    Decay --> EndLR["End Learning Rate"]
```

**Transfer Learning Rate Schedule**

The learning rate schedule helps the model adapt to new tasks while preserving knowledge from pretraining.

Sources: [pix2struct/transfer_utils.py:37-63]()

## Using Transfer Learning

### Configuration Setup

To use transfer learning with Pix2Struct, you need to configure:

1. The pretrained model initialization
2. The task-specific learning rate schedule
3. The target task and dataset

Configuration is managed through Gin config files located in the `pix2struct/configs` directory.

```mermaid
flowchart TD
    GinConfig["Gin Configuration System"]
    
    subgraph "Transfer Learning Configs"
        InitConfig["init/*.gin\n(Pretrained Model)"]
        ModelConfig["models/pix2struct.gin\n(Model Architecture)"]
        SizeConfig["sizes/*.gin\n(Model Size)"]
        ScheduleConfig["schedules/*.gin\n(Learning Rate Schedule)"]
        RunConfig["runs/train.gin\n(Training Setup)"]
    end
    
    GinConfig --> InitConfig
    GinConfig --> ModelConfig
    GinConfig --> SizeConfig
    GinConfig --> ScheduleConfig
    GinConfig --> RunConfig
    
    InitConfig --> Train["t5x.train Command"]
    ModelConfig --> Train
    SizeConfig --> Train
    ScheduleConfig --> Train
    RunConfig --> Train
```

**Transfer Learning Configuration System**

Sources: [README.md:300-345]()

### Example Workflow

Here's an example workflow for finetuning a pretrained Base model on the Screen2Words dataset:

1. Configure the transfer learning parameters:
   - Use the pretrained Base model
   - Set up Screen2Words-specific learning rate schedule
   - Configure model task parameters

2. Run the training command:

```
python -m t5x.train \
  --gin_search_paths="pix2struct/configs" \
  --gin_file="models/pix2struct.gin" \
  --gin_file="runs/train.gin" \
  --gin_file="sizes/base.gin" \
  --gin_file="optimizers/adafactor.gin" \
  --gin_file="schedules/screen2words.gin" \
  --gin_file="init/pix2struct_base_init.gin" \
  --gin.MIXTURE_OR_TASK_NAME="'screen2words'" \
  --gin.MODEL_DIR="'$PIX2STRUCT_DIR/experiments/screen2words_base'" \
  --gin.TASK_FEATURE_LENGTHS="{'inputs': 4096, 'targets': 128}" \
  --gin.BATCH_SIZE=32
```

This command sets up the training pipeline using the pretrained Base model as the starting point, adapting it to the Screen2Words task.

Sources: [README.md:329-345]()

### Finetuned Model Checkpoints

The following table lists the available finetuned model checkpoints for various tasks, which can themselves be used as starting points for further transfer learning:

| Task | Base Model Checkpoint | Large Model Checkpoint |
|------|----------------------|------------------------|
| TextCaps | gs://pix2struct-data/textcaps_base/checkpoint_280400 | gs://pix2struct-data/textcaps_large/checkpoint_180600 |
| ChartQA | gs://pix2struct-data/chartqa_base/checkpoint_287600 | gs://pix2struct-data/charqa_large/checkpoint_182600 |
| WidgetCaptioning | gs://pix2struct-data/widget_captioning_base/checkpoint_281600 | gs://pix2struct-data/widget_captioning_large/checkpoint_181600 |
| Screen2Words | gs://pix2struct-data/screen2words_base/checkpoint_282600 | gs://pix2struct-data/screen2words_large/checkpoint_183000 |
| RefExp | gs://pix2struct-data/refexp_base/checkpoint_290000 | gs://pix2struct-data/refexp_large/checkpoint_187800 |
| DocVQA | gs://pix2struct-data/docvqa_base/checkpoint_284400 | gs://pix2struct-data/docvqa_large/checkpoint_184000 |
| InfographicVQA | gs://pix2struct-data/infographicvqa_base/checkpoint_284000 | gs://pix2struct-data/infographicvqa_large/checkpoint_182000 |
| OCR-VQA | gs://pix2struct-data/ocrvqa_base/checkpoint_290000 | gs://pix2struct-data/ocrvqa_large/checkpoint_188400 |
| AI2D | gs://pix2struct-data/ai2d_base/checkpoint_284400 | gs://pix2struct-data/ai2d_large/checkpoint_184000 |

Sources: [README.md:366-382]()

## Advanced Transfer Learning Techniques

### Custom Learning Rate Schedules

The `transfer_warmup_cosine_decay_schedule` function allows for customization of learning rate schedules for transfer learning:

```mermaid
flowchart TD
    subgraph "Learning Rate Schedule Components"
        ZeroLR["Zero Learning Rate\n(Before start_step)"]
        WarmupPhase["Warmup Phase\n(Linear Increase)"]
        DecayPhase["Cosine Decay Phase"]
    end
    
    Parameters["Function Parameters:
    - peak_value: Max learning rate
    - warmup_steps: Steps for warmup
    - start_step: When to start
    - end_step: When to end
    - end_value: Final learning rate
    - cycle_length_ratio: Adjust decay curve"]
    
    Parameters --> ZeroLR
    Parameters --> WarmupPhase
    Parameters --> DecayPhase
    
    ZeroLR --> WarmupPhase
    WarmupPhase --> DecayPhase
```

**Transfer Learning Rate Schedule Components**

The learning rate schedule can be adjusted based on:
- Task complexity
- Dataset size
- Model size (Base vs. Large)
- Training duration

Sources: [pix2struct/transfer_utils.py:37-63]()

### Task-specific Adaptation

Different tasks may require specific adaptation strategies:

1. **Text-rich tasks** (DocVQA, OCR-VQA): Focus on preserving text recognition capabilities
2. **Visual reasoning tasks** (ChartQA, AI2D): Emphasize spatial understanding
3. **UI understanding tasks** (Screen2Words, WidgetCaptioning): Balance text and visual elements

The model's response to transfer learning can be controlled through:
- Batch size adjustment
- Task-specific learning rate schedules
- Input and output sequence length configuration

For example, the RefExp task uses a unique preprocessing approach that includes:
- Drawing bounding boxes on images
- Rendering question text as headers
- Managing positive and negative samples

Sources: [pix2struct/preprocessing/convert_refexp.py:44-121](), [README.md:300-345]()

## Integration with Training and Evaluation

Transfer learning in Pix2Struct is fully integrated with the training and evaluation pipelines. After configuring transfer learning parameters, you can:

1. Train models using the `t5x.train` command
2. Evaluate models using the `t5x.eval` command
3. Perform inference using `example_inference.py` or the web demo

```mermaid
flowchart LR
    TransferConfig["Transfer Learning Configuration"] --> Training["t5x.train"]
    TransferConfig --> Evaluation["t5x.eval"]
    TransferConfig --> Inference["Inference System"]
    
    Training --> Checkpoint["Finetuned Checkpoint"]
    Checkpoint --> Evaluation
    Checkpoint --> Inference
    
    Inference --> CLI["Command-line Interface\n(example_inference.py)"]
    Inference --> WebDemo["Web Demo\n(demo.py)"]
```

**Integration with Training and Inference Systems**

Sources: [README.md:300-439]()

## Best Practices

When applying transfer learning with Pix2Struct:

1. **Model Selection**: Choose Base models for faster iteration and Large models for best performance
2. **Learning Rate**: Start with lower learning rates for tasks similar to pretraining and higher rates for more distant tasks
3. **Batch Size**: Use smaller batch sizes for limited data and larger batch sizes for diverse datasets
4. **Sequence Lengths**: Adjust input and output sequence lengths based on task requirements
5. **Evaluation**: Regularly evaluate on validation sets to prevent overfitting

Following these practices will help you effectively leverage Pix2Struct's transfer learning capabilities for your specific visual language understanding tasks.

Sources: [README.md:300-382](), [pix2struct/transfer_utils.py:37-63]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pix2struct/configs/__init__.py](pix2struct/configs/__init__.py)
- [pix2struct/configs/init/__init__.py](pix2struct/configs/init/__init__.py)
- [pix2struct/configs/models/__init__.py](pix2struct/configs/models/__init__.py)
- [pix2struct/configs/models/pix2struct.gin](pix2struct/configs/models/pix2struct.gin)
- [pix2struct/configs/optimizers/__init__.py](pix2struct/configs/optimizers/__init__.py)
- [pix2struct/configs/runs/__init__.py](pix2struct/configs/runs/__init__.py)
- [pix2struct/configs/schedules/__init__.py](pix2struct/configs/schedules/__init__.py)
- [pix2struct/configs/sizes/__init__.py](pix2struct/configs/sizes/__init__.py)
- [pix2struct/configs/sizes/tiny.gin](pix2struct/configs/sizes/tiny.gin)

</details>



## Purpose and Overview

The Pix2Struct Configuration System provides a flexible, modular approach to configuring models, training runs, and inference processes without modifying code. Based on the Gin configuration framework, it allows researchers and developers to experiment with different model architectures, sizes, and training parameters through simple configuration files. 

This page describes the structure and usage of the configuration system in Pix2Struct. For information on the actual model architecture, see [Model Architecture](#2), and for training procedures, see [Training and Evaluation](#6).

## Configuration System Architecture

The configuration system is organized into a hierarchical structure of specialized configuration files that control different aspects of the model and training process.

```mermaid
graph TD
    subgraph "pix2struct/configs"
        Models["models/*.gin"] 
        Sizes["sizes/*.gin"]
        Runs["runs/*.gin"]
        Init["init/*.gin"]
        Optimizers["optimizers/*.gin"]
        Schedules["schedules/*.gin"]
    end
    
    Models --> |"Defines"| ModelArch["Model Architecture"]
    Sizes --> |"Defines"| ModelParams["Model Size Parameters"]
    Runs --> |"Defines"| RunConfig["Run Configurations"]
    Init --> |"Defines"| WeightInit["Weight Initialization"]
    Optimizers --> |"Defines"| OptConfig["Optimizer Settings"]
    Schedules --> |"Defines"| LRSchedules["Learning Rate Schedules"]
    
    ModelArch --> Training
    ModelParams --> Training
    RunConfig --> Training
    WeightInit --> Training
    OptConfig --> Training
    LRSchedules --> Training
    
    RunConfig --> Inference
    ModelArch --> Inference
    ModelParams --> Inference
```

**Diagram: Configuration System Organization**

Sources: [pix2struct/configs/models/pix2struct.gin](), [pix2struct/configs/sizes/tiny.gin]()

## Gin Configuration Framework

Pix2Struct uses Gin, a lightweight configuration framework for Python, to manage its configuration needs. Gin allows for dependency injection and parameter binding without modifying code.

### Key Features of Gin in Pix2Struct

1. **Modularity**: Configuration files can be combined and included in other configuration files
2. **Variable bindings**: Global variables can be set and reused across the configuration
3. **Factory functions**: Functions that create and configure other objects
4. **Dynamic registration**: Allows referencing Python objects by name

```mermaid
graph LR
    GinConfig["Gin Configuration Files"] --> |"Parsed by"| GinParser["Gin Parser"]
    GinParser --> |"Creates"| ConfiguredObjects["Configured Objects"]
    ConfiguredObjects --> |"Used by"| Training["Training Pipeline"]
    ConfiguredObjects --> |"Used by"| Inference["Inference System"]
    
    subgraph "Configuration Flow"
        GinConfig
        GinParser
        ConfiguredObjects
    end
```

**Diagram: Gin Configuration Flow**

Sources: [pix2struct/configs/models/pix2struct.gin]()

## Configuration Categories

### 1. Model Architecture Configurations (`models/*.gin`)

The model architecture configurations define the structure and components of the Pix2Struct model. The main configuration file is `pix2struct.gin`, which specifies the encoder-decoder architecture used for image-to-text transformation.

Key components defined in model configurations include:
- The `ImageEncoder` for processing images
- The `PatchEmbed` for converting image patches to embeddings
- The `Decoder` for generating text output
- The overall `ImageToTextModel` that connects everything

Example from `models/pix2struct.gin`:

```
models.ImageToTextModel:
  module = @models.ImageEncoderTextDecoder()
  input_vocabulary = @seqio.PassThroughVocabulary()
  output_vocabulary = @seqio.SentencePieceVocabulary()
  optimizer_def = %OPTIMIZER
  z_loss = 0.0001
```

Sources: [pix2struct/configs/models/pix2struct.gin:59-65]()

### 2. Model Size Configurations (`sizes/*.gin`)

Size configurations define the dimensions and capacity of the model, controlling parameters like:
- Number of encoder and decoder layers
- Number of attention heads
- Embedding dimensions
- MLP dimensions

Example from `sizes/tiny.gin`:

```
NUM_ENCODER_LAYERS = 2
NUM_DECODER_LAYERS = 2
NUM_HEADS = 2
HEAD_DIM = 2
MLP_DIM = 2
EMBED_DIM = 2
```

Sources: [pix2struct/configs/sizes/tiny.gin:1-6]()

### 3. Run Configurations (`runs/*.gin`)

Run configurations specify settings for different execution modes including:
- Training configurations
- Evaluation settings
- Inference parameters

These files typically include task specifications, batch sizes, and other runtime parameters.

### 4. Initialization Configurations (`init/*.gin`)

These configurations specify how model weights should be initialized, which can significantly impact training convergence and stability.

### 5. Optimizer Configurations (`optimizers/*.gin`)

Optimizer configurations define which optimization algorithm to use (e.g., Adafactor, Adam) and their associated parameters like learning rate, weight decay, etc.

### 6. Learning Rate Schedule Configurations (`schedules/*.gin`)

These configurations define how learning rates change throughout training, supporting strategies like linear decay, cosine decay, or custom schedules.

## Configuration Composition

Pix2Struct uses Gin's composition capabilities to build complete configurations from individual components. This is done through the `include` directive that allows one configuration file to import another.

Example from `models/pix2struct.gin`:

```
include 'pix2struct/configs/models/t5_1_1_flaxformer.gin'
```

Sources: [pix2struct/configs/models/pix2struct.gin:12]()

This composition allows for a highly modular approach where you can mix and match:
- Different model architectures
- Various model sizes
- Different optimizers
- Custom learning rate schedules

```mermaid
flowchart TD
    subgraph "Example Configuration Composition"
        Run["runs/train.gin"] --> |"includes"| Model["models/pix2struct.gin"]
        Run --> |"includes"| Size["sizes/base.gin"]
        Run --> |"includes"| Opt["optimizers/adafactor.gin"]
        Run --> |"includes"| Schedule["schedules/constant.gin"]
        Model --> |"includes"| Base["models/t5_1_1_flaxformer.gin"]
    end
    
    Run --> |"Creates"| CompleteConfig["Complete Training Configuration"]
    CompleteConfig --> |"Used by"| TrainingJob["Training Job"]
```

**Diagram: Configuration Composition Example**

Sources: [pix2struct/configs/models/pix2struct.gin]()

## Configuration Variables and Parameters

The configuration system uses several types of parameters:

1. **Direct values**: Simple assignments like `NUM_ENCODER_LAYERS = 2`

2. **References to other configurations** using the `@` symbol:
   ```
   MODULE = @models.ImageEncoderTextDecoder()
   ```

3. **Global variables** using the `%` symbol, which can be overridden:
   ```
   dtype = %ACTIVATION_DTYPE
   ```

4. **Factory functions** that create configured objects:
   ```
   token_embedder_factory = @embedding.Embed
   ```

## Using Configurations for Training and Inference

When training or running inference with Pix2Struct, you typically specify one or more configuration files that together define the complete configuration.

### For Training

A typical training command might look like:

```
python -m t5x.train \
  --gin_file=pix2struct/configs/runs/train.gin \
  --gin_file=pix2struct/configs/models/pix2struct.gin \
  --gin_file=pix2struct/configs/sizes/base.gin \
  --gin.MODEL_DIR=/path/to/model/dir
```

### For Inference

Similarly, inference would use a command like:

```
python -m pix2struct.example_inference \
  --gin_file=pix2struct/configs/runs/infer.gin \
  --gin_file=pix2struct/configs/models/pix2struct.gin \
  --gin_file=pix2struct/configs/sizes/base.gin \
  --gin.CHECKPOINT_PATH=/path/to/checkpoint
```

## Configuration Dependencies and Relationships

The following diagram illustrates how different configuration components depend on each other and how they relate to the model objects:

```mermaid
graph TD
    subgraph "Configuration Files"
        ModelConfig["models/pix2struct.gin"]
        SizeConfig["sizes/*.gin"]
        RunConfig["runs/*.gin"]
        OptConfig["optimizers/*.gin"]
        SchedConfig["schedules/*.gin"]
    end
    
    subgraph "Key Parameters"
        Layers["NUM_ENCODER/DECODER_LAYERS"]
        Heads["NUM_HEADS"]
        Dims["EMBED_DIM, MLP_DIM"]
        LR["LEARNING_RATE"]
        Steps["TRAIN_STEPS"]
    end
    
    subgraph "Model Components"
        ImageEncoder["models.ImageEncoder"]
        Decoder["t5_architecture.Decoder"]
        PatchEmbed["models.PatchEmbed"]
        Model["models.ImageToTextModel"]
    end
    
    SizeConfig --> Layers
    SizeConfig --> Heads
    SizeConfig --> Dims
    OptConfig --> LR
    RunConfig --> Steps
    
    Layers --> ImageEncoder
    Layers --> Decoder
    Heads --> ImageEncoder
    Heads --> Decoder
    Dims --> ImageEncoder
    Dims --> Decoder
    Dims --> PatchEmbed
    
    ImageEncoder --> Model
    Decoder --> Model
    PatchEmbed --> ImageEncoder
    
    ModelConfig --> ImageEncoder
    ModelConfig --> Decoder
    ModelConfig --> PatchEmbed
    ModelConfig --> Model
```

**Diagram: Configuration Component Relationships**

Sources: [pix2struct/configs/models/pix2struct.gin](), [pix2struct/configs/sizes/tiny.gin]()

## Summary

The Pix2Struct Configuration System provides a flexible framework for experimenting with different model architectures, sizes, and training parameters. By organizing configurations into specialized categories and leveraging Gin's composition capabilities, it enables researchers and developers to:

1. Create and test different model variants without changing code
2. Reuse common configurations across different experiments
3. Clearly document model parameters and architecture choices
4. Separate model architecture from training parameters

This design allows for rapid experimentation while maintaining reproducibility, a critical feature for research and development in machine learning.

---

# Page: Postprocessing

# Postprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pix2struct/postprocessors.py](pix2struct/postprocessors.py)
- [pix2struct/tasks.py](pix2struct/tasks.py)

</details>



## Purpose and Scope

The postprocessing system in Pix2Struct handles the transformation of raw model outputs into formats suitable for evaluation or downstream use. This document covers the postprocessors available in the codebase, their functions, and how they integrate with the task system.

Postprocessors serve as the bridge between the model's raw predictions and the structured format required for calculating metrics or presenting results to users. They handle various output transformation requirements based on the specific task being performed.

## Postprocessing System Overview

```mermaid
graph TD
    ModelOutput["Model Output"] --> PostprocessingLayer["Postprocessing Layer"]
    PostprocessingLayer --> ProcessedOutput["Processed Output"]
    
    subgraph "Postprocessors"
        MultiTarget["multi_target()"]
        GroupTarget["group_target()"]
    end
    
    PostprocessingLayer --> Postprocessors
    
    Tasks["Task Registration"] -.-> MultiTarget
    Tasks -.-> GroupTarget
```

Sources: [pix2struct/postprocessors.py:15-32](), [pix2struct/tasks.py:82-83]()

## Position in Processing Pipeline

The postprocessing step occupies a specific position in the overall Pix2Struct pipeline, coming after model inference but before metric calculation:

```mermaid
graph LR
    Input["Input Data"] --> Preprocessors["Preprocessors"]
    Preprocessors --> Model["Pix2Struct Model"]
    Model --> RawOutput["Raw Model Output"]
    RawOutput --> Postprocessors["Postprocessors"]
    Postprocessors --> ProcessedOutput["Processed Output"]
    ProcessedOutput --> Metrics["Evaluation Metrics"]
```

Sources: [pix2struct/tasks.py:59-83]()

## Available Postprocessors

Pix2Struct provides two core postprocessors implemented in `postprocessors.py`:

### 1. multi_target Postprocessor

The `multi_target` postprocessor handles examples that can have multiple valid reference outputs. It is the default postprocessor used for most Pix2Struct tasks.

Function signature:
```python
def multi_target(output, example=None, is_target=False)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| output    | Any  | The model's prediction |
| example   | Dict | The input example with its features |
| is_target | Bool | Flag indicating if processing a target (vs. prediction) |

Behavior:
- When `is_target=True`: Returns all "parse" entries from the example as a list of strings
- When `is_target=False`: Returns the model output unchanged

Sources: [pix2struct/postprocessors.py:19-22]()

### 2. group_target Postprocessor

The `group_target` postprocessor handles tasks where examples are grouped together for evaluation, such as in reference expression tasks.

Function signature:
```python
def group_target(output, example=None, is_target=False)
```

Behavior:
- When `is_target=True`: Returns a dictionary containing the group identifier and all parse entries
- When `is_target=False`: Returns the model output unchanged

Sources: [pix2struct/postprocessors.py:25-31]()

## Integration with Task System

```mermaid
graph TD
    TaskRegistry["SeqIO Task Registry"] --> Task["Pix2Struct Task"]
    
    Task --> Source["TFExampleDataSource"]
    Task --> TaskPreprocessors["Preprocessors"]
    Task --> TaskPostprocessor["Postprocessor"]
    Task --> TaskMetrics["Metric Functions"]
    
    subgraph "Postprocessors Module"
        MultiTarget["multi_target()"]
        GroupTarget["group_target()"]
    end
    
    TaskPostprocessor -->|Default| MultiTarget
    TaskPostprocessor -->|For refexp task| GroupTarget
    
    MultiTarget --> StandardMetrics["Standard Metrics Calculation"]
    GroupTarget --> GroupedMetrics["Group-Based Metrics Calculation"]
```

Sources: [pix2struct/tasks.py:59-83](), [pix2struct/tasks.py:171-182]()

Postprocessors are specified during task registration in the `add_pix2struct_task` function:

```python
def add_pix2struct_task(
    name: str,
    base_dir: str,
    train_file_pattern: str,
    valid_file_pattern: str,
    test_file_pattern: Optional[str] = None,
    metric_fns: Optional[List[seqio.dataset_providers.MetricFnCallable]] = None,
    postprocess_fn: Optional[Callable[..., Any]] = None):
  # ...
  seqio.TaskRegistry.add(
      # ...
      postprocess_fn=postprocess_fn or postprocessors.multi_target,
      # ...
  )
```

If no specific postprocessor is provided when registering a task, the system uses `multi_target` as the default.

Sources: [pix2struct/tasks.py:59-83]()

## Task-Specific Usage

### Default Usage with multi_target

Most Pix2Struct tasks use the default `multi_target` postprocessor:

- TextCaps
- Screen2Words
- DocVQA
- ChartQA
- AI2D
- Widget Captioning

For example:

```python
add_pix2struct_task(
    name="textcaps",
    base_dir=os.environ.get("PIX2STRUCT_DIR", "") + "/data",
    train_file_pattern="textcaps/processed/train.tfr*",
    valid_file_pattern="textcaps/processed/val.tfr*",
    test_file_pattern="textcaps/processed/test.tfr*")
```

In this example, no postprocessor is explicitly specified, so `multi_target` is used by default.

Sources: [pix2struct/tasks.py:105-111]()

### Specialized Usage with group_target

The `refexp` task explicitly uses the `group_target` postprocessor because it requires grouped evaluation:

```python
add_pix2struct_task(
    name="refexp",
    base_dir=os.environ.get("PIX2STRUCT_DIR", "") + "/data",
    train_file_pattern="refexp/processed/train.tfr*",
    valid_file_pattern="refexp/processed/val.tfr*",
    test_file_pattern="refexp/processed/test.tfr*",
    metric_fns=[functools.partial(
        metrics.instance_ranking_metrics,
        group_fn=lambda t: t["group_id"],
        correct_fn=lambda t: t["parse"][0] == "true",
        ranking_fn=lambda p, s: (p == "true", s * (1 if p == "true" else -1))
    )],
    postprocess_fn=postprocessors.group_target)
```

In this case:
1. The `group_target` postprocessor preserves the group ID and parse entries
2. The specialized metric function uses the group information to rank examples within each group

Sources: [pix2struct/tasks.py:171-182]()

## Relationship to Evaluation Metrics

The choice of postprocessor directly impacts how the model's outputs are evaluated:

```mermaid
graph TD
    ModelOutput["Model Raw Output"] --> Postprocessor["Postprocessor"]
    Postprocessor --> ProcessedOutput["Processed Output"]
    
    ProcessedOutput --> MetricFunctions["Metric Functions"]
    
    subgraph "Possible Metrics"
        StandardMetrics["pix2struct_metrics"]
        InstanceRanking["instance_ranking_metrics"]
    end
    
    MetricFunctions --> StandardMetrics
    MetricFunctions --> InstanceRanking
    
    subgraph "Postprocessor Types"
        MultiTarget["multi_target()"]
        GroupTarget["group_target()"]
    end
    
    MultiTarget --> StandardMetrics
    GroupTarget --> InstanceRanking
```

Sources: [pix2struct/tasks.py:82-83](), [pix2struct/tasks.py:176-182]()

The outputs from postprocessors are consumed by metric functions that calculate evaluation scores:

1. For standard tasks using `multi_target`, the default `pix2struct_metrics` are used
2. For the `refexp` task using `group_target`, specialized `instance_ranking_metrics` are used

## Customization

While the codebase provides two built-in postprocessors, custom postprocessors can be implemented and used for specific tasks by:

1. Creating a new function in `postprocessors.py` or another module
2. Specifying the custom postprocessor when registering a task

A custom postprocessor should follow the same function signature:

```python
def custom_postprocessor(output, example=None, is_target=False):
  # Custom processing logic
  return processed_output
```

## Summary

The postprocessing system in Pix2Struct provides flexible mechanisms for transforming model outputs into formats suitable for evaluation. The two main postprocessors (`multi_target` and `group_target`) handle different evaluation scenarios:

- `multi_target`: Handles standard tasks with potentially multiple valid outputs
- `group_target`: Handles tasks that require group-based evaluation

The system integrates seamlessly with the task registration process and metric calculation, ensuring that model outputs are properly formatted for their intended use.