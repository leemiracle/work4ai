<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/vila-u · page 3 Data Processing and Training · fetched 2026-11-22 -->

# Data Processing and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vila_u/data/dataset.py](vila_u/data/dataset.py)

</details>



This document explains how data is processed, tokenized, and used for training the VILA-U unified foundation model. It covers the dataset infrastructure, data preprocessing pipeline, and the training workflows. For detailed information about the tokenization process specifically, see [Tokenization](#3.2).

## Overview of Data Processing and Training

VILA-U's data processing and training system is designed to handle diverse multimodal data including text, images, and videos for both understanding and generation tasks. The system supports a mixture of datasets, various preprocessing techniques, and both pretraining and supervised fine-tuning (SFT) workflows.

```mermaid
flowchart TD
    RawData["Raw Data Sources"] --> DataProcessing["Data Processing"]
    DataProcessing --> DatasetMixture["Datasets Mixture"]
    
    DatasetMixture --> DS1["LazySupervisedDataset"]
    DatasetMixture --> DS2["LazyMMC4Dataset"]
    DatasetMixture --> DS3["LazyVFlanDataset"] 
    DatasetMixture --> DS4["OpenVidGeneration"]
    DatasetMixture --> DS5["LazyGenerationDataset"]
    
    DS1 & DS2 & DS3 & DS4 & DS5 --> Collator["DataCollatorForSupervisedDataset"]
    Collator --> TokenizedBatch["Tokenized Batch Data"]
    
    TokenizedBatch --> Pretrain["Pretrain Script"]
    TokenizedBatch --> SFT["SFT Script"]
    
    Pretrain & SFT --> TrainedModel["VILA-U Trained Model"]
```

Sources: [vila_u/data/dataset.py:849-920]()

## Dataset System

VILA-U employs a flexible dataset system composed of multiple dataset classes designed for specific tasks and data formats.

### Dataset Hierarchy

```mermaid
classDiagram
    class Dataset {
        <<PyTorch Dataset>>
        __len__()
        __getitem__()
    }
    
    class LazySupervisedDataset {
        data_path: str
        image_folder: str
        tokenizer: PreTrainedTokenizer
        data_args: DataArguments
        list_data_dict: List
        __len__()
        __getitem__()
        modality_lengths()
        _load_video()
    }
    
    class LazyMMC4Dataset {
        data_path: str
        image_folder: str
        tokenizer: PreTrainedTokenizer
        data_args: DataArguments
        data_list: List
        __len__()
        __getitem__()
        modality_lengths()
    }
    
    class LazyVFlanDataset {
        data_path: str
        image_folder: str
        tokenizer: PreTrainedTokenizer
        data_args: DataArguments
        list_data_dict: List
        __len__()
        __getitem__()
    }
    
    class OpenVidGeneration {
        data_path: str
        tokenizer: PreTrainedTokenizer
        data_args: DataArguments
        num_video_frames: int
        __len__()
        __getitem__()
    }
    
    class LazyGenerationDataset {
        data_path: str
        tokenizer: PreTrainedTokenizer
        data_args: DataArguments
        dataset: VILAWebDataset
        __len__()
        __getitem__()
    }
    
    Dataset <|-- LazySupervisedDataset
    Dataset <|-- LazyMMC4Dataset
    Dataset <|-- LazyVFlanDataset
    Dataset <|-- OpenVidGeneration
    Dataset <|-- LazyGenerationDataset
```

Sources: [vila_u/data/dataset.py:174-759]()

### Dataset Classes

VILA-U utilizes the following dataset classes:

1. **LazySupervisedDataset** - General-purpose dataset for supervised learning with conversations that may include images or videos.
   - Loads data from JSON files with conversations
   - Supports image and video input processing
   - Handles video frame extraction and processing

2. **LazyMMC4Dataset** - Specialized for the multimodal C4 dataset.
   - Handles multimodal text with interleaved images
   - Processes base64-encoded images
   - Controls image token generation and label masking

3. **LazyVFlanDataset** - Handles Visual FLAN dataset format.
   - Supports both sharded and non-sharded data loading
   - Processes multiple images and video frames
   - Handles special conversational formats

4. **OpenVidGeneration** - Specialized for video generation tasks.
   - Extracts frames from video files
   - Processes captions paired with videos
   - Creates appropriate conversational format for generation

5. **LazyGenerationDataset** - Uses WebDataset format for image generation tasks.
   - Handles various image formats (.jpg, .png, .webp, etc.)
   - Processes captions paired with images
   - Creates conversational format suitable for generation

Sources: [vila_u/data/dataset.py:174-759]()

## Data Processing Pipeline

The data processing pipeline consists of several stages that transform raw data into model-ready inputs.

```mermaid
flowchart TD
    Input["Input Data"] --> DatasetType{{"Dataset Type"}}
    
    DatasetType -->|"Supervised Learning"| LoadJSON["Load JSON Data"]
    DatasetType -->|"MMC4"| LoadPickle["Load Pickle Data"]
    DatasetType -->|"VFlan"| LoadPickle2["Load Pickle Data"]
    DatasetType -->|"Video Generation"| LoadCSV["Load CSV Data"]
    DatasetType -->|"Image Generation"| LoadWebDataset["Load WebDataset"]
    
    LoadJSON & LoadPickle & LoadPickle2 & LoadCSV & LoadWebDataset --> ProcessImages["Process Images/Videos"]
    
    ProcessImages --> FormatConversation["Format Conversation"]
    FormatConversation --> TokenizeInput["Tokenize Input"]
    TokenizeInput --> CreateLabels["Create Labels"]
    CreateLabels --> CollateData["Collate Data into Batches"]
    
    CollateData --> ModelInput["Model-Ready Input"]
```

Sources: [vila_u/data/dataset.py:36-168](), [vila_u/data/dataset.py:763-847]()

### Data Loading and Preparation

The data loading process starts with `build_datasets()` which:

1. Reads data mixture configuration from `data_args`
2. Loads specified datasets from the mixture
3. Selects appropriate dataset class based on dataset type
4. Concatenates datasets using PyTorch's `ConcatDataset`
5. Stores sample lengths for potential weighted sampling

For training, the `make_supervised_data_module()` function creates both training and evaluation datasets and returns them along with a data collator.

Sources: [vila_u/data/dataset.py:849-920]()

### Image and Video Processing

Images and videos are processed using dedicated functions:

1. Images are processed using `process_image()`, which:
   - Loads the image (from file or memory)
   - Applies transformations based on model requirements
   - Returns a tensor representation

2. Videos are processed using `_load_video()` and `opencv_extract_frames()`, which:
   - Extract frames at specified intervals
   - Convert frames to PIL images
   - Process each frame like an image

The system supports multiple image formats (JPG, PNG, WebP, etc.) and handles both file paths and base64-encoded images.

Sources: [vila_u/data/dataset.py:211-228](), [vila_u/data/dataset.py:271-275]()

### Conversation Formatting

The system formats conversations using a structured approach:

1. For understanding tasks:
   - User's query is paired with image/video tokens
   - System processes conversations using `preprocess_multimodal()`
   - Formatted according to conversation templates

2. For generation tasks:
   - User's prompt is formatted as a conversation
   - Target is the image/video tokens
   - Special tokens mark the beginning and end of visual content

The conversation formatting is handled by the `preprocess()` and `preprocess_v1()` functions.

Sources: [vila_u/data/dataset.py:36-168]()

## Training Process

VILA-U supports both pretraining and supervised fine-tuning (SFT) training workflows.

### Training Workflow

```mermaid
sequenceDiagram
    participant DataLoader as "DataLoader"
    participant Datasets as "Dataset Mixture"
    participant Collator as "DataCollator"
    participant Trainer as "HF Trainer"
    participant Model as "VILA-U Model"
    
    Note over Trainer: Training starts
    
    loop For each epoch
        Trainer->>DataLoader: Get batch
        DataLoader->>Datasets: __getitem__(indices)
        Datasets-->>DataLoader: Raw samples
        DataLoader->>Collator: __call__(samples)
        
        Collator->>Collator: Pad input_ids
        Collator->>Collator: Pad labels
        Collator->>Collator: Create attention_mask
        Collator->>Collator: Process images
        
        Collator-->>DataLoader: Collated batch
        DataLoader-->>Trainer: Batch
        
        Trainer->>Model: Forward pass
        Model-->>Trainer: Loss
        Trainer->>Model: Backward pass
        Trainer->>Trainer: Optimizer step
    end
    
    Note over Trainer: Training complete
```

Sources: [README.md:95-103]()

### Data Collation

The `DataCollatorForSupervisedDataset` class is responsible for converting individual samples into batches suitable for training:

1. Collects input IDs, labels, and images from each instance
2. Ensures each image token in input IDs has a corresponding image
3. Pads sequences to the same length with appropriate padding tokens
4. Ensures images are properly aligned with their tokens
5. Creates attention masks for padded sequences
6. Handles additional metadata like generation labels if present

The collator validates that the number of images matches the number of image tokens in the input sequence to prevent misalignment issues.

Sources: [vila_u/data/dataset.py:763-847]()

### Training Scripts

The repository contains scripts for both pretraining and SFT:

1. **Pretraining** (`scripts/train/pretrain.sh`):
   - Uses a larger dataset mixture
   - Focuses on learning the core capabilities
   - Typically runs for more epochs

2. **Supervised Fine-Tuning** (`scripts/train/sft.sh`):
   - Runs after pretraining
   - Uses task-specific datasets
   - Adapts the model for specific types of inputs and outputs

Both scripts utilize distributed training with multiple GPUs for efficiency, as indicated by the `srun` commands in the README.

Sources: [README.md:95-103]()

## Special Considerations

### Handling Token Mismatches

The system includes safeguards for detecting and handling token mismatches, which can occur when:
- The tokenizer produces unexpected results
- Image tokens are not aligned with actual images
- Conversation structures don't match expectations

These cases are handled by either ignoring problematic samples or applying appropriate masking to prevent model confusion.

Sources: [vila_u/data/dataset.py:129-140]()

### Distributed Training Support

The dataset classes support distributed training by:
- Sharding datasets across multiple processes
- Ensuring each process gets a fair share of the data
- Tracking sample offsets to prevent duplication
- Handling world size and process rank appropriately

This allows efficient training on multi-GPU and multi-node systems.

Sources: [vila_u/data/dataset.py:409-420](), [vila_u/data/dataset.py:569-591]()

### Image and Video Token Handling

The system uses special tokens for images and videos:
- `DEFAULT_IMAGE_TOKEN` marks image positions
- `DEFAULT_IM_START_TOKEN` and `DEFAULT_IM_END_TOKEN` mark image boundaries
- `DEFAULT_VI_START_TOKEN` and `DEFAULT_VI_END_TOKEN` mark video boundaries
- `IGNORE_INDEX` marks positions to ignore during loss calculation

These tokens allow the model to distinguish between different modalities and properly align visual and textual content.

Sources: [vila_u/data/dataset.py:24-26]()

## Data Mixture Configuration

VILA-U uses a "mixture of datasets" approach where multiple datasets are combined for training. The dataset mixture is configured in `vila_u/data/datasets_mixture.py` and can be customized through the `data_mixture` and `eval_data_mixture` parameters.

The datasets in the mixture are weighted according to their sizes, and the mixture configuration controls:
- Which datasets are included
- How they are mixed
- Which tasks are emphasized

Sources: [vila_u/data/dataset.py:21-27](), [vila_u/data/dataset.py:855]()

This flexible approach allows VILA-U to learn from diverse data sources and handle multiple tasks within a unified framework.

---

