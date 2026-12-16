# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)

</details>



This document provides a technical overview of the ChatLM-mini-Chinese repository, a system for training and deploying a small Chinese dialogue model with 0.2B parameters. The repository implements a complete pipeline from data processing through model training to deployment, enabling both training and inference on consumer-grade hardware with limited resources.

For information about specific components like training procedures, see [System Architecture](#2) and [Model Training](#5).

## Purpose and Scope

ChatLM-mini-Chinese is designed to create an efficient, small-scale language model for Chinese dialogue that:

1. Can be trained on consumer hardware (minimum 4GB VRAM)
2. Requires minimal resources for inference (as low as 512MB VRAM)
3. Provides reasonable performance for Chinese dialogue tasks
4. Implements the complete lifecycle from data preparation to deployment

The repository includes implementations for:
- Data cleaning, deduplication, and tokenization
- Custom tokenizer training optimized for Chinese
- Text-to-Text pretraining with a modified T5 architecture
- Supervised fine-tuning (SFT) with instruction data
- Direct preference optimization (DPO) for alignment
- Inference systems with CLI and API interfaces

Sources: [README.md:10-33]()

## High-Level Architecture

The system is composed of several interconnected components that form a complete training and inference pipeline:

```mermaid
graph TB
    subgraph "Data Processing"
        RawData["Raw Text Data"] --> DataCleaning["Data Cleaning"]
        DataCleaning --> Deduplication["DropDatasetDuplicate"]
        Deduplication --> ParquetData["Parquet Files"]
    end
    
    subgraph "Tokenizer System"
        TextCorpus["Text Corpus"] --> TokenizerTraining["train_tokenizer.py"]
        TokenizerTraining --> Tokenizer["PreTrainedTokenizerFast"]
    end
    
    subgraph "Training System"
        ParquetData --> Pretraining["ChatTrainer"]
        Tokenizer --> Pretraining
        Pretraining --> PretrainedModel["T5ForConditionalGeneration"]
        PretrainedModel --> SFT["Seq2SeqTrainer"]
        SFT --> SFTModel["SFT Model"]
        SFTModel --> DPO["DPOTrainer"]
        DPO --> FinalModel["Final Model"]
    end
    
    subgraph "Inference System"
        FinalModel --> TextToTextModel["TextToTextModel"]
        TextToTextModel --> ChatBot["ChatBot"]
        ChatBot --> CLIDemo["cli_demo.py"]
        ChatBot --> APIDemo["api_demo.py"]
    end
    
    subgraph "Configuration System"
        TrainConfig["TrainConfig"] --> Pretraining
        SFTconfig["SFTconfig"] --> SFT
        DpoConfig["DpoConfig"] --> DPO
        InferConfig["InferConfig"] --> ChatBot
    end
```

Sources: [README.md:16-32]()

## Key Components

### Data Processing System

The data processing system prepares training data from multiple sources, applying cleaning, normalization, deduplication, and format conversion.

Key components:
- `DropDatasetDuplicate`: Implements MinHash-based document deduplication to prevent memorization
- `utils/raw_data_process.py`: Handles data cleaning and formatting 
- Parquet format: Used for efficient storage and streaming of large datasets

The system processes data from diverse sources including:
- Community Q&A datasets (webtext2019zh)
- Encyclopedia Q&A (baike_qa2019)
- Medical dialogue data
- Knowledge platform content (Zhihu-KOL)
- Instruction datasets (BELLE)
- Wikipedia articles

Sources: [README.md:89-101]()

### Tokenizer System

The tokenizer system creates and trains a custom tokenizer optimized for Chinese text:

```mermaid
flowchart LR
    subgraph "Tokenizer Training Process"
        RawCorpus["Text Corpus (.txt)"] --> WordFreq["Multi-process Word\nFrequency Statistics"]
        WordFreq --> TokenMerge["BPE-like Token Merging"]
        TokenMerge --> Tokenizer["PreTrainedTokenizerFast\n(29,298 tokens)"]
    end
```

Key features:
- Support for both character-level and byte-level tokenization
- Multi-process word frequency analysis for large corpora
- BPE-like token merging algorithm
- Integration with Hugging Face's `PreTrainedTokenizerFast`

Sources: [README.md:241-266](), [README.md:125-125]()

### Model Architecture

The model is based on the T5 (Text-to-Text Transfer Transformer) architecture with specific modifications:

| Parameter | Value | Notes |
|-----------|-------|-------|
| Encoder layers | 10 | Reduced from 12 in T5-base |
| Decoder layers | 10 | Reduced from 12 in T5-base |
| Vocabulary size | 29,298 | Primarily Chinese characters |
| Total parameters | ~0.2B | With shared weights ~210M |

Sources: [README.md:102-106]()

### Training System

The training system implements a three-stage pipeline:

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        PreData["Parquet Datasets\n(9.3M examples)"] --> Pretraining["Pre-training\n(ChatTrainer/train.py)"]
        Pretraining --> PreModel["Base T5 Model"]
        
        SFTData["Instruction Data\n(BELLE, 1.37M examples)"] --> FineTuning["Supervised Fine-Tuning\n(SFTconfig/sft_train.py)"]
        PreModel --> FineTuning
        FineTuning --> SFTModel["SFT Model"]
        
        DPOData["Preference Pairs\n(80K examples)"] --> DPOTraining["Direct Preference Optimization\n(DpoConfig/dpo_train.py)"]
        SFTModel --> DPOTraining
        DPOTraining --> FinalModel["Final Model"]
    end
```

Key components:
- `ChatTrainer`: Custom trainer supporting:
  - Checkpointing and resuming from any position
  - Dynamic learning rates
  - Distributed training via `accelerate`
  - Mixed precision training
- `MyDataset` and `ParquetDataset`: Dataset implementations with dynamic sequence length
- Integration with Hugging Face's `transformers`, `accelerate`, `trl`, and `peft`

Pre-training characteristics:
- Text-to-Text approach (not masked prediction)
- Dynamic learning rate (1e-4 to 5e-3)
- Streaming data loading for efficient memory usage

SFT characteristics:
- Instruction fine-tuning with BELLE datasets
- Low learning rate (1e-7 to 5e-5)
- Freezes embedding and encoder layers

DPO characteristics:
- Uses preference pairs (chosen/rejected responses)
- Beta parameter for alignment strength
- Support for LoRA adapters

Sources: [README.md:16-32](), [README.md:124-136]()

### Inference System

The inference system handles model loading, text generation, and user interaction:

```mermaid
graph TB
    subgraph "Model Loading"
        HFHub["HuggingFace Hub"] -->|"AutoModelForSeq2SeqLM.from_pretrained"| LoadedModel["TextToTextModel"]
        ModelScope["ModelScope"] -->|"snapshot_download"| LocalFiles["Local Model Files"]
        LocalFiles -->|"from_pretrained"| LoadedModel
    end
    
    subgraph "Text Generation"
        LoadedModel --> ChatBot["ChatBot"]
        ChatBot --> StreamChat["stream_chat()"]
        ChatBot --> Chat["chat()"]
        
        StreamChat --> GreedySearch["Greedy Search"]
        Chat --> BeamSearch["Beam Search"]
        Chat --> Sampling["Sampling"]
        Chat --> Contrastive["Contrastive Search"]
    end
    
    subgraph "User Interfaces"
        ChatBot --> CLIDemo["cli_demo.py"]
        ChatBot --> APIService["api_demo.py (FastAPI)"]
    end
```

Key components:
- `TextToTextModel`: Core model implementation
- `ChatBot`: High-level interface with:
  - `chat`: Complete response generation
  - `stream_chat`: Token-by-token streaming
- Generation methods:
  - Greedy search (fastest, default for streaming)
  - Beam search (higher quality)
  - Sampling (more diverse outputs)
  - Contrastive search

Sources: [README.md:143-178](), [README.md:383-414]()

## Hardware Requirements

The system is designed to be resource-efficient:

| Stage | CPU | RAM | GPU | Storage |
|-------|-----|-----|-----|---------|
| Pre-training | Multi-core | 16GB+ | 4GB VRAM (minimum) | Dataset-dependent |
| SFT & DPO | Modern CPU | 8GB+ | 8GB VRAM (recommended) | ~20GB |
| Inference | Any modern CPU | 4GB+ | 512MB VRAM (minimum) | ~1GB |

The repository includes optimizations for efficient training and inference:
- Stream-based data loading to minimize memory usage
- Mixed precision training (fp16/bf16)
- Dynamic sequence length to save GPU memory
- Support for single-GPU and multi-GPU training

Sources: [README.md:113-124](), [README.md:13-13]()

## Configuration System

The configuration system provides a structured way to manage parameters for different components:

```mermaid
classDiagram
    class TrainConfig {
        +train_file: str
        +tokenizer_dir: str
        +batch_size_per_gpu: int
        +learn_rate: float
        +mixed_precision: str
    }
    
    class SFTconfig {
        +finetune_from_ckp_file: str
        +sft_train_file: str
    }
    
    class DpoConfig {
        +sft_model_file: str
        +dpo_train_file: str
        +beta: float
    }
    
    class InferConfig {
        +model_dir: str
        +max_seq_len: int
    }
    
    TrainConfig --> ChatTrainer: configures
    SFTconfig --> Seq2SeqTrainer: configures
    DpoConfig --> DPOTrainer: configures
    InferConfig --> ChatBot: configures
```

These configuration classes control various aspects of the system, from model architecture to training parameters and inference settings.

Sources: [README.md:282-295](), [README.md:310-328](), [README.md:334-340](), [README.md:363-367]()

## Downstream Task Fine-tuning

The system supports fine-tuning for specific downstream tasks while maintaining dialogue capabilities. An example implementation for triplet information extraction is provided:

| Model | F1 Score | Precision | Recall |
|-------|----------|-----------|--------|
| ChatLM-mini with fine-tuning | 0.74 | 0.75 | 0.73 |
| ChatLM-mini without pre-training | 0.51 | 0.53 | 0.49 |
| Traditional deep learning | 0.80 | 0.79 | 80.1 |

This demonstrates the value of pre-training even when adapting the model to specific tasks.

Sources: [README.md:416-441]()

## Evaluation Results

The model has been evaluated on Chinese benchmarks including C-Eval:

| Category | Correct | Question Count | Accuracy |
|----------|---------|----------------|----------|
| Humanities | 63 | 257 | 24.51% |
| Other | 89 | 384 | 23.18% |
| STEM | 89 | 430 | 20.70% |
| Social Science | 72 | 275 | 26.18% |

These baseline scores reflect the limitations of the small model size and focused training data.

Sources: [README.md:443-452]()

## Getting Started

To use the repository:

1. Clone the repository and install dependencies
2. Download pre-trained model weights or train your own
3. Run the CLI demo or API service

For detailed instructions, see:
- [Installation and Dependencies](#8)
- [Model Training](#5) 
- [Inference and Deployment](#6)

Sources: [README.md:192-223](), [README.md:384-414]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [model/chat_model.py](model/chat_model.py)
- [model/trainer.py](model/trainer.py)

</details>



This document provides a detailed overview of the system architecture for the ChatLM-mini-Chinese project, a 0.2B parameter Chinese language model designed for dialogue tasks. It covers the main components of the system, how they interact with each other, and the overall workflow from training to inference.

For information about installing and using the model, see [Installation and Dependencies](#8). For details about configuration options, see [Configuration System](#3).

## Core System Design

ChatLM-mini-Chinese follows a modular architecture centered around a Text-to-Text Transfer Transformer (T5) model. The system consists of several key components that work together to enable training, fine-tuning, and inference of a lightweight Chinese dialogue model.

### System Architecture Diagram

```mermaid
flowchart TB
    subgraph Config["Configuration System"]
        TrainConfig["TrainConfig"]
        T5ModelConfig["T5ModelConfig"]
        SFTconfig["SFTconfig"]
        DpoConfig["DpoConfig"]
        InferConfig["InferConfig"]
    end
    
    subgraph Data["Data Pipeline"]
        RawData["Raw Data"]
        CleanedData["Cleaned Data"]
        TokenizedData["Tokenized Data"]
        DedupData["Deduplicated Data"]
        ParquetData["Parquet Files"]
    end
    
    subgraph Training["Training System"]
        MyDataset["MyDataset Class"]
        ChatTrainer["ChatTrainer Class"]
        TextToTextModel["TextToTextModel Class"]
    end
    
    subgraph Inference["Inference System"]
        ChatBot["ChatBot Class"]
        CLIDemo["CLI Demo"]
        APIDemo["API Demo"]
    end
    
    RawData --> CleanedData --> TokenizedData --> DedupData --> ParquetData
    ParquetData --> MyDataset
    
    TrainConfig --> ChatTrainer
    T5ModelConfig --> TextToTextModel
    SFTconfig --> ChatTrainer
    DpoConfig --> DPOTrainer
    
    MyDataset --> ChatTrainer
    ChatTrainer --> TextToTextModel
    TextToTextModel --> ChatBot
    
    ChatBot --> CLIDemo
    ChatBot --> APIDemo
    InferConfig --> ChatBot
```

Sources: [README.md:34-53](), [model/trainer.py:34-42](), [model/chat_model.py:7-13]()

## Key Components

The architecture consists of these primary components:

1. **Text-to-Text Model**: Based on the T5 architecture, implemented in the `TextToTextModel` class which extends Hugging Face's `T5ForConditionalGeneration`
2. **Training System**: Centered on the `ChatTrainer` class that handles pretraining, supervised fine-tuning, and evaluation
3. **Data Processing Pipeline**: Handles cleaning, tokenization, deduplication, and conversion to Parquet format
4. **Inference System**: Provides interfaces for model interaction via CLI and API
5. **Configuration System**: Uses various configuration classes to control model behavior

### Component Interactions Diagram

```mermaid
classDiagram
    class ChatTrainer {
        +model: TextToTextModel
        +train(is_keep_training, is_finetune)
        +evaluate(model, tokenizer, dataloader)
        +test(best_epoch)
        +save_model(suffix)
    }
    
    class TextToTextModel {
        +my_generate(input_ids, attention_mask, max_seq_len, search_type)
    }
    
    class MyDataset {
        +tokenizer
        +item_generator()
        +collate_fn(data)
    }
    
    class TrainConfig {
        +train_file
        +tokenizer_dir
        +batch_size_per_gpu
        +learn_rate
    }
    
    class T5ModelConfig {
        +d_model
        +d_ff
        +num_layers
        +num_heads
    }
    
    ChatTrainer --> TextToTextModel : creates and trains
    ChatTrainer --> MyDataset : uses
    TextToTextModel --|> T5ForConditionalGeneration : extends
    ChatTrainer ..> TrainConfig : configured by
    TextToTextModel ..> T5ModelConfig : configured by
```

Sources: [model/trainer.py:34-42](), [model/chat_model.py:7-13]()

## Training Pipeline

The training pipeline consists of three main stages: pretraining, supervised fine-tuning (SFT), and direct preference optimization (DPO). The `ChatTrainer` class is responsible for implementing this pipeline.

### Training Flow Diagram

```mermaid
flowchart LR
    Data[("Parquet\nDataset")] --> MyDataset["MyDataset\nClass"]
    MyDataset --> DataLoader["DataLoader"]
    DataLoader --> ChatTrainer["ChatTrainer"]
    
    subgraph TrainingProcess["Training Process"]
        InitModel["Initialize\nModel"] --> LoadWeights{"Load Weights?"}
        LoadWeights -- "No\n(Pretraining)" --> Train["Train from\nScratch"]
        LoadWeights -- "Yes\n(Fine-tuning)" --> Freeze["Freeze Embedding\n& Encoder"]
        Freeze --> FineTune["Fine-tune\nDecoder"]
        Train --> SaveModel["Save Model\nCheckpoint"]
        FineTune --> SaveModel
    end
    
    ChatTrainer --> InitModel
    TrainConfig["TrainConfig"] --> ChatTrainer
    
    SaveModel -- "Continue\nTraining" --> LoadWeights
    SaveModel -- "Final\nModel" --> FinalModel[("Trained\nModel")]
```

Sources: [model/trainer.py:126-405]()

The key training components and their roles:

1. **ChatTrainer Class**: Manages the entire training process, including:
   - Model initialization and loading
   - Dataset handling
   - Optimization and learning rate scheduling
   - Evaluation and checkpoint saving
   - Progress tracking and logging

2. **Training Configurations**:
   - For pretraining: Uses a large dataset of Chinese text for Text-to-Text training
   - For SFT: Focuses on instruction data, freezing the embedding and encoder layers
   - For DPO: Uses preference pairs to align the model with human preferences

3. **Implementation Details**:
   - Supports multi-GPU training via Accelerator
   - Implements gradient accumulation for efficient memory usage
   - Uses dynamic learning rates with OneCycleLR scheduler
   - Provides checkpoint saving and resumption
   - Evaluates using BLEU-4 scores

### Training Process Flowchart

```mermaid
sequenceDiagram
    participant Config as TrainConfig
    participant Trainer as ChatTrainer
    participant Model as TextToTextModel
    participant Dataset as MyDataset
    participant Optimizer as Adafactor
    
    Config->>Trainer: Configure training parameters
    Trainer->>Dataset: Initialize dataset
    Trainer->>Model: Initialize/load model
    Trainer->>Optimizer: Initialize optimizer
    
    loop For each epoch
        loop For each batch
            Dataset->>Trainer: Provide batch data
            Trainer->>Model: Forward pass
            Model->>Trainer: Return loss
            Trainer->>Optimizer: Backward pass & update
        end
        Trainer->>Model: Evaluate on validation set
        Note over Trainer: Save checkpoint if improved
    end
```

Sources: [model/trainer.py:126-405](), [model/trainer.py:407-462]()

## Model Architecture

The core of the system is the `TextToTextModel` class, which extends Hugging Face's `T5ForConditionalGeneration`. The model follows the Text-to-Text Transfer Transformer (T5) architecture but with modified parameters to reduce its size.

### Key Model Specifications:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Encoder Layers | 10 | Number of transformer layers in encoder (reduced from 12 in T5-base) |
| Decoder Layers | 10 | Number of transformer layers in decoder (reduced from 12 in T5-base) |
| Parameters | 0.2B | Total trainable parameters (approximately 210M accounting for shared weights) |
| Vocabulary Size | 29,298 | Custom vocabulary focused on Chinese with limited English |
| Hidden Size | - | Dimension of hidden representations |
| Feed-forward Size | - | Dimension of feed-forward layers |

Sources: [model/chat_model.py:7-13](), [README.md:102-111]()

### Model Generation

The `TextToTextModel` class provides a custom generation method (`my_generate`) that supports various decoding strategies:

1. **Greedy Search**: Selects the most probable token at each step
2. **Beam Search**: Maintains multiple hypothesis beams during generation
3. **Sampling**: Uses probabilistic sampling with temperature control
4. **Contrastive Search**: Balances token probability with sequence diversity

This method is used for both evaluation during training and for inference in the deployed model.

```mermaid
flowchart TB
    Input["Input Text"] --> Tokenizer["Tokenizer"]
    Tokenizer --> InputIDs["Input IDs"]
    InputIDs --> Model["TextToTextModel"]
    
    subgraph GenerationMethods["Generation Methods"]
        GreedySearch["Greedy\nSearch"]
        BeamSearch["Beam\nSearch"]
        Sampling["Temperature\nSampling"]
        Contrastive["Contrastive\nSearch"]
    end
    
    Model --> |"search_type"| GenerationMethods
    GenerationMethods --> OutputIDs["Output IDs"]
    OutputIDs --> Tokenizer2["Tokenizer"]
    Tokenizer2 --> Output["Output Text"]
```

Sources: [model/chat_model.py:14-74]()

## Data Pipeline

The data pipeline is responsible for processing raw text data into the format required for model training. It consists of several stages:

1. **Data Collection**: Gathering data from various sources (web text, encyclopedias, dialogues, etc.)
2. **Cleaning**: Standardizing and normalizing the text
3. **Deduplication**: Using MinHash techniques to remove duplicates
4. **Tokenization**: Converting text to token IDs using a custom tokenizer
5. **Formatting**: Converting data to Parquet files for efficient loading

### Data Pipeline Flow

```mermaid
flowchart LR
    subgraph Sources["Data Sources"]
        WebText["Web Text"]
        Baike["Baidu QA"]
        Medical["Medical QA"]
        Zhihu["Zhihu KOL"]
        BELLE["BELLE Dataset"]
        Wiki["Wikipedia"]
    end
    
    subgraph Processing["Processing Steps"]
        Clean["Data Cleaning"]
        Format["Format Conversion"]
        TokenizerTrain["Tokenizer Training"]
        Tokenize["Tokenization"]
        Dedupe["DropDatasetDuplicate"]
    end
    
    subgraph Output["Output Datasets"]
        Pretrain["Pretraining Set"]
        SFT["SFT Set"]
        DPO["DPO Set"]
        Eval["Evaluation Set"]
    end
    
    Sources --> Clean
    Clean --> Format
    Format --> TokenizerTrain
    TokenizerTrain --> Tokenize
    Tokenize --> Dedupe
    Dedupe --> Output
```

Sources: [README.md:89-101]()

### Dataset Creation and Loading

The system uses a custom `MyDataset` class for efficient data loading during training. Key features include:

- Support for keeping data in memory or streaming from disk
- Dynamic determination of maximum sequence length based on batch content
- Collation function for batching examples
- Support for multi-GPU training

During training, the dataset is wrapped in a DataLoader that provides batches to the trainer.

Sources: [model/trainer.py:172-183](), [model/trainer.py:187-202]()

## Inference System

The inference system is designed to be lightweight and efficient, allowing the model to run on consumer hardware with limited VRAM (as little as 512MB).

### Inference Pipeline

```mermaid
flowchart LR
    UserInput["User Input"] --> ChatBot["ChatBot Class"]
    
    subgraph ChatBot["ChatBot Implementation"]
        Tokenize["Tokenize Input"]
        Generate["Text Generation"]
        Decode["Decode Output"]
    end
    
    ChatBot --> |"stream_chat()"| StreamOutput["Stream Response"]
    ChatBot --> |"chat()"| BatchOutput["Complete Response"]
    
    subgraph Interfaces["User Interfaces"]
        CLI["CLI Demo"]
        API["API Service"]
    end
    
    StreamOutput --> CLI
    BatchOutput --> API
    
    subgraph GenerationConfig["Generation Parameters"]
        Greedy["Greedy Search"]
        Beam["Beam Search"]
        Sampling["Temperature Sampling"]
        Contrastive["Contrastive Search"]
    end
    
    Generate --> GenerationConfig
```

Sources: [model/chat_model.py:14-74](), [README.md:139-182]()

### Inference Features

The system supports several key inference features:

1. **Stream Chat**: Generates tokens one by one with real-time display
2. **Batch Generation**: Produces complete responses in a single pass
3. **Multiple Search Strategies**: Supports various decoding methods
4. **Low Resource Requirements**: Optimized for running on consumer hardware
5. **API Service**: Provides HTTP endpoints for integration with other systems

Sources: [README.md:383-414]()

## Resource Requirements

The system is designed to be resource-efficient, allowing for training and inference on consumer-grade hardware:

| Operation | Minimum GPU VRAM | Minimum CPU RAM | Notes |
|-----------|-----------------|----------------|-------|
| Pretraining | 4GB | 16GB | With batch_size=1, fp16/bf16 |
| SFT Fine-tuning | 4GB | 16GB | With smaller batch sizes |
| DPO Fine-tuning | 8GB | 16GB | Requires more VRAM than SFT |
| Inference | 512MB | 4GB | With float16 precision |

Sources: [README.md:13](), [README.md:23]()

## Integration with External Libraries

The system integrates with several key libraries from the Hugging Face ecosystem:

1. **Transformers**: Provides the base T5 model implementation
2. **Accelerate**: Enables distributed training across multiple GPUs
3. **PEFT**: Supports parameter-efficient fine-tuning with LoRA
4. **TRL**: Implements reinforcement learning from human feedback

This integration allows the system to leverage state-of-the-art techniques while maintaining code simplicity.

Sources: [README.md:17]()

## Conclusion

The ChatLM-mini-Chinese system architecture is designed to be modular, efficient, and accessible. By breaking down the complex task of language model training and deployment into well-defined components, the system enables the creation of a capable Chinese dialogue model with minimal computational resources.

The architecture supports the complete lifecycle of a language model:
- Data processing and preparation
- Model training and fine-tuning
- Inference and deployment
- Extension to downstream tasks

This modular design allows users to customize various aspects of the system according to their specific needs while maintaining overall functionality.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)
- [model/trainer.py](model/trainer.py)

</details>



The Configuration System in ChatLM-mini-Chinese provides a structured way to control all aspects of model training, fine-tuning, evaluation, and inference. This document details the different configuration classes, their parameters, and how they interact with various components of the system.

## Overview

The configuration system is built using Python's `dataclass` feature and consists of five main configuration classes, each responsible for controlling a specific aspect of the project:

```mermaid
classDiagram
    class T5ModelConfig {
        +d_ff: int
        +d_model: int
        +num_heads: int
        +d_kv: int
        +num_decoder_layers: int
        +num_layers: int
    }
    
    class TrainConfig {
        +epochs: int
        +batch_size_per_gpu: int
        +learn_rate: float
        +mixed_precision: str
        +gradient_accumulation_steps: int
        +tokenizer_dir: str
        +model_file: str
        +train_file: str
        +...other params
    }
    
    class SFTconfig {
        +max_seq_len: int
        +finetune_from_ckp_file: str
        +tokenizer_dir: str
        +sft_train_file: str
        +batch_size: int
        +num_train_epochs: int
        +...other params
    }
    
    class DpoConfig {
        +max_seq_len: int
        +sft_model_file: str
        +dpo_train_file: str
        +beta: float
        +...other params
    }
    
    class InferConfig {
        +max_seq_len: int
        +mixed_precision: str
        +model_dir: str
        +api_key: str
        +host: str
        +port: int
        +...other params
    }
```

Sources: [config.py:1-139]()

## Configuration Classes and Their Purposes

Here's how each configuration class maps to different components in the system:

```mermaid
flowchart TB
    subgraph "Configuration Classes"
        T5ModelConfig["T5ModelConfig
        (Model Architecture)"]
        TrainConfig["TrainConfig
        (Pre-training)"]
        SFTconfig["SFTconfig
        (Supervised Fine-Tuning)"]
        DpoConfig["DpoConfig
        (Direct Preference Optimization)"]
        InferConfig["InferConfig
        (Inference & API)"]
    end
    
    subgraph "System Components"
        ModelArch["TextToTextModel"]
        Trainer["ChatTrainer"]
        SFT["Seq2SeqTrainer"]
        DPO["DPOTrainer"]
        ChatBot["ChatBot"]
        API["api_demo.py"]
        CLI["cli_demo.py"]
    end
    
    T5ModelConfig --> ModelArch
    TrainConfig --> Trainer
    SFTconfig --> SFT
    DpoConfig --> DPO
    InferConfig --> ChatBot
    ChatBot --> API
    ChatBot --> CLI
```

Sources: [config.py:1-139](), [model/trainer.py:34-39]()

## T5ModelConfig

This class defines the architecture parameters for the T5 model used in the project. It controls the size and capabilities of the model.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `d_ff` | int | Feed-forward dimension | 3072 |
| `d_model` | int | Embedding dimension | 768 |
| `num_heads` | int | Number of attention heads | 12 |
| `d_kv` | int | Key-value dimension | 64 |
| `num_decoder_layers` | int | Number of decoder layers | 10 |
| `num_layers` | int | Number of encoder layers | 10 |

Sources: [config.py:129-139]()

## TrainConfig

Controls the pre-training process of the base model. This class contains parameters related to training loop, optimization, model saving, and data files.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `epochs` | int | Number of training epochs | 8 |
| `batch_size_per_gpu` | int | Batch size per GPU | 16 |
| `learn_rate` | float | Learning rate | 0.0001 |
| `div_factor` | int | Learning rate division factor for OneCycleLR | 50 |
| `mixed_precision` | str | Mixed precision type ('no', 'fp16', 'bf16', 'fp8') | "bf16" |
| `gradient_accumulation_steps` | int | Steps for gradient accumulation | 8 |
| `tokenizer_dir` | str | Directory containing the tokenizer | PROJECT_ROOT + '/model_save/' |
| `model_file` | str | Path template for saving model | PROJECT_ROOT + '/model_save/chat_small_t5.{}.bin' |
| `train_file` | str | Path to training dataset | PROJECT_ROOT + '/data/my_train_dataset.parquet' |
| `validation_file` | str | Path to validation dataset | PROJECT_ROOT + '/data/my_valid_dataset.parquet' |
| `test_file` | str | Path to test dataset | PROJECT_ROOT + '/data/my_test_dataset.parquet' |
| `finetune_from_ckp_file` | str | Model file to start fine-tuning from | PROJECT_ROOT + '/model_save/chat_small_t5.best.bin' |
| `logging_steps` | int | Steps between logging updates | 50 |
| `save_steps` | int | Steps between model saves | 10000 |
| `seed` | int | Random seed for reproducibility | 23333 |
| `max_seq_len` | int | Maximum sequence length | 256 |

Sources: [config.py:84-125](), [model/trainer.py:126-404]()

## SFTconfig

Controls the Supervised Fine-Tuning (SFT) process, which adapts the base model for instruction following.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `max_seq_len` | int | Maximum sequence length | 384 + 8 |
| `finetune_from_ckp_file` | str | Model file to start fine-tuning from | PROJECT_ROOT + '/model_save/' |
| `tokenizer_dir` | str | Directory containing the tokenizer | PROJECT_ROOT + '/model_save/' |
| `sft_train_file` | str | Path to SFT training data | PROJECT_ROOT + '/data/sft_train.json' |
| `batch_size` | int | Batch size | 12 |
| `num_train_epochs` | int | Number of training epochs | 4 |
| `gradient_accumulation_steps` | int | Steps for gradient accumulation | 4 |
| `learning_rate` | float | Learning rate | 1e-5 |
| `warmup_steps` | int | Steps for learning rate warmup | 100 |
| `fp16` | bool | Whether to use FP16 precision | True |

Sources: [config.py:60-80]()

## DpoConfig

Controls the Direct Preference Optimization (DPO) process, which aligns the model with human preferences using chosen/rejected response pairs.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `max_seq_len` | int | Maximum sequence length | 512 + 8 |
| `sft_model_file` | str | Path to SFT model checkpoint | PROJECT_ROOT + '/model_save/' |
| `tokenizer_dir` | str | Directory containing the tokenizer | PROJECT_ROOT + '/model_save/' |
| `dpo_train_file` | str | Path to DPO training data | PROJECT_ROOT + '/data/my_dpo_data.json' |
| `dpo_eval_file` | str | Path to DPO evaluation data | PROJECT_ROOT + '/data/my_dpo_eval.json' |
| `per_device_train_batch_size` | int | Batch size per device | 4 |
| `num_train_epochs` | int | Number of training epochs | 4 |
| `gradient_accumulation_steps` | int | Steps for gradient accumulation | 8 |
| `learning_rate` | float | Learning rate | 1e-5 |
| `beta` | float | DPO beta parameter | 0.1 |

Sources: [config.py:30-56]()

## InferConfig

Controls the inference process and API settings for using the trained model.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `max_seq_len` | int | Maximum sequence length for generated responses | 320 |
| `mixed_precision` | str | Mixed precision type | "bf16" |
| `model_dir` | str | Directory containing model and tokenizer | PROJECT_ROOT + '/model_save/' |
| `api_key` | str | API key for authentication | "" |
| `host` | str | Host for API server | '127.0.0.1' |
| `port` | int | Port for API server | 8812 |
| `workers` | int | Number of workers for API server | 1 |
| `log_level` | str | Logging level | 'info' |

Sources: [config.py:8-26]()

## Configuration Usage in Code

Each configuration class is used by different components in the system. Here's how configurations are passed to and used by key components:

### ChatTrainer Initialization

```python
class ChatTrainer:
    def __init__(self, train_config: TrainConfig, model_config: T5ModelConfig, ) -> None:
        self.train_config = train_config
        self.model_config = model_config
        # ... other initialization code
```

The `ChatTrainer` receives both `TrainConfig` and `T5ModelConfig` during initialization, which control training hyperparameters and model architecture respectively.

Sources: [model/trainer.py:34-51]()

### Training Process

```mermaid
flowchart TB
    subgraph "Configuration Flow"
        TrainConfig --> InitTrainer["Initialize ChatTrainer"]
        T5ModelConfig --> InitTrainer
        
        InitTrainer --> CreateDataset["Create MyDataset
        with train_config.train_file
        and train_config.tokenizer_dir"]
        
        CreateDataset --> ConfigureModel["Configure T5Model 
        with model_config"]
        
        ConfigureModel --> SetupTraining["Setup Training Loop
        with train_config.epochs,
        train_config.batch_size_per_gpu,
        train_config.learn_rate"]
        
        SetupTraining --> ConfigureMixedPrecision["Configure Accelerator
        with train_config.mixed_precision"]
        
        ConfigureMixedPrecision --> SaveModel["Save Model
        with train_config.model_file"]
    end
```

Sources: [model/trainer.py:126-404]()

## Customizing Configurations

To use custom configurations, instantiate the appropriate configuration class and modify its attributes:

```python
from config import TrainConfig, T5ModelConfig
from model.trainer import ChatTrainer

# Create configuration objects with default values
train_config = TrainConfig()
model_config = T5ModelConfig()

# Modify configuration parameters as needed
train_config.epochs = 10
train_config.batch_size_per_gpu = 8
train_config.mixed_precision = "fp16"
model_config.num_heads = 8

# Create trainer with custom configurations
trainer = ChatTrainer(train_config=train_config, model_config=model_config)

# Start training with custom configurations
trainer.train()
```

This pattern is used throughout the codebase, making it easy to customize the behavior of the system without modifying the core code.

Sources: [model/trainer.py:600-608]()

## Configuration System File Organization

The entire configuration system is defined in a single file, making it easy to locate and modify all settings in one place:

```mermaid
flowchart LR
    config.py --> T5ModelConfig
    config.py --> TrainConfig
    config.py --> SFTconfig
    config.py --> DpoConfig
    config.py --> InferConfig
    
    T5ModelConfig -.-> model/chat_model.py
    TrainConfig -.-> model/trainer.py
    SFTconfig -.-> sft_train.py
    DpoConfig -.-> dpo_train.py
    InferConfig -.-> api_demo.py
    InferConfig -.-> cli_demo.py
```

Sources: [config.py:1-139]()

## Project Root Path Handling

The configuration system uses a platform-independent way to handle file paths by normalizing backslashes in Windows paths:

```python
PROJECT_ROOT: str = '/'.join(abspath(dirname(__file__)).split('\\')) if '\\' in abspath(dirname(__file__)) else abspath(dirname(__file__))
```

This ensures that configuration paths work correctly across different operating systems.

Sources: [config.py:4-5]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/dataset.py](model/dataset.py)
- [utils/functions.py](utils/functions.py)
- [utils/raw_data_process.py](utils/raw_data_process.py)

</details>



This document explains the data processing workflow used in ChatLM-mini-Chinese, covering the journey from raw data collection to training-ready datasets. The pipeline handles multiple data sources, transforming them into standardized format for model training.

For tokenizer training details, see [Tokenizer Training](#4.2). For information about using these processed datasets in model training, see [Model Training](#5).

## 1. Overview

The data processing pipeline transforms various Chinese text sources into standardized Parquet files used for model training. The pipeline applies cleaning, filtering, deduplication, and formatting operations to ensure high-quality training data.

```mermaid
flowchart TB
    subgraph "Input Data Sources"
        WebText["Web Text\n(4.25M Q&A)"]
        BaiduQA["Baidu Zhidao\n(1.47M Q&A)"]
        Medical["Medical Dialogues"]
        Finance["Finance Q&A"]
        Zhihu["Zhihu KOL"]
        BELLE["BELLE Datasets"]
        Wiki["Wikipedia"]
    end
    
    subgraph "Processing Stages"
        Cleaning["Text Cleaning\n- Remove duplicate punctuation\n- Convert punctuation\n- Fix errors"]
        Filtering["Filtering\n- Response length\n- Quality criteria"]
        Deduplication["Deduplication\n- MinHash algorithm\n- Similarity threshold"]
        Conversion["Format Conversion\n- Parquet files\n- JSON/Text as needed"]
        Splitting["Dataset Splitting\n- Train/Val/Test"]
    end
    
    subgraph "Output Files"
        TrainParquet["Training Dataset\n(my_train_dataset.parquet)"]
        ValidParquet["Validation Dataset\n(my_valid_dataset.parquet)"]
        TestParquet["Test Dataset\n(my_test_dataset.parquet)"]
        TextCorpus["Text Corpus\n(For tokenizer training)"]
    end
    
    WebText --> Cleaning
    BaiduQA --> Cleaning
    Medical --> Cleaning
    Finance --> Cleaning
    Zhihu --> Cleaning
    BELLE --> Cleaning
    Wiki --> Cleaning
    
    Cleaning --> Filtering
    Filtering --> Deduplication
    Deduplication --> Conversion
    Conversion --> Splitting
    
    Splitting --> TrainParquet
    Splitting --> ValidParquet
    Splitting --> TestParquet
    Conversion --> TextCorpus
```

Sources: [utils/raw_data_process.py](), [utils/functions.py:58-101]()

## 2. Data Sources

The pipeline processes multiple Chinese language data sources, each requiring specific handling:

| Data Source | Description | Size | Processing Function |
|-------------|-------------|------|---------------------|
| Web Text | Community Q&A knowledge dataset | 4.25M entries | `process_web_text` |
| Baidu Zhidao | Knowledge Q&A dataset | 1.47M entries | `process_bake_qa` |
| Medical Dialogue | Chinese medical Q&A datasets | Multiple files | `process_chinese_medical_datasets` |
| Finance Q&A | Financial domain QA | Single dataset | `process_finace_dataset` |
| Zhihu KOL | Question-answering from Zhihu | Multiple files | `process_zhihu_kol_dataset` |
| BELLE | Knowledge-enhanced dataset | Multiple files | `process_belle_knowledge_enhanced_dataset` |
| Wikipedia | Chinese encyclopedia | Single file | `process_zh_wiki_data_to_datset` |

Each dataset is transformed into a prompt-response pair format, where:
- **Prompt**: The question or instruction text
- **Response**: The answer or completion text

Sources: [utils/raw_data_process.py:170-214](), [utils/raw_data_process.py:210-264](), [utils/raw_data_process.py:286-362](), [utils/raw_data_process.py:365-424](), [utils/raw_data_process.py:427-496](), [utils/raw_data_process.py:499-550](), [utils/raw_data_process.py:599-714]()

## 3. Processing Steps

### 3.1. Text Cleaning

The pipeline applies several text cleaning operations:

```mermaid
flowchart LR
    RawText["Raw Text"] --> RemoveDuplicate["Remove Duplicate\nPunctuation"]
    RemoveDuplicate --> ConvertPunct["Convert English\nPunctuation to Chinese"]
    ConvertPunct --> SpaceHandling["Space\nHandling"]
    SpaceHandling --> SpecialChar["Special Character\nProcessing"]
    SpecialChar --> CleanedText["Cleaned Text"]
```

Key cleaning functions:
- `remove_duplicate_punctuation`: Removes consecutive punctuation marks and converts spaces to commas
- `convert_en_punctuation_to_zh_punct`: Converts English punctuation to Chinese equivalents
- For Wikipedia: Traditional to simplified Chinese conversion using OpenCC

Sources: [utils/raw_data_process.py:45-62](), [utils/raw_data_process.py:64-71](), [utils/raw_data_process.py:552-597]()

### 3.2. Filtering and Selection

Each dataset uses specific filtering criteria to maintain quality:

- **WebText**: Keep entries with star ratings ≥ 5 and response length ≥ 10 characters
- **Baidu QA**: Response length ≥ 15 characters
- **Medical Dialogue**: Response length ≥ 15 characters
- **Finance Q&A**: Prompt length ≥ 10 characters, response length ≥ 15 characters
- **Zhihu KOL**: Prompt length ≥ 4 characters, response length ≥ 10 characters
- **BELLE**: Remove translation tasks and table-formatting tasks

Additionally, similarity between title and description fields is calculated using Dice similarity to determine if they should be combined or just use one:

```python
# Similarity calculation example
def get_sentences_dice_similarity(st_a: str, st_b: str) -> float:
    '''
    Calculates Dice similarity between two sentences
    s(a, b) = 2 * len(set(a) & set(b)) / (len(set(a)) + len(set(b)))
    '''
    set_a, set_b = set(st_a), set(st_b)
    total_len = len(set_a) + len(set_b)
    
    if total_len == 0: 
        return 0.0

    inter_set = set_a & set_b
    
    return (2 * len(inter_set)) / total_len
```

Sources: [utils/raw_data_process.py:73-85](), [utils/raw_data_process.py:188-202](), [utils/raw_data_process.py:231-259]()

### 3.3. Deduplication

The pipeline detects and removes duplicate or highly similar documents using MinHash algorithm:

```mermaid
flowchart LR
    InputData["Input Dataset"] --> HashFunction["MinHash\nAlgorithm"]
    HashFunction --> LSH["Locality Sensitive\nHashing"]
    LSH --> SimilarityCheck["Check Against\nThreshold (0.85)"]
    SimilarityCheck --> DuplicateIndexes["Identify Duplicate\nIndexes"]
    DuplicateIndexes --> FilteredData["Filtered Dataset"]
```

The `DropDatasetDuplicate` class:
- Creates document signatures using MinHash
- Uses Locality-Sensitive Hashing (LSH) to efficiently find similar documents
- Sets similarity threshold (default 0.85)
- Returns indexes of duplicate documents to be removed

Sources: [utils/functions.py:58-101](), [utils/raw_data_process.py:769-821]()

### 3.4. Format Standardization

All datasets are converted to a standard Parquet format with two primary fields:
- `prompt`: The input text (question or instruction)
- `response`: The target output text (answer or completion)

```python
# Standard schema example
write_dict = {
    "prompt": prompt,
    "response": response,
}
```

The `read_and_write_template` function processes input files using callback functions specific to each dataset type, then writes the results to Parquet format in batches.

Sources: [utils/raw_data_process.py:87-95](), [utils/raw_data_process.py:98-164]()

### 3.5. Dataset Creation and Splitting

After processing individual data sources, the pipeline:

1. Merges all datasets into a single file
2. Shuffles the data
3. Splits into train/validation/test sets

```mermaid
flowchart TB
    ProcessedDatasets["Individual\nProcessed Datasets"] --> MergeDatasets["Merge Datasets\n(merge_dataset_as_single_file)"]
    MergeDatasets --> Deduplicate["Remove Duplicates\n(remove_dataset_duplicate_rows)"]
    Deduplicate --> ShuffleData["Shuffle Dataset\n(shuffle_parquet_dataset)"]
    ShuffleData --> SplitDatasets["Split Dataset\n(split_train_valid_test_datasets)"]
    SplitDatasets --> Train["Training Set\n(91%)"]
    SplitDatasets --> Test["Test Set\n(8.75%)"]
    SplitDatasets --> Valid["Validation Set\n(0.25%)"]
```

The default split ratio is:
- Training: 91%
- Test: 8.75%
- Validation: 0.25%

Sources: [utils/raw_data_process.py:718-766](), [utils/raw_data_process.py:822-842](), [utils/raw_data_process.py:917-974]()

## 4. Dataset Classes

The repository provides two dataset classes for loading the processed data during training:

### 4.1. MyDataset

`MyDataset` is a PyTorch dataset class for reading Parquet files:

```mermaid
classDiagram
    class MyDataset {
        +parquet_file: str
        +tokenizer_dir: str
        +keep_in_memory: bool
        +max_seq_len: int
        +buffer_size: int
        +__init__(parquet_file, tokenizer_dir, keep_in_memory, max_seq_len, buffer_size)
        +item_generator() tuple
        +__getitem__(index) tuple
        +collate_fn(data) dict
        +__len__() int
    }
```

Key features:
- Option to keep data in memory or stream it (for memory efficiency)
- Buffer-based approach for large datasets
- Adds `[EOS]` tokens to both prompt and response
- Built-in collate function for DataLoader

Sources: [model/dataset.py:19-123]()

### 4.2. ParquetDataset

`ParquetDataset` uses HuggingFace's `load_dataset` method:

```mermaid
classDiagram
    class ParquetDataset {
        +parquet_file: Union[str, dict]
        +tokenizer_dir: str
        +keep_in_memory: bool
        +cache_dir: str
        +buffer_size: int
        +max_len: int
        +seed: int
        +__init__(parquet_file, tokenizer_dir, keep_in_memory, cache_dir, buffer_size, max_len, seed)
        +precess_batch_func(item, max_len) dict
        +collate_fn(data) dict
        +__getitem__(index) datasets.Dataset
        +get_dataset_size(split_name) int
        +get_tokenizer() PreTrainedTokenizerFast
    }
```

Key features:
- Supports multiple dataset splits (train/validation/test)
- Streaming capabilities for large datasets
- Efficient batched processing
- Integrates with HuggingFace datasets ecosystem

Sources: [model/dataset.py:125-254]()

## 5. Data Format Conversions

The pipeline can convert between different formats as needed:

### 5.1. Parquet to Text Conversion

For tokenizer training, Parquet files are converted to plain text:

```python
# Simplified schema
parquet_file = "/data/my_dataset.parquet"
txt_file = "/data/my_corpus.txt"
separator = "[SEP]"  # Separator between prompt and response
```

The function `parquet_to_text` reads Parquet files and writes content as plain text with separators, which is needed for training tokenizers.

Sources: [utils/raw_data_process.py:975-1004]()

### 5.2. Parquet to JSON Conversion

For certain training workflows, Parquet files can be converted to JSON:

```python
# Schema example
json_data = [
    {
        "prompt": "What is machine learning?",
        "response": "Machine learning is..."
    },
    ...
]
```

The function `parquet_to_json` handles this conversion for compatibility with other tools and training scripts.

Sources: [utils/raw_data_process.py:1005-1030]()

## 6. Usage and Implementation Examples

### 6.1. Processing a New Dataset

To process a new dataset, follow this pattern:

1. Create a processing function that transforms your data format into prompt-response pairs
2. Use the `read_and_write_template` function to apply your processing
3. Merge the new dataset with existing ones

Example processing function:

```python
def process_function(line: str) -> dict:
    # Parse input
    item = ujson.loads(line)
    
    # Apply filtering criteria
    if len(item['answer']) < min_length: 
        return None
    
    # Clean text
    prompt = remove_duplicate_punctuation(item['question'])
    response = remove_duplicate_punctuation(item['answer'])
    
    # Return in standard format
    return {
        "prompt": prompt,
        "response": response,
    }
```

### 6.2. Loading Datasets for Training

Using the `ParquetDataset` class:

```python
from torch.utils.data import DataLoader

# Load dataset (supports multiple splits)
dataset = ParquetDataset(
    parquet_file={
        'train': '/data/my_train_dataset.parquet',
        'validation': '/data/my_valid_dataset.parquet'
    },
    tokenizer_dir='/model_save/tokenizer',
    keep_in_memory=True,
    max_len=512
)

# Create dataloaders
train_dataloader = DataLoader(
    dataset['train'], 
    batch_size=32, 
    collate_fn=dataset.collate_fn
)

validation_dataloader = DataLoader(
    dataset['validation'], 
    batch_size=32, 
    collate_fn=dataset.collate_fn
)
```

Sources: [model/dataset.py:258-288]()

## 7. Data Statistics and Analysis

The pipeline includes functionality to analyze processed datasets:

- `count_my_parquet_data`: Counts records in Parquet files
- `dataset_length_cnt`: Analyzes prompt and response length distributions

Example statistics visualization:

```mermaid
flowchart LR
    subgraph "Length Distribution"
        Prompt["Prompt Length\nMostly 10-100 chars"]
        Response["Response Length\nMostly 50-300 chars"]
    end
    
    subgraph "Dataset Sizes"
        Train["Training Set\n(~90%)"]
        Valid["Validation Set\n(~0.25%)"]
        Test["Test Set\n(~8.75%)"]
    end
```

The pipeline also generates visualizations of length distributions to help with model parameter decisions such as maximum sequence length.

Sources: [utils/raw_data_process.py:875-914](), [utils/raw_data_process.py:1031-1098]()

## 8. Summary

The data processing pipeline transforms diverse Chinese language data sources into standardized, high-quality datasets for training the ChatLM-mini-Chinese model. It implements:

1. Flexible data cleaning and transformation
2. Quality filtering
3. Efficient deduplication
4. Format standardization and conversion
5. Dataset splitting and analysis

The resulting datasets provide the foundation for all subsequent model training steps, including tokenizer training, pre-training, supervised fine-tuning, and DPO optimization.

Sources: [utils/raw_data_process.py](), [model/dataset.py](), [utils/functions.py:58-101]()

---

# Page: Data Preparation and Deduplication

# Data Preparation and Deduplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [utils/functions.py](utils/functions.py)
- [utils/raw_data_process.py](utils/raw_data_process.py)

</details>



This document describes the data preparation and deduplication process for the ChatLM-mini-Chinese project. It covers the workflow for cleaning, normalizing, and deduplicating training data from various sources, resulting in high-quality datasets for model training. This page focuses on the technical implementation of text processing and dataset management; for information on tokenizer training, see [Tokenizer Training](#4.2).

## 1. Overview

The ChatLM-mini-Chinese model is trained on a diverse collection of Chinese text data. Before training, raw text data undergoes several processing steps to ensure quality and reduce redundancy. The data preparation pipeline transforms over 10 million raw text entries into approximately 10.23 million cleaned, deduplicated training samples.

```mermaid
flowchart TD
    subgraph "Data Preparation Pipeline"
        direction TB
        A["Raw Text Data"] --> B["Text Cleaning & Normalization"]
        B --> C["Data Filtering"]
        C --> D["Format Conversion"]
        D --> E["Document Deduplication"]
        E --> F["Dataset Merging & Shuffling"]
        F --> G["Train/Valid/Test Split"]
        G --> H["Final Parquet Datasets"]
    end
```

Sources: [utils/raw_data_process.py:45-63](), [README.md:89-101]()

## 2. Data Sources and Cleaning

The training data comes from multiple public Chinese dialogue datasets, each requiring specific cleaning procedures.

### 2.1 Data Sources

The following table lists all data sources used in the project:

| Dataset | Raw Count | Cleaned Count | Description |
|---------|-----------|--------------|-------------|
| Webtext2019zh | 4.1M | 2.6M | Community Q&A knowledge dataset |
| Baike QA 2019 | 1.4M | 1.3M | Encyclopedia Q&A data |
| Chinese Medical Dialogue | 790K | 790K | Medical domain Q&A |
| ~~Finance Industry Q&A~~ | 770K | 520K | Financial Q&A (not used due to poor quality) |
| Zhihu KOL | 1M | 970K | Zhihu (Chinese Quora) Q&A data |
| BELLE | 3.7M | 3.38M | Instruction training data |
| Wikipedia | N/A | 1.19M | Wikipedia articles formatted as Q&A |

Sources: [README.md:89-101](), [utils/raw_data_process.py:169-180]()

### 2.2 Cleaning Process

Each dataset undergoes specialized cleaning routines implemented in the `raw_data_process.py` file. The general cleaning procedure includes:

1. **Text normalization**: Converting traditional Chinese to simplified, standardizing punctuation
2. **Redundant content removal**: Removing duplicate punctuation, unnecessary whitespace
3. **Content filtering**: Removing entries with insufficient length or low quality
4. **Special case handling**: Addressing dataset-specific issues

```mermaid
flowchart LR
    subgraph "Text Cleaning Pipeline"
        direction LR
        A["Raw Text"] --> B["Traditional to Simplified Chinese"]
        B --> C["Punctuation Normalization"]
        C --> D["Redundant Content Removal"]
        D --> E["Length Filtering"]
        E --> F["Cleaned Text"]
    end
```

Sources: [utils/raw_data_process.py:32-86](), [utils/raw_data_process.py:573-579]()

### 2.3 Key Text Cleaning Functions

Several utility functions handle the text cleaning process:

- `remove_duplicate_punctuation`: Removes consecutive punctuation and normalizes spaces
- `convert_en_punctuation_to_zh_punct`: Converts English punctuation to Chinese equivalents
- `get_sentences_dice_similarity`: Calculates Dice similarity between text segments
- `process_function`: Dataset-specific implementations that apply cleaning rules

Example text cleaning for webtext dataset:

```python
# Data cleaning steps
prompt = remove_duplicate_punctuation(item['title'])
response = remove_duplicate_punctuation(item['content'])
```

Sources: [utils/raw_data_process.py:45-63](), [utils/raw_data_process.py:194-202]()

## 3. Document Deduplication

A critical step in the data preparation pipeline is document deduplication, which prevents the model from memorizing duplicate content and ensures training efficiency.

### 3.1 MinHash-based Deduplication

The project uses MinHash and Locality-Sensitive Hashing (LSH) for efficient identification of similar documents. This approach is implemented in the `DropDatasetDuplicate` class.

```mermaid
flowchart TD
    subgraph "MinHash-based Deduplication Process"
        direction TB
        A["Document Text"] --> B["Text Normalization"]
        B --> C["Apply MinHash Function"]
        C --> D["Query LSH Index for Similar Documents"]
        D --> E["Record Similar Document Clusters"]
        E --> F["Identify Documents for Removal"]
        F --> G["Filter Dataset"]
    end
```

Sources: [utils/functions.py:49-101](), [utils/raw_data_process.py:769-820]()

### 3.2 Deduplication Implementation Details

The deduplication process works as follows:

1. A `DropDatasetDuplicate` instance is created with a configurable similarity threshold (default: 0.85)
2. Documents are normalized by removing punctuation and retaining only Chinese and English text
3. Each document is converted to a MinHash signature
4. The LSH index is queried to find similar documents already in the index
5. Document similarity relationships are tracked in a cluster data structure
6. After processing all documents, duplicates are identified and removed from the dataset

Key code from the deduplication implementation:

```python
# Create deduplication instance
drop_dataset_duplicate = DropDatasetDuplicate(threshold=0.85, num_perm=256)

# Process each document
for prompt, response in zip(parquet_table['prompt'], parquet_table['response']):
    row_index += 1
    doc = f"{prompt.as_py()}{response.as_py()}"
    drop_dataset_duplicate.add_doc(index=row_index, doc=doc)

# Get indices of duplicate documents
need_to_drop_indexs = drop_dataset_duplicate.get_duplicate_indexs()
```

Sources: [utils/functions.py:58-101](), [utils/raw_data_process.py:783-797]()

### 3.3 DropDatasetDuplicate Class

The `DropDatasetDuplicate` class handles document deduplication with the following key methods:

- `__init__`: Initializes the deduplication engine with similarity threshold and MinHash parameters
- `add_doc`: Processes a document, adding it to the LSH index and tracking similarity relationships
- `get_duplicate_indexs`: Returns indices of duplicate documents that should be removed

```mermaid
classDiagram
    class DropDatasetDuplicate {
        +similar_index_cluster: dict
        +data_lsh: MinHashLSH
        +num_perm: int
        +__init__(threshold, num_perm)
        +add_doc(index, doc)
        +get_duplicate_indexs()
    }
    class MinHashLSH {
        +threshold: float
        +num_perm: int
        +insert(key, minhash)
        +query(minhash)
    }
    DropDatasetDuplicate --> MinHashLSH: uses
```

Sources: [utils/functions.py:58-101]()

## 4. Dataset Construction Workflow

The overall dataset construction workflow involves processing individual datasets, merging them, deduplicating the combined dataset, and splitting it into training, validation, and test sets.

### 4.1 Individual Dataset Processing

Each dataset is processed using dataset-specific functions:

- `process_web_text`: Community Q&A data
- `process_bake_qa`: Encyclopedia Q&A data
- `process_chinese_medical_datasets`: Medical dialogue data
- `process_finace_dataset`: Financial Q&A data
- `process_zhihu_kol_dataset`: Zhihu Q&A data
- `process_belle_knowledge_enhanced_dataset`: BELLE instruction data
- `process_zh_wiki_data_to_datset`: Wikipedia data

These functions handle dataset-specific cleaning and save the processed data to Parquet files.

Sources: [utils/raw_data_process.py:170-180](), [utils/raw_data_process.py:499-550]()

### 4.2 Merging and Deduplication

After processing individual datasets, the following steps occur:

1. `merge_dataset_as_single_file`: Combines all datasets into a single Parquet file
2. `remove_dataset_duplicate_rows`: Deduplicates the merged dataset using MinHash
3. `shuffle_parquet_dataset`: Randomly shuffles the deduplicated dataset

```mermaid
flowchart TD
    subgraph "Dataset Construction Process"
        direction TB
        A1["Webtext Dataset"] --> M["merge_dataset_as_single_file"]
        A2["Baike Dataset"] --> M
        A3["Medical Dataset"] --> M
        A4["Zhihu Dataset"] --> M
        A5["BELLE Dataset"] --> M
        A6["Wikipedia Dataset"] --> M
        M --> B["Combined Dataset"]
        B --> C["remove_dataset_duplicate_rows"]
        C --> D["Deduplicated Dataset"]
        D --> E["shuffle_parquet_dataset"]
        E --> F["Shuffled Dataset"]
        F --> G["split_train_valid_test_datasets"]
        G --> H1["Training Dataset"]
        G --> H2["Validation Dataset"]
        G --> H3["Test Dataset"]
    end
```

Sources: [utils/raw_data_process.py:718-767](), [utils/raw_data_process.py:769-820](), [utils/raw_data_process.py:822-841]()

### 4.3 Train/Valid/Test Splitting

The final step divides the processed dataset into training, validation, and test sets:

- `split_train_valid_test_datasets`: Splits the dataset according to specified ratios
  - Training: 91% of data
  - Test: 8.75% of data
  - Validation: 0.25% of data

Each subset is saved as a separate Parquet file for use in model training.

Sources: [utils/raw_data_process.py:917-973]()

## 5. Output Format and Dataset Characteristics

### 5.1 Parquet File Structure

The processed data is stored in Parquet files with a simple schema containing two columns:

| Column | Description |
|--------|-------------|
| prompt | Input text (question, instruction, etc.) |
| response | Expected output text (answer, response, etc.) |

Example of a processed entry:

```json
{
    "prompt": "对于花园街，你有什么了解或看法吗？",
    "response": "花园街（是香港油尖旺区的一条富有特色的街道，位于九龙旺角东部，北至界限街，南至登打士街，与通菜街及洗衣街等街道平行。现时这条街道是香港著名的购物区之一。..."
}
```

Sources: [README.md:276-281](), [utils/raw_data_process.py:143-146]()

### 5.2 Dataset Statistics

The data processing pipeline analyzes and reports various statistics about the processed datasets:

- `count_my_parquet_data`: Counts and displays the number of entries in each dataset
- `dataset_length_cnt`: Analyzes and plots the length distribution of prompts and responses

The final processed dataset contains approximately 10.23 million entries, with text lengths optimized for efficient training.

Sources: [utils/raw_data_process.py:875-914](), [utils/raw_data_process.py:1031-1098]()

## 6. Usage in the Training Pipeline

The processed datasets are used throughout the training pipeline:

1. **Tokenizer Training**: The combined dataset is used to train the tokenizer
2. **Pre-training**: The training dataset is used for Text-to-Text pre-training
3. **SFT**: BELLE instruction data is used for Supervised Fine-Tuning
4. **DPO**: Specialized preference datasets are used for Direct Preference Optimization

```mermaid
flowchart LR
    subgraph "Dataset Usage in Training Pipeline"
        direction LR
        A["Processed Datasets"] --> B["Tokenizer Training"]
        A --> C["Text-to-Text Pre-training"]
        A --> D["Supervised Fine-Tuning"]
        A --> E["Direct Preference Optimization"]
    end
```

Sources: [README.md:89-101](), [utils/raw_data_process.py:1151-1216]()

## 7. Conclusion

The data preparation and deduplication process is a critical component of the ChatLM-mini-Chinese pipeline. It transforms raw, unstructured text data into clean, deduplicated, and structured datasets suitable for model training. The MinHash-based deduplication approach efficiently identifies and removes similar documents, ensuring the model learns from diverse content rather than memorizing duplicates.

The processed datasets, saved in Parquet format, provide the foundation for tokenizer training, model pre-training, fine-tuning, and optimization stages in the ChatLM-mini-Chinese model development workflow.

Sources: [README.md:89-101](), [utils/raw_data_process.py:1151-1216]()

---

# Page: Tokenizer Training

# Tokenizer Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train_tokenizer.py](train_tokenizer.py)
- [utils/train_tokenizer.ipynb](utils/train_tokenizer.ipynb)

</details>



## Purpose and Scope

This document explains the tokenizer training process for the ChatLM-mini-Chinese model. The tokenizer is a critical component that converts text between human-readable natural language and the numerical token IDs that the model processes. This page covers corpus preparation, tokenizer types (character-level vs byte-level), training methods, and practical implementation details.

For information about data preparation before tokenization, see [Data Preparation and Deduplication](#4.1).

Sources: [README.md:20-22](), [README.md:125-127]()

## Tokenizer Types

The ChatLM-mini-Chinese project supports two types of tokenizers:

### Character-level Tokenization

Character-level tokenization processes text as sequences of characters with special handling for punctuation, digits, and whitespace. This approach generally produces more readable tokens and is more intuitive for debugging.

Example output:
```
Original: "这是一段中英混输的句子, （chinese and English, here are words.）"
Tokens: ['▁这是', '一段', '中英', '混', '输', '的', '句子', '▁,', '▁(', '▁ch', 'inese', '▁and', '▁Eng', 'lish', '▁,', '▁h', 'ere', '▁', 'are', '▁w', 'ord', 's', '▁.', '▁)']
```

### Byte-level Tokenization

Byte-level tokenization processes text as sequences of bytes, which ensures that any text (including unseen characters) can be tokenized without introducing unknown tokens. It uses a byte-level BPE algorithm that can represent any Unicode character.

Example output:
```
Original: "这是一段中英混输的句子, （chinese and English, here are words.）"
Tokens: ['Ġè¿Ļæĺ¯', 'ä¸Ģæ®µ', 'ä¸Ńèĭ±', 'æ··', 'è¾ĵ', 'çļĦ', 'åı¥åŃĲ', 'Ġ,', 'Ġ(', 'Ġch', 'inese', 'Ġand', 'ĠEng', 'lish', 'Ġ,', 'Ġh', 'ere', 'Ġare', 'Ġw', 'ord', 's', 'Ġ.', 'Ġ)']
```

Sources: [train_tokenizer.py:22-90](), [README.md:250-315]()

## Tokenizer Training Workflow

### Tokenizer Training Process

```mermaid
flowchart TB
    subgraph "Corpus Preparation"
        A["Text Sources"] --> B["Wiki Dump"]
        B --> C["WikiExtractor"]
        C --> D["OpenCC"]
        D --> E["wiki.simple.txt"]
    end

    subgraph "Tokenizer Training"
        E --> F["get_training_corpus()"]
        F --> G["Tokenizer Object"]
        G --> H["BPE Training"]
        H --> I["Add Special Tokens"]
        I --> J["Save Tokenizer"]
    end

    subgraph "Tokenizer Conversion"
        J --> K["PreTrainedTokenizerFast"]
        K --> L["Save Fast Tokenizer"]
    end
```

Sources: [train_tokenizer.py:22-126](), [README.md:240-250]()

## Preparing the Training Corpus

A high-quality tokenizer requires a comprehensive corpus that covers the language domain it will be used for. The project primarily uses Chinese Wikipedia, but recommends adding diverse text sources.

### Corpus Sources
- Chinese Wikipedia (primary source)
- Optional additions: code, papers, blogs, dialogues

### Processing Steps
1. Download Chinese Wikipedia dump from [zhwiki](https://dumps.wikimedia.org/zhwiki/)
2. Extract text using [WikiExtractor](https://github.com/apertium/WikiExtractor)
3. Convert to simplified Chinese using OpenCC
4. Place the resulting `wiki.simple.txt` in the project's `data` directory

### Resource Considerations
- **Memory Usage**: Training a 1.7GB corpus requires ~48GB of memory
- **Processing Time**: ~1 hour on a 13600K CPU
- **Sampling Strategy**: For corpora >2GB, consider sampling by category/proportion

Sources: [README.md:240-250](), [utils/train_tokenizer.ipynb:76-88]()

## Training Methods

The project supports two main approaches for tokenizer training:

### 1. Huggingface Tokenizers (Recommended)

```mermaid
classDiagram
    class train_my_huggingface_wiki_tokenizer {
        +cropus_file: str
        +max_train_line: int
        +vocab_size: int
        +token_type: str
    }
    
    class get_training_corpus {
        +buffer_size: int
        +chunk_len: int
        +yield buffer
    }
    
    class BpeTrainer {
        +vocab_size: int
        +min_frequency: int
        +special_tokens: list
    }
    
    class PreTrainedTokenizerFast {
        +tokenizer_object
        +unk_token
        +pad_token
        +special_tokens
    }
    
    train_my_huggingface_wiki_tokenizer --> get_training_corpus: uses
    train_my_huggingface_wiki_tokenizer --> BpeTrainer: configures
    train_my_huggingface_wiki_tokenizer --> PreTrainedTokenizerFast: creates
```

This method uses Huggingface's tokenizers library with the following specifications:
- **Requirements**: At least 32GB of memory
- **Processing Time**: ~30 minutes
- **Features**:
  - Supports both character-level and byte-level tokenization
  - Uses BPE for efficient vocabulary building
  - Adds special tokens like `[PAD]`, `[EOS]`, `[SEP]`, `[BOS]`, `[CLS]`, `[MASK]`, `[UNK]`
  - Converts the trained tokenizer to a `PreTrainedTokenizerFast` for Huggingface compatibility

### 2. SentencePiece

An alternative approach using the SentencePiece library:
- **Limitations**: Only handles up to 300 million lines and can cause OOM with 16GB memory
- **Features**: Uses BPE for tokenization

Sources: [train_tokenizer.py:22-126](), [train_tokenizer.py:128-146]()

## Implementation Details

### Character-level Tokenizer Configuration

```python
# Character-level tokenizer initialization
model = BPE(unk_token="[UNK]")
tokenizer = Tokenizer(model)

# Normalizer for UTF characters (e.g., full-width to half-width conversion)
tokenizer.normalizer = tokenizers.normalizers.Sequence([NFKC()])

# Pre-tokenizer sequence
tokenizer.pre_tokenizer = tokenizers.pre_tokenizers.Sequence(
    [Punctuation(), Digits(individual_digits=True), Metaspace()]
)

# Special tokens
tokenizer.add_special_tokens(["[PAD]","[EOS]","[SEP]","[BOS]", "[CLS]", "[MASK]", "[UNK]"])
tokenizer.decoder = decoders.Metaspace()
```

### Byte-level Tokenizer Configuration

```python
# Byte-level tokenizer initialization (no unk_token needed)
model = BPE()
tokenizer = Tokenizer(model)

# Pre-tokenizer
tokenizer.pre_tokenizer = tokenizers.pre_tokenizers.ByteLevel(add_prefix_space=False, use_regex=True)

# Special tokens
tokenizer.add_special_tokens(["[PAD]","[EOS]","[SEP]","[BOS]", "[CLS]", "[MASK]", "[UNK]"])
tokenizer.decoder = decoders.ByteLevel(add_prefix_space=False, use_regex=True)
tokenizer.post_processor = tokenizers.processors.ByteLevel(trim_offsets=False)
```

Sources: [train_tokenizer.py:63-90](), [utils/train_tokenizer.ipynb:214-250]()

## Corpus Chunking Strategy

A key component of the training process is the `get_training_corpus()` function, which:
1. Reads the corpus file line by line
2. Aggregates lines into chunks of specified length (default 2048 characters)
3. Groups chunks into buffers of specified size (default 1000 chunks)
4. Yields one buffer at a time to the tokenizer trainer

This streaming approach allows processing large corpora without loading the entire text into memory at once.

```python
def get_training_corpus(buffer_size=1000, chunk_len=2048):
    buffer = []
    with open(cropus_file, 'r', encoding='utf-8') as f_read:
        cur_chunk_txt, txt_len = [], 0
        for line in f_read:
            cur_chunk_txt.append(line)
            txt_len += len(line)
            
            if txt_len >= chunk_len:
                buffer.append(''.join(cur_chunk_txt))
                cur_chunk_txt, txt_len = [], 0
            
            if len(buffer) >= buffer_size:
                yield buffer
                buffer = []
        
        # Yield remaining buffer
        if buffer: yield buffer
```

Sources: [train_tokenizer.py:33-60](), [utils/train_tokenizer.ipynb:104-129]()

## Training Process and Parameters

### Training Configuration

The training uses a `BpeTrainer` with the following parameters:
- `vocab_size`: 40,960 (default)
- `min_frequency`: 100 (minimum frequency for a token to be included)
- `special_tokens`: `["[PAD]", "[EOS]", "[SEP]", "[BOS]", "[CLS]", "[MASK]", "[UNK]"]`

After training, the tokenizer is converted to a `PreTrainedTokenizerFast` for compatibility with the Huggingface ecosystem, with special tokens explicitly mapped.

Sources: [train_tokenizer.py:92-118](), [utils/train_tokenizer.ipynb:258-271]()

## Tokenizer Usage Example

After training, the tokenizer can be loaded and used as follows:

```python
from transformers import AutoTokenizer

# Load tokenizer
tokenizer = AutoTokenizer.from_pretrained('path/to/hf_tokenizer')

# Example text
txt = '这是一段中英混输的句子, （chinese and English, here are words.）'

# Tokenize
tokens = tokenizer.tokenize(txt)
print(tokens)

# Encode to IDs and decode back to text
ids = tokenizer.encode(txt)
decoded_txt = tokenizer.decode(ids, skip_special_tokens=True, clean_up_tokenization_spaces=True)
print(decoded_txt)
```

Sources: [utils/train_tokenizer.ipynb:302-315]()

## Integration with Model Training

The trained tokenizer is an essential component for the full training pipeline, serving as the interface between raw text and the numerical representations processed by the model. The tokenizer is used in:

1. **Preprocessing training data**: Converting raw text to token IDs
2. **Text generation during inference**: Converting model outputs back to human-readable text
3. **Handling special tokens**: Managing padding, end-of-sequence markers, and other special tokens

For the next step in the training pipeline, see [Pre-Training](#5.1).

Sources: [README.md:89-101]()

---

# Page: Model Training

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/trainer.py](model/trainer.py)

</details>



This page provides a comprehensive overview of the model training process in ChatLM-mini-Chinese. It explains the complete training pipeline, including the core components, configuration options, and workflow from pre-training to preference optimization. For details about specific training stages, see [Pre-Training](#5.1), [Supervised Fine-Tuning (SFT)](#5.2), and [Direct Preference Optimization (DPO)](#5.3).

## Training Pipeline Overview

The ChatLM-mini-Chinese training pipeline consists of three sequential stages that progressively improve the model's capabilities:

1. **Text-to-Text Pre-training**: The initial stage where the T5 model learns basic language understanding and generation from large-scale data.
2. **Supervised Fine-Tuning (SFT)**: The model is fine-tuned on instruction data to better follow human requirements.
3. **Direct Preference Optimization (DPO)**: Further optimization to align the model with human preferences.

### Training Pipeline Diagram

```mermaid
flowchart TB
    subgraph "Training System Architecture"
        datasets["Training Datasets"] --> pretrainStage["Pre-training Stage"]
        tokenizer["Tokenizer"] --> pretrainStage
        pretrainConfig["TrainConfig"] --> pretrainStage
        
        pretrainStage --> pretrainedModel["Pretrained T5 Model"]
        pretrainedModel --> sftStage["SFT Stage"]
        sftConfig["SFTconfig"] --> sftStage
        belleData["BELLE Dataset"] --> sftStage
        
        sftStage --> sftModel["SFT Model"]
        sftModel --> dpoStage["DPO Stage"]
        dpoConfig["DpoConfig"] --> dpoStage
        prefData["Preference Datasets"] --> dpoStage
        
        dpoStage --> finalModel["Final Model"]
    end
```

Sources: [README.md:87-148]()

## Core Training Components

The training system is built around the `ChatTrainer` class, which manages the entire training process, including model initialization, dataset loading, training loop execution, model evaluation, and checkpoint saving.

### ChatTrainer Class Structure

```mermaid
classDiagram
    class ChatTrainer {
        -train_config: TrainConfig
        -model_config: T5ModelConfig
        -logger: Logger
        -model: TextToTextModel
        -accelerator: Accelerator
        +__init__(train_config, model_config)
        +train(is_keep_training, is_finetune)
        +evaluate(model, tokenizer, dataloader, accelerator, eval_steps)
        +test(best_epoch)
        +save_model(suffix)
        +delete_early_checkpoint(epoch, keep_latest_n)
    }
    
    class TextToTextModel {
        +my_generate(input_ids, attention_mask, max_seq_len)
    }
    
    class TrainConfig {
        +train_file: str
        +validation_file: str
        +tokenizer_dir: str
        +batch_size_per_gpu: int
        +learn_rate: float
        +max_seq_len: int
        +mixed_precision: str
    }
    
    class T5ModelConfig {
        +vocab_size: int
        +d_model: int
        +d_ff: int
        +num_layers: int
        +num_decoder_layers: int
        +num_heads: int
    }
    
    class MyDataset {
        +parquet_file: str
        +tokenizer_dir: str
        +keep_in_memory: bool
        +max_seq_len: int
        +collate_fn(data)
    }
    
    ChatTrainer --> TextToTextModel: trains
    ChatTrainer --> TrainConfig: uses
    ChatTrainer --> T5ModelConfig: uses
    ChatTrainer --> MyDataset: loads data with
```

Sources: [model/trainer.py:34-599]()

## Training Configuration System

The training process is configured through a set of configuration classes that control various aspects of the training, including data paths, model architecture, training parameters, and optimization settings.

### Configuration Classes

| Configuration Class | Purpose | Key Parameters |
|-------------------|---------|---------------|
| `TrainConfig` | Controls training process | `train_file`, `validation_file`, `batch_size_per_gpu`, `learn_rate`, `epochs` |
| `T5ModelConfig` | Defines model architecture | `d_model`, `d_ff`, `num_layers`, `num_decoder_layers`, `num_heads` |
| `SFTconfig` | Controls SFT process | `finetune_from_ckp_file`, `sft_train_file` |
| `DpoConfig` | Controls DPO process | `sft_model_file`, `dpo_train_file`, `beta` |

Sources: [model/trainer.py:35-38](), [README.md:126-146]()

## Training Workflow

The training process follows a sequential workflow that begins with data preparation and ends with the final optimized model.

### Training Process Flow

```mermaid
sequenceDiagram
    participant User
    participant ChatTrainer
    participant Accelerator
    participant DataLoader
    participant Model
    participant Optimizer
    
    User->>ChatTrainer: Initialize(train_config, model_config)
    ChatTrainer->>Accelerator: Initialize(mixed_precision, gradient_accumulation_steps)
    ChatTrainer->>DataLoader: Create train/validation dataloaders
    ChatTrainer->>Model: Initialize T5 model
    
    alt is_finetune == True
        ChatTrainer->>Model: Load checkpoint
        ChatTrainer->>Model: Freeze embedding and encoder layers
    end
    
    ChatTrainer->>Optimizer: Initialize Adafactor optimizer
    ChatTrainer->>Accelerator: Prepare(model, optimizer, dataloaders)
    
    loop For each epoch
        loop For each batch
            ChatTrainer->>Model: Forward pass
            ChatTrainer->>Accelerator: Backward(loss)
            
            alt (step + 1) % accumulation_steps == 0
                ChatTrainer->>Optimizer: Step()
                ChatTrainer->>Optimizer: Zero_grad()
            end
            
            alt (step + 1) % save_steps == 0
                ChatTrainer->>ChatTrainer: save_model('epoch_x_latest')
            end
        end
        
        ChatTrainer->>ChatTrainer: evaluate()
        
        alt cur_bleu4_score >= best_bleu4
            ChatTrainer->>ChatTrainer: save_model('best')
        end
    end
    
    User->>ChatTrainer: test(best_epoch)
```

Sources: [model/trainer.py:126-321](), [model/trainer.py:407-461]()

## Key Training Methods

### The `train()` Method

The `train()` method in `ChatTrainer` is the central function that handles the training process. It:

1. Initializes the accelerator for distributed training
2. Creates data loaders for training and validation datasets
3. Sets up the model, optimizer, and learning rate scheduler
4. Executes the training loop, including:
   - Forward and backward passes
   - Gradient accumulation and clipping
   - Model evaluation and checkpoint saving

The method supports two key modes:
- **Pre-training**: Training the model from scratch
- **Fine-tuning**: Loading a pre-trained model and fine-tuning it, with certain layers frozen

Sources: [model/trainer.py:126-407]()

### The `evaluate()` Method

The `evaluate()` method calculates the BLEU-4 score on the validation dataset, which is used to determine the best model checkpoint during training.

Sources: [model/trainer.py:407-461]()

### The `save_model()` Method

The `save_model()` method handles checkpoint saving, ensuring proper synchronization in distributed training environments.

Sources: [model/trainer.py:76-93]()

## Training Dataset System

The training system uses a custom dataset implementation that efficiently handles large parquet files and supports dynamic maximum sequence lengths.

### Dataset Loading Workflow

```mermaid
flowchart LR
    subgraph "Dataset Loading System"
        parquetFile["Parquet Files"]
        tokenizer["Pre-trained Tokenizer"]
        
        parquetFile --> MyDataset["MyDataset"]
        tokenizer --> MyDataset
        
        MyDataset --> DataLoader["DataLoader"]
        MyDataset --> collateFn["collate_fn"]
        collateFn --> DataLoader
        
        DataLoader --> batchData["Batch Data"]
        batchData --> |"input_ids,\ninput_mask,\ntarget_ids"| Model["TextToTextModel"]
    end
```

Sources: [model/trainer.py:172-202]()

## Hardware Requirements and Optimization

The training system is designed to work on modest hardware configurations:

- **Pre-training**: Minimum 4GB VRAM (with `batch_size=1`, mixed precision)
- **Memory Management**: Dynamically determines whether to keep datasets in memory based on available system resources
- **Distributed Training**: Supports multi-GPU training through the Accelerator API

Sources: [README.md:12-23](), [model/trainer.py:147-154]()

## Training Process Timeline

The complete training process for the ChatLM-mini-Chinese model follows this timeline:

1. **Tokenizer Training**: Half-day process to create a custom tokenizer for Chinese
2. **Text-to-Text Pre-training**: 8 days of training with dynamic learning rates (1e-4 to 5e-3)
3. **Supervised Fine-Tuning (SFT)**: 2 days with dynamic learning rates (1e-7 to 5e-5)
4. **DPO Optimization**: 3 hours of preference optimization with a learning rate of 1e-5

Sources: [README.md:125-137]()

## Training Metrics and Monitoring

The training system monitors and reports various metrics during training:

| Metric | Purpose | Timing |
|--------|---------|--------|
| Training Loss | Monitor training progress | Every logging step |
| BLEU-4 Score | Evaluate generation quality | End of each epoch |
| Learning Rate | Track optimization process | Throughout training |

Progress tracking is implemented with a rich console interface that displays real-time training metrics, progress bars, and estimated completion times.

Sources: [model/trainer.py:279-321](), [model/trainer.py:407-461]()

## Specific Training Configurations

Each training stage uses optimized configurations tailored to its specific requirements:

### Pre-training Configuration

- **Optimizer**: Adafactor (recommended for T5 in the original paper)
- **Learning Rate Scheduler**: OneCycleLR for dynamic learning rate adjustment
- **Mixed Precision**: FP16 or BF16 to reduce memory usage
- **Gradient Accumulation**: Supports training with small batch sizes on limited hardware

### Fine-tuning Configuration

- **Parameter Freezing**: Freezes embedding and encoder layers during fine-tuning
- **Lower Learning Rates**: Uses significantly lower learning rates (1e-7 to 5e-5)
- **Smaller Datasets**: Uses the BELLE instruction dataset for fine-tuning

Sources: [model/trainer.py:217-226](), [model/trainer.py:231-259](), [README.md:126-137]()

## Training Command Examples

To start different types of training processes, the following commands can be used:

1. **Pre-training**:
```bash
accelerate launch --multi_gpu --num_processes [gpu_count] ./train.py train
```

2. **SFT Fine-tuning**:
```bash
accelerate launch --multi_gpu --num_processes [gpu_count] ./train.py --is_finetune=True
```

3. **Continue training from a checkpoint**:
```bash
accelerate launch --multi_gpu --num_processes [gpu_count] ./train.py train --is_keep_training=True
```

Sources: [README.md:297-327]()

## Summary

The ChatLM-mini-Chinese training system provides a comprehensive pipeline for taking a model from pre-training through fine-tuning and preference optimization. It's designed to be resource-efficient, with support for training on modest hardware while maintaining good performance. The system includes robust monitoring, evaluation, and checkpoint management capabilities to ensure effective model development.

---

# Page: Pre-Training

# Pre-Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/trainer.py](model/trainer.py)
- [pre_train.py](pre_train.py)

</details>



This page documents the pre-training process of the ChatLM-mini-Chinese model. It covers the implementation details of the initial Text-to-Text pre-training phase that establishes the foundation for the model's language capabilities before fine-tuning. For information about supervised fine-tuning (SFT), see [Supervised Fine-Tuning (SFT)](#5.2), and for preference optimization, see [Direct Preference Optimization (DPO)](#5.3).

## Overview

The ChatLM-mini-Chinese model uses a Text-to-Text approach for pre-training, as opposed to masked language modeling. This approach trains the model to directly transform input text into output text, which is more aligned with the conversational tasks the model will ultimately perform. The model is based on the T5 architecture with 0.2B parameters, making it compact enough to run on consumer hardware.

```mermaid
flowchart TD
    subgraph "Pre-Training Process"
        Dataset["Text-to-Text Dataset\n(9.3M samples)"] --> DataLoader["MyDataset/DataLoader"]
        DataLoader --> TrainLoop["Training Loop"]
        TrainLoop --> Evaluation["Evaluate with BLEU-4"]
        Evaluation --> Checkpoint["Save Checkpoint"]
        Checkpoint --> TrainLoop
    end

    subgraph "Configuration"
        TrainConfig["TrainConfig Class"] --> Dataset
        TrainConfig --> TrainLoop
        ModelConfig["T5ModelConfig Class"] --> Model
    end

    subgraph "Model Architecture"
        Model["TextToTextModel\n(T5 Architecture)"] --> Encoder["T5 Encoder\n(10 layers)"]
        Model --> Decoder["T5 Decoder\n(10 layers)"]
        Encoder --> TrainLoop
        Decoder --> TrainLoop
        
        Tokenizer["PreTrainedTokenizerFast"] --> DataLoader
    end
```

Sources: [README.md:10-24](), [pre_train.py:55-131]()

## Pre-Training Datasets

The pre-training phase uses a collection of datasets from various sources, all formatted as prompt-response pairs and stored in Parquet files. These datasets undergo cleaning, normalization, and deduplication before training.

### Dataset Composition

| Source | Raw Count | After Cleaning | Description |
|--------|-----------|---------------|-------------|
| Webtext2019zh | 4.1M | 2.6M | Community Q&A data |
| Baike_qa2019 | 1.4M | 1.3M | Encyclopedia Q&A |
| Medical Dialogue | 0.79M | 0.79M | Medical domain Q&A |
| Zhihu-KOL | 1.0M | 0.97M | Knowledge forum Q&A |
| BELLE | 3.7M | 3.38M | Instruction data |
| Wikipedia | - | 1.19M | Encyclopedia articles |
| **Total** | - | **9.3M** | Training (9.3M), Evaluation (25K) |

### Dataset Format

Each sample in the pre-training dataset follows this structure:

```json
{
    "prompt": "对于花园街，你有什么了解或看法吗？",
    "response": "花园街（是香港油尖旺区的一条富有特色的街道，位于九龙旺角东部，北至界限街，南至登打士街，与通菜街及洗衣街等街道平行。现时这条街道是香港著名的购物区之一。位于亚皆老街以南的一段花园街，也就是\"波鞋街\"整条街约150米长，有50多间售卖运动鞋和运动用品的店舖。旺角道至太子道西一段则为排档区，售卖成衣、蔬菜和水果等。花园街一共分成三段。明清时代，花园街是芒角村栽种花卉的地方。此外，根据历史专家郑宝鸿的考证：花园街曾是1910年代东方殷琴拿烟厂的花园。纵火案。自2005年起，花园街一带最少发生5宗纵火案，当中4宗涉及排档起火。2010年。2010年12月6日，花园街222号一个卖鞋的排档于凌晨5时许首先起火，浓烟涌往旁边住宅大厦，消防接报4"
}
```

Sources: [README.md:89-101]()

## Pre-Training Implementation

The ChatLM-mini-Chinese repository provides two implementations for pre-training:

1. Custom `ChatTrainer` implementation
2. Hugging Face's `Seq2SeqTrainer` implementation

### Pre-Training with ChatTrainer

The `ChatTrainer` class is a custom implementation that provides more control over the training process and better logging capabilities.

```mermaid
classDiagram
    class ChatTrainer {
        +logger: Logger
        +model: TextToTextModel
        +accelerator: Accelerator
        +train(is_keep_training, is_finetune)
        +evaluate(model, tokenizer, dataloader)
        +test(best_epoch)
        +save_model(suffix)
    }
    
    class MyDataset {
        +parquet_file: str
        +tokenizer: PreTrainedTokenizerFast
        +keep_in_memory: bool
        +max_seq_len: int
        +item_generator()
        +collate_fn(data)
    }
    
    class TextToTextModel {
        +my_generate(input_ids, attention_mask, max_seq_len)
    }
    
    class TrainConfig {
        +train_file: str
        +validation_file: str
        +tokenizer_dir: str
        +batch_size_per_gpu: int
        +learn_rate: float
        +mixed_precision: str
    }
    
    ChatTrainer --> MyDataset: uses
    ChatTrainer --> TextToTextModel: trains
    ChatTrainer --> TrainConfig: configured by
```

Sources: [model/trainer.py:34-125](), [model/trainer.py:126-326]()

### Training Workflow

The pre-training workflow consists of the following steps:

1. **Initialization**: Create instances of `TrainConfig`, `T5ModelConfig`, and `ChatTrainer`
2. **Dataset Loading**: Load training and validation datasets using `MyDataset`
3. **Model Setup**: Initialize the T5 model with the specified configuration
4. **Optimizer Setup**: Configure the Adafactor optimizer and OneCycleLR scheduler
5. **Training Loop**: Iterate through epochs and batches, computing loss and updating model parameters
6. **Evaluation**: Calculate BLEU-4 scores on the validation set
7. **Checkpointing**: Save model state at regular intervals and when new best scores are achieved

```mermaid
sequenceDiagram
    participant Main as train.py
    participant Trainer as ChatTrainer
    participant Dataset as MyDataset
    participant Model as TextToTextModel
    participant Accelerator as Accelerate
    
    Main->>Trainer: Initialize(train_config, model_config)
    Trainer->>Dataset: Create train_dataset & valid_dataset
    Trainer->>Model: Initialize model
    Trainer->>Accelerator: Prepare(model, optimizer, dataloaders)
    
    loop For each epoch
        loop For each batch
            Trainer->>Model: Forward pass
            Model-->>Trainer: Loss
            Trainer->>Accelerator: backward(loss)
            
            alt Every accumulation_steps
                Trainer->>Accelerator: clip_grad_norm_
                Trainer->>Model: optimizer.step()
                Trainer->>Model: lr_scheduler.step()
            end
            
            alt Every save_steps
                Trainer->>Trainer: save_model()
                Trainer->>Accelerator: save_state()
            end
        end
        
        Trainer->>Trainer: evaluate()
        alt If best_score improved
            Trainer->>Trainer: save_model('best')
        end
    end
```

Sources: [model/trainer.py:126-405]()

### Key Components

#### Model Architecture

The model uses a T5 architecture with slightly modified parameters:
- Both encoder and decoder have 10 layers (reduced from 12 in the original T5-base)
- Total parameters: 0.2B (approximately 210M with shared weights)
- Vocabulary size: 29,298 tokens (primarily Chinese characters with some English tokens)

#### Training Configuration

The pre-training process uses the following configuration:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `batch_size_per_gpu` | Varies | Batch size per GPU device |
| `gradient_accumulation_steps` | Configurable | Number of steps to accumulate gradients |
| `learn_rate` | Dynamic | From 1e-4 to 5e-3 |
| `mixed_precision` | 'fp16' or 'bf16' | Mixed precision training |
| `max_seq_len` | 320 | Maximum sequence length |
| `epochs` | Configurable | Number of training epochs |

Sources: [model/trainer.py:232-259]()

#### Optimizer and Learning Rate Schedule

The pre-training uses the Adafactor optimizer, which is recommended for T5 models due to its memory efficiency:

```python
optimizer = Adafactor(params=model.parameters(), lr=train_config.learn_rate)

lr_scheduler = torch.optim.lr_scheduler.OneCycleLR(
    optimizer=optimizer, 
    max_lr=train_config.div_factor * train_config.learn_rate, 
    epochs=train_config.epochs, 
    steps_per_epoch=int(np.ceil(len(train_dataset) / (batch_size * accumulation_steps))),
    div_factor=train_config.div_factor,
    cycle_momentum=False,
)
```

Sources: [model/trainer.py:232-259]()

#### Pre-Training with Hugging Face Trainer

For those who prefer using Hugging Face's training infrastructure, the repository also provides a `pre_train.py` script that uses `Seq2SeqTrainer`:

```mermaid
flowchart TD
    subgraph "Hugging Face Training"
        LoadTokenizer["Load Tokenizer"] --> InitializeModel["Initialize T5 Model"]
        InitializeModel --> LoadDataset["Load Dataset"]
        LoadDataset --> SetupTrainingArgs["Setup Seq2SeqTrainingArguments"]
        SetupTrainingArgs --> CreateTrainer["Create Seq2SeqTrainer"]
        CreateTrainer --> StartTraining["Start Training"]
        StartTraining --> SaveModel["Save Model"]
    end
```

Sources: [pre_train.py:55-131]()

## Pre-Training Hardware Requirements

The model is designed to be trained on consumer hardware:

- Minimum for pre-training: 4GB VRAM with `batch_size=1` and mixed precision (`fp16` or `bf16`)
- Memory optimization:
  - Dataset streaming with buffer shuffling to reduce memory and disk usage
  - Dynamic maximum length calculation to save VRAM

For the training in the repository:
```
CPU: 28 vCPU Intel(R) Xeon(R) Gold 6330 CPU @ 2.00GHz
Memory: 60 GB
GPU: RTX A5000(24GB) * 2
```

Sources: [README.md:114-124]()

## Pre-Training Results

The pre-training was completed over a period of 8 days with a dynamic learning rate ranging from 1e-4 to 5e-3. The training loss curve shows the model's convergence pattern:

![Training Loss](img/train_loss.png)

After pre-training, the model forms the foundation for supervised fine-tuning (SFT) and direct preference optimization (DPO), which further enhance its conversational capabilities.

Sources: [README.md:127-134]()

## Running Pre-Training

To run pre-training using the custom `ChatTrainer`:

```bash
# Single GPU
accelerate launch ./train.py train

# Multiple GPUs
accelerate launch --multi_gpu --num_processes 2 ./train.py train

# Resume from checkpoint
accelerate launch --multi_gpu --num_processes 2 ./train.py train --is_keep_training=True
```

To run pre-training using Hugging Face's `Seq2SeqTrainer`:

```bash
# Single GPU
python pre_train.py

# Multiple GPUs
accelerate launch --multi_gpu --num_processes 2 pre_train.py
```

Sources: [README.md:298-328]()

---

# Page: Supervised Fine-Tuning (SFT)

# Supervised Fine-Tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sft_train.py](sft_train.py)

</details>



## 1. Purpose and Overview

This document details the Supervised Fine-Tuning (SFT) system in ChatLM-mini-Chinese, the second phase of the training pipeline after pre-training. SFT adapts the pre-trained T5 model for dialogue capabilities by training it on instruction-response pairs. This process transforms a general text-to-text model into one that can follow specific instructions in a conversational context.

For information about the pre-training process, see [Pre-Training](#5.1). For details about further alignment using Direct Preference Optimization, see [Direct Preference Optimization (DPO)](#5.3).

Sources: [README.md:10-30](), [README.md:330-336]()

## 2. SFT in the Training Pipeline

```mermaid
flowchart LR
    subgraph Pipeline["Training Pipeline"]
        direction LR
        PreTraining["Pre-Training\n(T5 Text-to-Text)"] --> SFT["Supervised Fine-Tuning\n(SFT)"] --> DPO["Direct Preference Optimization\n(DPO)"]
        
        subgraph PreTrainedModel["Pre-Trained Model"]
            PTModel["TextToTextModel"]
        end
        
        subgraph SFTProcess["SFT Process"]
            SFTData["BELLE Instruction Dataset"] --> Tokenization["Tokenization"]
            Tokenization --> SFTTraining["Seq2SeqTrainer"]
            PTModel --> SFTTraining
            SFTConfig["SFTconfig"] --> SFTTraining
            SFTTraining --> SFTModel["SFT Model"]
        end
        
        PreTrainedModel --> SFTProcess
        SFTProcess --> FinalModel["Instruction-Following Model"]
    end
```

Sources: [README.md:87-102](), [sft_train.py:52-131]()

## 3. SFT Data Format and Sources

The SFT process relies on instruction-response pairs that teach the model to generate appropriate responses to various prompts or instructions.

### 3.1 Data Sources

The SFT data comes entirely from the BELLE project, specifically:
- [generated_chat_0.4M](https://huggingface.co/datasets/BelleGroup/generated_chat_0.4M)
- [train_0.5M_CN](https://huggingface.co/datasets/BelleGroup/train_0.5M_CN)
- [train_2M_CN](https://huggingface.co/datasets/BelleGroup/train_2M_CN)

After cleaning, approximately 1.37 million instruction-response pairs remain.

### 3.2 Data Format

Each training example consists of:
- `prompt`: The instruction or question to the model
- `response`: The expected response from the model

Example data format:
```json
{
    "prompt": "解释什么是欧洲启示录",
    "response": "欧洲启示录（The Book of Revelation）是新约圣经的最后一卷书，也被称为《启示录》、《默示录》或《约翰默示录》。这本书从宗教的角度描述了世界末日的来临，以及上帝对世界的审判和拯救。 书中的主题包括来临的基督的荣耀，上帝对人性的惩罚和拯救，以及魔鬼和邪恶力量的存在。欧洲启示录是一个充满象征和暗示的文本，对于解读和理解有许多不同的方法和观点。"
}
```

Sources: [README.md:330-336]()

## 4. SFT Implementation Architecture

```mermaid
classDiagram
    class SFTconfig {
        +finetune_from_ckp_file: str
        +sft_train_file: str
        +tokenizer_dir: str
        +output_dir: str
        +batch_size: int
        +gradient_accumulation_steps: int
        +learning_rate: float
        +num_train_epochs: int
        +max_seq_len: int
        +logging_steps: int
        +save_steps: int
        +fp16: bool
        +seed: int
    }
    
    class TextToTextModel {
        +from_pretrained(model_dir)
        +load_state_dict(state_dict)
        +generate(input_ids, attention_mask, ...)
    }
    
    class Seq2SeqTrainer {
        +train(resume_from_checkpoint)
        +save_model(output_dir)
    }
    
    class Dataset {
        +map(function, batched, batch_size)
    }
    
    class DataCollatorForSeq2Seq {
        +__call__(features)
    }
    
    SFTconfig --> Seq2SeqTrainer: "configures"
    TextToTextModel --> Seq2SeqTrainer: "is trained by"
    Dataset --> Seq2SeqTrainer: "provides data to"
    DataCollatorForSeq2Seq --> Seq2SeqTrainer: "batches data for"
```

Sources: [sft_train.py:52-131]()

## 5. SFT Training Process

The SFT training process consists of several key steps:

### 5.1 Data Processing Pipeline

```mermaid
flowchart TD
    RawData["BELLE Datasets\n(JSON Format)"] --> LoadDataset["load_dataset\n(HF Datasets)"]
    LoadDataset --> Tokenization["tokens_to_ids\n(Map Function)"]
    Tokenization --> ProcessedDataset["Processed Dataset\n(input_ids & labels)"]
    ProcessedDataset --> DataCollator["DataCollatorForSeq2Seq"]
    DataCollator --> Training["Seq2SeqTrainer"]
```

The data processing handles:
1. Loading the raw JSON data
2. Tokenizing both prompts and responses
3. Adding EOS tokens to both inputs and labels
4. Converting tokens to numerical IDs
5. Batching examples for efficient training

Sources: [sft_train.py:21-50]()

### 5.2 Model Initialization

The SFT process can start from:
1. A pre-trained model checkpoint file (loaded via `load_state_dict`)
2. A model directory (loaded via `from_pretrained`)

During initialization, the model configuration and tokenizer are also set up, ensuring the model is ready for training.

Sources: [sft_train.py:57-67]()

### 5.3 Training Configuration

SFT uses a comprehensive configuration through the `Seq2SeqTrainingArguments` class, which manages:

| Parameter | Purpose |
|-----------|---------|
| `learning_rate` | Controls the size of weight updates (1e-7 to 5e-5 dynamic) |
| `batch_size` | Number of examples processed together |
| `gradient_accumulation_steps` | Accumulates gradients over multiple batches |
| `num_train_epochs` | Total passes through the dataset |
| `fp16` | Enables half-precision training |
| `warmup_steps` | Gradually increases learning rate at start |
| `save_steps` | Frequency of checkpoint saving |

The training uses Adafactor optimizer, which is memory-efficient and well-suited for sequence-to-sequence models.

Sources: [sft_train.py:84-102](), [README.md:131-134]()

### 5.4 Generation Configuration

During SFT, a `GenerationConfig` is also provided to control how the model generates text:

```python
generation_config = GenerationConfig()
generation_config.remove_invalid_values = True
generation_config.eos_token_id = tokenizer.eos_token_id
generation_config.pad_token_id = tokenizer.pad_token_id
generation_config.decoder_start_token_id = tokenizer.pad_token_id
generation_config.max_new_tokens = 320
generation_config.repetition_penalty = 1.5
generation_config.num_beams = 1         # greedy search
generation_config.do_sample = False     # greedy search
```

This configuration ensures that the model learns to generate appropriate text during validation steps of the training process.

Sources: [sft_train.py:74-82]()

## 6. Training Execution Flow

```mermaid
sequenceDiagram
    participant Config as SFTconfig
    participant Loader as DataLoader
    participant Model as TextToTextModel
    participant Trainer as Seq2SeqTrainer
    participant Tokenizer as PreTrainedTokenizerFast
    
    Config->>Tokenizer: Initialize with tokenizer_dir
    Config->>Model: Load from finetune_from_ckp_file
    Config->>Loader: Load dataset from sft_train_file
    Loader->>Tokenizer: Tokenize examples
    Loader->>Trainer: Provide processed dataset
    Config->>Trainer: Configure training parameters
    Trainer->>Model: Train for num_train_epochs
    Note over Trainer,Model: Training with dynamic learning rate
    Trainer->>Model: Save checkpoints at save_steps
    Trainer->>Model: Save final model to output_dir
```

Sources: [sft_train.py:52-131]()

## 7. Key Implementation Details

### 7.1 Core Functions

The primary function in the SFT system is `sft_train()` in [sft_train.py:52-131](), which orchestrates the entire SFT process.

Supporting functions include:
- `get_dataset()` [sft_train.py:21-50](): Loads and processes the dataset
- `tokens_to_ids()` [sft_train.py:29-46](): Converts text to token IDs for the model

### 7.2 Trainer Initialization

The SFT system uses Hugging Face's `Seq2SeqTrainer` for the actual training:

```python
trainer = Seq2SeqTrainer(
    model=model,
    args=training_args,
    train_dataset=dataset,
    tokenizer=tokenizer,
    data_collator=collator,
    callbacks=[empty_cuda_cahce]
)
```

This trainer handles all aspects of the training loop, including:
- Batching examples
- Computing forward and backward passes
- Updating model weights
- Saving checkpoints
- Logging progress

Sources: [sft_train.py:109-116]()

### 7.3 Memory Optimization

The system includes several memory optimizations:
- Dynamic batch sizing (`auto_find_batch_size=True`)
- GPU cache clearing callback (`MyTrainerCallback`)
- Mixed precision training with FP16
- Adafactor optimizer (more memory-efficient than Adam)

These optimizations allow the model to be trained on consumer-grade hardware with limited VRAM.

Sources: [sft_train.py:87](), [sft_train.py:97](), [sft_train.py:106](), [sft_train.py:92]()

## 8. Training Performance and Results

According to the repository README, the SFT phase took approximately 2 days to complete. The learning rate was dynamically adjusted from 1e-7 to 5e-5, and the training loss decreased steadily over time.

![SFT Loss Graph](img/sft_loss.png)

The resulting SFT model serves two purposes:
1. It can directly be used for dialogue tasks
2. It becomes the foundation for further improvement via DPO (Direct Preference Optimization)

Sources: [README.md:131-134]()

## 9. Running SFT Training

To run SFT training, use either:

```bash
# Using accelerate for multi-GPU training
accelerate launch --multi_gpu --num_processes 2 ./train.py --is_finetune=True

# Or using standard training script for single GPU
python sft_train.py
```

For resuming training from a checkpoint, add the parameter `--is_keep_training=True` when using the first method, or uncomment `resume_from_checkpoint=True` in the second method.

Sources: [README.md:342-349]()

## 10. Connections to Other System Components

The SFT system connects to:
1. **Pre-training**: SFT uses the pre-trained model as its starting point
2. **DPO**: The SFT model becomes the reference model for DPO training
3. **Inference**: The SFT model can be used directly for chat inference
4. **Downstream tasks**: The SFT model can be further fine-tuned for specific tasks

Sources: [README.md:25-32]()

---

# Page: Direct Preference Optimization (DPO)

# Direct Preference Optimization (DPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dpo_train.py](dpo_train.py)

</details>



## Purpose and Scope

This page documents the Direct Preference Optimization (DPO) component of the ChatLM-mini-Chinese system. DPO is the preference alignment stage in the training pipeline that follows Supervised Fine-Tuning (SFT). Unlike traditional reinforcement learning approaches like PPO which require a separate reward model, DPO directly optimizes the model based on human preference data.

For information about the prior stage in the model training pipeline, see [Supervised Fine-Tuning (SFT)](#5.2).

## Overview of DPO in the Training Pipeline

Direct Preference Optimization is the third and final stage in the ChatLM-mini-Chinese training process, following pretraining and SFT. This stage is crucial for aligning the model's outputs with human preferences, improving the quality and helpfulness of responses.

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        direction LR
        PreTrain["Pre-Training"] --> SFT["Supervised Fine-Tuning"]
        SFT --> DPO["Direct Preference Optimization"]
    end
    
    subgraph "DPO Process"
        direction TB
        SFTModel["SFT Model"] --> TrainModel["Train Model"]
        SFTModel --> ReferenceModel["Reference Model"]
        PreferenceData["Preference Dataset\n(Chosen/Rejected Pairs)"] --> DPOTrainer["DPO Trainer"]
        TrainModel --> DPOTrainer
        ReferenceModel --> DPOTrainer
        DPOTrainer --> OptimizedModel["Aligned Model"]
    end
```

Sources: [README.md:29-31](), [dpo_train.py:43-127]()

## DPO Compared to Traditional RLHF

The ChatLM-mini-Chinese project uses DPO instead of the more complex PPO (Proximal Policy Optimization) method for preference optimization. This choice has several advantages:

```mermaid
flowchart LR
    subgraph "PPO Approach"
        direction TB
        SFTModel1["SFT Model"] --> RMTraining["Train Reward Model"]
        PreferenceDataPPO["Preference Data"] --> RMTraining
        RMTraining --> RewardModel["Reward Model"]
        SFTModel1 --> PPOTraining["PPO Training"]
        RewardModel --> PPOTraining
        PPOTraining --> AlignedModelPPO["Aligned Model"]
    end
    
    subgraph "DPO Approach"
        direction TB
        SFTModel2["SFT Model"] --> DPOTraining["DPO Training"]
        PreferenceDataDPO["Preference Data\n(Chosen/Rejected Pairs)"] --> DPOTraining
        DPOTraining --> AlignedModelDPO["Aligned Model"]
    end
```

Key advantages of DPO:
- More memory efficient (important for the 0.2B parameter model)
- No separate reward model required
- Simpler training process
- Directly optimizes the policy based on preference data

Sources: [README.md:353-364]()

## Preference Dataset Construction

The DPO process requires pairs of responses for each prompt: a "chosen" (preferred) response and a "rejected" response.

```mermaid
flowchart TB
    subgraph "Preference Dataset Creation"
        direction TB
        DataSource1["alpaca-gpt4-data-zh"] --> Chosen["Chosen Responses"]
        SFTModel["SFT Model Outputs"] --> Rejected["Rejected Responses"]
        DataSource2["huozi_rlhf_data_json"] --> AdditionalData["Additional\nPreference Data"]
        DataSource3["rlhf-reward-single-round-trans_chinese"] --> AdditionalData
        Chosen --> PreferencePairs["Preference Pairs"]
        Rejected --> PreferencePairs
        AdditionalData --> PreferencePairs
        PreferencePairs --> FinalDataset["Final DPO Dataset\n(~80k entries)"]
    end
```

### Data Format

The DPO dataset entries use the following format:

```
{
    "prompt": "Input prompt text[EOS]",
    "chosen": "Preferred response text[EOS]",
    "rejected": "Less preferred response text[EOS]"
}
```

Note that each field ends with an `[EOS]` token to signal the end of the text sequence.

Sources: [README.md:361-371](), [dpo_train.py:20-40]()

## DPO Implementation

The DPO training process uses the `DPOTrainer` from the Transformer Reinforcement Learning (TRL) library to implement the preference optimization technique.

### Key Components

```mermaid
classDiagram
    class DPOTrainer {
        +train()
        +save_model()
    }
    
    class TextToTextModel {
        +from_pretrained()
        +load_state_dict()
        +save_pretrained()
    }
    
    class DpoConfig {
        +sft_model_file
        +dpo_train_file
        +tokenizer_dir
        +beta
        +learning_rate
        +num_train_epochs
    }
    
    class PreferenceDataset {
        +prompt
        +chosen
        +rejected
    }
    
    DPOTrainer --> TextToTextModel : uses
    DPOTrainer --> PreferenceDataset : trains on
    DpoConfig --> DPOTrainer : configures
```

### Training Process

The DPO training function performs the following steps:

1. Load the tokenizer
2. Load the SFT model (twice - as both training and reference models)
3. Load training and evaluation datasets
4. Setup training arguments
5. Initialize the DPO trainer
6. Train the model
7. Save training logs
8. Save the optimized model

Sources: [dpo_train.py:43-127]()

## Configuration Options

DPO training is controlled by the `DpoConfig` class, which defines various parameters for the training process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `sft_model_file` | Path to the SFT model file or directory | './model_save/' |
| `dpo_train_file` | Path to the DPO training dataset | './data/dpo_data.json' |
| `dpo_eval_file` | Path to the DPO evaluation dataset | None |
| `tokenizer_dir` | Directory containing tokenizer files | './model_save/' |
| `beta` | DPO beta parameter (controls strength of alignment) | 0.1 |
| `learning_rate` | Learning rate for optimization | 1e-5 |
| `max_seq_len` | Maximum sequence length | 512 |
| `per_device_train_batch_size` | Batch size per device | 2 |
| `gradient_accumulation_steps` | Number of steps to accumulate gradients | 4 |
| `num_train_epochs` | Number of training epochs | 2 |
| `fp16` | Whether to use 16-bit floating point precision | True |

Sources: [dpo_train.py:72-91](), [README.md:365-371]()

## Support for LoRA Adapters

The DPO implementation supports the use of Low-Rank Adaptation (LoRA) for parameter-efficient fine-tuning. This allows for preference optimization with minimal memory requirements by only training a small set of adapter parameters.

```mermaid
flowchart TB
    subgraph "DPO with LoRA"
        direction TB
        SFTModel["SFT Model"] --> FrozenParams["Frozen Parameters"]
        LoRAConfig["LoRA Config\n- r=16\n- alpha=16\n- dropout=0.1"] --> TrainableParams["Trainable LoRA Parameters"]
        FrozenParams --> DPOTraining["DPO Training"]
        TrainableParams --> DPOTraining
        PreferenceData["Preference Data"] --> DPOTraining
        DPOTraining --> LoRAAdapter["LoRA Adapter"]
        LoRAAdapter --> MergeWeights["Merge Weights Process"]
        FrozenParams --> MergeWeights
        MergeWeights --> FinalModel["Final Aligned Model"]
    end
```

After training with LoRA, the adapter weights can be merged back into the original model using the `merge_lora_weight_into_model` function.

Sources: [dpo_train.py:129-178](), [README.md:30-31]()

## Training Performance

The DPO training stage for ChatLM-mini-Chinese runs relatively quickly compared to the previous stages:

- Hardware: Intel i5-13600k CPU and NVIDIA GeForce RTX 4060 Ti 16GB
- Training time: Approximately 3 hours
- Number of epochs: 2
- Precision: FP16 (half precision)

The loss curve during DPO optimization:

```mermaid
graph LR
    subgraph "DPO Loss Curve"
        direction LR
        Loss["Loss\nDecreases\nOver Time"]
    end
```

Sources: [README.md:135-137]()

## Integration with the Training Pipeline

DPO is the final stage in the model training pipeline:

```mermaid
flowchart TB
    subgraph "Complete Training Pipeline"
        direction LR
        Data["Preprocessed Data"] --> Tokenization["Tokenizer Training"]
        Tokenization --> PreTraining["Text-to-Text Pretraining\n(8 days)"]
        PreTraining --> SFT["Supervised Fine-Tuning\n(2 days)"]
        SFT --> DPO["Direct Preference Optimization\n(3 hours)"]
        DPO --> FinalModel["ChatLM-mini-Chinese\nFinal Model"]
    end
    
    subgraph "Model Use"
        direction TB
        FinalModel --> CLIDemo["CLI Demo"]
        FinalModel --> APIService["API Service"]
        FinalModel --> DownstreamTasks["Downstream Task Fine-Tuning"]
    end
```

Sources: [README.md:87-137]()

## Running DPO Training

The DPO training can be executed with the following command:

```bash
python dpo_train.py
```

For multi-GPU setups:

```bash
accelerate launch --multi_gpu --num_processes <gpu_count> dpo_train.py
```

Sources: [README.md:375-377]()

## Conclusion

The Direct Preference Optimization approach provides an efficient way to align the ChatLM-mini-Chinese model with human preferences without the need for a separate reward model. This approach is particularly well-suited for the resource-constrained setting of a 0.2B parameter model, allowing for effective alignment with relatively modest computing resources.

---

# Page: Inference and Deployment

# Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/infer.py](model/infer.py)

</details>



This page provides an overview of the model inference system and deployment options available in the ChatLM-mini-Chinese project. It covers how to load models, generate text responses, and deploy the model through different interfaces. For more detailed information about specific components, refer to the pages on [ChatBot Implementation](#6.1), [Command Line Interface](#6.2), and [API Service](#6.3).

## System Overview

The inference system in ChatLM-mini-Chinese is designed to be lightweight and efficient, allowing the model to run on consumer-grade hardware with minimal memory requirements. The 0.2B parameter model can be loaded in half-precision (float16) with as little as 512MB of VRAM, making it accessible for users with older or less powerful GPUs.

The system provides both streaming and non-streaming text generation capabilities and supports various decoding strategies through the `ChatBot` class, which serves as the primary interface for model inference.

```mermaid
graph TB
    subgraph ModelLoading["Model Loading"]
        HFHub["HuggingFace Hub"] -->|from_pretrained| Model["ChatLM-mini-Chinese"]
        ModelScope["ModelScope"] -->|snapshot_download| LocalPath["Local Path"]
        LocalPath -->|from_pretrained| Model
        SafeTensors["Safetensors File"] -->|load_model| Model
    end
    
    subgraph ChatBot["ChatBot Class"]
        Model --> TextToTextModel["TextToTextModel"]
        Tokenizer["PreTrainedTokenizerFast"] --> TextToTextModel
        TextToTextModel --> StreamChat["stream_chat Method"]
        TextToTextModel --> Chat["chat Method"]
    end
    
    subgraph Interfaces["User Interfaces"]
        CLIDemo["cli_demo.py"] --> ChatBot
        APIDemo["api_demo.py"] --> ChatBot
    end
    
    subgraph GenerationMethods["Generation Methods"]
        StreamChat --> GreedySearch["Greedy Search"]
        Chat --> BeamSearch["Beam Search"]
        Chat --> Sampling["Sampling"]
        Chat --> ContrastiveSearch["Contrastive Search"]
    end
```

Sources:
- [model/infer.py]()
- [README.md:381-414]()

## Model Loading Options

The ChatLM-mini-Chinese model can be loaded in several ways, depending on the source of the model files and available computational resources:

```mermaid
flowchart TD
    Start([Initialize ChatBot]) --> CheckType{"Check Model Path Type"}
    CheckType -->|Directory| FromPretrained["Load with from_pretrained"]
    CheckType -->|Safetensors| LoadSafetensors["Load with load_model"]
    CheckType -->|PyTorch Checkpoint| LoadCheckpoint["Load with load_state_dict"]
    CheckType -->|Load Failed| AccelerateLoad["Load with accelerate"]
    
    FromPretrained --> ModelLoaded([Model Loaded])
    LoadSafetensors --> ModelLoaded
    LoadCheckpoint --> ModelLoaded
    AccelerateLoad --> ModelLoaded
    
    ModelLoaded --> MoveToDevice["Move Model to Device"]
    MoveToDevice --> CreateStreamer["Create TextIteratorStreamer"]
    CreateStreamer --> Ready([ChatBot Ready])
```

The system supports multiple loading methods:

1. **From HuggingFace Hub**: Direct loading using `AutoModelForSeq2SeqLM.from_pretrained()`
2. **From ModelScope**: Using `snapshot_download` followed by `from_pretrained`
3. **From Local Directory**: Loading saved model files with `from_pretrained`
4. **From Safetensors File**: Using `load_model` from the safetensors library
5. **Fallback Method**: If standard loading fails, the system uses Accelerate's memory-efficient loading

Here's a simplified loading example from the README:

```python
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch

model_id = 'charent/ChatLM-mini-Chinese'

# Alternative: Load from ModelScope
# from modelscope import snapshot_download
# model_id = snapshot_download(model_id, cache_dir='./model_save')

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForSeq2SeqLM.from_pretrained(model_id, trust_remote_code=True).to(device)
```

Sources:
- [model/infer.py:18-71]()
- [README.md:151-182]()

## ChatBot Class

The core of the inference system is the `ChatBot` class, which encapsulates model loading, tokenization, and text generation functionality. It is initialized with an `InferConfig` object that specifies the model directory and maximum sequence length.

```python
class ChatBot:
    def __init__(self, infer_config: InferConfig) -> None:
        # Initialize tokenizer
        # Load model using appropriate method
        # Set up TextIteratorStreamer for streaming generation
```

The `ChatBot` class handles the complexity of model initialization and provides a simple interface for generating text responses.

Sources:
- [model/infer.py:18-71]()

## Text Generation Methods

The `ChatBot` class provides two primary methods for generating text:

### Stream Chat

The `stream_chat` method enables token-by-token streaming generation, which creates a more responsive user experience by displaying text as it's being generated:

```python
def stream_chat(self, input_txt: str) -> TextIteratorStreamer:
    '''
    Stream generation that returns a TextIteratorStreamer object
    which can be iterated to get tokens as they're generated
    Only supports greedy search
    '''
```

This method:
1. Encodes the input text with the EOS token
2. Converts the encoded input to tensors and moves them to the appropriate device
3. Sets up generation parameters including the TextIteratorStreamer
4. Starts generation in a separate thread to avoid blocking
5. Returns the streamer, which can be iterated to get generated tokens

Sources:
- [model/infer.py:72-92]()

### Regular Chat

The `chat` method provides complete text generation in a single call:

```python
def chat(self, input_txt: Union[str, list[str]]) -> Union[str, list[str]]:
    '''
    Non-streaming generation that supports various search methods
    such as beam search, beam sample, etc.
    '''
```

This method:
1. Accepts either a single string or a list of strings as input
2. Encodes all inputs with the EOS token
3. Performs batch generation with the specified search type (default: greedy)
4. Decodes the output tokens to text
5. Returns the complete generated text

Sources:
- [model/infer.py:94-121]()

## Generation Process

The text generation process in ChatLM-mini-Chinese involves several steps that differ between streaming and regular generation:

```mermaid
sequenceDiagram
    participant User
    participant ChatBot
    participant TextToTextModel["my_generate()"]
    participant Tokenizer
    
    User->>ChatBot: Input Text
    ChatBot->>Tokenizer: Encode Input + [EOS]
    Tokenizer-->>ChatBot: input_ids, attention_mask
    
    alt Stream Chat
        ChatBot->>TextToTextModel: Generate with Streamer
        activate TextToTextModel
        TextToTextModel-->>ChatBot: Start Generation Thread
        deactivate TextToTextModel
        ChatBot-->>User: Return Streamer
        loop Until Complete
            User->>ChatBot: Iterate Streamer
            ChatBot->>TextToTextModel: Get Next Token
            TextToTextModel-->>ChatBot: Next Token
            ChatBot-->>User: Yield Token
        end
    else Regular Chat
        ChatBot->>TextToTextModel: my_generate(search_type)
        activate TextToTextModel
        TextToTextModel-->>ChatBot: Generated Output IDs
        deactivate TextToTextModel
        ChatBot->>Tokenizer: Batch Decode
        Tokenizer-->>ChatBot: Decoded Text
        ChatBot-->>User: Return Complete Text
    end
```

Sources:
- [model/infer.py:72-121]()

## Deployment Options

ChatLM-mini-Chinese provides two main deployment interfaces:

### Command Line Interface (CLI)

The CLI provides an interactive chat experience in the terminal. To use it:

```bash
python cli_demo.py
```

By default, the CLI uses stream generation for a more responsive experience. The implementation can be configured to use different search methods for generation.

Sources:
- [README.md:395-398]()

### API Service

The API service provides an HTTP endpoint for integrating the model with other applications:

```bash
python api_demo.py
```

Once running, the API can be accessed using HTTP requests:

```bash
curl --location '127.0.0.1:8812/api/chat' \
--header 'Content-Type: application/json' \
--header 'Authorization: Bearer Bearer' \
--data '{
    "input_txt": "感冒了要怎么办"
}'
```

The API service allows the model to be integrated with web applications, chatbots, or other software systems.

Sources:
- [README.md:400-414]()

## Downstream Task Fine-Tuning

While primarily a chat model, ChatLM-mini-Chinese can be fine-tuned for specific downstream tasks while retaining its general dialogue capabilities. The project demonstrates this with an information extraction task that extracts triplets from text.

The process involves:
1. Preparing task-specific data in prompt-response format
2. Fine-tuning the model using the SFT training script
3. Evaluating the fine-tuned model on the specific task

For example, the model was fine-tuned for triplet extraction with results comparable to specialized models:

| Model | F1 Score | Precision | Recall |
|-------|----------|-----------|--------|
| ChatLM-Chinese-0.2B fine-tuned | 0.74 | 0.75 | 0.73 |
| Traditional deep learning model | 0.80 | 0.79 | 80.1 |
| ChatLM-Chinese-0.2B w/o pre-training | 0.51 | 0.53 | 0.49 |

The fine-tuned model maintains its general chat capabilities while gaining task-specific skills.

Sources:
- [README.md:416-440]()

## Performance Considerations

ChatLM-mini-Chinese is optimized for efficiency:

- Only 0.2B parameters (approximately 210M with shared weights)
- Requires as little as 512MB VRAM for inference in half-precision
- Can run on consumer-grade hardware with limited resources
- Supports both CPU and GPU inference

This makes the model accessible for users without high-end hardware while still providing reasonable dialogue capabilities.

Sources:
- [README.md:10-13]()
- [README.md:381-382]()

## Summary

The inference and deployment system in ChatLM-mini-Chinese offers:

1. Flexible model loading options supporting multiple sources and formats
2. Both streaming and regular text generation methods
3. Support for various decoding strategies
4. Simple deployment through CLI and API interfaces
5. Efficient resource utilization enabling use on consumer hardware
6. Ability to fine-tune for downstream tasks while maintaining general dialogue capabilities

These features make ChatLM-mini-Chinese a versatile and accessible model for various applications, from interactive chatbots to specialized text processing tasks.

---

# Page: ChatBot Implementation

# ChatBot Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/chat_model.py](model/chat_model.py)
- [model/infer.py](model/infer.py)

</details>



This document explains the implementation of the ChatBot component in the ChatLM-mini-Chinese system, which provides a convenient interface for interacting with the underlying language model. The ChatBot class handles model loading, manages tokenization, and offers both streaming and non-streaming chat interfaces.

For information about CLI and API interfaces that use ChatBot, see [Command Line Interface](#6.2) and [API Service](#6.3).

## 1. ChatBot Overview

The ChatBot component serves as the bridge between user inputs and the underlying text generation model. It provides convenient methods for text generation with different search strategies while handling the complexities of model loading, tokenization, and device management.

```mermaid
flowchart TB
    subgraph "ChatBot Implementation"
        InferConfig["InferConfig"] --> ChatBot["ChatBot Class"]
        ChatBot --> Tokenizer["PreTrainedTokenizerFast"]
        ChatBot --> Model["TextToTextModel (T5)"]
        ChatBot --> Streamer["TextIteratorStreamer"]
        
        ChatBot --> StreamChat["stream_chat()"]
        ChatBot --> Chat["chat()"]
        
        StreamChat --> Thread["Separate Thread"]
        Thread --> GenerateStream["model.my_generate()"]
        Chat --> GenerateBatch["model.my_generate()"]
    end
    
    User["User Input"] --> ChatBot
    ChatBot --> Response["Generated Response"]
```

Sources: [model/infer.py:18-121]()

## 2. Class Structure and Initialization

The `ChatBot` class is defined in `infer.py` and orchestrates all the required components for text generation.

### 2.1 ChatBot Initialization

The initialization process includes:
1. Loading a tokenizer from the specified model directory
2. Creating a T5 model configuration
3. Loading the model weights using one of three methods:
   - HuggingFace's `from_pretrained`
   - SafeTensors loading
   - PyTorch checkpoint loading
4. Falling back to memory-efficient loading with Accelerate if standard loading fails
5. Moving the model to the appropriate device (GPU or CPU)
6. Creating a TextIteratorStreamer for streaming generation

```mermaid
sequenceDiagram
    participant User as "Application"
    participant ChatBot as "ChatBot.__init__()"
    participant Tokenizer as "PreTrainedTokenizerFast"
    participant Config as "T5Config"
    participant Model as "TextToTextModel"
    participant Accelerate as "Accelerate Loader"
    
    User->>ChatBot: Create with InferConfig
    ChatBot->>Tokenizer: from_pretrained(model_dir)
    ChatBot->>Config: get_T5_config()
    
    alt Standard Loading
        ChatBot->>Model: Create model with config
        Note over ChatBot,Model: Try three loading methods
        alt Directory Path
            ChatBot->>Model: from_pretrained(model_dir)
        else SafeTensors File
            ChatBot->>Model: load_model(model, model_dir)
        else PyTorch Checkpoint
            ChatBot->>Model: load_state_dict(torch.load(model_dir))
        end
    else Loading fails
        ChatBot->>Accelerate: init_empty_weights()
        ChatBot->>Model: Create empty model with config
        ChatBot->>Accelerate: load_checkpoint_and_dispatch()
    end
    
    ChatBot->>ChatBot: Move model to device
    ChatBot->>ChatBot: Initialize TextIteratorStreamer
```

Sources: [model/infer.py:18-70]()

### 2.2 Key Attributes and Methods

| Attribute/Method | Type | Description |
|------------------|------|-------------|
| `infer_config` | `InferConfig` | Configuration for inference |
| `tokenizer` | `PreTrainedTokenizerFast` | Tokenizer for encoding/decoding text |
| `model` | `TextToTextModel` | The underlying T5 model |
| `device` | `torch.device` | Device for model execution (CUDA or CPU) |
| `streamer` | `TextIteratorStreamer` | Streamer for iterative text generation |
| `stream_chat()` | Method | Streaming interface for conversation |
| `chat()` | Method | Non-streaming interface for text generation |

Sources: [model/infer.py:18-121]()

## 3. Chat Interfaces

The ChatBot provides two main interfaces for text generation: `stream_chat` for iterative, streaming generation and `chat` for complete, non-streaming generation.

### 3.1 Stream Chat

The `stream_chat` method enables streaming text generation, where tokens are generated one by one and can be accessed incrementally. This method:

1. Takes a single input text string
2. Appends the [EOS] token to mark the end of input
3. Encodes the input to token IDs
4. Runs the generation in a separate thread to enable streaming
5. Returns a `TextIteratorStreamer` object that can be iterated to get generated tokens
6. Only supports greedy search for generation

```python
# Example usage of stream_chat
bot = ChatBot(infer_config)
streamer = bot.stream_chat("What is artificial intelligence?")
for token in streamer:
    print(token, end="", flush=True)
```

Sources: [model/infer.py:72-92]()

### 3.2 Chat Method

The `chat` method provides a synchronous, non-streaming interface for text generation:

1. Accepts either a single string or a list of strings as input
2. Appends [EOS] token to each input
3. Batches and encodes the inputs
4. Generates responses using greedy search by default
5. Decodes the outputs and handles empty responses
6. Returns either a single string or a list of strings, matching the input format

```mermaid
flowchart TB
    subgraph "chat() Method Workflow"
        Input["Input: String or List[String]"] --> CheckType["Check Input Type"]
        CheckType -->|String| ConvertSingle["Convert to List"]
        CheckType -->|List| UseAsList["Use as List"]
        
        ConvertSingle --> AddEOS["Add [EOS] to Each Input"]
        UseAsList --> AddEOS
        
        AddEOS --> Encode["Batch Encode Inputs"]
        Encode --> ToTensor["Convert to Tensors"]
        ToTensor --> Generate["Call model.my_generate()"]
        Generate --> Decode["Batch Decode Outputs"]
        Decode --> HandleEmpty["Handle Empty Outputs"]
        HandleEmpty --> ReturnFormat["Return in Original Format"]
    end
```

Sources: [model/infer.py:94-121]()

## 4. Text Generation with TextToTextModel

The ChatBot leverages the `TextToTextModel` class, which extends HuggingFace's `T5ForConditionalGeneration`. The key method used is `my_generate`, which provides a simplified interface for text generation with different search strategies.

### 4.1 Generation Strategies

The `my_generate` method supports four search strategies:

| Strategy | Description | Configuration |
|----------|-------------|--------------|
| Greedy | Selects the most probable token at each step | `num_beams=1, do_sample=False` |
| Beam | Beam search with sampling for diverse outputs | `num_beams=5, do_sample=True, top_p=0.95` |
| Sampling | Multinomial sampling with temperature | `num_beams=1, do_sample=True, temperature=0.98` |
| Contrastive | Contrastive search for coherent outputs | `penalty_alpha=0.5, top_k=50` |

Stream chat only supports greedy search, while the standard chat method defaults to greedy but could be modified to use other strategies.

```mermaid
flowchart LR
    subgraph "TextToTextModel.my_generate()"
        Input["Input Tokens"] --> Config["Create GenerationConfig"]
        Config --> SelectStrategy["Select Search Strategy"]
        
        SelectStrategy -->|"greedy"| Greedy["Greedy Search Configuration"]
        SelectStrategy -->|"beam"| Beam["Beam Search Configuration"]
        SelectStrategy -->|"sampling"| Sampling["Sampling Configuration"]
        SelectStrategy -->|"contrastive"| Contrastive["Contrastive Search Configuration"]
        
        Greedy --> Generate["Call T5 generate()"]
        Beam --> Generate
        Sampling --> Generate
        Contrastive --> Generate
        
        Generate --> Output["Return Generated Tokens"]
    end
```

Sources: [model/chat_model.py:14-74]()

## 5. Model Loading Strategies

The ChatBot supports multiple model loading strategies to accommodate different deployment scenarios and hardware constraints:

1. **Standard loading** using HuggingFace's `from_pretrained` for directory paths
2. **SafeTensors loading** for `.safetensors` files (memory-efficient format)
3. **PyTorch checkpoint loading** for traditional PyTorch saved models
4. **Memory-efficient loading** with Accelerate's `load_checkpoint_and_dispatch` as a fallback

This flexibility allows the ChatBot to run on hardware with limited VRAM (down to 512MB for inference).

```mermaid
flowchart TD
    Start["Load Model"] --> CheckPath["Check Path Type"]
    
    CheckPath -->|"Directory"| FromPretrained["from_pretrained()"]
    CheckPath -->|".safetensors"| SafeTensors["load_model()"]
    CheckPath -->|"Other File"| PyTorch["load_state_dict()"]
    
    FromPretrained --> CheckSuccess["Check Loading Success"]
    SafeTensors --> CheckSuccess
    PyTorch --> CheckSuccess
    
    CheckSuccess -->|"Success"| Done["Return Model"]
    CheckSuccess -->|"Failure"| Accelerate["Use Accelerate"]
    
    Accelerate --> InitEmpty["init_empty_weights()"]
    InitEmpty --> CreateEmpty["Create Empty Model"]
    CreateEmpty --> LoadDispatch["load_checkpoint_and_dispatch()"]
    LoadDispatch --> Done
```

Sources: [model/infer.py:32-64]()

## 6. Integration with Inference System

The ChatBot class is the central component of the inference system, serving as the foundation for both the CLI demo and API service. It abstracts away the complexities of model loading and text generation, providing a clean interface for other components.

```mermaid
flowchart TB
    subgraph "Inference System"
        InferConfig["InferConfig Class"] --> ChatBot["ChatBot Class"]
        TextToTextModel["TextToTextModel Class"] <--> ChatBot
        
        ChatBot --> CLIDemo["CLI Demo"]
        ChatBot --> APIService["API Service"]
        
        User["End User"] --> CLIDemo
        ExternalApp["External Application"] --> APIService
    end
```

Sources: [model/infer.py:18-121](), [model/chat_model.py:7-74]()

## 7. Error Handling and Fallbacks

The ChatBot implementation includes several error handling and fallback mechanisms:

1. Multiple model loading strategies with graceful fallback to Accelerate
2. Automatic device selection (CUDA if available, otherwise CPU)
3. Empty response handling with a default message
4. Type checking for input parameters

These mechanisms ensure robustness across different deployment environments and usage patterns.

Sources: [model/infer.py:32-64](), [model/infer.py:94-121]()

## 8. Usage Examples

### Streaming Chat Example

```python
from config import InferConfig
from model.infer import ChatBot

# Initialize with configuration
config = InferConfig(model_dir="path/to/model", max_seq_len=256)
bot = ChatBot(config)

# Streaming generation
streamer = bot.stream_chat("Tell me about machine learning")
for token in streamer:
    print(token, end="", flush=True)
```

### Non-streaming Chat Example

```python
from config import InferConfig
from model.infer import ChatBot

# Initialize with configuration
config = InferConfig(model_dir="path/to/model", max_seq_len=256)
bot = ChatBot(config)

# Single input
response = bot.chat("What is ChatLM-mini?")
print(response)

# Batch input
responses = bot.chat(["What is AI?", "Explain neural networks"])
for resp in responses:
    print(resp)
```

Sources: [model/infer.py:72-121]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli_demo.py](cli_demo.py)
- [img/stream_chat.gif](img/stream_chat.gif)

</details>



This document describes the Command Line Interface (CLI) system in ChatLM-mini-Chinese, providing a terminal-based interactive chat experience with the trained model.

For information about the API service integration, see [API Service](#6.3). For details about the underlying ChatBot implementation used by both interfaces, see [ChatBot Implementation](#6.1).

## Purpose and Features

The CLI provides a user-friendly terminal interface for directly interacting with the ChatLM-mini-Chinese model. It offers:

- Interactive chat with the model through a simple text interface
- Support for streaming responses (seeing the model's reply character by character)
- Conversation history management within a session
- Special commands for improving usability (`exit` and `cls`)
- Colored text formatting to distinguish user input from model responses

Sources: [cli_demo.py:1-18](), [cli_demo.py:42-105]()

## System Architecture

The CLI acts as a bridge between the user terminal input and the ChatBot class, which interfaces with the underlying model.

### CLI Component Diagram

```mermaid
graph TB
    User["Terminal Input"] --> CLI["cli_demo.py::chat()"]
    CLI --> ChatBotStream["ChatBot::stream_chat()"]
    CLI --> ChatBotNonStream["ChatBot::chat()"]
    ChatBotStream --> TextToTextModel["TextToTextModel"]
    ChatBotNonStream --> TextToTextModel
    TextToTextModel --> Model["Pretrained T5 Model"]
    Model --> TextToTextModel
    TextToTextModel --> ChatBotStream
    TextToTextModel --> ChatBotNonStream
    ChatBotStream --> RichText["Rich Text Display"]
    ChatBotNonStream --> ANSIDisplay["ANSI Colored Output"]
    RichText --> Terminal["Terminal Output"]
    ANSIDisplay --> Terminal
```

Sources: [cli_demo.py:9-13](), [cli_demo.py:42-103]()

## Interaction Flow

The following flowchart illustrates the user interaction flow in the CLI:

```mermaid
flowchart TB
    Start["Start CLI"] --> Welcome["Display Welcome Message"]
    Welcome --> Input["cli_demo.py::chat() - Wait for User Input"]
    Input --> Exit{"Input == 'exit'?"}
    Exit -- "Yes" --> End["End Session"]
    Exit -- "No" --> Clear{"Input == 'cls'?"}
    Clear -- "Yes" --> ClearHistory["Clear History & Screen"]
    ClearHistory --> Welcome
    Clear -- "No" --> Empty{"Input is empty?"}
    Empty -- "Yes" --> EmptyMsg["Display 'Please input question'"]
    EmptyMsg --> Input
    Empty -- "No" --> Stream{"stream=True?"}
    Stream -- "Yes" --> StreamProcess["ChatBot::stream_chat()"]
    Stream -- "No" --> NonStreamProcess["Show animation & ChatBot::chat()"]
    StreamProcess --> UpdateDisplay["Rich.Live - Update Display with Stream"]
    NonStreamProcess --> DisplayResult["Display Full Result"]
    UpdateDisplay --> ClearAndShow["Clear Screen & Show Full History"]
    DisplayResult --> Input
    ClearAndShow --> Input
```

Sources: [cli_demo.py:42-103]()

## Implementation Details

### Initialization

The CLI initializes the ChatBot with the default inference configuration:

```python
infer_config = InferConfig()
chat_bot = ChatBot(infer_config=infer_config)
```

It also determines the appropriate clear screen command based on the operating system:

```python
clear_cmd = 'cls' if platform.system().lower() == 'windows' else 'clear'
```

Sources: [cli_demo.py:9-15]()

### History Management

The CLI maintains a conversation history as a list of lists, where each inner list contains a user input and the corresponding model response:

```python
history = []  # Format: [[user_input1, model_response1], [user_input2, model_response2], ...]
```

The `build_prompt` function formats this history with ANSI color coding for display:

```python
def build_prompt(history: list[list[str]]) -> str:
    prompt = welcome_txt
    for query, response in history:
        prompt += '\n\033[0;33;40m用户：\033[0m{}'.format(query)
        prompt += '\n\033[0;32;40mChatBot：\033[0m\n{}\n'.format(response)
    return prompt
```

Sources: [cli_demo.py:20-25](), [cli_demo.py:81-102]()

### Chat Modes

The CLI supports two distinct chat modes:

#### 1. Streaming Mode (Default)

- Uses `ChatBot.stream_chat()` to get the model's response token by token
- Leverages the Rich library's `Live` class to create a live updating display
- Appends each token to the display as it's generated
- Updates the full conversation history after the complete response is generated

```python
streamer = chat_bot.stream_chat(input_txt)
rich_text = Text()
with Live(rich_text, refresh_per_second=15) as live: 
    for i, word in enumerate(streamer):
        rich_text.append(word)
        stream_txt.append(word)
```

#### 2. Non-streaming Mode

- Displays a spinning animation using `circle_print()` in a separate thread
- Uses `ChatBot.chat()` to get the complete model response at once
- Displays the full response when ready

```python
STOP_CIRCLE = False
thread = Thread(target=circle_print)
thread.start()
outs = chat_bot.chat(input_txt)
STOP_CIRCLE = True
thread.join()
```

The mode can be selected by changing the `stream` parameter when calling the `chat()` function.

Sources: [cli_demo.py:27-40](), [cli_demo.py:67-79](), [cli_demo.py:82-102]()

### Special Commands

The CLI supports the following special commands:

| Command | Function |
|---------|----------|
| `exit` | Terminates the CLI session |
| `cls` | Clears the screen and resets the conversation history |

Sources: [cli_demo.py:56-65]()

## Usage

To start the CLI, run:

```bash
python cli_demo.py
```

By default, the CLI starts in streaming mode. To use non-streaming mode, modify the function call at the end of the file:

```python
chat(stream=False)  # Change from the default True
```

Example conversation:

```
欢迎使用ChatBot，输入`exit`退出，输入`cls`清屏。

用户：你是谁？
ChatBot：
我是ChatLM-mini，一个基于人工智能技术开发的中文对话模型。我可以回答问题、提供信息、进行简单的对话交流等。
虽然我的能力有限，但我会尽力为您提供帮助。有什么我可以帮您的吗？

用户：exit
```

Sources: [cli_demo.py:104-105]()

## Dependencies

The CLI depends on the following modules:

| Module | Purpose |
|--------|---------|
| `platform` | Detecting operating system for clear screen command |
| `os` | Executing system commands (e.g., clearing the screen) |
| `time` | Managing time delays for animation |
| `threading.Thread` | Running the animation in a separate thread |
| `rich.text.Text` | Creating formatted text for streaming display |
| `rich.live.Live` | Creating live updating display for streaming mode |
| `model.infer.ChatBot` | Interface to the underlying model |
| `config.InferConfig` | Configuration settings for inference |

Sources: [cli_demo.py:1-10]()

## Technical Implementation Flow

The following diagram details the technical flow of the CLI from user input to model response:

```mermaid
flowchart LR
    subgraph UserInterface["Terminal Interface Layer"]
        Input["User Input"] --> Parser["Command Parser"]
        Parser -->|"exit"| Exit["Terminate"]
        Parser -->|"cls"| Clear["Clear History"]
        Parser -->|"query"| FormatInput["Format Input"]
    end
    
    subgraph ModelInterface["Model Interface Layer"]
        FormatInput --> ChatMode{"stream=True?"}
        ChatMode -->|"Yes"| StreamChat["ChatBot::stream_chat()"]
        ChatMode -->|"No"| NonStreamChat["ChatBot::chat()"]
        
        StreamChat --> StreamHandler["Rich.Live Handler"]
        NonStreamChat --> AnimationThread["circle_print Thread"]
        
        StreamHandler --> TokenByToken["Process Token by Token"]
        AnimationThread --> WaitForResponse["Wait for Complete Response"]
    end
    
    subgraph ResponseHandling["Response Processing Layer"]
        TokenByToken --> AppendToDisplay["Append to Rich.Text"]
        WaitForResponse --> DisplayFull["Display Full Response"]
        
        AppendToDisplay --> UpdateHistory["Update History"]
        DisplayFull --> ReturnToPrompt["Return to Prompt"]
        
        UpdateHistory --> ClearAndRebuild["Clear Screen & Rebuild Display"]
        ClearAndRebuild --> ReturnToPrompt
    end
```

Sources: [cli_demo.py:42-103]()

---

# Page: API Service

# API Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.py](config.py)

</details>



This document covers the API service implementation in the ChatLM-mini-Chinese project, which provides an HTTP interface for interacting with the chat model. For information about the command-line interface, see [Command Line Interface](#6.2).

## Overview

The API service allows external applications to interact with the ChatLM-mini-Chinese model through HTTP requests. It wraps the ChatBot implementation in a web server, making it possible to integrate the model with web applications, mobile apps, or other services.

```mermaid
graph TD
    subgraph "API Service Architecture"
        APIServer["api_demo.py FastAPI Server"] --> ChatBot["ChatBot Class"]
        ChatBot --> TextToTextModel["TextToTextModel"]
        TextToTextModel --> ModelLoading["Load Model from model_save/"]
    end
    
    subgraph "External Applications"
        WebClient["Web Client"] --> |HTTP Request| APIServer
        MobileApp["Mobile App"] --> |HTTP Request| APIServer
        OtherServices["Other Services"] --> |HTTP Request| APIServer
    end
    
    subgraph "Configuration"
        InferConfig["InferConfig Class"] --> APIServer
    end
```

Sources: [README.md:396-414](), [config.py:8-26]()

## Configuration

The API service is configured through the `InferConfig` class in the configuration system. The following table shows the key configuration parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| api_key | Authentication key for API access | "" |
| host | Host address to bind the server | "127.0.0.1" |
| port | Port number to listen on | 8812 |
| reload | Whether to enable hot reloading | True |
| workers | Number of worker processes | 1 |
| log_level | Logging level | "info" |
| max_seq_len | Maximum sequence length for generation | 320 |
| mixed_precision | Precision mode for inference | "bf16" |
| model_dir | Directory containing model files | "./model_save/" |

Sources: [config.py:8-26]()

## API Endpoints

The API service exposes a RESTful interface with the following endpoint:

```
POST /api/chat
```

This endpoint accepts a JSON payload with the input text and returns the model's response.

## Request-Response Flow

The following diagram illustrates the request-response flow through the API service:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant APIServer as "api_demo.py FastAPI Server"
    participant ChatBot as "ChatBot Class"
    participant Model as "TextToTextModel"
    
    Client->>APIServer: POST /api/chat {"input_txt": "query"}
    Note over APIServer: Authenticate request with API key
    APIServer->>ChatBot: chat(input_txt)
    ChatBot->>Model: Tokenize and generate response
    Model-->>ChatBot: Generated tokens
    ChatBot-->>APIServer: Decoded response text
    APIServer-->>Client: JSON Response {"response": "answer"}
```

Sources: [README.md:396-414]()

## Authentication

The API service supports authentication through an API key specified in the `InferConfig`. The API key must be included in the `Authorization` header of HTTP requests with the format `Bearer <api_key>`.

Sources: [config.py:21](), [README.md:407-409]()

## Usage Example

The following example demonstrates how to use the API service with curl:

```bash
curl --location '127.0.0.1:8812/api/chat' \
--header 'Content-Type: application/json' \
--header 'Authorization: Bearer Bearer' \
--data '{
    "input_txt": "感冒了要怎么办"
}'
```

The response will be a JSON object containing the model's answer:

```json
{
  "response": "感冒是一种常见的疾病，通常由病毒感染引起。以下是一些应对感冒的建议：\n1. 充分休息：感冒时身体需要更多的休息来恢复。\n2. 多喝水：保持身体充分水分有助于缓解症状。\n3. ..."
}
```

Sources: [README.md:406-413]()

## Integration with the System

The API service is part of the inference and deployment subsystem of the ChatLM-mini-Chinese project. It uses the same underlying ChatBot implementation as the command-line interface but exposes it through a web API.

```mermaid
graph LR
    subgraph "Model Training Pipeline"
        PreTraining["Pre-Training"] --> SFT["Supervised Fine-Tuning"]
        SFT --> DPO["Direct Preference Optimization"]
        DPO --> FinalModel["Final Model"]
    end
    
    subgraph "Inference System"
        FinalModel --> ChatBotImpl["ChatBot Implementation"]
        ChatBotImpl --> CLIDemo["cli_demo.py"]
        ChatBotImpl --> APIDemo["api_demo.py"]
    end
    
    subgraph "Configuration System"
        InferConfig["InferConfig"] --> ChatBotImpl
        InferConfig --> APIDemo
    end
    
    subgraph "External Applications"
        APIDemo --> WebApp["Web Application"]
        APIDemo --> MobileApp["Mobile Application"]
        APIDemo --> ThirdPartyService["Third-Party Service"]
    end
```

Sources: [README.md:10-34]()

## Performance Considerations

When deploying the API service, consider the following factors that can affect performance:

1. **Worker Processes**: The number of worker processes (`workers` parameter) affects concurrency and resource utilization.
2. **Model Loading**: Each worker process loads a separate copy of the model, which increases memory usage.
3. **Mixed Precision**: Using different precision modes (`mixed_precision` parameter) affects inference speed and memory usage.
4. **Maximum Sequence Length**: Longer sequence lengths (`max_seq_len` parameter) increase memory usage and processing time.

Sources: [config.py:8-26]()

## Running the API Service

To start the API service, run the following command:

```bash
python api_demo.py
```

This will start a FastAPI server with the configuration specified in `InferConfig`. The server will listen for requests on the configured host and port.

Sources: [README.md:401-403]()

## Deployment Recommendations

For production deployment of the API service, consider:

1. **Authentication**: Set a strong API key in the configuration.
2. **Host Binding**: Change the host from "127.0.0.1" to "0.0.0.0" to allow external connections.
3. **Worker Count**: Adjust the number of workers based on available resources and expected load.
4. **Reverse Proxy**: Use a reverse proxy like Nginx for additional security and load balancing.

Sources: [config.py:21-26]()

## Limitations

The API service currently has the following limitations:

1. Basic authentication mechanism (API key only)
2. No built-in rate limiting
3. Limited endpoints (chat functionality only)
4. No streaming response support

Sources: [README.md:396-414](), [config.py:8-26]()

---

# Page: Downstream Tasks

# Downstream Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune_examples/info_extract/data_process.py](finetune_examples/info_extract/data_process.py)
- [finetune_examples/info_extract/finetune_IE_task.ipynb](finetune_examples/info_extract/finetune_IE_task.ipynb)

</details>



This document describes how to fine-tune the ChatLM-mini-Chinese model for specific downstream tasks beyond its general chat capabilities. While the model is primarily designed for Chinese dialogue, it can be adapted to perform various specialized tasks through targeted fine-tuning. For information about the core model training process, see [Model Training](#5).

## 1. Introduction to Downstream Tasks

Downstream tasks are specific applications that leverage the language understanding capabilities of pre-trained models for targeted purposes. The ChatLM-mini-Chinese model, despite being only 0.2B parameters, can be effectively fine-tuned for specialized tasks while maintaining its core dialogue abilities.

The repository demonstrates this capability through a detailed example of fine-tuning for triplet information extraction, but the approach can be extended to other tasks such as classification, summarization, or other extraction tasks.

Sources: [README.md:417-441]()

## 2. The Fine-tuning Process for Downstream Tasks

### 2.1 General Workflow

The process of fine-tuning the ChatLM-mini-Chinese model for downstream tasks follows this general workflow:

```mermaid
flowchart TD
    subgraph DataPrep["Data Preparation"]
        RawData["Raw Task Data"] -->|Preprocessing| FormattedData["Formatted Prompt-Response Pairs"]
        FormattedData --> ParquetFormat["Parquet File Format"]
    end
    
    subgraph FineTuningProcess["Fine-tuning Process"]
        PretrainedModel["Pre-trained ChatLM-mini-Chinese Model"] --> ModelConfig["Configure Fine-tuning Parameters"]
        ParquetFormat --> DatasetPrep["Prepare Dataset with encode_fn"]
        ModelConfig --> Trainer["Initialize Seq2SeqTrainer"]
        DatasetPrep --> Trainer
        Trainer --> TrainModel["Fine-tune Model"]
        TrainModel --> SaveModel["Save Fine-tuned Model"]
    end
    
    subgraph Inference["Inference"]
        SaveModel --> LoadModel["Load Fine-tuned Model"]
        LoadModel --> RunInference["Run Inference on New Data"]
        RunInference --> TaskOutput["Task-specific Output"]
    end
    
    DataPrep --> FineTuningProcess
    FineTuningProcess --> Inference
```

Sources: [finetune_examples/info_extract/finetune_IE_task.ipynb:45-62](), [finetune_examples/info_extract/finetune_IE_task.ipynb:70-155]()

### 2.2 Fine-tuning Configuration

ChatLM-mini-Chinese uses the `SFTconfig` class to configure fine-tuning parameters. Key parameters include:

```
finetune_from_ckp_file: Path to the pre-trained model
sft_train_file: Path to the fine-tuning dataset
output_dir: Directory to save the fine-tuned model
max_seq_len: Maximum sequence length
batch_size: Training batch size
gradient_accumulation_steps: Number of steps to accumulate gradients
learning_rate: Learning rate for fine-tuning
num_train_epochs: Number of training epochs
```

Sources: [finetune_examples/info_extract/finetune_IE_task.ipynb:164-176]()

## 3. Information Extraction Example

The repository provides a comprehensive example of fine-tuning the model for triplet information extraction, which involves identifying subject-predicate-object triplets from Chinese text.

### 3.1 Task Description

Triplet information extraction involves extracting structured information from unstructured text in the form of (subject, predicate, object) triplets. For example:

**Input text:** "《写生随笔》是冶金工业2006年出版的图书，作者是张来亮"  
**Expected output:** "[(写生随笔,作者,张来亮),(写生随笔,出版社,冶金工业)]"

The task demonstrates how the model can be fine-tuned to perform structured information extraction while maintaining its general dialogue capabilities.

Sources: [README.md:418-420](), [finetune_examples/info_extract/finetune_IE_task.ipynb:219-226]()

### 3.2 Data Format and Processing

```mermaid
flowchart TB
    subgraph RawData["Raw Information Extraction Data"]
        BaiduDataset["Baidu Triplet Extraction Dataset"]
    end
    
    subgraph DataProcessing["Data Processing"]
        RawData --> CleanData["Clean Raw Data"]
        CleanData --> FormatPrompt["Format as Prompt-Response Pairs"]
        FormatPrompt --> SplitData["Split into Train/Dev/Test"]
    end
    
    subgraph TrainingData["Training Data Format"]
        SplitData --> PromptFormat["Prompt: '请抽取出给定句子中的所有三元组。给定句子：{text}'"]
        PromptFormat --> ResponseFormat["Response: [(subject,predicate,object),...]"]
        ResponseFormat --> TrainingDataset["JSON Training Dataset"]
    end
    
    DataProcessing --> TrainingData
```

The data processing pipeline transforms the raw triplet extraction data into a format suitable for fine-tuning:

1. The raw data is processed to extract and clean triplets from text
2. Data is formatted as prompt-response pairs where:
   - The prompt is structured as: "请抽取出给定句子中的所有三元组。给定句子：{text}"
   - The response is formatted as a list of triplets: "[(subject,predicate,object),...]"
3. The processed data is split into training, development, and test sets

Sources: [finetune_examples/info_extract/data_process.py:89-146](), [finetune_examples/info_extract/finetune_IE_task.ipynb:45-62]()

### 3.3 Fine-tuning Implementation

The fine-tuning process leverages the Hugging Face `Seq2SeqTrainer` to train the model:

```mermaid
flowchart TD
    subgraph ModelLoading["Model and Tokenizer Loading"]
        LoadTokenizer["Load PreTrainedTokenizerFast"] --> LoadModel["Load Pre-trained TextToTextModel"]
    end
    
    subgraph DatasetPreparation["Dataset Preparation"]
        ProcessDataset["Process Dataset with encode_fn"] --> DataCollator["Initialize DataCollatorForSeq2Seq"]
    end
    
    subgraph TrainingSetup["Training Setup"]
        GenConfig["Configure GenerationConfig"] --> TrainArgs["Set Seq2SeqTrainingArguments"]
        TrainArgs --> InitTrainer["Initialize Seq2SeqTrainer"]
    end
    
    subgraph TrainingProcess["Training Process"]
        StartTraining["Start Training"] --> SaveCheckpoints["Save Checkpoints"]
        SaveCheckpoints --> LogLoss["Log Training Loss"]
        LogLoss --> SaveFinalModel["Save Final Model"]
    end
    
    ModelLoading --> DatasetPreparation
    DatasetPreparation --> TrainingSetup
    TrainingSetup --> TrainingProcess
```

Key implementation details:
- The model is loaded from a pre-trained checkpoint
- The dataset is processed with the tokenizer's `encode_plus` function
- Training uses `Seq2SeqTrainer` with `DataCollatorForSeq2Seq` for efficient batch processing
- Custom generation configuration is used to control model output behavior

Sources: [finetune_examples/info_extract/finetune_IE_task.ipynb:70-155]()

### 3.4 Evaluation and Results

The fine-tuned model is evaluated on a test set from the Baidu triplet extraction dataset. Results are reported using standard metrics:

| Model | F1 Score | Precision | Recall |
|-------|----------|-----------|--------|
| ChatLM-Chinese-0.2B fine-tuned | 0.74 | 0.75 | 0.73 |
| ChatLM-Chinese-0.2B without pre-training | 0.51 | 0.53 | 0.49 |
| Traditional deep learning method | 0.80 | 0.79 | 80.1 |

The evaluation demonstrates that the fine-tuned model achieves good performance on the extraction task. Importantly, the fine-tuned model maintains its general dialogue capabilities even after specialization.

Sources: [README.md:432-441](), [finetune_examples/info_extract/finetune_IE_task.ipynb:395-416]()

### 3.5 Post-Processing Output

The model outputs triplets in a structured text format that requires parsing. The repository provides utility functions for this purpose:

```python
def text_to_spo_list(sentence: str) -> str:
    '''
    Convert output text to SPO list, time complexity: O(n)
    '''
    # Implementation processes the text format [(s,p,o),(s,p,o),...] 
    # into a list of tuples [(s,p,o),...]
```

Sources: [finetune_examples/info_extract/finetune_IE_task.ipynb:240-266]()

## 4. Maintaining Dialogue Capabilities

One key advantage of the ChatLM-mini-Chinese model is that it retains its general dialogue capabilities even after fine-tuning for specific tasks. This allows the model to handle both specialized tasks and general conversations with a single model.

The repository demonstrates this by showing examples of the fine-tuned information extraction model responding to general chat queries:

```
User: "你好"
Model: "你好，有什么我可以帮你的吗？"

User: "请抽取出给定句子中的所有三元组。给定句子：江苏省赣榆海洋经济开发区位于赣榆区青口镇临海而建，2003年1月28日，经江苏省人民政府《关于同意设立赣榆海洋经济开发区的批复》（苏政复〔2003〕14号）文件批准为全省首家省级海洋经济开发区，"
Model: "[(江苏省赣榆海洋经济开发区,成立日期,2003年1月28日)]"

User: "如何看待最近南方天气突然变冷？"
Model: "南方地区气候干燥，气候寒冷，冬季寒冷，夏季炎热，冬季寒冷的原因很多，可能是由于全球气候变暖导致的。..."
```

This multi-task capability makes the model more versatile and efficient, as it can handle both specialized tasks and general conversations without the need for multiple models.

Sources: [finetune_examples/info_extract/finetune_IE_task.ipynb:420-439](), [README.md:428-429]()

## 5. Best Practices for Fine-tuning

Based on the repository's implementation, here are best practices for fine-tuning the ChatLM-mini-Chinese model for downstream tasks:

1. **Data Formatting**: Format your task as a Text-to-Text problem with structured prompts
2. **Learning Rate**: Use a relatively low learning rate (1e-5 to 5e-5) for fine-tuning
3. **Add EOS Token**: Always add the `[EOS]` token to both prompts and responses during fine-tuning
4. **Sequence Length**: Keep sequence lengths reasonable (512 tokens or less) to optimize training efficiency
5. **Model Integration**: Configure the ChatBot class to load your fine-tuned model for inference
6. **Task Preservation**: Remember that fine-tuning for a specific task will not eliminate the model's general dialogue capabilities

Sources: [finetune_examples/info_extract/finetune_IE_task.ipynb:164-176](), [README.md:194-196]()

## 6. Other Potential Downstream Tasks

While the repository specifically demonstrates triplet information extraction, the same fine-tuning approach can be applied to other downstream tasks such as:

1. **Text Classification**: Sentiment analysis, topic classification, intent recognition
2. **Named Entity Recognition**: Identifying entities like organizations, people, and locations
3. **Text Summarization**: Generating concise summaries of longer texts
4. **Question Answering**: Extracting answers from context paragraphs
5. **Text Generation**: Creating structured content like poems, code, or formatted text

The implementation would follow a similar pattern to the information extraction example, with task-specific data preparation and evaluation methods.

Sources: [README.md:417-441]()

## 7. Conclusion

Fine-tuning the ChatLM-mini-Chinese model for downstream tasks demonstrates its versatility despite its compact size (0.2B parameters). The repository provides a detailed example for triplet information extraction that can serve as a template for other tasks.

The key advantage of this approach is that it allows the model to perform specialized tasks while maintaining its general dialogue capabilities, making it more efficient and versatile for a range of applications.

Sources: [README.md:32-33](), [README.md:417-441]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides a comprehensive guide for installing the ChatLM-mini-Chinese system and managing its dependencies. For information about using the model after installation, see [Inference and Deployment](#6).

## Overview

ChatLM-mini-Chinese is a small Chinese dialogue model with 0.2B parameters (approximately 210M when accounting for shared weights). The model can be installed and run on consumer-grade hardware with minimal GPU memory requirements.

```mermaid
flowchart TB
    subgraph "Installation Process"
        Clone["Clone Repository"] --> InstallDep["Install Dependencies"]
        InstallDep --> DownloadModel["Download Pre-trained Model"]
        DownloadModel --> Verification["Verify Installation"]
    end
    
    subgraph "Installation Options"
        Pip["pip install"] -.-> InstallDep
        Conda["conda install"] -.-> InstallDep
        HuggingFace["Hugging Face Hub"] -.-> DownloadModel
        ModelScope["ModelScope"] -.-> DownloadModel
        ManualDownload["Manual Download"] -.-> DownloadModel
    end
```

Sources: [README.md:198-235]()

## System Requirements

The system has different hardware requirements depending on your usage scenario:

| Usage | Minimum Requirements | Recommended Hardware |
|-------|---------------------|-------------|
| Inference | 512MB GPU VRAM (float16) | 4GB+ GPU VRAM |
| Pre-training | 4GB GPU VRAM (batch_size=1, fp16/bf16) | 24GB GPU VRAM |
| SFT & DPO | 8GB GPU VRAM | 16GB+ GPU VRAM |
| Hardware used in development | **Pre-training**: 2x RTX A5000 (24GB)<br>**SFT/DPO**: RTX 4060 Ti 16GB | |

Python 3.10 is strongly recommended. Older Python versions may not be compatible with the required dependencies.

Sources: [README.md:12-13](), [README.md:114-125](), [README.md:203-206]()

## Installation Steps

### 1. Clone the Repository

```bash
git clone --depth 1 https://github.com/charent/ChatLM-mini-Chinese.git
cd ChatLM-mini-Chinese
```

Sources: [README.md:198-202]()

### 2. Install Dependencies

Dependencies can be installed using either pip or conda:

```bash
# Using pip
pip install -r ./requirements.txt

# Using conda
conda install --yes --file ./requirements.txt
```

If pip installed the CPU version of PyTorch, you can install the CUDA version with:

```bash
# Install PyTorch with CUDA 11.8 support
pip3 install torch --index-url https://download.pytorch.org/whl/cu118
```

Sources: [README.md:208-216]()

### 3. Download the Pre-trained Model

You can download the model using one of the following methods:

```bash
# From Hugging Face Hub (requires Git LFS)
git clone --depth 1 https://huggingface.co/charent/ChatLM-mini-Chinese

# Alternative: From ModelScope (if Hugging Face is inaccessible)
git clone --depth 1 https://www.modelscope.cn/charent/ChatLM-mini-Chinese.git

# Move the downloaded files to the model_save directory
mv ChatLM-mini-Chinese model_save
```

You can also use ModelScope within Python code:

```python
from modelscope import snapshot_download
model_id = snapshot_download('charent/ChatLM-mini-Chinese', cache_dir='./model_save')
```

Sources: [README.md:225-237](), [README.md:151-161]()

### 4. Verify Required Files

Ensure the `model_save` directory contains the following files:

```
model_save/
├─ config.json
├─ configuration_chat_model.py
├─ generation_config.json
├─ model.safetensors
├─ modeling_chat_model.py
├─ special_tokens_map.json
├─ tokenizer.json
└─ tokenizer_config.json
```

Sources: [README.md:380-393]()

## Core Dependencies and Their Purposes

The following diagram shows the key dependencies and their relationships to system components:

```mermaid
graph TD
    subgraph "ModelComponents"
        TextToTextModel["TextToTextModel"] --> Tokenizer["PreTrainedTokenizerFast"]
        TextToTextModel --> ModelWeights["T5 Model Weights"]
        ChatBot["ChatBot Class"] --> TextToTextModel
        ChatTrainer["ChatTrainer"] --> TextToTextModel
    end
    
    subgraph "MLFrameworks"
        PyTorch["torch 2.1.1"] --> TextToTextModel
        Transformers["transformers 4.36.0"] --> TextToTextModel
        Transformers --> Tokenizer
        Accelerate["accelerate 0.25.0"] --> ChatTrainer
        PEFT["peft 0.6.2"] --> DPO["DPO Training"]
        TRL["trl 0.7.4"] --> DPO
    end
    
    subgraph "DataHandling"
        Datasets["datasets 2.15.0"] --> DataLoading["Dataset Loading"]
        PyArrow["pyarrow 14.0.1"] --> DataLoading
        FastParquet["fastparquet 2023.10.1"] --> ParquetDS["Parquet Datasets"]
        DataSketch["datasketch 1.6.4"] --> Deduplication["Dataset Deduplication"]
        Pandas["pandas 2.1.4"] --> DataProcessing["Data Processing"]
    end
    
    subgraph "TextProcessing"
        Tokenizers["tokenizers 0.15.0"] --> TokenizerTraining["Tokenizer Training"]
        SentencePiece["sentencepiece 0.1.99"] --> TokenizerTraining
        Jieba["jieba 0.42.1"] --> ChineseProcessing["Chinese Text Processing"]
        OpenCC["opencc_python_reimplemented 0.1.7"] --> ChineseProcessing
    end
    
    subgraph "Deployment"
        FastAPI["fastapi 0.109.1"] --> APIService["API Service"]
        Uvicorn["uvicorn 0.24.0.post1"] --> APIService
    end
```

Sources: [requirements.txt:1-29]()

### Dependency Categories

| Category | Key Dependencies | Purpose |
|----------|-----------------|---------|
| Core ML | torch, transformers, accelerate | Fundamental libraries for model architecture and training |
| Optimization | peft, trl | Parameter-efficient fine-tuning and reinforcement learning |
| Data Processing | datasets, pyarrow, fastparquet, pandas | Dataset loading, manipulation, and storage |
| Text Processing | tokenizers, sentencepiece, jieba | Text tokenization and Chinese-specific processing |
| Deployment | fastapi, uvicorn | Serving the model via API |
| Utilities | tqdm, rich, colorlog, fire | Progress tracking, rich formatting, logging, CLI |

Sources: [requirements.txt:1-29]()

## Dependency Installation Flow

The following diagram shows how the dependencies are installed and used in the system:

```mermaid
flowchart TB
    subgraph "Code Requirements"
        Requirements["requirements.txt"] --> PipInstall["pip install"]
        Requirements --> CondaInstall["conda install"]
    end
    
    subgraph "Core Dependencies"
        PipInstall --> PyTorch["torch 2.1.1"]
        PipInstall --> Transformers["transformers 4.36.0"]
        PipInstall --> Accelerate["accelerate 0.25.0"]
        CondaInstall --> PyTorch
        CondaInstall --> Transformers
        CondaInstall --> Accelerate
    end
    
    subgraph "Model Loading"
        PyTorch --> ModelLoading["Load Model with AutoModelForSeq2SeqLM"]
        Transformers --> ModelLoading
        ModelLoading --> RunInference["Run Inference"]
    end
    
    subgraph "Optional CUDA Support"
        NVDrivers["NVIDIA Drivers"] --> CUDA["CUDA Toolkit"]
        CUDA --> PyTorchCUDA["torch+cu118"]
        PyTorchCUDA --> GPUAcceleration["GPU Acceleration"]
    end
```

Sources: [README.md:208-216](), [README.md:154-171]()

## Verification and Testing

After installation, you can verify that everything is working correctly by running:

```bash
python cli_demo.py
```

This will load the model and start an interactive CLI session where you can chat with the model.

You can also test the API service:

```bash
python api_demo.py
```

This starts a web server that you can query using HTTP requests.

Sources: [README.md:396-399](), [README.md:401-404]()

## Troubleshooting Common Issues

### CUDA/GPU Issues

If you encounter GPU-related errors:
- Ensure NVIDIA drivers are installed and up-to-date
- Check that the CUDA version is compatible with your PyTorch version
- For memory limitations, reduce `max_seq_len` or use half-precision (`fp16`)

### Hugging Face Connection Issues

If you can't connect to Hugging Face:
- Use the ModelScope alternative as shown above
- Try a VPN or proxy if you're in a region with restricted access
- Download files manually and place them in the `model_save` directory

### Out of Memory Errors

For OOM (Out of Memory) errors during inference:
- Use half-precision with `fp16` mode
- Reduce the maximum sequence length
- Process inputs in smaller batches

Sources: [README.md:151-161](), [README.md:154-171]()

## Next Steps

After successful installation, you may want to:
- Explore the [Inference and Deployment](#6) page for usage instructions
- Learn about [Model Training](#5) if you want to fine-tune the model
- Check the [Configuration System](#3) to understand how to adjust parameters

Sources: [README.md:13](), [README.md:396-414]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/.gitignore](eval/.gitignore)
- [eval/c_eavl.ipynb](eval/c_eavl.ipynb)
- [eval/cmmlu.ipynb](eval/cmmlu.ipynb)

</details>



This page documents the evaluation system used to assess the performance of the ChatLM-mini-Chinese model on standardized Chinese language benchmarks. It covers the evaluation methodology, benchmark details, implementation approaches, and interpretation of results. For information about model training and fine-tuning, see [Model Training](#5).

## 1. Evaluation Overview

The ChatLM-mini-Chinese model is evaluated using two primary Chinese language benchmarks: C-Eval and CMMLU. These benchmarks consist of multiple-choice questions across various domains, designed to assess language models' knowledge and reasoning capabilities in Chinese contexts.

The evaluation process follows a zero-shot approach, where the model is not exposed to examples of questions and answers before testing. Given the model's training approach (which wasn't specifically optimized for multiple-choice question answering), these evaluations primarily serve as baseline measurements rather than competitive benchmarks.

```mermaid
flowchart TD
    subgraph "Evaluation System"
        ModelLoad["Load ChatLM-mini Model"]
        BenchmarkData["Load Benchmark Data\n(C-Eval/CMMLU)"]
        Formatter["Format Questions as Prompts"]
        Inference["Model Inference"]
        Scorer["Score Predictions"]
        ReportGenerator["Generate Performance Report"]
    end

    ModelLoad --> Inference
    BenchmarkData --> Formatter
    Formatter --> Inference
    Inference --> Scorer
    Scorer --> ReportGenerator
```

Sources: [eval/c_eavl.ipynb:1-15](), [eval/cmmlu.ipynb:1-21](), [README.md:442-452]()

## 2. Evaluation Methodology

### 2.1 Zero-Shot Approach

The evaluation employs a zero-shot methodology, where the model is directly tested on benchmark questions without being shown examples first. This approach measures the model's inherent knowledge rather than its ability to follow examples.

For multiple-choice questions, there are two common evaluation methods:
1. **Response Generation**: The model generates a complete answer
2. **Token Probability**: The model calculates probabilities for answer tokens (A, B, C, D)

ChatLM-mini-Chinese uses the token probability approach for evaluation, measuring the likelihood of each answer option and selecting the most probable one.

```mermaid
flowchart LR
    subgraph "Zero-Shot Evaluation Process"
        Question["Question & Options"] --> Prompt["Formatted Prompt"]
        Prompt --> Model["ChatLM-mini Model"]
        Model --> TokenProbs["A/B/C/D Token Probabilities"]
        TokenProbs --> Selection["Select Highest Probability"]
        Selection --> Answer["Predicted Answer"]
    end
```

Sources: [eval/c_eavl.ipynb:85-108](), [eval/cmmlu.ipynb:60-112]()

### 2.2 Prompt Formatting

For both C-Eval and CMMLU, questions are formatted as structured prompts that include:
1. The question itself
2. Multiple choice options (A, B, C, D)
3. Instructions to answer with a letter

Example prompt format:
```
请回答单选题，回答字母A、B、C、D即可。问题：
{question}
答案选项：
A：{option_A}
B：{option_B}
C：{option_C}
D：{option_D}
```

This structured format ensures consistency across evaluation questions and provides clear instructions to the model.

Sources: [eval/c_eavl.ipynb:101-110]()

## 3. Benchmark Details

### 3.1 C-Eval Benchmark

C-Eval is a comprehensive Chinese evaluation suite designed to test language models on subjects relevant to the Chinese educational system and culture. It includes multiple-choice questions from various domains and difficulty levels.

The implementation of C-Eval evaluation in this project involves:
1. Loading the C-Eval dataset
2. Formatting questions into model-compatible prompts
3. Running inference and tracking token probabilities for answer options
4. Computing accuracy scores by category

The evaluation code processes subject-wise data and aggregates results into major categories (Humanities, STEM, Social Science, Other).

Sources: [eval/c_eavl.ipynb:1-108](), [README.md:444-451]()

### 3.2 CMMLU Benchmark

CMMLU (Chinese Massive Multitask Language Understanding) is another Chinese-focused benchmark that covers 67 subjects across various disciplines. It's specifically designed to evaluate language models' capabilities in Chinese-specific contexts.

The CMMLU evaluation follows a similar approach to C-Eval:
1. Loading subject-specific test data
2. Running zero-shot inference
3. Calculating token probabilities for answer options
4. Computing and reporting accuracy metrics

The results are organized into major categories including STEM, Humanities, Social Science, Other, and China-specific topics.

Sources: [eval/cmmlu.ipynb:1-110]()

## 4. Implementation Details

```mermaid
classDiagram
    class EvaluationProcess {
        +model: AutoModelForSeq2SeqLM
        +tokenizer: AutoTokenizer
        +generation_config: GenerationConfig
        +load_benchmark_data()
        +format_prompt()
        +calculate_token_probabilities()
        +score_predictions()
        +aggregate_results()
    }

    class CEvalImplementation {
        +ceval_dir: String
        +result_save_dir: String
        +subject_files: List
        +eval_df: DataFrame
        +generate_predictions()
        +calculate_accuracy()
    }

    class CMMluImplementation {
        +data_dir: String
        +save_dir: String
        +num_few_shot: Int
        +max_length: Int
        +eval(model, tokenizer, subject, dev_df, test_df)
        +run_eval(model, tokenizer, eval_func, args)
    }

    EvaluationProcess <|-- CEvalImplementation
    EvaluationProcess <|-- CMMluImplementation
```

### 4.1 C-Eval Implementation

The C-Eval evaluation is implemented in [eval/c_eavl.ipynb](), which handles:

1. **Dataset Loading**: Downloads and processes the C-Eval dataset with subject categories.
2. **Batch Processing**: Processes evaluation questions in batches for efficiency.
3. **Token Probability Calculation**:
   ```python
   scores = torch.stack(outputs['scores'], dim=1)
   scores = torch.softmax(scores, dim=2)
   scores = scores[..., 0, choices_ids]  # Get first token probabilities for A,B,C,D
   choices_index = torch.argmax(scores, dim=1)
   ```
4. **Result Aggregation**: Summarizes performance across different subject categories.

The implementation uses the `GenerationConfig` class to configure generation parameters, setting the model to produce deterministic outputs with minimal token generation.

Sources: [eval/c_eavl.ipynb:290-356]()

### 4.2 CMMLU Implementation

The CMMLU evaluation in [eval/cmmlu.ipynb]() follows a similar structure but with the CMMLU dataset:

1. **Evaluation Function**: Implements an `eval` function that handles subject-specific evaluation.
2. **Token Selection Logic**:
   ```python
   scores = torch.stack(outputs['scores'], dim=1).to('cpu')
   scores = torch.softmax(scores, dim=2)
   scores = scores[..., 0, choices_ids]  # Get first token probabilities for A,B,C,D
   choices_index = torch.argmax(scores)
   ```
3. **Category-Based Reporting**: Aggregates and reports results by major subject categories.

The evaluation uses a zero-shot approach (`num_few_shot=0`) and processes a comprehensive range of subject areas.

Sources: [eval/cmmlu.ipynb:62-112](), [eval/cmmlu.ipynb:200-209]()

## 5. Benchmark Results

### 5.1 C-Eval Results

The ChatLM-mini-Chinese model achieves the following accuracy scores on the C-Eval benchmark:

| Category       | Correct | Question Count | Accuracy |
|----------------|---------|----------------|----------|
| Humanities     | 63      | 257            | 24.51%   |
| Other          | 89      | 384            | 23.18%   |
| STEM           | 89      | 430            | 20.70%   |
| Social Science | 72      | 275            | 26.18%   |

These results represent baseline performance without specific fine-tuning for multiple-choice question answering.

Sources: [README.md:446-451](), [eval/c_eavl.ipynb:596-621]()

### 5.2 CMMLU Results

On the CMMLU benchmark, the model achieves the following category-level scores:

| Category       | Accuracy |
|----------------|----------|
| STEM           | 25.16%   |
| Humanities     | 24.78%   |
| Social Science | 25.42%   |
| Other          | 25.15%   |
| China-specific | 25.26%   |
| **Overall**    | **25.17%** |

The CMMLU results show relatively consistent performance across categories, with slightly better performance on social science topics.

Sources: [eval/cmmlu.ipynb:191-196]()

### 5.3 Performance Analysis

The evaluation results should be interpreted with the following considerations:

1. **Training Context**: The model was not specifically trained on large datasets or fine-tuned for multiple-choice question answering.

2. **Baseline Performance**: The scores (around 20-26%) serve as baseline measurements rather than competitive benchmarks.

3. **Random Chance**: For four-option multiple-choice questions, random guessing would yield approximately 25% accuracy, indicating the model performs near random chance on these benchmarks.

4. **Evaluation Method**: The token probability approach focuses on direct selection rather than reasoning capability.

The results provide a reference point for assessing improvements in future model iterations and fine-tuning approaches.

Sources: [README.md:442-444]()

## 6. Running Evaluations

To run evaluations on your own instance of the model:

1. **C-Eval Evaluation**:
   - Download the C-Eval dataset
   - Run the notebook at [eval/c_eavl.ipynb]()
   - Results will be saved to the specified results directory

2. **CMMLU Evaluation**:
   - Clone the CMMLU repository
   - Run the notebook at [eval/cmmlu.ipynb]()
   - View aggregated results by category

Both evaluations support configuration options like batch size and model path to accommodate different testing environments.

Sources: [eval/c_eavl.ipynb:35-65](), [eval/cmmlu.ipynb:40-57]()

---

# Page: Utilities and Helper Functions

# Utilities and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/functions.py](utils/functions.py)
- [utils/logger.py](utils/logger.py)

</details>



This document provides detailed information about the utility functions and helper classes used throughout the ChatLM-mini-Chinese system. These utilities provide essential support for core functionalities across model training, data processing, evaluation, and deployment components.

## Overview of Utility Components

The ChatLM-mini-Chinese project includes several utility modules that provide reusable functionality across the system. These utilities are organized into logical groups based on their purpose:

```mermaid
flowchart TB
    Utilities["Utility Components"]
    
    Utilities --> TrainingUtils["Training Utilities"]
    Utilities --> DataUtils["Data Processing Utilities"]
    Utilities --> EvalUtils["Evaluation Metrics"]
    Utilities --> ConfigUtils["Configuration Utilities"]
    Utilities --> SystemUtils["System Utilities"]
    Utilities --> LoggingUtils["Logging Utilities"]
    
    TrainingUtils --> MyTrainerCallback["MyTrainerCallback"]
    
    DataUtils --> DropDatasetDuplicate["DropDatasetDuplicate"]
    DataUtils --> TextProcessing["Text Processing Functions"]
    
    EvalUtils --> F1Metrics["F1/Precision/Recall"]
    EvalUtils --> BleuScore["BLEU Score Implementation"]
    
    ConfigUtils --> T5Config["T5 Configuration Conversion"]
    ConfigUtils --> JsonConfig["JSON Configuration Utilities"]
    
    SystemUtils --> DiskSpace["Disk Space Check"]
    SystemUtils --> FileUtils["File Path Utilities"]
    
    LoggingUtils --> Logger["Custom Logger"]
    
    classDef default font-size:14px;
```

Sources: [utils/functions.py:1-378](), [utils/logger.py:1-104]()

## Training Utilities

### MyTrainerCallback

`MyTrainerCallback` extends Hugging Face's `TrainerCallback` to provide enhanced functionality during training, particularly for optimizing memory usage on systems with limited VRAM.

```mermaid
classDiagram
    class TrainerCallback {
        +on_log()
        +on_epoch_end()
        +...other methods
    }
    
    class MyTrainerCallback {
        +log_cnt: int
        +on_log(args, state, control, **kwargs)
        +on_epoch_end(args, state, control, **kwargs)
    }
    
    TrainerCallback <|-- MyTrainerCallback
    
    note for MyTrainerCallback "Manages CUDA memory\nForces model saving at epoch end"
```

This callback performs two key functions:
1. **Memory Management**: Periodically clears CUDA cache to prevent out-of-memory (OOM) errors on low-VRAM systems
2. **Checkpoint Management**: Forces model saving at the end of each training epoch by setting `control.should_save = True`

Sources: [utils/functions.py:26-43]()

## Data Processing Utilities

### Document Deduplication

The `DropDatasetDuplicate` class provides efficient detection and removal of duplicate or highly similar documents from a dataset using MinHash Locality-Sensitive Hashing (LSH).

```mermaid
classDiagram
    class MinHashLSH {
        +insert()
        +query()
    }
    
    class DropDatasetDuplicate {
        +similar_index_cluster: defaultdict
        +data_lsh: MinHashLSH
        +num_perm: int
        +add_doc(index, doc)
        +get_duplicate_indexs()
    }
    
    DropDatasetDuplicate --> MinHashLSH: uses
    
    note for DropDatasetDuplicate "Detects similar documents\nusing MinHash LSH algorithm"
```

Key features:
- Uses the MinHash LSH algorithm for efficient similarity detection
- Configurable similarity threshold (default: 0.85)
- Removes punctuation and special characters before comparison
- Returns indices of duplicate documents for removal

Usage example:
```python
deduplicator = DropDatasetDuplicate(threshold=0.85)
for i, doc in enumerate(documents):
    deduplicator.add_doc(i, doc)
duplicate_indices = deduplicator.get_duplicate_indexs()
```

Sources: [utils/functions.py:58-101]()

### Text Processing Functions

The utility module provides several text processing functions:

| Function | Purpose | Description |
|----------|---------|-------------|
| `fixed_response()` | Response truncation repair | Finds the last valid ending punctuation mark in a truncated response |
| `fixed_space()` | Space normalization | Removes single spaces while preserving double spaces (reduced to single) |
| `_get_doc_mini_hash()` | Document hashing | Creates a MinHash signature for document similarity comparison |

Additionally, the module defines regular expressions for text processing:
- `NON_CHAR`: Matches non-Chinese, non-English, non-digit, and non-underscore characters
- `END_PUN`: Set of ending punctuation symbols used for response fixing

Sources: [utils/functions.py:23-24](), [utils/functions.py:47-57](), [utils/functions.py:193-223]()

## Evaluation Metrics

The utility module implements several evaluation metrics for assessing model performance:

### F1 Score Calculation

The `f1_p_r_compute()` function calculates F1 score, precision, and recall for subject-predicate-object (SPO) triples, with special handling for song and album relationships.

```python
f1, precision, recall = f1_p_r_compute(spo_list_pred, spo_list_true, repair=True)
```

Sources: [utils/functions.py:123-190]()

### BLEU Score Implementation

The system provides a custom BLEU score implementation with the following functions:

| Function | Purpose |
|----------|---------|
| `get_bleu4_score()` | Calculates BLEU-4 score between reference and output texts |
| `extract_Ngram()` | Extracts n-grams from text for BLEU calculation |

The custom implementation allows for both string and list inputs and handles brevity penalty calculation.

Sources: [utils/functions.py:288-351]()

## Configuration Utilities

### T5 Configuration Conversion

The `get_T5_config()` function converts the user-defined `T5ModelConfig` into a Hugging Face `T5Config` object, setting appropriate model parameters:

```python
t5_config = get_T5_config(user_config, vocab_size, decoder_start_token_id, eos_token_id)
```

Key parameters include model dimensions, number of layers, and token IDs.

Sources: [utils/functions.py:104-121]()

### JSON Configuration Handling

Two key functions handle JSON configuration:

1. `json_to_dataclass()`: Converts a JSON file to a Python dataclass for type-safe configuration
2. `save_model_config()`: Saves model configuration dictionary to a JSON file

```mermaid
flowchart LR
    JSON["JSON File"] --> JsonToDataclass["json_to_dataclass()"]
    JsonToDataclass --> DataClass["Python Dataclass"]
    
    ConfigDict["Config Dictionary"] --> SaveModelConfig["save_model_config()"]
    SaveModelConfig --> OutputJSON["Output JSON File"]
```

Sources: [utils/functions.py:249-362]()

## System Utilities

### Filesystem Utilities

The module provides several filesystem utility functions:

| Function | Purpose | Description |
|----------|---------|-------------|
| `get_free_space_of_disk()` | Disk space checking | Returns available space in GB for a specified folder |
| `get_path_of_suffix_files()` | File discovery | Finds all files with a specific suffix in a directory tree |
| `my_average()` | Safe average calculation | Calculates average of a list, returns 0.0 for empty lists |

The `get_free_space_of_disk()` function is cross-platform, supporting both Windows and POSIX systems.

Sources: [utils/functions.py:225-286](), [utils/functions.py:240-246]()

## Logging System

### Custom Logger

The `Logger` class provides a customizable logging solution with support for:
- Console output with color-coded log levels
- File output with configurable paths
- Independent control of console and file logging

```mermaid
classDiagram
    class Logger {
        -stdout_logger: Logger
        -file_logger: Logger
        +__init__(logger_name, level, std_out, save2file, file_name)
        +info(message, std_out, save_to_file)
        +debug(message, std_out, save_to_file)
        +warning(message, std_out, save_to_file)
        +error(message, std_out, save_to_file)
    }
    
    class logging.Logger {
        +setLevel()
        +addHandler()
        +...other methods
    }
    
    Logger --> "2" logging.Logger: contains
    
    note for Logger "Custom logger with both\nconsole and file output"
```

Usage example:
```python
logger = Logger('train', std_out=True, save2file=True)
logger.info('Starting training')  # Console only
logger.info('Model saved', save_to_file=True)  # Both console and file
```

The logger automatically creates the `logs` directory if it doesn't exist and uses timestamp-based filenames by default.

Sources: [utils/logger.py:1-104]()

## Integration with Training Pipeline

The utility functions integrate with the training pipeline at various points:

```mermaid
flowchart TB
    subgraph "Training Pipeline"
        PreProcessing["Data Preprocessing"]
        ModelTraining["Model Training"]
        Evaluation["Model Evaluation"]
        ModelSaving["Model Saving"]
    end
    
    subgraph "Utility Functions"
        DropDatasetDuplicate["DropDatasetDuplicate"]
        TextProcessing["Text Processing"]
        MyTrainerCallback["MyTrainerCallback"]
        MetricFunctions["Evaluation Metrics"]
        ConfigUtils["Configuration Utilities"]
        LoggingSystem["Logger"]
        DiskUtils["Disk/File Utilities"]
    end
    
    PreProcessing --> DropDatasetDuplicate
    PreProcessing --> TextProcessing
    
    ModelTraining --> MyTrainerCallback
    ModelTraining --> LoggingSystem
    
    Evaluation --> MetricFunctions
    
    ModelSaving --> ConfigUtils
    ModelSaving --> DiskUtils
```

Sources: [utils/functions.py:1-378](), [utils/logger.py:1-104]()

## Summary

The utilities and helper functions provide essential support for the core components of the ChatLM-mini-Chinese system. These modular, reusable components handle common tasks such as:

- Memory management during training
- Data deduplication and cleaning
- Model configuration and conversion
- Performance evaluation
- Logging and file management

These utilities are designed to be efficient and work well on systems with limited resources, supporting the project's goal of making language model training and inference accessible on consumer hardware.