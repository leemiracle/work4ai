<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/KnowLM · page 4 Training Pipeline · fetched 2026-11-19 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [pdf/Knowledge_Editing.pdf](pdf/Knowledge_Editing.pdf)
- [pretrain/README.md](pretrain/README.md)

</details>



This document provides an overview of the training pipeline in the KnowLM framework, including data preprocessing, model pre-training, and instruction fine-tuning. For specific details about pre-training methods, see [Pre-training](#4.1), and for fine-tuning methods, see [Fine-tuning with LoRA](#4.2).

## Overview

The KnowLM training pipeline consists of a comprehensive workflow for building knowledgeable large language models. The pipeline includes data preparation, pre-training, and fine-tuning stages that work together to create specialized models for different tasks.

```mermaid
flowchart TD
    subgraph "Training Pipeline Overview"
        Raw["Raw Data Sources"] --> Preprocess["Data Preprocessing"]
        Preprocess --> Tokenized["Tokenized Training Data"]
        Tokenized --> Pretrain["Pre-training Phase"]
        Pretrain --> BaseModel["Base Model (KnowLM-13B-Base)"]
        BaseModel --> Finetune["Fine-tuning with LoRA"]
        Finetune --> SpecializedModels["Specialized Models<br/>(ZhiXi, IE, OceanGPT, etc.)"]
    end
```

Sources: [README.md:63-77](), [pretrain/README.md:3-9]()

## Data Processing

KnowLM's data processing pipeline transforms raw textual data into tokenized, efficiently stored datasets ready for training. The framework supports processing different data types (Chinese, English, and code) and provides tools for handling large-scale datasets with minimal memory requirements.

```mermaid
flowchart TD
    subgraph "Data Processing Workflow"
        RawSources["Raw Data Sources"] --> Split["Text Segmentation"]
        Split --> Tokenize["Tokenization"]
        Tokenize --> Format["Binary File Storage (.bin, .idx)"]
        Format --> SamplingStrategy["Sampling Strategy<br/>(Proportional/Mixed)"]
        
        subgraph "Data Sources"
            Chinese["Chinese Corpora<br/>(Baidu Baike, Wudao, Wiki)"]
            English["English Corpora<br/>(LLaMA original, Wiki)"]
            Code["Code Repositories<br/>(GitHub, LeetCode)"]
        end
        
        Chinese --> RawSources
        English --> RawSources
        Code --> RawSources
    end
```

Sources: [pretrain/README.md:24-55]()

### Text Segmentation Strategy

KnowLM employs a greedy algorithm for splitting long documents into training examples that:

1. Maintains complete sentences in each example
2. Minimizes the number of segments
3. Maximizes the length of each segment (up to the maximum sequence length)

This approach preserves semantic coherence while optimizing for training efficiency.

### Memory-Efficient Storage

To handle large datasets, KnowLM uses a memory-mapped file approach:

| File Type | Description |
|-----------|-------------|
| `.bin`    | Binary storage of token IDs (2 bytes per token) |
| `.idx`    | Index file storing sample lengths and positions |
| `.dis`    | Sample count information |
| `.tmp`    | Metadata about BOS/EOS tokens |

This system allows processing datasets much larger than available RAM by only loading indices into memory and accessing token data from disk as needed.

Sources: [pretrain/README.md:45-54]()

## Pre-training Process

The pre-training stage enhances the model's language understanding capabilities across multiple languages and domains. KnowLM's pre-training process builds upon the LLaMA architecture with a focus on improving Chinese language capabilities and domain knowledge.

```mermaid
flowchart LR
    subgraph "Pre-training Process"
        direction LR
        Data["Preprocessed Data"] --> Trainer["HF Trainer + DeepSpeed"]
        Trainer --> ZeRO["ZeRO-3 Optimization"]
        ZeRO --> Training["Multi-Node Training<br/>(3 nodes × 8 GPUs)"]
        Training --> BaseModel["KnowLM-13B-Base"]
        
        subgraph "Training Configuration"
            Config["• Sequence Length: 1024<br/>• Batch Size: 20 per GPU<br/>• Gradient Accumulation: 3<br/>• Global Batch: 1440<br/>• Learning Rate: 1.5e-5<br/>• Scheduler: Cosine"]
        end
    end
```

Sources: [README_ZH.md:662-681]()

### Pre-training Data Composition

KnowLM's pre-training data includes:
- 5,500K Chinese samples from Baidu Baike, Wudao, and Chinese Wikipedia
- 1,500K English samples from LLaMA original corpus and updated Wikipedia
- 900K code samples from GitHub and LeetCode

### Training Configuration

The pre-training used the following configuration:

| Parameter | Value |
|-----------|-------|
| Model architecture | LLaMA 13B |
| Sequence length | 1024 tokens |
| Per-GPU batch size | 20 |
| Gradient accumulation | 3 |
| Global batch size | 1440 |
| Learning rate | 1.5e-5 |
| Warmup steps | 300 |
| Optimizer | AdamW (β₁=0.9, β₂=0.95, weight_decay=0.1) |
| Scheduler | Cosine |
| Hardware | 3 nodes × 8 V100 GPUs (32GB) |

Sources: [README_ZH.md:673-681](), [pretrain/README.md:137-161]()

## Fine-tuning with LoRA

After pre-training, KnowLM models undergo instruction fine-tuning using LoRA (Low-Rank Adaptation) to enable instruction following and specialized capabilities. This approach allows efficient fine-tuning while maintaining the model's general knowledge.

```mermaid
flowchart TD
    subgraph "LoRA Fine-tuning Process"
        BaseModel["KnowLM-13B-Base"] --> LoRAAdapter["LoRA Adapter<br/>(Low-rank weight matrices)"]
        InstructionData["Instruction Datasets"] --> FT["Instruction Fine-tuning"]
        LoRAAdapter --> FT
        FT --> Models["Specialized Models"]
        
        Models --> ZhiXi["KnowLM-13B-ZhiXi<br/>(General capabilities)"]
        Models --> IE["KnowLM-13B-IE<br/>(Information Extraction)"]
        Models --> OceanGPT["OceanGPT<br/>(Ocean knowledge)"]
        Models --> OneKE["OneKE<br/>(Knowledge Extraction)"]
    end
```

Sources: [README.md:29-39](), [README.md:684-707]()

### Instruction Datasets

KnowLM's fine-tuning uses several specialized instruction datasets:

| Dataset | Examples | Purpose |
|---------|----------|---------|
| KnowLM-CR | 202,333 | Chain-of-Thought & Reasoning (Chinese/English) |
| KnowLM-Tool | 38,241 | Tool Learning (English) |
| InstructIE | 364,076 | Information Extraction (Chinese/English) |
| IEPile | 2,000,000+ | Information Extraction from 33 existing IE datasets |

Some English datasets were translated to Chinese using GPT-4 to improve bilingual capabilities.

### Data Distribution by Type

The fine-tuning datasets were distributed as follows:

| Dataset Type | Count |
|--------------|-------|
| CoT (bilingual) | 202,333 |
| General instruction (bilingual) | 105,216 |
| Code (bilingual) | 44,688 |
| English information extraction | 537,429 |
| Chinese information extraction | 486,768 |

Sources: [README_ZH.md:692-701]()

## Distributed Training Capabilities

KnowLM supports both single-machine multi-GPU and multi-machine multi-GPU training configurations, enabling efficient scaling of the training process.

```mermaid
flowchart TD
    subgraph "Distributed Training Architecture"
        Start["Training Script"] --> DS["DeepSpeed<br/>Distributed Framework"]
        DS --> Config["ZeRO-3 Configuration"]
        Config --> Deploy["Deployment Options"]
        
        Deploy --> Single["Single-Machine<br/>Multi-GPU"]
        Deploy --> Multi["Multi-Machine<br/>Multi-GPU"]
        
        Multi --> Host["Host Configuration<br/>(host.txt)"]
        Multi --> DataSampling["Proportional<br/>Data Sampling"]
        
        Single --> GradientAccum["Gradient<br/>Accumulation"]
    end
```

Sources: [pretrain/README.md:131-193]()

### Training Script Configuration

For multi-node training, KnowLM uses DeepSpeed with a host configuration file specifying the IP addresses and GPU slots for each node:

```
127.0.0.1 slots=8
127.0.0.2 slots=8
127.0.0.3 slots=8
```

The training script supports various options for data sampling, gradient accumulation, and checkpoint management to optimize training across distributed environments.

### Data Sampling Strategies

KnowLM supports two primary sampling strategies:

1. **Mixed Sampling**: Random sampling from all data sources
2. **Proportional Sampling**: Controlled sampling from different data sources based on specified ratios

For proportional sampling, the framework allows specifying the exact number of samples from each dataset type per global batch, ensuring balanced training across diverse data sources.

Sources: [pretrain/README.md:209-272]()

## Checkpoint Management

KnowLM provides tools for managing training checkpoints, especially in distributed environments:

1. **Checkpoint Saving**: Configurable checkpoint frequency and retention
2. **Training Resumption**: Tools to identify trained data and resume from interruptions
3. **Data Skipping**: Utilities to skip already processed data when resuming training

These capabilities are particularly important for long-running pre-training jobs that may need to be interrupted and resumed.

Sources: [pretrain/README.md:274-316]()

## Conclusion

The KnowLM training pipeline provides a comprehensive framework for building knowledgeable language models through efficient data processing, pre-training, and specialized fine-tuning. The pipeline's modular design supports customization for different languages and domains, while its distributed training capabilities enable scaling to large models and datasets.

---

