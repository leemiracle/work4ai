<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/GLM · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [config_tasks/model_blocklm_10B.sh](config_tasks/model_blocklm_10B.sh)
- [config_tasks/model_blocklm_10B_chinese.sh](config_tasks/model_blocklm_10B_chinese.sh)
- [config_tasks/model_blocklm_2B.sh](config_tasks/model_blocklm_2B.sh)
- [config_tasks/model_blocklm_large_chinese.sh](config_tasks/model_blocklm_large_chinese.sh)
- [pretrain_glm.py](pretrain_glm.py)
- [requirements.txt](requirements.txt)
- [scripts/convert_glm_checkpoint_to_transformers.py](scripts/convert_glm_checkpoint_to_transformers.py)

</details>



GLM (General Language Model) is a versatile pre-trained language model system that uses autoregressive blank infilling as its core training objective. It can be fine-tuned for a wide range of natural language understanding and generation tasks. This document provides an overview of the GLM codebase, its architecture, and key components.

Unlike traditional language models that are typically specialized for either natural language understanding (like BERT) or generation (like GPT), GLM is designed as a general-purpose model that can excel at both types of tasks through its unified blank infilling approach.

For specific implementation details about the model architecture, see [Model Architecture](#2).

## What is GLM?

GLM is a pre-trained language model with the following key characteristics:

- Uses autoregressive blank infilling as its core training objective
- Supports bidirectional context understanding (like BERT) and autoregressive generation (like GPT)
- Enables multiple pre-training objectives: token-level, sentence-level, and document-level
- Available in multiple sizes (from 110M to 10B parameters) and languages (English and Chinese)

```mermaid
graph TD
    subgraph "GLM Capabilities"
        NLU["Natural Language Understanding Tasks"]
        NLG["Natural Language Generation Tasks"]
        LM["Language Modeling"]
    end
    
    subgraph "Pre-training Objectives"
        BI["Bidirectional Context<br>Understanding"]
        AR["Autoregressive<br>Text Generation"]
        BF["Blank Filling"]
    end
    
    GLM["GLM"] --> BI
    GLM --> AR
    GLM --> BF
    
    BI --> NLU
    AR --> NLG
    BF --> NLU
    BF --> NLG
    BF --> LM
```

Sources: [README.md:3-4], [README.md:6-10]

## System Architecture

The GLM system consists of several key components that work together to enable pre-training, fine-tuning, and inference:

```mermaid
graph TD
    subgraph "Core Model Components"
        MODEL["Model Definition<br>(block_lm.py)"] 
        LMH["Language Modeling Head"]
        MECH["Blank Filling Mechanisms"]
    end
    
    subgraph "Training & Fine-tuning"
        PT["Pre-training<br>(pretrain_glm.py)"]
        FT["Fine-tuning<br>(finetune_*.py)"]
        TOK["Tokenization"]
        DL["Data Loaders"]
    end
    
    subgraph "Inference & Deployment"
        GEN["Generation<br>(generate_block.sh)"]
        HF["Hugging Face Integration"]
    end
    
    MODEL --> PT
    MODEL --> FT
    MODEL --> GEN
    
    TOK --> PT
    TOK --> FT
    TOK --> GEN
    
    DL --> PT
    DL --> FT
    
    PT --> CKPT["Checkpoints"]
    FT --> CKPT
    CKPT --> GEN
    CKPT --> HF
```

Sources: [README.md:80-126], [pretrain_glm.py:16-19], [pretrain_glm.py:391-438]

## Block Language Modeling

The core innovation in GLM is its "Block Language Modeling" approach. In this method, spans of text are replaced with special mask tokens, and the model is trained to reconstruct these spans autoregressively.

```mermaid
graph LR
    subgraph "Block Language Modeling Example"
        Input["Input: The quick brown fox [MASK] lazy dog."]
        Process["Context Understanding + Autoregressive Generation"]
        Output["Output: The quick brown fox <|startofpiece|> jumps over the lazy dog."]
    end
    
    Input --> Process
    Process --> Output
    
    subgraph "Masking Types"
        M1["[MASK]: Short blank filling"]
        M2["[sMASK]: Sentence filling"]
        M3["[gMASK]: Left-to-right generation"]
    end
```

Sources: [README.md:185-186], [README.md:245-246], [pretrain_glm.py:112-141]

## Model Variants

GLM offers multiple pre-trained model variants with different parameter sizes and specialized for different languages:

| Name | Parameters | Language | Training Corpus | Objectives | 
|------|------------|----------|----------------|------------|
| GLM-Base | 110M | English | Wiki+Book | Token |
| GLM-Large | 335M | English | Wiki+Book | Token |
| GLM-Large-Chinese | 335M | Chinese | WuDaoCorpora | Token+Sentence+Document |
| GLM-Doc | 335M | English | Wiki+Book | Token+Document |
| GLM-2B | 2B | English | Pile | Token+Sentence+Document |
| GLM-10B | 10B | English | Pile | Token+Sentence+Document |
| GLM-10B-Chinese | 10B | Chinese | WuDaoCorpora | Token+Sentence+Document |

Sources: [README.md:22-33], [config_tasks/model_blocklm_10B.sh:1-10], [config_tasks/model_blocklm_10B_chinese.sh:1-10], [config_tasks/model_blocklm_2B.sh:1-10]

## System Capabilities

GLM supports a variety of downstream tasks through different fine-tuning approaches:

```mermaid
flowchart TD
    subgraph "GLM Model"
        MODEL["Pre-trained GLM"]
    end
    
    subgraph "Fine-tuning Approaches"
        CZ["Cloze-style Fine-tuning"]
        S2S["Sequence-to-Sequence Fine-tuning"]
        PT["P-Tuning"]
    end
    
    subgraph "Downstream Tasks"
        NLU["NLU Tasks<br>(SuperGLUE)"]
        SUM["Summarization<br>(CNN/DM, XSum)"]
        QA["Question Answering"]
        LM["Language Modeling<br>(LAMBADA, WikiText)"]
        BF["Text Infilling<br>(Yahoo)"]
    end
    
    MODEL --> CZ
    MODEL --> S2S
    MODEL --> PT
    
    CZ --> NLU
    CZ --> QA
    S2S --> SUM
    S2S --> QA
    PT --> NLU
    MODEL --> LM
    MODEL --> BF
```

Sources: [README.md:38-77], [README.md:265-335]

## Implementation Details

The GLM system is implemented with support for distributed training and inference:

1. **Model Parallelism**: Divides model parameters across multiple GPUs for training larger models
2. **Data Parallelism**: Processes different batches on different GPUs
3. **DeepSpeed Integration**: Optimizes training for large models with ZeRO optimization
4. **Mixed Precision Training**: Supports FP16 for faster training

```mermaid
graph TD
    subgraph "Distributed Training"
        DP["Data Parallelism<br>(mpu.py)"]
        MP["Model Parallelism<br>(mpu.py)"]
        DS["DeepSpeed<br>(ds_*.sh)"]
    end
    
    subgraph "Training Process"
        TP["Train Process<br>(train_utils.py)"]
        FP["Forward Pass"]
        BP["Backward Pass"]
        OPT["Optimizer Step"]
        EVAL["Evaluation<br>(evaluate function)"]
    end
    
    DP --> TP
    MP --> TP
    DS --> TP
    
    TP --> FP
    FP --> BP
    BP --> OPT
    OPT --> TP
    TP --> EVAL
```

Sources: [pretrain_glm.py:318-384], [pretrain_glm.py:387-438], [README.md:158-170]

## Deployment and Integration

The GLM models can be deployed and used in several ways:

1. **Hugging Face Integration**: Access GLM models through the Hugging Face Hub
2. **Docker Images**: Pre-built Docker images for easy setup
3. **Manual Installation**: Steps for manual installation of dependencies

To use the model for inference, you can use the provided scripts for tasks like text generation, classification, or sequence-to-sequence tasks.

Sources: [README.md:81-126], [README.md:128-144], [README.md:146-150]

## Requirements and Dependencies

The GLM system has the following key dependencies:

- PyTorch (1.7.0 recommended)
- NVIDIA Apex (for mixed precision training)
- DeepSpeed (for distributed training)
- Various Python libraries (listed in requirements.txt)

For detailed instructions on installation and setup, see the repository README.

Sources: [README.md:146-150], [requirements.txt:1-23]

## License

GLM is released under the MIT License, allowing for both academic and commercial use with proper attribution.

Sources: [LICENSE:1-22]

---

