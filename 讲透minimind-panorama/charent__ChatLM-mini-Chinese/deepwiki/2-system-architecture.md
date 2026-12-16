<!-- source: DeepWiki mcp.deepwiki.com · repo charent/ChatLM-mini-Chinese · page 2 System Architecture · fetched 2026-11-26 -->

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

