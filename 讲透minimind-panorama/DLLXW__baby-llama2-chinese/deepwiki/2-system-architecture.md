<!-- source: DeepWiki mcp.deepwiki.com · repo DLLXW/baby-llama2-chinese · page 2 System Architecture · fetched 2026-11-26 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pretrain.py](pretrain.py)
- [sft.py](sft.py)

</details>



This document provides a technical overview of the Baby-Llama2-Chinese system architecture, explaining the major components and their interactions. The architecture outlines how data flows through the system, from raw corpus collection to model training and evaluation. For detailed usage instructions, see [Usage Guide](#6).

## High-Level Architecture Overview

The Baby-Llama2-Chinese system follows a typical language model development pipeline, but optimized for creating small-parameter Chinese language models based on the Llama2 architecture.

```mermaid
flowchart TD
    subgraph "Data Processing System"
        A["Raw Data Collection"] --> B["Data Cleaning (clear.py)"]
        B --> C["Pre-train Data Processing (data_process.py)"]
        B --> D["SFT Data Processing (sft_data_process.py)"]
        C --> E["Pre-train Data (.bin format)"]
        D --> F["SFT Data (.csv format)"]
    end

    subgraph "Training System"
        E --> G["Pre-training Loop (pretrain.py)"]
        G --> H["Pre-trained Model"]
        H --> I["SFT Loop (sft.py)"]
        F --> I
        I --> J["Fine-tuned Model"]
    end

    subgraph "Evaluation System"
        H --> K["Pre-train Evaluation (eval_pretrain.py)"]
        J --> L["SFT Evaluation (eval.py)"]
    end

    subgraph "Core Components"
        M["Transformer Model (model.py)"]
        N["ChatGLM Tokenizer"]
        O["Dataset Loaders (dataset.py, dataset_sft.py)"]
    end

    M <--> G
    M <--> I
    N <--> C
    N <--> D
    N <--> G
    N <--> I
    O <--> G
    O <--> I
```

Sources: [README.md:1-280](), [pretrain.py:1-40](), [sft.py:1-40]()

The system is divided into three main subsystems:
1. **Data Processing System**: Handles cleaning, preprocessing, and formatting data for both pre-training and supervised fine-tuning
2. **Training System**: Manages the model pre-training and fine-tuning processes
3. **Evaluation System**: Provides tools to evaluate model performance at different stages

At the core of the system are the Transformer model implementation, the ChatGLM tokenizer, and specialized dataset loaders for different training regimes.

## Data Flow Architecture

The following diagram details the data flow through the system:

```mermaid
flowchart LR
    subgraph "Input Data Sources"
        A1["Chinese Wikipedia"]
        A2["Baidu Baike"]
        A3["C4_zh"]
        A4["WuDaoCorpora"]
        A5["Medical Datasets"]
        B1["Alpaca-zh"]
        B2["Bell Dataset"]
        B3["Medical SFT Data"]
    end

    subgraph "Data Cleaning"
        C["clear.py - Data Filtering & Deduplication"]
    end

    subgraph "Pre-Training Data Pipeline"
        D["data_process.py"]
        E["ChatGLM Tokenization"]
        F["Binary Format Conversion"]
        G["pretrain_data.bin"]
    end

    subgraph "SFT Data Pipeline"
        H["sft_data_process.py"]
        I["Prompt-Response Formatting"]
        J["CSV Format Conversion"]
        K["sft_data.csv"]
    end

    subgraph "Training & Validation Data"
        L["PretrainDataset Class"]
        M["SFTDataset Class"]
    end

    A1 & A2 & A3 & A4 & A5 --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> L

    B1 & B2 & B3 --> H
    H --> I
    I --> J
    J --> K
    K --> M
```

Sources: [README.md:45-167](), [pretrain.py:273-300](), [sft.py:256-281]()

The data flow architecture illustrates how different data sources are processed through separate pipelines:

1. **Pre-training data**: Corpus data from sources like Wikipedia, Baidu Baike, and WuDaoCorpora are cleaned, tokenized, and converted to binary format for efficient training.

2. **SFT data**: Instruction-response pairs from sources like Alpaca-zh and Bell Dataset are formatted into prompt-response pairs and saved as CSV for fine-tuning.

Both pipelines feed into their respective dataset classes which handle batch preparation during training.

## Model Architecture

The Baby-Llama2-Chinese system uses a transformer-based architecture similar to Llama2 but scaled down to create smaller parameter models:

```mermaid
flowchart TD
    subgraph "Transformer Model Architecture"
        A["Transformer (model.py)"]
        B["Embedding Layer (nn.Embedding)"]
        C["Transformer Blocks"]
        D["Output Layer (nn.Linear)"]
        
        A --> B
        B --> C
        C --> D
        
        subgraph "Transformer Block Components"
            E["RMSNorm (Pre-normalization)"]
            F["Self-Attention"]
            G["Feed-Forward Network"]
            H["Residual Connections"]
            
            F --> |"Attention Components"| F1["Query/Key/Value Projections"]
            F --> |"Attention Components"| F2["Rotary Position Embeddings"]
            F --> |"Attention Components"| F3["Multi-Head Attention Mechanism"]
            
            G --> |"FFN Components"| G1["Linear Layer 1"]
            G --> |"FFN Components"| G2["SiLU Activation"]
            G --> |"FFN Components"| G3["Linear Layer 2"]
        end
        
        C --> E
        E --> F
        F --> H
        H --> E
        E --> G
        G --> H
    end
```

Sources: [README.md:180-201](), [pretrain.py:130-170](), [sft.py:122-162]()

The model architecture implements key features of Llama2:
1. **RMSNorm**: Used for pre-normalization instead of LayerNorm
2. **Rotary Position Embeddings**: For better handling of positional information
3. **Multi-head attention**: With configurable number of heads
4. **Feed-Forward Network**: Using SiLU activation function

The system supports different model configurations:
- Small models: 92M parameters (dim=512, layers=8, heads=8)
- Medium models: 218M parameters (dim=1024, layers=12, heads=8)

## Training System Architecture

The training system is designed to support both pre-training and supervised fine-tuning with efficient resource utilization:

```mermaid
flowchart TD
    subgraph "Pre-training System (pretrain.py)"
        A["Data Loading (PretrainDataset)"]
        B["Model Initialization"]
        C["Distributed Training Setup (DDP)"]
        D["Training Loop"]
        E["Checkpointing"]
        
        A --> D
        B --> D
        C --> D
        D --> E
        
        subgraph "Training Loop Components"
            D1["Learning Rate Scheduling"]
            D2["Forward Pass"]
            D3["Loss Calculation"]
            D4["Gradient Scaling (fp16)"]
            D5["Gradient Clipping"]
            D6["Optimizer Step"]
            
            D --> D1
            D1 --> D2
            D2 --> D3
            D3 --> D4
            D4 --> D5
            D5 --> D6
        end
    end
    
    subgraph "SFT System (sft.py)"
        F["Data Loading (SFTDataset)"]
        G["Pre-trained Model Loading"]
        H["SFT Training Loop"]
        I["Model Saving"]
        
        F --> H
        G --> H
        H --> I
        
        subgraph "SFT Loop Components"
            H1["Loss Masking"]
            H2["Forward Pass"]
            H3["Cross-Entropy Loss"]
            H4["Gradient Calculation"]
            H5["Model Update"]
            
            H --> H1
            H1 --> H2
            H2 --> H3
            H3 --> H4
            H4 --> H5
        end
    end
```

Sources: [pretrain.py:49-105](), [pretrain.py:302-333](), [sft.py:49-98](), [sft.py:292-325]()

Key aspects of the training system:

1. **Pre-training**:
   - Uses binary format data for efficient loading
   - Supports distributed training across multiple GPUs
   - Implements learning rate scheduling with warmup and decay
   - Provides gradient accumulation for effective batch size scaling
   - Uses mixed precision training with fp16 for memory efficiency

2. **Supervised Fine-Tuning (SFT)**:
   - Loads pre-trained models as starting points
   - Implements loss masking to only train on response portions
   - Uses a lower learning rate appropriate for fine-tuning
   - Processes instruction-response pairs from CSV format

## Distributed Training Architecture

The system supports distributed training using PyTorch's DistributedDataParallel (DDP) for multi-GPU training:

```mermaid
flowchart TD
    subgraph "Distributed Training System"
        A["Process Group Initialization"]
        B["Model Placement on GPUs"]
        C["Data Parallelism (DDP Wrapper)"]
        D["Gradient Synchronization"]
        E["Parameter Updates"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        
        subgraph "Process Configuration"
            A1["NCCL Backend (Linux)"]
            A2["GLOO Backend (Windows)"]
            A3["World Size & Rank Setup"]
            
            A --> A1
            A --> A2
            A --> A3
        end
        
        subgraph "Data Handling"
            C1["DistributedSampler"]
            C2["Per-GPU Batch Processing"]
            C3["Gradient Aggregation"]
            
            C --> C1
            C --> C2
            C2 --> C3
        end
    end
```

Sources: [pretrain.py:224-254](), [pretrain.py:307-321](), [sft.py:216-234](), [sft.py:307-313]()

The distributed training architecture:
1. Automatically detects the environment and sets up the appropriate backend (NCCL for Linux, GLOO for Windows)
2. Assigns each GPU a rank and distributes model replicas
3. Uses a distributed sampler to ensure each GPU processes different data
4. Synchronizes gradients across devices
5. Updates model parameters consistently across all devices

This approach allows the system to scale training across multiple GPUs, significantly reducing training time for larger models and datasets.

## Optimization and Performance Features

The system incorporates several optimization techniques to improve training efficiency:

```mermaid
flowchart LR
    subgraph "Training Optimizations"
        A["Mixed Precision Training"]
        B["Learning Rate Scheduling"]
        C["Gradient Accumulation"]
        D["Gradient Clipping"]
        E["PyTorch JIT Compilation"]
        F["Checkpointing"]
    end
    
    subgraph "Memory Optimizations"
        G["FP16 Data Type"]
        H["Efficient Tokenizer"]
        I["Binary Data Format"]
        J["Memory Mapping"]
    end
    
    subgraph "Performance Features"
        K["TF32 Matmul Acceleration"]
        L["CUDA Autocast"]
        M["Automated Scaler for FP16"]
        N["Multi-worker Data Loading"]
    end
    
    A --- G
    B --- K
    C --- L
    D --- M
    I --- J
    E --- N
```

Sources: [pretrain.py:180-210](), [pretrain.py:255-268](), [sft.py:180-205](), [sft.py:242-252]()

Key optimization features:
1. **Mixed precision training**: Uses float16 to reduce memory usage and improve throughput
2. **Learning rate scheduling**: Implements warmup and cosine decay for better convergence
3. **Gradient accumulation**: Allows training with effectively larger batch sizes
4. **Memory mapping**: Supports efficient loading of large datasets
5. **TF32 acceleration**: Enables faster matrix multiplications on CUDA devices
6. **JIT compilation**: Optional PyTorch 2.0 compilation for faster model execution

These optimizations enable the training of models on consumer-grade hardware (like 4×3090 GPUs) with datasets containing hundreds of billions of tokens.

## System Integration

The following diagram shows how the components integrate together in the full pipeline:

```mermaid
flowchart TB
    subgraph "Data Processing Layer"
        A["Data Cleaning (clear.py)"]
        B["Pre-training Processing (data_process.py)"]
        C["SFT Processing (sft_data_process.py)"]
        D["Binary Data (pretrain_data.bin)"]
        E["CSV Data (sft_data.csv)"]
    end
    
    subgraph "Model Layer"
        F["Transformer Model (model.py)"]
        G["ChatGLM Tokenizer"]
        H["Dataset Implementations"]
        I["PretrainDataset"]
        J["SFTDataset"]
    end
    
    subgraph "Training Layer"
        K["Pre-training System (pretrain.py)"]
        L["SFT System (sft.py)"]
        M["Optimization Components"]
        N["Distributed Training"]
    end
    
    subgraph "Evaluation Layer"
        O["Pre-train Evaluation (eval_pretrain.py)"]
        P["SFT Evaluation (eval.py)"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> E
    D --> I
    E --> J
    I --> K
    J --> L
    G --> B
    G --> C
    G --> K
    G --> L
    F --> K
    F --> L
    F --> O
    F --> P
    H --> I
    H --> J
    K --> N
    L --> N
    K --> M
    L --> M
    K --> O
    L --> P
```

Sources: [README.md:17-39](), [pretrain.py:1-40](), [sft.py:1-40]()

The integration diagram shows:
1. How data flows from processing to training
2. The shared components across pre-training and fine-tuning
3. How the model connects to both training and evaluation
4. The role of the tokenizer throughout the pipeline

This architecture allows for flexibility in training different model sizes and configurations while maintaining a consistent workflow.

## Configuration System

The following table summarizes the main configuration parameters used across the system:

| Configuration Type | Pre-training Parameters | SFT Parameters | Description |
|--------------------|-------------------------|----------------|-------------|
| Model Architecture | max_seq_len=512/1024<br>dim=512/1024<br>n_layers=8/12<br>n_heads=8 | Same as pre-training | Defines model size and capabilities |
| Training | learning_rate=3e-4<br>batch_size=32<br>weight_decay=1e-1<br>grad_clip=1.0 | learning_rate=2e-5<br>batch_size=32<br>weight_decay=1e-4<br>grad_clip=1.0 | Controls training process |
| Optimization | warmup_iters=1000<br>lr_decay_iters=80000<br>min_lr=1e-5 | warmup_iters=1000<br>lr_decay_iters=50000<br>min_lr=1e-6 | Learning rate scheduling |
| System | dtype='float16'<br>gradient_accumulation_steps=1 | Same as pre-training | Memory and performance settings |

Sources: [pretrain.py:173-200](), [sft.py:165-200]()

These configuration parameters provide flexibility to adapt the system to different hardware constraints and training objectives. The repository includes several pre-defined configurations for models ranging from 92M to 218M parameters, trained on datasets from 82.78B to 634B tokens.

## Conclusion

The Baby-Llama2-Chinese system architecture provides a comprehensive pipeline for creating small-parameter Chinese language models. Its modular design allows for flexibility in data processing, model configuration, and training approaches. The system leverages modern optimization techniques to enable efficient training on consumer-grade hardware while maintaining compatibility with the core architectural innovations of the Llama2 model family.

For more detailed information on specific components, please refer to:
- [Data Processing](#3) for details on data preparation
- [Model Training](#4) for in-depth training procedures
- [Transformer Model Architecture](#2.2) for model-specific details

---

