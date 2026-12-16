<!-- source: DeepWiki mcp.deepwiki.com · repo liguodongiot/llm-action · page 7 Model Architectures · fetched 2026-11-19 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blog/llm-algo/moe.md](blog/llm-algo/moe.md)
- [docs/llm-base/ai-algo.md](docs/llm-base/ai-algo.md)
- [llm-algo/gpt/README.md](llm-algo/gpt/README.md)
- [llm-algo/gpt2/README.md](llm-algo/gpt2/README.md)
- [llm-algo/gpt3/README.md](llm-algo/gpt3/README.md)
- [llm-algo/moe/README.md](llm-algo/moe/README.md)
- [llm-algo/transformer/README.md ](llm-algo/transformer/README.md )
- [pic/llm/model/llm-famliy.jpg](pic/llm/model/llm-famliy.jpg)

</details>



## Purpose and Scope

This document provides an overview of different Large Language Model (LLM) architecture types and designs, ranging from foundational Transformer blocks to specific model families. It serves as a high-level guide to how these models are structured and how they relate to the underlying code entities.

For in-depth technical details on the mechanisms of self-attention, normalization, and MoE layers, see [Transformer Architecture](#7.1). For details on specific implementations like LLaMA, DeepSeek, or Qwen, see [Model Families](#7.2).

## Architecture Types Overview

Modern LLMs are primarily based on the Transformer architecture. These models are categorized into three main taxonomies based on their attention masking and structural flow:

```mermaid
graph TB
    root["LLM Architectures"] --> encoder["Encoder-Only"]
    root --> decoder["Decoder-Only"]
    root --> encdec["Encoder-Decoder"]
    
    encoder --> enc_purpose["Understanding<br/>BERT, RoBERTa"]
    decoder --> dec_purpose["Generation<br/>GPT, LLaMA, Qwen"]
    encdec --> ed_purpose["Transformation<br/>T5, BART, ChatGLM"]
```

**Diagram: High-level categorization of LLM architectures**

Sources: [docs/llm-base/ai-algo.md:16-41](), [docs/llm-base/autoregressive-lm-decoding-methods.md:1-7]()

## Decoder-Only Architecture (The Generative Standard)

The majority of modern LLMs (LLaMA, GPT, Bloom) utilize a decoder-only architecture. These models are autoregressive, meaning they predict the next token based on the sequence of previous tokens.

### Key Components
- **Masked Self-Attention**: Ensures tokens can only attend to past positions.
- **Feed-Forward Networks (FFN)**: These layers contain the bulk of the model parameters. In large models, FFNs often account for approximately two-thirds of the total parameter count [llm-algo/transformer/README.md:6-6]().
- **Architectural Variations**: Recent models have introduced Mixture of Experts (MoE) to improve efficiency by routing inputs to specific "expert" sub-networks [llm-algo/moe/README.md:5-5](), [blog/llm-algo/moe.md:5-5]().

### Notable Model Families
- **GPT Series**: The foundational generative models [llm-algo/gpt/README.md:4-5](), [llm-algo/gpt2/README.md:3-5](), [llm-algo/gpt3/README.md:5-5]().
- **LLaMA / LLaMA2**: Highly influential open-weights models [docs/llm-base/ai-algo.md:35-35]().
- **Bloom**: A large-scale multilingual model [docs/llm-base/ai-algo.md:30-30]().

## Code Entity Mapping: Natural Language to Implementation

The following diagram bridges the conceptual "Natural Language Space" of architecture design to the "Code Entity Space" found in model implementations like `modeling_gpt2.py`.

```mermaid
graph TB
    subgraph "Natural Language Space (Concepts)"
        Concept_Attn["Self-Attention"]
        Concept_FFN["Feed-Forward Layer"]
        Concept_Block["Transformer Block"]
    end
    
    subgraph "Code Entity Space (GPT-2 Implementation)"
        GPT2Block["GPT2Block Class"]
        GPT2Attention["GPT2Attention Class"]
        GPT2MLP["GPT2MLP Class"]
        
        GPT2Block -->|contains| GPT2Attention
        GPT2Block -->|contains| GPT2MLP
    end
    
    Concept_Attn -.-> GPT2Attention
    Concept_FFN -.-> GPT2MLP
    Concept_Block -.-> GPT2Block
```

**Diagram: Mapping Architecture Concepts to GPT-2 Code Entities**

Sources: [llm-algo/gpt2/README.md:3-4](), [llm-algo/gpt2/README.md:12-12]()

## Architecture Comparison and Specialized Models

| Feature | Encoder-Only | Decoder-Only | Encoder-Decoder |
| :--- | :--- | :--- | :--- |
| **Primary Use** | Classification, NER | Text Generation, Coding | Translation, Summarization |
| **Attention** | Bidirectional | Causal (Unidirectional) | Cross-Attention + Causal |
| **Examples** | BERT | LLaMA, GPT-2, CodeX | T5, ChatGLM |
| **Code Specific** | - | CodeGeeX, CodeX | - |

### Specialized Architectures
- **Code-Specific Models**: Models like **CodeX** and **CodeGeeX** are optimized specifically for multilingual code generation and evaluation on benchmarks like HumanEval-X [docs/llm-base/ai-algo.md:5-13]().
- **Mixture of Experts (MoE)**: Models like **Mixtral** utilize MoE layers where the gating mechanism routes inputs to at least two experts to learn effective routing [blog/llm-algo/moe.md:5-5]().

## System Flow: From Input to Code Generation

```mermaid
graph LR
    subgraph "Input Processing"
        Prompt["User Prompt"] --> Tokenizer["Tokenizer"]
    end

    subgraph "Model Architecture (Code Entities)"
        Tokenizer --> Model["GPT2LMHeadModel"]
        Model --> Transformer["GPT2Model (Base)"]
        Transformer --> Blocks["GPT2Block Stack"]
    end

    subgraph "Output Generation"
        Blocks --> LMHead["LM Head (Linear)"]
        LMHead --> Logits["Logits"]
        Logits --> Decoding["generate() method"]
    end
```

**Diagram: Data flow through Decoder-Only Code Entities**

Sources: [llm-algo/gpt2/README.md:3-5](), [docs/llm-base/autoregressive-lm-decoding-methods.md:14-20]()

## Summary of Child Pages

- **[Transformer Architecture](#7.1)**: Detailed breakdown of the internal components (Attention, Norm, MoE) and mathematical analysis (FLOPs).
- **[Model Families](#7.2)**: Specific deep-dives into LLaMA, DeepSeek, Qwen, and other industry-standard model configurations.

Sources: [docs/llm-base/ai-algo.md:1-45](), [llm-algo/gpt2/README.md:1-15](), [llm-algo/transformer/README.md:1-8]()

---

