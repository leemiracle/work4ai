<!-- source: DeepWiki mcp.deepwiki.com · repo magpie-align/magpie · page 5 Available Datasets · fetched 2026-11-28 -->

# Available Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [navigation.md](navigation.md)
- [scripts/magpie-qwen2.5-32b-coder.sh](scripts/magpie-qwen2.5-32b-coder.sh)

</details>



This page provides a comprehensive overview of the datasets available in the Magpie system, their characteristics, and recommended use cases. For information about the data generation process itself, see [Data Generation](#2), and for details on how the data is processed, see [Data Processing](#3).

## Dataset Overview

Magpie offers a diverse ecosystem of instruction-following datasets generated from various Large Language Models (LLMs). These datasets are created through a systematic process of generating instructions and responses using pre-aligned LLMs, followed by comprehensive tagging, filtering, and enhancement.

```mermaid
graph TD
    subgraph "Model Families"
        llama33["Llama 3.3"]
        llama31["Llama 3.1"]
        llama3["Llama 3"]
        qwen25["Qwen 2.5"]
        qwen2["Qwen 2"]
        phi3["Phi-3"]
        gemma2["Gemma-2"]
    end
    
    subgraph "Dataset Series"
        pro["Pro Series<br>From 70B/72B models"]
        air["Air Series<br>From 7B/8B models"]
    end
    
    subgraph "Dataset Types"
        raw["Raw Datasets"]
        filtered["Filtered Datasets"]
        mt["Multi-turn Datasets"]
        dpo["DPO Datasets"]
    end
    
    subgraph "Domain-Specific"
        reasoning["CoT Reasoning"]
        coding["Coding & Debugging"]
        math["Math"]
        chinese["Chinese Language"]
        english["English Language"]
    end
    
    llama33 --> pro
    llama31 --> pro
    llama31 --> dpo
    llama3 --> pro
    llama3 --> air
    llama3 --> dpo
    
    qwen25 --> pro
    qwen2 --> pro
    qwen2 --> air
    
    phi3 --> pro
    gemma2 --> pro
    
    pro --> raw
    pro --> filtered
    pro --> mt
    
    air --> raw
    air --> filtered
    air --> mt
    
    pro --> reasoning
    pro --> coding
    pro --> math
    pro --> chinese
    pro --> english
```

Sources: [navigation.md:1-89](), [README.md:37-52]()

## Dataset Naming Convention

Magpie datasets follow a consistent naming convention that provides information about their source model, quality tier, size, and version:

| Pattern | Example | Description |
|---------|---------|-------------|
| Magpie-[Model]-[Series]-[Size]-[Version] | Magpie-Llama-3.3-Pro-1M-v0.1 | Raw dataset with 1 million examples |
| Magpie-[Model]-[Series]-[Size]-Filtered | Magpie-Llama-3.3-Pro-500K-Filtered | Filtered dataset with higher quality |
| Magpie-[Model]-[Series]-MT-[Size]-[Version] | Magpie-Llama-3.1-Pro-MT-500K-v0.1 | Multi-turn conversation dataset |
| Magpie-[Model]-[Series]-DPO-[Size]-[Version] | Magpie-Llama-3.1-Pro-DPO-100K-v0.1 | Dataset for Direct Preference Optimization |
| Magpie-[Domain]-[Version]-[Size] | Magpie-Reasoning-V1-150K | Domain-specific dataset |

Sources: [navigation.md:4-88]()

## Dataset Generation and Processing Workflow

The following diagram illustrates the workflow for generating and processing Magpie datasets:

```mermaid
flowchart TD
    A["Aligned LLM<br>e.g., Llama 3 70B"] --> B["Instruction Generation<br>gen_ins.py"]
    B --> C["Raw Instructions"]
    C --> D["Response Generation<br>gen_res.py"]
    D --> E["Raw Instruction-Response Pairs"]
    
    E --> F["Data Processing"]
    F --> G["Tagging<br>unitag.py"]
    F --> H["Filtering<br>gen_dis.py"]
    F --> I["Multi-turn Extension<br>magpie-multi-turn.sh"]
    
    G & H --> J["Filtered High-Quality Dataset"]
    J --> K["SFT Dataset"]
    
    J --> L["Best-of-N Sampling<br>gen_po_multi_res.py"]
    L --> M["Reward Calculation<br>gen_po_rewards.py"]
    L & M --> N["DPO Dataset"]
    
    I --> O["Multi-turn Dataset"]
```

Sources: [README.md:100-115](), [README.md:118-139](), [README.md:144-147]()

## Dataset Categories

Magpie datasets are categorized into two primary series based on the size of the model used to generate them:

### Pro Series
- Generated from larger models (70B/72B)
- Generally higher quality and more complex
- Suitable for advanced fine-tuning scenarios
- Examples: Magpie-Llama-3.3-Pro-1M, Magpie-Qwen2-Pro-1M

### Air Series
- Generated from smaller models (7B/8B)
- More efficient to generate at scale
- Good balance of quality and quantity
- Examples: Magpie-Llama-3-Air-3M, Magpie-Qwen2-Air-3M

Sources: [navigation.md:4-47](), [README.md:37-47]()

## Available Datasets by Model Family

### Llama Family Datasets

#### Llama 3.3 Datasets

| Dataset | Size | Type | Description |
|---------|------|------|-------------|
| [Magpie-Llama-3.3-Pro-1M-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.3-Pro-1M-v0.1) | 1M | SFT | Raw conversations built with Llama 3.3 70B |
| [Magpie-Llama-3.3-Pro-500K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.3-Pro-500K-Filtered) | 500K | SFT | Filtered for high quality conversations |

#### Llama 3.1 Datasets

| Dataset | Size | Type | Description |
|---------|------|------|-------------|
| [Magpie-Llama-3.1-Pro-1M-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.1-Pro-1M-v0.1) | 1M | SFT | Raw conversations built with Llama 3.1 70B |
| [Magpie-Llama-3.1-Pro-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.1-Pro-300K-Filtered) | 300K | SFT | Filtered for high quality conversations |
| [Magpie-Llama-3.1-Pro-500K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.1-Pro-500K-Filtered) | 500K | SFT | Filtered for high quality conversations |
| [Magpie-Llama-3.1-Pro-MT-500K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.1-Pro-MT-500K-v0.1) | 500K | SFT | Multi-turn conversations |
| [Magpie-Llama-3.1-Pro-MT-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.1-Pro-MT-300K-Filtered) | 300K | SFT | Filtered multi-turn conversations |
| [Magpie-Llama-3.1-Pro-DPO-100K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Llama-3.1-Pro-DPO-100K-v0.1) | 100K | DPO | Dataset for Direct Preference Optimization |

#### Llama 3 Datasets

| Dataset | Size | Type | Description |
|---------|------|------|-------------|
| [Magpie-Pro-1M](https://huggingface.co/datasets/Magpie-Align/Llama-3-Magpie-Pro-1M-v0.1) | 1M | SFT | Raw conversations built with Llama 3 70B |
| [Magpie-Pro-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Pro-300K-Filtered) | 300K | SFT | Filtered for high quality conversations |
| [Magpie-Pro-MT-300K](https://huggingface.co/datasets/Magpie-Align/Magpie-Pro-MT-300K-v0.1) | 300K | SFT | Multi-turn conversations from difficult questions |
| [Magpie-Pro-DPO-100K](https://huggingface.co/datasets/Magpie-Align/Magpie-Pro-DPO-100K-v0.1) | 100K | DPO | Dataset for Direct Preference Optimization |
| [Magpie-Air-3M](https://huggingface.co/datasets/Magpie-Align/Llama-3-Magpie-Air-3M-v0.1) | 3M | SFT | Raw conversations built with Llama 3 8B |
| [Magpie-Air-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Air-300K-Filtered) | 300K | SFT | Filtered for high quality conversations |
| [Magpie-Air-MT-300K](https://huggingface.co/datasets/Magpie-Align/Magpie-Air-MT-300K-v0.1) | 300K | SFT | Multi-turn conversations from difficult questions |
| [Magpie-Air-DPO-100K](https://huggingface.co/datasets/Magpie-Align/Magpie-Air-DPO-100K-v0.1) | 100K | DPO | Dataset for Direct Preference Optimization |

Sources: [navigation.md:4-31]()

### Qwen Family Datasets

#### Qwen 2.5 Datasets

| Dataset | Size | Type | Description |
|---------|------|------|-------------|
| [Magpie-Qwen2.5-Pro-1M-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2.5-Pro-1M-v0.1) | 1M | SFT | Raw conversations built with Qwen 2.5 72B |
| [Magpie-Qwen2.5-Pro-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2.5-Pro-300K-Filtered) | 300K | SFT | Filtered for high quality conversations |

#### Qwen 2 Datasets

| Dataset | Size | Type | Description |
|---------|------|------|-------------|
| [Magpie-Qwen2-Pro-1M-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2-Pro-1M-v0.1) | 1M | SFT | Raw conversations built with Qwen 2 72B |
| [Magpie-Qwen2-Pro-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2-Pro-300K-Filtered) | 300K | SFT | Filtered for high quality conversations |
| [Magpie-Qwen2-Pro-200K-Chinese](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2-Pro-200K-Chinese) | 200K | SFT | High quality Chinese conversations |
| [Magpie-Qwen2-Pro-200K-English](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2-Pro-200K-English) | 200K | SFT | High quality English conversations |
| [Magpie-Qwen2-Air-3M-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2-Air-3M-v0.1) | 3M | SFT | Raw conversations built with Qwen 2 7B |
| [Magpie-Qwen2-Air-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen-Air-300K-Filtered) | 300K | SFT | Filtered for high quality conversations |

Sources: [navigation.md:33-47]()

### Other Model Datasets

#### Phi-3 Datasets

| Dataset | Size | Type | Description |
|---------|------|------|-------------|
| [Magpie-Phi3-Pro-1M-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Phi3-Pro-1M-v0.1) | 1M | SFT | Raw conversations built with Phi-3 Medium |
| [Magpie-Phi3-Pro-300K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Phi3-Pro-300K-Filtered) | 300K | SFT | Filtered for high quality conversations |

#### Gemma-2 Datasets

| Dataset | Size | Type | Description |
|---------|------|------|-------------|
| [Magpie-Gemma2-Pro-534K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Gemma2-Pro-534K-v0.1) | 534K | SFT | Raw conversations built with Gemma-2 27B |
| [Magpie-Gemma2-Pro-200K-Filtered](https://huggingface.co/datasets/Magpie-Align/Magpie-Gemma2-Pro-200K-Filtered) | 200K | SFT | Filtered for high quality conversations |

Sources: [navigation.md:49-60]()

## Domain-Specific Datasets

In addition to general-purpose instruction datasets, Magpie also provides specialized datasets for specific domains:

### Chain-of-Thought Reasoning Datasets

| Dataset | Size | Model Combination | Description |
|---------|------|------------------|-------------|
| [Magpie-Reasoning-V1-150K](https://huggingface.co/datasets/Magpie-Align/Magpie-Reasoning-V1-150K) | 150K | Qwen2-72B (ins) + Llama-3-70B (res) | Reasoning dataset with complex instructions |
| [Magpie-Reasoning-V1-150K-CoT-QwQ](https://huggingface.co/datasets/Magpie-Align/Magpie-Reasoning-V1-150K-CoT-QwQ) | 150K | Qwen2-72B (ins) + QwQ-Preview (res) | Chain-of-thought reasoning responses from QwQ |
| [Magpie-Reasoning-V2-250K-CoT-Llama3](https://huggingface.co/datasets/Magpie-Align/Magpie-Reasoning-V2-250K-CoT-Llama3) | 250K | Llama3.1/3.3-70B | Enhanced reasoning dataset from newer models |
| [Magpie-Reasoning-V2-250K-CoT-QwQ](https://huggingface.co/datasets/Magpie-Align/Magpie-Reasoning-V2-250K-CoT-QwQ) | 250K | Llama3.1/3.3-70B (ins) + QwQ-Preview (res) | Chain-of-thought reasoning with QwQ responses |

### Coding & Debugging Datasets

| Dataset | Size | Model | Description |
|---------|------|-------|-------------|
| [Magpie-Qwen2.5-Coder-Pro-300K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2.5-Coder-Pro-300K-v0.1) | 300K | Qwen2.5 Coder 32B | Coding instructions and solutions |

### Math Datasets

| Dataset | Size | Model | Description |
|---------|------|-------|-------------|
| [Magpie-Qwen2.5-Math-Pro-300K-v0.1](https://huggingface.co/datasets/Magpie-Align/Magpie-Qwen2.5-Math-Pro-300K-v0.1) | 300K | Qwen2.5 Math 72B | Mathematical problems and solutions |

Sources: [navigation.md:63-88](), [scripts/magpie-qwen2.5-32b-coder.sh:1-69]()

## Dataset Selection Guide

The following diagram provides guidance on selecting appropriate datasets for different use cases:

```mermaid
flowchart TD
    start["Dataset Selection Process"] --> purpose["Determine Purpose"]
    
    purpose --> sft["Supervised Fine-Tuning (SFT)"]
    purpose --> dpo["Direct Preference Optimization (DPO)"]
    purpose --> domain["Domain-Specific Training"]
    
    sft --> sftSize["Choose Size"]
    sftSize --> sftSmall["Small (300K):<br>*-Filtered datasets"]
    sftSize --> sftLarge["Large (1M+):<br>Raw datasets"]
    
    sft --> sftQuality["Choose Quality"]
    sftQuality --> sftHighQuality["High Quality:<br>Pro series<br>from 70B/72B models"]
    sftQuality --> sftBalanced["Balanced:<br>Air series<br>from 7B/8B models"]
    
    sft --> sftConversation["Conversation Type"]
    sftConversation --> sftSingle["Single-turn:<br>Standard datasets"]
    sftConversation --> sftMulti["Multi-turn:<br>*-MT-* datasets"]
    
    dpo --> dpoData["Choose DPO Dataset:<br>-Magpie-Pro-DPO-100K<br>-Magpie-Air-DPO-100K<br>-Magpie-Llama-3.1-Pro-DPO-100K"]
    
    domain --> domainType["Choose Domain"]
    domainType --> reasoning["Reasoning:<br>Magpie-Reasoning datasets"]
    domainType --> coding["Coding:<br>Magpie-Qwen2.5-Coder-Pro"]
    domainType --> math["Math:<br>Magpie-Qwen2.5-Math-Pro"]
    domainType --> language["Language-Specific:<br>Chinese/English datasets"]
```

### Recommended Usage Patterns

- **For general SFT**: Start with filtered datasets (300K) from the Pro series, which offer a good balance of quality and diversity.
- **For specialized applications**: Use domain-specific datasets for reasoning, coding, or math capabilities.
- **For multilingual support**: Incorporate language-specific datasets such as Chinese conversations.
- **For preference learning**: Use Magpie DPO datasets which are created through Best-of-N sampling and reward modeling.
- **For production deployment**: Consider combining filtered SFT data with DPO data for the best results.

Sources: [navigation.md:1-89](), [README.md:144-147]()

## Future Datasets and Updates

The Magpie ecosystem is actively growing with new datasets being regularly released. For the most up-to-date list of available datasets, refer to:

1. The official Huggingface collection: [Magpie-Align](https://huggingface.co/Magpie-Align)
2. The dataset navigation page: [navigation.md](https://github.com/magpie-align/magpie/blob/main/navigation.md)

Sources: [README.md:9-14]()

---

