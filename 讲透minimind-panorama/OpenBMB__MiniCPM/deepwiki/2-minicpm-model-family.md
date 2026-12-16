<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM · page 2 MiniCPM Model Family · fetched 2026-11-26 -->

# MiniCPM Model Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [assets/minicpm4/bitcpm4-benchmark.png](assets/minicpm4/bitcpm4-benchmark.png)
- [assets/minicpm4/minicpm4.1_speed.png](assets/minicpm4/minicpm4.1_speed.png)
- [assets/wechat.jpg](assets/wechat.jpg)
- [docs/InfLLM-V2-paper.pdf](docs/InfLLM-V2-paper.pdf)
- [docs/README-minicpm1-cn.md](docs/README-minicpm1-cn.md)
- [docs/README-minicpm1-en.md](docs/README-minicpm1-en.md)
- [docs/README-minicpm2-cn.md](docs/README-minicpm2-cn.md)
- [docs/README-minicpm2-en.md](docs/README-minicpm2-en.md)
- [docs/README-minicpm3-cn.md](docs/README-minicpm3-cn.md)
- [docs/README-minicpm3-en.md](docs/README-minicpm3-en.md)

</details>



This document provides a comprehensive overview of the MiniCPM model family evolution from 1.0 to 5.0, including architectures, capabilities, performance benchmarks, and specialized variants. It covers the technical progression, key innovations, and model specifications across all generations.

For information about inference and deployment, see [Inference and Deployment](#4). For fine-tuning guidance, see [Model Fine-tuning](#5). For quantization techniques, see [Model Quantization](#6).

## Model Evolution Overview

The MiniCPM family has evolved through five major generations, consistently pushing the boundaries of performance-to-parameter efficiency:

```mermaid
graph TD
    V1["MiniCPM-1.0<br/>Feb 2024<br/>2B Parameters"] --> V2["MiniCPM-2.0<br/>Apr 2024<br/>2B/MoE/1B/128k"]
    V2 --> V3["MiniCPM-3.0<br/>Sep 2024<br/>4B Parameters<br/>Function Calling"]
    V3 --> V4["MiniCPM-4.x<br/>Jun-Sep 2025<br/>8B/0.5B Parameters<br/>Sparse Attention"]
    V4 --> VSALA["MiniCPM-SALA<br/>Feb 2026<br/>Hybrid Sparse/Linear<br/>1M Context"]
    VSALA --> V5["MiniCPM5-1B<br/>May 2026<br/>1B Dense SOTA<br/>Hybrid Reasoning"]
    
    V1 --> V1Features["• Base 2B model<br/>• Comparable to Mistral-7B"]
    V2 --> V2Features["• Long context (128k)<br/>• Sparse models (S-1B)"]
    V3 --> V3Features["• Tool calling (BFCL SOTA)<br/>• LLMxMapReduce Framework"]
    V4 --> V4Features["• InfLLM v2 sparse attention<br/>• Speculative Decoding (Eagle3)"]
    V5 --> V5Features["• UltraData Pipeline<br/>• Think/No-think Modes<br/>• On-Policy Distillation"]
```

Sources: [README.md:37-51](), [README-cn.md:38-51]()

## Core Architecture Evolution

### Generation-Specific Architectures

```mermaid
graph TB
    subgraph "MiniCPM5 Architecture [openbmb/MiniCPM5-1B]"
        ULTRA["UltraData Pipeline<br/>Tiered Training Strategy"]
        THINK["Hybrid Reasoning<br/>enable_thinking flag<br/>think/no-think modes"]
        OPD["On-Policy Distillation<br/>RL Training Stage"]
    end
    
    subgraph "MiniCPM-SALA Architecture [openbmb/MiniCPM-SALA]"
        HYBRID["Sparse + Linear Hybrid<br/>25% InfLLM-V2 / 75% Lightning"]
        HYPE["HyPE Positional Encoding<br/>Million-token stability"]
        CONTEXT1M["1M Context Support"]
    end

    subgraph "MiniCPM-4.1 Architecture [openbmb/MiniCPM4.1-8B]"
        INFLLM["InfLLM v2<br/>Trainable Sparse Attention"]
        EAGLE["Eagle3<br/>Speculative Decoding"]
        BITCPM["BitCPM<br/>Ternary Quantization"]
    end
```

Sources: [README.md:25-33](), [README.md:38-41](), [README-cn.md:26-32]()

## Model Specifications and Variants

### Current Model Downloads

| Model | Parameters | Key Features | HuggingFace Path |
|-------|------------|--------------|------------------|
| **MiniCPM5-1B** | 1B | 1B-class SOTA, Hybrid Reasoning | `openbmb/MiniCPM5-1B` |
| **MiniCPM-SALA** | 9B-scale | 1M Context, 3.5x Inference Speed | `openbmb/MiniCPM-SALA` |
| **MiniCPM4.1-8B** | 8B | Native Sparse Attention (InfLLM-V2) | `openbmb/MiniCPM4.1-8B` |
| **MiniCPM3-4B** | 4B | Function Calling, Math/Code SOTA | `openbmb/MiniCPM3-4B` |
| **MiniCPM-S-1B** | 1B | 87.89% FFN Sparsity, PowerInfer support | `openbmb/MiniCPM-S-1B-sft` |
| **MiniCPM-MoE-8x2B** | 16B (MoE) | Mixture of Experts expansion | `openbmb/MiniCPM-MoE-8x2B` |

Sources: [README.md:78-93](), [README-cn.md:79-93]()

## Key Generation Details

### [MiniCPM 1.0 and 2.0](#2.1)
The foundation of the family, featuring the original 2B dense model that outperformed Llama2-13B [docs/README-minicpm1-en.md:16](). This generation introduced **MiniCPM-S-1B**, which achieved 84% reduction in FFN FLOPs via high sparsity [docs/README-minicpm2-en.md:17](), and the **128k context extension** for the 2B model [docs/README-minicpm2-en.md:14]().

### [MiniCPM 3.0](#2.2)
A 4B parameter model optimized for complex reasoning. It achieved SOTA results on the **Berkeley Function Calling Leaderboard (BFCL)**, outperforming larger models like GLM-4-9B-Chat [docs/README-minicpm3-en.md:15](). It introduced the **LLMxMapReduce** framework for handling theoretically infinite context [docs/README-minicpm3-en.md:18]().

### [MiniCPM 4.0 and 4.1](#2.3)
Focuses on efficiency and deployment. Introduced **Trainable Sparse Attention (InfLLM-V2)** and the **BitCPM** ternary quantization (1.58-bit) [README.md:40-41](). This generation supports extreme acceleration (5x+) on edge chips and speculative decoding via **Eagle3** [README.md:41]().

### [MiniCPM 5.0 (MiniCPM5-1B)](#2.4)
The current flagship for on-device AI. Reaches an average score of 42.57 across reasoning benchmarks, the highest in the 1B class [README.md:27](). Key features include **Hybrid Reasoning** (controllable via `enable_thinking`) and a training pipeline utilizing **UltraData** and **On-Policy Distillation (OPD)** [README.md:31-33]().

### [MiniCPM-SALA](#2.5)
A specialized hybrid architecture combining **Sparse Attention** (25%) and **Linear Attention** (75%). It is designed for **million-token context modeling** and provides a 3.5× inference speedup compared to traditional dense transformers [README.md:39]().

## Performance and Benchmarks

### 1B-Class SOTA Comparison (MiniCPM5-1B)
MiniCPM5-1B demonstrates significant gains over other small models, particularly in agentic tasks and competition math.

| Metric | MiniCPM5-1B | Highest Other 1B |
|-------|-------------|-------------------|
| Average Score | **42.57** | 35.61 |
| Agentic Tool Use | SOTA | - |
| Competition Math | SOTA | - |

Sources: [README.md:27-29](), [assets/minicpm5/public_leaderboard_radar_en.png]()

### Tool Calling (MiniCPM3-4B)
MiniCPM3-4B performance on Berkeley Function Calling Leaderboard (BFCL):

| Model | Overall Accuracy |
|-------|------------------|
| **MiniCPM3-4B** | **76.03%** |
| GPT-3.5-Turbo-0125 | 75.40% |
| Llama3.1-8B-Instruct | 73.28% |

Sources: [docs/README-minicpm3-en.md:218-236]()

## Code Entity Association

### Natural Language Space to Code Entity Space

```mermaid
graph LR
    subgraph "System Capabilities"
        REASON["Hybrid Reasoning"]
        SPARSE["Sparse Attention"]
        SPEC["Speculative Decoding"]
        QUANT["Ternary Quantization"]
    end

    subgraph "Code Entities"
        FLAG["enable_thinking flag"]
        S_CONFIG["sparse_config [config.json]"]
        EAGLE_M["Eagle3 Model Class"]
        BIT_M["BitCPM Implementation"]
    end

    REASON --- FLAG
    SPARSE --- S_CONFIG
    SPEC --- EAGLE_M
    QUANT --- BIT_M
```

Sources: [README.md:31-33](), [README.md:40-41]()

### Inference Framework Mapping

```mermaid
graph TD
    subgraph "Model Components"
        ATTN["Attention Mechanism"]
        QUANT_W["Quantized Weights"]
        KV["KV Cache"]
    end

    subgraph "Code Implementations"
        SALA["Lightning Attention [MiniCPM-SALA]"]
        INFLLM["InfLLM-V2 Sparse [MiniCPM4.1]"]
        CPM_CU["CPM.cu CUDA Kernels"]
        GGUF["llama.cpp GGUF Formats"]
    end

    ATTN --> SALA
    ATTN --> INFLLM
    QUANT_W --> GGUF
    KV --> CPM_CU
```

Sources: [README.md:33-41](), [README.md:76-84]()

---

