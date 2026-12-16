<!-- source: DeepWiki mcp.deepwiki.com · repo Stability-AI/StableLM · page 1 StableLM Overview · fetched 2026-11-19 -->

# StableLM Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the StableLM repository, which contains a collection of open-source language models developed by Stability AI. It covers the various model variants, their architectures, training methodologies, and basic usage patterns. For detailed information about specific implementations, see [Model Architecture](#2), [Training Process](#3), or [Usage Guide](#5).

Sources: [README.md:1-6]()

## Model Family Overview

StableLM consists of several model variants that differ in parameter count, training methodology, and intended use cases. All models are decoder-only transformers based on similar architectural principles but with varying scales and optimizations.

```mermaid
graph TD
    subgraph "StableLM_Family"
        SLM["StableLM"]
        SLM3B4E1T["StableLM-3B-4E1T"]
        SLMAlphaV2["StableLM-Alpha-v2"]
        SLMAlpha["StableLM-Alpha"]
        StableVicuna["StableVicuna-13B"]
        
        SLM --> SLM3B4E1T
        SLM --> SLMAlphaV2
        SLM --> SLMAlpha
        SLM --> StableVicuna
        
        SLMAlphaV2 --> SLMAlphaV2_3B["StableLM-Base-Alpha-3B-v2"]
        SLMAlphaV2 --> SLMAlphaV2_7B["StableLM-Base-Alpha-7B-v2"]
        
        SLMAlpha --> SLMAlpha_3B["StableLM-Base-Alpha-3B"]
        SLMAlpha --> SLMAlpha_7B["StableLM-Base-Alpha-7B"]
        
        SLMAlpha_3B --> SLMTunedAlpha_3B["StableLM-Tuned-Alpha-3B"]
        SLMAlpha_7B --> SLMTunedAlpha_7B["StableLM-Tuned-Alpha-7B"]
    end
```

Sources: [README.md:28-29](), [README.md:95-100](), [README.md:140-149](), [README.md:151-160]()

### Key Model Variants

#### StableLM-3B-4E1T

The StableLM-3B-4E1T model is a 3 billion parameter language model trained on 1 trillion tokens for 4 epochs. This model implements the multi-epoch training regime to study the impact of repeated tokens on model performance.

Key specifications:
- 2.8 billion parameters
- 32 transformer layers
- 2560 hidden dimension
- 32 attention heads
- 4096 sequence length
- Rotary Position Embeddings (RoPE) applied to 25% of head dimensions
- Uses LayerNorm with learned bias terms
- GPT-NeoX tokenizer

Sources: [README.md:30-47]()

#### StableLM-Alpha v2

StableLM-Alpha v2 models improve upon the original Alpha models with architectural enhancements and better data quality. Available in both 3B and 7B parameter sizes.

Key improvements:
- SwiGLU activation function
- Higher-quality data sources
- Multi-stage context length extension (2048 → 4096)
- Improved parameter efficiency

Sources: [README.md:94-114]()

#### StableLM-Alpha

The original StableLM models trained on 1.5 trillion tokens, available in both base versions (pre-trained) and tuned versions (fine-tuned for conversational use).

Key specifications:
- Available in 3B and 7B parameter sizes
- 4096 context length
- Fine-tuned versions use a mix of conversational datasets

Sources: [README.md:139-149]()

#### StableVicuna

StableVicuna is an RLHF (Reinforcement Learning from Human Feedback) fine-tuned version of Vicuna-13B, which itself is derived from LLaMA-13B. Released as delta weights due to licensing restrictions of the original LLaMA model.

Sources: [README.md:151-160]()

## Architecture Overview

StableLM models follow a decoder-only transformer architecture with variations in specific implementation details based on the model version.

```mermaid
graph TD
    subgraph "StableLM_Architecture"
        Input["Input Token Embeddings"]
        PE["Rotary Positional Embeddings"]
        
        subgraph "Transformer_Layers"
            direction TB
            LN1["LayerNorm"]
            Attn["Self-Attention"]
            LN2["LayerNorm"]
            FFN["Feed-Forward Network"]
        end
        
        Output["Output Layer"]
        
        Input --> LN1
        PE --> Attn
        LN1 --> Attn
        Attn --> LN2
        LN2 --> FFN
        FFN --> Output
    end
```

Sources: [README.md:40-50](), [README.md:95-96]()

The architecture varies slightly between model variants:
- StableLM-3B-4E1T uses LayerNorm with learned bias terms
- StableLM-Alpha v2 incorporates SwiGLU activation in the feed-forward network
- All models utilize Rotary Position Embeddings (RoPE) applied to a portion of head dimensions

## Training Methodology

StableLM models are trained using a multi-stage approach with variations in data sources and training regimes across different model variants.

```mermaid
flowchart TD
    subgraph "Training_Pipeline"
        direction TB
        Data["Data Sources"]
        Preprocessing["Data Preprocessing"]
        Pretraining["Pre-training Stage"]
        ContextExt["Context Length Extension"]
        FineTuning["Fine-tuning Stage"]
        
        Data --> Preprocessing
        Preprocessing --> Pretraining
        Pretraining --> ContextExt
        ContextExt --> FineTuning
    end
    
    subgraph "Data_Sources"
        RefinedWeb["Falcon RefinedWeb"]
        RedPajama["RedPajama-Data"]
        ThePile["The Pile"]
        StarCoder["StarCoder"]
    end
    
    subgraph "Fine-tuning_Data"
        Alpaca["Stanford Alpaca"]
        GPT4all["gpt4all"]
        ShareGPT["ShareGPT52K"]
        Dolly["Dolly"]
        HH["Anthropic HH"]
    end
    
    Data_Sources --> Data
    Fine-tuning_Data --> FineTuning
```

Sources: [README.md:52-56](), [README.md:102-114](), [README.md:143-143]()

### Training Data

The models are trained on a mixture of public datasets:
- Falcon RefinedWeb extract
- RedPajama-Data
- The Pile (with specific subsets excluded)
- StarCoder (for code capabilities)

Fine-tuned conversational models additionally use:
- Stanford Alpaca
- gpt4all
- ShareGPT52K
- Dolly
- Anthropic HH datasets

Sources: [README.md:52-56](), [README.md:109-114](), [README.md:143-143]()

### Training Configurations

Training configurations are specified in YAML files in the repository. For example, the StableLM-3B-4E1T configuration can be found in `stablelm-3b-4e1t.yml`.

The StableLM-Alpha v2 models use a multi-stage approach for context length extension:
1. Initial training with 2048 context length
2. Extended training with 4096 context length

Sources: [README.md:59-60](), [README.md:104-106]()

## Model Performance

StableLM models are evaluated on a variety of benchmark tasks using the `lm-evaluation-harness` framework. Evaluation results are stored in the repository under the `evals` directory.

Key benchmark tasks include:
- ARC Challenge/Easy (commonsense reasoning)
- BoolQ (question answering)
- HellaSwag (situational commonsense reasoning)
- LAMBADA (language modeling)
- OpenBookQA (knowledge-based QA)
- PIQA (physical commonsense reasoning)
- SciQ (science question answering)
- Winogrande (commonsense reasoning)
- TruthfulQA (truthfulness evaluation)
- SIQA (social interaction reasoning)

Sources: [README.md:62-89](), [README.md:118-138]()

## Usage Guide

StableLM models are hosted on the Hugging Face hub and can be used with the Transformers library for inference.

```mermaid
flowchart LR
    subgraph "Inference_Pipeline"
        Tokenizer["Tokenizer"]
        Model["StableLM Model"]
        StoppingCriteria["StoppingCriteria"]
        Output["Generated Output"]
        
        Tokenizer --> Model
        StoppingCriteria --> Model
        Model --> Output
    end
```

Sources: [README.md:162-201]()

### Basic Usage Example

To use a StableLM model for inference, you typically need to:
1. Load the model and tokenizer from Hugging Face
2. Define a system prompt and user input
3. Configure generation parameters
4. Handle stopping criteria

For tuned models like StableLM-Tuned-Alpha, the recommended prompt format is:
```
<|SYSTEM|>...<|USER|>...<|ASSISTANT|>...
```

Sources: [README.md:168-201]()

## Licensing Information

StableLM models are released under different licenses depending on the variant:

- Base model checkpoints (StableLM-Base-Alpha, StableLM-3B-4E1T) are licensed under CC BY-SA-4.0
- Fine-tuned checkpoints (StableLM-Tuned-Alpha) are licensed under CC BY-NC-SA-4.0
- StableVicuna is released as delta weights under CC BY-NC-SA-4.0
- Repository code is licensed under Apache License 2.0

Sources: [README.md:442-448]()

---

