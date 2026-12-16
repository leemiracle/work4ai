<!-- source: DeepWiki mcp.deepwiki.com · repo jzhang38/TinyLlama · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [requirements.txt](requirements.txt)

</details>



This document provides a technical overview of the TinyLlama project - a 1.1 billion parameter language model pretrained on 3 trillion tokens. It covers the model architecture, training methodology, available checkpoints, and potential applications. For setting up the environment, see [Installation and Dependencies](#1.1). For specific model checkpoints, refer to [Available Models](#1.2).

## Project Scope and Goals

TinyLlama aims to demonstrate that a compact 1.1B parameter model can achieve impressive capabilities when trained on a sufficiently large dataset (3 trillion tokens). The project showcases how proper optimization allows this extensive training to be completed in approximately 90 days using 16 A100-40G GPUs. TinyLlama adopts the same architecture and tokenizer as Llama 2, ensuring compatibility with the broader Llama ecosystem while maintaining a significantly smaller footprint.

```mermaid
graph TD
    subgraph "System Components"
        Model["TinyLlama Model"]
        Training["Training Pipeline"]
        Evaluation["Evaluation System"]
        Applications["Usage & Applications"]
    end
    
    subgraph "Model Architecture"
        Arch["Llama-compatible Architecture"]
        Params["1.1B Parameters"]
        Vocab["Llama 2 Tokenizer"]
    end
    
    subgraph "Training Data"
        SlimPajama["SlimPajama Dataset"]
        Starcoder["Starcoderdata"]
        Ratio["7:3 NL:Code Ratio"]
    end
    
    SlimPajama --> Training
    Starcoder --> Training
    Arch --> Model
    Params --> Model
    Vocab --> Model
    Training --> Model
    Model --> Evaluation
    Model --> Applications
```

Sources: [README.md:9-15]()

## Model Architecture

TinyLlama implements a scaled-down version of the Llama architecture with the following specifications:

- **Parameters**: 1.1 billion
- **Transformer Layers**: 22
- **Attention Mechanism**: Grouped Query Attention
- **Attention Heads**: 32 (organized into 4 query groups)
- **Embedding Size**: 2048
- **Intermediate Size (SwiGLU)**: 5632
- **Sequence Length**: 2048
- **Tokenizer**: Identical to Llama 2

```mermaid
graph TD
    subgraph "TinyLlama Model Architecture"
        Embed["Token Embeddings (wte)"]
        Layers["22 Transformer Layers"]
        LN["Final LayerNorm (ln_f)"]
        LMHead["Language Model Head (lm_head)"]
        
        subgraph "Attention Mechanism"
            GQA["Grouped Query Attention"]
            Heads["32 Attention Heads"]
            QG["4 Query Groups"]
        end
        
        subgraph "Dimensions"
            ES["Embedding Size: 2048"]
            IS["Intermediate Size: 5632"]
            HS["Head Size: 64"]
        end
    end
    
    Embed --> Layers
    Layers --> LN
    LN --> LMHead
    
    Attention --> Layers
    Dimensions --> Layers
    GQA --> Attention
    Heads --> Attention
    QG --> Attention
    ES --> Dimensions
    IS --> Dimensions
    HS --> Dimensions
```

Sources: [README.md:69-74]()

## Training Methodology

TinyLlama's training process involves several key components:

- **Data Sources**: SlimPajama (excluding GitHub subset) and Starcoderdata
- **Data Ratio**: 7:3 natural language to code
- **Batch Size**: 2 million tokens (2048 sequence length × 1024 batch size)
- **Learning Rate**: 4e-4 with cosine schedule and 2000 warmup steps
- **Total Training**: 3 trillion tokens (approximately 3 epochs over the ~950B token dataset)
- **Hardware**: 16 A100-40G GPUs

The training pipeline incorporates numerous optimizations to achieve high throughput (24k tokens/second/GPU):

```mermaid
flowchart TD
    subgraph "Data Processing"
        SP["SlimPajama Dataset"] --> PrepSP["prepare_slimpajama.py"]
        SC["Starcoderdata"] --> PrepSC["prepare_starcoder.py"]
        PrepSP --> TD["Tokenized Data"]
        PrepSC --> TD
    end
    
    subgraph "Pretraining System"
        TD --> PT["pretrain/tinyllama.py"]
        PT --> |"FSDP"| Dist["Distributed Training"]
        Dist --> Opt["Optimizations"]
        Opt --> |"Flash Attention 2"| FA
        Opt --> |"Fused LayerNorm"| FLN
        Opt --> |"Fused SwiGLU"| FS
        Opt --> |"Fused Rotary PE"| FRPE
        FA & FLN & FS & FRPE --> Ckpt["Checkpoints"]
    end
    
    subgraph "Fine-tuning"
        Ckpt --> SFT["sft/finetune.py"]
        OASST["OpenAssistant Dataset"] --> SFT
        SFT --> ChatModel["TinyLlama-Chat Models"]
    end
```

Sources: [README.md:66-88](), [README.md:91-100](), [README.md:127-128]()

## Available Models and Checkpoints

The TinyLlama project provides both base models (at different training milestones) and fine-tuned chat models:

| Type | Model Name | Tokens | Training Step | Commonsense Avg |
|------|------------|--------|--------------|-----------------|
| Base | intermediate-step-50k-105b | 105B | 50k | 46.11 |
| Base | intermediate-step-240k-503b | 503B | 240K | 48.28 |
| Base | intermediate-step-480k-1T | 1T | 480k | 50.22 |
| Base | intermediate-step-715k-1.5T | 1.5T | 715k | 51.28 |
| Base | intermediate-step-955k-2T | 2T | 955k | 51.64 |
| Base | intermediate-step-1195k-2.5T | 2.5T | 1195k | 53.86 |
| Base | intermediate-step-1431k-3T | 3T | 1431k | 52.99 |
| Chat | Chat-v0.1 | 503B base | 240K | 49.57 |
| Chat | Chat-v0.3 | 1T base | 480K | 51.36 |
| Chat | Chat-v0.4 | 1.5T base | 715K | 52.30 |

```mermaid
graph TD
    subgraph "Model Progression"
        B1["Base: 105B tokens"]
        B2["Base: 503B tokens"]
        B3["Base: 1T tokens"]
        B4["Base: 1.5T tokens"]
        B5["Base: 2T tokens"]
        B6["Base: 2.5T tokens"]
        B7["Base: 3T tokens (Final)"]
        
        C1["Chat-V0.1"]
        C2["Chat-V0.3"]
        C3["Chat-V0.4"]
    end
    
    B1 --> B2 --> B3 --> B4 --> B5 --> B6 --> B7
    B2 --> C1
    B3 --> C2
    B4 --> C3
    
    subgraph "Evaluation"
        Eval["EVAL.md Benchmarks"]
    end
    
    B1 & B2 & B3 & B4 & B5 & B6 & B7 & C1 & C2 & C3 --> Eval
```

Sources: [README.md:31-52]()

## Performance Benchmarks

TinyLlama achieves impressive efficiency in both training and inference:

| Metric | Value | Details |
|--------|-------|---------|
| Training Throughput | 24k tokens/sec/GPU | A100-40G GPU |
| Model Flops Utilization | 56% | Without activation checkpointing |
| A100 GPU Hours (300B tokens) | 3,456 | vs. 4,830 for Pythia-1.0B |
| Inference (llama.cpp) | 71.8 tokens/sec | Mac M2, 4-bit inference, batch size 1 |
| Inference (vLLM) | 7,094.5 tokens/sec | A40 GPU, batch size 100 |

These metrics demonstrate that TinyLlama delivers exceptional performance across different hardware configurations, making it feasible to train or use on consumer-grade hardware like RTX 3090/4090 GPUs with smaller batch sizes.

Sources: [README.md:102-120]()

## Applications and Use Cases

TinyLlama's compact yet capable design enables several key applications:

1. **Speculative Decoding Assistant**: Helps accelerate larger models by predicting initial tokens
2. **Edge Computing**: The 4-bit quantized model weighs only 637MB, enabling deployment on devices with restricted memory
3. **Real-time Applications**: Suitable for applications requiring low-latency responses, such as video game dialogue
4. **Reference Implementation**: Serves as a practical reference for enthusiasts interested in pretraining language models under 5B parameters

```mermaid
graph TD
    subgraph "TinyLlama Models"
        Base["Base Models"]
        Chat["Chat Models"]
    end
    
    subgraph "Inference Methods"
        HF["HuggingFace Transformers"]
        VLLM["vLLM"]
        LlamaCPP["llama.cpp"]
        SpecDec["speculative_decoding/"]
    end
    
    subgraph "Applications"
        GradioUI["Gradio Chat Interface"]
        EdgeDev["Edge Devices"]
        SpecAsst["Speculative Assistance"]
        Games["Real-time Applications"]
    end
    
    Base --> HF & VLLM & LlamaCPP & SpecDec
    Chat --> HF & VLLM & LlamaCPP
    
    HF --> GradioUI
    LlamaCPP --> EdgeDev
    SpecDec --> SpecAsst
    HF & VLLM & LlamaCPP --> Games
```

Sources: [README.md:58-64](), [README.md:19-20](), [README.md:114-120]()

The TinyLlama project demonstrates that even relatively small language models can achieve meaningful capabilities when trained on sufficient data with appropriate optimizations. This makes advanced language model technology more accessible to researchers and developers with limited computational resources.

Sources: [README.md:9-15](), [README.md:58-64](), [README.md:177-188]()

---

