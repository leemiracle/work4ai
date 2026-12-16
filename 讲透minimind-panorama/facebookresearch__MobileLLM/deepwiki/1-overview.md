<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/MobileLLM · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



MobileLLM is a research project focused on optimizing sub-billion parameter language models for on-device use cases, introduced in the paper "MobileLLM: Optimizing Sub-billion Parameter Language Models for On-Device Use Cases" published in ICML 2024. This repository contains the training code and model configurations that allow creating efficient language models with significantly fewer parameters than typical large language models while maintaining high performance.

For detailed information about the architectural innovations, see [System Architecture](#2).

## Project Goals and Achievements

MobileLLM addresses the challenge of creating efficient language models for resource-constrained environments such as mobile devices. The project achieves remarkable improvements over previous state-of-the-art models:

- MobileLLM-125M achieves a 2.7% accuracy boost over preceding 125M SoTA models on zero-shot commonsense reasoning tasks
- MobileLLM-350M achieves a 4.3% accuracy boost over preceding 350M SoTA models
- The design philosophy scales effectively to larger models, with state-of-the-art results for MobileLLM-600M/1B/1.5B

Sources: [README.md:3-5]()

## Key Architectural Innovations

MobileLLM integrates four key architectural features to achieve its high efficiency:

1. **SwiGLU activation function**: An optimized activation function that improves model performance
2. **Deep and thin architectures**: A design philosophy prioritizing depth over width
3. **Embedding sharing**: Technique to reduce parameter count by sharing embeddings
4. **Grouped-query attention**: An optimized attention mechanism that reduces computational requirements

Together, these innovations enable MobileLLM to achieve superior performance with significantly fewer parameters.

Sources: [README.md:5-5]()

## System Architecture Overview

The following diagram illustrates the key components of the MobileLLM architecture:

```mermaid
graph TD
    subgraph "MobileLLM Architecture"
        direction TB
        TokenEmbed["Token Embeddings"]
        PosEncode["Rotary Position Encoding"]
        TransformerStack["Transformer Layer Stack"]
        LMHead["Language Model Head"]
        
        TokenEmbed --> PosEncode
        PosEncode --> TransformerStack
        TransformerStack --> LMHead
    end
    
    subgraph "Architectural Innovations"
        direction LR
        SwiGLU["SwiGLU Activation"]
        DeepThin["Deep & Thin Design"]
        EmbedShare["Embedding Sharing"]
        GQA["Grouped-Query Attention"]
        
        SwiGLU & DeepThin & EmbedShare & GQA --> TransformerStack
    end
    
    subgraph "Transformer Layer Structure"
        direction TB
        RMSNorm1["RMSNorm Pre-normalization"]
        Attention["Multi-Head Attention with GQA"]
        RMSNorm2["RMSNorm Pre-normalization"]
        FFN["Feed-Forward Network with SwiGLU"]
        
        RMSNorm1 --> Attention
        Attention --> RMSNorm2
        RMSNorm2 --> FFN
    end
```

Sources: [README.md:5-5]()

## Model Variants and Performance

MobileLLM is available in five size variants, each optimized for different resource constraints:

| Model Size | Parameters | Avg. Zero-Shot Performance | Training Time (32 A100 GPUs) |
|------------|------------|----------------------------|------------------------------|
| MobileLLM-125M | 125 million | 46.3% | ~3 days |
| MobileLLM-350M | 350 million | 51.3% | ~6 days |
| MobileLLM-600M | 600 million | 54.3% | ~8 days |
| MobileLLM-1B | 1 billion | 57.3% | ~12 days |
| MobileLLM-1.5B | 1.5 billion | 59.4% | ~18 days |

Each model variant demonstrates significant performance improvements over comparable models with similar parameter counts. The following diagram shows the relationship between model size, performance, and training resources:

```mermaid
graph TD
    subgraph "Model Size & Performance Scaling"
        direction TB
        M125M["MobileLLM-125M (46.3%)"]
        M350M["MobileLLM-350M (51.3%)"]
        M600M["MobileLLM-600M (54.3%)"]
        M1B["MobileLLM-1B (57.3%)"]
        M1_5B["MobileLLM-1.5B (59.4%)"]
        
        M125M --> M350M
        M350M --> M600M
        M600M --> M1B
        M1B --> M1_5B
    end
    
    subgraph "Training Resources Required"
        direction TB
        T125M["~3 days on 32 A100s"]
        T350M["~6 days on 32 A100s"]
        T600M["~8 days on 32 A100s"]
        T1B["~12 days on 32 A100s"]
        T1_5B["~18 days on 32 A100s"]
        
        M125M --- T125M
        M350M --- T350M
        M600M --- T600M
        M1B --- T1B
        M1_5B --- T1_5B
    end
```

Sources: [README.md:60-62](), [README.md:66-118]()

## Training and Evaluation Workflow

The MobileLLM system involves a complete pipeline from data preparation to evaluation:

```mermaid
flowchart LR
    A["Raw Text Data"] --> B["Tokenization"]
    B --> C["Create JSONL Files"]
    C --> D["Distribute Across Nodes"]
    
    subgraph "Training Process"
        E["pretrain.sh Script"] --> F["torchrun"]
        F --> G["Distributed Training"]
        G --> H["Model Checkpoints"]
    end
    
    D --> E
    
    subgraph "Evaluation Process"
        I["eval.sh Script"] --> J["eval.py"]
        J --> K["Zero-Shot Tasks Evaluation"]
        J --> L["Wiki Dataset Evaluation"]
        K & L --> M["Performance Metrics"]
    end
    
    H --> I
```

Sources: [README.md:31-52](), [README.md:54-56]()

### Training Process

The training process requires:

1. **Data Preprocessing**: 
   - Tokenizing text data and organizing into JSONL files
   - Distributing data across the total number of training nodes
   - Each JSONL file contains key-value pairs of tokenized data: `{"token_ids": [1,2,3,4,...]}`
   - The data preparation is compatible with the amber-data-prep method

2. **Training Execution**:
   - Using the `pretrain.sh` script which leverages torchrun for distributed training
   - Specifying the data path via `--train_data_local_path` parameter
   - Specifying the model configuration via `--input_model_filename` parameter
   - Learning rate scales linearly with the number of nodes or batch size

For more detailed information about the training process, see [Training Process](#3).

Sources: [README.md:31-52]()

### Evaluation Process

The evaluation system assesses model performance through:

1. **Wiki Dataset Evaluation**: Measures perplexity on wikitext-2
2. **Zero-Shot Tasks Evaluation**: Tests performance on common sense reasoning tasks:
   - ARC-Easy and ARC-Challenge
   - BoolQ
   - PIQA
   - SIQA
   - HellaSwag
   - OBQA
   - Winogrande

For detailed information about the evaluation methodology and results, see [Evaluation System](#4).

Sources: [README.md:54-56](), [README.md:66-118]()

## Repository Structure

The repository is organized with the following key components:

```mermaid
graph TD
    subgraph "Repository Structure"
        direction TB
        README["README.md"]
        Pretrain["pretrain.sh"]
        Eval["eval.sh/eval.py"]
        Configs["configs/"]
        Requirements["requirement.txt"]
    end
    
    subgraph "Model Configurations"
        direction TB
        C125M["configs/125M/"]
        C350M["configs/350M/"]
        C600M["configs/600M/"]
        C1B["configs/1B/"]
        C1_5B["configs/1.5B/"]
        
        Configs --> C125M & C350M & C600M & C1B & C1_5B
        
        subgraph "Configuration Files"
            direction TB
            ModelConfig["config.json"]
            TokenizerConfig["tokenizer_config.json"]
            TokenizerModel["tokenizer.model"]
            GenConfig["generation_config.json"]
            SpecialTokens["special_tokens_map.json"]
            
            C125M & C350M & C600M & C1B & C1_5B --> ModelConfig & TokenizerConfig & TokenizerModel & GenConfig & SpecialTokens
        end
    end
```

Sources: [README.md:51-51]()

For detailed information about the configuration system, see [Configuration System](#5).

## System Requirements

To run MobileLLM:
- Python 3.9, PyTorch >= 2.0
- Dependencies listed in requirement.txt
- For training: NVIDIA GPUs (development used A100 80G)

Sources: [README.md:27-29]()

## Model Availability

The MobileLLM models are publicly available on:
- [GitHub](https://drive.google.com/drive/folders/1ALTBk76FiQhcadcB5OxjGR-uhnUt9wYD?usp=sharing)
- [HuggingFace](https://huggingface.co/collections/facebook/mobilellm-6722be18cb86c20ebe113e95)

Sources: [README.md:12-12]()

---

