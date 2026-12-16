# Page: Introduction to MiniCPM

# Introduction to MiniCPM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [assets/minicpm4/bitcpm4-benchmark.png](assets/minicpm4/bitcpm4-benchmark.png)
- [assets/minicpm4/minicpm4.1_speed.png](assets/minicpm4/minicpm4.1_speed.png)
- [assets/wechat.jpg](assets/wechat.jpg)
- [docs/InfLLM-V2-paper.pdf](docs/InfLLM-V2-paper.pdf)

</details>



MiniCPM is a family of extremely efficient edge-side language models designed to deliver optimal performance while achieving significant efficiency improvements. Developed by OpenBMB, Tsinghua University's Natural Language Processing Lab (THUNLP), and ModelBest, these models demonstrate breakthrough optimizations across model architecture, learning algorithms, training data, and inference systems [README.md:23-27]().

The project spans from ultra-efficient 0.5B parameter models to powerful 8B parameter variants, including the latest **MiniCPM5-1B** flagship and the **MiniCPM-SALA** million-token context model [README.md:37-41]().

Sources: [README.md:1-41](), [README-cn.md:1-43]()

## MiniCPM Model Family Overview

The MiniCPM series has evolved through five major generations, progressively pushing the boundaries of on-device reasoning and context length.

#### MiniCPM System Evolution and Core Technologies

```mermaid
graph TB
    subgraph "Model Evolution"
        V1["MiniCPM 1.0/2.0<br/>2B, MoE-8x2B, 1B<br/>2024.02-07"]
        V3["MiniCPM 3.0<br/>4B params<br/>Tool calling, RAG<br/>2024.09"]
        V4["MiniCPM 4.0/4.1<br/>8B, 0.5B params<br/>Sparse Attention<br/>2025.06"]
        VSALA["MiniCPM-SALA<br/>Hybrid Attention<br/>1M Context<br/>2026.02"]
        V5["MiniCPM5-1B<br/>1B Dense flagship<br/>Hybrid Reasoning<br/>2026.05"]
    end
    
    subgraph "Core Technologies"
        ULTRADATA["UltraData Pipeline<br/>Tiered Training"]
        HYBRID_REASONING["Hybrid Reasoning<br/>think/no-think modes"]
        SALA_ARCH["SALA Architecture<br/>Sparse + Linear Attention"]
        OPD["On-Policy Distillation<br/>(OPD)"]
    end
    
    subgraph "Inference & Deployment Backends"
        HF["HuggingFace<br/>transformers"]
        VLLM["vLLM<br/>Speculative Decoding"]
        SGLANG["SGLang<br/>RadixAttention"]
        MLX["MLX<br/>Apple Silicon"]
        LLAMACPP["llama.cpp<br/>GGUF Support"]
    end
    
    V1 --> V3
    V3 --> V4
    V4 --> VSALA
    VSALA --> V5
    
    V5 --> ULTRADATA
    V5 --> HYBRID_REASONING
    V5 --> OPD
    VSALA --> SALA_ARCH
    
    V5 --> HF
    V5 --> VLLM
    V5 --> SGLANG
    V5 --> MLX
    V5 --> LLAMACPP
```

MiniCPM has transitioned from standard dense Transformers to advanced hybrid architectures like SALA (Sparse Attention and Linear Attention) and sophisticated training recipes involving RL + OPD (On-Policy Distillation) in MiniCPM5 [README.md:25-33](), [README.md:37-41]().

Sources: [README.md:23-52](), [README-cn.md:24-51]()

### Current Model Variants

| Model | Parameters | Context Length | Key Features |
|-------|------------|----------------|--------------|
| **MiniCPM5-1B** | 1.4B (Dense) | 4K (Standard) | Hybrid Reasoning (`enable_thinking`), 1B-class SOTA, RL+OPD training [README.md:25-31]() |
| **MiniCPM-SALA** | 9B (Hybrid) | 1,000,000 | 25% Sparse + 75% Linear Attention, 3.5x inference speedup [README.md:39]() |
| **MiniCPM4.1-8B** | 8B | 128K | Trainable Sparse Attention (InfLLM-V2), Hybrid Reasoning [README.md:40]() |
| **MiniCPM3-4B** | 4B | 32K | Function calling, Code interpreter, LLMxMapReduce [README.md:47]() |
| **MiniCPM-S-1B** | 1B (Sparse) | 4K | 87.89% FFN sparsity, 84% FFN FLOPs reduction [README.md:48]() |
| **BitCPM4-1B** | 1B (Ternary) | 32K | 1.58-bit ternary quantization [README.md:119]() |

Sources: [README.md:25-51](), [README.md:74-130]()

## Architecture and Technical Design

### MiniCPM5: Hybrid Reasoning and OPD
MiniCPM5-1B introduces a **Hybrid Reasoning** capability, allowing the model to switch between a fast assistant mode and a deliberate "thinking" mode via the `enable_thinking` flag [README.md:31](). This is supported by a built-in `<think>` chat template [README-cn.md:32]().

The training pipeline for MiniCPM5 utilizes **UltraData**, a tiered training data system [README.md:15](), combined with **On-Policy Distillation (OPD)** and a two-stage RL training process to enhance reasoning and reduce overlong responses [README.md:62-63]().

### SALA Architecture
The **MiniCPM-SALA** (Sparse Attention and Linear Attention) architecture combines 25% sparse attention (via InfLLM-V2) with 75% linear attention (Lightning Attention) [README.md:39](). This hybrid approach enables modeling of up to 1 million tokens while providing a 3.5x inference speedup compared to standard dense Transformers [README.md:39]().

#### Natural Language to Code Entity Space: MiniCPM5 Inference Flow

```mermaid
flowchart LR
    subgraph "Natural Language Input"
        INPUT["User Prompt"]
        THINK_FLAG["enable_thinking=True"]
    end

    subgraph "Code Entity Space (Inference Implementation)"
        HF_MODEL["transformers.AutoModelForCausalLM"]
        TOKENIZER["transformers.AutoTokenizer"]
        CHAT_TMPL["ChatML / &lt;think&gt; template"]
        MODEL_CHAT["model.chat()"]
        MODEL_GEN["model.generate()"]
    end

    subgraph "Deployment & Backends"
        VLLM["vLLM Speculative Decoding"]
        SGL["SGLang RadixAttention"]
        LCPP["llama.cpp GGUF Inference"]
    end

    INPUT --> TOKENIZER
    THINK_FLAG --> CHAT_TMPL
    TOKENIZER --> CHAT_TMPL
    CHAT_TMPL --> MODEL_CHAT
    MODEL_CHAT --> MODEL_GEN
    MODEL_GEN --> VLLM
    MODEL_GEN --> SGL
    MODEL_GEN --> LCPP
```

Sources: [README.md:31-41](), [README.md:74-85](), [README-cn.md:32-34]()

## Performance and Benchmarks

MiniCPM5-1B reaches an average score of **42.57** across reasoning, knowledge, code, and agentic benchmarks, significantly outperforming other models in the 1B size class (which average around 35.61) [README.md:27]().

### Benchmark Highlights
- **Agentic Tool Use**: Strong performance in complex tool-calling scenarios and competition math [README.md:27]().
- **Long Context**: MiniCPM-SALA maintains high accuracy across 1M token contexts with significant efficiency [README.md:39]().
- **Inference Speed**: MiniCPM4 series offers over 5x generation acceleration on typical edge chips [README.md:41]().

Sources: [README.md:25-51](), [README-cn.md:26-30]()

## Getting Started and Deployment

MiniCPM models are designed for cross-platform compatibility, supporting various backends:

1.  **Hugging Face Transformers**: Primary interface for research and SFT [README.md:78-84]().
2.  **vLLM**: High-throughput inference with speculative decoding support (e.g., Eagle3) [README.md:38]().
3.  **SGLang**: Optimized for complex reasoning and RadixAttention [README.md:66]().
4.  **llama.cpp**: GGUF support for CPU and edge deployment [README.md:83]().
5.  **MLX**: Native Apple Silicon optimization [README.md:84]().

### Quickstart (Hugging Face)
```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

path = 'openbmb/MiniCPM5-1B'
tokenizer = AutoTokenizer.from_pretrained(path)
model = AutoModelForCausalLM.from_pretrained(path, torch_dtype=torch.bfloat16, device_map='cuda', trust_remote_code=True)

# Normal Chat
respond, history = model.chat(tokenizer, "Hello!", temperature=0.5)

# Thinking Mode
respond, history = model.chat(tokenizer, "Solve this math problem...", enable_thinking=True)
```

Sources: [README.md:25-33](), [README.md:74-85](), [README-cn.md:32-34]()

## Project Vision
The MiniCPM project aims to democratize Large Language Models by making them small enough to run on personal devices while maintaining the reasoning capabilities of much larger models. Through innovations like **BitCPM** (ternary quantization) [README.md:119](), **SALA** (hybrid attention) [README.md:39](), and **Hybrid Reasoning** [README.md:31](), the project continues to push the limits of efficiency and context length for on-device AI.

Sources: [README.md:23-35](), [README.md:37-41]()

---

# Page: MiniCPM Model Family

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

# Page: MiniCPM 1.0 and 2.0

# MiniCPM 1.0 and 2.0

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README-legacy-cn.md](docs/README-legacy-cn.md)
- [docs/README-legacy.md](docs/README-legacy.md)
- [docs/README-minicpm1-cn.md](docs/README-minicpm1-cn.md)
- [docs/README-minicpm1-en.md](docs/README-minicpm1-en.md)
- [docs/README-minicpm2-cn.md](docs/README-minicpm2-cn.md)
- [docs/README-minicpm2-en.md](docs/README-minicpm2-en.md)
- [docs/README-minicpm3-cn.md](docs/README-minicpm3-cn.md)
- [docs/README-minicpm3-en.md](docs/README-minicpm3-en.md)

</details>



This page details the architecture and capabilities of the original MiniCPM 1.0 and 2.0 series. These models established the "Small Language Model" (SLM) category by delivering performance comparable to models 3-5x their size through innovations in training stability, data scaling, and architectural variants like Mixture of Experts (MoE) and sparsity.

## MiniCPM 1.0: The Foundation

MiniCPM 1.0 (MiniCPM-2B) is a dense decoder-only Transformer with 2.4B non-embedding parameters (2.7B total) [docs/README-minicpm1-cn.md:13-14](). It was designed to outperform significantly larger models like Llama2-13B and Mistral-7B across general benchmarks [docs/README-minicpm1-en.md:16-18]().

### Architectural Innovations
*   **Mup (Maximal Update Parameterization):** MiniCPM 1.0 utilizes Mup for training stability, which requires specific implementation details in the inference engine. For exact reproduction, the original implementation was based on `vllm=0.2.2` [docs/README-minicpm1-cn.md:46-48]().
*   **Identity-Neutral Training:** To ensure academic generality, the model was not subjected to identity-specific training, though it may inherit GPT-like traits from the ShareGPT corpus [docs/README-minicpm1-en.md:20-21]().

### Performance Benchmarks (1.0)
MiniCPM-2B demonstrated superior performance in English, Chinese, Mathematics, and Coding compared to established 7B+ models.

| Model | Average | English | Chinese | C-Eval | MMLU | GSM8K | HumanEval |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Llama2-7B | 35.40 | 36.21 | 31.77 | 32.42 | 44.32 | 13.57 | 12.2 |
| Mistral-7B | 48.97 | 49.96 | 44.54 | 46.12 | 62.69 | 33.13 | 27.44 |
| **MiniCPM-2B** | **52.33** | **52.60** | **51.10** | **51.13** | **53.46** | **53.83** | **50.00** |

Sources: [docs/README-minicpm1-en.md:61-70](), [docs/README-minicpm1-cn.md:13-15]()

---

## MiniCPM 2.0: Scaling and Specialization

The 2.0 series upgraded the base MiniCPM in multiple dimensions, introducing long-context support, Mixture-of-Experts (MoE), and extreme sparsity [docs/README-minicpm2-en.md:13-18]().

### Key Variants
*   **MiniCPM-2B-128k:** Extends the context window from 4k to 128k. On the `InfiniteBench` test set, it outperforms larger models like ChatGLM3-6B-128k and Yi-6B-200k [docs/README-minicpm2-cn.md:14-15]().
*   **MiniCPM-MoE-8x2B:** An upcycled version of MiniCPM-2B using Mixture-of-Experts. It shows an average performance improvement of 4.5 percentage points over the dense 2B model [docs/README-minicpm2-en.md:16-17]().
*   **MiniCPM-1B:** A smaller variant reducing inference costs by 60% compared to the 2B version while still outperforming LLaMA2-13B [docs/README-minicpm2-en.md:17-18]().
*   **MiniCPM-S-1B (Sparse):** Features an average FFN sparsity of 87.89%, reducing FFN FLOPs by 84%. When combined with the `PowerInfer` framework, it achieves a ~2.8x decoding speedup [docs/README-minicpm2-cn.md:17-18]().

### Implementation and Data Flow
The transition from natural language prompts to code execution in the 1.0/2.0 series is handled primarily through the `model.chat` interface in HuggingFace or the `vLLM` integration.

**System to Code Mapping: Inference Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        USER_PROMPT["User Query: 'Solve this math problem...'"]
        TEMPLATE["ChatML Template: <用户>...<AI>"]
    end

    subgraph "Code Entity Space (HuggingFace/vLLM)"
        TOKENIZER["AutoTokenizer.from_pretrained()"]
        MODEL_LOAD["AutoModelForCausalLM.from_pretrained()"]
        CHAT_METHOD["model.chat() / model.generate()"]
        MUP_CONFIG["Mup Implementation (vllm=0.2.2)"]
    end

    USER_PROMPT --> TEMPLATE
    TEMPLATE --> TOKENIZER
    TOKENIZER --> CHAT_METHOD
    MODEL_LOAD --> CHAT_METHOD
    CHAT_METHOD --> MUP_CONFIG
```
Sources: [docs/README-minicpm1-cn.md:133-144](), [docs/README-minicpm1-cn.md:46-48]()

---

## Technical Innovations

### 1. Training Stability with Mup
The use of Maximal Update Parameterization (Mup) allowed the MiniCPM team to predict optimal hyperparameters by performing "wind-tunnel" experiments on much smaller proxy models [docs/README-legacy-cn.md:11-13]().

### 2. DPO (Direct Preference Optimization)
MiniCPM models were refined using DPO, enabling MiniCPM-2B to outperform Llama2-70B-Chat and Mistral-7B-Instruct on the `MT-Bench` leaderboard [docs/README-minicpm1-en.md:18-19]().

| Model | MT-Bench Score |
| :--- | :--- |
| GPT-3.5-turbo | 8.39 |
| **MiniCPM-2B (DPO)** | **7.25** |
| LLaMA-2-70B-chat | 6.86 |
| Mistral-7B-Instruct-v0.1 | 6.84 |

Sources: [docs/README-minicpm1-en.md:95-107]()

### 3. BitCPM (Ternary Quantization)
BitCPM4 introduced ternary quantized models (1.58-bit) derived via Quantization-Aware Training (QAT). It uses a two-stage approach: high-precision training followed by a QAT phase to compress the model while maintaining performance [docs/README-legacy-en.md:9-16]().

**BitCPM Development Pipeline**
```mermaid
graph LR
    subgraph "Stage 1: High Precision"
        TRAIN_FP16["Full-Precision Training<br/>(Standard Transformer)"]
    end

    subgraph "Stage 2: QAT (BitCPM)"
        WIND_TUNNEL["Hyperparameter Search<br/>(Small Model Wind-tunnel)"]
        TERNARY_QAT["1.58-Bit Quantization Aware Training"]
    end

    subgraph "Deployment"
        HF_INFERENCE["HuggingFace Inference<br/>(Fake-quantized format)"]
    end

    TRAIN_FP16 --> WIND_TUNNEL
    WIND_TUNNEL --> TERNARY_QAT
    TERNARY_QAT --> HF_INFERENCE
```
Sources: [docs/README-legacy-en.md:11-16](), [docs/README-legacy-cn.md:21-22]()

---

## Benchmark Comparison

The 1.0 and 2.0 series established the benchmark for "越级比较" (Leapfrog Comparison), where small models are measured against those in higher parameter classes [docs/README-minicpm1-cn.md:59-60]().

| Model | Size | C-Eval | CMMLU | MMLU | MATH |
| :--- | :--- | :--- | :--- | :--- | :--- |
| TinyLlama | 1.1B | 25.02 | 24.03 | 24.3 | 0.74 |
| Qwen | 1.8B | 49.81 | 45.32 | 43.37 | 2.42 |
| Phi-2 | 2B | 23.37 | 24.18 | 52.66 | 3.50 |
| **MiniCPM** | **2.4B** | **51.13** | **51.07** | **53.46** | **10.24** |

Sources: [docs/README-minicpm1-en.md:72-79]()

## Usage and Implementation Details

For standard inference, the models require `transformers>=4.36.0` [docs/README-minicpm1-cn.md:131](). Standard interaction uses the `model.chat` method, which handles the dialogue history and prompt formatting [docs/README-minicpm1-cn.md:142]().

**Sample Inference Code (HuggingFace):**
```python
# [docs/README-minicpm1-cn.md:133-144]
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

path = 'openbmb/MiniCPM-2B-dpo-bf16'
tokenizer = AutoTokenizer.from_pretrained(path)
model = AutoModelForCausalLM.from_pretrained(path, torch_dtype=torch.bfloat16, device_map='cuda', trust_remote_code=True)

# model.chat handles the internal prompt template application
responds, history = model.chat(tokenizer, "山东省最高的山是哪座山？", temperature=0.5)
```

For the sparse `MiniCPM-S-1B`, the `PowerInfer` framework is recommended to achieve the high-speed decoding enabled by the 87.89% FFN sparsity [docs/README-minicpm2-cn.md:167-175]().

Sources: [docs/README-minicpm1-cn.md:131-144](), [docs/README-minicpm2-cn.md:17-18](), [docs/README-legacy-en.md:23-25]()

---

# Page: MiniCPM 3.0

# MiniCPM 3.0

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/minicpm3/code_interpreter.gif](assets/minicpm3/code_interpreter.gif)
- [assets/minicpm3/eval_needle.jpeg](assets/minicpm3/eval_needle.jpeg)
- [assets/minicpm3/function_call.gif](assets/minicpm3/function_call.gif)
- [assets/minicpm4/benchmark.png](assets/minicpm4/benchmark.png)
- [demo/minicpm3/function_call/README.md](demo/minicpm3/function_call/README.md)
- [demo/minicpm3/function_call/function_calling.py](demo/minicpm3/function_call/function_calling.py)
- [demo/minicpm3/function_call/minicpm_chat_template_with_tool.jinja](demo/minicpm3/function_call/minicpm_chat_template_with_tool.jinja)
- [demo/minicpm3/function_call/minicpm_tool_parser.py](demo/minicpm3/function_call/minicpm_tool_parser.py)
- [demo/minicpm3/function_call/requirements.txt](demo/minicpm3/function_call/requirements.txt)
- [docs/README-minicpm1-cn.md](docs/README-minicpm1-cn.md)
- [docs/README-minicpm1-en.md](docs/README-minicpm1-en.md)
- [docs/README-minicpm2-cn.md](docs/README-minicpm2-cn.md)
- [docs/README-minicpm2-en.md](docs/README-minicpm2-en.md)
- [docs/README-minicpm3-cn.md](docs/README-minicpm3-cn.md)
- [docs/README-minicpm3-en.md](docs/README-minicpm3-en.md)

</details>



MiniCPM 3.0 is a 4-billion parameter language model designed to provide comprehensive features and significant capability improvements over the MiniCPM 1.0 and 2.0 series. Despite its smaller size, its performance on evaluation benchmarks rivals or surpasses many 7B-9B parameter models.

## Key Features and Innovations

MiniCPM 3.0 introduces several architectural and functional enhancements:

*   **Function Calling & Code Interpreter**: Achieved SOTA among models <9B on the Berkeley Function Calling Leaderboard (BFCL) [docs/README-minicpm3-en.md:15]().
*   **Enhanced Reasoning**: Outperforms GPT-3.5-Turbo on MathBench and Llama3.1-8B-Instruct on LiveCodeBench [docs/README-minicpm3-en.md:16]().
*   **Infinite Context Framework**: Natively supports 32k context and introduces **LLMxMapReduce**, which theoretically enables processing of infinite context lengths [docs/README-minicpm3-en.md:18]().
*   **RAG Suite**: A specialized set of models including MiniCPM-Embedding, MiniCPM-Reranker, and MiniCPM3-RAG-LoRA for retrieval-augmented generation tasks [docs/README-minicpm3-en.md:19]().

Sources: [docs/README-minicpm3-en.md:11-20](), [docs/README-minicpm3-cn.md:11-20]()

## Performance Benchmarks

### Comprehensive Evaluation
MiniCPM 3.0 demonstrates superior performance across diverse benchmarks compared to larger models like Qwen2-7B and GLM-4-9B.

| Benchmark | Category | MiniCPM3-4B | Qwen2-7B-Instruct | GLM-4-9B-Chat |
| :--- | :--- | :--- | :--- | :--- |
| **MMLU** | English | 67.2 | 70.5 | 72.4 |
| **IFEval** | English Instr. | 68.4 | 51.0 | 64.5 |
| **CMMLU** | Chinese | 73.3 | 80.9 | 71.5 |
| **MathBench** | Mathematics | 65.6 | 63.4 | 59.4 |
| **LiveCodeBench** | Coding | 22.6 | 22.2 | 20.2 |
| **BFCL v2** | Tool Use | 76.0 | 71.6 | 70.1 |
| **Average** | **Overall** | **66.3** | 65.3 | 65.0 |

Sources: [docs/README-minicpm3-en.md:25-214]()

### Function Calling (BFCL)
MiniCPM 3.0 excels in tool use, particularly in execution accuracy and relevance detection.

| Metric | MiniCPM3-4B | Llama3.1-8B-Instruct | Qwen2-7B-Instruct |
| :--- | :--- | :--- | :--- |
| **Overall Accuracy** | 76.03% | 73.28% | 71.61% |
| **Exec Summary** | 85.54% | 86.48% | 79.57% |
| **Relevance Detection** | 90.24% | 85.37% | 90.24% |

Sources: [docs/README-minicpm3-en.md:220-260]()

## Implementation of Function Calling

MiniCPM 3.0 implements function calling through a structured message format and a specialized parser. The system utilizes `AutoTokenizer` to apply chat templates that include tool definitions [demo/minicpm3/function_call/function_calling.py:78-80]().

### Function Calling Data Flow

The following diagram illustrates the interaction between the model, the `fc2dict` parser, and the execution environment.

```mermaid
graph TD
    subgraph "Inference Loop"
        USER["User Message"] --> TEMPLATE["tokenizer.apply_chat_template"]
        TOOLS["Tool Definitions"] --> TEMPLATE
        TEMPLATE --> VLLM["vllm.LLM.generate"]
        VLLM --> RAW_RESP["Raw Model Response"]
    end

    subgraph "Logic Logic Space"
        RAW_RESP --> PARSER["minicpm_tool_parser.fc2dict"]
        PARSER --> MSG_DICT["Message Dictionary"]
        MSG_DICT -- "tool_calls exists" --> EXEC["fake_tool_execute"]
        EXEC --> TOOL_RESP["Tool Response Message"]
        TOOL_RESP --> TEMPLATE
        MSG_DICT -- "no tool_calls" --> FINAL["Final Assistant Response"]
    end

    style VLLM stroke-dasharray: 5 5
    style PARSER stroke-width:4px
```

Sources: [demo/minicpm3/function_call/function_calling.py:85-121](), [demo/minicpm3/function_call/minicpm_tool_parser.py:5]()

## Infinite Context: LLMxMapReduce

MiniCPM 3.0 utilizes the **LLMxMapReduce** framework to handle extremely long documents that exceed the native 32k window. This framework partitions long context into manageable chunks, processes them in parallel (Map), and aggregates the results (Reduce).

### Context Data Flow

```mermaid
graph TD
    INPUT["Long Context Input (+∞ tokens)"] --> SPLIT["Chunking Mechanism"]
    subgraph "Map Phase"
        SPLIT --> CHUNK1["Chunk 1 (32k)"]
        SPLIT --> CHUNK2["Chunk 2 (32k)"]
        SPLIT --> CHUNKN["Chunk N (32k)"]
    end
    subgraph "MiniCPM 3.0 Core"
        CHUNK1 --> INF1["MiniCPM3-4B Inference"]
        CHUNK2 --> INF2["MiniCPM3-4B Inference"]
        CHUNKN --> INFN["MiniCPM3-4B Inference"]
    end
    subgraph "Reduce Phase"
        INF1 --> REDUCER["LLMxMapReduce Aggregator"]
        INF2 --> REDUCER
        INFN --> REDUCER
    end
    REDUCER --> OUTPUT["Final Response"]
```

Sources: [docs/README-minicpm3-en.md:18](), [docs/README-minicpm3-cn.md:18]()

## MiniCPM RAG Suite

The RAG Suite is a collection of models optimized for the Retrieval-Augmented Generation pipeline, leveraging the MiniCPM architecture for efficiency and performance.

### RAG Suite Components

| Component | Code Entity / Model | Role |
| :--- | :--- | :--- |
| **Embedding** | `MiniCPM-Embedding` | Converts text into high-dimensional vectors for retrieval [docs/README-minicpm3-en.md:19](). |
| **Reranker** | `MiniCPM-Reranker` | Refines the order of retrieved documents to improve precision [docs/README-minicpm3-en.md:19](). |
| **Generator** | `MiniCPM3-RAG-LoRA` | A LoRA-adapted MiniCPM3 model specifically trained for open-domain QA [docs/README-minicpm3-en.md:19](). |

### RAG System Architecture

```mermaid
graph LR
    subgraph "Retrieval Space"
        QUERY["User Query"] --> EMB["MiniCPM-Embedding"]
        EMB --> VEC_SEARCH["Vector Database Search"]
        VEC_SEARCH --> DOCS["Top-K Documents"]
    end
    
    subgraph "Re-ranking Space"
        DOCS --> RERANK["MiniCPM-Reranker"]
        RERANK --> REFINED_DOCS["Sorted Documents"]
    end
    
    subgraph "Generation Space"
        REFINED_DOCS --> PROMPT["Prompt Construction"]
        QUERY --> PROMPT
        PROMPT --> RAG_LORA["MiniCPM3-RAG-LoRA"]
        RAG_LORA --> FINAL_ANS["Final Answer"]
    end
```

Sources: [docs/README-minicpm3-en.md:19](), [docs/README-minicpm3-cn.md:19]()

## Comparison with MiniCPM 2.0

MiniCPM 3.0 represents a significant scale-up and feature expansion from the 2.0 series.

| Feature | MiniCPM 2.0 | MiniCPM 3.0 |
| :--- | :--- | :--- |
| **Parameter Count** | 1B / 2B / MoE-8x2B [docs/README-minicpm2-en.md:15-17]() | 4B [docs/README-minicpm3-en.md:13]() |
| **Native Context** | 4k (128k via RoPE scaling) [docs/README-minicpm2-en.md:15]() | 32k (Infinite via LLMxMapReduce) [docs/README-minicpm3-en.md:18]() |
| **Sparsity** | 87.89% (S-1B model) [docs/README-minicpm2-en.md:18]() | Dense Architecture |
| **Tool Use** | Limited | Native Function Calling & Code Interpreter [docs/README-minicpm3-en.md:15]() |

Sources: [docs/README-minicpm2-en.md:14-18](), [docs/README-minicpm3-en.md:13-19]()

---

# Page: MiniCPM 4.0 and 4.1

# MiniCPM 4.0 and 4.1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/minicpm4/128k-niah.png](assets/minicpm4/128k-niah.png)
- [assets/minicpm4/benchmark4.1.png](assets/minicpm4/benchmark4.1.png)
- [assets/minicpm4/efficiency.png](assets/minicpm4/efficiency.png)
- [docs/BitCPM_CANN.pdf](docs/BitCPM_CANN.pdf)
- [docs/MiniCPM_4_Technical_Report.pdf](docs/MiniCPM_4_Technical_Report.pdf)

</details>



This page covers the MiniCPM 4.0 (8B) and 4.1 generations, highlighting the shift toward extreme efficiency through Trainable Sparse Attention, speculative decoding (EAGLE3), the CPM.cu framework, and ternary quantization (BitCPM).

## MiniCPM 4.0 & 4.1 Overview

MiniCPM 4.0 (8B) and its 4.1 update focus on breaking the efficiency-performance trade-off. While MiniCPM 3.0 introduced MLA and function calling, the 4.x series introduces **InfLLM-V2** for sparse attention and **EAGLE3** for speculative decoding to achieve up to 5x inference speedups. The MiniCPM 4.1 generation specifically targets the 8B parameter scale as a flagship for on-device and high-throughput deployment.

### Technical Specifications

| Feature | MiniCPM 4.0 | MiniCPM 4.1 |
| :--- | :--- | :--- |
| **Parameter Count** | 8B | 8B |
| **Attention Mechanism** | Dense-Sparse Switchable (InfLLM-V2) | Trainable Sparse Attention |
| **Context Length** | 128K (LongRoPE) | 128K (LongRoPE) |
| **Speculative Decoding** | EAGLE | EAGLE3 |
| **Quantization** | BitCPM (1.58-bit) | BitCPM (1.58-bit) |
| **Framework Support** | CPM.cu, vLLM, SGLang | CPM.cu, vLLM, SGLang |

Sources: [docs/MiniCPM_4_Technical_Report.pdf:1-25](), [assets/minicpm4/benchmark4.1.png:1-33]()

---

## Core Innovations in MiniCPM 4.1

### 1. Trainable Sparse Attention (InfLLM-V2)
MiniCPM 4.1 utilizes **InfLLM-V2**, a dense-sparse switchable attention mechanism. It allows the model to process 128K contexts while only attending to a fraction of the tokens (<5% for 128K sequences). This is implemented as a "top-k" block-based attention mechanism.

**Key Implementation Details:**
*   **Switchable Nature:** Models can switch between dense and sparse modes without retraining, allowing for flexible deployment depending on context length requirements [docs/MiniCPM_4_Technical_Report.pdf:40-46]().
*   **Memory Efficiency:** Reduces KV cache footprint significantly by only storing or accessing the most relevant "top-k" blocks during the attention computation.

### 2. Speculative Decoding (EAGLE3)
EAGLE3 is a lightweight drafting framework that predicts multiple future tokens in parallel. These draft tokens are then verified by the target MiniCPM4 model in a single forward pass, significantly reducing the number of serial decoding steps.

*   **Acceleration:** Achieves 3x-5x speedup on typical hardware like RTX 4090 [assets/minicpm4/efficiency.png:1-18]().
*   **Performance:** Maintains the exact output distribution of the base model while accelerating generation [docs/MiniCPM_4_Technical_Report.pdf:10-25]().

### 3. BitCPM (Ternary Quantization)
BitCPM implements 1.58-bit ternary quantization, reducing weights to values of $\{-1, 0, 1\}$.
*   **Compression:** Provides massive reduction in parameter bit-width, enabling 8B models to run on mobile devices with limited RAM [docs/BitCPM_CANN.pdf:183-200]().
*   **Efficiency:** Optimized for NPU/CANN architectures to leverage ternary arithmetic for faster matrix multiplications [docs/BitCPM_CANN.pdf:132-152]().

Sources: [docs/MiniCPM_4_Technical_Report.pdf:1-46](), [docs/BitCPM_CANN.pdf:183-201]()

---

## Code Entity Space: Architecture and Data Flow

The following diagrams bridge the natural language concepts of MiniCPM 4.1 to the specific code entities and system behaviors.

### Sparse Attention Execution Flow
This diagram illustrates the logical path during inference when processing long sequences with sparse attention enabled.

```mermaid
graph TD
    subgraph "Inference Entry [CPM.cu / vLLM]"
        A["Input Tokens"] --> B["Context Processing"]
    end

    subgraph "Attention Logic [InfLLM-V2]"
        B --> C{"seq_len > threshold?"}
        C -- "Yes" --> D["Identify Top-K Blocks"]
        C -- "No" --> E["Standard Dense Attention"]
        D --> F["Sparse Attention Kernel"]
    end

    subgraph "KV Management"
        F --> G["Block-wise KV Cache Access"]
        E --> H["Linear KV Cache Access"]
    end

    G --> I["Output Logits"]
    H --> I
```
Sources: [docs/MiniCPM_4_Technical_Report.pdf:40-46](), [assets/minicpm4/128k-niah.png:1-20]()

### Speculative Decoding (EAGLE3) Pipeline
This diagram shows the interaction between the Drafter and the Target model during generation.

```mermaid
graph LR
    subgraph "Drafting Phase [EAGLE3 Drafter]"
        D1["Draft Token T+1"] --> D2["Draft Token T+2"]
        D2 --> D3["Draft Token T+3"]
    end

    subgraph "Verification Phase [MiniCPM4-8B]"
        V1["Parallel Verification"]
        V1 --> V2{"Verification Result"}
    end

    D3 --> V1
    V2 -- "Accept K Tokens" --> NEXT["Update KV Cache & Continue"]
    V2 -- "Reject" --> REGEN["Corrective Generation Step"]

    subgraph "System Entities"
        S1["speculative_decoding_engine"]
        S2["verification_kernel"]
    end
```
Sources: [docs/MiniCPM_4_Technical_Report.pdf:10-25](), [assets/minicpm4/efficiency.png:1-18]()

---

## Benchmarks and Efficiency Metrics

### Inference Speedup and Throughput
MiniCPM 4.1 demonstrates significant performance gains over standard 8B models through the combination of sparse attention and speculative decoding.

| Metric | MiniCPM 4.1 | Standard 8B (Llama-3) | Improvement |
| :--- | :--- | :--- | :--- |
| **Tokens/sec (RTX 4090)** | ~150+ | ~50-60 | ~3.0x |
| **Throughput (128K Context)** | High | Low/OOM | Massive |
| **Memory Footprint (BitCPM)** | ~2.5GB | ~15GB | ~6.0x |

Sources: [assets/minicpm4/efficiency.png:1-18](), [docs/BitCPM_CANN.pdf:183-200]()

### Long Context (128K) Performance
MiniCPM 4.1 maintains high accuracy across its entire 128K context window, as validated by Needle In A Haystack (NIAH) benchmarks.

```mermaid
graph BT
    subgraph "128K NIAH Accuracy"
        direction BT
        A["0k-32k: 100%"]
        B["32k-64k: 99.9%"]
        C["64k-128k: 99.5%"]
    end
```
Sources: [assets/minicpm4/128k-niah.png:1-20](), [docs/MiniCPM_4_Technical_Report.pdf:40-46]()

---

## Technical Report and Frameworks

The **MiniCPM 4 Technical Report** details the transition from MiniCPM 3.0 to 4.0/4.1, emphasizing the "Small Model, Big Capability" philosophy.

*   **CPM.cu Framework:** A custom CUDA-optimized framework designed specifically to support the sparse attention kernels and speculative sampling required for MiniCPM 4.1's peak performance.
*   **Quantization:** Support for both standard AWQ/GPTQ and the specialized BitCPM ternary quantization for deployment on diverse hardware including mobile NPUs and desktop GPUs.

Sources: [docs/MiniCPM_4_Technical_Report.pdf:1-25](), [docs/BitCPM_CANN.pdf:132-152]()

---

# Page: MiniCPM 5.0 (MiniCPM5-1B)

# MiniCPM 5.0 (MiniCPM5-1B)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [assets/minicpm4/bitcpm4-benchmark.png](assets/minicpm4/bitcpm4-benchmark.png)
- [assets/minicpm4/minicpm4.1_speed.png](assets/minicpm4/minicpm4.1_speed.png)
- [assets/minicpm5/public_leaderboard.png](assets/minicpm5/public_leaderboard.png)
- [assets/minicpm5/public_leaderboard_cn.png](assets/minicpm5/public_leaderboard_cn.png)
- [assets/minicpm5/public_leaderboard_en.png](assets/minicpm5/public_leaderboard_en.png)
- [assets/minicpm5/public_leaderboard_radar_cn.png](assets/minicpm5/public_leaderboard_radar_cn.png)
- [assets/minicpm5/public_leaderboard_radar_en.png](assets/minicpm5/public_leaderboard_radar_en.png)
- [assets/minicpm5/rl_gains.png](assets/minicpm5/rl_gains.png)
- [assets/minicpm5/rl_overlong.png](assets/minicpm5/rl_overlong.png)
- [assets/minicpm5/rl_two_stage_overview.png](assets/minicpm5/rl_two_stage_overview.png)
- [assets/minicpm5/training_recipe.png](assets/minicpm5/training_recipe.png)
- [assets/wechat.jpg](assets/wechat.jpg)
- [docs/InfLLM-V2-paper.pdf](docs/InfLLM-V2-paper.pdf)

</details>



MiniCPM5-1B is the flagship 1B-parameter dense Transformer model of the MiniCPM 5.0 series, specifically engineered for on-device deployment and resource-constrained environments [README.md:25-27](). It achieves state-of-the-art (SOTA) performance in the 1B-class across reasoning, knowledge, coding, and agentic tasks, reaching an average score of 42.57 on public leaderboards [README.md:27-29]().

## Technical Overview

MiniCPM5-1B is a dense Transformer model built upon the **UltraData** tiered training pipeline [README.md:15-16, 25](). Its architecture is designed for **Hybrid Reasoning**, allowing the model to function as both a fast assistant and a deliberate reasoner within the same weight set [README.md:31-33]().

### Key Innovations
*   **UltraData Tiered Training**: A sophisticated data selection and training pipeline that prioritizes high-quality tokens, enabling 1B models to achieve performance comparable to much larger models [README.md:15-16]().
*   **Hybrid Reasoning**: Built-in `<think>` chat template support. Users can toggle deliberate reasoning via the `enable_thinking` flag during inference [README.md:31-33]().
*   **On-Policy Distillation (OPD)**: A training technique used to transfer reasoning capabilities from larger models to the 1B parameter space [README.md:62-63]().
*   **Two-Stage RL Training**: A reinforcement learning strategy designed to optimize response quality and control output length [README.md:62-63]().

---

## Hybrid Reasoning Implementation

MiniCPM5-1B supports two distinct operational modes: "Fast Mode" for quick responses and "Thinking Mode" for complex problem solving [README.md:31-33]().

### Data Flow: Think vs. No-Think Modes

The following diagram illustrates how the `enable_thinking` flag routes user prompts through different template paths to the model weights.

**Title: Hybrid Reasoning Logic Flow**
```mermaid
graph TD
    User["User Prompt"] --> Router{"enable_thinking Flag"}
    
    Router -- "False" --> StandardTemplate["Standard Chat Template"]
    Router -- "True" --> ThinkTemplate["&lt;think&gt; Chat Template"]
    
    StandardTemplate --> Model["MiniCPM5-1B Weights"]
    ThinkTemplate --> Model
    
    Model --> Response["Direct Answer"]
    Model --> ChainOfThought["Reasoning Trace + Answer"]

    subgraph "Natural Language Space"
    User
    Response
    ChainOfThought
    end

    subgraph "Code Entity Space"
    Router
    StandardTemplate
    ThinkTemplate
    Model
    end
```
*Sources: [README.md:31-33]()*

---

## Training Pipeline

The MiniCPM5-1B training recipe focuses on maximizing the utility of every parameter through a multi-stage process involving SFT, RL, and OPD [README.md:62-63]().

### Alignment and Distillation Pipeline
The alignment phase utilizes **On-Policy Distillation (OPD)** and reinforcement learning to refine the model's instruction-following and reasoning abilities.

**Title: Alignment and Distillation Pipeline**
```mermaid
graph LR
    subgraph "Data Preparation"
    UD["UltraData Pipeline"] --> SFT_Data["SFT Datasets"]
    end

    subgraph "Training Stages"
    SFT_Data --> SFT["Supervised Fine-Tuning"]
    SFT --> RL_Stage1["RL Stage 1: Knowledge/Reasoning"]
    RL_Stage1 --> OPD["On-Policy Distillation (OPD)"]
    OPD --> RL_Stage2["RL Stage 2: Length/Format Control"]
    end

    subgraph "Model Entities"
    SFT_Model["MiniCPM5-1B-SFT"]
    RL_Model["MiniCPM5-1B (Final)"]
    end

    SFT -.-> SFT_Model
    RL_Stage2 -.-> RL_Model
```
*Sources: [README.md:62-63, 80-82]()*

### Reinforcement Learning (RL) Gains
The two-stage RL process specifically addresses common issues in small models:
1.  **Overlong Responses**: RL Stage 2 penalizes unnecessary verbosity, leading to a significant reduction in overlong response rates [assets/minicpm5/rl_overlong.png:1-10]().
2.  **Reasoning Accuracy**: OPD transfers logic from larger models, boosting scores in Math and Code benchmarks [assets/minicpm5/rl_gains.png:1-10]().

---

## Benchmarks and Performance

MiniCPM5-1B sets a new standard for 1B-class models, particularly in agentic and reasoning tasks [README.md:27-29]().

### Public Leaderboard Results
| Benchmark | MiniCPM5-1B | Strong 1B Competitors |
| :--- | :---: | :---: |
| **Average Score** | **42.57** | 35.61 |
| Agentic Tool Use | **SOTA** | Lower |
| Competition Math | **SOTA** | Lower |
| Coding | **SOTA** | Lower |

*Sources: [README.md:27-29](), [assets/minicpm5/public_leaderboard.png:1-10]()*

### Domain Capabilities
As shown in the radar charts, MiniCPM5-1B's strengths are most visible in:
*   **Agentic Tool Use**: Precise handling of tool-calling sequences [README.md:27]().
*   **Math & Logic**: Superior performance in competition-level mathematics [README.md:27]().
*   **Code Generation**: High-quality code synthesis and debugging [README.md:27]().

---

## Quickstart and Deployment

MiniCPM5-1B is released with broad ecosystem support, including BF16, GGUF, and MLX formats [README.md:76-85]().

### Available Model Variants
| Format | Purpose | File Pointer |
| :--- | :--- | :--- |
| **BF16** | Standard GPU Inference | `openbmb/MiniCPM5-1B` |
| **SFT** | Supervised Fine-tuned only | `openbmb/MiniCPM5-1B-SFT` |
| **Base** | Pre-trained Base Model | `openbmb/MiniCPM5-1B-Base` |
| **GGUF** | `llama.cpp` / On-device | `openbmb/MiniCPM5-1B-GGUF` |
| **MLX** | Apple Silicon Optimization | `openbmb/MiniCPM5-1B-MLX` |

*Sources: [README.md:80-84]()*

### Implementation Example (Hugging Face)
To utilize the thinking mode in the `transformers` library, the `enable_thinking` flag must be set during the generation call [README.md:31-33]().

```python
# Conceptual usage based on documentation
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained("openbmb/MiniCPM5-1B", trust_remote_code=True)
tokenizer = AutoTokenizer.from_pretrained("openbmb/MiniCPM5-1B")

# Enable deliberate reasoning via the chat template
# Setting enable_thinking=True triggers the <think> reasoning path
response = model.chat(tokenizer, "Solve the equation 2x + 5 = 15", enable_thinking=True)
```
*Sources: [README.md:31-33]()*

---
**Sources:**
*   `README.md`: Primary technical highlights, training stages, and model catalog.
*   `README-cn.md`: Chinese documentation providing identical technical specifications.
*   `assets/minicpm5/rl_overlong.png`: Visual evidence of RL length control.
*   `assets/minicpm5/rl_gains.png`: Performance improvement metrics from RL and OPD.
*   `assets/minicpm5/public_leaderboard.png`: Comparative benchmark results.

---

# Page: MiniCPM-SALA

# MiniCPM-SALA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-cn.md](README-cn.md)
- [assets/minicpm_sala/benchmark.png](assets/minicpm_sala/benchmark.png)
- [assets/minicpm_sala/inference_speed_5090.png](assets/minicpm_sala/inference_speed_5090.png)
- [assets/minicpm_sala/inference_speed_a600d.png](assets/minicpm_sala/inference_speed_a600d.png)
- [assets/minicpm_sala/long_text_evaluation.png](assets/minicpm_sala/long_text_evaluation.png)
- [assets/minicpm_sala/ultra_long_text_evaluation.png](assets/minicpm_sala/ultra_long_text_evaluation.png)
- [docs/InfLLM-V2-paper.pdf](docs/InfLLM-V2-paper.pdf)
- [docs/MiniCPM_SALA.pdf](docs/MiniCPM_SALA.pdf)
- [minicpm_sala/README-cn.md](minicpm_sala/README-cn.md)
- [minicpm_sala/README.md](minicpm_sala/README.md)
- [minicpm_sala/finetune/README-cn.md](minicpm_sala/finetune/README-cn.md)

</details>



MiniCPM-SALA (**S**parse **A**ttention and **L**inear **A**ttention) is a hybrid architecture designed for million-token context modeling. It systematically integrates **25% sparse attention** (utilizing InfLLM-v2) with **75% linear attention** (Lightning Attention) [minicpm_sala/README.md:7-9](). By combining the high-fidelity local modeling of sparse attention with the globally efficient recurrent computation of linear attention, MiniCPM-SALA achieves up to a **3.5× inference speedup** in long-context scenarios compared to dense Transformer baselines like Qwen3-8B [minicpm_sala/README.md:11-12]().

## Architectural Overview

The SALA architecture addresses the quadratic complexity of standard self-attention by alternating between two specialized attention mechanisms and employing a hybrid positional encoding scheme.

### Sparse and Linear Attention Hybridization
*   **Sparse Attention (25%):** Uses **InfLLM-v2** to maintain high-fidelity modeling of critical tokens within the context window [minicpm_sala/README.md:7-8]().
*   **Linear Attention (75%):** Utilizes **Lightning Attention** for globally efficient computation, treating the sequence as a recurrent state to reduce KV-cache overhead [minicpm_sala/README.md:7-8]().
*   **HyPE (Hybrid Positional Encoding):** A specialized scheme that ensures the model maintains strong length generalization as it scales to million-token windows [minicpm_sala/README.md:9-10]().

### Methodology: Transformer-to-Hybrid Distillation
MiniCPM-SALA is not trained from scratch. Instead, it uses a distillation recipe:
1.  **Initialization:** The model is initialized from the weights of **MiniCPM-4** [minicpm_sala/README.md:12-13]().
2.  **Structured Decay:** Parameters are adapted to the hybrid structure using decay strategies [minicpm_sala/README.md:12-13]().
3.  **Post-Training Adaptation:** The dense attention capabilities of the parent model are transferred into the sparse-linear hybrid blocks [minicpm_sala/README.md:12-13]().

### Data Flow and Architecture Components

The following diagram illustrates the relationship between the conceptual architecture and the implementation entities.

**Diagram: MiniCPM-SALA Architecture to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language & Logic Space"
        Input["User Million-Token Prompt"]
        Logic["Hybrid Reasoning Logic"]
        Output["Efficient Response"]
    end

    subgraph "Code Entity Space (MiniCPM-SALA)"
        Model["openbmb/MiniCPM-SALA (HuggingFace)"]
        SparseBlock["InfLLM-v2 Sparse Attention Layer"]
        LinearBlock["Lightning Attention Layer"]
        PosEncoding["HyPE (Hybrid Positional Encoding)"]
        Distill["Distillation Recipe (from MiniCPM-4)"]
    end

    Input --> Model
    Model --> PosEncoding
    Model --> SparseBlock
    Model --> LinearBlock
    SparseBlock -.->|"25% Layers"| Logic
    LinearBlock -.->|"75% Layers"| Logic
    Distill -->|"Initial Weights"| Model
    Logic --> Output
```
Sources: [minicpm_sala/README.md:7-13](), [docs/MiniCPM_SALA.pdf:1-48]()

## Performance and Benchmarks

MiniCPM-SALA significantly outperforms dense models in both speed and memory efficiency during long-context processing.

| Metric | Performance |
| :--- | :--- |
| **Inference Speedup** | Up to 3.5× vs Qwen3-8B in long-context [minicpm_sala/README.md:11-12]() |
| **Context Window** | Million-token scale [minicpm_sala/README.md:9-10]() |
| **Hardware Efficiency** | Significant reduction in KV-cache and compute overhead [minicpm_sala/README.md:11-12]() |

### Evaluation Results
The model's capabilities are validated through extensive long-text evaluations and inference speed tests on high-end hardware like NVIDIA A600 and RTX 5090.
*   **Long Text Evaluation:** Preserves accuracy across ultra-long sequences [assets/minicpm_sala/long_text_evaluation.png:1-39]().
*   **Inference Latency:** Demonstrates linear scaling of latency relative to context length compared to the quadratic scaling of standard Transformers [assets/minicpm_sala/inference_speed_5090.png:1-20]().

Sources: [minicpm_sala/README.md:11-12](), [assets/minicpm_sala/long_text_evaluation.png:1-39](), [assets/minicpm_sala/inference_speed_5090.png:1-20]()

## Fine-tuning MiniCPM-SALA

The model supports flexible fine-tuning workflows using either the standard Hugging Face `transformers.Trainer` or the `LLaMA-Factory` toolkit [minicpm_sala/finetune/README-cn.md:3-8]().

### 1. Transformers Trainer Integration
The official `finetune.py` script supports both full-parameter and LoRA fine-tuning using DeepSpeed ZeRO-3 or Accelerate FSDP [minicpm_sala/finetune/README-cn.md:13-16]().

**Diagram: SALA Training Pipeline Mapping**
```mermaid
graph LR
    Dataset["JSON Dataset (ChatML)"] --> Script["finetune.py"]
    subgraph "Distributed Training Engine"
        Script --> DS["DeepSpeed ZeRO-3 (ds_config_zero3.json)"]
        Script --> FSDP["Accelerate FSDP (fsdp_config.yaml)"]
    end
    DS --> SALA["MiniCPM-SALA Checkpoint"]
    FSDP --> SALA
    
    subgraph "Tuning Parameters"
        Full["--finetuning_type full"]
        LoRA["--use_lora (peft-based)"]
    end
    SALA --- Full
    SALA --- LoRA
```
Sources: [minicpm_sala/finetune/README-cn.md:13-25](), [minicpm_sala/finetune/README-cn.md:90-103]()

### 2. LLaMA-Factory Integration
MiniCPM-SALA can be integrated into LLaMA-Factory by registering the model in `dataset_info.json` and using the `cpm4` template [minicpm_sala/finetune/README-cn.md:149-152]().

*   **Template:** `cpm4` [minicpm_sala/finetune/README-cn.md:207]()
*   **Supported Stages:** SFT, KTO, DPO, and Continuous Pre-training [minicpm_sala/finetune/README-cn.md:133-134]()
*   **Execution:** Use `llamafactory-cli train` with a custom YAML configuration [minicpm_sala/finetune/README-cn.md:243]().

### Data Format
The fine-tuning scripts expect a multi-turn conversation format where `loss_mask` is applied to assistant responses to ensure the model only learns from the correct role [minicpm_sala/finetune/README-cn.md:27-30]().

```json
{
  "messages": [
    { "role": "user", "content": "Hello!" },
    { "role": "assistant", "content": "Hi, how can I help you today?" }
  ]
}
```
Sources: [minicpm_sala/finetune/README-cn.md:27-61](), [minicpm_sala/finetune/README-cn.md:131-184](), [minicpm_sala/finetune/README-cn.md:188-233]()

## Deployment and Inference

MiniCPM-SALA is compatible with several high-performance inference backends:
*   **Hugging Face:** Native support via `transformers` for research and individual use [minicpm_sala/README.md:30-31]().
*   **vLLM / SGLang:** Recommended for enterprise deployments requiring high throughput and scalability [minicpm_sala/README.md:31-32]().

Sources: [minicpm_sala/README.md:30-32]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [assets/minicpm4/bitcpm4-benchmark.png](assets/minicpm4/bitcpm4-benchmark.png)
- [assets/minicpm4/minicpm4.1_speed.png](assets/minicpm4/minicpm4.1_speed.png)
- [assets/wechat.jpg](assets/wechat.jpg)
- [docs/InfLLM-V2-paper.pdf](docs/InfLLM-V2-paper.pdf)
- [skills/minicpm5-deploy-transformers/SKILL.md](skills/minicpm5-deploy-transformers/SKILL.md)
- [skills/minicpm5-deploy/SKILL.md](skills/minicpm5-deploy/SKILL.md)

</details>



This document provides a quick start guide for downloading, installing, and running basic inference with MiniCPM models. It covers the essential steps to get up and running with your first MiniCPM model, specifically focusing on the latest flagship, **MiniCPM5-1B**.

## Prerequisites

Before getting started, ensure your environment meets the following requirements:

### System Requirements
- **Python**: 3.10 or higher (recommended for latest `transformers` compatibility).
- **GPU**: NVIDIA GPU (CUDA 12.x or 13.x) is recommended. MiniCPM5-1B also supports CPU-only inference.
- **RAM**: Minimum 8GB RAM for the 1B model; 16GB+ recommended for 8B models.

### Basic Dependencies
Install the core libraries required for inference. For MiniCPM5-1B, it is recommended to use the latest versions of `transformers` and `torch`.

```bash
# Recommended for CUDA 13.x hosts
pip install -U "transformers>=5.6,<6" "torch>=2.11" accelerate

# Fallback for CUDA 12.x hosts
pip install -U "transformers==4.57.3" "torch==2.7.1" accelerate
```

Sources: [skills/minicpm5-deploy-transformers/SKILL.md:22-23]()

---

## Model Selection and Download

MiniCPM offers several model variants optimized for different use cases, from 0.5B to 8B parameters.

### Model Family Overview

```mermaid
graph TB
    subgraph "MiniCPM5 Series (Latest)"
        MiniCPM5_1B["MiniCPM5-1B<br/>openbmb/MiniCPM5-1B"]
        MiniCPM5_SFT["MiniCPM5-1B-SFT<br/>openbmb/MiniCPM5-1B-SFT"]
    end
    
    subgraph "MiniCPM4 & SALA Series"
        MiniCPM_SALA["MiniCPM-SALA<br/>(Million-token Context)"]
        MiniCPM4_8B["MiniCPM4.1-8B<br/>(Sparse Attention)"]
        MiniCPM4_05B["MiniCPM4-0.5B<br/>(Ultra-lightweight)"]
    end
    
    subgraph "Specialized Variants"
        BitCPM4["BitCPM4-1B<br/>(Ternary Quantization)"]
        Eagle["Eagle3<br/>(Speculative Decoding)"]
    end
    
    MiniCPM5_1B --> OnDevice["On-device Deployment"]
    MiniCPM_SALA --> LongContext["Long Context (1M+)"]
    MiniCPM4_8B --> HighPerf["High Performance Reasoning"]
    BitCPM4 --> Efficiency["Extreme Efficiency"]
```

### Quick Model Download
Models are hosted on Hugging Face and ModelScope. They are automatically cached when using the `from_pretrained` method in the code.

| Variant | Hugging Face ID | Key Feature |
| :--- | :--- | :--- |
| **MiniCPM5-1B** | `openbmb/MiniCPM5-1B` | Hybrid Reasoning (`` tags and want a faster, direct response, set `enable_thinking: false` in `chat_template_kwargs` [skills/minicpm5-deploy/SKILL.md:71-71]().
2.  **128K Context**: For long-context models, use `--max-model-len 131072` (vLLM) or `-c 131072` (llama.cpp). These models use `rope_theta=5e6` and do not require rope-scaling [skills/minicpm5-deploy/SKILL.md:78-78]().
3.  **Untied lm_head**: MiniCPM5 uses `tie_word_embeddings=false`. Tools assuming tied defaults may drop the `lm_head`, causing output collapse [skills/minicpm5-deploy/SKILL.md:79-79]().

### Sanity Check
You can verify any OpenAI-compatible server deployment with this `curl` command:

```bash
curl http://localhost:PORT/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
        "model": "MiniCPM5-1B",
        "messages": [{"role":"user","content":"1+1=?"}],
        "temperature": 0.7, "top_p": 0.95, "max_tokens": 64,
        "chat_template_kwargs": {"enable_thinking": false}
    }'
```

Sources: [skills/minicpm5-deploy/SKILL.md:55-71]()

## Next Steps

- **High Throughput**: See [vLLM Integration](./4.2.-vLLM-Integration) for production serving.
- **Mac Optimization**: See [MLX Integration](./4.6.-MLX-Integration) for Apple Silicon.
- **Fine-tuning**: See [LoRA Fine-tuning](./5.2.-LoRA-Fine-tuning) to adapt the model to your data.

Sources: [README.md:33-34]()

---

# Page: Inference and Deployment

# Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/minicpm4/bitcpm4-benchmark.png](assets/minicpm4/bitcpm4-benchmark.png)
- [assets/minicpm4/minicpm4.1_speed.png](assets/minicpm4/minicpm4.1_speed.png)
- [assets/wechat.jpg](assets/wechat.jpg)
- [skills/minicpm5-deploy/SKILL.md](skills/minicpm5-deploy/SKILL.md)

</details>



This page provides comprehensive guidance for deploying and running MiniCPM models across different frameworks and platforms. MiniCPM offers multiple deployment options optimized for various hardware configurations, from edge devices to high-throughput production servers. This guide covers the complete deployment pipeline from model loading to production inference. For information about fine-tuning MiniCPM models, see [Model Fine-tuning](5), and for model quantization, see [Model Quantization](6).

## Model Overview

MiniCPM (Compact Pretrained Model) is a family of efficient large language models that offer strong performance with relatively small parameter counts. The MiniCPM family includes models from 1B to 8B parameters, with versions offering capabilities like hybrid reasoning (think/no-think), long context (128K to 1M tokens), and advanced tool use [README.md:25-52]().

## MiniCPM Model Architecture and Deployment Variants

```mermaid
flowchart TB
    subgraph BaseModels["Base Model Variants"]
        MiniCPM5_1B["MiniCPM5-1B\nDense 1B Transformer"]
        MiniCPM_SALA["MiniCPM-SALA\nSparse-Linear Hybrid (1M Context)"]
        MiniCPM4_8B["MiniCPM4.1-8B\nTrainable Sparse Attention"]
        MiniCPM3_4B["MiniCPM3-4B\nMLA Architecture"]
    end
    
    subgraph QuantizedModels["Quantized & Efficient Variants"]
        BitCPM4_1B["BitCPM4-1B\nTernary Quantization"]
        MiniCPM_S_1B["MiniCPM-S-1B\n87.89% FFN Sparsity"]
        GGUF_MLX["GGUF / MLX\nEdge & Apple Silicon"]
    end
    
    subgraph SpeculativeModels["Acceleration"]
        Eagle3["MiniCPM4.1-8B-Eagle3\nSpeculative Decoding"]
        CPMCU["CPM.cu\nSparse Operator Acceleration"]
    end
    
    BaseModels --> QuantizedModels
    BaseModels --> SpeculativeModels
```

Sources: [README.md:37-64](), [README-cn.md:26-53]()

## Inference Frameworks

MiniCPM models can be used with various inference frameworks, each offering different advantages in terms of performance, hardware requirements, and ease of use. The repository provides specific **Agent Skills** to route users to the correct backend based on their needs [skills/minicpm5-deploy/SKILL.md:1-84]().

### Deployment Framework Architecture

```mermaid
flowchart LR
    subgraph ModelTypes["Model Types"]
        StandardModels["Standard Models\nMiniCPM5-1B, MiniCPM4.1"]
        QuantizedModels["Quantized Models\nGGUF, MLX, GPTQ, AWQ"]
        SpeculativeModels["Speculative Models\nEagle3 variants"]
    end
    
    subgraph InferenceFrameworks["Inference Frameworks"]
        CPMCU["CPM.cu\nSparse Operator Accel"]
        HuggingFace["Transformers\nenable_thinking flag"]
        vLLM["vLLM\nXML Tool Parser\nSpeculative Decoding"]
        SGLang["SGLang\nRadixAttention\nNative minicpm5 parser"]
        LlamaCPP["llama.cpp\nCPU/Edge Optimization"]
        MLX["MLX\nApple Silicon Native"]
    end
    
    subgraph Configuration["Configuration"]
        ChatTemplate["Chat Template\n<think> tag support"]
        ContextWindow["Context Length\n128K - 1M tokens"]
    end
    
    StandardModels --> HuggingFace
    StandardModels --> vLLM
    StandardModels --> SGLang
    QuantizedModels --> LlamaCPP
    QuantizedModels --> MLX
    SpeculativeModels --> vLLM
    
    ChatTemplate --> HuggingFace
    ContextWindow --> vLLM
    ContextWindow --> SGLang
```

The following table compares deployment frameworks with their code entities and optimization features:

| Framework | Core Entities | Optimization Features | Best For | Models Supported |
|-----------|------------------------|----------------------|----------|------------------|
| [Hugging Face Transformers Integration](#4.1) | `AutoModelForCausalLM`, `enable_thinking` | Native think/no-think, chat interface | Prototyping, minimal setup | All (MiniCPM1-5) |
| [vLLM Integration](#4.2) | `LLM`, `minicpm5xml_tool_parser.py` | High throughput, XML tool parsing | Production servers | All + Eagle3 |
| [SGLang Integration](#4.3) | `minicpm5` parser, RadixAttention | Prefix caching, structured generation | Complex workflows | MiniCPM3, MiniCPM5 |
| [CPM.cu Framework](#4.4) | `cpm.cu` kernels | Sparse attention acceleration | Sparse-native models | MiniCPM4, MiniCPM4.1 |
| [llama.cpp Integration](#4.5) | `llama-cli`, GGUF format | CPU optimization, mobile/edge | Low-resource devices | All (via GGUF) |
| [MLX Integration](#4.6) | `mlx_lm.load`, `mlx_lm.generate` | Apple Silicon acceleration | macOS development | MiniCPM5, MiniCPM4 |
| [Ollama and LM Studio](#4.7) | `Modelfile`, `ollama run` | CLI/Daemon, easy management | Local desktop use | GGUF variants |
| [ArcLight Framework](#4.8) | `al-gen`, `al-chat` | Lightweight C/C++, NUMA-aware | CPU/Many-core servers | MiniCPM4 (Q4_0) |

Sources: [README.md:43-46](), [skills/minicpm5-deploy/SKILL.md:30-48](), [tool_parsers/minicpm5xml_tool_parser.py:26-30]()

## Cross-Backend Considerations

### Hybrid Reasoning (Think Mode)
MiniCPM5-1B and MiniCPM4.1 support a built-in `<think>` chat template. This is toggled via the `enable_thinking` flag in the `chat_template_kwargs` [README.md:31-33](). 
- **Think Mode**: Higher quality reasoning, uses `temperature=0.9, top_p=0.95` [skills/minicpm5-deploy/SKILL.md:77-77]().
- **No-Think Mode**: Faster, direct response, uses `temperature=0.7, top_p=0.95` [skills/minicpm5-deploy/SKILL.md:77-77]().

### 128K - 1M Context Window
MiniCPM models support ultra-long context (up to 1M tokens for MiniCPM-SALA). Deployment requires specific configuration:
- **Parameters**: `max_position_embeddings=131072`, `rope_theta=5e6`, no rope-scaling [skills/minicpm5-deploy/SKILL.md:78-78]().
- **Flags**: Use `--max-model-len 131072` (vLLM) or `-c 131072` (llama.cpp) [skills/minicpm5-deploy/SKILL.md:78-78]().

### Tool Calling and XML Parsing
MiniCPM5 utilizes an XML-based tool calling format. For vLLM, the custom `minicpm5xml_tool_parser.py` is used to extract function names and parameters from tags like `<function name="...">` and `<param name="...">` [tool_parsers/minicpm5xml_tool_parser.py:45-50]().

## Deployment Process Flow

```mermaid
sequenceDiagram
    participant User
    participant Router as "Agent Skill Router"
    participant Backend as "Inference Backend"
    participant Model as "MiniCPM Model"
    
    User->>Router: "How do I run MiniCPM5-1B?"
    Router->>Router: Check Hardware (CUDA/Mac/CPU)
    Router->>User: Suggest Skill (e.g., vLLM)
    User->>Backend: Launch with --model_path
    Backend->>Model: Load Weights (Safetensors/GGUF)
    Backend->>User: Expose OpenAI-compatible API
    User->>Backend: POST /v1/chat/completions (enable_thinking=true)
    Backend->>User: Return reasoning + response
```

Sources: [skills/minicpm5-deploy/SKILL.md:8-52](), [tool_parsers/minicpm5xml_tool_parser.py:101-110]()

## Child Pages

- **[Hugging Face Transformers Integration](#4.1)**: Standard GPU/CPU inference with `enable_thinking` support. For details, see [Hugging Face Transformers Integration](#4.1).
- **[vLLM Integration](#4.2)**: High-throughput serving with XML tool calling and speculative decoding. For details, see [vLLM Integration](#4.2).
- **[SGLang Integration](#4.3)**: Optimized structured generation and RadixAttention prefix caching. For details, see [SGLang Integration](#4.3).
- **[CPM.cu Framework](#4.4)**: Native CUDA acceleration for sparse attention models. For details, see [CPM.cu Framework](#4.4).
- **[llama.cpp Integration](#4.5)**: Efficient CPU and edge deployment using GGUF quantization. For details, see [llama.cpp Integration](#4.5).
- **[MLX Integration](#4.6)**: Native Apple Silicon optimization for macOS. For details, see [MLX Integration](#4.6).
- **[Ollama and LM Studio](#4.7)**: Consumer-friendly local deployment with GUI and CLI tools. For details, see [Ollama and LM Studio](#4.7).
- **[ArcLight Framework](#4.8)**: Lightweight C/C++ inference for many-core CPU platforms. For details, see [ArcLight Framework](#4.8).

---

# Page: Hugging Face Transformers Integration

# Hugging Face Transformers Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/minicpm/hf_based_demo.py](demo/minicpm/hf_based_demo.py)
- [demo/minicpm/langchain_demo.py](demo/minicpm/langchain_demo.py)
- [demo/minicpm/mlx_based_demo.py](demo/minicpm/mlx_based_demo.py)
- [demo/minicpm/vllm_based_demo.py](demo/minicpm/vllm_based_demo.py)
- [demo/minicpm3/code_interpreter/code_interpreter.py](demo/minicpm3/code_interpreter/code_interpreter.py)
- [demo/minicpm3/code_interpreter/requirements.txt](demo/minicpm3/code_interpreter/requirements.txt)
- [docs/deployment/transformers.md](docs/deployment/transformers.md)
- [skills/minicpm5-deploy-transformers/SKILL.md](skills/minicpm5-deploy-transformers/SKILL.md)

</details>



MiniCPM models are designed for seamless integration with the Hugging Face `transformers` library. While earlier versions required `trust_remote_code=True`, the latest flagship models like **MiniCPM5-1B** are fully integrated as standard `LlamaForCausalLM` architectures, allowing for direct loading without custom remote modeling code [docs/deployment/transformers.md:1-3]().

## Basic Model Loading and Inference

MiniCPM models can be initialized using the standard `AutoModelForCausalLM` and `AutoTokenizer` classes. The integration supports various precision modes (bfloat16, float16, float32) and device mapping strategies.

### GPU Inference (bfloat16)
For optimal performance on NVIDIA GPUs (Pascal architecture or newer), `bfloat16` is the recommended data type for the MiniCPM5-1B model [docs/deployment/transformers.md:12-24]().

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

model_path = "openbmb/MiniCPM5-1B"
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForCausalLM.from_pretrained(
    model_path,
    torch_dtype=torch.bfloat16,
    device_map="auto",
).eval()
```
Sources: [docs/deployment/transformers.md:14-24](), [skills/minicpm5-deploy-transformers/SKILL.md:28-38]()

### CPU-only Inference
MiniCPM5-1B's small footprint (< 4.5 GB in fp32) allows it to run efficiently on CPUs using `float32`. For CPU latency optimization, it is recommended to disable thinking mode [docs/deployment/transformers.md:45-59](), [docs/deployment/transformers.md:65]().

```python
model = AutoModelForCausalLM.from_pretrained(
    model_path,
    torch_dtype=torch.float32,   # bf16 also works on AVX-512 BF16 / AMX hosts
    device_map="cpu",
).eval()
```
Sources: [docs/deployment/transformers.md:55-59](), [skills/minicpm5-deploy-transformers/SKILL.md:59-60]()

## Chat Interface and Hybrid Reasoning

MiniCPM models utilize the Hugging Face `apply_chat_template` method to handle multi-turn dialogues and special tokens. A key feature in newer models is the **Hybrid Reasoning** (Think/No-think) mode [docs/deployment/transformers.md:80-87]().

### The `enable_thinking` Flag
The `enable_thinking` parameter in `apply_chat_template` controls whether the model generates a "thought trace" before the final answer [docs/deployment/transformers.md:27-30]().

| Mode | `enable_thinking` | Temperature | Top_P | Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Think** | `True` | 0.9 | 0.95 | Hard reasoning, math, coding, multi-step logic |
| **No-think** | `False` | 0.7 | 0.95 | Fast assistant, low-latency chat |

Sources: [docs/deployment/transformers.md:82-87](), [skills/minicpm5-deploy-transformers/SKILL.md:63-66]()

### Data Flow: From Chat Template to Generation
The following diagram illustrates how the `transformers` entities process a user query into a model response.

**Logic Flow: Chat Template to Output**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message: 'Explain GQA'"]
        SystemMsg["System Prompt (Optional)"]
    end

    subgraph "Code Entity Space"
        Messages["messages: List[Dict]"]
        Tokenizer["AutoTokenizer.from_pretrained()"]
        ChatTemplate["tokenizer.apply_chat_template(enable_thinking=True)"]
        Model["AutoModelForCausalLM.from_pretrained()"]
        GenConfig["generation_config.json"]
        Generate["model.generate()"]
    end

    UserMsg --> Messages
    SystemMsg --> Messages
    Messages --> ChatTemplate
    Tokenizer --> ChatTemplate
    ChatTemplate -->|"Input Tensors"| Generate
    Model --> Generate
    GenConfig -.->|"Default Parameters"| Generate
    Generate -->|"Output Tokens"| Decoder["tokenizer.decode()"]
    Decoder --> FinalResp["Final Text Response"]
```
Sources: [docs/deployment/transformers.md:26-42](), [skills/minicpm5-deploy-transformers/SKILL.md:40-56]()

## PEFT and LoRA Adapter Loading

MiniCPM supports Parameter-Efficient Fine-Tuning (PEFT) through the `peft` library. Adapters trained via SFT or LoRA scripts can be loaded onto the base model without architectural surgery [docs/deployment/transformers.md:89-101]().

```python
from peft import PeftModel

base = AutoModelForCausalLM.from_pretrained(
    "openbmb/MiniCPM5-1B",
    torch_dtype=torch.bfloat16,
    device_map="auto",
)
model = PeftModel.from_pretrained(base, "/path/to/adapter_dir").eval()
```
Sources: [docs/deployment/transformers.md:91-99](), [skills/minicpm5-deploy-transformers/SKILL.md:75-77]()

## Implementation Details: Demo and RAG

### Gradio-based Streaming
The codebase includes a Gradio demo (`hf_based_demo.py`) that implements real-time streaming using `TextIteratorStreamer` [demo/minicpm/hf_based_demo.py:7-11](). It supports both text-only MiniCPM and multimodal MiniCPMV models by checking the `model.config.architectures` [demo/minicpm/hf_based_demo.py:39-55]().

### LangChain RAG Pipeline
The `langchain_demo.py` integrates MiniCPM into a Retrieval-Augmented Generation pipeline. It defines a custom `MiniCPM_LLM` class inheriting from `langchain.llms.base.LLM` to wrap the `transformers` inference logic, supporting both `torch` and `vllm` backends [demo/minicpm/langchain_demo.py:115-145]().

**Entity Mapping: RAG Integration**
```mermaid
graph LR
    subgraph "RAG Workflow"
        Retriever["Retriever (BGE Embeddings)"]
        Context["Retrieved Document Context"]
    end

    subgraph "MiniCPM Code Entities"
        CustomLLM["MiniCPM_LLM (langchain_demo.py)"]
        HFModel["AutoModelForCausalLM (torch/vllm)"]
        HFTokenizer["AutoTokenizer"]
        CallMethod["_call(prompt, stop)"]
    end

    Context --> CustomLLM
    CustomLLM --> CallMethod
    CallMethod --> HFTokenizer
    CallMethod --> HFModel
    HFModel -->|"Response"| CustomLLM
```
Sources: [demo/minicpm/langchain_demo.py:115-145](), [demo/minicpm/langchain_demo.py:156-172]()

## Recommended Generation Parameters

For optimal results with MiniCPM models, the following parameters are recommended in `model.generate()`:

- **do_sample**: `True` [docs/deployment/transformers.md:38]()
- **top_p**: `0.95` [docs/deployment/transformers.md:40]()
- **temperature**: `0.9` for reasoning, `0.7` for general chat [docs/deployment/transformers.md:82-85]()
- **repetition_penalty**: Typically `1.02` to avoid loops [demo/minicpm/hf_based_demo.py:87](), [demo/minicpm/langchain_demo.py:84]()
- **max_new_tokens**: Up to `1024` for reasoning tasks [docs/deployment/transformers.md:37]()

Sources: [docs/deployment/transformers.md:82-87](), [skills/minicpm5-deploy-transformers/SKILL.md:63-66](), [demo/minicpm/hf_based_demo.py:80-91]()

---

# Page: vLLM Integration

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deployment/vllm.md](docs/deployment/vllm.md)
- [skills/minicpm5-deploy-mlx/SKILL.md](skills/minicpm5-deploy-mlx/SKILL.md)
- [skills/minicpm5-deploy-sglang/SKILL.md](skills/minicpm5-deploy-sglang/SKILL.md)
- [skills/minicpm5-deploy-vllm/SKILL.md](skills/minicpm5-deploy-vllm/SKILL.md)
- [tool_parsers/minicpm5xml_tool_parser.py](tool_parsers/minicpm5xml_tool_parser.py)

</details>



vLLM is the recommended high-throughput inference engine for production deployment of MiniCPM models. It utilizes PagedAttention to manage KV-cache memory efficiently, significantly increasing throughput compared to standard Transformers implementations.

## Overview of vLLM Integration

vLLM supports MiniCPM models (including MiniCPM-2B, MiniCPM3-4B, and MiniCPM5-1B) natively. For MiniCPM5-1B, vLLM version `0.21` or higher is required for native support without custom kernels [docs/deployment/vllm.md:1-3]().

### System Architecture and Data Flow

The following diagram illustrates the data flow from a client request to the vLLM engine utilizing MiniCPM-specific components like the XML tool parser.

Title: MiniCPM vLLM Serving Architecture
```mermaid
graph TD
    subgraph "ClientSpace"
        [User] -->|"HTTP POST /v1/chat/completions"| [OpenAI_API]
    end

    subgraph "vLLMServerSpace"
        [vllm_serve] --> [Chat_Template]
        [vllm_serve] --> [XML_Parser]
        
        subgraph "CodeEntities"
            [minicpm5xml_tool_parser.py]
            [ChatCompletionRequest]
            [SamplingParams]
        end
        
        [XML_Parser] -.->|"Uses"| [minicpm5xml_tool_parser.py]
        [Chat_Template] -->|"enable_thinking flag"| [LLM_Engine]
        [minicpm5xml_tool_parser.py] -->|"ExtractedToolCallInformation"| [LLM_Engine]
        [LLM_Engine] --> [PagedAttention]
    end

    subgraph "ModelSpace"
        [LLM_Engine] --> [MiniCPM_Weights]
    end

    [OpenAI_API] --> [vllm_serve]
    [MiniCPM_Weights] --> [LLM_Engine]
    [LLM_Engine] -->|"Generated XML"| [minicpm5xml_tool_parser.py]
    [minicpm5xml_tool_parser.py] -->|"JSON Tool Call"| [OpenAI_API]
    [OpenAI_API] --> [User]
```
Sources: [docs/deployment/vllm.md:12-21](), [docs/deployment/vllm.md:80-93](), [tool_parsers/minicpm5xml_tool_parser.py:11-23](), [skills/minicpm5-deploy-vllm/SKILL.md:32-38]()

## Installation

vLLM installation varies based on the host's CUDA driver version:

*   **CUDA 13.x**: `pip install "vllm>=0.21"` [docs/deployment/vllm.md:8]().
*   **CUDA 12.x**: `pip install "vllm==0.10.1.1"` (fallback version) [docs/deployment/vllm.md:9]().

## OpenAI-Compatible Server

vLLM allows MiniCPM models to be served via an OpenAI-compatible API. This is the standard method for production-grade throughput.

### Server Startup
To launch the server for MiniCPM5-1B:
```bash
vllm serve openbmb/MiniCPM5-1B \
    --served-model-name MiniCPM5-1B \
    --dtype bfloat16 \
    --max-model-len 131072 \
    --gpu-memory-utilization 0.85 \
    --port 8000
```
Sources: [docs/deployment/vllm.md:14-21](), [skills/minicpm5-deploy-vllm/SKILL.md:32-38]()

### Memory and Performance Tuning
The following knobs are critical for balancing throughput and stability:

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--max-model-len` | `131072` | Native 128K context. Reduce to `8192` or `32768` to save KV-cache on smaller GPUs [docs/deployment/vllm.md:27](). |
| `--gpu-memory-utilization` | `0.85` | The fraction of GPU memory vLLM will reserve. Lower this on shared GPUs [docs/deployment/vllm.md:28](). |
| `--dtype` | `bfloat16` | Preferred for NVIDIA Ampere+ GPUs. Use `float16` for older hardware [docs/deployment/vllm.md:29](). |
| `--enforce-eager` | Unset | Disables CUDA graphs. Useful if encountering OOM during graph capture on limited VRAM [docs/deployment/vllm.md:30](). |

Common pitfalls include hard errors when `(free / total) < MEM_FRAC` and OOM errors at startup when using the full 128K context on cards with insufficient VRAM [skills/minicpm5-deploy-vllm/SKILL.md:66-67]().

## Chat Completions and "Thinking" Mode

MiniCPM5-1B supports a specialized "thinking" mode for reasoning tasks. This is toggled via `chat_template_kwargs` in the API request [docs/deployment/vllm.md:43]().

| Mode | `enable_thinking` | Recommended `temperature` | Recommended `top_p` |
| :--- | :--- | :--- | :--- |
| **Think** | `true` | 0.9 | 0.95 |
| **No-think** | `false` | 0.7 | 0.95 |

Sources: [docs/deployment/vllm.md:47-50](), [skills/minicpm5-deploy-vllm/SKILL.md:59-62]()

## Tool Calling via XML Parser Plugin

MiniCPM5-1B emits tool calls in an **XML-style** format. Because native support is pending in official vLLM releases (post v0.22.0), the MiniCPM repository provides a bridge parser [docs/deployment/vllm.md:80-84]().

### Loading the Plugin
The parser is located at `tool_parsers/minicpm5xml_tool_parser.py`. It must be loaded using the `--tool-parser-plugin` and `--tool-call-parser` flags [docs/deployment/vllm.md:86-93]().

```bash
vllm serve "${MODEL_PATH}" \
    --enable-auto-tool-choice \
    --tool-parser-plugin /path/to/MiniCPM/tool_parsers/minicpm5xml_tool_parser.py \
    --tool-call-parser minicpm5
```

### Parser Implementation Detail
The `ToolParser` implementation in `minicpm5xml_tool_parser.py` uses regex and `lxml` (or `xml.etree`) to extract function names and parameters from model output [tool_parsers/minicpm5xml_tool_parser.py:45-50](). It handles normalization of model output, such as converting `_TOKENIZER_SPACE` (U+0120) to ASCII spaces [tool_parsers/minicpm5xml_tool_parser.py:56-70]().

Title: XML Tool Parser Logic Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        [RawText] -->|"Contains XML Tags"| [NormalizedText]
    end

    subgraph "CodeEntitySpace"
        [NormalizedText] --> [_FUNC_BLOCK_REGEX]
        [_FUNC_BLOCK_REGEX] --> [_parse_function_block]
        [_parse_function_block] --> [ExtractedToolCallInformation]
        
        subgraph "InternalFunctions"
            [_normalize_model_output]
            [_parse_arguments]
            [_build_tool_maps]
        end
    end
    
    [RawText] -.->|"Processed by"| [_normalize_model_output]
    [_parse_function_block] -.->|"Uses"| [_parse_arguments]
    [_parse_function_block] -.->|"Uses"| [_build_tool_maps]
```
Sources: [tool_parsers/minicpm5xml_tool_parser.py:56-70](), [tool_parsers/minicpm5xml_tool_parser.py:101-110](), [tool_parsers/minicpm5xml_tool_parser.py:126-158](), [tool_parsers/minicpm5xml_tool_parser.py:161-170]()

## Offline / Batched Inference

For non-server workloads, the `vllm.LLM` class provides a Pythonic interface for high-speed batched inference.

```python
from vllm import LLM, SamplingParams

llm = LLM(model="openbmb/MiniCPM5-1B", dtype="bfloat16", max_model_len=131072)
out = llm.chat(
    [[{"role": "user", "content": "Explain GQA in one sentence."}]],
    SamplingParams(temperature=0.9, top_p=0.95, max_tokens=512),
    chat_template_kwargs={"enable_thinking": True},
)
print(out[0].outputs[0].text)
```
Sources: [docs/deployment/vllm.md:68-78]()

## Speculative Decoding

MiniCPM4.1 supports speculative decoding via the **EAGLE3** strategy to accelerate inference. In vLLM, this is typically enabled by specifying a draft model or using the built-in speculative decoding features compatible with the MiniCPM architecture. This technique significantly reduces latency by predicting multiple tokens per step and verifying them in parallel.

Sources: [skills/minicpm5-deploy-vllm/SKILL.md:3](), [docs/deployment/vllm.md:1-3]()

---

# Page: SGLang Integration

# SGLang Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deployment/sglang.md](docs/deployment/sglang.md)
- [skills/minicpm5-deploy-mlx/SKILL.md](skills/minicpm5-deploy-mlx/SKILL.md)
- [skills/minicpm5-deploy-sglang/SKILL.md](skills/minicpm5-deploy-sglang/SKILL.md)
- [skills/minicpm5-deploy-vllm/SKILL.md](skills/minicpm5-deploy-vllm/SKILL.md)

</details>



This page documents how to use MiniCPM models with the SGLang library for high-performance inference. SGLang (Structured Generation Language) is a framework optimized for LLM serving, offering advanced features like RadixAttention prefix caching and native tool-call parsing.

## Overview

SGLang serves MiniCPM models as a standard `LlamaForCausalLM` [docs/deployment/sglang.md:1-3](). For the MiniCPM5 series, it provides a high-concurrency alternative to vLLM, particularly effective for batched evaluation pipelines and complex tool-calling scenarios [skills/minicpm5-deploy-sglang/SKILL.md:6-8]().

### Key Features
*   **RadixAttention Prefix Cache:** Automatically caches and reuses KV caches for shared prefixes, significantly speeding up multi-turn dialogues and few-shot prompting [docs/deployment/sglang.md:1-3]().
*   **Native Tool Calling:** Includes a built-in XML parser for MiniCPM5's specific tool-call format [skills/minicpm5-deploy-sglang/SKILL.md:75-77]().
*   **Engine API:** Support for offline/batched inference without a separate server process [skills/minicpm5-deploy-sglang/SKILL.md:103-105]().
*   **High Throughput:** Optimized for NVIDIA GPUs with support for large context lengths (up to 128K) [skills/minicpm5-deploy-sglang/SKILL.md:14-17]().

### SGLang Data Flow and Code Entities

The following diagram illustrates the interaction between the SGLang runtime components and the MiniCPM model.

**SGLang Architecture for MiniCPM**
```mermaid
flowchart TD
    subgraph "ClientSpace" ["Client Space"]
        User["HTTP Client / curl"]
        PythonAPI["sglang.Engine API"]
    end

    subgraph "SGLangRuntime" ["SGLang Runtime (Code Entity Space)"]
        SRT["sglang.launch_server"]
        Radix["RadixAttention Cache"]
        Parser["minicpm5 Tool Parser"]
        Scheduler["SGLang Scheduler"]
    end

    subgraph "ModelSpace" ["Model Space"]
        HF_Model["LlamaForCausalLM (MiniCPM5-1B)"]
    end

    User -- "v1/chat/completions" --> SRT
    PythonAPI -- "llm.generate()" --> Scheduler
    SRT --> Scheduler
    Scheduler --> Radix
    Radix --> HF_Model
    HF_Model -- "XML Output" --> Parser
    Parser -- "JSON Tool Call" --> User
```
Sources: [docs/deployment/sglang.md:1-3](), [skills/minicpm5-deploy-sglang/SKILL.md:103-116](), [skills/minicpm5-deploy-sglang/SKILL.md:75-77]()

## Installation

To use SGLang with MiniCPM, install the library with the `srt` (SGLang Runtime) extra.

```bash
pip install "sglang[srt]>=0.5.12"          # Requires CUDA 13.x driver
# pip install "sglang==0.5.6.post3"        # Fallback for CUDA 12.x
```
[docs/deployment/sglang.md:5-10]()

### Tool Calling Support
The native `minicpm5` parser was merged into SGLang's `main` branch on 2026-05-22 ([PR #25600](https://github.com/sgl-project/sglang/pull/25600)). If using a pip release older than `v0.5.13`, you must install from source to use `--tool-call-parser minicpm5`:

```bash
pip install "git+https://github.com/sgl-project/sglang.git@main#subdirectory=python"
```
[skills/minicpm5-deploy-sglang/SKILL.md:30-34]()

## Server Deployment

### Recommended Environment Configuration
Set the following environment variables before launching the server to ensure stability and proper context handling:

```bash
export VLLM_WORKER_MULTIPROC_METHOD=spawn
export SGLANG_ALLOW_OVERWRITE_LONGER_CONTEXT_LEN=1
export SGLANG_DISABLE_CUDNN_CHECK=1
```
[skills/minicpm5-deploy-sglang/SKILL.md:36-42]()

### Launching the Server
Use `sglang.launch_server` to start an OpenAI-compatible endpoint.

```bash
python -m sglang.launch_server \
    --model-path openbmb/MiniCPM5-1B \
    --served-model-name MiniCPM5-1B \
    --dtype bfloat16 \
    --context-length 131072 \
    --mem-fraction-static 0.85 \
    --tool-call-parser minicpm5 \
    --host 0.0.0.0 \
    --port 30000
```
[docs/deployment/sglang.md:30-40]()

### Configuration Knobs

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--context-length` | `131072` | The model's native 128K context. Reduce if VRAM is limited. |
| `--mem-fraction-static` | `0.85` | Fraction of GPU memory to reserve for the KV cache. |
| `--dtype` | `bfloat16` | Recommended for Ampere+ GPUs. Use `float16` for older hardware. |
| `--tool-call-parser` | `minicpm5` | Enables native XML to JSON conversion for tool calling. |

Sources: [docs/deployment/sglang.md:42-49](), [skills/minicpm5-deploy-sglang/SKILL.md:12-19]()

## Inference Methods

### Chat Completions
SGLang supports the `chat_template_kwargs` to control MiniCPM5's hybrid reasoning modes (think vs. no-think) [skills/minicpm5-deploy-sglang/SKILL.md:63-70]().

```bash
curl http://localhost:30000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
        "model": "MiniCPM5-1B",
        "messages": [{"role": "user", "content": "1+1=?"}],
        "temperature": 0.7,
        "chat_template_kwargs": {"enable_thinking": false}
    }'
```
[skills/minicpm5-deploy-sglang/SKILL.md:62-71]()

### Tool Calling
When the server is launched with `--tool-call-parser minicpm5`, it automatically parses the model's internal XML tags into the standard OpenAI `tool_calls` format [skills/minicpm5-deploy-sglang/SKILL.md:75-77]().

**Tool Call Request Lifecycle**
```mermaid
sequenceDiagram
    participant C as Client
    participant S as "sglang.launch_server"
    participant M as "LlamaForCausalLM (MiniCPM5-1B)"
    
    C->>S: POST /v1/chat/completions (with tools[])
    S->>M: Prompt + System Tool Template
    M->>S: <tool_call>{"name": "get_weather", ...}</tool_call>
    Note over S: minicpm5 Tool Parser detects XML
    S->>C: JSON response (tool_calls: [...])
```
Sources: [skills/minicpm5-deploy-sglang/SKILL.md:75-101](), [docs/deployment/sglang.md:68-96]()

### Offline Inference (Engine API)
For batch processing or scripts, use the `sgl.Engine` class directly without launching a separate process [skills/minicpm5-deploy-sglang/SKILL.md:103-105]().

```python
import sglang as sgl

llm = sgl.Engine(
    model_path="openbmb/MiniCPM5-1B",
    tp_size=1,
    mem_fraction_static=0.8,
    context_length=131072
)

outputs = llm.generate(
    ["Explain GQA in one sentence."],
    sampling_params={"temperature": 0.9, "max_new_tokens": 1024}
)
print(outputs)
```
[docs/deployment/sglang.md:100-118]()

## Troubleshooting and Limitations

### Common Issues
*   **GLIBCXX Not Found:** If using Conda, the shipped `libstdc++` may be too old. Use `LD_PRELOAD=/lib/x86_64-linux-gnu/libstdc++.so.6` when launching the server [skills/minicpm5-deploy-sglang/SKILL.md:120]().
*   **OOM at Startup:** If loading with 128K context length causes Out-of-Memory, reduce `--context-length` to `32768` or `8192` [skills/minicpm5-deploy-vllm/SKILL.md:67-68]().

### Comparison with vLLM
| Feature | SGLang | vLLM |
| :--- | :--- | :--- |
| **Prefix Caching** | RadixAttention (Native) | Block-based |
| **Tool Calling** | Native `minicpm5` parser | Requires external plugin |
| **Best Use Case** | High-concurrency batching | General production serving |

Sources: [skills/minicpm5-deploy-sglang/SKILL.md:8](), [skills/minicpm5-deploy-vllm/SKILL.md:69-80](), [docs/deployment/sglang.md:1-3]()

---

# Page: CPM.cu Framework

# CPM.cu Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [assets/minicpm4/bitcpm4-benchmark.png](assets/minicpm4/bitcpm4-benchmark.png)
- [assets/minicpm4/minicpm4.1_speed.png](assets/minicpm4/minicpm4.1_speed.png)
- [assets/wechat.jpg](assets/wechat.jpg)
- [docs/InfLLM-V2-paper.pdf](docs/InfLLM-V2-paper.pdf)

</details>



CPM.cu is a lightweight, high-performance CUDA inference framework specifically optimized for the MiniCPM4 model series. It integrates native sparse attention mechanisms, model quantization kernels, and speculative sampling to achieve efficient prefilling and decoding on GPU hardware.

For general MiniCPM model inference using other frameworks, see [Hugging Face Integration](./4.1), [vLLM Integration](./4.2), and [SGLang Integration](./4.3).

## Overview

CPM.cu serves as the recommended inference engine for MiniCPM4 and MiniCPM4.1 models, providing specialized optimizations that fully leverage the efficiency advantages of the native sparse attention architecture. The framework is designed to handle the unique requirements of MiniCPM4's trainable sparse attention and extended context capabilities.

### Framework Architecture

The following diagram bridges the high-level framework components with the specific model entities and configurations defined in the codebase.

**CPM.cu System Mapping**
```mermaid
graph TB
    subgraph "CPM.cu Framework"
        Engine["cpm.cu Engine"]
        SparseAttn["Sparse Attention\nInfLLM-V2 Native Support"]
        Quantization["Model Quantization\nBitCPM & GPTQ Kernels"]
        SpecSampling["Speculative Sampling\nEAGLE3 Support"]
        LongRoPE["LongRoPE Support\nContext Extension"]
    end
    
    subgraph "Model Integration Space"
        MiniCPM4["MiniCPM4 Models\nopenbmb/MiniCPM4.1-8B\nopenbmb/MiniCPM4-0.5B"]
        Config["config.json\nrope_scaling\nsparse_config"]
    end
    
    subgraph "Hardware Layer"
        CUDA["CUDA Runtime"]
        GPU["GPU Memory"]
        Kernels["Custom CUDA Kernels"]
    end
    
    Engine --> SparseAttn
    Engine --> Quantization
    Engine --> SpecSampling
    Engine --> LongRoPE
    
    MiniCPM4 --> Engine
    Config --> Engine
    
    Engine --> CUDA
    CUDA --> GPU
    CUDA --> Kernels
```
Sources: [README.md:40-42](), [README.md:204-230](), [README.md:268-323]()

### Key Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| Sparse Attention | Native InfLLM-V2 implementation for efficient long-context processing | `sparse_config` in model config |
| Model Quantization | BitCPM (Ternary) and GPTQ integration for reduced memory footprint | Automatic detection of quantized models |
| Speculative Sampling | Accelerated token generation through EAGLE3 speculation | `MiniCPM4.1-8B-Eagle3` checkpoint support |
| LongRoPE Support | Context length extension beyond native 32K tokens up to 128K | `rope_scaling` configuration |

Sources: [README.md:40-42](), [README.md:103-113](), [README.md:280-323]()

## Installation and Setup

### Prerequisites

CPM.cu requires CUDA-compatible hardware (Compute Capability 7.0+) and the CUDA toolkit for compilation and execution.

### Installation Process

```bash
git clone https://github.com/OpenBMB/cpm.cu.git --recursive
cd cpm.cu
python3 setup.py install
```

The `--recursive` flag is essential as CPM.cu depends on submodules for specialized CUDA kernel implementations.

### Verification

After installation, verify the framework using the provided test script:

```bash
python3 tests/test_generate.py
```

Sources: [README.md:204-228]()

## Configuration

### Basic Model Configuration

CPM.cu automatically detects MiniCPM4 models and applies appropriate optimizations. The framework reads configuration from the model's `config.json` file.

### LongRoPE Configuration

To enable extended context processing beyond the native 32,768 tokens (e.g., to 128K), modify the `rope_scaling` field in `config.json`. This maps directly to the `longrope` implementation logic within the framework.

**Context Extension Data Flow**
```mermaid
graph LR
    subgraph "Context Extension Logic"
        Native["Native 32K Context"]
        LongRoPE["LongRoPE Scaling"]
        Extended["Extended 128K Context"]
    end
    
    subgraph "Code Entity: config.json"
        RopeScaling["rope_scaling"]
        LongFactor["long_factor[]"]
        ShortFactor["short_factor[]"]
        Type["rope_type: longrope"]
    end
    
    Native --> LongRoPE
    LongRoPE --> Extended
    
    RopeScaling --> LongFactor
    RopeScaling --> ShortFactor
    RopeScaling --> Type
    
    LongFactor --> LongRoPE
    ShortFactor --> LongRoPE
```
Sources: [README.md:210-222](), [README.md:313-323]()

The configuration includes pre-validated factor arrays for stable 128K token processing:
- `rope_type`: Set to `"longrope"` [README.md:316]()
- `long_factor`: Array of 64 scaling factors [README.md:317]()
- `short_factor`: Array of 64 scaling factors [README.md:318]()
- `original_max_position_embeddings`: 32768 [README.md:320]()

### Sparse Attention Configuration

For models supporting InfLLM-V2 sparse attention (like MiniCPM4.1), add the `sparse_config` section to `config.json`:

```json
{
    "sparse_config": {
        "kernel_size": 32,
        "kernel_stride": 16,
        "init_blocks": 1,
        "block_size": 64,
        "window_size": 2048,
        "topk": 64,
        "use_nope": false,
        "dense_len": 8192
    }
}
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `kernel_size` | Size of semantic kernels for sparse indexing | 32 |
| `kernel_stride` | Stride between adjacent kernels | 16 |
| `init_blocks` | Initial blocks for query attention | 1 |
| `block_size` | Key-value block size | 64 |
| `window_size` | Local sliding window size (dense region) | 2048 |
| `topk` | Top-k most relevant blocks per token | 64 |
| `use_nope` | Enable No-Position-Encoding technique for performance | false |
| `dense_len` | Threshold for switching from dense to sparse attention | 8192 |

Sources: [README.md:294-307]()

## Integration with MiniCPM4

### Model Loading and Execution

The CPM.cu pipeline initializes specific kernels based on the configuration detected in the model metadata.

**Model Loading Pipeline**
```mermaid
flowchart TD
    subgraph "Model Loading Pipeline"
        ModelPath["Model Path\nopenbmb/MiniCPM4.1-8B"]
        ConfigLoad["Load config.json"]
        WeightLoad["Load Model Weights"]
        CPMEngine["CPM.cu Engine Initialization"]
    end
    
    subgraph "Optimization Detection"
        SparseCheck["Detect sparse_config"]
        QuantCheck["Detect bitcpm/gptq"]
        RopeCheck["Detect rope_scaling"]
        SpecCheck["Detect Eagle3 Checkpoint"]
    end
    
    subgraph "Runtime Kernels"
        SparseKernel["Sparse Attention Kernels"]
        QuantKernel["Quantization Kernels"]
        RopeKernel["RoPE Extension Kernels"]
        SpecKernel["Speculative Decoding Engine"]
    end
    
    ModelPath --> ConfigLoad
    ConfigLoad --> WeightLoad
    WeightLoad --> CPMEngine
    
    ConfigLoad --> SparseCheck
    ConfigLoad --> QuantCheck
    ConfigLoad --> RopeCheck
    ConfigLoad --> SpecCheck
    
    SparseCheck --> SparseKernel
    QuantCheck --> QuantKernel
    RopeCheck --> RopeKernel
    SpecCheck --> SpecKernel
    
    CPMEngine --> SparseKernel
    CPMEngine --> QuantKernel
    CPMEngine --> RopeKernel
    CPMEngine --> SpecKernel
```
Sources: [README.md:40-42](), [README.md:103-113](), [README.md:204-230]()

### Performance Characteristics

CPM.cu achieves significant performance improvements for MiniCPM4 series models:

- **Generation Speed**: Over 5x generation acceleration on typical edge chips compared to standard Transformers implementations [README.md:41]().
- **Speculative Decoding**: Support for `EAGLE3` allows for further speedups by predicting multiple tokens per step [README.md:40](), [README.md:113]().
- **Long Context**: Optimized memory usage through sparse attention enables processing up to 1M tokens in hybrid architectures like `MiniCPM-SALA` [README.md:39]().

### Supported Model Variants

| Model | Support Level | Optimizations |
|-------|---------------|---------------|
| MiniCPM4.1-8B | Full | Sparse Attention + Eagle3 + LongRoPE |
| MiniCPM4-8B | Full | LongRoPE + Quantization |
| BitCPM4-1B | Quantized | Ternary Quantization + Sparse Attention |
| MiniCPM-SALA | Full | Sparse & Linear Hybrid Attention |

Sources: [README.md:39-41](), [README.md:101-113](), [README.md:119-120]()

## Comparison with Other Frameworks

### Framework Positioning

**Inference Framework Ecosystem**
```mermaid
graph TB
    subgraph "Inference Framework Ecosystem"
        HF["HuggingFace Transformers\nGeneral Purpose"]
        vLLM["vLLM\nHigh Throughput"]
        SGLang["SGLang\nStructured Generation"]
        CPMcu["CPM.cu\nMiniCPM4 Optimized"]
        LlamaCpp["llama.cpp\nEdge Deployment"]
    end
    
    subgraph "Optimization Focus"
        GeneralOpt["General Model Support"]
        ThroughputOpt["Batch Throughput"]
        StructuredOpt["Structured Output"]
        MiniCPMOpt["Sparse + Quantization Specific"]
        EdgeOpt["CPU/GGUF Deployment"]
    end
    
    HF --> GeneralOpt
    vLLM --> ThroughputOpt
    SGLang --> StructuredOpt
    CPMcu --> MiniCPMOpt
    LlamaCpp --> EdgeOpt
```
Sources: [README.md:25-33](), [README.md:52-53](), [README.md:198-230]()

### Unique Advantages

CPM.cu provides specialized optimizations not available in general-purpose frameworks:

1. **Native Sparse Attention**: Direct implementation of InfLLM-V2 algorithms for trainable sparse attention [README.md:40]().
2. **BitCPM Integration**: Seamless support for ternary quantized models such as `BitCPM4-1B` [README.md:119]().
3. **Architecture Synergy**: Specifically tuned for the MiniCPM4 architecture to achieve 5x+ speedups on edge devices [README.md:41]().
4. **Speculative Decoding**: Native support for `EAGLE3` speculative sampling variants [README.md:113]().

Sources: [README.md:25-33](), [README.md:40-41](), [README.md:113](), [README.md:119]()

## Usage Examples

### Basic Inference

The framework can load models directly from HuggingFace or local paths:

```bash
# Run the built-in generation test
python3 tests/test_generate.py --model_path openbmb/MiniCPM4.1-8B
```

### Enabling Speculative Decoding

To use speculative decoding, ensure you have the appropriate Eagle3 checkpoint:

```bash
python3 tests/test_generate.py --model_path openbmb/MiniCPM4.1-8B-Eagle3
```

Sources: [README.md:113](), [README.md:224-230]()

---

# Page: llama.cpp Integration

# llama.cpp Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deployment/llama_cpp.md](docs/deployment/llama_cpp.md)
- [skills/minicpm5-deploy-llama-cpp/SKILL.md](skills/minicpm5-deploy-llama-cpp/SKILL.md)
- [skills/minicpm5-finetune-gguf-lora/SKILL.md](skills/minicpm5-finetune-gguf-lora/SKILL.md)
- [skills/minicpm5-finetune/SKILL.md](skills/minicpm5-finetune/SKILL.md)

</details>



This document covers running quantized MiniCPM models using `llama.cpp` for efficient CPU, edge, and consumer-GPU deployment. `llama.cpp` provides a lightweight inference engine that enables MiniCPM models to run on diverse hardware platforms with minimal dependencies and optimized performance.

## Overview

`llama.cpp` is the recommended path for **CPU / edge / consumer-GPU** deployment. The released GGUF builds run on laptops, single-board computers, Apple Silicon, and Windows systems without requiring a Python environment [docs/deployment/llama_cpp.md:1-4](). 

The integration supports MiniCPM3-4B and the flagship MiniCPM5-1B model. MiniCPM5-1B is particularly optimized for this backend, with GGUF artifacts that work directly with vanilla `llama.cpp` and downstream runtimes like Ollama, LM Studio, and `llama-cpp-python` [docs/deployment/llama_cpp.md:13](), [skills/minicpm5-deploy-llama-cpp/SKILL.md:8]().

```mermaid
graph TD
    subgraph "Model Preparation"
        HF_CKPT["Hugging Face Checkpoint"]
        CONV_PY["convert_hf_to_gguf.py"]
        QUANT_BIN["llama-quantize"]
    end
    
    subgraph "GGUF Artifacts"
        F16_GGUF["F16.gguf (Reference)"]
        Q8_GGUF["Q8_0.gguf (High Quality)"]
        Q4_GGUF["Q4_K_M.gguf (Recommended)"]
    end
    
    subgraph "Execution Layer"
        LCLI["llama-cli (Interactive)"]
        LSERV["llama-server (HTTP)"]
    end

    HF_CKPT --> CONV_PY
    CONV_PY --> F16_GGUF
    F16_GGUF --> QUANT_BIN
    QUANT_BIN --> Q8_GGUF
    QUANT_BIN --> Q4_GGUF
    
    F16_GGUF --> LCLI
    Q8_GGUF --> LCLI
    Q4_GGUF --> LCLI
    
    F16_GGUF --> LSERV
    Q8_GGUF --> LSERV
    Q4_GGUF --> LSERV
```
**llama.cpp Integration Data Flow**

Sources: [docs/deployment/llama_cpp.md:45-70](), [skills/minicpm5-deploy-llama-cpp/SKILL.md:92-97]()

## Artifact Selection and Performance

Official GGUF artifacts for MiniCPM5-1B are available at `openbmb/MiniCPM5-1B-GGUF` [skills/minicpm5-deploy-llama-cpp/SKILL.md:14]().

| Artifact | File Size | RAM Usage | Use Case |
| :--- | :--- | :--- | :--- |
| `MiniCPM5-1B-F16.gguf` | 2.1 GB | ~3 GB | reference quality, uniform CPU/GPU performance [docs/deployment/llama_cpp.md:9](), [skills/minicpm5-deploy-llama-cpp/SKILL.md:82]() |
| `MiniCPM5-1B-Q8_0.gguf` | 1.1 GB | ~2 GB | very small quality drop vs F16, half the disk [docs/deployment/llama_cpp.md:10](), [skills/minicpm5-deploy-llama-cpp/SKILL.md:83]() |
| `MiniCPM5-1B-Q4_K_M.gguf` | 657 MB | ~1.3 GB | **Recommended** for edge/mobile hardware [docs/deployment/llama_cpp.md:11](), [skills/minicpm5-deploy-llama-cpp/SKILL.md:84]() |

Sources: [docs/deployment/llama_cpp.md:7-11](), [skills/minicpm5-deploy-llama-cpp/SKILL.md:78-84]()

## Installation and Setup

### Building from Source
For the most up-to-date support of MiniCPM features, building from source is recommended.

```bash
git clone --depth=1 https://github.com/ggerganov/llama.cpp.git
cd llama.cpp
mkdir build && cd build

# CUDA build for high-throughput (NVIDIA GPUs)
cmake .. -DGGML_CUDA=ON -DCMAKE_BUILD_TYPE=Release
# CPU-only build (for laptops/servers without GPUs)
# cmake .. -DGGML_CUDA=OFF -DCMAKE_BUILD_TYPE=Release

cmake --build . --config Release -j $(nproc) --target llama-cli llama-server llama-quantize
```
Sources: [docs/deployment/llama_cpp.md:49-56](), [skills/minicpm5-deploy-llama-cpp/SKILL.md:30-33]()

## Inference Modes

### Interactive Chat (CLI)
The `llama-cli` tool provides an interactive interface that automatically applies the correct chat template for MiniCPM models [docs/deployment/llama_cpp.md:20-21]().

```bash
llama-cli -m ./MiniCPM5-1B-Q4_K_M.gguf \
    -n 2048 \
    --temp 0.7 \
    --top-p 0.95 \
    -ngl 99 \
    -c 8192
```
*   `-ngl 99`: Offloads all layers to GPU (set to `0` for CPU-only) [skills/minicpm5-deploy-llama-cpp/SKILL.md:16]().
*   `-c 8192`: Context window size. Supports up to `131072` (128K) [skills/minicpm5-deploy-llama-cpp/SKILL.md:17]().

### OpenAI-Compatible Server
`llama-server` hosts a REST API compatible with OpenAI's specification, allowing MiniCPM to be used as a backend for existing applications [docs/deployment/llama_cpp.md:24-27]().

```bash
llama-server -m MiniCPM5-1B-Q4_K_M.gguf --port 8080 -ngl 99 -c 8192 --jinja
```
*   `--jinja`: Enables the server to use the Jinja2 chat template embedded in the GGUF file [docs/deployment/llama_cpp.md:27]().

```mermaid
sequenceDiagram
    participant C as "Client (curl/App)"
    participant S as "llama-server"
    participant E as "Inference Engine"
    
    C->>S: "POST /v1/chat/completions (JSON)"
    S->>S: "Apply Jinja Template"
    S->>E: "Process Prompt (KV Cache)"
    E-->>S: "Generate Tokens"
    S-->>C: "JSON Response (content: ...)"
```
**llama-server Request Lifecycle**

Sources: [docs/deployment/llama_cpp.md:29-36](), [skills/minicpm5-deploy-llama-cpp/SKILL.md:50-56]()

## Generation Parameters

MiniCPM5-1B performance can be tuned based on the desired mode (Reasoning vs. Speed) [docs/deployment/llama_cpp.md:38-44]().

| Mode | `--temp` | `--top-p` | When to use |
| :--- | :--- | :--- | :--- |
| **Think** | 0.9 | 0.95 | reasoning, math, code, multi-step [docs/deployment/llama_cpp.md:42]() |
| **No-think** | 0.7 | 0.95 | fast assistant, latency-bound [docs/deployment/llama_cpp.md:43]() |

Sources: [docs/deployment/llama_cpp.md:40-44](), [skills/minicpm5-deploy-llama-cpp/SKILL.md:71-76]()

## Building Custom GGUF Models

If you have fine-tuned a MiniCPM model or have a custom checkpoint, you can convert it to GGUF using the `convert_hf_to_gguf.py` script provided in the `llama.cpp` repository [docs/deployment/llama_cpp.md:45-48]().

1.  **Convert to FP16 GGUF**:
    ```bash
    python ./convert_hf_to_gguf.py /path/to/hf-checkpoint --outfile ./F16.gguf --outtype f16
    ```
2.  **Quantize**:
    ```bash
    # Quantize to 4-bit (Recommended)
    ./llama-quantize ./F16.gguf ./Q4_K_M.gguf Q4_K_M
    
    # Quantize to 8-bit
    ./llama-quantize ./F16.gguf ./Q8_0.gguf Q8_0
    ```
Sources: [docs/deployment/llama_cpp.md:66-69](), [skills/minicpm5-deploy-llama-cpp/SKILL.md:92-97]()

## GGUF LoRA Adapters

MiniCPM5-1B supports loading LoRA adapters at runtime with `llama.cpp`. This is the primary method for adding custom personas to applications like the **MiniCPM Desk Pet** [skills/minicpm5-finetune-gguf-lora/SKILL.md:8]().

### Conversion Pipeline
PEFT adapters (`adapter_model.safetensors`) must be converted to GGUF format using `convert_lora_to_gguf.py` [skills/minicpm5-finetune-gguf-lora/SKILL.md:12-20]().

```mermaid
graph LR
    subgraph "Training Phase"
        BASE_HF["Base (fp16 HF)"]
        SFT["Fine-tune (Unsloth/LLaMA-Factory)"]
        PEFT_AD["PEFT Adapter (.safetensors)"]
    end

    subgraph "GGUF Conversion"
        CONV_LORA["convert_lora_to_gguf.py"]
        GGUF_AD["Adapter (.gguf)"]
    end

    subgraph "Deployment"
        GGUF_BASE["Base (.gguf)"]
        LSERVER["llama-server --lora"]
    end

    BASE_HF --> SFT
    SFT --> PEFT_AD
    PEFT_AD --> CONV_LORA
    CONV_LORA --> GGUF_AD
    GGUF_AD --> LSERVER
    GGUF_BASE --> LSERVER
```
**GGUF LoRA Conversion and Loading**

### Running with LoRA
To use a converted adapter:
```bash
llama-cli -m MiniCPM5-1B-Q8_0.gguf --lora ./my-adapter.gguf -p "你好"
```
*   **Compatibility**: A GGUF LoRA built from an fp16 adapter is compatible with any quantized base (Q8_0, Q4_K_M) [skills/minicpm5-finetune-gguf-lora/SKILL.md:94-95]().
*   **Base Model Requirement**: During conversion, you must explicitly pass the base model config using `--base` or `--base-model-id` to ensure the adapter math remains valid [skills/minicpm5-finetune-gguf-lora/SKILL.md:58-63]().

Sources: [skills/minicpm5-finetune-gguf-lora/SKILL.md:45-56](), [skills/minicpm5-finetune-gguf-lora/SKILL.md:85-90]()

## Common Pitfalls

*   **CPU Latency**: Using very large context windows (e.g., `-c 131072`) on CPU-only hardware will significantly slow down inference. Reduce to `-c 8192` if high context is not required [skills/minicpm5-deploy-llama-cpp/SKILL.md:88]().
*   **Adapter Loading Issues**: If the output is unchanged after loading a LoRA, ensure the `--base` used during conversion matches the base used during training. PEFT often bakes absolute paths into `adapter_config.json`, which must be overridden during conversion [skills/minicpm5-finetune-gguf-lora/SKILL.md:58-61]().
*   **Platform Optimization**: While `llama.cpp` is versatile, specific platforms have faster alternatives:
    *   **Apple Silicon**: MLX is typically faster [skills/minicpm5-deploy-llama-cpp/SKILL.md:104]().
    *   **High-Throughput NVIDIA**: vLLM is preferred for high-concurrency serving [skills/minicpm5-deploy-llama-cpp/SKILL.md:103]().

Sources: [skills/minicpm5-deploy-llama-cpp/SKILL.md:86-106](), [skills/minicpm5-finetune-gguf-lora/SKILL.md:116-128]()

---

# Page: MLX Integration

# MLX Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/minicpm/hf_based_demo.py](demo/minicpm/hf_based_demo.py)
- [demo/minicpm/langchain_demo.py](demo/minicpm/langchain_demo.py)
- [demo/minicpm/mlx_based_demo.py](demo/minicpm/mlx_based_demo.py)
- [demo/minicpm/vllm_based_demo.py](demo/minicpm/vllm_based_demo.py)
- [demo/minicpm3/code_interpreter/code_interpreter.py](demo/minicpm3/code_interpreter/code_interpreter.py)
- [demo/minicpm3/code_interpreter/requirements.txt](demo/minicpm3/code_interpreter/requirements.txt)
- [docs/deployment/mlx.md](docs/deployment/mlx.md)
- [skills/minicpm5-deploy-mlx/SKILL.md](skills/minicpm5-deploy-mlx/SKILL.md)
- [skills/minicpm5-deploy-sglang/SKILL.md](skills/minicpm5-deploy-sglang/SKILL.md)
- [skills/minicpm5-deploy-vllm/SKILL.md](skills/minicpm5-deploy-vllm/SKILL.md)

</details>



[MLX](https://github.com/ml-explore/mlx) is Apple's on-device tensor framework. For MiniCPM models, specifically MiniCPM5-1B, it is the recommended path on Apple Silicon (M1–M4) to achieve the highest throughput while remaining within a single Python process. This integration avoids the complexity of separate servers or the `llama.cpp` build chain.

## Inference with mlx-lm

The `mlx-lm` library provides a streamlined interface for running MiniCPM models. It handles model loading, quantization, and generation with specific optimizations for Apple hardware.

### Quick Start
To run the official pre-converted 4-bit quantized MiniCPM5-1B model:

```bash
pip install "mlx-lm>=0.31"

mlx_lm.generate --model openbmb/MiniCPM5-1B-MLX \
    --prompt "<|im_start|>user
1+1=?<|im_end|>
<|im_start|>assistant
" \
    --max-tokens 200 --temp 0.7 --top-p 0.95
```
Sources: [docs/deployment/mlx.md:7-18](), [skills/minicpm5-deploy-mlx/SKILL.md:22-35]()

### Streaming Python API
For interactive applications, the `stream_generate` function allows for real-time token output.

```python
from mlx_lm import load, stream_generate

model, tk = load("./minicpm5-mlx-q4")

prompt = (
    "<|im_start|>user\n"
    "用一句话解释什么是 GQA。<|im_end|>\n"
    "<|im_start|>assistant\n"
)

for resp in stream_generate(
    model, tk, prompt=prompt, max_tokens=512,
    sampler=None,                    # default temp/top_p
):
    print(resp.text, end="", flush=True)
```
Sources: [docs/deployment/mlx.md:60-77]()

### OpenAI-Compatible Server
`mlx-lm` also includes a built-in server to provide an OpenAI-compatible REST API locally on macOS.

```bash
mlx_lm.server --model openbmb/MiniCPM5-1B-MLX --host 127.0.0.1 --port 8000
```
Sources: [skills/minicpm5-deploy-mlx/SKILL.md:57-69]()

## Model Conversion and Quantization

Users can convert their own Hugging Face (HF) checkpoints to MLX format using `mlx_lm.convert`. This supports both full precision (bf16) and 4-bit affine quantization.

### Conversion Workflow

The following diagram illustrates the transformation of standard Hugging Face weights into MLX-optimized artifacts.

**MLX Conversion Pipeline**
```mermaid
graph LR
    subgraph "InputSpace"
        HF_CKPT["HF FP16/BF16 Checkpoint"]
    end

    subgraph "mlx_lm.convert_Process"
        CONV_BF16["--mlx-path (BF16 Master)"]
        CONV_Q4["-q --q-bits 4 (Quantized)"]
    end

    subgraph "OutputArtifacts"
        MLX_WEIGHTS["weights.safetensors"]
        MLX_CONFIG["config.json (quantization:affine)"]
    end

    HF_CKPT --> CONV_BF16
    HF_CKPT --> CONV_Q4
    CONV_BF16 --> MLX_WEIGHTS
    CONV_Q4 --> MLX_WEIGHTS
    CONV_Q4 --> MLX_CONFIG
```

The 4-bit quantization process typically results in approximately 4.5 bits per weight. This "overshoot" occurs because `embed_tokens` and `lm_head` are preserved in higher precision to maintain quality on the model's untied vocabulary head.

Sources: [docs/deployment/mlx.md:22-34](), [skills/minicpm5-deploy-mlx/SKILL.md:37-51]()

## Technical Implementation Details

### EOS Token Handling
MiniCPM uses `<|im_end|>` (token ID `130073`) to signal the end of a turn. In `mlx-lm` version 0.31 and above, the framework correctly parses the `eos_token_id` list from `generation_config.json` (typically `[1, 130073]`). This ensures the model stops automatically at the end of a turn without requiring manual `--extra-eos-token` flags. Older versions of `mlx-lm` may run past the turn boundary because they only stop at the default `</s>` (ID 1).

Sources: [docs/deployment/mlx.md:79-80](), [docs/deployment/mlx.md:92-94](), [skills/minicpm5-deploy-mlx/SKILL.md:71-74]()

### Recommended Sampling Modes
MiniCPM5-1B supports two primary modes based on sampling parameters:

| Mode | `--temp` | `--top-p` | Use Case |
| :--- | :--- | :--- | :--- |
| **Think** | 0.9 | 0.95 | Reasoning, math, code (model auto-emits `<think>` block) |
| **No-think** | 0.7 | 0.95 | Fast assistant, latency-sensitive tasks |

Sources: [docs/deployment/mlx.md:81-89](), [skills/minicpm5-deploy-vllm/SKILL.md:57-62]()

## MLX Fine-tuning and Demo Architecture

The repository provides specialized scripts for running MiniCPM on MLX, bridging the gap between high-level user prompts and low-level MLX operations.

### Data Flow: Chat Demo to MLX Core

This diagram maps the interaction between the Gradio-based demo and the underlying `mlx_lm` entities.

**MLX Inference Data Flow**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        USER_PROMPT["'1+1=?'"]
        CHAT_HIST["messages: List[Dict]"]
    end

    subgraph "CodeEntitySpace"
        DEMO["demo/minicpm/mlx_based_demo.py"]
        JINJA["jinja2.Template (chat_template)"]
        MLX_LOAD["mlx_lm.load()"]
        MLX_GEN["mlx_lm.generate()"]
        MLX_MODEL["mlx_lm.models.Model"]
    end

    USER_PROMPT --> DEMO
    DEMO --> CHAT_HIST
    CHAT_HIST --> JINJA
    JINJA --> |"Rendered Prompt"| MLX_GEN
    MLX_LOAD --> |"Returns"| MLX_MODEL
    MLX_MODEL --> MLX_GEN
    MLX_GEN --> |"Response Text"| USER_PROMPT
```

### Key Components in Demo
*   **`load`**: Loads the MLX model and tokenizer. In `mlx_based_demo.py`, it targets `mlx-community/MiniCPM-2B-sft-bf16-llama-format-mlx`. [demo/minicpm/mlx_based_demo.py:25-25]()
*   **`chat_template`**: A Jinja2 template used to format the conversation into the specific `<用户>...<AI>` format required by MiniCPM-2B. [demo/minicpm/mlx_based_demo.py:29-30]()
*   **`generate`**: The core MLX inference function that takes the rendered prompt and produces the model's response. [demo/minicpm/mlx_based_demo.py:37-37]()

Sources: [demo/minicpm/mlx_based_demo.py:21-42]()

## Summary of Deployment Options on Apple Silicon

| Feature | `mlx-lm` | `llama.cpp` (Metal) |
| :--- | :--- | :--- |
| **Primary Goal** | Native Python Throughput | C++ Portability |
| **Setup Complexity** | Low (`pip install`) | Medium (Build chain) |
| **Quantization** | 4-bit Affine | GGUF (Q4_K_M, etc.) |
| **Best For** | Developers, Data Scientists | End-user Apps, Desktop GUIs |

Sources: [docs/deployment/mlx.md:1-4](), [skills/minicpm5-deploy-mlx/SKILL.md:76-80](), [skills/minicpm5-deploy-vllm/SKILL.md:84-88]()

---

# Page: Ollama and LM Studio

# Ollama and LM Studio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deployment/arclight.md](docs/deployment/arclight.md)
- [docs/deployment/lmstudio.md](docs/deployment/lmstudio.md)
- [docs/deployment/ollama.md](docs/deployment/ollama.md)
- [skills/minicpm5-deploy-lmstudio/SKILL.md](skills/minicpm5-deploy-lmstudio/SKILL.md)
- [skills/minicpm5-deploy-ollama/SKILL.md](skills/minicpm5-deploy-ollama/SKILL.md)

</details>



This page covers consumer-friendly deployment options for MiniCPM models, specifically focusing on **Ollama** for CLI/daemon-based local inference and **LM Studio** for GUI-based desktop deployment. These options prioritize ease of use, providing no-code or low-code environments for running MiniCPM5-1B and other variants on local hardware.

## 1. Ollama Deployment

Ollama provides a simplified path for running MiniCPM models on laptops and desktops without requiring a Python environment or the CUDA toolkit [docs/deployment/ollama.md:1-3](). It operates as a background daemon (`ollama serve`) and a command-line interface (`ollama run`) [docs/deployment/ollama.md:11-41]().

### 1.1 Modelfile Configuration
Ollama uses a `Modelfile` to define model behavior, including the base GGUF artifact, chat templates, and sampling parameters. For MiniCPM5, the `Modelfile` must specify the `<|im_start|>` and `<|im_end|>` tokens to match the release tokenizer [skills/minicpm5-deploy-ollama/SKILL.md:40-50]().

**Implementation Flow: Modelfile to Local Model**
The following diagram illustrates how the `Modelfile` configuration is processed by the Ollama CLI to create a local inference-ready entity.

| Feature | Code Entity / Value | Source |
| :--- | :--- | :--- |
| **Base Model** | `FROM ./MiniCPM5-1B-Q4_K_M.gguf` | [docs/deployment/ollama.md:19]() |
| **Chat Template** | `TEMPLATE """{{- if .Messages -}}..."""` | [docs/deployment/ollama.md:22-28]() |
| **Stop Tokens** | `PARAMETER stop "<|im_end|>"` | [docs/deployment/ollama.md:31]() |
| **Context Window** | `PARAMETER num_ctx 8192` | [docs/deployment/ollama.md:37]() |

### 1.2 Data Flow: Ollama CLI and API
Ollama supports both a native API and an OpenAI-compatible REST endpoint.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt: '1+1=?'"]
    end

    subgraph "Ollama Entity Space"
        OllamaCLI["'ollama run' (CLI)"]
        OllamaDaemon["'ollama serve' (Daemon)"]
        Modelfile["'Modelfile' (Config)"]
        GGUF["'MiniCPM5-1B-Q4_K_M.gguf'"]
        
        OllamaCLI --> OllamaDaemon
        OllamaDaemon --> Modelfile
        Modelfile --> GGUF
    end

    UserPrompt --> OllamaCLI
    OllamaDaemon -->|"HTTP 11434/v1"| OpenAI_API["OpenAI-Compatible API"]
```
Sources: [docs/deployment/ollama.md:11-64](), [skills/minicpm5-deploy-ollama/SKILL.md:27-41]()

### 1.3 Think vs. No-think Modes
MiniCPM5-1B supports hybrid reasoning. By default, the provided `Modelfile` is tuned for **no-think** mode using a temperature of `0.7` [docs/deployment/ollama.md:35](). 

To enable **think** mode:
1.  **CLI Override**: Use `ollama run minicpm5-1b --temperature 0.9 --top-p 0.95` [docs/deployment/ollama.md:82]().
2.  **Raw API Injection**: Force the auto-injected `` block, the runtime automatically populates the `reasoning_content` field in the OpenAI-compatible response [docs/deployment/lmstudio.md:107-110]().

```mermaid
graph LR
    subgraph "LM Studio Entity Space"
        MLX_Runtime["'mlx-llm' Runtime"]
        GGUF_Runtime["'llama.cpp' Runtime"]
        LMS_CLI["'lms' CLI"]
    end

    subgraph "Data Output"
        OpenAI_Resp["OpenAI-Compatible JSON"]
        ReasoningField["'reasoning_content'"]
        ContentField["'content'"]
    end

    MLX_Runtime --> OpenAI_Resp
    OpenAI_Resp --> ReasoningField
    OpenAI_Resp --> ContentField
    GGUF_Runtime -->|"Inline \n\n` in the message history [skills/minicpm5-deploy-lmstudio/SKILL.md:82-92]().

Sources: [docs/deployment/lmstudio.md:139-143](), [skills/minicpm5-deploy-lmstudio/SKILL.md:80-92]()

## 3. Quantization Selection
Both Ollama and LM Studio (GGUF) utilize the same quantization levels for MiniCPM5-1B.

| Quantization | Disk Footprint | RAM Usage (8K ctx) | Recommended Use Case |
| :--- | :--- | :--- | :--- |
| **F16** | 2.1 GB | ~3 GB | Reference/High Precision [docs/deployment/ollama.md:48]() |
| **Q8_0** | 1.1 GB | ~2 GB | High quality, near F16 [docs/deployment/ollama.md:49]() |
| **Q4_K_M** | **657 MB** | **~1.3 GB** | **Default for laptops** [docs/deployment/ollama.md:50]() |

Sources: [docs/deployment/ollama.md:46-50](), [skills/minicpm5-deploy-lmstudio/SKILL.md:12-20]()

---

# Page: ArcLight Framework

# ArcLight Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deployment/arclight.md](docs/deployment/arclight.md)
- [docs/deployment/lmstudio.md](docs/deployment/lmstudio.md)
- [skills/minicpm5-deploy-arclight/SKILL.md](skills/minicpm5-deploy-arclight/SKILL.md)

</details>



ArcLight is a lightweight C/C++ large language model (LLM) inference framework specifically engineered for unified-memory systems [docs/deployment/arclight.md:1-3](). Unlike traditional GPU-centric frameworks, ArcLight focuses on optimizing inference for many-core CPU platforms and cross-NUMA (Non-Uniform Memory Access) tensor parallelism [docs/deployment/arclight.md:3-5](). It provides a high-performance alternative for deployment on ARM and x86 architectures where high-end GPUs are unavailable [docs/deployment/arclight.md:5-6]().

### System Architecture and Data Flow

ArcLight utilizes the `nnml` backend to execute kernels across different CPU architectures [docs/deployment/arclight.md:25-26](). The framework is designed to handle model weights, activations, and KV caches through dedicated memory buffers that can be manually tuned for specific hardware constraints [skills/minicpm5-deploy-arclight/SKILL.md:120-131]().

#### ArcLight Inference Pipeline
The following diagram illustrates the data flow from a GGUF model file through the ArcLight CLI tools to the hardware-specific backends.

```mermaid
graph TD
    subgraph "Input Layer"
        "GGUF_Model"["GGUF Model File (Q4_0, Q8_0, F16)"]
        "User_Prompt"["User Prompt / CLI Args"]
    end

    subgraph "ArcLight CLI Tools"
        "al_gen"["al-gen (One-shot)"]
        "al_chat"["al-chat (Interactive)"]
        "al_ppl"["al-ppl (Perplexity)"]
    end

    subgraph "Core Framework"
        "Model_Loader"["Model Loader (GGUF Parser)"]
        "Memory_Manager"["Memory Manager (w_gb, a_gb, kv_gb)"]
        "NUMA_Controller"["NUMA Controller (none/tp/pp)"]
    end

    subgraph "Compute Backends (nnml)"
        "X86_Backend"["X86 SIMD Kernels"]
        "NEON_Backend"["ARM NEON Kernels"]
        "Generic_Backend"["Generic C++ Kernels"]
    end

    "GGUF_Model" --> "Model_Loader"
    "User_Prompt" --> "al_gen" & "al_chat" & "al_ppl"
    "al_gen" & "al_chat" & "al_ppl" --> "Model_Loader"
    "Model_Loader" --> "Memory_Manager"
    "Memory_Manager" --> "NUMA_Controller"
    "NUMA_Controller" --> "X86_Backend" & "NEON_Backend" & "Generic_Backend"
```
**Sources:** [docs/deployment/arclight.md:23-41](), [docs/deployment/arclight.md:81-88](), [skills/minicpm5-deploy-arclight/SKILL.md:133-140]()

### Building from Source

ArcLight requires a C++17-capable toolchain [docs/deployment/arclight.md:65-66](). The build system uses CMake and allows for explicit backend selection via the `ARCLIGHT_BACKEND` flag [docs/deployment/arclight.md:50-54]().

| Backend Flag | Target Architecture | Meaning |
| :--- | :--- | :--- |
| `AUTO` | Automatic detection | Select the backend from the target CPU architecture (Recommended) [docs/deployment/arclight.md:59-60]() |
| `X86` | x86 Platforms | Enable the x86 backend explicitly [docs/deployment/arclight.md:60-61]() |
| `NEON` | ARM Platforms | Enable the ARM NEON backend explicitly [docs/deployment/arclight.md:61-62]() |
| `NONE` | Generic | Build without architecture-specific backend code [docs/deployment/arclight.md:62-63]() |

**Build Commands (Linux/ARM):**
```bash
git clone https://github.com/OpenBMB/ArcLight.git
cd ArcLight
cmake -B build -DARCLIGHT_BACKEND=AUTO
cmake --build build --config Release -j 32
```
[docs/deployment/arclight.md:47-51]()

**Windows Support:**
ArcLight supports basic Windows builds using MSVC, typically emitting executables under `build\bin` [docs/deployment/arclight.md:67-77]().

**Sources:** [docs/deployment/arclight.md:44-77](), [skills/minicpm5-deploy-arclight/SKILL.md:18-33]()

### Model Preparation (GGUF Requirements)

ArcLight's `nnml` backend is highly specific regarding supported tensor types. While it uses the standard GGUF format, it does not support all quantization types available in `llama.cpp` [docs/deployment/arclight.md:25-26]().

*   **Supported Types:** `f32`, `f16`, `q4_0`, `q8_0`, `q6_K`, `q8_K` (defined in `nnml/src/ops/types.cpp`) [docs/deployment/arclight.md:25-26]().
*   **Unsupported Types:** Popular quants like `Q4_K_M` will fail to load [skills/minicpm5-deploy-arclight/SKILL.md:36-37]().

Since the official `openbmb/MiniCPM5-1B-GGUF` repo publishes `F16`, `Q8_0`, and `Q4_K_M`, the `Q4_0` variant is often missing [docs/deployment/arclight.md:27-28](). Users must quantize it manually from the `F16` source:

```bash
huggingface-cli download openbmb/MiniCPM5-1B-GGUF MiniCPM5-1B-F16.gguf --local-dir .
llama-quantize ./MiniCPM5-1B-F16.gguf ./MiniCPM5-1B-Q4_0.gguf Q4_0
```
[docs/deployment/arclight.md:30-32]()

**Sources:** [docs/deployment/arclight.md:23-41](), [skills/minicpm5-deploy-arclight/SKILL.md:34-45]()

### NUMA and Tensor Parallelism

ArcLight's primary performance advantage on many-core systems comes from its NUMA-aware execution modes [docs/deployment/arclight.md:137-139]().

| Mode (`--numa`) | Nodes (`--nodes`) | Description |
| :--- | :--- | :--- |
| `none` | `1` | Single-node mode. Required for basic correctness checks [docs/deployment/arclight.md:144-145](). |
| `tp` | `N > 1` | Tensor Parallelism. Distributes computation across NUMA nodes. `N` must be a power of 2 [docs/deployment/arclight.md:145-146](). |
| `pp` | N/A | Pipeline Parallelism. Reserved for future implementation; currently not functional [docs/deployment/arclight.md:146-147](). |

#### Code Entity Mapping: NUMA Execution
The following diagram maps CLI parameters to the internal logic of the framework's execution engine.

```mermaid
graph LR
    subgraph "CLI Parameters"
        "numa_flag"["--numa [none|tp]"]
        "nodes_flag"["--nodes [N]"]
        "threads_flag"["--threads [T]"]
    end

    subgraph "Execution Engine Logic"
        "Validator"["Validation: nodes==1 if numa==none"]
        "TP_Splitter"["Tensor Parallel Splitter: T / N"]
        "NUMA_Binder"["Thread-to-Core Binding"]
    end

    subgraph "Hardware Resources"
        "Node_0"["NUMA Node 0"]
        "Node_1"["NUMA Node 1"]
        "Node_N"["NUMA Node N"]
    end

    "numa_flag" --> "Validator"
    "nodes_flag" --> "Validator"
    "Validator" --> "TP_Splitter"
    "threads_flag" --> "TP_Splitter"
    "TP_Splitter" --> "NUMA_Binder"
    "NUMA_Binder" --> "Node_0" & "Node_1" & "Node_N"
```
**Sources:** [docs/deployment/arclight.md:137-160](), [skills/minicpm5-deploy-arclight/SKILL.md:112-118](), [skills/minicpm5-deploy-arclight/SKILL.md:162-168]()

### Command-Line Tools

ArcLight provides three primary binaries for different inference tasks:

1.  **`al-gen`**: Used for one-shot text generation. It accepts a `--prompt` and generates a response up to `--max_gen` tokens [docs/deployment/arclight.md:89-99]().
2.  **`al-chat`**: An interactive session manager. It supports conversation history and can be interrupted using `Ctrl+C` to print performance profiles [docs/deployment/arclight.md:112-123]().
3.  **`al-ppl`**: A tool for calculating the perplexity of a given text string against the loaded model [docs/deployment/arclight.md:125-135]().

### Resource Management and Troubleshooting

The framework allows manual allocation of memory pools to prevent fragmentation and ensure stability for large models or long contexts [skills/minicpm5-deploy-arclight/SKILL.md:120-131]().

| Argument | Purpose | Recommended Tuning |
| :--- | :--- | :--- |
| `--w_gb` | Weight buffer size | Increase for larger parameter counts [docs/deployment/arclight.md:169-170](). |
| `--kv_gb` | KV cache size | Increase for longer `--max_length` [docs/deployment/arclight.md:168-169](). |
| `--a_gb` | Activation buffer | Increase if allocation fails during forward pass [docs/deployment/arclight.md:190-192](). |
| `--work_gb` | Temporary workspace | Increase if complex kernels run out of scratch space [skills/minicpm5-deploy-arclight/SKILL.md:138-140](). |

**Common Issues:**
*   **Immediate Abort:** Often caused by setting `--numa none` with `--nodes` greater than 1 [docs/deployment/arclight.md:174-177]().
*   **Loading Failure:** Usually indicates an unsupported GGUF quantization (e.g., trying to load `Q4_K_M`) [skills/minicpm5-deploy-arclight/SKILL.md:165-166]().
*   **Poor Throughput:** Often related to incorrect thread-to-node division. Ensure `--threads` is evenly divisible by `--nodes` [docs/deployment/arclight.md:149-150](). Use `--print_binding 1 --print_perf 1` for diagnostics [skills/minicpm5-deploy-arclight/SKILL.md:167-168]().

**Sources:** [docs/deployment/arclight.md:161-193](), [skills/minicpm5-deploy-arclight/SKILL.md:120-141](), [skills/minicpm5-deploy-arclight/SKILL.md:160-168]()

---

# Page: Model Fine-tuning

# Model Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/README.md](finetune/README.md)
- [finetune/README_en.md](finetune/README_en.md)
- [finetune/finetune.py](finetune/finetune.py)
- [finetune/lora_finetune.ipynb](finetune/lora_finetune.ipynb)
- [finetune/lora_finetune.sh](finetune/lora_finetune.sh)

</details>



This document covers the fine-tuning capabilities and infrastructure for MiniCPM models, including supervised fine-tuning (SFT), parameter-efficient methods like LoRA, and quantized fine-tuning approaches. The fine-tuning system supports both full parameter updates and efficient adaptation techniques across different hardware configurations.

For information about inference deployment, see [Inference and Deployment](#4). For quantization techniques, see [Model Quantization](#6).

## Fine-tuning System Architecture

The MiniCPM fine-tuning system is built around a modular architecture that supports multiple training paradigms and hardware configurations.

```mermaid
graph TB
    subgraph "Data Processing"
        DataLoader["SupervisedDataset"]
        ChatFormat["ChatML Format"]
        TokenProcessor["preprocessing()"]
    end
    
    subgraph "Model Loading"
        ModelLoader["load_model_and_tokenizer()"]
        AutoModel["AutoModelForCausalLM"]
        AutoTokenizer["AutoTokenizer"]
    end
    
    subgraph "Training Methods"
        SFT["Full Parameter SFT"]
        LoRA["LoRA Fine-tuning"]
        QLoRA["QLoRA (4-bit)"]
    end
    
    subgraph "Training Infrastructure"
        HFTrainer["transformers.Trainer"]
        DeepSpeed["DeepSpeed ZeRO"]
        PEFT["peft.LoraConfig"]
        BitsAndBytes["BitsAndBytesConfig"]
    end
    
    DataLoader --> TokenProcessor
    ChatFormat --> DataLoader
    
    ModelLoader --> AutoModel
    ModelLoader --> AutoTokenizer
    
    AutoModel --> SFT
    AutoModel --> LoRA
    AutoModel --> QLoRA
    
    SFT --> HFTrainer
    LoRA --> PEFT
    QLoRA --> BitsAndBytes
    
    HFTrainer --> DeepSpeed
    PEFT --> HFTrainer
    BitsAndBytes --> PEFT
```

Sources: [finetune/finetune.py:49-133](), [finetune/finetune.py:138-201](), [finetune/README_en.md:1-90]()

## Core Components

### Dataset Processing

The `SupervisedDataset` class handles the conversion of multi-turn conversations into training-ready format with proper masking for different roles. It loads data from JSON files and applies role-based logic to determine which tokens contribute to the loss.

```mermaid
graph LR
    subgraph "Data Flow"
        RawData["Raw JSON Data"]
        MessageFormat["messages: [role, content]"]
        TokenIds["input_ids + label_ids"]
        AttentionMask["attention_mask"]
        TensorFormat["torch.LongTensor"]
    end
    
    subgraph "Processing Logic in SupervisedDataset.preprocessing"
        ChatTemplate["tokenizer.apply_chat_template()"]
        RoleMasking["Role-based Loss Masking"]
        Truncation["Sequence Truncation"]
        Padding["Padding to model_max_length"]
    end
    
    RawData --> MessageFormat
    MessageFormat --> ChatTemplate
    ChatTemplate --> RoleMasking
    RoleMasking --> TokenIds
    TokenIds --> Truncation
    Truncation --> Padding
    Padding --> AttentionMask
    AttentionMask --> TensorFormat
```

The dataset implementation supports different chat templates for MiniCPM versions, with special handling for MiniCPM 3.0 and 4.0 identified by `eos_token_id == 73440` [finetune/finetune.py:89-111]().

Sources: [finetune/finetune.py:49-133]()

### Model and Tokenizer Loading

The `load_model_and_tokenizer()` function provides a unified interface for loading models with different precision and quantization settings. It configures the `BitsAndBytesConfig` for 4-bit loading and initializes LoRA adapters via `PEFT` [finetune/finetune.py:138-201]().

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model_path` | Path to model directory | Required |
| `max_length` | Maximum sequence length | 4096 |
| `use_lora` | Enable LoRA fine-tuning | True |
| `qlora` | Enable QLoRA quantization | False |
| `bf16` | Use bfloat16 precision | False |
| `fp16` | Use float16 precision | False |

Sources: [finetune/finetune.py:138-201]()

## Training Methods

### Full Parameter Fine-tuning (SFT)
Supervised fine-tuning updates all model parameters. The system supports distributed training via DeepSpeed integration, specifically utilizing ZeRO-2 or ZeRO-3 configurations [finetune/lora_finetune.sh:17](). For details, see [Full Parameter Fine-tuning (SFT)](#5.1).

### LoRA Fine-tuning
Low-Rank Adaptation (LoRA) targets specific modules based on the model architecture [finetune/finetune.py:186-193]():
- **MiniCPM3**: `["q_a_proj", "kv_a_proj_with_mqa", "q_b_proj", "kv_b_proj"]`
- **Other models**: `["q_proj", "v_proj"]`

For details, see [LoRA Fine-tuning](#5.2).

### MLX Fine-tuning
Fine-tuning on Apple Silicon is supported through the MLX framework, providing efficient LoRA implementations for macOS. For details, see [MLX Fine-tuning](#5.3).

### LLaMA-Factory Integration
MiniCPM is integrated with the LLaMA-Factory framework, enabling advanced methods like DPO, KTO, and ORPO. For details, see [LLaMA-Factory Integration](#5.4).

### Additional Frameworks
MiniCPM models can be fine-tuned using `ms-swift`, `unsloth`, `xtuner`, and `TRL+PEFT`. For details, see [Additional Fine-tuning Frameworks](#5.6).

### MiniCPM-SALA Fine-tuning
Specialized hybrid attention models like MiniCPM-SALA require specific configurations for million-token context modeling. For details, see [MiniCPM-SALA Fine-tuning](#5.7).

## Data Format and Processing

### Multi-turn Conversation Format
The fine-tuning system uses a standardized multi-turn conversation format compatible with ChatML conventions [finetune/README_en.md:31-66]():

```json
{
  "messages": [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Hello!"},
    {"role": "assistant", "content": "Hi there! How can I help you today?"}
  ]
}
```

### Loss Masking Strategy
The system applies different loss masks in `SupervisedDataset.preprocessing`:
- **User/System messages**: Masked using `self.ignore_index = -100` [finetune/finetune.py:65]().
- **Assistant messages**: Unmasked, allowing the model to learn from these tokens [finetune/finetune.py:104-110]().

Sources: [finetune/finetune.py:78-132](), [finetune/README_en.md:31-34]()

## Hardware Requirements and Memory Usage

The fine-tuning system provides memory usage estimates for different training configurations on MiniCPM-2B:

| Method | Hardware | Memory Usage |
|--------|----------|--------------|
| SFT Full Parameters | 4 GPUs (Distributed) | 30,245 MiB per GPU |
| LoRA | 1 GPU | 10,619 MiB |
| QLoRA + CPU Offload | 1 GPU | 5,500 MiB |

### Minimum Requirements
- **Python**: >=3.10 [finetune/README_en.md:11]()
- **Memory**: 16GB RAM [finetune/lora_finetune.ipynb:16]()
- **GPU**: 12GB VRAM (minimum for LoRA) [finetune/lora_finetune.ipynb:14]()
- **Architecture**: Ampere recommended [finetune/lora_finetune.ipynb:15]().

Sources: [finetune/README_en.md:21-29](), [finetune/README.md:19-27](), [finetune/lora_finetune.ipynb:13-16]()

---

# Page: Full Parameter Fine-tuning (SFT)

# Full Parameter Fine-tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/README.md](finetune/README.md)
- [finetune/README_en.md](finetune/README_en.md)
- [finetune/data/AdvertiseGenChatML/dev.json](finetune/data/AdvertiseGenChatML/dev.json)
- [finetune/data/AdvertiseGenChatML/train.json](finetune/data/AdvertiseGenChatML/train.json)
- [finetune/data/ocnli_public_chatml/dev.json](finetune/data/ocnli_public_chatml/dev.json)
- [finetune/data/ocnli_public_chatml/train.json](finetune/data/ocnli_public_chatml/train.json)
- [finetune/finetune.py](finetune/finetune.py)
- [finetune/lora_finetune.ipynb](finetune/lora_finetune.ipynb)
- [finetune/lora_finetune.sh](finetune/lora_finetune.sh)
- [finetune/requirements.txt](finetune/requirements.txt)
- [finetune/sft_finetune.sh](finetune/sft_finetune.sh)

</details>



## Purpose and Scope

Full Parameter Fine-tuning (SFT) enables supervised fine-tuning of MiniCPM models with complete parameter updates using distributed training. This approach updates all model parameters during training, as opposed to parameter-efficient methods like LoRA which only update a subset of parameters.

The SFT implementation uses DeepSpeed for distributed training across multiple GPUs and supports both single-node multi-GPU and multi-node multi-GPU configurations. It is designed for scenarios requiring maximum model adaptation capability where computational resources are available. For a MiniCPM-2B model, the default SFT configuration consumes approximately `30245MiB` of memory per GPU when distributed across 4 cards [finetune/README_en.md:23-25]().

**Sources:** [finetune/finetune.py:45-46](), [finetune/sft_finetune.sh:6-7](), [finetune/README_en.md:23-25]()

## SFT Training Pipeline Architecture

The pipeline bridges high-level training commands to low-level model parameter updates through a structured data flow.

### System to Code Entity Mapping

The following diagram illustrates the relationship between the training stages and the specific code entities responsible for them.

```mermaid
graph TB
    subgraph "Data Preparation"
        DataFiles["`JSON Data
        (e.g., AdvertiseGenChatML/train.json)`"]
        SupervisedDataset["`SupervisedDataset Class
        (finetune.py)`"]
        LossMask["`label_ids
        role-based masking`"]
    end
    
    subgraph "Training Infrastructure"
        SFTScript["`sft_finetune.sh`"]
        FinetuneScript["`finetune.py`"]
        DSConfig["`ds_config_zero2.json`"]
    end
    
    subgraph "Distributed Engine"
        DSLauncher["`deepspeed launcher`"]
        ZeroOptim["`ZeRO Stage 2 Optimizer`"]
        HF_Trainer["`transformers.Trainer`"]
    end
    
    subgraph "Model Output"
        BaseModel["`AutoModelForCausalLM`"]
        OutputDir["`output_dir`"]
        Checkpoints["`save_steps`"]
    end
    
    DataFiles --> SupervisedDataset
    SupervisedDataset --> LossMask
    LossMask --> FinetuneScript
    
    SFTScript --> DSLauncher
    SFTScript --> FinetuneScript
    FinetuneScript --> DSConfig
    
    DSLauncher --> HF_Trainer
    DSConfig --> ZeroOptim
    HF_Trainer --> BaseModel
    
    BaseModel --> OutputDir
    OutputDir --> Checkpoints
```

**Sources:** [finetune/finetune.py:49-53](), [finetune/finetune.py:12-13](), [finetune/sft_finetune.sh:7-49](), [finetune/README_en.md:35-66]()

## Data Format and Processing

The SFT system uses the ChatML dialogue format and implements a specialized `SupervisedDataset` to handle multi-turn conversations and loss masking.

### ChatML Processing and Loss Masking

The `SupervisedDataset` class processes input messages and determines which tokens contribute to the loss calculation. The system applies an `ignore_index` (default -100) for non-assistant roles, ensuring the model is only penalized for errors in generating the assistant's response [finetune/finetune.py:65-65]().

```mermaid
graph LR
    subgraph "Input Message Object"
        Role["`message['role']`"]
        Content["`message['content']`"]
    end
    
    subgraph "SupervisedDataset.preprocessing"
        CheckModel["`Check tokenizer.eos_token_id`"]
        ApplyTemplate["`tokenizer.apply_chat_template`"]
    end
    
    subgraph "Token Output"
        InputIDs["`input_ids`"]
        LabelIDs["`label_ids (Loss Mask)`"]
    end
    
    Role --> CheckModel
    Content --> CheckModel
    CheckModel --> ApplyTemplate
    
    ApplyTemplate --> |"role == 'user' or 'system'"| Masked["`Set labels to -100`"]
    ApplyTemplate --> |"role == 'assistant'"| Active["`Set labels to token_ids`"]
    
    Masked --> LabelIDs
    Active --> LabelIDs
```

**Sources:** [finetune/finetune.py:49-132](), [finetune/finetune.py:65-65](), [finetune/finetune.py:82-111]()

### Version-Specific Preprocessing Logic

The `preprocessing` function in `finetune.py` handles version-specific logic based on the `eos_token_id` (specifically checking for ID `73440` used in MiniCPM 3.0 and 4.0) [finetune/finetune.py:89-89]():

*   **MiniCPM 3.0 / 4.0**: 
    *   For `user` roles, it uses `add_generation_prompt=True` and masks the resulting tokens [finetune/finetune.py:90-97]().
    *   For `assistant` roles, it encodes the raw content without adding special tokens to prevent template leakage into the loss [finetune/finetune.py:105-107]().
*   **MiniCPM 2.0 / Legacy**: 
    *   Uses the standard `apply_chat_template` output for both inputs and labels [finetune/finetune.py:99-100](), [finetune/finetune.py:109-110]().

**Sources:** [finetune/finetune.py:78-132]()

## Training Configuration and Parameters

### DeepSpeed Optimization

The full parameter fine-tuning script defaults to DeepSpeed ZeRO Stage 2 via `configs/ds_config_zero2.json`. This configuration partitions optimizer states across GPUs to reduce memory consumption while maintaining performance [finetune/sft_finetune.sh:49]().

| Parameter | Value in `sft_finetune.sh` | Description |
|-----------|---------------------------|-------------|
| `--deepspeed` | `configs/ds_config_zero2.json` | DeepSpeed ZeRO-2 configuration [finetune/sft_finetune.sh:49]() |
| `--bf16` | `True` | Uses BFloat16 mixed precision [finetune/sft_finetune.sh:23]() |
| `--per_device_train_batch_size` | `14` | Training batch size per GPU [finetune/sft_finetune.sh:19]() |
| `--gradient_accumulation_steps` | `2` | Number of updates to accumulate before stepping [finetune/sft_finetune.sh:25]() |

**Sources:** [finetune/sft_finetune.sh:7-49]()

### Training Hyperparameters

The script provides a robust set of hyperparameters for supervised fine-tuning:
*   **Learning Rate**: `5e-5` with a `warmup_steps` of `100` [finetune/sft_finetune.sh:17, 27]().
*   **Weight Decay**: `0.01` for regularization [finetune/sft_finetune.sh:31]().
*   **Max Steps**: `3000` total training iterations [finetune/sft_finetune.sh:29]().
*   **Evaluation**: Performed every `100` steps [finetune/sft_finetune.sh:35]().

**Sources:** [finetune/sft_finetune.sh:17-47]()

## Execution Workflow

### Training Execution Flow

```mermaid
flowchart TD
    Start["`bash sft_finetune.sh`"] --> Env["`Set formatted_time`"]
    Env --> DS_Launch["`deepspeed --include localhost:0,1 finetune.py`"]
    
    subgraph "finetune.py Lifecycle"
        ArgParse["`Parse ModelArguments, DataArguments, TrainingArguments`"]
        LoadModel["`AutoModelForCausalLM.from_pretrained`"]
        LoadDS["`SupervisedDataset initialization`"]
        InitTrainer["`Initialize transformers.Trainer`"]
        Train["`trainer.train()`"]
    end
    
    DS_Launch --> ArgParse
    ArgParse --> LoadModel
    LoadModel --> LoadDS
    LoadDS --> InitTrainer
    InitTrainer --> Train
    
    Train --> |"eval_steps: 100"| Eval["`Run Evaluation`"]
    Train --> |"save_steps: 500"| Save["`Save Checkpoint`"]
    Train --> |"max_steps: 3000"| End["`Final Model Save`"]
```

**Sources:** [finetune/sft_finetune.sh:1-49](), [finetune/finetune.py:18-47](), [finetune/finetune.py:227-257]()

### Execution Commands

To initiate full parameter fine-tuning on the `AdvertiseGen` dataset:

```bash
cd finetune
bash sft_finetune.sh
```

The script is configured by default to use GPUs 0 and 1 (`--include localhost:0,1`) [finetune/sft_finetune.sh:7](). For single-GPU environments, the `lora_finetune.sh` script provides an alternative, though it defaults to LoRA rather than full SFT [finetune/lora_finetune.sh:5]().

**Sources:** [finetune/sft_finetune.sh:7, 81-82](), [finetune/lora_finetune.sh:5]()

## Hardware Requirements

Full parameter fine-tuning is memory-intensive. For MiniCPM-2B:
*   **Standard SFT**: Requires approximately `30GB` VRAM per card when using 4 GPUs [finetune/README_en.md:25]().
*   **Minimum Setup**: At least two 24GB+ VRAM GPUs (e.g., RTX 3090/4090) are typically required for full parameter updates without extensive offloading.
*   **Memory Optimization**: If VRAM is insufficient, users can utilize `ds_config_zero3_offload.json` which offloads optimizer states and parameters to CPU RAM [finetune/lora_finetune.sh:17]().

**Sources:** [finetune/README_en.md:21-27](), [finetune/lora_finetune.sh:17]()

---

# Page: LoRA Fine-tuning

# LoRA Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/README.md](finetune/README.md)
- [finetune/README_en.md](finetune/README_en.md)
- [finetune/data_processing.ipynb](finetune/data_processing.ipynb)
- [finetune/finetune.py](finetune/finetune.py)
- [finetune/lora_finetune.ipynb](finetune/lora_finetune.ipynb)
- [finetune/lora_finetune.sh](finetune/lora_finetune.sh)

</details>



This document covers parameter-efficient fine-tuning of MiniCPM models using Low-Rank Adaptation (LoRA) technique. LoRA fine-tuning enables training with significantly reduced memory requirements compared to full parameter fine-tuning while maintaining competitive performance.

## Overview

LoRA fine-tuning in MiniCPM is implemented through the `finetune.py` script with integrated PEFT (Parameter Efficient Fine-Tuning) library support. The system supports both standard LoRA and QLoRA (quantized LoRA) configurations for different hardware constraints. For MiniCPM3 and newer architectures, the system automatically adapts its target modules to accommodate architectural changes like Multi-Head Latent Attention (MLA).

## System Architecture

The LoRA fine-tuning system consists of several key components that work together to enable efficient parameter updates:

### Core Components Flow

```mermaid
graph TB
    subgraph "Data_Processing"
        JSON["JSON_Data_Files"]
        DATASET["SupervisedDataset"]
        TOKENIZER["AutoTokenizer"]
    end
    
    subgraph "Model_Loading"
        MODEL_ARGS["ModelArguments"]
        LOAD_FUNC["load_model_and_tokenizer()"]
        BASE_MODEL["AutoModelForCausalLM"]
        LORA_CONFIG["LoraConfig"]
        PEFT_MODEL["get_peft_model()"]
    end
    
    subgraph "Training_Execution"
        TRAIN_ARGS["TrainingArguments"]
        TRAINER["transformers.Trainer"]
        DEEPSPEED["DeepSpeed_ZeRO"]
    end
    
    JSON --> DATASET
    TOKENIZER --> DATASET
    
    MODEL_ARGS --> LOAD_FUNC
    LOAD_FUNC --> BASE_MODEL
    BASE_MODEL --> LORA_CONFIG
    LORA_CONFIG --> PEFT_MODEL
    
    DATASET --> TRAINER
    PEFT_MODEL --> TRAINER
    TRAIN_ARGS --> TRAINER
    TRAINER --> DEEPSPEED
```

Sources: [finetune/finetune.py:1-241](), [finetune/lora_finetune.sh:5-17]()

### LoRA Configuration Architecture

The system dynamically selects target modules based on the model's architecture metadata.

```mermaid
graph TB
    subgraph "LoRA_Setup_Logic"
        CONFIG_CHECK["use_lora_flag"]
        ARCH_DETECT["model.config.architectures"]
        TARGET_MODULES["target_modules_selection"]
    end
    
    subgraph "Architecture_Targets"
        MINICPM3["'MiniCPM3ForCausalLM'"]
        MINICPM3_TARGETS["q_a_proj, kv_a_proj_with_mqa, q_b_proj, kv_b_proj"]
        LEGACY_MODELS["Legacy_MiniCPM_2B"]
        LEGACY_TARGETS["q_proj, v_proj"]
    end
    
    subgraph "PEFT_Integration"
        LORA_INIT["LoraConfig"]
        PEFT_WRAPPER["get_peft_model()"]
    end
    
    CONFIG_CHECK --> ARCH_DETECT
    ARCH_DETECT --> MINICPM3
    ARCH_DETECT --> LEGACY_MODELS
    
    MINICPM3 --> MINICPM3_TARGETS
    LEGACY_MODELS --> LEGACY_TARGETS
    
    MINICPM3_TARGETS --> TARGET_MODULES
    LEGACY_TARGETS --> TARGET_MODULES
    
    TARGET_MODULES --> LORA_INIT
    LORA_INIT --> PEFT_WRAPPER
```

Sources: [finetune/finetune.py:186-194]()

## Configuration Parameters

### Model and Training Arguments

The LoRA fine-tuning system uses three main configuration classes defined using `dataclass`:

| Parameter Class | Key Parameters | Default Values |
|---|---|---|
| `ModelArguments` | `model_name_or_path` | `"openbmb/MiniCPM-2B-sft-bf16"` [finetune/finetune.py:20]() |
| `TrainingArguments` | `use_lora` | `False` [finetune/finetune.py:45]() |
| | `qlora` | `False` [finetune/finetune.py:46]() |
| | `model_max_length` | `512` [finetune/finetune.py:39]() |
| | `optim` | `"adamw_torch"` [finetune/finetune.py:38]() |
| `DataArguments` | `train_data_path` | `"data/AdvertiseGenChatML/train.json"` [finetune/finetune.py:25]() |

### LoRA-Specific Configuration

The `LoraConfig` object defines the adaptation parameters. The system uses a relatively high rank (`r=64`) by default for MiniCPM models.

```python
lora_config = LoraConfig(
    init_lora_weights="gaussian",
    task_type=TaskType.CAUSAL_LM,
    target_modules=target_modules,  # Selected by architecture
    r=64,
    lora_alpha=32,
    lora_dropout=0.1,
    inference_mode=False,
)
```

Sources: [finetune/finetune.py:186-198]()

## Data Processing Pipeline

### SupervisedDataset Implementation

The `SupervisedDataset` class handles multi-turn conversation data formatting and applies specific loss masking based on the model version (detected via `eos_token_id`).

1.  **Format Detection**: It checks `tokenizer.eos_token_id`. For MiniCPM 3.0/4.0 (ID 73440), it uses `add_generation_prompt=True` during user message encoding [finetune/finetune.py:89-97]().
2.  **Loss Masking**: Labels for `user` and `system` roles are filled with `ignore_index` (-100) to ensure the model is only trained to predict `assistant` responses [finetune/finetune.py:100-110]().
3.  **Chat Template**: It utilizes the HuggingFace `apply_chat_template` method to ensure consistency with the model's expected prompt format [finetune/finetune.py:86]().

Sources: [finetune/finetune.py:49-132]()

## QLoRA and Quantization

For memory-constrained environments, the system supports QLoRA through `BitsAndBytesConfig`.

### Quantization Settings
When `qlora` is enabled in `TrainingArguments`, the `load_model_and_tokenizer` function configures 4-bit NormalFloat (`nf4`) quantization:
- **Storage**: `uint8` [finetune/finetune.py:163]()
- **Compute Dtype**: `torch.float16` [finetune/finetune.py:162]()
- **Double Quantization**: Enabled (`True`) to quantize the quantization constants themselves [finetune/finetune.py:165]()

Sources: [finetune/finetune.py:157-176]()

## Hardware Requirements

Memory consumption varies significantly based on the fine-tuning mode:

| Configuration | GPU Memory | Context Length |
|---|---|---|
| LoRA Fine-tuning | ~10.6 GB | 512 [finetune/README_en.md:26]() |
| QLoRA + CPU Offload | ~5.5 GB | 512 [finetune/README_en.md:27]() |
| Full SFT (4 GPUs) | ~30.2 GB/card | 512 [finetune/README_en.md:25]() |

*Note: Minimum requirement for the LoRA notebook is 12GB VRAM [finetune/lora_finetune.ipynb:14]().*

## Usage Workflow

### 1. Data Preparation
Datasets should follow the ChatML-style multi-turn format:
```json
[
  {
    "messages": [
      {"role": "system", "content": "You are a helpful assistant."},
      {"role": "user", "content": "Hello!"},
      {"role": "assistant", "content": "Hi there! How can I help you today?"}
    ]
  }
]
```
Sources: [finetune/README_en.md:37-66](), [finetune/lora_finetune.ipynb:51-64]()

### 2. Execution
The `lora_finetune.sh` script provides a template for launching training with DeepSpeed. It defaults to using `localhost:1` (single GPU) and applies `ds_config_zero3_offload.json` for maximum efficiency.

```bash
deepspeed --include localhost:1 finetune.py \
    --model_name_or_path MiniCPM-2B-sft-bf16 \
    --use_lora \
    --bf16 \
    --deepspeed configs/ds_config_zero3_offload.json
```
Sources: [finetune/lora_finetune.sh:5-17]()

### 3. Notebook Workflow
The `lora_finetune.ipynb` provides an end-to-end example using the AdvertiseGen dataset:
1.  **Format Conversion**: Converts raw AdvertiseGen data to the `messages` format [finetune/lora_finetune.ipynb:34-64]().
2.  **Training**: Runs the shell script within the notebook [finetune/lora_finetune.ipynb:82]().
3.  **Inference**: Loads the resulting adapter using `AutoModelForCausalLM` with `trust_remote_code=True` and tests using the `model.chat` API [finetune/lora_finetune.ipynb:109-124]().

Sources: [finetune/lora_finetune.ipynb:1-148]()

---

# Page: MLX Fine-tuning

# MLX Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [finetune/mlx_finetune.py](finetune/mlx_finetune.py)
- [finetune/requirements_mlx.txt](finetune/requirements_mlx.txt)
- [requirements.txt](requirements.txt)

</details>



This document covers fine-tuning MiniCPM models on Apple Silicon using the MLX framework with LoRA (Low-Rank Adaptation) support. MLX fine-tuning provides memory-efficient parameter-efficient fine-tuning specifically optimized for macOS systems with Apple Silicon processors.

For full parameter fine-tuning with DeepSpeed, see [Full Parameter Fine-tuning (SFT)](#5.1). For standard LoRA fine-tuning without MLX optimization, see [LoRA Fine-tuning](#5.2).

## Overview

MLX fine-tuning implements LoRA-based parameter-efficient fine-tuning using Apple's MLX framework. The implementation supports MiniCPM models converted to Llama format and provides efficient training on Apple Silicon with reduced memory requirements compared to full parameter fine-tuning.

**Training Workflow**:
```mermaid
graph TB
    subgraph "Data Preparation"
        RAW["Raw Dataset"] --> NOTEBOOK["data_processing.ipynb"]
        NOTEBOOK --> PROCESSED["mlx_AdvertiseGen/"]
    end
    
    subgraph "Model Loading"
        HF_MODEL["MiniCPM-2B-sft-bf16-llama-format-mlx"] --> LOAD["load_model()"]
        LOAD --> MODEL_INST["Model instance"]
        LOAD --> TOKENIZER["AutoTokenizer"]
        LOAD --> CONFIG["config.json"]
    end
    
    subgraph "LoRA Adaptation"
        MODEL_INST --> FREEZE["model.freeze()"]
        FREEZE --> LORA_CONV["LoRALinear.from_linear()"]
        LORA_CONV --> LORA_LAYERS["q_proj, v_proj LoRA layers"]
    end
    
    subgraph "Training"
        PROCESSED --> TRAIN_LOOP["train()"]
        LORA_LAYERS --> TRAIN_LOOP
        TRAIN_LOOP --> ADAPTERS["adapters.npz"]
    end
    
    subgraph "Evaluation"
        ADAPTERS --> TEST["evaluate()"]
        TEST --> METRICS["test_loss, test_ppl"]
    end
```

Sources: [finetune/mlx_finetune.py:1-31](), [finetune/mlx_finetune.py:680-743]()

## Architecture Components

The MLX fine-tuning implementation consists of several key architectural components that mirror the standard Transformer architecture while adding LoRA support.

### Core Model Classes

**Model Architecture Hierarchy**:
```mermaid
graph TB
    subgraph "Model Configuration"
        MODELARGS["ModelArgs"] --> HIDDEN["hidden_size"]
        MODELARGS --> LAYERS["num_hidden_layers"]
        MODELARGS --> HEADS["num_attention_heads"]
        MODELARGS --> VOCAB["vocab_size"]
    end
    
    subgraph "Model Components"
        MODEL["Model"] --> LLAMAMODEL["LlamaModel"]
        MODEL --> LMHEAD["lm_head: nn.Linear"]
        
        LLAMAMODEL --> EMBED["embed_tokens: nn.Embedding"]
        LLAMAMODEL --> TRANSFORMER_LAYERS["layers: List[TransformerBlock]"]
        LLAMAMODEL --> NORM["norm: nn.RMSNorm"]
        
        TRANSFORMER_LAYERS --> ATTENTION["Attention"]
        TRANSFORMER_LAYERS --> MLP_BLOCK["MLP"]
        TRANSFORMER_LAYERS --> LAYERNORM1["input_layernorm"]
        TRANSFORMER_LAYERS --> LAYERNORM2["post_attention_layernorm"]
    end
    
    subgraph "Attention Mechanism"
        ATTENTION --> QPROJ["q_proj: nn.Linear"]
        ATTENTION --> KPROJ["k_proj: nn.Linear"]
        ATTENTION --> VPROJ["v_proj: nn.Linear"]
        ATTENTION --> OPROJ["o_proj: nn.Linear"]
        ATTENTION --> ROPE["rope: nn.RoPE"]
    end
    
    subgraph "MLP Components"
        MLP_BLOCK --> GATE["gate_proj: nn.Linear"]
        MLP_BLOCK --> UP["up_proj: nn.Linear"]
        MLP_BLOCK --> DOWN["down_proj: nn.Linear"]
    end
```

Sources: [finetune/mlx_finetune.py:52-87](), [finetune/mlx_finetune.py:171-205](), [finetune/mlx_finetune.py:241-267](), [finetune/mlx_finetune.py:269-315]()

### LoRA Implementation

The `LoRALinear` class provides the core LoRA functionality by wrapping existing linear layers with low-rank decomposition matrices.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `LoRALinear` | Low-rank adaptation wrapper | `from_linear()`, `to_linear()`, `__call__()` |
| `lora_a` | Low-rank matrix A (input projection) | Random uniform initialization |
| `lora_b` | Low-rank matrix B (output projection) | Zero initialization |
| `scale` | LoRA scaling factor | Default: 20.0 |

**LoRA Matrix Operations**:
```mermaid
graph LR
    subgraph "LoRA Forward Pass"
        INPUT["x: input"] --> LINEAR["linear(x)"]
        INPUT --> LORA_A["lora_a"]
        LORA_A --> LORA_B["lora_b"]
        LORA_B --> SCALE["scale * lora_output"]
        LINEAR --> ADD["y + scale * z"]
        SCALE --> ADD
        ADD --> OUTPUT["final output"]
    end
    
    subgraph "LoRA Parameters"
        RANK["lora_rank: 8"] --> LORA_A
        SCALE_VAL["scale: 20.0"] --> SCALE
        INPUT_DIMS["input_dims"] --> LORA_A
        OUTPUT_DIMS["output_dims"] --> LORA_B
    end
```

Sources: [finetune/mlx_finetune.py:89-169]()

## Training Process

### Data Loading and Preprocessing

The training process uses the `ConversationDataset` class to load conversational data in JSON format. Each data point contains input, output, and prompt fields that are formatted for training.

**Data Pipeline**:
```mermaid
graph TB
    subgraph "Dataset Structure"
        JSON_FILES["train.json, dev.json, test.json"] --> DATASET["ConversationDataset"]
        DATASET --> ENTRY_FORMAT["{'input': str, 'output': str, 'prompt': str}"]
    end
    
    subgraph "Batch Processing"
        ENTRY_FORMAT --> FORMAT["format: '<用户>{input}{prompt}<AI>{output}'"]
        FORMAT --> TOKENIZE["tokenizer.encode()"]
        TOKENIZE --> EOS["+ eos_token_id"]
        EOS --> PADDING["batch padding to max_length"]
        PADDING --> ARRAYS["mx.array batches"]
    end
    
    subgraph "Training Loop"
        ARRAYS --> LOSS_GRAD["loss_value_and_grad()"]
        LOSS_GRAD --> OPTIMIZER["optimizer.update()"]
        OPTIMIZER --> EVAL_STEP["mx.eval()"]
        EVAL_STEP --> VALIDATION["evaluate() every steps_per_eval"]
    end
```

Sources: [finetune/mlx_finetune.py:419-504](), [finetune/mlx_finetune.py:592-649]()

### Training Configuration

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `lora_layers` | 16 | Number of layers to fine-tune with LoRA |
| `batch_size` | 4 | Training batch size |
| `learning_rate` | 1e-5 | Adam optimizer learning rate |
| `iters` | 1000 | Total training iterations |
| `steps_per_report` | 10 | Loss reporting frequency |
| `steps_per_eval` | 200 | Validation frequency |
| `save_every` | 100 | Adapter checkpoint frequency |

The training process focuses on the last N layers specified by `lora_layers`, converting `q_proj` and `v_proj` attention projections to LoRA variants while freezing all other parameters.

Sources: [finetune/mlx_finetune.py:356-403](), [finetune/mlx_finetune.py:686-697]()

## Usage Instructions

### Training Command

```bash
# Data preprocessing (run data_processing.ipynb first)
python mlx_finetune.py --model MiniCPM-2B-sft-bf16-llama-format-mlx \
                       --data data/mlx_AdvertiseGen \
                       --train \
                       --seed 2024 \
                       --iters 500
```

### Testing Command

```bash
python mlx_finetune.py --model MiniCPM-2B-sft-bf16-llama-format-mlx \
                       --data data/mlx_AdvertiseGen \
                       --test \
                       --seed 2024
```

**Expected Training Output**:
- Validation loss reporting: `Iter 1: Val loss 4.015, Val took 1067.669s`
- Training progress: `Train loss X.XXX, It/sec X.XXX, Tokens/sec X.XXX`
- Adapter saves: `adapters.npz` file generated every `save_every` iterations

**Expected Testing Output**:
- Final metrics: `Test loss 3.977, Test ppl 53.350`

Sources: [finetune/mlx_finetune.py:9-29]()

## Model Loading and Quantization Support

The MLX fine-tuning system supports both regular and quantized models through the `load_model()` function:

**Model Loading Pipeline**:
```mermaid
graph TB
    subgraph "Model Resolution"
        PATH_OR_REPO["path_or_hf_repo"] --> EXISTS{"Path exists?"}
        EXISTS -->|No| DOWNLOAD["snapshot_download()"]
        EXISTS -->|Yes| LOCAL["Use local path"]
        DOWNLOAD --> MODEL_PATH["model_path"]
        LOCAL --> MODEL_PATH
    end
    
    subgraph "Weight Loading"
        MODEL_PATH --> CONFIG_JSON["config.json"]
        MODEL_PATH --> SAFETENSORS["*.safetensors files"]
        CONFIG_JSON --> QUANTIZATION["quantization config"]
        SAFETENSORS --> WEIGHTS["mx.load() weights"]
    end
    
    subgraph "Model Construction"
        CONFIG_JSON --> MODELARGS["ModelArgs.from_dict()"]
        MODELARGS --> MODEL_INIT["Model(model_args)"]
        QUANTIZATION --> QUANT_MODULE["nn.QuantizedLinear.quantize_module()"]
        MODEL_INIT --> LOAD_WEIGHTS["model.load_weights()"]
        WEIGHTS --> LOAD_WEIGHTS
    end
```

Sources: [finetune/mlx_finetune.py:506-544]()

## Performance Characteristics

MLX fine-tuning provides several performance advantages for Apple Silicon:

- **Memory Efficiency**: LoRA reduces trainable parameters significantly (typically <1% of total parameters).
- **Apple Silicon Optimization**: MLX framework optimized for Metal Performance Shaders.
- **Quantization Support**: Compatible with quantized models for further memory reduction via `nn.QuantizedLinear`.
- **Sequence Length Handling**: Supports sequences up to 2048 tokens with internal truncation logic.

**Parameter Efficiency Example**:
- Total parameters: ~2B parameters.
- Trainable LoRA parameters: ~10-50M parameters (depending on `lora_layers`).
- Memory savings: 95%+ reduction in gradient memory requirements.

The system automatically reports parameter counts during initialization and supports resuming from saved adapter weights for continued training.

Sources: [finetune/mlx_finetune.py:694-697](), [finetune/mlx_finetune.py:487-492](), [finetune/mlx_finetune.py:702-706](), [finetune/mlx_finetune.py:95-97]()

---

# Page: LLaMA-Factory Integration

# LLaMA-Factory Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/finetune/llamafactory.md](docs/finetune/llamafactory.md)
- [finetune/llama_factory_example/README.md](finetune/llama_factory_example/README.md)
- [finetune/llama_factory_example/llama_factory_data/dpo_en_demo.json](finetune/llama_factory_example/llama_factory_data/dpo_en_demo.json)
- [finetune/llama_factory_example/llama_factory_data/kto_en_demo.json](finetune/llama_factory_example/llama_factory_data/kto_en_demo.json)
- [finetune/llama_factory_example/llama_factory_data/sft_zh_demo.json](finetune/llama_factory_example/llama_factory_data/sft_zh_demo.json)
- [finetune/llama_factory_example/minicpm_dpo.yaml](finetune/llama_factory_example/minicpm_dpo.yaml)
- [finetune/llama_factory_example/minicpm_kto.yaml](finetune/llama_factory_example/minicpm_kto.yaml)
- [finetune/llama_factory_example/minicpm_sft.yaml](finetune/llama_factory_example/minicpm_sft.yaml)
- [finetune/llama_factory_example/single_node.sh](finetune/llama_factory_example/single_node.sh)
- [skills/minicpm5-finetune-llamafactory/SKILL.md](skills/minicpm5-finetune-llamafactory/SKILL.md)

</details>



This document describes the integration of the LLaMA-Factory framework with MiniCPM for advanced fine-tuning methods including Supervised Fine-tuning (SFT), Direct Preference Optimization (DPO), Kahneman-Tversky Optimization (KTO), and Odds Ratio Preference Optimization (ORPO). LLaMA-Factory provides a comprehensive framework supporting multiple fine-tuning approaches and is highly recommended for users seeking a YAML-driven or WebUI-based training experience.

For MiniCPM5-1B specifically, LLaMA-Factory allows for seamless integration by leveraging the model's native `chat_template.jinja` through a specific template configuration.

## LLaMA-Factory Framework Overview

LLaMA-Factory is a popular community fine-tuning framework that supports the MiniCPM family (MiniCPM 1.0, 2.0, and 5.0). The MiniCPM repository provides specific integration examples and configurations to facilitate these advanced optimization methods.

### LLaMA-Factory Integration Architecture

```mermaid
graph TB
    subgraph "MiniCPM_Repository_Entities"
        EXAMPLES["finetune/llama_factory_example/"]
        CONFIGS["minicpm_dpo.yaml<br/>minicpm_sft.yaml<br/>minicpm_kto.yaml"]
        DATASETS["llama_factory_data/<br/>dpo_en_demo.json<br/>kto_en_demo.json"]
        DOCS["docs/finetune/llamafactory.md"]
        SHELL["single_node.sh"]
    end
    
    subgraph "LLaMA-Factory_Code_Entities"
        LLAMAFACTORY_CLI["llamafactory-cli"]
        TRAIN_PY["src/train.py"]
        DATASET_INFO["data/dataset_info.json"]
        EXAMPLES_DIR["examples/minicpm/"]
    end
    
    subgraph "Training_Logic"
        DPO["Direct Preference Optimization"]
        KTO["Kahneman-Tversky Optimization"] 
        ORPO["Odds Ratio Preference Optimization"]
        SFT["Supervised Fine-tuning"]
    end
    
    EXAMPLES --> EXAMPLES_DIR
    CONFIGS --> EXAMPLES_DIR
    DATASETS --> DATASET_INFO
    SHELL -- "calls" --> TRAIN_PY
    DOCS -- "configures" --> LLAMAFACTORY_CLI
    
    TRAIN_PY --> DPO
    TRAIN_PY --> KTO  
    TRAIN_PY --> ORPO
    TRAIN_PY --> SFT
```

Sources: [finetune/llama_factory_example/README.md:1-102](), [docs/finetune/llamafactory.md:1-166]()

## Installation and Setup

### Environment Isolation
It is highly recommended to install LLaMA-Factory in its own virtual environment. This prevents dependency conflicts, specifically regarding the `transformers` library versions (LLaMA-Factory 0.9.3 often pins `transformers==4.52`, while vLLM requires version `>=5.6`).

```bash
# Option 1: Standard Install
git clone https://github.com/hiyouga/LLaMA-Factory
cd LLaMA-Factory
pip install -r requirements.txt

# Option 2: Isolated for MiniCPM5
python -m venv .venv-lf && source .venv-lf/bin/activate
pip install "llamafactory==0.9.3"
```

### MiniCPM Integration Files
To use the pre-configured MiniCPM templates, copy the integration files to the LLaMA-Factory directory:

```bash
cd LLaMA-Factory/examples
mkdir minicpm
# Replace /your/path with your actual MiniCPM and LLaMA-Factory paths
cp -r /your/path/MiniCPM/finetune/llama_factory_example/* /your/path/LLaMA-Factory/examples/minicpm
```

Sources: [finetune/llama_factory_example/README.md:6-73](), [docs/finetune/llamafactory.md:7-9](), [skills/minicpm5-finetune-llamafactory/SKILL.md:22-29]()

## Dataset Preparation

### Dataset Registration in `dataset_info.json`
LLaMA-Factory consumes a registry file named `dataset_info.json`. For MiniCPM5-1B, it is recommended to use the `sharegpt` formatting with standard role tags.

```json
{
  "my_chat_data": {
    "file_name": "my_chat_data.jsonl",
    "formatting": "sharegpt",
    "columns": {
      "messages": "messages"
    },
    "tags": {
      "role_tag": "role",
      "content_tag": "content",
      "user_tag": "user",
      "assistant_tag": "assistant",
      "system_tag": "system"
    }
  }
}
```

### Supported Data Formats

| Method | Data Structure | Key Files |
| :--- | :--- | :--- |
| **SFT** | Instruction-following pairs or multi-turn conversations. | [finetune/llama_factory_example/llama_factory_data/sft_zh_demo.json:1-125]() |
| **DPO** | Conversation context with `chosen` and `rejected` responses. | [finetune/llama_factory_example/llama_factory_data/dpo_en_demo.json:1-47]() |
| **KTO** | Messages with a boolean `label` (true for positive, false for negative). | [finetune/llama_factory_example/llama_factory_data/kto_en_demo.json:1-38]() |

Sources: [docs/finetune/llamafactory.md:20-45](), [finetune/llama_factory_example/README.md:33-66](), [skills/minicpm5-finetune-llamafactory/SKILL.md:33-47]()

## Configuration Management

### YAML Configuration Parameters
LLaMA-Factory training is driven by YAML files. A critical setting for MiniCPM5-1B is `template: empty`.

> [!IMPORTANT]
> Setting `template: empty` tells LLaMA-Factory to delegate to the model's built-in `chat_template.jinja` [docs/finetune/llamafactory.md:91-91](). This ensures support for MiniCPM5's advanced features like `think`/`no-think` modes and tool calling. Do not use `template: llama3` or other built-ins as they will produce a broken token layout [docs/finetune/llamafactory.md:91-91]().

| Parameter | Role | Default/Recommended |
| :--- | :--- | :--- |
| `model_name_or_path` | Path to base model | `openbmb/MiniCPM5-1B` |
| `stage` | Training stage | `sft`, `dpo`, or `kto` |
| `finetuning_type` | Parameter strategy | `lora` or `full` |
| `template` | Chat template | `empty` (for MiniCPM5) or `cpm3` (for MiniCPM 1.0/2.0) |
| `lora_target` | Modules to adapt | `all` or `q_proj,k_proj,v_proj,o_proj,gate_proj,up_proj,down_proj` |
| `deepspeed` | DS config path | `examples/deepspeed/ds_z2_config.json` |

Sources: [docs/finetune/llamafactory.md:51-91](), [finetune/llama_factory_example/minicpm_sft.yaml:1-15](), [skills/minicpm5-finetune-llamafactory/SKILL.md:59-75](), [finetune/llama_factory_example/README.md:74-81]()

## Training and Execution

### Multi-GPU Launch
For multi-GPU setups, use `torchrun` via the `llamafactory-cli` or the provided `single_node.sh` script. The script handles environment variables like `NCCL_P2P_DISABLE` and `NCCL_IB_DISABLE` for specific hardware configurations [finetune/llama_factory_example/single_node.sh:8-9]().

```bash
# Multi-GPU via CLI
FORCE_TORCHRUN=1 llamafactory-cli train lora_sft.yaml

# Multi-GPU via script
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 bash single_node.sh
```

### Adapter Merging
After LoRA training, the adapter must be merged with the base model for high-performance deployment. The merged model is a regular `LlamaForCausalLM` [docs/finetune/llamafactory.md:132-132]().

```bash
llamafactory-cli export merge.yaml
```

**`merge.yaml` configuration:**
```yaml
model_name_or_path: openbmb/MiniCPM5-1B
adapter_name_or_path: ./runs/minicpm5_lora
template: empty
finetuning_type: lora
export_dir: ./minicpm5-merged
export_size: 4
```

### Implementation Flow

```mermaid
graph TD
    subgraph "Execution_Layer"
        CLI["llamafactory-cli train"]
        SCRIPT["single_node.sh"]
    end
    
    subgraph "Configuration_Layer"
        YAML["lora_sft.yaml / minicpm_dpo.yaml"]
        DS["ds_z2_config.json (DeepSpeed)"]
        TEMPL["template: empty (MiniCPM5)<br/>template: cpm3 (MiniCPM2)"]
    end
    
    subgraph "Post_Processing"
        EXPORT["llamafactory-cli export"]
        MERGE["Merged LlamaForCausalLM"]
    end
    
    CLI --> YAML
    SCRIPT --> YAML
    YAML --> DS
    YAML --> TEMPL
    YAML --> EXPORT
    EXPORT --> MERGE
```

Sources: [docs/finetune/llamafactory.md:112-132](), [finetune/llama_factory_example/single_node.sh:1-16](), [skills/minicpm5-finetune-llamafactory/SKILL.md:133-144]()

## Summary of Training Modes

| Mode | YAML Stage | Description | YAML Example |
| :--- | :--- | :--- | :--- |
| **SFT** | `sft` | Supervised Fine-tuning using cross-entropy loss on assistant responses. | [finetune/llama_factory_example/minicpm_sft.yaml]() |
| **DPO** | `dpo` | Direct Preference Optimization. Directly optimizes the model against preferred vs. rejected samples. | [finetune/llama_factory_example/minicpm_dpo.yaml]() |
| **KTO** | `kto` | Kahneman-Tversky Optimization. Uses prospect theory to weight gains and losses. | [finetune/llama_factory_example/minicpm_kto.yaml]() |

Sources: [finetune/llama_factory_example/README.md:2](), [finetune/llama_factory_example/minicpm_kto.yaml:5](), [finetune/llama_factory_example/minicpm_dpo.yaml:5](), [finetune/llama_factory_example/minicpm_sft.yaml:5]()

---

# Page: DeepSpeed Configuration

# DeepSpeed Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/configs/ds_config_zero2.json](finetune/configs/ds_config_zero2.json)
- [finetune/configs/ds_config_zero2_offload.json](finetune/configs/ds_config_zero2_offload.json)
- [finetune/configs/ds_config_zero3.json](finetune/configs/ds_config_zero3.json)
- [finetune/configs/ds_config_zero3_offload.json](finetune/configs/ds_config_zero3_offload.json)
- [finetune/sft_dpo_trainer/finetune_dpo_trainer.py](finetune/sft_dpo_trainer/finetune_dpo_trainer.py)
- [finetune/sft_dpo_trainer/sft_dpo.sh](finetune/sft_dpo_trainer/sft_dpo.sh)

</details>



This document covers the DeepSpeed configuration files used for distributed training optimization in MiniCPM fine-tuning. DeepSpeed's ZeRO (Zero Redundancy Optimizer) stages enable memory-efficient training of large language models by partitioning optimizer states, gradients, and model parameters across multiple GPUs.

For general fine-tuning setup information, see [Full Parameter Fine-tuning (SFT)](5.1). For LoRA-specific configurations, see [LoRA Fine-tuning](5.2).

## Configuration Files Overview

The MiniCPM repository provides four pre-configured DeepSpeed configurations optimized for different memory and computational requirements. These are typically passed to training scripts like `finetune.py` or `finetune_dpo_trainer.py` via the `--deepspeed` flag [finetune/sft_dpo_trainer/sft_dpo.sh:6-29]().

### DeepSpeed Configuration Architecture

```mermaid
graph TB
    subgraph "DeepSpeed Configuration Files"
        ZERO2["ds_config_zero2.json<br/>ZeRO Stage 2<br/>Basic Memory Optimization"]
        ZERO2_OFFLOAD["ds_config_zero2_offload.json<br/>ZeRO Stage 2 + CPU Offload<br/>Extended Memory Savings"]
        ZERO3["ds_config_zero3.json<br/>ZeRO Stage 3<br/>Maximum Memory Efficiency"]
        ZERO3_OFFLOAD["ds_config_zero3_offload.json<br/>ZeRO Stage 3 + CPU Offload<br/>Minimum Memory Usage"]
    end
    
    subgraph "Memory Optimization Features"
        OPTIMIZER_SHARD["Optimizer State Sharding"]
        GRADIENT_SHARD["Gradient Sharding"]
        PARAM_SHARD["Parameter Sharding"]
        CPU_OFFLOAD["CPU Offloading (Optimizer/Params)"]
    end
    
    subgraph "Training Configuration Entities"
        BATCH_SIZE["train_batch_size: auto"]
        MICRO_BATCH["train_micro_batch_size_per_gpu: auto"]
        GRAD_ACCUM["gradient_accumulation_steps: auto"]
        GRAD_CLIP["gradient_clipping: 1.0"]
    end
    
    ZERO2 --> OPTIMIZER_SHARD
    ZERO2 --> GRADIENT_SHARD
    
    ZERO2_OFFLOAD --> OPTIMIZER_SHARD
    ZERO2_OFFLOAD --> GRADIENT_SHARD
    ZERO2_OFFLOAD --> CPU_OFFLOAD
    
    ZERO3 --> OPTIMIZER_SHARD
    ZERO3 --> GRADIENT_SHARD
    ZERO3 --> PARAM_SHARD
    
    ZERO3_OFFLOAD --> PARAM_SHARD
    ZERO3_OFFLOAD --> CPU_OFFLOAD
    
    ZERO2 --> BATCH_SIZE
    ZERO2_OFFLOAD --> MICRO_BATCH
    ZERO3 --> GRAD_ACCUM
    ZERO3 --> GRAD_CLIP
```

Sources: [finetune/configs/ds_config_zero2.json:1-33](), [finetune/configs/ds_config_zero2_offload.json:1-37](), [finetune/configs/ds_config_zero3.json:1-38](), [finetune/configs/ds_config_zero3_offload.json:1-46]()

## ZeRO Stage Configurations

### ZeRO Stage 2 Configuration
The base ZeRO Stage 2 configuration provides optimizer state and gradient sharding across GPUs while keeping model parameters replicated on each device [finetune/configs/ds_config_zero2.json:13-19]().

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `stage` | `2` | Enable ZeRO Stage 2 optimization |
| `allgather_partitions` | `true` | Gather partitioned parameters |
| `overlap_comm` | `true` | Overlap communication with computation |
| `reduce_scatter` | `true` | Use reduce-scatter for gradient synchronization |
| `contiguous_gradients` | `true` | Store gradients contiguously in memory |

Sources: [finetune/configs/ds_config_zero2.json:13-19]()

### ZeRO Stage 2 with CPU Offloading
The CPU offload variant extends Stage 2 by moving optimizer states to CPU memory using `offload_optimizer`, significantly reducing GPU memory usage [finetune/configs/ds_config_zero2_offload.json:19-22]().

```mermaid
graph LR
    subgraph "GPU Memory"
        MODEL_PARAMS["Model Parameters<br/>(Replicated)"]
        GRADIENTS["Gradients<br/>(Sharded)"]
        ACTIVATIONS["Activations"]
    end
    
    subgraph "CPU Memory"
        OPTIMIZER_STATE["Optimizer States<br/>(Offloaded via offload_optimizer)"]
    end
    
    subgraph "Code Entity: ds_config_zero2_offload.json"
        OFFLOAD_CONFIG["device: cpu<br/>pin_memory: true"]
    end
    
    MODEL_PARAMS --> GRADIENTS
    GRADIENTS --> OPTIMIZER_STATE
    OFFLOAD_CONFIG --> OPTIMIZER_STATE
```

Sources: [finetune/configs/ds_config_zero2_offload.json:13-23]()

### ZeRO Stage 3 and Offload Variants
ZeRO Stage 3 provides maximum memory efficiency by partitioning model parameters, gradients, and optimizer states across all GPUs. The `ds_config_zero3_offload.json` variant adds the ability to offload both optimizer states and model parameters to CPU [finetune/configs/ds_config_zero3_offload.json:24-31]().

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `stage` | `3` | Enable ZeRO Stage 3 optimization |
| `allgather_bucket_size` | `5e8` | Bucket size for parameter gathering |
| `offload_optimizer` | `device: cpu` | Offload optimizer states to CPU RAM [finetune/configs/ds_config_zero3_offload.json:24-27]() |
| `offload_param` | `device: cpu` | Offload model parameters to CPU RAM [finetune/configs/ds_config_zero3_offload.json:28-31]() |
| `stage3_gather_16bit_weights_on_model_save` | `true` | Gather weights for standard HF saving [finetune/configs/ds_config_zero3.json:23]() |

Sources: [finetune/configs/ds_config_zero3.json:13-24](), [finetune/configs/ds_config_zero3_offload.json:13-32]()

## Mixed Precision Configuration

All configurations support automatic mixed precision training. Training scripts like `sft_dpo.sh` typically enable `bf16` for hardware that supports it [finetune/sft_dpo_trainer/sft_dpo.sh:23]().

### FP16 Configuration
FP16 uses dynamic loss scaling to prevent underflow [finetune/configs/ds_config_zero2.json:2-9]().

| Parameter | Value | Description |
|-----------|-------|-------------|
| `enabled` | `"auto"` | Enabled if requested by training script |
| `loss_scale` | `0` | Enables dynamic loss scaling |
| `loss_scale_window` | `1000` | Window for scaling adjustment |
| `initial_scale_power` | `16` | Initial power of 2 for scaling |

Sources: [finetune/configs/ds_config_zero2.json:2-9](), [finetune/configs/ds_config_zero3.json:2-9]()

### BF16 Configuration
The BF16 configuration relies on the hardware's native range and does not require loss scaling [finetune/configs/ds_config_zero2.json:10-12]().

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `enabled` | `"auto"` | Automatic BF16 activation based on `--bf16` flag |

Sources: [finetune/configs/ds_config_zero2.json:10-12](), [finetune/configs/ds_config_zero3.json:10-12]()

## Training Parameters

The configurations use `"auto"` for several fields to allow the `Trainer` (e.g., `transformers.Trainer`) to populate them based on `TrainingArguments` [finetune/sft_dpo_trainer/finetune_dpo_trainer.py:40-57]().

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `train_batch_size` | `"auto"` | Total batch size across all GPUs |
| `train_micro_batch_size_per_gpu` | `"auto"` | Batch size per GPU per step |
| `gradient_accumulation_steps` | `"auto"` | Number of steps before optimizer update |
| `gradient_clipping` | `1.0` | Global norm clipping threshold |

Sources: [finetune/configs/ds_config_zero2.json:20-23](), [finetune/configs/ds_config_zero3.json:25-28]()

## Performance Profiling

The `flops_profiler` is included in all configs but disabled by default to minimize overhead during standard training [finetune/configs/ds_config_zero2.json:25-36]().

```mermaid
graph TB
    subgraph "Profiling Logic in ds_config files"
        WALL_CLOCK["wall_clock_breakdown: false"]
        FLOPS_PROFILER["flops_profiler.enabled: false"]
    end
    
    subgraph "FLOPS Profiler Settings"
        PROFILE_STEP["profile_step: 1"]
        MODULE_DEPTH["module_depth: -1"]
        TOP_MODULES["top_modules: 1"]
        DETAILED["detailed: true"]
    end
    
    FLOPS_PROFILER --> PROFILE_STEP
    FLOPS_PROFILER --> MODULE_DEPTH
    FLOPS_PROFILER --> TOP_MODULES
    FLOPS_PROFILER --> DETAILED
```

Sources: [finetune/configs/ds_config_zero2.json:24-33](), [finetune/configs/ds_config_zero3.json:29-37]()

## Multi-Node and Hardware Setup

To launch distributed training, the `deepspeed` CLI or `python` with distributed flags is used. In DPO training examples, the script is launched directly via `python` [finetune/sft_dpo_trainer/sft_dpo.sh:6](), but for multi-node setups, DeepSpeed's launcher is recommended.

### Configuration Selection Guidelines

| Scenario | Recommended Configuration | Memory Usage |
|----------|--------------------------|--------------|
| High-end GPUs (e.g., A100 80GB) | `ds_config_zero2.json` | Moderate |
| Mid-range GPUs (e.g., RTX 3090/4090) | `ds_config_zero2_offload.json` | Lower (Uses CPU RAM for Optimizer) |
| Extreme Memory Constraints | `ds_config_zero3.json` | Lowest |
| Single GPU / Limited VRAM | `ds_config_zero3_offload.json` | Absolute Minimum (Uses CPU RAM for Params/Optimizer) |

Sources: [finetune/configs/ds_config_zero2.json:1-33](), [finetune/configs/ds_config_zero3_offload.json:1-46](), [finetune/sft_dpo_trainer/sft_dpo.sh:6-29]()

---

# Page: Additional Fine-tuning Frameworks

# Additional Fine-tuning Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/finetune/ms_swift.md](docs/finetune/ms_swift.md)
- [docs/finetune/trl.md](docs/finetune/trl.md)
- [docs/finetune/unsloth.md](docs/finetune/unsloth.md)
- [docs/finetune/xtuner.md](docs/finetune/xtuner.md)
- [skills/minicpm5-finetune-ms-swift/SKILL.md](skills/minicpm5-finetune-ms-swift/SKILL.md)
- [skills/minicpm5-finetune-trl/SKILL.md](skills/minicpm5-finetune-trl/SKILL.md)
- [skills/minicpm5-finetune-unsloth/SKILL.md](skills/minicpm5-finetune-unsloth/SKILL.md)
- [skills/minicpm5-finetune-xtuner/SKILL.md](skills/minicpm5-finetune-xtuner/SKILL.md)

</details>



This page provides technical documentation for fine-tuning MiniCPM5-1B using specialized third-party frameworks: TRL, ms-swift, unsloth, and xtuner. While the core repository supports standard SFT and LoRA, these frameworks offer specific advantages such as memory efficiency, ModelScope integration, or bare-metal Python control.

## 1. Framework Comparison Guide

The following table outlines the recommended use cases for each additional framework supported by MiniCPM5-1B.

| Framework | Primary Advantage | Best For |
| :--- | :--- | :--- |
| **TRL + PEFT** | Bare-metal control, assistant-only loss | Researchers wanting minimal abstractions and custom loss masking. |
| **ms-swift** | ModelScope ecosystem, broad RLHF support | Users needing DPO/KTO/ORPO/SimPO with mandatory flag safety. |
| **unsloth** | Memory efficiency, JIT kernels | Single-GPU LoRA on consumer hardware (8GB-24GB VRAM). |
| **xtuner** | mmengine-based config system | Users familiar with the InternLM/OpenMMLab ecosystem. |

Sources: [docs/finetune/trl.md:148-154](), [docs/finetune/unsloth.md:169-174](), [docs/finetune/ms_swift.md:82-94]()

## 2. TRL + PEFT (Bare-Metal Recipe)

The TRL (Transformer Reinforcement Learning) implementation utilizes the `SFTTrainer` class in conjunction with PEFT's `LoraConfig`. This approach is characterized by a "bare-metal" Python implementation that avoids YAML configurations in favor of direct code control [docs/finetune/trl.md:1-8]().

### Assistant-Only Loss Implementation
A critical feature of the TRL recipe is the use of `assistant_only_loss=True` within `SFTConfig` [docs/finetune/trl.md:94](). This ensures that gradients are only calculated for tokens generated by the assistant, typically resulting in 10-15% faster training and cleaner convergence [docs/finetune/trl.md:7](). 

To achieve this, the tokenizer's `chat_template` is patched with a training-only Jinja2 template that wraps assistant content in `{% generation %}` blocks [docs/finetune/trl.md:19-38]().

### Data Flow and Class Interaction
The diagram below illustrates how TRL components interact with the MiniCPM5 model and the patched tokenizer.

**TRL Training Architecture**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["JSONL Data"] --> B["datasets.Dataset"]
        C["TRAIN_CHAT_TEMPLATE"] --> D["AutoTokenizer.chat_template"]
    end

    subgraph "Model Configuration"
        E["AutoModelForCausalLM"] --> F["peft.LoraConfig"]
        F --> G["peft.PeftModel"]
    end

    subgraph "Execution"
        H["trl.SFTConfig"] --> I["trl.SFTTrainer"]
        B --> I
        D --> I
        G --> I
        I --> J["trainer.train()"]
    end

    J --> K["adapter_model.safetensors"]
```
Sources: [docs/finetune/trl.md:45-106](), [skills/minicpm5-finetune-trl/SKILL.md:52-70]()

## 3. ms-swift (ModelScope Toolkit)

`ms-swift` is the official ModelScope fine-tuning toolkit. For MiniCPM5-1B, it operates as a wrapper around the `llama` model type and `chatml` template [docs/finetune/ms_swift.md:3]().

### Mandatory Configuration Flags
Because MiniCPM5 shares its disk-level architecture and tokenizer with other Llama-family models, `ms-swift` requires two mandatory flags to prevent auto-detection errors:
1. `--model_type llama` [docs/finetune/ms_swift.md:30]()
2. `--template chatml` [docs/finetune/ms_swift.md:31]()

Failure to provide these results in a `ValueError` as the framework refuses to guess between multiple possible Llama variants [docs/finetune/ms_swift.md:50-54]().

### Supported Algorithms
Beyond standard SFT, `ms-swift` natively supports RLHF variants including DPO, KTO, ORPO, and SimPO by switching the `rlhf_type` flag [docs/finetune/ms_swift.md:84-94](). Note that `ms-swift` 4.x renamed `--train_type` to `--tuner_type` [skills/minicpm5-finetune-ms-swift/SKILL.md:10]().

Sources: [docs/finetune/ms_swift.md:5-6](), [skills/minicpm5-finetune-ms-swift/SKILL.md:3-10]()

## 4. Unsloth (Memory-Efficient LoRA)

Unsloth provides a high-performance wrapper for TRL's `SFTTrainer`, utilizing custom Triton kernels and JIT compilation to reduce memory overhead [docs/finetune/unsloth.md:3]().

### Memory Optimization
Unsloth provides a ~2× reduction in VRAM usage, making it ideal for long-context fine-tuning on consumer GPUs. It replaces vanilla gradient checkpointing with a custom implementation (`use_gradient_checkpointing="unsloth"`) that is 30% more efficient than the standard Transformers version [docs/finetune/unsloth.md:52]().

### Component Mapping
The following diagram bridges the Natural Language concepts of memory optimization to the specific code entities in the Unsloth framework.

**Unsloth Memory Optimization Entities**
```mermaid
graph LR
    subgraph "Natural Language Space"
        M1["Memory Reduction"]
        M2["Kernel Acceleration"]
        M3["Inference Speedup"]
    end

    subgraph "Code Entity Space"
        M1 --- C1["FastLanguageModel.from_pretrained"]
        M1 --- C2["use_gradient_checkpointing='unsloth'"]
        M2 --- C3["JIT_Kernels"]
        M3 --- C4["FastLanguageModel.for_inference"]
    end
    
    C1 --> C5["unsloth.FastLanguageModel"]
    C4 --> C5
```
Sources: [docs/finetune/unsloth.md:35-54](), [docs/finetune/unsloth.md:137](), [skills/minicpm5-finetune-unsloth/SKILL.md:6-12]()

## 5. xtuner (mmengine-based SFT)

`xtuner` uses a Python-based configuration system powered by `mmengine`. It maps MiniCPM5-1B to the `qwen_chat` prompt template, which is functionally equivalent to ChatML [docs/finetune/xtuner.md:3]().

### Key Implementation Details
*   **Prompt Template**: Use `PROMPT_TEMPLATE.qwen_chat`. Do NOT use `llama3_chat`, as the header IDs are incompatible with MiniCPM5 [docs/finetune/xtuner.md:136]().
*   **Learning Rate Scheduler**: The `start_factor` in `LinearLR` must be set to `1e-2`. The default `1e-5` in many xtuner templates results in an effective learning rate that is too low for convergence [docs/finetune/xtuner.md:138]().
*   **Data Mapping**: The `openai_map_fn` is used to convert standard messages-format JSONL into the internal format required by the `process_hf_dataset` function [docs/finetune/xtuner.md:88]().

### Framework Entity Relationship
This diagram shows the relationship between `mmengine` components and `xtuner` specific classes.

**xtuner Entity Relationship**
```mermaid
graph TD
    subgraph "mmengine Runner"
        R["TrainLoop"] --> H["DefaultHooks"]
        H --> C["CheckpointHook"]
        H --> L["LoggerHook"]
    end

    subgraph "xtuner Model"
        S["SupervisedFinetune"] --> LLM["AutoModelForCausalLM"]
        S --> LORA["peft.LoraConfig"]
    end

    subgraph "Data Pipeline"
        P["process_hf_dataset"] --> O["openai_map_fn"]
        O --> T["template_map_fn_factory"]
    end

    R --> S
    P --> R
```
Sources: [docs/finetune/xtuner.md:65-94](), [skills/minicpm5-finetune-xtuner/SKILL.md:31-48]()

## 6. Common Pitfalls & Troubleshooting

### Version Conflicts
*   **LLaMA-Factory vs. ms-swift**: LLaMA-Factory 0.9.3 pins `transformers==4.52`, while `ms-swift` requires newer versions. Use separate conda environments or `PYTHONNOUSERSITE=1` [docs/finetune/ms_swift.md:124-127]().
*   **unsloth vs. vLLM**: If using both in the same environment, you must pin `transformers==4.57.3` due to unsloth's vLLM coexistence patch [docs/finetune/unsloth.md:5]().

### Training Quality
*   **Tokenizer Preservation**: Always re-load the original tokenizer for inference. Patched templates (like the one used in TRL) are for training only and do not include necessary tokens for "think" mode or tool-calling [docs/finetune/trl.md:41]().
*   **Loss Convergence**: If loss does not decrease in TRL with `assistant_only_loss=True`, verify that the training template contains the `{% generation %}` block [docs/finetune/trl.md:157-160]().
*   **xtuner start_factor**: Ensure `start_factor=1e-2` in `LinearLR` to avoid extremely low effective learning rates during the warmup phase [docs/finetune/xtuner.md:138]().

Sources: [docs/finetune/trl.md:122-130](), [docs/finetune/unsloth.md:15-20](), [skills/minicpm5-finetune-ms-swift/SKILL.md:108](), [docs/finetune/xtuner.md:138-140]()

---

# Page: MiniCPM-SALA Fine-tuning

# MiniCPM-SALA Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minicpm_sala/finetune/README.md](minicpm_sala/finetune/README.md)
- [minicpm_sala/finetune/llama_factory/configs/minicpm_sft.yaml](minicpm_sala/finetune/llama_factory/configs/minicpm_sft.yaml)
- [minicpm_sala/finetune/llama_factory/configs/minicpm_sft_lora.yaml](minicpm_sala/finetune/llama_factory/configs/minicpm_sft_lora.yaml)
- [minicpm_sala/finetune/trainer/configs/accelerate/fsdp_config.yaml](minicpm_sala/finetune/trainer/configs/accelerate/fsdp_config.yaml)
- [minicpm_sala/finetune/trainer/configs/deepspeed/ds_config_zero3.json](minicpm_sala/finetune/trainer/configs/deepspeed/ds_config_zero3.json)
- [minicpm_sala/finetune/trainer/finetune.py](minicpm_sala/finetune/trainer/finetune.py)

</details>



The MiniCPM-SALA model, a hybrid architecture combining Sparse Attention and Linear Attention, supports various fine-tuning workflows to adapt its million-token context capabilities to specific downstream tasks [minicpm_sala/finetune/README.md:1-8](). Training is supported via the **Hugging Face Transformers Trainer** (utilizing DeepSpeed ZeRO and Accelerate FSDP) and the **LLaMA-Factory** framework [minicpm_sala/finetune/README.md:11-13, 135-137]().

## Training Methodologies and Configurations

MiniCPM-SALA supports two primary fine-tuning modes:
*   **Full-Parameter Fine-tuning:** Updates all model weights. This is typically managed via DeepSpeed ZeRO-3 to handle memory requirements [minicpm_sala/finetune/README.md:15, 67-92]().
*   **LoRA (Low-Rank Adaptation):** A parameter-efficient approach using the `peft` library. It injects trainable rank decomposition matrices into specific layers [minicpm_sala/finetune/README.md:16, 183-199]().

### Fine-tuning Execution Flow
The following diagram illustrates the data flow from raw JSON messages through the `SupervisedDataset` class into the `Trainer` pipeline.

**MiniCPM-SALA Fine-tuning Pipeline**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["JSON Dataset (ChatML)"] --> B["SupervisedDataset Class"]
        B --> C["preprocessing()"]
        C --> D["Loss Masking (ignore_index=-100)"]
    end

    subgraph "Model Loading (finetune.py)"
        E["load_model_and_tokenizer()"] --> F{"use_lora?"}
        F -- "Yes" --> G["get_peft_model()"]
        F -- "No" --> H["Full Model"]
        G --> I["MiniCPM-SALA + LoRA Adapters"]
        H --> I
    end

    subgraph "Distributed Training"
        I --> J["Transformers Trainer"]
        K["DeepSpeed ZeRO-3 / FSDP"] -.-> J
        J --> L["Model Checkpoints"]
    end
```
Sources: [minicpm_sala/finetune/trainer/finetune.py:49-132](), [minicpm_sala/finetune/trainer/finetune.py:138-199](), [minicpm_sala/finetune/README.md:65-94]()

## Data Pipeline and Loss Masking

The fine-tuning implementation uses a specific dialogue format convention to handle multi-turn conversations efficiently. The `SupervisedDataset` class [minicpm_sala/finetune/trainer/finetune.py:49]() processes messages by applying different `loss_mask` values based on the speaker role.

*   **System and User roles:** Tokens are assigned `ignore_index` (-100), ensuring the model does not calculate loss on prompts [minicpm_sala/finetune/trainer/finetune.py:88-103]().
*   **Assistant role:** Tokens are assigned their actual `content_ids`, enabling the model to learn the response generation [minicpm_sala/finetune/trainer/finetune.py:104-111]().

**Data Formatting Logic**
```mermaid
graph LR
    subgraph "ChatML Message"
        M1["role: 'user'"]
        M2["role: 'assistant'"]
    end

    subgraph "SupervisedDataset.preprocessing"
        M1 --> P1["tokenizer.apply_chat_template"]
        P1 --> L1["label_ids: [-100, -100, ...]"]
        
        M2 --> P2["tokenizer.encode"]
        P2 --> L2["label_ids: [token_id, token_id, ...]"]
    end

    L1 --> Out["Training Batch"]
    L2 --> Out
```
Sources: [minicpm_sala/finetune/trainer/finetune.py:78-132](), [minicpm_sala/finetune/README.md:27-45]()

## Framework Integrations

### 1. Hugging Face Transformers Trainer
The `finetune.py` script serves as the main entry point for standard training [minicpm_sala/finetune/trainer/finetune.py:1-15](). It supports:
*   **DeepSpeed ZeRO-3:** Recommended for full-parameter tuning to distribute states across multiple GPUs. The `ds_config_zero3.json` file configures Stage 3 optimization, enabling `allgather_partitions` and `reduce_scatter` to manage large model parameters [minicpm_sala/finetune/README.md:67-92](), [minicpm_sala/finetune/trainer/configs/deepspeed/ds_config_zero3.json:13-24]().
*   **Accelerate FSDP:** An alternative for multi-node large-scale training using Fully Sharded Data Parallelism. The `fsdp_config.yaml` specifies a `FULL_SHARD` strategy and `TRANSFORMER_BASED_WRAP` for efficient memory management [minicpm_sala/finetune/README.md:101-128](), [minicpm_sala/finetune/trainer/configs/accelerate/fsdp_config.yaml:5-11]().
*   **QLoRA:** 4-bit quantization of the base model using `BitsAndBytesConfig` (NF4 type with double quantization) combined with LoRA adapters [minicpm_sala/finetune/trainer/finetune.py:157-176]().

### 2. LLaMA-Factory
MiniCPM-SALA is compatible with LLaMA-Factory for advanced training stages including Supervised Fine-Tuning (SFT), Direct Preference Optimization (DPO), and Kahneman-Tversky Optimization (KTO) [minicpm_sala/finetune/README.md:135-137]().

**Configuration Requirements:**
*   **Template:** Must use `template: cpm4` in the YAML configuration [minicpm_sala/finetune/llama_factory/configs/minicpm_sft.yaml:16]().
*   **Dataset Registry:** Datasets must be registered in `dataset_info.json` with appropriate column mapping for `messages` or `chosen`/`rejected` pairs [minicpm_sala/finetune/README.md:154-190]().

## Configuration Reference

### Training Arguments
Key parameters in `TrainingArguments` [minicpm_sala/finetune/trainer/finetune.py:35-47]():
| Parameter | Default | Description |
| :--- | :--- | :--- |
| `model_max_length` | 512 | Max sequence length (padded/truncated) [minicpm_sala/finetune/trainer/finetune.py:39-44]() |
| `use_lora` | `False` | Enables LoRA adapter injection [minicpm_sala/finetune/trainer/finetune.py:45]() |
| `qlora` | `False` | Enables 4-bit quantization (requires `use_lora`) [minicpm_sala/finetune/trainer/finetune.py:46, 158]() |
| `bf16` | `False` | Uses BFloat16 precision for training [minicpm_sala/finetune/trainer/finetune.py:151]() |

### LoRA Target Modules
When `use_lora` is enabled, the script automatically identifies target modules. For MiniCPM-SALA (based on the MiniCPM4/3 lineage), the implementation targets specific projection layers [minicpm_sala/finetune/trainer/finetune.py:186-193]():
*   **MiniCPM3 Architecture:** `q_a_proj`, `kv_a_proj_with_mqa`, `q_b_proj`, `kv_b_proj`.
*   **Standard Architecture:** `q_proj`, `v_proj`.

Sources: [minicpm_sala/finetune/trainer/finetune.py:186-193](), [minicpm_sala/finetune/llama_factory/configs/minicpm_sft_lora.yaml:8](), [minicpm_sala/finetune/README.md:96-97]()

---

# Page: Model Quantization

# Model Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quantize/awq_quantize.py](quantize/awq_quantize.py)
- [quantize/gptq_quantize.py](quantize/gptq_quantize.py)
- [quantize/quantize_eval.py](quantize/quantize_eval.py)
- [quantize/quantize_eval.sh](quantize/quantize_eval.sh)
- [quantize/readme.md](quantize/readme.md)

</details>



## Purpose and Scope

Model quantization in MiniCPM reduces memory footprint and computational requirements by converting model weights from higher precision (typically 16-bit) to lower precision formats (4-bit or 8-bit) while maintaining acceptable performance. This system supports three primary quantization methods: AWQ (Activation-aware Weight Quantization), GPTQ (General Purpose Quantization), and BitsAndBytes quantization.

For fine-tuning quantized models, see [LoRA Fine-tuning](#5.2) and [LLaMA-Factory Integration](#5.4). For inference with quantized models, see [Inference and Deployment](#4).

> **Note:** The scripts in the `quantize/` directory primarily support the MiniCPM 1B / 2B and MiniCPM3 series. For MiniCPM5-1B and newer models, deployment-specific quantization formats like GGUF or MLX are recommended. [quantize/readme.md:1-4]()

## Quantization Methods Overview

The MiniCPM quantization system provides three distinct approaches, each with specific trade-offs between compression ratio, inference speed, and model quality:

```mermaid
graph TB
    subgraph "Quantization Methods"
        AWQ["AWQ Quantization<br/>AutoAWQForCausalLM<br/>4-bit/8-bit weights"]
        GPTQ["GPTQ Quantization<br/>AutoGPTQForCausalLM<br/>2-bit/3-bit/4-bit weights"]
        BNB["BitsAndBytes<br/>BnbQuantizationConfig<br/>4-bit/8-bit with NF4"]
    end
    
    subgraph "Calibration Data Sources"
        WIKI["WikiText Dataset<br/>load_wikitext()"]
        ALPACA["Alpaca Dataset<br/>load_alpaca()"]
        CUSTOM["Custom Data<br/>load_cust_data()"]
    end
    
    subgraph "Evaluation Framework"
        EVAL["Perplexity Evaluation<br/>evaluate_perplexity()"]
        MEMORY["GPU Memory Usage<br/>GPUtil monitoring"]
    end
    
    WIKI --> AWQ
    ALPACA --> GPTQ
    CUSTOM --> AWQ
    
    AWQ --> EVAL
    GPTQ --> EVAL
    BNB --> EVAL
    
    AWQ --> MEMORY
    GPTQ --> MEMORY
    BNB --> MEMORY
```

**Sources:** [quantize/awq_quantize.py:1-75](), [quantize/gptq_quantize.py:1-243](), [quantize/quantize_eval.py:1-133]()

## AWQ Quantization Implementation

AWQ quantization uses activation-aware weight quantization to preserve model performance during compression. The implementation centers around the `AutoAWQForCausalLM` class with configurable calibration data sources. For details, see [AWQ Quantization](#6.1).

### AWQ Configuration and Data Loading

```mermaid
graph TB
    subgraph "AWQ Configuration"
        CONFIG["quant_config<br/>{zero_point: True<br/>q_group_size: 128<br/>w_bit: 4<br/>version: GEMM}"]
        PATHS["Path Configuration<br/>model_path<br/>quant_path<br/>quant_data_path"]
        SAMPLES["quant_samples = 512"]
    end
    
    subgraph "Data Loading Functions"
        WIKI_FUNC["load_wikitext()<br/>Dataset text filtering"]
        ALPACA_FUNC["load_alpaca()<br/>chat template formatting<br/>concatenate_data()"]
        CUSTOM_FUNC["load_cust_data()<br/>tokenizer.apply_chat_template()"]
    end
    
    subgraph "Model Operations"
        LOAD["AutoAWQForCausalLM.from_pretrained()"]
        QUANTIZE["model.quantize()<br/>calib_data parameter"]
        SAVE["model.save_quantized()<br/>tokenizer.save_pretrained()"]
    end
    
    CONFIG --> QUANTIZE
    PATHS --> LOAD
    SAMPLES --> WIKI_FUNC
    SAMPLES --> ALPACA_FUNC
    
    WIKI_FUNC --> QUANTIZE
    ALPACA_FUNC --> QUANTIZE
    CUSTOM_FUNC --> QUANTIZE
    
    LOAD --> QUANTIZE
    QUANTIZE --> SAVE
```

The AWQ quantization process supports multiple data sources through specialized loading functions. The `load_wikitext()` function filters text by length and content quality [quantize/awq_quantize.py:61-63](), while `load_alpaca()` processes instruction-following data with proper chat formatting [quantize/awq_quantize.py:29-59]().

**Sources:** [quantize/awq_quantize.py:9-23](), [quantize/awq_quantize.py:61-67]()

### AWQ Chat Template Processing

The AWQ implementation handles different model architectures through conditional chat template application:

| Model Architecture | Template Processing | Format |
|-------------------|-------------------|--------|
| `MiniCPM3ForCausalLM` | `tokenizer.apply_chat_template()` | Standard ChatML-style format [quantize/awq_quantize.py:52-54]() |
| Other architectures | Custom format | `<用户>instruction<AI>output` [quantize/awq_quantize.py:55-56]() |

**Sources:** [quantize/awq_quantize.py:52-56]()

## GPTQ Quantization Implementation

GPTQ quantization provides efficient compression with support for 2-bit, 3-bit, and 4-bit quantization. The implementation requires a specialized AutoGPTQ fork with MiniCPM compatibility. For details, see [GPTQ Quantization](#6.2).

### GPTQ Architecture and Configuration

The GPTQ implementation uses a sophisticated data processing pipeline that handles conversation formatting and length constraints. The `tokenize()` function [quantize/gptq_quantize.py:44-83]() applies chat templates and ensures proper truncation to `model_max_length`.

Key optimization features include:
- Triton kernel acceleration via `use_triton` parameter [quantize/gptq_quantize.py:132-135]().
- Metadata preservation using `copy_missing_files()` to ensure configuration files are transferred to the quantized directory [quantize/gptq_quantize.py:26-34]().

**Sources:** [quantize/gptq_quantize.py:35-103](), [quantize/gptq_quantize.py:182-222]()

## BitsAndBytes Integration

BitsAndBytes quantization integrates directly with the Transformers library through `BitsAndBytesConfig` (or `BnbQuantizationConfig` in evaluation contexts). This method supports both 4-bit and 8-bit quantization with specialized data types. For details, see [BitsAndBytes Quantization](#6.3).

### BitsAndBytes Configuration Structure

```mermaid
graph LR
    subgraph "BnbQuantizationConfig Parameters"
        LOAD4["load_in_4bit: True"]
        DTYPE["bnb_4bit_compute_dtype<br/>torch.bfloat16"]
        QTYPE["bnb_4bit_quant_type<br/>nf4"]
        DOUBLE["bnb_4bit_use_double_quant<br/>True"]
    end
    
    subgraph "Model Loading"
        CONFIG_CREATE["BnbQuantizationConfig()"]
        MODEL_LOAD["AutoModelForCausalLM<br/>quantization_config"]
    end
    
    LOAD4 --> CONFIG_CREATE
    DTYPE --> CONFIG_CREATE
    QTYPE --> CONFIG_CREATE
    DOUBLE --> CONFIG_CREATE
    
    CONFIG_CREATE --> MODEL_LOAD
```

The BitsAndBytes implementation frequently uses Normal Float 4-bit (NF4) quantization, which is specifically designed for neural network weights following normal distributions [quantize/quantize_eval.py:123](), [quantize/readme.md:20]().

**Sources:** [quantize/quantize_eval.py:122-123](), [quantize/readme.md:15-27]()

## Quantization Evaluation Framework

The evaluation system measures quantization impact through perplexity calculation and memory usage monitoring. For details, see [Quantization Evaluation](#6.4).

### Perplexity Evaluation Implementation

```mermaid
graph TB
    subgraph "Evaluation Pipeline"
        DATA_LOAD["load_dataset()<br/>WikiText test split"]
        TOKENIZE["tokenizer()<br/>return_tensors=pt"]
        CHUNKING ["Sequence Chunking<br/>seqlen = 2048"]
    end
    
    subgraph "Perplexity Calculation"
        FORWARD["model.forward()<br/>logits computation"]
        LOSS_CALC["CrossEntropyLoss<br/>shift_logits processing"]
        PPL_COMPUTE["torch.exp()<br/>final perplexity"]
    end
    
    subgraph "Memory Monitoring"
        GPU_USAGE["GPUtil.getGPUs()[0]<br/>memoryUsed tracking"]
    end
    
    DATA_LOAD --> TOKENIZE
    TOKENIZE --> CHUNKING
    CHUNKING --> FORWARD
    FORWARD --> LOSS_CALC
    LOSS_CALC --> PPL_COMPUTE
    
    PPL_COMPUTE --> GPU_USAGE
```

The `evaluate_perplexity()` function [quantize/quantize_eval.py:50-85]() processes text in 2048-token chunks and computes negative log-likelihood using shifted logits to account for autoregressive prediction. GPU memory is tracked via `GPUtil` to measure the actual footprint reduction [quantize/quantize_eval.py:95-96]().

**Sources:** [quantize/quantize_eval.py:50-85](), [quantize/quantize_eval.py:95-132]()

### Comparative Evaluation Process

The shell script `quantize_eval.sh` orchestrates the evaluation process by calling `quantize_eval.py` with appropriate model paths for AWQ, GPTQ, and BnB models [quantize/quantize_eval.sh:3-8]().

**Sources:** [quantize/quantize_eval.py:87-132](), [quantize/quantize_eval.sh:1-8]()

---

# Page: AWQ Quantization

# AWQ Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quantize/awq_quantize.py](quantize/awq_quantize.py)
- [quantize/gptq_quantize.py](quantize/gptq_quantize.py)
- [quantize/quantize_data/alpaca_data_cleaned.json](quantize/quantize_data/alpaca_data_cleaned.json)
- [quantize/quantize_data/wikitext/wikitext/wikitext-2-raw-v1/0.0.0/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-test.arrow](quantize/quantize_data/wikitext/wikitext/wikitext-2-raw-v1/0.0.0/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-test.arrow)
- [quantize/quantize_eval.py](quantize/quantize_eval.py)
- [quantize/quantize_eval.sh](quantize/quantize_eval.sh)

</details>



AWQ (Activation-aware Weight Quantization) is a quantization technique that reduces model memory footprint by compressing weights to 4-bit or 8-bit precision while maintaining model performance through activation-aware calibration. This page covers the AWQ quantization implementation for MiniCPM models using the `AutoAWQ` library.

For information about other quantization methods, see [GPTQ Quantization](6.2) and [BitsAndBytes Quantization](6.3). For performance comparison across quantization methods, see [Quantization Evaluation](6.4).

## Overview

AWQ quantization works by analyzing activation patterns during calibration to determine optimal quantization parameters for each weight group. The implementation uses the `AutoAWQForCausalLM` class from the `AutoAWQ` library to perform model quantization with configurable precision and grouping strategies.

## AWQ Quantization Workflow

The diagram below illustrates the data flow from model loading through calibration data preparation to the final quantized artifact.

### Quantization Pipeline Data Flow
```mermaid
graph TB
    subgraph "Model Loading"
        MP["model_path"]
        MODEL["AutoAWQForCausalLM.from_pretrained()"]
        TOKENIZER["AutoTokenizer.from_pretrained()"]
        MP --> MODEL
        MP --> TOKENIZER
    end
    
    subgraph "Calibration Data Preparation"
        WIKI["load_wikitext()"]
        ALPACA["load_alpaca()"]  
        CUSTOM["load_cust_data()"]
        CALIBDATA["calib_data"]
        WIKI --> CALIBDATA
        ALPACA --> CALIBDATA
        CUSTOM --> CALIBDATA
    end
    
    subgraph "Quantization Configuration"
        ZEROPOINT["zero_point: True"]
        GROUPSIZE["q_group_size: 128"]
        WBIT["w_bit: 4"]
        VERSION["version: GEMM"]
        CONFIG["quant_config"]
        ZEROPOINT --> CONFIG
        GROUPSIZE --> CONFIG
        WBIT --> CONFIG
        VERSION --> CONFIG
    end
    
    subgraph "Quantization Process"
        QUANTIZE["model.quantize()"]
        SAVE["model.save_quantized()"]
        TOKENSAVE["tokenizer.save_pretrained()"]
        MODEL --> QUANTIZE
        TOKENIZER --> QUANTIZE
        CONFIG --> QUANTIZE
        CALIBDATA --> QUANTIZE
        QUANTIZE --> SAVE
        QUANTIZE --> TOKENSAVE
    end
    
    QP["quant_path"]
    SAVE --> QP
    TOKENSAVE --> QP
```
Sources: [quantize/awq_quantize.py:2-3](), [quantize/awq_quantize.py:24-75]()

## Configuration Parameters

The AWQ quantization process is controlled by the `quant_config` dictionary that specifies precision and optimization settings:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `zero_point` | bool | `True` | Enable zero-point quantization |
| `q_group_size` | int | `128` | Group size for weight quantization |
| `w_bit` | int | `4` | Weight precision in bits (typically 4 or 8) |
| `version` | str | `"GEMM"` | Quantization kernel version |
| `quant_samples` | int | `512` | Number of calibration samples |

Sources: [quantize/awq_quantize.py:9-10]()

## Calibration Data Preparation

AWQ quantization requires calibration data to analyze activation patterns. The implementation supports three data loading strategies:

### WikiText Dataset
Loads raw text from the WikiText dataset using `load_dataset`, filtering for non-empty lines with a minimum word count.
```mermaid
graph LR
    WIKIDATASET["load_dataset(quant_data_path)"]
    WIKIFILTER["Filter: text.strip() != '' and len(text.split(' ')) > 20"]
    WIKISAMPLE["[:quant_samples]"]
    WIKIDATA["WikiText calibration data"]
    
    WIKIDATASET --> WIKIFILTER
    WIKIFILTER --> WIKISAMPLE
    WIKISAMPLE --> WIKIDATA
```
Sources: [quantize/awq_quantize.py:61-63]()

### Alpaca Dataset
Processes instruction-following data. It applies the appropriate chat template based on the model architecture via `tokenizer.apply_chat_template`.
```mermaid
graph TB
    ALPACADATASET["load_dataset(quant_data_path)"]
    ALPACAMAP["concatenate_data()"]
    CHATTEMPLATE["tokenizer.apply_chat_template()"]
    ALPACADATA["Alpaca calibration data"]
    
    ALPACADATASET --> ALPACAMAP
    ALPACAMAP --> CHATTEMPLATE
    CHATTEMPLATE --> ALPACADATA
    
    subgraph "Chat Template Conversion"
        SYSMSG["system: instruction"]
        USERMSG["user: input"] 
        ASSMSG["assistant: output"]
        SYSMSG --> USERMSG
        USERMSG --> ASSMSG
    end
```
Sources: [quantize/awq_quantize.py:29-59]()

### Custom Data
Custom conversation data can be provided directly as a list of chat message arrays (dictionaries with `role` and `content`), which are then processed using `tokenizer.apply_chat_template` within `load_cust_data`.
Sources: [quantize/awq_quantize.py:11-23](), [quantize/awq_quantize.py:65-67]()

## Implementation Details

### Model Architecture Detection
The `concatenate_data` function detects `MiniCPM3ForCausalLM` models to apply the standardized chat template. For other architectures, it defaults to a legacy `<用户>` / `<AI>` format.

```python
if model.config.architectures == ["MiniCPM3ForCausalLM"]:
    print(tokenizer.decode(tokenizer.apply_chat_template(line)))
    return {"text":tokenizer.decode(tokenizer.apply_chat_template(line))}
else:
    return {"text": '<用户>'+x['instruction']  + x['input'] + '<AI>' + '\n' + x['output']}
```
Sources: [quantize/awq_quantize.py:52-56]()

### Quantization and Persistence
The core quantization operation uses the `model.quantize()` method, followed by saving the quantized weights and the tokenizer to the target directory using `save_quantized` and `save_pretrained`.

```python
# Quantize	
model.quantize(tokenizer, quant_config=quant_config, calib_data=load_wikitext(quant_data_path=quant_data_path))	
# Save quantized model	
model.save_quantized(quant_path)	
tokenizer.save_pretrained(quant_path)
```
Sources: [quantize/awq_quantize.py:69-73]()

## Evaluation and Comparison

AWQ quantized models can be evaluated using the `quantize_eval.py` script, which measures perplexity via `evaluate_perplexity` and monitors GPU memory usage via `GPUtil`.

### Evaluation Execution Flow
```mermaid
graph TB
    subgraph "Model Loading (quantize_eval.py)"
        AWQ_LOAD["AutoAWQForCausalLM.from_quantized(fuse_layers=True)"]
        HF_LOAD["AutoModelForCausalLM.from_pretrained()"]
    end
    
    subgraph "Evaluation Pipeline"
        PPL_FUNC["evaluate_perplexity()"]
        WIKI_TEST["load_dataset(data_path, split='test')"]
        GPU_MONITOR["GPUtil.getGPUs()[0].memoryUsed"]
    end
    
    AWQ_LOAD --> PPL_FUNC
    HF_LOAD --> PPL_FUNC
    WIKI_TEST --> PPL_FUNC
    PPL_FUNC --> GPU_MONITOR
```

The evaluation script loads AWQ models using the `from_quantized` method:
```python
from awq import AutoAWQForCausalLM
model = AutoAWQForCausalLM.from_quantized(args.awq_path, fuse_layers=True, device_map={"":'cuda:0'})
```
Sources: [quantize/quantize_eval.py:101-103]()

### Comparison with Other Methods
The evaluation framework allows side-by-side comparison of AWQ, GPTQ, and BitsAndBytes (BnB) models using the `quantize_eval.sh` shell script.
Sources: [quantize/quantize_eval.sh:3-8]()

---

# Page: GPTQ Quantization

# GPTQ Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quantize/awq_quantize.py](quantize/awq_quantize.py)
- [quantize/gptq_quantize.py](quantize/gptq_quantize.py)
- [quantize/quantize_data/wikitext/wikitext/wikitext-2-raw-v1/0.0.0/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-train.arrow](quantize/quantize_data/wikitext/wikitext/wikitext-2-raw-v1/0.0.0/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-train.arrow)
- [quantize/quantize_data/wikitext/wikitext/wikitext-2-raw-v1/0.0.0/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-validation.arrow](quantize/quantize_data/wikitext/wikitext/wikitext-2-raw-v1/0.0.0/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-validation.arrow)
- [quantize/quantize_eval.py](quantize/quantize_eval.py)
- [quantize/quantize_eval.sh](quantize/quantize_eval.sh)

</details>



## Purpose and Scope

This document explains how to use the GPTQ (Generative Pre-trained Transformer Quantization) algorithm to quantize MiniCPM models using the AutoGPTQ library integration. GPTQ applies post-training quantization that reduces model weight precision from 16/32-bit to 2-4 bits, significantly reducing memory footprint while preserving model performance through layer-by-layer optimization.

## 1. Overview of GPTQ Quantization

GPTQ quantization reduces the precision of model weights from full precision (typically 16 or 32 bits) to lower precision (2, 3, or 4 bits) through a layer-by-layer reconstruction process. This significantly reduces model size and memory requirements while maintaining model quality for inference.

```mermaid
flowchart LR
    A["Pre-trained MiniCPM Model<br>(BF16/FP16/FP32)"] --> B["GPTQ Quantization Process"]
    C["Calibration Data"] --> B
    B --> D["Quantized MiniCPM Model<br>(2-4 bit precision)"]
    
    subgraph "Benefits"
        D --> E["Reduced Model Size<br>(4-8x smaller)"]
        D --> F["Lower Memory Usage"]
        D --> G["Faster Inference"]
    end
```

Sources: [quantize/gptq_quantize.py:1-243]()

## 2. AutoGPTQ Fork Requirements

The GPTQ quantization implementation requires a MiniCPM-specific fork of AutoGPTQ to ensure architectural compatibility. Users must clone the specific branch corresponding to the MiniCPM version being quantized:

```bash
git clone https://github.com/LDLINGLINGLING/AutoGPTQ/tree/minicpm_gptq
cd Autogptq
# For MiniCPM 3.0
git checkout minicpm3
# For MiniCPM 2.0
git checkout minicpm_autogptq
pip install -e .
```

The custom branches modify AutoGPTQ's `AutoGPTQForCausalLM` and `BaseQuantizeConfig` classes to handle MiniCPM's model architecture and tokenization requirements.

Sources: [quantize/gptq_quantize.py:1-12]()

## 3. GPTQ Quantization Lifecycle

The quantization workflow is managed through the `main()` function in `gptq_quantize.py`, covering initialization, data preparation, algorithm execution, and artifact preservation.

### 3.1 Model Loading with AutoGPTQForCausalLM

The quantization workflow initializes models using the `AutoGPTQForCausalLM` class and configures quantization parameters through `BaseQuantizeConfig`:

```mermaid
flowchart LR
    A["AutoTokenizer.from_pretrained()"] --> B["AutoGPTQForCausalLM.from_pretrained()"]
    C["BaseQuantizeConfig(bits, group_size, desc_act)"] --> B
    D["max_memory configuration"] --> B
    B --> E["Loaded model ready for quantization"]
```

The `main()` function in `gptq_quantize.py` handles model initialization with memory management and trust configurations for remote code execution.

Sources: [quantize/gptq_quantize.py:177-187]()

### 3.2 Calibration Data Processing

The `load_data()` function processes JSON datasets and converts them into tokenized calibration samples. It supports instruction-based datasets with `instruction`, `input`, and `output` fields.

```mermaid
flowchart TD
    A["JSON Dataset<br>(instruction, input, output)"] --> B["load_data()"]
    B --> C["Dataset.from_generator()"]
    C --> D["dataset.map(tokenize, batched=True)"]
    D --> E["torch.LongTensor conversion"]
    E --> F["examples_for_quant<br>{input_ids, attention_mask}"]
```

The `tokenize()` function within `load_data()` handles chat template formatting. It constructs conversation lines and applies the tokenizer's chat template to generate `input_ids` and `attention_mask` for the quantization process.

Sources: [quantize/gptq_quantize.py:35-103](), [quantize/gptq_quantize.py:189-192]()

### 3.3 GPTQ Algorithm Execution

The `model.quantize()` method executes the GPTQ algorithm. The implementation supports Triton kernel optimization and timing measurement to track quantization overhead.

```mermaid
flowchart LR
    A["model.quantize()"] --> B["batch_size processing"]
    B --> C["use_triton acceleration"]
    C --> D["autotune_warmup_after_quantized"]
    D --> E["Quantized model weights"]
    
    F["time.time() measurement"] --> A
    E --> G["quantization timing output"]
```

Sources: [quantize/gptq_quantize.py:194-202]()

### 3.4 Artifact Preservation and File Management

After the weights are quantized, the system saves the model and ensures all metadata is preserved using `copy_missing_files()`.

```python
model.save_quantized(args.quantized_model_dir)
tokenizer.save_pretrained(args.quantized_model_dir)
copy_missing_files(args.pretrained_model_dir, args.quantized_model_dir)
```

The `copy_missing_files()` function ensures model directory completeness by selectively copying non-binary configuration files that aren't generated by the quantization process.

```mermaid
flowchart TD
    A["os.listdir(src_path)"] --> B["os.listdir(dst_path)"]
    B --> C["File filtering logic"]
    
    C --> D["Exclude .bin files"]
    C --> E["Exclude .json files"]
    C --> F["Exclude hidden files (.*)"]
    
    D --> G["shutil.copy2() preserved files"]
    E --> G
    F --> G
```

Sources: [quantize/gptq_quantize.py:26-34](), [quantize/gptq_quantize.py:207-210]()

## 4. Configuration Parameters

The key configuration parameters for GPTQ quantization are managed via `ArgumentParser`:

| Parameter | Description | Default Value | Recommended Range |
|-----------|-------------|---------------|------------------|
| `bits` | Quantization bit precision | 4 | 2-4 (don't use 8 bit) |
| `group_size` | Size of weight groups for quantization | 128 | 32-128 (or -1 for no grouping) |
| `desc_act` | Whether to use activation-aware quantization | True | True/False |
| `num_samples` | Number of calibration samples | 256 | 128-1024 |
| `quant_batch_size` | Batch size for quantization | 8 | 1-16 |
| `use_triton` | Use Triton for faster inference | False | True/False |

Sources: [quantize/gptq_quantize.py:107-166]()

## 5. Quantization Evaluation

The evaluation system uses the `evaluate_perplexity()` function in `quantize_eval.py` to measure quantization quality through perplexity metrics on the WikiText-2 dataset.

```mermaid
flowchart TD
    A["quantize_eval.py"] --> B["ArgumentParser configuration"]
    B --> C["Model Loading"]
    
    C --> D["AutoGPTQForCausalLM.from_quantized()"]
    D --> E["evaluate_perplexity()"]
    
    E --> F["_perplexity() calculation"]
    F --> G["GPUtil.getGPUs()[0].memoryUsed"]
    G --> H["Perplexity + Memory Comparison"]
```

The `_perplexity()` helper function calculates the exponential of the negative log-likelihood: `torch.exp(torch.stack(nlls).sum() / (n_samples * seqlen))`. Evaluation is performed using a sliding window of 2048 tokens.

Sources: [quantize/quantize_eval.py:50-85](), [quantize/quantize_eval.py:111-119]()

## 6. Technical Considerations

- **Memory Requirements**: GPTQ 4-bit typically reduces memory usage by approximately 75% compared to BF16.
- **Activation Sorting**: The `desc_act` (activation description) parameter allows for better quantization of salient weights but can impact inference speed in some kernels.
- **Hardware Acceleration**: When loading for evaluation or inference, `AutoGPTQForCausalLM.from_quantized` can utilize Triton kernels for improved performance on supported GPUs.

Sources: [quantize/gptq_quantize.py:117-135](), [quantize/quantize_eval.py:115]()

## 7. Running the Pipeline

To execute the full GPTQ quantization and evaluation lifecycle:

1. **Quantize**:
   ```bash
   python quantize/gptq_quantize.py --pretrained_model_dir /path/to/model --bits 4 --desc_act
   ```
2. **Evaluate**:
   ```bash
   python quantize/quantize_eval.py --gptq_path /path/to/gptq_model --data_path quantize_data/wikitext
   ```

Sources: [quantize/gptq_quantize.py:106-243](), [quantize/quantize_eval.py:111-119]()

---

# Page: BitsAndBytes Quantization

# BitsAndBytes Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quantize/awq_quantize.py](quantize/awq_quantize.py)
- [quantize/bnb_quantize.py](quantize/bnb_quantize.py)
- [quantize/gptq_quantize.py](quantize/gptq_quantize.py)
- [quantize/quantize_eval.py](quantize/quantize_eval.py)
- [quantize/quantize_eval.sh](quantize/quantize_eval.sh)

</details>



This page covers 4-bit and 8-bit quantization using the BitsAndBytes library with QLoRA support for MiniCPM models. BitsAndBytes quantization provides on-the-fly model compression during loading, making it particularly useful for memory-constrained environments and parameter-efficient fine-tuning scenarios.

For pre-computed quantization methods, see [AWQ Quantization](#6.1) and [GPTQ Quantization](#6.2). For evaluation and comparison of quantization methods, see [Quantization Evaluation](#6.4).

## Overview

BitsAndBytes quantization differs from other quantization methods by performing quantization dynamically during model loading rather than pre-computing quantized weights. This approach integrates seamlessly with the Transformers library and supports both 4-bit and 8-bit precision levels.

### Key Features

| Feature | Description |
|---------|-------------|
| **Dynamic Quantization** | Quantizes weights on-the-fly during model loading [quantize/bnb_quantize.py:2-3]() |
| **QLoRA Integration** | Supports parameter-efficient fine-tuning with quantized base models [quantize/bnb_quantize.py:3]() |
| **Multiple Precisions** | 4-bit and 8-bit quantization options [quantize/bnb_quantize.py:26-27]() |
| **NF4 Support** | Normalized Float 4-bit quantization type [quantize/bnb_quantize.py:30]() |
| **Double Quantization** | Additional compression through quantization constant quantization [quantize/bnb_quantize.py:31]() |

Sources: [quantize/bnb_quantize.py:1-31]()

## BitsAndBytes Configuration

The BitsAndBytes quantization configuration is managed through the `BitsAndBytesConfig` class from the Transformers library or `BnbQuantizationConfig` from Accelerate.

### Configuration Entity Mapping

The following diagram bridges the configuration parameters to the internal loading logic.

**Configuration to Code Entity Mapping**
```mermaid
graph TB
    subgraph "BitsAndBytesConfig_Entity"
        LOAD4BIT["BitsAndBytesConfig.load_in_4bit"]
        LOAD8BIT["BitsAndBytesConfig.load_in_8bit"]
        COMPUTE_DTYPE["BitsAndBytesConfig.bnb_4bit_compute_dtype"]
        QUANT_TYPE["BitsAndBytesConfig.bnb_4bit_quant_type"]
        DOUBLE_QUANT["BitsAndBytesConfig.bnb_4bit_use_double_quant"]
    end
    
    subgraph "HF_Transformers_Integration"
        AUTOMODEL["AutoModelForCausalLM.from_pretrained"]
        QUANTCONFIG["quantization_config_param"]
    end
    
    subgraph "Quantization_Formats"
        FP4["fp4"]
        NF4["nf4"]
    end
    
    subgraph "Data_Types"
        BFLOAT16["torch.bfloat16"]
        FLOAT16["torch.float16"]
        UINT8["torch.uint8"]
    end
    
    LOAD4BIT --> AUTOMODEL
    COMPUTE_DTYPE --> BFLOAT16
    COMPUTE_DTYPE --> FLOAT16
    QUANT_TYPE --> FP4
    QUANT_TYPE --> NF4
    DOUBLE_QUANT --> AUTOMODEL
    QUANTCONFIG --> AUTOMODEL
    "BitsAndBytesConfig.bnb_4bit_quant_storage" --> UINT8
```

Sources: [quantize/bnb_quantize.py:25-36](), [quantize/quantize_eval.py:122-123]()

## Configuration Parameters

### Core Quantization Settings

The standard BitsAndBytes configuration includes several key parameters defined in `quantize/bnb_quantize.py`:

| Parameter | Type | Value/Default | Description |
|-----------|------|---------|-------------|
| `load_in_4bit` | bool | `True` | Enable 4-bit quantization [quantize/bnb_quantize.py:26]() |
| `load_in_8bit` | bool | `False` | Enable 8-bit quantization [quantize/bnb_quantize.py:27]() |
| `bnb_4bit_compute_dtype` | torch.dtype | `torch.float16` | Computation dtype for 4-bit quantization [quantize/bnb_quantize.py:28]() |
| `bnb_4bit_quant_type` | str | `"nf4"` | Quantization type (Normalized Float 4) [quantize/bnb_quantize.py:30]() |
| `bnb_4bit_use_double_quant` | bool | `True` | Quantize the quantization constants [quantize/bnb_quantize.py:31]() |
| `llm_int8_threshold` | float | `6.0` | Outlier threshold for Int8 quantization [quantize/bnb_quantize.py:35]() |

### Implementation Snippet

The implementation in `bnb_quantize.py` initializes the configuration and loads the model directly into GPU memory using `device_map`.

```python
quantization_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_compute_dtype=torch.float16,
    bnb_4bit_quant_storage=torch.uint8,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True
)

model = AutoModelForCausalLM.from_pretrained(
    model_path,
    device_map=device,
    quantization_config=quantization_config,
    trust_remote_code=True,
)
```

Sources: [quantize/bnb_quantize.py:25-44]()

## Data Flow and Execution

The quantization process follows a "Load-Quantize-Verify" lifecycle.

**Quantization Execution Pipeline**
```mermaid
graph LR
    subgraph "Execution_Pipeline"
        START["bnb_quantize.py"]
        LOAD["AutoModelForCausalLM.from_pretrained"]
        INFER["model.chat"]
        SAVE["model.save_pretrained"]
    end

    subgraph "Resource_Monitoring"
        GPU_MEM["GPUtil.getGPUs"]
        TIMER["time.time"]
    end

    START --> LOAD
    LOAD --> GPU_MEM
    LOAD --> INFER
    INFER --> TIMER
    INFER --> SAVE
```

### Inference Verification
After loading the quantized model, the script performs a test inference using the `model.chat` method to ensure the quantization hasn't corrupted the model's logic.
- **Input**: `<用户>给我讲一个故事<AI>` [quantize/bnb_quantize.py:48]()
- **Parameters**: `temperature=0.5`, `top_p=0.8`, `repetition_penalty=1.02` [quantize/bnb_quantize.py:48]()

Sources: [quantize/bnb_quantize.py:46-51]()

## Evaluation and Performance

### Perplexity Evaluation
The `quantize/quantize_eval.py` script provides a dedicated path for evaluating BitsAndBytes models using the `BnbQuantizationConfig` from `accelerate.utils`.

```python
if args.bnb_path != "":
    from accelerate.utils import BnbQuantizationConfig
    bnb_quantization_config = BnbQuantizationConfig(
        load_in_4bit=True, 
        bnb_4bit_compute_dtype=torch.bfloat16, 
        bnb_4bit_use_double_quant=True, 
        bnb_4bit_quant_type="nf4"
    )
    # Note: evaluate_perplexity function is used for calculation
    model = AutoModelForCausalLM.from_pretrained(args.bnb_path, trust_remote_code=True)
    evaluate_perplexity(model, tokenizer, args.data_path)
```

Sources: [quantize/quantize_eval.py:50-85](), [quantize/quantize_eval.py:121-132]()

### Performance Metrics
The system measures three primary metrics:
1. **GPU Usage**: Captured via `GPUtil.getGPUs()[0].memoryUsed` [quantize/bnb_quantize.py:46]().
2. **Inference Time**: Measured using `time.time()` around the chat call [quantize/bnb_quantize.py:47-50]().
3. **Perplexity (PPL)**: Calculated over the WikiText-2 test set via `evaluate_perplexity` [quantize/quantize_eval.py:50-85]().

## Integration with MiniCPM Models

BitsAndBytes quantization works seamlessly with all MiniCPM model variants by utilizing the `trust_remote_code=True` flag to load custom architectures like `MiniCPM3ForCausalLM`.

- **Serialization**: The quantized model can be saved to disk using `model.save_pretrained(save_path, safe_serialization=True)` [quantize/bnb_quantize.py:56]().
- **Automation**: The `quantize_eval.sh` script automates the comparison between `model_path` (FP16/BF16) and `bnb_path` (Int4) [quantize/quantize_eval.sh:5-8]().

## Comparison with Other Methods

| Method | Quantization Time | Library Requirement | Primary Use Case |
|--------|------------------|---------------------|------------------|
| **BitsAndBytes** | Runtime (Loading) | `bitsandbytes` | QLoRA fine-tuning, quick local testing |
| **AWQ** | Pre-compute | `autoawq` | High-performance inference [quantize/awq_quantize.py:2-9]() |
| **GPTQ** | Pre-compute | `auto-gptq` (custom branch) | Maximum compression for specific backends [quantize/gptq_quantize.py:2-10]() |

Sources: [quantize/bnb_quantize.py:2-4](), [quantize/quantize_eval.py:100-132]()

---

# Page: Quantization Evaluation

# Quantization Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quantize/awq_quantize.py](quantize/awq_quantize.py)
- [quantize/gptq_quantize.py](quantize/gptq_quantize.py)
- [quantize/quantize_data/alpaca_data_cleaned.json](quantize/quantize_data/alpaca_data_cleaned.json)
- [quantize/quantize_data/wikitext/wikitext/wikitext-2-raw-v1/0.0.0/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-test.arrow](quantize/quantize_data/wikitext/wikitext/wikitext-2-raw-v1/0.0.0/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-test.arrow)
- [quantize/quantize_data/wikitext/wikitext/wikitext-2-raw-v1/0.0.0/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-train.arrow](quantize/quantize_data/wikitext/wikitext/wikitext-2-raw-v1/0.0.0/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-train.arrow)
- [quantize/quantize_data/wikitext/wikitext/wikitext-2-raw-v1/0.0.0/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-validation.arrow](quantize/quantize_data/wikitext/wikitext/wikitext-2-raw-v1/0.0.0/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-validation.arrow)
- [quantize/quantize_eval.py](quantize/quantize_eval.py)
- [quantize/quantize_eval.sh](quantize/quantize_eval.sh)

</details>



This document covers the quantization evaluation system in MiniCPM, which provides tools for measuring and comparing the performance of different quantized models. The evaluation framework measures perplexity and memory usage across various quantization methods to assess the trade-offs between model compression and quality degradation.

## Purpose and Scope

The quantization evaluation system enables systematic comparison of model quality after applying different quantization techniques. It provides standardized metrics for:

- **Perplexity measurement** - Primary quality metric for language model evaluation.
- **Memory usage tracking** - GPU memory consumption monitoring using `GPUtil`.
- **Load-Evaluate-Delete lifecycle** - Sequential evaluation of multiple models in a single script to manage memory.
- **Automation** - Using `quantize_eval.sh` to automate benchmarks across model variants.

## Evaluation Architecture

The evaluation system follows a modular architecture that supports multiple quantization backends and evaluation datasets. It is designed to load a model, measure its footprint, evaluate its performance on a test set, and then release memory before moving to the next candidate.

**Quantization Evaluation Pipeline**

```mermaid
graph TB
    subgraph "Input Models"
        ORIG["model_path<br/>Original Model"]
        AWQ["awq_path<br/>AWQ Quantized"]
        GPTQ["gptq_path<br/>GPTQ Quantized"]  
        BNB["bnb_path<br/>BnB Quantized"]
    end
    
    subgraph "Evaluation Engine (quantize_eval.py)"
        EVAL["evaluate_perplexity()<br/>Core Evaluator"]
        DEVICE["get_device()<br/>Device Selection"]
        PPL["_perplexity()<br/>Metric Calculation"]
    end
    
    subgraph "Data Sources"
        WIKI["WikiText-2 Test Set<br/>data_path parameter"]
    end
    
    subgraph "Metrics Collection"
        GPU["GPUtil.getGPUs()<br/>Memory Monitoring"]
        TQDM["tqdm<br/>Progress Tracking"]
        LOSS["nn.CrossEntropyLoss<br/>NLL Calculation"]
    end
    
    subgraph "Output Results"
        MEMORY["GPU Memory Usage<br/>GB measurement"]
        PERPLEXITY["Perplexity Score<br/>Quality metric"]
    end
    
    ORIG --> EVAL
    AWQ --> EVAL
    GPTQ --> EVAL
    BNB --> EVAL
    
    WIKI --> EVAL
    
    EVAL --> DEVICE
    EVAL --> PPL
    EVAL --> GPU
    EVAL --> TQDM
    EVAL --> LOSS
    
    GPU --> MEMORY
    PPL --> PERPLEXITY
```

Sources: [quantize/quantize_eval.py:1-133]()

## Supported Quantization Methods

The evaluation framework supports four different model types, each loaded through specific backend libraries. The script handles the unique loading requirements for each format.

| Method | Backend Library | Model Loading Class | precision/Dtype |
|--------|----------------|---------------------|-------------------|
| Original | `transformers` | `AutoModelForCausalLM` [quantize/quantize_eval.py:93]() | bfloat16 |
| AWQ | `awq` | `AutoAWQForCausalLM` [quantize/quantize_eval.py:103]() | 4-bit (Fused) |
| GPTQ | `auto_gptq` | `AutoGPTQForCausalLM` [quantize/quantize_eval.py:115]() | 4-bit |
| BitsAndBytes | `accelerate` | `BnbQuantizationConfig` [quantize/quantize_eval.py:123]() | 4-bit NF4 |

**Quantization Method Integration**

```mermaid
graph LR
    subgraph "quantize_eval.py"
        MAIN["main entry point<br/>lines 87-133"]
        EVALFUNC["evaluate_perplexity()<br/>lines 50-85"]
    end
    
    subgraph "Model Loaders"
        HF["AutoModelForCausalLM.from_pretrained<br/>line 93"]
        AWQLOAD["AutoAWQForCausalLM.from_quantized<br/>line 103"]
        GPTQLOAD["AutoGPTQForCausalLM.from_quantized<br/>line 115"]
        BNBLOAD["AutoModelForCausalLM.from_pretrained<br/>line 128"]
    end
    
    subgraph "Evaluation Metrics"
        MEMTRACK["GPUtil.getGPUs()[0].memoryUsed<br/>line 95"]
        PPLCALC["torch.exp(sum(nlls)/total)<br/>line 52"]
    end
    
    MAIN --> HF
    MAIN --> AWQLOAD  
    MAIN --> GPTQLOAD
    MAIN --> BNBLOAD
    
    HF --> EVALFUNC
    AWQLOAD --> EVALFUNC
    GPTQLOAD --> EVALFUNC
    BNBLOAD --> EVALFUNC
    
    EVALFUNC --> MEMTRACK
    EVALFUNC --> PPLCALC
```

Sources: [quantize/quantize_eval.py:87-133]()

## Perplexity Evaluation Process

The core evaluation metric is perplexity (PPL), calculated using cross-entropy loss over sequence chunks.

### Implementation Details

- **Dataset**: Defaults to WikiText-2 test set [quantize/quantize_eval.py:38-54]().
- **Sequence Length**: Fixed at 2048 tokens [quantize/quantize_eval.py:58]().
- **Loss Function**: `nn.CrossEntropyLoss` is used to compute the negative log-likelihood (NLL) for each chunk [quantize/quantize_eval.py:73-75]().
- **Calculation**: Perplexity is calculated as the exponential of the average loss: `torch.exp(torch.stack(nlls).sum() / (n_samples * seqlen))` [quantize/quantize_eval.py:51-52]().

### Load-Evaluate-Delete Lifecycle

To prevent Out-Of-Memory (OOM) errors when evaluating multiple models, `quantize_eval.py` follows a strict lifecycle for each model type:
1. Load model and tokenizer into GPU memory.
2. Measure initial GPU usage via `GPUtil` [quantize/quantize_eval.py:95-96]().
3. Execute `evaluate_perplexity()`.
4. Explicitly delete the model object using `del model` to free VRAM before the next iteration [quantize/quantize_eval.py:98,108,119,132]().

Sources: [quantize/quantize_eval.py:50-133]()

## Automation and Scripting

### Command Line Interface

The script `quantize_eval.py` uses `argparse` to define paths for different quantization artifacts:

- `--model_path`: Path to the original unquantized model.
- `--awq_path`: Path to the AWQ quantized model.
- `--gptq_path`: Path to the GPTQ quantized model.
- `--bnb_path`: Path to the BitsAndBytes quantized model.
- `--data_path`: Path to the evaluation dataset (e.g., `quantize_data/wikitext`).

### quantize_eval.sh

The `quantize_eval.sh` script automates the process by setting environment variables for model paths and launching the Python evaluator.

```bash
# Example from quantize_eval.sh
awq_path="/root/ld/pull_request/MiniCPM/quantize/awq_cpm_1b_4bit"
gptq_path="/root/ld/pull_request/MiniCPM/quantize/gptq_cpm_1b_4bit"
model_path="/root/ld/ld_model_pretrain/MiniCPM-1B-sft-bf16"
bnb_path="/root/ld/ld_model_pretrain/MiniCPM-1B-sft-bf16_int4"

python quantize_eval.py --awq_path "${awq_path}" \
 --model_path "${model_path}" --gptq_path "${gptq_path}" --bnb_path "${bnb_path}"
```

Sources: [quantize/quantize_eval.py:9-40](), [quantize/quantize_eval.sh:3-8]()

## Performance Monitoring

### GPU Memory Measurement

The script uses `GPUtil` to capture the memory footprint immediately after loading the model. This provides a clear metric of the compression achieved by different quantization methods (e.g., comparing 16-bit BF16 vs 4-bit AWQ).

```python
gpu_usage = GPUtil.getGPUs()[0].memoryUsed 
print(f"gpu usage: {round(gpu_usage/1024,2)}GB")
```

### Progress Tracking

Evaluation uses `tqdm` to provide a progress bar that updates the current perplexity estimate in real-time as it processes the WikiText test samples [quantize/quantize_eval.py:64-81]().

Sources: [quantize/quantize_eval.py:64-81](), [quantize/quantize_eval.py:95-96]()

---

# Page: Advanced Applications

# Advanced Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/minicpm4/bitcpm4-benchmark.png](assets/minicpm4/bitcpm4-benchmark.png)
- [assets/minicpm4/minicpm4.1_speed.png](assets/minicpm4/minicpm4.1_speed.png)
- [assets/wechat.jpg](assets/wechat.jpg)
- [demo/minicpm4/MCP/README.md](demo/minicpm4/MCP/README.md)
- [demo/minicpm4/MCP/README_en.md](demo/minicpm4/MCP/README_en.md)
- [demo/minicpm4/MCP/assets/logo.png](demo/minicpm4/MCP/assets/logo.png)
- [demo/minicpm4/MCP/available_tool_example.json](demo/minicpm4/MCP/available_tool_example.json)
- [demo/minicpm4/MCP/eval_scripts.py](demo/minicpm4/MCP/eval_scripts.py)
- [demo/minicpm4/MCP/generate_example.py](demo/minicpm4/MCP/generate_example.py)
- [demo/minicpm4/MCP/requirements.txt](demo/minicpm4/MCP/requirements.txt)

</details>



This page provides an overview of specialized applications and advanced capabilities built on top of MiniCPM models. These applications demonstrate how MiniCPM models can be adapted for complex, real-world use cases including function calling, code interpretation, automated survey generation, tool integration via Model Context Protocol (MCP), and retrieval-augmented generation.

For basic model usage and inference information, see [Getting Started](#3). For fine-tuning techniques, see [Model Fine-tuning](#5).

## Application Overview

The MiniCPM model family supports several advanced applications that extend beyond standard text generation. The ecosystem spans from the reasoning-heavy MiniCPM3 series to the agent-centric MiniCPM4-MCP and specialized survey generation tools.

MiniCPM5-1B introduces **Hybrid Reasoning**, allowing users to toggle between fast assistance and deliberate reasoning via the `enable_thinking` flag [README.md:31-33]().

```mermaid
flowchart TD
    MiniCPM["MiniCPM Model Family"] --> MiniCPM3["MiniCPM3-4B Applications"]
    MiniCPM --> MiniCPM4["MiniCPM4-8B Applications"]
    MiniCPM --> MiniCPM5["MiniCPM5-1B Applications"]
    
    MiniCPM3 --> FunctionCalling["Function Calling"]
    MiniCPM3 --> CodeInterpreter["Code Interpreter"]
    MiniCPM3 --> RAG["RAG Integration"]
    
    MiniCPM4 --> SurveyGen["MiniCPM4-Survey"]
    MiniCPM4 --> MCPIntegration["MiniCPM4-MCP"]
    
    MiniCPM5 --> HybridReasoning["Hybrid Reasoning (think)"]
    MiniCPM5 --> DesktopPet["Desktop Pet Application"]
    
    subgraph "Specialized Components"
        FunctionCalling --> FC1["parse_tool_for_minicpm3"]
        FunctionCalling --> FC2["resolve_ast_call"]
        
        CodeInterpreter --> CI1["code_interpreter.py"]
        
        SurveyGen --> SG1["Plan-Retrieve-Write Framework"]
        
        MCPIntegration --> MCP1["16 MCP Servers"]
        MCPIntegration --> MCP2["generate_example.py"]
    end
```

Sources:
- [README.md:25-47]()
- [demo/minicpm4/MCP/README_en.md:22-29]()
- [demo/minicpm4/MCP/generate_example.py:71-124]()

## Function Calling

Function calling enables MiniCPM models to generate structured outputs that conform to predefined function schemas, enabling integration with external APIs and tools.

### MiniCPM4-MCP Tool Calling Architecture
MiniCPM4-MCP uses a sophisticated parsing pipeline to bridge natural language requests to code-based tool execution. It utilizes Python's Abstract Syntax Tree (AST) to ensure generated calls are syntactically valid before execution.

```mermaid
flowchart TD
    UserQuery["User Query"] --> MiniCPM4["MiniCPM4-MCP"]
    MiniCPM4 --> ToolCallFormat["<|tool_call_start|>...python code...<|tool_call_end|>"]
    ToolCallFormat --> parse_tool_for_minicpm3["parse_tool_for_minicpm3()"]
    parse_tool_for_minicpm3 --> resolve_ast_call["resolve_ast_call()"]
    resolve_ast_call --> ASTParser["ast.parse()"]
    ASTParser --> ToolExecution["Tool Execution"]
    
    subgraph "generate_example.py"
        parse_tool_for_minicpm3
        resolve_ast_call
    end
    
    subgraph "Python Standard Library"
        ASTParser
    end
```

### Implementation Details
The MiniCPM4-MCP implementation uses custom AST parsing to extract tool calls:
- `parse_tool_for_minicpm3()`: Main entry point for extracting tool calls from model output sequences [demo/minicpm4/MCP/generate_example.py:71-124]().
- `resolve_ast_call()`: Recursively resolves function names and keyword arguments from `ast.Call` nodes [demo/minicpm4/MCP/generate_example.py:9-23]().
- `resolve_ast_by_type()`: Handles diverse Python types including constants, lists, and dicts within tool arguments [demo/minicpm4/MCP/generate_example.py:25-69]().

For details, see [Function Calling](#7.1).

Sources:
- [demo/minicpm4/MCP/generate_example.py:9-124]()
- [demo/minicpm4/MCP/README_en.md:158-168]()

## Code Interpreter

The code interpreter allows MiniCPM3-4B to write and execute Python code in a sandboxed environment, enabling complex problem-solving, data analysis, and visualization tasks.

The system uses the `code_interpreter.py` entrypoint to manage the lifecycle of code generation and execution. It provides the model with the ability to verify its own logic through execution results before presenting a final answer to the user.

For details, see [Code Interpreter](#7.2).

Sources:
- [README.md:47-51]()

## Survey Generation (MiniCPM4-Survey)

MiniCPM4-Survey is a specialized application built on MiniCPM4-8B that autonomously generates academic survey papers using a Plan-Retrieve-Write framework.

Key features include:
- **ArXiv Database Integration**: Uses preprocessing scripts to index academic papers for retrieval.
- **Retriever Module**: Manages the interface with the vector index to find relevant literature.
- **Multi-step RL Training**: The model is trained using reinforcement learning with multi-aspect rewards (Structure, Content, Citations) to ensure technical depth and factual accuracy.

For details, see [Survey Generation (MiniCPM4-Survey)](#7.3).

Sources:
- [README.md:40-41]()

## Tool Use with MCP

MiniCPM4-MCP integrates the **Model Context Protocol (MCP)**, allowing the model to interact with 16 different tool servers covering office, lifestyle, and information domains [demo/minicpm4/MCP/README_en.md:22-29]().

### MCP Ecosystem Mapping
The following diagram maps the model's internal parsing logic to the external MCP server entities.

```mermaid
flowchart LR
    ModelOutput["Model Text Output"] -- "Regex/Split" --> ToolString["Python-style Call String"]
    ToolString -- "ast.parse()" --> ASTNode["ast.Call Object"]
    ASTNode -- "resolve_ast_call()" --> JSONCall["Structured JSON Tool Call"]
    
    JSONCall -- "MCP Client" --> MCPServer["MCP Server Entity"]
    
    subgraph "Supported MCP Servers"
        MCPServer --> Airbnb["mcp-server-airbnb"]
        MCPServer --> Slack["slack-server"]
        MCPServer --> Filesystem["mcp-filesystem-server"]
        MCPServer --> Calculator["mcp-server-calculator"]
    end
```

### Performance Evaluation
Performance is measured using `eval_scripts.py`, which calculates:
- **Function Accuracy**: Correctness of the predicted function name [demo/minicpm4/MCP/eval_scripts.py:91]().
- **Argument Name Accuracy**: Correctness of parameter keys [demo/minicpm4/MCP/eval_scripts.py:92]().
- **Argument Value Accuracy**: Correctness of parameter values after normalization via `normalize_value()` [demo/minicpm4/MCP/eval_scripts.py:6-14]().

For details, see [Tool Use with MCP](#7.4).

Sources:
- [demo/minicpm4/MCP/README_en.md:22-29]()
- [demo/minicpm4/MCP/eval_scripts.py:21-100]()
- [demo/minicpm4/MCP/available_tool_example.json:1-78]()

## RAG Capabilities

MiniCPM offers comprehensive Retrieval-Augmented Generation capabilities through specialized models and enhanced integration with frameworks like LangChain.

The RAG suite includes:
- **MiniCPM-Embedding**: Efficient models for generating vector representations of documents [README.md:48-49]().
- **MiniCPM-Reranker**: Models for fine-grained ranking of retrieved candidates.
- **LLMxMapReduce**: A framework designed for infinite context RAG, allowing the model to process massive datasets by mapping queries across chunks and reducing results [README.md:47]().

For details, see [RAG Capabilities](#7.5).

Sources:
- [README.md:47-49]()

---

# Page: Function Calling

# Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/minicpm3/function_call/README.md](demo/minicpm3/function_call/README.md)
- [demo/minicpm3/function_call/function_calling.py](demo/minicpm3/function_call/function_calling.py)
- [demo/minicpm3/function_call/minicpm_chat_template_with_tool.jinja](demo/minicpm3/function_call/minicpm_chat_template_with_tool.jinja)
- [demo/minicpm3/function_call/minicpm_tool_parser.py](demo/minicpm3/function_call/minicpm_tool_parser.py)
- [demo/minicpm3/function_call/requirements.txt](demo/minicpm3/function_call/requirements.txt)
- [skills/minicpm5-deploy-mlx/SKILL.md](skills/minicpm5-deploy-mlx/SKILL.md)
- [skills/minicpm5-deploy-sglang/SKILL.md](skills/minicpm5-deploy-sglang/SKILL.md)
- [skills/minicpm5-deploy-vllm/SKILL.md](skills/minicpm5-deploy-vllm/SKILL.md)
- [tool_parsers/minicpm5xml_tool_parser.py](tool_parsers/minicpm5xml_tool_parser.py)

</details>



Function calling enables MiniCPM models to identify when to call external functions and generate properly formatted calls with appropriate arguments. This feature bridges natural language understanding with programmatic actions, allowing models to access external data, perform calculations, and interact with APIs.

## Architecture Overview

The function calling system in MiniCPM consists of several key components: the model itself, a Jinja-based chat template that translates JSON schemas into Python-like function signatures, and a tool parser that extracts structured data from the model's output.

**System Architecture with Code Entities**

```mermaid
flowchart TD
    subgraph "Function Calling Pipeline"
        [UserQuery] --> [apply_chat_template]
        [apply_chat_template] --> [LLM.generate]
        [LLM.generate] --> [model_output]
        [model_output] --> [fc2dict]
        [fc2dict] --> [CheckToolCalls]
        [CheckToolCalls] -- "Yes" --> [resolve_ast_call]
        [resolve_ast_call] --> [fake_tool_execute]
        [fake_tool_execute] --> [tool_response_JSON]
        [tool_response_JSON] --> [AppendMessages]
        [AppendMessages] --> [apply_chat_template]
        [CheckToolCalls] -- "No" --> [FinalResponse]
    end
    
    [apply_chat_template]:::code
    [LLM.generate]:::code
    [fc2dict]:::code
    [resolve_ast_call]:::code
    [fake_tool_execute]:::code
    
    classDef code font-family:monospace
```

This diagram illustrates the loop between natural language processing and function execution.

Sources: [demo/minicpm3/function_call/function_calling.py:95-121](), [demo/minicpm3/function_call/minicpm_tool_parser.py:150-218]()

## Natural Language to Code Entity Mapping

The mapping between user intent and code implementation is handled through a structured schema and specific parsing logic.

**Natural Language to Code Implementation Bridge**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        [UserIntent] --> [ToolRecognition]
        [ToolRecognition] --> [FunctionSelection]
        [FunctionSelection] --> [ArgumentExtraction]
        [ArgumentExtraction] --> [ExecutionResult]
        [ExecutionResult] --> [ResponseGeneration]
    end
    
    subgraph "Code Entity Space"
        [messages_List] --> [apply_chat_template]
        [apply_chat_template] --> [LLM.generate]
        [LLM.generate] --> [fc2dict]
        [fc2dict] --> [tool_calls_List]
        [tool_calls_List] --> [fake_tool_execute]
        [fake_tool_execute] --> [tool_msg_Dict]
        [tool_msg_Dict] --> [messages_append]
    end
    
    subgraph "Parser Components"
        [ast.parse] --> [resolve_ast_call]
        [resolve_ast_call] --> [ExtractedToolCallInformation]
    end
    
    [UserIntent] -.-> [messages_List]
    [ToolRecognition] -.-> [apply_chat_template]
    [FunctionSelection] -.-> [fc2dict]
    [ArgumentExtraction] -.-> [ast.parse]
    [ExecutionResult] -.-> [tool_msg_Dict]
    [ResponseGeneration] -.-> [messages_append]
    
    [apply_chat_template]:::code
    [LLM.generate]:::code
    [fc2dict]:::code
    [fake_tool_execute]:::code
    [ast.parse]:::code
    [resolve_ast_call]:::code
    
    classDef code font-family:monospace
```

Sources: [demo/minicpm3/function_call/function_calling.py:77-121](), [demo/minicpm3/function_call/minicpm_tool_parser.py:183-198](), [demo/minicpm3/function_call/minicpm_tool_parser.py:222-236]()

## Tool Parsers and Formatters

MiniCPM supports multiple parsing strategies depending on the model version and inference backend.

### 1. MiniCPM3 Python-Style Parser
For MiniCPM3, tools are presented to the model as Python function definitions within the system prompt. The model outputs calls in a `func(arg=val)` format wrapped in special tokens.

| Component | File | Purpose |
|-----------|------|---------|
| Chat Template | [demo/minicpm3/function_call/minicpm_chat_template_with_tool.jinja]() | Converts JSON schemas to Python signatures using `tool_parser` macro. |
| Tool Parser | [demo/minicpm3/function_call/minicpm_tool_parser.py]() | Uses `ast.parse` and `fc2dict` to extract calls from `<|tool_call_start|>` blocks. |
| Integration | [demo/minicpm3/function_call/minicpm_tool_parser.py:24-31]() | `MiniCPMToolParser` registers the "minicpm" parser for vLLM. |

Sources: [demo/minicpm3/function_call/minicpm_chat_template_with_tool.jinja:64-88](), [demo/minicpm3/function_call/minicpm_tool_parser.py:24-40]()

### 2. MiniCPM5 XML-Based Parser
MiniCPM5-1B utilizes an XML-based format for tool calls. While native support is being merged into main branches of vLLM and SGLang, bridge plugins are provided.

| Backend | Implementation Detail | Source |
|---------|-----------------------|--------|
| **vLLM** | Uses `minicpm5xml_tool_parser.py` via `--tool-parser-plugin`. | [skills/minicpm5-deploy-vllm/SKILL.md:71-80]() |
| **SGLang** | Native `minicpm5` parser supported via `--tool-call-parser minicpm5`. | [skills/minicpm5-deploy-sglang/SKILL.md:75-80]() |
| **Logic** | `_parse_function_block` uses `lxml` to parse `<function name="...">` tags. | [tool_parsers/minicpm5xml_tool_parser.py:161-230]() |

Sources: [tool_parsers/minicpm5xml_tool_parser.py:56-70](), [tool_parsers/minicpm5xml_tool_parser.py:161-230](), [skills/minicpm5-deploy-vllm/SKILL.md:71-80]()

## Chat Template System

The chat template [demo/minicpm3/function_call/minicpm_chat_template_with_tool.jinja]() is a sophisticated Jinja2 file that converts standard OpenAI-compatible tool schemas into a format the model can reason about.

### Key Macros
- `json_to_python_type`: Maps JSON types (string, number, array) to Python type hints (str, float, List). [demo/minicpm3/function_call/minicpm_chat_template_with_tool.jinja:1-28]()
- `object_to_fields`: Generates Pydantic-style `BaseModel` and `Field` definitions for complex nested objects. [demo/minicpm3/function_call/minicpm_chat_template_with_tool.jinja:30-62]()
- `tool_parser`: Iterates through the `tools` list to build the final Python function definitions provided in the system prompt. [demo/minicpm3/function_call/minicpm_chat_template_with_tool.jinja:64-88]()

## Backend Integration Examples

### vLLM Integration (MiniCPM3)
To use MiniCPM3 function calling with a vLLM server, use the following configuration:

```bash
python -m vllm.entrypoints.openai.api_server \
    --model openbmb/MiniCPM3-4B \
    --trust-remote-code \
    --enable-auto-tool-choice \
    --tool-call-parser minicpm \
    --tool-parser-plugin minicpm_tool_parser.py
```
Sources: [demo/minicpm3/function_call/README.md:3-15]()

### SGLang Integration (MiniCPM5)
SGLang provides native support for MiniCPM5 tool calling using the `minicpm5` parser:

```bash
python -m sglang.launch_server \
    --model-path openbmb/MiniCPM5-1B \
    --tool-call-parser minicpm5 \
    --port 30000
```
Sources: [skills/minicpm5-deploy-sglang/SKILL.md:47-55]()

## Processing Logic (`fc2dict`)
The `fc2dict` function is the core logic for extracting structured data from raw model strings. It segments the output into thoughts and tool calls based on delimiters:

| Token | Purpose |
|-------|---------|
| `<|thought_start|>` | Beginning of model's internal reasoning chain. |
| `<|thought_end|>` | End of reasoning; signals potential start of tool calls. |
| `<|tool_call_start|>` | Marks the block containing Python-style function calls. |
| `<|tool_call_end|>` | Marks the end of the tool call block. |

Sources: [demo/minicpm3/function_call/minicpm_tool_parser.py:150-165]()

## Data Flow for Tool Execution

The following diagram describes the data flow between the application, the model, and the tool parser during a tool-use cycle.

**Tool Execution Sequence**

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Tokenizer as apply_chat_template
    participant Model as MiniCPM Model
    participant Parser as ToolParser (fc2dict)
    participant Functions as Tool Implementation
    
    App ->> App: Define tools (JSON Schema)
    App ->> Tokenizer: messages + tools
    Tokenizer ->> Model: Formatted Prompt (with Python signatures)
    Model ->> Parser: Raw String (with <|tool_call_start|>)
    Parser ->> App: List[ToolCall] (Structured)
    App ->> Functions: Execute Tool(args)
    Functions ->> App: Result (JSON/String)
    App ->> Tokenizer: Append role: "tool" message
    Note over App,Tokenizer: Model generates final response using tool result
```

Sources: [demo/minicpm3/function_call/function_calling.py:95-121](), [demo/minicpm3/function_call/minicpm_tool_parser.py:40-74]()

## Troubleshooting and Best Practices

- **Keyword Conflicts**: The parser handles cases where function arguments might conflict with Python keywords (e.g., `from`, `class`) by appending an underscore during AST parsing. [demo/minicpm3/function_call/minicpm_tool_parser.py:175-181]()
- **Schema Validation**: Ensure tools use standard JSON Schema. The `MiniCPM5XMLToolParser` specifically validates parameters against `name_to_allowed_props`. [tool_parsers/minicpm5xml_tool_parser.py:135-158]()
- **Normalization**: If using vLLM, the `_normalize_model_output` function handles tokenizer-specific space characters (`\u0120`) and collapsed tags like `<functionname=` which can break XML parsing. [tool_parsers/minicpm5xml_tool_parser.py:56-69]()

Sources: [demo/minicpm3/function_call/minicpm_tool_parser.py](), [tool_parsers/minicpm5xml_tool_parser.py]()

---

# Page: Code Interpreter

# Code Interpreter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/minicpm3/code_interpreter.gif](assets/minicpm3/code_interpreter.gif)
- [assets/minicpm3/eval_needle.jpeg](assets/minicpm3/eval_needle.jpeg)
- [assets/minicpm3/function_call.gif](assets/minicpm3/function_call.gif)
- [assets/minicpm4/benchmark.png](assets/minicpm4/benchmark.png)
- [demo/minicpm/hf_based_demo.py](demo/minicpm/hf_based_demo.py)
- [demo/minicpm/langchain_demo.py](demo/minicpm/langchain_demo.py)
- [demo/minicpm/mlx_based_demo.py](demo/minicpm/mlx_based_demo.py)
- [demo/minicpm/vllm_based_demo.py](demo/minicpm/vllm_based_demo.py)
- [demo/minicpm3/code_interpreter/code_interpreter.py](demo/minicpm3/code_interpreter/code_interpreter.py)
- [demo/minicpm3/code_interpreter/requirements.txt](demo/minicpm3/code_interpreter/requirements.txt)

</details>



## Purpose and Scope

The Code Interpreter is an AI agent system designed for MiniCPM3 that provides Python code generation and execution capabilities for automated problem-solving. It enables the model to act as an agent that can solve complex computational tasks, perform data analysis, and generate visualizations through an iterative "thought-code-execution" loop.

This system extends the reasoning capabilities of MiniCPM3 by providing a stateful execution environment, allowing the model to verify its own logic and refine solutions based on real-time feedback from a Python interpreter.

## System Architecture

The Code Interpreter implementation is centered around a multi-turn conversation loop where the AI agent writes, executes, and debugs Python code to fulfill user queries.

### High-Level Architecture

The following diagram illustrates the relationship between the Natural Language Space (User queries and LLM reasoning) and the Code Entity Space (Execution environment and output capture).

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User Query"]
        SystemPrompt["system_prompt_template"]
        LLM_Reasoning["MiniCPM3 Reasoning (Analyse/Todo)"]
    end

    subgraph "Code Entity Space"
        DemoLLM["class DemoLLM"]
        VLLM_Engine["vllm.LLM"]
        CodeExec["execute_code(code)"]
        PythonExec["exec() Environment"]
        Output["stdout/stderr Capture"]
    end

    User --> DemoLLM
    SystemPrompt --> DemoLLM
    DemoLLM --> VLLM_Engine
    VLLM_Engine --> LLM_Reasoning
    LLM_Reasoning --> CodeExec
    CodeExec --> PythonExec
    PythonExec --> Output
    Output --> LLM_Reasoning
    LLM_Reasoning -- "Finished" --> FinalResponse["Final Answer"]
```
Sources: [demo/minicpm3/code_interpreter/code_interpreter.py:13-56](), [demo/minicpm3/code_interpreter/code_interpreter.py:81-131](), [demo/minicpm3/code_interpreter/code_interpreter.py:152-183]()

### Core Components

The system is defined by several key functional blocks:

| Component | Role | Implementation |
|-----------|------|----------------|
| `system_prompt_template` | Defines the agent's identity, response format, and safety constraints. | [demo/minicpm3/code_interpreter/code_interpreter.py:13-56]() |
| `DemoLLM` | A wrapper for the `vllm.LLM` engine that handles prompt templating and inference. | [demo/minicpm3/code_interpreter/code_interpreter.py:81-131]() |
| `execute_code` | Executes Python strings and captures results or errors. | [demo/minicpm3/code_interpreter/code_interpreter.py:58-79]() |
| `extract_code` | Regex-based parser to isolate Python blocks from model responses. | [demo/minicpm3/code_interpreter/code_interpreter.py:133-139]() |
| `process` | The main execution loop orchestrating the agent's turns. | [demo/minicpm3/code_interpreter/code_interpreter.py:141-183]() |

## Execution Flow

The system operates in a loop for a maximum of `max_turns = 5` iterations [demo/minicpm3/code_interpreter/code_interpreter.py:12]().

### Iterative Reasoning Loop

The interaction flow bridges the model's textual output with the Python execution environment:

```mermaid
graph TD
    subgraph "NL Reasoning"
        Start["User Input"] --> Prompt["Apply im_start/im_end Template"]
        Prompt --> Generate["llm.generate()"]
        Generate --> CheckFinished{"'Finished' in Response?"}
    end

    subgraph "Code Execution"
        CheckFinished -- No --> Extract["extract_code()"]
        Extract --> Exec["execute_code()"]
        Exec --> Capture["Capture io.StringIO"]
        Capture --> Append["Append result to messages"]
        Append --> Generate
    end

    CheckFinished -- Yes --> End["Final Output to User"]
```
Sources: [demo/minicpm3/code_interpreter/code_interpreter.py:116-131](), [demo/minicpm3/code_interpreter/code_interpreter.py:158-183]()

### Agent Response Format
The agent is instructed via the `system_prompt_template` to follow a specific structure in every turn:
1.  **Analyse**: Plan the approach based on current state. [demo/minicpm3/code_interpreter/code_interpreter.py:31]()
2.  **This Step Todo**: Define the immediate subtask. [demo/minicpm3/code_interpreter/code_interpreter.py:33]()
3.  **Code**: Provide Python code wrapped in `<|execute_start|>` and `<|execute_end|>` markers with standard markdown backticks. [demo/minicpm3/code_interpreter/code_interpreter.py:35-43]()
4.  **Finished**: Provide the final answer once the task is complete. [demo/minicpm3/code_interpreter/code_interpreter.py:49]()

## Execution Environment Implementation

### Python Code Execution Logic
The `execute_code` function utilizes the standard Python `exec()` function but adds several quality-of-life and safety features:
- **Automatic Printing**: If the last line of the code is an expression (contains `=`), the function attempts to extract the variable name and append a `print()` statement for that variable to ensure the agent sees the result. [demo/minicpm3/code_interpreter/code_interpreter.py:68-70]()
- **Output Redirection**: Uses `contextlib.redirect_stdout` and `contextlib.redirect_stderr` to capture all runtime output into `io.StringIO` buffers. [demo/minicpm3/code_interpreter/code_interpreter.py:72]()
- **Error Handling**: Wraps execution in a `try-except` block, returning the `str(e)` error message as the execution result if a crash occurs. [demo/minicpm3/code_interpreter/code_interpreter.py:73-77]()

### Constraints and Safety
To ensure stability and headless operation, the system prompt enforces several rules:
- **GUI Blocking**: Explicitly forbids `cv2.waitKey(0)` and `cv2.destroyAllWindows()` to prevent the program from hanging. [demo/minicpm3/code_interpreter/code_interpreter.py:26]()
- **Plotting**: Requires `plt.savefig()` instead of `plt.show()` for visual outputs. [demo/minicpm3/code_interpreter/code_interpreter.py:52]()
- **Persistence**: Directs the agent to save all generated files to the `./output` folder. [demo/minicpm3/code_interpreter/code_interpreter.py:53]()
- **No Interaction**: Forbids the use of `input()` in Python code. [demo/minicpm3/code_interpreter/code_interpreter.py:55]()

## Model Integration and Configuration

### Inference Engine (vLLM)
The system uses the `vLLM` engine for optimized inference. The `DemoLLM` class initializes the model with specific parameters optimized for tool-use and code generation:
- **Repetition Penalty**: Set to `1.02` to prevent loops during code generation. [demo/minicpm3/code_interpreter/code_interpreter.py:89]()
- **Top P**: Set to `0.85` for balanced creativity and precision. [demo/minicpm3/code_interpreter/code_interpreter.py:91]()
- **Max Tokens**: Default per-turn limit of `300` tokens. [demo/minicpm3/code_interpreter/code_interpreter.py:99]()
- **Enforce Eager**: Set to `True` in the `LLM` constructor. [demo/minicpm3/code_interpreter/code_interpreter.py:113]()

### Entrypoint and Usage
The script uses the `fire` library to provide a command-line interface. The `process` function serves as the entrypoint, taking a `model_path` and initiating the agent loop. [demo/minicpm3/code_interpreter/code_interpreter.py:141-186]()

Sources:
- [demo/minicpm3/code_interpreter/code_interpreter.py:1-186]()
- [demo/minicpm3/code_interpreter/requirements.txt:1]()

---

# Page: Survey Generation (MiniCPM4-Survey)

# Survey Generation (MiniCPM4-Survey)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/minicpm4/SurveyGeneration/README-en.md](demo/minicpm4/SurveyGeneration/README-en.md)
- [demo/minicpm4/SurveyGeneration/README.md](demo/minicpm4/SurveyGeneration/README.md)
- [demo/minicpm4/SurveyGeneration/assets/main.png](demo/minicpm4/SurveyGeneration/assets/main.png)
- [demo/minicpm4/SurveyGeneration/requirements.txt](demo/minicpm4/SurveyGeneration/requirements.txt)
- [demo/minicpm4/SurveyGeneration/scripts/run.sh](demo/minicpm4/SurveyGeneration/scripts/run.sh)

</details>



MiniCPM4-Survey is an automated academic survey paper generation system built on the **MiniCPM4-8B** base model. Developed jointly by THUNLP, Renmin University of China, and ModelBest, the system implements a **Plan-Retrieve-Write** multi-agent framework. It is specifically optimized through multi-step reinforcement learning (RL) to produce trustworthy, long-form academic reports with high factual accuracy and proper citations.

For general MiniCPM4 capabilities, see [MiniCPM 4.0 and 4.1](#2.3). For information on the embedding model used in the retrieval pipeline, see [MiniCPM 3.0](#2.2).

## System Architecture

The MiniCPM4-Survey system is structured as a pipeline of specialized agents. The process is governed by a multi-agent generation framework that handles structural planning, information gathering, and final synthesis.

### Code-to-System Entity Mapping
The following diagram bridges the high-level agents with the specific code entities and scripts responsible for their execution.

```mermaid
graph TB
    subgraph "Natural Language Space (Agents)"
        Planning["Planning Agent"]
        Retrieval["Retrieval Agent"]
        Writing["Writing Agent"]
    end

    subgraph "Code Entity Space (Scripts & Models)"
        run_py["src/generation/run.py"]
        retriever_py["src/retriever.py"]
        build_index_py["src/preprocess/build_index.py"]
        data_process_py["src/preprocess/data_process.py"]
        Model_8B["openbmb/MiniCPM4-Survey"]
        Model_Embed["MiniCPM-Embedding-Light"]
    end

    Planning -- "Executed by" --> run_py
    run_py -- "Loads Weights" --> Model_8B
    Retrieval -- "Interface" --> retriever_py
    retriever_py -- "Uses Index" --> build_index_py
    retriever_py -- "Vectorizes" --> Model_Embed
    Writing -- "Final Output" --> run_py
    data_process_py -- "Prepares Data" --> build_index_py
```
Sources: [demo/minicpm4/SurveyGeneration/README-en.md:17-30](), [demo/minicpm4/SurveyGeneration/scripts/run.sh:1-5]()

## Plan-Retrieve-Write Framework

The generation process follows a three-stage pipeline to ensure the resulting survey is comprehensive and logically structured.

1.  **Planning Stage**: The model defines the overall structure of the survey, generating a detailed outline based on the user's query [demo/minicpm4/SurveyGeneration/README-en.md:23-23]().
2.  **Retrieval Stage**: The system generates specific retrieval keywords and queries the processed ArXiv database. This is handled by `src/retriever.py` [demo/minicpm4/SurveyGeneration/README-en.md:57-61]().
3.  **Writing Stage**: The writing agent synthesizes the retrieved research information into coherent, section-level content with citations [demo/minicpm4/SurveyGeneration/README-en.md:23-23]().

### Data Flow and Pipeline
The diagram below illustrates the flow of data from raw ArXiv papers to the final Markdown survey.

```mermaid
graph LR
    subgraph "Preprocessing"
        Kaggle["ArXiv Raw Data"]
        DP["data_process.py"]
        BI["build_index.py"]
        FAISS["FAISS Index"]
    end

    subgraph "Inference Pipeline"
        Query["User Query"]
        RET["src/retriever.py"]
        GEN["src/generation/run.py"]
        Output["Survey (test.md)"]
    end

    Kaggle --> DP
    DP --> BI
    BI --> FAISS
    Query --> GEN
    GEN <--> RET
    RET -- "Search" --> FAISS
    GEN --> Output
```
Sources: [demo/minicpm4/SurveyGeneration/README-en.md:41-53](), [demo/minicpm4/SurveyGeneration/scripts/run.sh:1-5]()

## Training and Reinforcement Learning

A core innovation of MiniCPM4-Survey is its reinforcement learning (RL) training strategy, which targets the specific challenges of long-form academic writing.

### Multi-Aspect Reward Design
The RL phase utilizes a reward function designed to evaluate three distinct dimensions of the survey [demo/minicpm4/SurveyGeneration/README-en.md:27-27]():
*   **Structure**: Evaluates the logical flow and completeness of the generated outline.
*   **Content**: Measures the relevance and depth of the technical information.
*   **Citations**: Validates the accuracy and appropriateness of the references used.

### RL Infrastructure
*   **Context Manager**: A specialized component that ensures the retention of essential information across the long context of a survey while facilitating efficient multi-step reasoning [demo/minicpm4/SurveyGeneration/README-en.md:29-29]().
*   **Parallel Environment**: To maintain efficient training cycles, the system utilizes a parallel environment for RL updates [demo/minicpm4/SurveyGeneration/README-en.md:29-29]().

Sources: [demo/minicpm4/SurveyGeneration/README.md:24-25](), [demo/minicpm4/SurveyGeneration/README-en.md:27-29]()

## Implementation Details

### Environment Setup
The system relies on several key libraries for retrieval and inference:
*   `vllm`: For high-throughput inference of the 8B model [demo/minicpm4/SurveyGeneration/requirements.txt:2-2]().
*   `faiss-cpu`: For efficient vector similarity search [demo/minicpm4/SurveyGeneration/requirements.txt:4-4]().
*   `fastapi` & `uvicorn`: For the retriever service and optional frontend [demo/minicpm4/SurveyGeneration/requirements.txt:6-7]().

### Execution Workflow
To generate a survey, the retrieval server must be active before running the generation script.

```bash
# 1. Start the retrieval service
python ./src/retriever.py

# 2. Run the generation pipeline
python ./src/generation/run.py \
    --model_path "openbmb/MiniCPM4-Survey" \
    --query "Please design a survey that assesses the performance of language processing systems..." \
    --output_file "test.md"
```
Sources: [demo/minicpm4/SurveyGeneration/README-en.md:55-62](), [demo/minicpm4/SurveyGeneration/scripts/run.sh:1-5]()

## Performance and Evaluation

MiniCPM4-Survey is evaluated across several metrics, including **Fact Score**, which measures the reliability of citations and factual claims.

| Method | Relevance | Coverage | Depth | Novelty | Avg. | Fact Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Naive RAG (G2FT) | 3.25 | 2.95 | 3.35 | 2.60 | 3.04 | 43.68 |
| OpenAI Deep Research (GPT-4o) | 3.50 | **3.95** | 3.55 | 3.00 | **3.50** | -- |
| **MiniCPM4-Survey** | 3.45 | 3.70 | **3.85** | 3.00 | **3.50** | **68.73** |
| MiniCPM4-Survey (w/o RL) | **3.55** | 3.35 | 3.30 | 2.25 | 3.11 | 50.24 |

**Key Finding**: The RL training stage is responsible for a significant increase in the **Fact Score** (from 50.24 to 68.73), demonstrating the effectiveness of the multi-aspect reward design in improving trustworthiness [demo/minicpm4/SurveyGeneration/README-en.md:78-86]().

Sources: [demo/minicpm4/SurveyGeneration/README.md:67-78](), [demo/minicpm4/SurveyGeneration/README-en.md:77-88]()

---

# Page: Tool Use with MCP

# Tool Use with MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/minicpm4/MCP/README.md](demo/minicpm4/MCP/README.md)
- [demo/minicpm4/MCP/README_en.md](demo/minicpm4/MCP/README_en.md)
- [demo/minicpm4/MCP/assets/logo.png](demo/minicpm4/MCP/assets/logo.png)
- [demo/minicpm4/MCP/available_tool_example.json](demo/minicpm4/MCP/available_tool_example.json)
- [demo/minicpm4/MCP/eval_scripts.py](demo/minicpm4/MCP/eval_scripts.py)
- [demo/minicpm4/MCP/generate_example.py](demo/minicpm4/MCP/generate_example.py)
- [demo/minicpm4/MCP/requirements.txt](demo/minicpm4/MCP/requirements.txt)

</details>



This document covers MiniCPM4-MCP, a specialized agent model built on MiniCPM4-8B that enables tool calling through the Model Context Protocol (MCP). The system supports interaction with 16 different MCP servers across various domains including office, lifestyle, communication, and information management tasks.

For general function calling capabilities with MiniCPM3, see [Function Calling](). For code execution capabilities, see [Code Interpreter]().

## Overview

MiniCPM4-MCP provides both single-tool and cross-tool calling capabilities through standardized MCP server integration [demo/minicpm4/MCP/README_en.md:22-30](). The model is trained using a learning-from-demonstration approach where demonstrations are generated through continuous LLM-MCP environment interactions, then learned via Supervised Fine-Tuning (SFT) [demo/minicpm4/MCP/README_en.md:51-54]().

## MCP Integration Architecture

The MCP integration follows a structured protocol for tool discovery, invocation, and response handling. The `parse_tool_for_minicpm3` function acts as the central router for extracting Python-style tool calls from generated text [demo/minicpm4/MCP/generate_example.py:71-124]().

```mermaid
graph TB
    subgraph "MiniCPM4-MCP Agent"
        MCPAgent["MiniCPM4-MCP<br/>8B Parameters"]
        Parser["parse_tool_for_minicpm3"]
        Generator["generate"]
    end
    
    subgraph "Tool Call Processing"
        CallStart["<|tool_call_start|>"]
        PythonCode["```python<br/>function_call()```"]
        CallEnd["<|tool_call_end|>"]
        ASTParser["resolve_ast_call"]
        ASTResolver["resolve_ast_by_type"]
    end
    
    subgraph "MCP Servers"
        SearchPOI["searchPOI<br/>Location Services"]
        Weather["getWeather<br/>Weather Services"]
        Calculator["Calculator<br/>Math Operations"]
        FileSystem["Filesystem<br/>File Operations"]
        GitHub["GitHub<br/>Code Management"]
        Slack["Slack<br/>Communication"]
        MCPDocx["MCP-Docx<br/>Document Processing"]
        PPT["PPT/PPTx<br/>Presentation Tools"]
        Others["...12 More Servers"]
    end
    
    MCPAgent --> Parser
    Parser --> CallStart
    CallStart --> PythonCode
    PythonCode --> CallEnd
    CallEnd --> ASTParser
    ASTParser --> ASTResolver
    
    ASTResolver --> SearchPOI
    ASTResolver --> Weather
    ASTResolver --> Calculator
    ASTResolver --> FileSystem
    ASTResolver --> GitHub
    ASTResolver --> Slack
    ASTResolver --> MCPDocx
    ASTResolver --> PPT
    ASTResolver --> Others
```

Sources: [demo/minicpm4/MCP/README_en.md:22-30](), [demo/minicpm4/MCP/generate_example.py:71-124](), [demo/minicpm4/MCP/README_en.md:120-136]()

## Tool Call Format and Parsing

MiniCPM4 generates tool calls using a specific format wrapped in special tokens `<|tool_call_start|>` and `<|tool_call_end|>` [demo/minicpm4/MCP/README_en.md:158-166](). Since vLLM doesn't natively support this specific XML-like wrapping of Python code, the codebase implements an AST-based parsing pipeline in `generate_example.py`.

```mermaid
graph LR
    subgraph "Generated Output"
        ToolCallStart["<|tool_call_start|>"]
        CodeBlock["```python<br/>read_file(path='/path/to/file')<br/>```"]
        ToolCallEnd["<|tool_call_end|>"]
    end
    
    subgraph "AST Processing Pipeline"
        KeywordReplace["keyword.kwlist<br/>replacement"]
        ASTParser["ast.parse()"]
        CallResolver["resolve_ast_call()"]
        TypeResolver["resolve_ast_by_type()"]
    end
    
    subgraph "Parsed Output"
        FunctionCall["{'name': 'read_file',<br/>'arguments': {'path': '/path/to/file'}}"]
        ToolCallList["[{'id': uuid4(),<br/>'function': function_call,<br/>'type': 'function'}]"]
    end
    
    ToolCallStart --> KeywordReplace
    CodeBlock --> KeywordReplace
    ToolCallEnd --> KeywordReplace
    KeywordReplace --> ASTParser
    ASTParser --> CallResolver
    CallResolver --> TypeResolver
    TypeResolver --> FunctionCall
    FunctionCall --> ToolCallList
```

The parsing logic handles Python keyword conflicts by appending underscores (e.g., `from` becomes `from_`) before passing to `ast.parse()` and reversing it afterwards [demo/minicpm4/MCP/generate_example.py:89-114]().

| AST Node Type | Handler Function | Purpose |
|---------------|------------------|---------|
| `ast.Constant` | `resolve_ast_by_type` | Literal values and Ellipsis [demo/minicpm4/MCP/generate_example.py:26-27]() |
| `ast.UnaryOp` | `resolve_ast_by_type` | Negative numeric operands [demo/minicpm4/MCP/generate_example.py:28-29]() |
| `ast.List` | `resolve_ast_by_type` | Recursive list element resolution [demo/minicpm4/MCP/generate_example.py:30-31]() |
| `ast.Dict` | `resolve_ast_by_type` | Key-value pair resolution [demo/minicpm4/MCP/generate_example.py:32-36]() |
| `ast.Call` | `resolve_ast_call` | Nested function calls or arguments [demo/minicpm4/MCP/generate_example.py:47-51]() |

Sources: [demo/minicpm4/MCP/generate_example.py:9-69](), [demo/minicpm4/MCP/generate_example.py:71-124](), [demo/minicpm4/MCP/README_en.md:158-168]()

## Training Methodology

The training process uses a "learning-from-demonstration" approach. Data consists of multi-turn conversations where the model uses a `<|thought_start|>` and `<|thought_end|>` trace before issuing tool calls [demo/minicpm4/MCP/README_en.md:59-71]().

```mermaid
graph TB
    subgraph "Data Generation"
        LLMInteraction["LLM-MCP Environment<br/>Interactions"]
        Demonstrations["Generated<br/>Demonstrations"]
    end
    
    subgraph "Training Data Format"
        Conversations["conversations[]"]
        SystemMsg["system: 'You are a helpful assistant...'"]
        HumanMsg["human: User query"]
        GPTMsg["gpt: Thought + Tool call"]
        ToolMsg["tool: JSON response"]
        ToolsSchema["tools: JSON schema definitions"]
    end
    
    subgraph "Training Infrastructure"
        LlamaFactory["LLaMA-Factory<br/>SFT Framework"]
        SingleNode["llamafactory-cli train<br/>sft.yaml"]
        DistributedNode["FORCE_TORCHRUN=1<br/>NNODES=2 RANK=0"]
    end
    
    LLMInteraction --> Demonstrations
    Demonstrations --> Conversations
    Conversations --> SystemMsg
    Conversations --> HumanMsg
    Conversations --> GPTMsg
    Conversations --> ToolMsg
    Conversations --> ToolsSchema
    
    ToolsSchema --> LlamaFactory
    LlamaFactory --> SingleNode
    LlamaFactory --> DistributedNode
```

Training is conducted using LLaMA-Factory. Distributed training requires identical software environments and synchronized `MASTER_ADDR`/`MASTER_PORT` (default 29500) across nodes [demo/minicpm4/MCP/README_en.md:84-113]().

Sources: [demo/minicpm4/MCP/README_en.md:51-54](), [demo/minicpm4/MCP/README_en.md:59-71](), [demo/minicpm4/MCP/README_en.md:73-113]()

## Inference and Generation

The inference pipeline `generate_example.py` leverages the OpenAI-compatible vLLM API. It applies the chat template to the message history, which includes a detailed system prompt with critical instructions for tool usage (e.g., avoiding redundant calls, analyzing tool results) [demo/minicpm4/MCP/generate_example.py:126-189]().

```mermaid
graph TB
    subgraph "Generation Pipeline"
        TokenizerPath["tokenizer_path<br/>MiniCPM-4 tokenizer"]
        BaseURL["base_url<br/>vLLM deployment"]
        ModelName["model<br/>vLLM model name"]
        
        ApplyTemplate["tokenizer.apply_chat_template()"]
        VLLMGenerate["client.completions.create()"]
        ParseTools["parse_tool_for_minicpm3()"]
    end
    
    subgraph "Input Processing"
        MessagesHistory["example_messages_history"]
        AvailableTools["available_tool_example.json"]
        SystemPrompt["System: Critical instructions<br/>for tool usage"]
        UserQuery["User: Task request"]
    end
    
    subgraph "Output Processing"
        GeneratedText["Generated response text"]
        ExtractedCalls["Extracted tool calls"]
        FormattedResult["Formatted JSON result"]
    end
    
    TokenizerPath --> ApplyTemplate
    MessagesHistory --> ApplyTemplate
    AvailableTools --> ApplyTemplate
    SystemPrompt --> ApplyTemplate
    UserQuery --> ApplyTemplate
    
    ApplyTemplate --> VLLMGenerate
    BaseURL --> VLLMGenerate
    ModelName --> VLLMGenerate
    
    VLLMGenerate --> GeneratedText
    GeneratedText --> ParseTools
    ParseTools --> ExtractedCalls
    ExtractedCalls --> FormattedResult
```

Sources: [demo/minicpm4/MCP/generate_example.py:126-145](), [demo/minicpm4/MCP/generate_example.py:146-167](), [demo/minicpm4/MCP/generate_example.py:168-189]()

## Evaluation Framework

The evaluation script `eval_scripts.py` assesses the model's performance on tool calling through three primary metrics: function name accuracy, argument name accuracy, and argument value accuracy [demo/minicpm4/MCP/eval_scripts.py:21-100]().

```mermaid
graph TB
    subgraph "Evaluation Metrics"
        FuncAcc["Function Accuracy<br/>evaluate_function_calls()"]
        ArgNameAcc["Argument Name Accuracy<br/>set(pred_args.keys()) == set(gt_args.keys())"]
        ArgValueAcc["Argument Value Accuracy<br/>normalize_value() comparison"]
    end
    
    subgraph "Data Processing"
        TestData["test_data[]<br/>Predicted tool calls"]
        EvalData["eval_data[]<br/>Ground truth calls"]
        Validation["validate_prediction()"]
        Normalization["normalize_value()"]
    end
    
    subgraph "Accuracy Calculation"
        FunctionCorrect["stats['function_correct']"]
        ArgumentNameCorrect["stats['argument_name_correct']"]
        ArgumentValueCorrect["stats['argument_value_correct']"]
        TotalSamples["stats['total']"]
    end
    
    TestData --> Validation
    EvalData --> Validation
    Validation --> FuncAcc
    FuncAcc --> FunctionCorrect
    
    FunctionCorrect --> ArgNameAcc
    ArgNameAcc --> ArgumentNameCorrect
    
    ArgumentNameCorrect --> Normalization
    Normalization --> ArgValueAcc
    ArgValueAcc --> ArgumentValueCorrect
    
    FunctionCorrect --> TotalSamples
    ArgumentNameCorrect --> TotalSamples
    ArgumentValueCorrect --> TotalSamples
```

The `normalize_value` function ensures robust comparisons by converting strings to appropriate types (float, int, or boolean) and stripping whitespace/casing from strings [demo/minicpm4/MCP/eval_scripts.py:6-14]().

Sources: [demo/minicpm4/MCP/eval_scripts.py:6-14](), [demo/minicpm4/MCP/eval_scripts.py:21-100](), [demo/minicpm4/MCP/README_en.md:176-182]()

## Supported MCP Servers and Performance

MiniCPM4-MCP supports 16 MCP servers. During training data construction, tools with high failure rates (timeouts or HTTP errors) are filtered to ensure model stability [demo/minicpm4/MCP/README_en.md:120-136]().

| MCP Server | Function Accuracy | Parameter Accuracy | Value Accuracy |
|------------|------------------|-------------------|----------------|
| Desktop-Commander | 100.0% | 100.0% | 100.0% |
| Calculator | 100.0% | 100.0% | 6.67% |
| Slack | 100.0% | 100.0% | 100.0% |
| Airbnb | 96.4% | 67.9% | 50.0% |
| MCP-Docx | 95.1% | 86.6% | 76.1% |
| PPT | 91.2% | 72.1% | 56.7% |
| Computer-Control-MCP | 90.0% | 90.0% | 86.7% |
| Whisper | 90.0% | 90.0% | 30.0% |
| Amap-Maps | 89.3% | 85.7% | 39.9% |
| GitHub | 62.8% | 25.7% | 17.1% |
| Arxiv-MCP-Server | 57.1% | 57.1% | 52.4% |
| **Average** | **88.3%** | **76.1%** | **51.2%** |

Available tools are discovered via a handshake process, resulting in schema definitions like those for `searchPOI` or `getWeather` found in the Amap/Gaode servers [demo/minicpm4/MCP/available_tool_example.json:1-78]().

Sources: [demo/minicpm4/MCP/README_en.md:120-136](), [demo/minicpm4/MCP/README_en.md:186-214](), [demo/minicpm4/MCP/available_tool_example.json:1-78]()

---

# Page: RAG Capabilities

# RAG Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/minicpm4/bitcpm4-benchmark.png](assets/minicpm4/bitcpm4-benchmark.png)
- [assets/minicpm4/minicpm4.1_speed.png](assets/minicpm4/minicpm4.1_speed.png)
- [assets/wechat.jpg](assets/wechat.jpg)
- [demo/minicpm/hf_based_demo.py](demo/minicpm/hf_based_demo.py)
- [demo/minicpm/langchain_demo.py](demo/minicpm/langchain_demo.py)
- [demo/minicpm/mlx_based_demo.py](demo/minicpm/mlx_based_demo.py)
- [demo/minicpm/vllm_based_demo.py](demo/minicpm/vllm_based_demo.py)
- [demo/minicpm3/code_interpreter/code_interpreter.py](demo/minicpm3/code_interpreter/code_interpreter.py)
- [demo/minicpm3/code_interpreter/requirements.txt](demo/minicpm3/code_interpreter/requirements.txt)

</details>



This document covers the Retrieval-Augmented Generation (RAG) implementation in MiniCPM using LangChain integration, the specialized MiniCPM RAG Suite, and the LLMxMapReduce framework for infinite context processing. RAG enables knowledge-enhanced responses by retrieving relevant documents and incorporating them into the generation process.

## Architecture Overview

The MiniCPM RAG ecosystem consists of three primary layers: the Retrieval Suite (Embedding & Reranking), the specialized RAG-LoRA adapter, and the LangChain integration framework.

Title: MiniCPM RAG System Architecture
```mermaid
graph TB
    subgraph "Retrieval Layer"
        EMBED["MiniCPM-Embedding<br/>(SOTA Retrieval)"]
        RERANK["MiniCPM-Reranker<br/>(SOTA Ranking)"]
    end
    
    subgraph "Context Processing"
        MAPRED["LLMxMapReduce<br/>(Infinite Context Framework)"]
        SPLIT["RecursiveCharacterTextSplitter<br/>(Chunking)"]
    end
    
    subgraph "Generation Layer"
        MINICPM3["MiniCPM3-4B<br/>(Base Model)"]
        LORARAG["MiniCPM3-RAG-LoRA<br/>(Scenario-Specific Adapter)"]
        LC_WRAP["MiniCPM_LLM<br/>(LangChain Wrapper)"]
    end
    
    subgraph "External Knowledge"
        DOCS["PDF / TXT / Markdown<br/>Knowledge Base"]
        VDB["Chroma / Vector DB"]
    end

    DOCS --> SPLIT
    SPLIT --> EMBED
    EMBED --> VDB
    VDB --> RERANK
    RERANK --> MAPRED
    MAPRED --> LORARAG
    LORARAG --> MINICPM3
    LC_WRAP --> MINICPM3
```

**Sources:** [README.md:47-47](), [demo/minicpm/langchain_demo.py:32-45]()

## MiniCPM RAG Suite

The MiniCPM RAG Suite is a collection of models specifically optimized for retrieval and generation tasks.

*   **MiniCPM-Embedding**: Achieves SOTA performance on Chinese and Chinese-English cross-lingual retrieval tests.
*   **MiniCPM-Reranker**: Optimized for high-precision ranking of retrieved documents.
*   **MiniCPM3-RAG-LoRA**: A specialized LoRA adapter designed for RAG scenarios. It outperforms Llama3-8B and Baichuan2-13B on open-domain question answering.

**Sources:** [README.md:47-47]()

## Infinite Context: LLMxMapReduce

For RAG applications involving extremely long documents or massive context windows, MiniCPM 3.0 introduces the **LLMxMapReduce** framework.

*   **Theory**: Theoretically enables processing of context lengths up to infinity.
*   **Performance**: Achieves performance comparable to GPT-4 and KimiChat on the `InfiniteBench` benchmark.
*   **Integration**: Works by decomposing long context into map-able chunks for parallel processing before reducing results into a final answer.

**Sources:** [README.md:47-47]()

## LangChain Integration Framework

The codebase provides a comprehensive LangChain implementation in `demo/minicpm/langchain_demo.py`.

### Core Class: MiniCPM_LLM

The `MiniCPM_LLM` class (inheriting from `langchain.llms.base.LLM`) serves as the bridge between MiniCPM and the LangChain ecosystem [demo/minicpm/langchain_demo.py:115-117]().

Title: MiniCPM_LLM Implementation and Backend Routing
```mermaid
graph LR
    subgraph "demo/minicpm/langchain_demo.py"
        subgraph "MiniCPM_LLM [Class]"
            INIT["__init__(model_path)"]
            CALL["_call(prompt, stop)"]
        end
    end

    subgraph "External Libraries"
        subgraph "transformers"
            TORCH_GEN["AutoModelForCausalLM.generate()"]
            TORCH_LOAD["AutoModelForCausalLM.from_pretrained()"]
        end
        subgraph "vllm"
            VLLM_GEN["LLM.generate()"]
            VLLM_INIT["LLM()"]
        end
    end

    INIT -->|args.backend == 'torch'| TORCH_LOAD
    INIT -->|args.backend == 'vllm'| VLLM_INIT
    CALL -->|Inference Path| TORCH_GEN
    CALL -->|Inference Path| VLLM_GEN
```

**Sources:** [demo/minicpm/langchain_demo.py:115-204]()

### Data Flow and Processing

Title: Document Processing and Retrieval Pipeline
```mermaid
graph TD
    subgraph "Ingestion Pipeline"
        LD["load_documents()"]
        SPLIT["RecursiveCharacterTextSplitter"]
        CLEAN["clean_text()"]
    end

    subgraph "Vector Space"
        EMB["HuggingFaceBgeEmbeddings"]
        CHROMA["Chroma [VectorStore]"]
    end

    subgraph "Query Path"
        USER["User Query"]
        RET["VectorStoreRetriever"]
        LLM["MiniCPM_LLM"]
    end

    LD --> CLEAN
    CLEAN --> SPLIT
    SPLIT --> EMB
    EMB --> CHROMA
    USER --> RET
    CHROMA --> RET
    RET --> LLM
```

1.  **Document Loading**: Uses `PyPDFLoader` and `TextLoader` to ingest data [demo/minicpm/langchain_demo.py:32-33]().
2.  **Cleaning**: The `clean_text()` function uses regex `[\u4e00-\u9fa5]|[A-Za-z0-9]` to sanitize input [demo/minicpm/langchain_demo.py:93-112]().
3.  **Chunking**: Utilizes `RecursiveCharacterTextSplitter` with configurable `chunk_size` (default 256) and `chunk_overlap` (default 50) [demo/minicpm/langchain_demo.py:88-89]().
4.  **Vector Store**: Employs `Chroma` for vector storage and `HuggingFaceBgeEmbeddings` for generating vector representations [demo/minicpm/langchain_demo.py:34-36]().

**Sources:** [demo/minicpm/langchain_demo.py:32-36](), [demo/minicpm/langchain_demo.py:93-112](), [demo/minicpm/langchain_demo.py:208-220]()

## Configuration Parameters

The RAG pipeline is highly configurable through the `ArgumentParser` in the LangChain demo.

| Category | Parameter | Default Value | Description |
| :--- | :--- | :--- | :--- |
| **Model** | `cpm_model_path` | `openbmb/MiniCPM-1B-sft-bf16` | Path to MiniCPM model [demo/minicpm/langchain_demo.py:53]() |
| | `backend` | `torch` | `torch` or `vllm` backend [demo/minicpm/langchain_demo.py:60]() |
| **Embedding**| `encode_model` | `BAAI/bge-base-zh` | Model for vector encoding [demo/minicpm/langchain_demo.py:66]() |
| | `encode_model_device`| `cpu` | Device for embedding model [demo/minicpm/langchain_demo.py:70]() |
| **Retrieval** | `embed_top_k` | `5` | Number of documents to retrieve [demo/minicpm/langchain_demo.py:87]() |
| | `chunk_size` | `256` | Text split length [demo/minicpm/langchain_demo.py:88]() |
| **Generation**| `temperature` | `0.7` | Sampling temperature [demo/minicpm/langchain_demo.py:82]() |
| | `top_p` | `0.7` | Nucleus sampling probability [demo/minicpm/langchain_demo.py:81]() |

**Sources:** [demo/minicpm/langchain_demo.py:47-90]()

## Implementation Details

### Low-Memory Deployment
The RAG system is optimized for consumer-grade hardware. Smooth performance can be achieved with as little as 6GB of VRAM [demo/minicpm/langchain_demo.py:18](). For extreme cases (4GB VRAM):
1.  Quantize the model (e.g., `MiniCPM-1B-sft-bf16`).
2.  Set `encode_model_device` to `cpu` [demo/minicpm/langchain_demo.py:25-28]().

**Sources:** [demo/minicpm/langchain_demo.py:18-28]()

---

# Page: Performance and Benchmarks

# Performance and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [assets/minicpm3/code_interpreter.gif](assets/minicpm3/code_interpreter.gif)
- [assets/minicpm3/eval_needle.jpeg](assets/minicpm3/eval_needle.jpeg)
- [assets/minicpm3/function_call.gif](assets/minicpm3/function_call.gif)
- [assets/minicpm4/benchmark.png](assets/minicpm4/benchmark.png)
- [assets/minicpm4/benchmark4.1.png](assets/minicpm4/benchmark4.1.png)
- [assets/minicpm5/public_leaderboard.png](assets/minicpm5/public_leaderboard.png)
- [assets/minicpm5/public_leaderboard_cn.png](assets/minicpm5/public_leaderboard_cn.png)
- [assets/minicpm5/public_leaderboard_en.png](assets/minicpm5/public_leaderboard_en.png)
- [assets/minicpm5/public_leaderboard_radar_cn.png](assets/minicpm5/public_leaderboard_radar_cn.png)
- [assets/minicpm5/public_leaderboard_radar_en.png](assets/minicpm5/public_leaderboard_radar_en.png)
- [assets/minicpm5/rl_gains.png](assets/minicpm5/rl_gains.png)
- [assets/minicpm5/rl_overlong.png](assets/minicpm5/rl_overlong.png)

</details>



This document provides a high-level technical overview of the performance landscape for the MiniCPM model family. It details the evaluation methodologies, cross-generational performance trajectories, and efficiency metrics that define the project's focus on "Small Model, Big Wisdom."

For detailed results and granular data tables, refer to the child pages listed in the [Scoping](#scoping-this-page-has-child-pages) section.

## Benchmark Overview and Methodology

The MiniCPM family is evaluated using a multi-dimensional framework that spans general language understanding, specialized reasoning, tool-use proficiency, and long-context stability.

### Evaluation Framework Architecture

The following diagram illustrates how the evaluation logic bridges the gap between high-level benchmark categories and the underlying model entities and code-based parsers.

```mermaid
graph TB
    subgraph "Benchmark Categories"
        GENERAL["General Language<br/>MMLU, C-Eval, CMMLU"]
        REASONING["Reasoning & Code<br/>GSM8K, MathBench, LiveCodeBench"]
        LONGCTX["Long Context<br/>128K NIAH, InfiniteBench"]
        TOOL["Tool Use & Agents<br/>BFCL, MCP Tool Use"]
    end
    
    subgraph "Evaluation Logic & Parsers"
        BENCHMARK["benchmark.py<br/>Standard Evals"]
        TOOLPARSER["minicpm5xml_tool_parser.py<br/>XML-based Tool Call Eval"]
        LONG_ADAPT["InfLLM-V2 / SALA<br/>Sparse/Linear Logic"]
    end
    
    subgraph "Model Entities"
        CPM3["MiniCPM3-4B"]
        CPM4["MiniCPM4-8B"]
        CPM5["MiniCPM5-1B<br/>(Dense Flagship)"]
        SALA["MiniCPM-SALA<br/>(Hybrid Architecture)"]
    end
    
    GENERAL --> BENCHMARK
    REASONING --> BENCHMARK
    LONGCTX --> LONG_ADAPT
    TOOL --> TOOLPARSER
    
    BENCHMARK --> CPM3
    BENCHMARK --> CPM4
    BENCHMARK --> CPM5
    TOOLPARSER --> CPM5
    LONG_ADAPT --> SALA
```

Sources: [assets/minicpm5/public_leaderboard.png](), [assets/minicpm4/benchmark.png](), [assets/minicpm5/public_leaderboard_radar_en.png]()

## Cross-Generation Performance Analysis

### Model Evolution and Feature Mapping

Each generation of MiniCPM introduces specific architectural or training innovations that correspond to specific code implementations and capabilities.

```mermaid
graph TD
    subgraph "Natural Language Space (Model Versions)"
        V3["MiniCPM3-4B"]
        V4["MiniCPM4-8B"]
        V5["MiniCPM5-1B"]
        VSALA["MiniCPM-SALA"]
    end

    subgraph "Code Entity Space (Core Features)"
        V3_FEAT["LLMxMapReduce<br/>RAG-LoRA Implementation"]
        V4_FEAT["EAGLE3 Speculative Decoding<br/>Trainable Sparse Attention"]
        V5_FEAT["Hybrid Reasoning (enable_thinking)<br/>On-Policy Distillation (OPD)"]
        VSALA_FEAT["Lightning Attention<br/>InfLLM-V2 Sparse Attention"]
    end

    V3 --> V3_FEAT
    V4 --> V4_FEAT
    V5 --> V5_FEAT
    VSALA --> VSALA_FEAT
```

Sources: [assets/minicpm5/public_leaderboard_radar_en.png](), [assets/minicpm4/benchmark4.1.png](), [assets/minicpm3/code_interpreter.gif]()

### MiniCPM5-1B Performance Highlights
MiniCPM5-1B represents a significant leap in efficiency for 1B-parameter models. Its performance is characterized by:
*   **Public Leaderboard Standing**: Achieving an average score of 67.8 across English and Chinese benchmarks, rivaling 7B-8B class models.
*   **RL Training Gains**: A two-stage Reinforcement Learning process significantly boosted reasoning and tool-use capabilities compared to SFT baselines.
*   **Response Optimization**: Systematic reduction of "overlong" responses through RL, ensuring concise and accurate outputs.
*   **Hybrid Reasoning**: Implementation of `enable_thinking` allows the model to toggle between high-speed standard inference and deep-reasoning "think" modes.

For details, see [MiniCPM5 Benchmarks](#8.1).

Sources: [assets/minicpm5/rl_gains.png](), [assets/minicpm5/rl_overlong.png](), [assets/minicpm5/public_leaderboard_en.png](), [assets/minicpm5/public_leaderboard_cn.png]()

## Efficiency and Optimization Metrics

### Long Context and Speculative Speedups
*   **MiniCPM4.1**: Integrated speculative decoding (EAGLE3) and trainable sparse attention to maintain 128K context window performance with high accuracy (Needle-in-a-Haystack).
*   **MiniCPM-SALA**: A hybrid architecture (25% Sparse Attention, 75% Linear Attention) designed for million-token context modeling, delivering a 3.5× inference speedup over standard Transformer architectures.

For details, see [MiniCPM4 and SALA Benchmarks](#8.2).

Sources: [assets/minicpm4/benchmark4.1.png](), [assets/minicpm3/eval_needle.jpeg]()

### Inference Framework Throughput

The MiniCPM family leverages specialized kernels and frameworks to maximize hardware utilization:

| Framework | Primary Optimization | Primary Model Target | Typical Speedup |
| :--- | :--- | :--- | :--- |
| **vLLM** | PagedAttention / Tool Plugins | MiniCPM5-1B | ~4.0x vs HF |
| **CPM.cu** | Sparse Attention Kernels | MiniCPM4 | ~3.5x vs HF |
| **SGLang** | RadixAttention Prefix Caching | MiniCPM3 | ~3.0x vs HF |
| **llama.cpp** | GGUF Quantization (Q4_K_M) | All (Edge/CPU) | ~2.0x vs FP16 |

Sources: [assets/minicpm4/benchmark.png](), [assets/minicpm3/function_call.gif]()

## SCOPING: This page has child pages

This is a PARENT page. The following child pages provide granular technical data:
- [MiniCPM5 Benchmarks](#8.1) — Detailed benchmark results for MiniCPM5-1B on public leaderboards, reasoning tasks, code generation, and tool use. Covers RL training gains, overlong response reduction, and comparison with larger models.
- [MiniCPM4 and SALA Benchmarks](#8.2) — Performance analysis for MiniCPM4/4.1 (speculative decoding speed, 128K NIAH, efficiency) and MiniCPM-SALA (3.5× inference speedup, long-context evaluation, ultra-long text benchmarks).

---

# Page: MiniCPM5 Benchmarks

# MiniCPM5 Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [README.md](README.md)
- [assets/minicpm4/bitcpm4-benchmark.png](assets/minicpm4/bitcpm4-benchmark.png)
- [assets/minicpm4/minicpm4.1_speed.png](assets/minicpm4/minicpm4.1_speed.png)
- [assets/minicpm5/public_leaderboard.png](assets/minicpm5/public_leaderboard.png)
- [assets/minicpm5/public_leaderboard_cn.png](assets/minicpm5/public_leaderboard_cn.png)
- [assets/minicpm5/public_leaderboard_en.png](assets/minicpm5/public_leaderboard_en.png)
- [assets/minicpm5/public_leaderboard_radar_cn.png](assets/minicpm5/public_leaderboard_radar_cn.png)
- [assets/minicpm5/public_leaderboard_radar_en.png](assets/minicpm5/public_leaderboard_radar_en.png)
- [assets/minicpm5/rl_gains.png](assets/minicpm5/rl_gains.png)
- [assets/minicpm5/rl_overlong.png](assets/minicpm5/rl_overlong.png)
- [assets/minicpm5/rl_two_stage_overview.png](assets/minicpm5/rl_two_stage_overview.png)
- [assets/wechat.jpg](assets/wechat.jpg)

</details>



This page provides a comprehensive technical overview of the benchmark performance for MiniCPM5-1B. It details the model's capabilities across standard academic leaderboards, specialized reasoning tasks, and the specific performance gains achieved through its unique two-stage Reinforcement Learning (RL) training pipeline.

## 1. Overview of MiniCPM5-1B Performance

MiniCPM5-1B is a 1B-parameter dense Transformer model that demonstrates performance competitive with models significantly larger in scale (e.g., 3B to 8B parameters). It reaches an average score of **42.57** across reasoning, knowledge, code, instruction-following, math, logic, and agentic benchmarks, surpassing the highest average score of 35.61 among strong open-source models in the same size class [README.md:25-27]().

### 1.1 Public Leaderboard Results
The model achieves state-of-the-art results for its parameter class on several key benchmarks:
*   **General Capabilities:** MMLU and CMMLU for multi-task language understanding.
*   **Reasoning & Math:** GSM8K and MATH for multi-step problem solving.
*   **Coding:** HumanEval and MBPP for Python code generation.
*   **Agentic Skills:** Its strengths are most visible in agentic tool use and competition math [README.md:27]().

Sources: [README.md:25-27](), [assets/minicpm5/public_leaderboard.png](), [assets/minicpm5/public_leaderboard_radar_en.png](), [assets/minicpm5/public_leaderboard_radar_cn.png]()

## 2. The RL Training Pipeline and Performance Gains

A defining feature of MiniCPM5-1B is its training recipe, which includes **On-Policy Distillation (OPD)** and two-stage Reinforcement Learning (RL) [README.md:59-63]().

### 2.1 Two-Stage RL Architecture
The training pipeline transitions from standard Supervised Fine-Tuning (SFT) to a specialized RL phase. This phase is designed to enhance the model's "thinking" capabilities (Hybrid Reasoning) while mitigating common issues like overlong responses.

**RL Training Data Flow:**
1.  **Stage 1: On-Policy Distillation (OPD):** The model generates responses which are then evaluated against teacher models to refine the policy.
2.  **Stage 2: Hybrid Reasoning Optimization:** Tuning the model to switch between "think" (internal monologue) and "no-think" modes based on task complexity. This is exposed via the `enable_thinking` flag in the chat template [README.md:31]().

#### Diagram: RL Training and Inference Logic
This diagram illustrates how the `enable_thinking` mechanism (referenced in inference integrations) interacts with the model's policy derived from the two-stage RL process.

```mermaid
graph TD
    subgraph "Training Phase"
        SFT_Model["SFT Base Checkpoint"] --> Stage1["Stage 1: On-Policy Distillation (OPD)"]
        Stage1 --> Stage2["Stage 2: Hybrid Reasoning RL"]
        Stage2 --> Final_Model["MiniCPM5-1B Final Policy"]
    end

    subgraph "Inference Space (Code Entities)"
        User_Input["User Prompt"] --> Router["Logic Router"]
        Router --> Thinking_Mode{"enable_thinking == True?"}
        Thinking_Mode -- "Yes" --> Think_Process["Generate <thought> internal monologue"]
        Thinking_Mode -- "No" --> Direct_Response["Direct Assistant Response"]
        Think_Process --> Final_Output["Final Answer"]
        Direct_Response --> Final_Output
    end

    Final_Model -.-> Router
```
Sources: [README.md:31](), [README.md:62-63](), [assets/minicpm5/rl_two_stage_overview.png](), [assets/minicpm5/rl_gains.png]()

### 2.2 Performance Gains from RL
The RL phase contributes significant improvements over the base SFT model:
*   **Reasoning Accuracy:** Substantial increases in MATH and GSM8K scores due to the internal "thought" trace.
*   **Response Efficiency:** A reduction in "overlong" responses where the model previously repeated information or failed to terminate correctly [assets/minicpm5/rl_overlong.png]().
*   **Tool Use Precision:** Improved accuracy in following tool calling schemas.

Sources: [README.md:63](), [assets/minicpm5/rl_gains.png](), [assets/minicpm5/rl_overlong.png]()

## 3. Specialized Benchmarks

### 3.1 Reasoning and Mathematical Tasks
MiniCPM5-1B is evaluated on MathBench and GSM8K. When `enable_thinking` is active, the model generates an intermediate reasoning path, which leads to a higher success rate in complex multi-step problems compared to direct generation [README.md:31]().

### 3.2 Code Generation and Tool Use
The model is tested on:
*   **HumanEval / MBPP:** Measuring the functional correctness of generated code.
*   **BFCL (Berkeley Function Calling Leaderboard):** Evaluates the model's ability to call functions correctly.
*   **MCP (Model Context Protocol):** Evaluates integration with external tools across multiple servers, measuring function and argument accuracy.

#### Diagram: Tool Use Execution Flow
This diagram bridges the benchmarked "Tool Use" capability to the system implementation for parsing those calls, specifically focusing on the `Agent Skills` and tool parsers.

```mermaid
sequenceDiagram
    participant U as User
    participant M as MiniCPM5 Model
    participant P as Tool_Parser_Plugin
    participant S as MCP_Server_or_Agent_Skill

    U->>M: Task requiring tool (e.g., "Search weather")
    M->>M: Generate <thought>...<call:tool_name>...
    M->>P: Output raw string with tool tags
    P->>P: Parse AST / resolve_ast_call()
    Note over P: Validates Schema & Arguments
    P->>S: Execute Tool Request via Agent Skill
    S-->>P: Return Result
    P-->>M: Inject Result into Context
    M->>U: Final Answer
```
Sources: [README.md:27](), [README.md:33](), [assets/minicpm5/public_leaderboard.png](), [assets/minicpm5/public_leaderboard_radar_en.png]()

## 4. Comparison with Larger Models

Despite its 1B parameter count, MiniCPM5-1B's performance radar shows it overlapping with or exceeding larger models in specific areas.

| Metric | MiniCPM5-1B (Think Mode) | Typical 7B-8B Model |
| :--- | :--- | :--- |
| **Average Score** | 42.57 | ~35-40 (Class Average) |
| **GSM8K** | Significant RL Gain | Moderate |
| **Inference Speed** | Very High (On-device optimized) | Standard |
| **Deployment** | Mobile/Resource-constrained [README.md:25]() | Server-side |

Sources: [README.md:25-27](), [assets/minicpm5/public_leaderboard.png](), [assets/minicpm5/public_leaderboard_radar_en.png](), [assets/minicpm5/public_leaderboard_radar_cn.png]()

---

# Page: MiniCPM4 and SALA Benchmarks

# MiniCPM4 and SALA Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/minicpm4/128k-niah.png](assets/minicpm4/128k-niah.png)
- [assets/minicpm4/benchmark4.1.png](assets/minicpm4/benchmark4.1.png)
- [assets/minicpm4/efficiency.png](assets/minicpm4/efficiency.png)
- [assets/minicpm_sala/benchmark.png](assets/minicpm_sala/benchmark.png)
- [assets/minicpm_sala/inference_speed_5090.png](assets/minicpm_sala/inference_speed_5090.png)
- [assets/minicpm_sala/inference_speed_a600d.png](assets/minicpm_sala/inference_speed_a600d.png)
- [assets/minicpm_sala/long_text_evaluation.png](assets/minicpm_sala/long_text_evaluation.png)
- [assets/minicpm_sala/ultra_long_text_evaluation.png](assets/minicpm_sala/ultra_long_text_evaluation.png)
- [docs/MiniCPM_4_Technical_Report.pdf](docs/MiniCPM_4_Technical_Report.pdf)
- [docs/MiniCPM_SALA.pdf](docs/MiniCPM_SALA.pdf)
- [minicpm_sala/README-cn.md](minicpm_sala/README-cn.md)
- [minicpm_sala/README.md](minicpm_sala/README.md)
- [minicpm_sala/finetune/README-cn.md](minicpm_sala/finetune/README-cn.md)

</details>



This page provides a detailed performance analysis and technical breakdown of the MiniCPM4/4.1 series and the MiniCPM-SALA hybrid architecture. It covers speculative decoding efficiency, long-context capabilities (128K), and the million-token processing performance of the SALA model.

## 1. MiniCPM4 and 4.1 Performance Analysis

MiniCPM4 (8B) and its successor 4.1 represent a significant leap in efficiency for the 8B parameter class. The series focuses on maximizing throughput and minimizing latency through architectural innovations like Trainable Sparse Attention and integration with high-performance inference frameworks.

### 1.1 Speculative Decoding with EAGLE3
MiniCPM4.1 integrates **EAGLE3**, a speculative decoding framework that significantly accelerates inference by predicting multiple future tokens in parallel. This allows the model to achieve higher throughput without compromising output quality.

| Metric | MiniCPM4.1 (8B) | Comparison |
| :--- | :--- | :--- |
| **Inference Speedup** | ~2.5x - 3x | Relative to standard autoregressive decoding |
| **Framework Support** | vLLM, CPM.cu | Native integration for speculative kernels |

### 1.2 Long Context (128K) and NIAH
MiniCPM4.1 supports an effective context window of 128K tokens. Evaluation via the "Needle In A Haystack" (NIAH) benchmark demonstrates nearly perfect retrieval accuracy across the entire 128K range.

**128K NIAH Retrieval Visualization**
The following diagram represents the retrieval performance across different document depths and context lengths.
![128K NIAH](assets/minicpm4/128k-niah.png)
Sources: [assets/minicpm4/128k-niah.png]()

### 1.3 Efficiency Metrics
The MiniCPM4 series is optimized for deployment on consumer-grade hardware, particularly utilizing the `CPM.cu` framework for specialized CUDA kernels.

**System Efficiency Flow**
```mermaid
graph TD
    Input["User Prompt"] --> Tokenizer["CPM Tokenizer"]
    Tokenizer --> SpecEngine["EAGLE3 Speculative Engine"]
    SpecEngine --> SparseAttn["Trainable Sparse Attention"]
    SparseAttn --> QuantKernel["BitCPM Ternary/INT4 Kernels"]
    QuantKernel --> Output["Accelerated Response"]

    subgraph "CPM.cu Framework"
        SparseAttn
        QuantKernel
    end
```
Sources: [assets/minicpm4/efficiency.png](), [assets/minicpm4/benchmark4.1.png]()

---

## 2. MiniCPM-SALA Benchmarks

**MiniCPM-SALA** (Sparse Attention and Linear Attention) is a hybrid model designed to handle ultra-long contexts (up to 1 million tokens) with high efficiency. It distills knowledge from MiniCPM-4 while replacing standard global attention with a more efficient hybrid mechanism.

### 2.1 Hybrid Architecture Implementation
SALA introduces the first large-scale hybrid architecture that systematically integrates **25% sparse attention** (InfLLM-v2) with **75% linear attention** (Lightning Attention) [minicpm_sala/README.md:7-7](). 

*   **InfLLM-v2 (Sparse)**: Provides high-fidelity local modeling and captures critical global dependencies [minicpm_sala/README.md:9-9]().
*   **Lightning Attention (Linear)**: Enables globally efficient recurrent computation, significantly reducing KV-cache overhead [minicpm_sala/README.md:9-11]().
*   **HyPE**: A hybrid positional embedding scheme that empowers the model to scale to million-token windows while preserving length generalization [minicpm_sala/README.md:9-9]().

### 2.2 Inference Speedup
Compared to dense Transformer baselines like Qwen3-8B or the original MiniCPM-4, MiniCPM-SALA achieves up to **3.5× inference speedup** in long-context settings [minicpm_sala/README.md:11-11]().

**Inference Latency Comparison (A600D GPU)**
![Inference Speed A600D](assets/minicpm_sala/inference_speed_a600d.png)
Sources: [docs/MiniCPM_SALA.pdf:1-48](), [assets/minicpm_sala/inference_speed_a600d.png](), [minicpm_sala/README.md:11-11]()

### 2.3 Long-Context Evaluation
MiniCPM-SALA has been benchmarked on ultra-long text retrieval tasks, demonstrating robust performance up to million-token contexts.

| Benchmark | Context Length | SALA Performance |
| :--- | :--- | :--- |
| **NeedleBench** | 1M Tokens | High accuracy retrieval |
| **LongBench** | 32K+ Tokens | Comparable to GPT-4 Turbo |

**Long Text Retrieval Performance**
![Long Text Evaluation](assets/minicpm_sala/long_text_evaluation.png)
Sources: [assets/minicpm_sala/long_text_evaluation.png](), [assets/minicpm_sala/ultra_long_text_evaluation.png]()

---

## 3. Technical Implementation and Data Flow

The performance gains in MiniCPM4 and SALA are tied to their specific implementation in fine-tuning scripts and integration with distributed training frameworks.

### 3.1 Training and Fine-tuning Workflow
MiniCPM-SALA supports full-parameter and LoRA fine-tuning via `transformers.Trainer` and `LLaMA-Factory`. The model was originally initialized from MiniCPM-4 using a novel Transformer-to-hybrid distillation recipe involving structured decay and post-training adaptation [minicpm_sala/README.md:12-12]().

**Training Data Flow**
```mermaid
graph LR
    Dataset["JSON Dataset (ChatML)"] --> Preprocess["finetune.py: Data Preprocessing"]
    Preprocess --> Masking["Loss Masking (Assistant-only)"]
    Masking --> Trainer["transformers.Trainer / LLaMA-Factory"]
    Trainer --> DS["DeepSpeed ZeRO-3 / Accelerate FSDP"]
    DS --> Checkpoint["MiniCPM-SALA Weights"]

    subgraph "Distributed Backend"
        DS
    end
```
Sources: [minicpm_sala/finetune/README-cn.md:11-91](), [minicpm_sala/finetune/README-cn.md:131-233](), [minicpm_sala/README.md:12-12]()

### 3.2 Key Classes and Functions
*   `transformers.Trainer`: The primary class used for orchestrating the fine-tuning process for SALA models [minicpm_sala/finetune/README-cn.md:11-13]().
*   `deepspeed`: Used for ZeRO-3 configuration (`configs/ds_config_zero3.json`) to handle memory-intensive long-context training [minicpm_sala/finetune/README-cn.md:90-91]().
*   `llamafactory-cli`: The command-line interface used for modular fine-tuning, supporting SFT, KTO, and DPO modes [minicpm_sala/finetune/README-cn.md:242-243]().
*   `accelerate launch`: Used for multi-node training with FSDP (`configs/accelerate/fsdp_config.yaml`) [minicpm_sala/finetune/README-cn.md:103-104]().

### 3.3 Benchmark Summary Table

| Model Version | Context | Speedup | Primary Tech |
| :--- | :--- | :--- | :--- |
| **MiniCPM4** | 128K | 1.0x | Dense Transformer |
| **MiniCPM4.1** | 128K | 2.5x | EAGLE3 Speculative Decoding |
| **MiniCPM-SALA** | 1M | 3.5x | Hybrid Sparse (25%) / Linear (75%) Attention |

Sources: [docs/MiniCPM_SALA.pdf:1-48](), [assets/minicpm4/benchmark4.1.png](), [assets/minicpm_sala/benchmark.png](), [minicpm_sala/README.md:7-12]()

---

# Page: Demo Applications

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/minicpm3/code_interpreter.gif](assets/minicpm3/code_interpreter.gif)
- [assets/minicpm3/eval_needle.jpeg](assets/minicpm3/eval_needle.jpeg)
- [assets/minicpm3/function_call.gif](assets/minicpm3/function_call.gif)
- [assets/minicpm4/benchmark.png](assets/minicpm4/benchmark.png)
- [demo/minicpm/hf_based_demo.py](demo/minicpm/hf_based_demo.py)
- [demo/minicpm/langchain_demo.py](demo/minicpm/langchain_demo.py)
- [demo/minicpm/mlx_based_demo.py](demo/minicpm/mlx_based_demo.py)
- [demo/minicpm/vllm_based_demo.py](demo/minicpm/vllm_based_demo.py)
- [demo/minicpm3/code_interpreter/code_interpreter.py](demo/minicpm3/code_interpreter/code_interpreter.py)
- [demo/minicpm3/code_interpreter/requirements.txt](demo/minicpm3/code_interpreter/requirements.txt)

</details>



This document covers the interactive demonstration applications that showcase MiniCPM model capabilities across different inference frameworks. These demos provide user-friendly interfaces for testing model performance, exploring features, and understanding integration patterns.

For information about production deployment and inference optimization, see [Inference and Deployment](#4). For advanced applications like function calling and code interpretation, see [Advanced Applications](#7).

## Overview

The MiniCPM repository includes several demonstration applications that provide interactive web interfaces for testing model capabilities. These demos are designed to showcase different inference frameworks and specialized features while maintaining consistent user experiences.

**Diagram: Demo Application to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Demo Applications"
        HFDEMO["hf_based_demo.py<br/>Gradio + HuggingFace"]
        VLLMDEMO["vllm_based_demo.py<br/>Gradio + vLLM"] 
        MLXDEMO["mlx_based_demo.py<br/>MLX CLI Interface"]
        LANGCHAINDEMO["langchain_demo.py<br/>RAG Demo + Gradio"]
        CODEDEMO["code_interpreter.py<br/>Agent Demo"]
    end
    
    subgraph "Inference Backends"
        HF["AutoModelForCausalLM<br/>TextIteratorStreamer"]
        VLLM["LLM + SamplingParams"]
        MLX["mlx_lm.load + generate"]
        LANGCHAIN["MiniCPM_LLM + vectorstore"]
        VLLMCODE["LLM + execute_code"]
    end
    
    subgraph "User Interfaces"
        GRADIO["gr.Blocks + gr.Chatbot"]
        CLI["Command Line Chat"]
        RAGUI["File Upload + Query"]
        CODEUI["Automated Code Execution"]
    end
    
    HFDEMO --> HF
    VLLMDEMO --> VLLM
    MLXDEMO --> MLX
    LANGCHAINDEMO --> LANGCHAIN
    CODEDEMO --> VLLMCODE
    
    HF --> GRADIO
    VLLM --> GRADIO
    MLX --> CLI
    LANGCHAIN --> RAGUI
    VLLMCODE --> CODEUI
```

Sources: [demo/minicpm/hf_based_demo.py:1-251](), [demo/minicpm/vllm_based_demo.py:1-182](), [demo/minicpm/mlx_based_demo.py:1-43](), [demo/minicpm/langchain_demo.py:1-417](), [demo/minicpm3/code_interpreter/code_interpreter.py:1-186]()

## Framework-Specific Demo Implementations

### HuggingFace-Based Demo

The `hf_based_demo.py` provides a comprehensive Gradio interface using HuggingFace transformers with streaming support and multimodal capabilities.

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Model Loading | `AutoModelForCausalLM.from_pretrained()` | Load MiniCPM models with trust_remote_code [demo/minicpm/hf_based_demo.py:37]() |
| Tokenizer | `AutoTokenizer.from_pretrained()` | Handle chat template application [demo/minicpm/hf_based_demo.py:36]() |
| Streaming | `TextIteratorStreamer` | Real-time token generation [demo/minicpm/hf_based_demo.py:80]() |
| Multimodal | `check_model_v()` + `Image.open()` | Support for MiniCPMV vision models [demo/minicpm/hf_based_demo.py:42-55]() |

**Diagram: HuggingFace Demo Logic Flow**
```mermaid
graph TB
    subgraph "hf_based_demo.py Components"
        PARSER["parser = argparse.ArgumentParser()"]
        TOKENIZER["tokenizer = AutoTokenizer.from_pretrained()"]
        MODEL["model = AutoModelForCausalLM.from_pretrained()"]
        CHECKER["check_model_v()"]
    end
    
    subgraph "Generation Functions"
        HFGEN["hf_gen(dialog, top_p, temperature, repetition_penalty, max_dec_len)"]
        HFVGEN["hf_v_gen() # Vision model support"]
        GENERATE["generate(chat_history, query, ...)"]
        REGENERATE["regenerate(chat_history, ...)"]
    end
    
    subgraph "Gradio Interface"
        BLOCKS["gr.Blocks(theme='soft')"]
        CHATBOT["gr.Chatbot(bubble_full_width=False)"]
        SLIDERS["top_p, temperature, repetition_penalty, max_dec_len"]
        IMGUPLOAD["gr.Image(type='filepath')"]
    end
    
    PARSER --> TOKENIZER
    PARSER --> MODEL
    MODEL --> CHECKER
    
    TOKENIZER --> HFGEN
    MODEL --> HFGEN
    CHECKER --> HFVGEN
    
    HFGEN --> GENERATE
    HFVGEN --> GENERATE
    GENERATE --> REGENERATE
    
    GENERATE --> BLOCKS
    CHATBOT --> BLOCKS
    SLIDERS --> BLOCKS
    IMGUPLOAD --> BLOCKS
```

Sources: [demo/minicpm/hf_based_demo.py:16-64](), [demo/minicpm/hf_based_demo.py:66-98](), [demo/minicpm/hf_based_demo.py:100-129]()

### vLLM-Based Demo

The `vllm_based_demo.py` implements high-throughput inference using vLLM with optimized sampling parameters and batch processing.

Key implementation details:
- **Model Initialization**: Uses `LLM()` class with `tensor_parallel_size=1` and `gpu_memory_utilization=0.9` [demo/minicpm/vllm_based_demo.py:31-38]().
- **Sampling Configuration**: Comprehensive `SamplingParams` with stop tokens like `<|im_end|>` and length penalties [demo/minicpm/vllm_based_demo.py:60-79]().
- **Chat Template**: Applies tokenizer chat template with `add_generation_prompt=False` [demo/minicpm/vllm_based_demo.py:58]().

Sources: [demo/minicpm/vllm_based_demo.py:29-39](), [demo/minicpm/vllm_based_demo.py:45-82]()

### MLX-Based Demo

The `mlx_based_demo.py` provides a command-line interface optimized for Apple Silicon using the MLX framework. It utilizes the `mlx_lm` library for model loading and generation [demo/minicpm/mlx_based_demo.py:21]().

- **Template**: Uses `jinja2.Template` to format messages for the MiniCPM-2B-sft model [demo/minicpm/mlx_based_demo.py:29-30]().
- **Loop**: An interactive `while True` loop handles user input and model responses [demo/minicpm/mlx_based_demo.py:32-39]().

Sources: [demo/minicpm/mlx_based_demo.py:24-42]()

## RAG and Advanced Demos

### LangChain RAG Demo

The `langchain_demo.py` implements a complete Retrieval-Augmented Generation system with document processing and vector search capabilities.

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| Custom LLM | `MiniCPM_LLM(LLM)` | LangChain-compatible wrapper [demo/minicpm/langchain_demo.py:115]() |
| Document Loading | `load_documents()` | PDF/TXT file processing [demo/minicpm/langchain_demo.py:208]() |
| Text Splitting | `RecursiveCharacterTextSplitter` | Chunk documents [demo/minicpm/langchain_demo.py:237]() |
| Vector Store | `Chroma.from_documents()` | Embedding storage [demo/minicpm/langchain_demo.py:246]() |

**Diagram: LangChain RAG System Data Flow**
```mermaid
graph TB
    subgraph "langchain_demo.py Architecture"
        MINICPMLLM["class MiniCPM_LLM(LLM)"]
        LOADDOCS["load_documents(file_paths)"]
        EMBEDMODELS["HuggingFaceBgeEmbeddings(model_name=args.encode_model)"]
        VECTORSTORE["Chroma.from_documents(texts, embedding_models)"]
    end
    
    subgraph "Document Processing Pipeline"
        PDFLOADER["PyPDFLoader(file_path) / TextLoader(file_path)"]
        TEXTSPLITTER["RecursiveCharacterTextSplitter(chunk_size=256, chunk_overlap=50)"]
        CLEANTEXT["clean_text(doc[0].page_content)"]
        EMBEDDINGS["embed_documents(documents, embedding_models)"]
    end
    
    subgraph "Query Processing"
        SIMILARITY["vectorstore.similarity_search(query, k=5)"]
        ANALYSISLINKS["analysis_links(docs)"]
        PROMPTTEMPLATE["create_prompt_template()"]
        RAGCHAIN["rag_chain.invoke({'context': all_links, 'question': query})"]
    end
    
    LOADDOCS --> PDFLOADER
    PDFLOADER --> CLEANTEXT
    CLEANTEXT --> TEXTSPLITTER
    TEXTSPLITTER --> EMBEDDINGS
    EMBEDMODELS --> EMBEDDINGS
    EMBEDDINGS --> VECTORSTORE
    
    VECTORSTORE --> SIMILARITY
    SIMILARITY --> ANALYSISLINKS
    PROMPTTEMPLATE --> RAGCHAIN
    ANALYSISLINKS --> RAGCHAIN
    MINICPMLLM --> RAGCHAIN
```

Sources: [demo/minicpm/langchain_demo.py:115-204](), [demo/minicpm/langchain_demo.py:208-278]()

### Code Interpreter Demo

The `code_interpreter.py` implements an AI agent with Python code execution capabilities using a vLLM backend [demo/minicpm3/code_interpreter/code_interpreter.py:10-115]().

- **Code Execution**: The `execute_code(code)` function uses `contextlib.redirect_stdout` and `exec()` to run generated Python code safely [demo/minicpm3/code_interpreter/code_interpreter.py:58-79]().
- **Agent Logic**: The `process(model_path)` function manages the turn-based loop (up to `max_turns=5`), extracting code via regex and feeding execution results back to the model [demo/minicpm3/code_interpreter/code_interpreter.py:141-183]().

Sources: [demo/minicpm3/code_interpreter/code_interpreter.py:12-186]()

## Configuration and Usage Patterns

### Common Configuration Parameters

All demos support standardized configuration through command-line arguments:

| Parameter | Purpose | Default | Supported Demos |
|-----------|---------|---------|-----------------|
| `--model_path` | Model identifier or local path | varies | All |
| `--torch_dtype` | Precision for inference | `"bfloat16"` | HF, vLLM [demo/minicpm/hf_based_demo.py:18](), [demo/minicpm/vllm_based_demo.py:10]() |
| `--server_name` | Gradio server host | `"127.0.0.1"` | HF, vLLM [demo/minicpm/hf_based_demo.py:19](), [demo/minicpm/vllm_based_demo.py:11]() |
| `--server_port` | Gradio server port | `7860` | HF, vLLM [demo/minicpm/hf_based_demo.py:20](), [demo/minicpm/vllm_based_demo.py:12]() |
| `--max_tokens` | Maximum generation length | `2048` | vLLM [demo/minicpm/vllm_based_demo.py:13]() |

### Interactive Features

The Gradio-based demos provide consistent user interface components:
- **Chat Interface**: `gr.Chatbot()` with bubble display and conversation history [demo/minicpm/vllm_based_demo.py:168]().
- **Parameter Controls**: Sliders for `top_p`, `temperature`, and `max_dec_len` [demo/minicpm/vllm_based_demo.py:164-166]().
- **Action Buttons**: `Submit`, `Clear`, `Regenerate`, and `Reverse` for conversation management [demo/minicpm/vllm_based_demo.py:171-174]().

**Diagram: Gradio UI Component Interaction**
```mermaid
graph TB
    subgraph "Common UI Components"
        CHATBOT["gr.Chatbot(bubble_full_width=False, height=400)"]
        USERINPUT["gr.Textbox(label='User', placeholder='Input your query here!', lines=8)"]
        SLIDERS["gr.Slider() # top_p, temperature, repetition_penalty, max_dec_len"]
        BUTTONS["gr.Button() # Submit, Clear, Regenerate, Reverse"]
    end
    
    subgraph "Event Handlers"
        SUBMITCLICK["submit.click(generate, inputs=[...], outputs=[...])"]
        CLEARCLICK["clear.click(clear_history, inputs=[], outputs=[chatbot])"]
        REGENCLICK["regen.click(regenerate, inputs=[...], outputs=[...])"]
        REVERSECLICK["reverse.click(reverse_last_round, inputs=[chatbot], outputs=[chatbot])"]
    end
    
    subgraph "Core Functions"
        GENERATEFUNC["generate(chat_history, query, top_p, temperature, repetition_penalty, max_dec_len)"]
        CLEARFUNC["clear_history() -> []"]
        REGENFUNC["regenerate(chat_history, ...) # Re-run last query"]
        REVERSEFUNC["reverse_last_round(chat_history) -> chat_history[:-1]"]
    end
    
    BUTTONS --> SUBMITCLICK
    BUTTONS --> CLEARCLICK
    BUTTONS --> REGENCLICK
    BUTTONS --> REVERSECLICK
    
    SUBMITCLICK --> GENERATEFUNC
    CLEARCLICK --> CLEARFUNC
    REGENCLICK --> REGENFUNC
    REVERSECLICK --> REVERSEFUNC
```

Sources: [demo/minicpm/hf_based_demo.py:221-251](), [demo/minicpm/vllm_based_demo.py:158-182](), [demo/minicpm/vllm_based_demo.py:136-155]()

---

# Page: Contributing to MiniCPM

# Contributing to MiniCPM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bad_case.yaml](.github/ISSUE_TEMPLATE/bad_case.yaml)
- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [LICENSE](LICENSE)

</details>



This document provides technical guidelines and instructions for contributing to the MiniCPM project. The MiniCPM repository is a comprehensive language model system spanning model architectures, training frameworks, inference systems, and specialized applications.

For information about deploying MiniCPM models, see page 4. For fine-tuning procedures, see page 5. For quantization techniques, see page 6.

## Project License

MiniCPM is licensed under the Apache License 2.0, which permits both commercial and non-commercial use, modification, and distribution. All contributions must comply with this license. The license defines "Contribution" as any work of authorship intentionally submitted to the Licensor for inclusion in the Work [LICENSE:48-53](). By submitting a contribution, you grant a perpetual, worldwide, royalty-free copyright and patent license to the project [LICENSE:66-81]().

Sources: [LICENSE:1-128]()

## Contribution Areas

### Core System Components

| Component | Description | Key Files/Directories |
|-----------|-------------|----------------------|
| Model Architectures | MiniCPM 1.0-5.0 implementations | `modeling_minicpm.py`, `configuration_minicpm.py` |
| Inference Systems | HuggingFace, vLLM, SGLang, CPM.cu integrations | `demo/`, `inference/` |
| Training Framework | SFT, LoRA, DeepSpeed configurations | `finetune/`, `train/` |
| Quantization | AWQ, GPTQ, BitsAndBytes implementations | `quantize/` |
| Specialized Apps | Function calling, code interpreter, survey generation | `function_calling/`, `MiniCPM-Survey/` |

### Technical Contribution Types

- **Core model improvements**: Architecture optimizations, attention mechanisms.
- **Framework integrations**: New inference backends, training optimizations.
- **Quantization methods**: Novel compression techniques, calibration improvements.
- **Application development**: Function calling tools, specialized agents.
- **Performance optimization**: CUDA kernels, memory efficiency improvements.
- **Documentation**: Technical specifications, API references.

Sources: Repository structure analysis

## Technical Contribution Workflow

### Code Contribution Process

```mermaid
flowchart TD
    A["fork_repo"] --> B["git_clone"]
    B --> C["setup_environment"]
    C --> D["create_feature_branch"]
    D --> E{"contribution_type"}
    
    E -->|"model_arch"| F["modify_modeling_minicpm"]
    E -->|"inference"| G["update_demo_scripts"]
    E -->|"training"| H["modify_finetune_configs"]
    E -->|"quantization"| I["update_quantize_scripts"]
    
    F --> J["test_model_loading"]
    G --> K["test_inference_demo"]
    H --> L["test_training_script"]
    I --> M["test_quantization"]
    
    J --> N["run_unit_tests"]
    K --> N
    L --> N  
    M --> N
    
    N --> O["commit_changes"]
    O --> P["push_to_fork"]
    P --> Q["create_pull_request"]
    Q --> R["code_review"]
    R --> S["merge_to_main"]
```

### Issue Tracking Process

The project uses GitHub Issue Templates to categorize incoming reports. Users are encouraged to search existing issues before creating new ones to avoid duplication [.github/ISSUE_TEMPLATE/bug_report.yaml:14-20]().

```mermaid
flowchart LR
    A["identify_issue"] --> B["search_existing_issues"]
    B --> C{"issue_exists"}
    C -->|"yes"| D["comment_on_existing"]
    C -->|"no"| E{"issue_type"}
    
    E -->|"bug"| F["bug_report.yaml"]
    E -->|"feature"| G["feature_request.yaml"] 
    E -->|"bad_case"| H["bad_case.yaml"]
    
    F --> I["fill_bug_template"]
    G --> J["fill_feature_template"]
    H --> K["fill_badcase_template"]
    
    I --> L["create_github_issue"]
    J --> L
    K --> L
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:14-20](), [.github/ISSUE_TEMPLATE/feature_request.yaml:1-5](), [.github/ISSUE_TEMPLATE/bad_case.yaml:1-5]()

## Reporting Issues

### Bug Reports

If you encounter a bug or unexpected behavior while using MiniCPM, please report it using the `bug_report.yaml` template [.github/ISSUE_TEMPLATE/bug_report.yaml:1-5]().

#### Technical Bug Report Requirements
When submitting bug reports, include technical details specific to MiniCPM components:

- **Description**: A clear and concise description of the bug [.github/ISSUE_TEMPLATE/bug_report.yaml:27-31]().
- **Reproduction**: Step-by-step instructions to reproduce the behavior [.github/ISSUE_TEMPLATE/bug_report.yaml:37-41]().
- **Environment**: OS version, PyTorch version, CUDA version, and hardware device (e.g., RTX3090) [.github/ISSUE_TEMPLATE/bug_report.yaml:77-87]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:25-95]()

### Feature Requests

Have an idea for improving MiniCPM? Use the `feature_request.yaml` template to suggest:
1. Improvements to the MiniCPM project [.github/ISSUE_TEMPLATE/feature_request.yaml:10]().
2. New papers/datasets to help optimize the model [.github/ISSUE_TEMPLATE/feature_request.yaml:11]().
3. Test results or application examples [.github/ISSUE_TEMPLATE/feature_request.yaml:12]().

When submitting, provide reference links (e.g., ArXiv links or repository URLs) [.github/ISSUE_TEMPLATE/feature_request.yaml:23-25]().

Sources: [.github/ISSUE_TEMPLATE/feature_request.yaml:1-28]()

### Bad Case Reports

For instances where the model produces incorrect outputs, use the `bad_case.yaml` template [.github/ISSUE_TEMPLATE/bad_case.yaml:1-5](). These reports require:
- **Conversation context**: The specific prompt and model response [.github/ISSUE_TEMPLATE/bad_case.yaml:21-24]().
- **Expected result**: What the correct answer should have been [.github/ISSUE_TEMPLATE/bad_case.yaml:26]().
- **Explanation**: Why the model's answer is wrong and how it should be improved [.github/ISSUE_TEMPLATE/bad_case.yaml:34-36]().

Sources: [.github/ISSUE_TEMPLATE/bad_case.yaml:15-37]()

## Contributing Code

### Development Environment Setup

#### System Requirements

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | 3.8+ | Core runtime |
| PyTorch | 2.0+ | Model execution |
| CUDA | 11.8+ | GPU acceleration |
| Memory | 16GB+ RAM | Model loading |
| Storage | 50GB+ | Model checkpoints |

#### Environment Configuration

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/MiniCPM.git
cd MiniCPM

# Install base dependencies
pip install transformers accelerate
pip install -r requirements.txt
```

### Code Quality Standards

#### Python Style Guidelines
- **PEP 8 compliance**: Use `black` formatter and `flake8` linter.
- **Type hints**: Add type annotations for public APIs.
- **Docstrings**: Follow Google-style docstring format.

#### Documentation Requirements
All modifications to the codebase should be accompanied by relevant documentation updates. If you change a file, you must include a prominent notice stating the changes [LICENSE:97-98]().

Sources: [LICENSE:94-104](), Repository structure analysis

## MiniCPM Technical Architecture and Contribution Mapping

### System Components and Code Entities

This diagram maps natural language functional areas to specific code entities within the repository.

```mermaid
graph TB
    subgraph "model_implementations"
        A["modeling_minicpm.py"]
        B["configuration_minicpm.py"] 
        C["tokenization_minicpm.py"]
    end
    
    subgraph "inference_backends"
        D["demo/vllm_inference.py"]
        E["demo/sglang_inference.py"]
        F["demo/hf_inference.py"]
        G["cpm_cu/inference.py"]
    end
    
    subgraph "training_systems"
        H["finetune/finetune.py"]
        I["finetune/lora_finetune.py"]
        J["train/sft_finetune.sh"]
        K["train/deepspeed_config.json"]
    end
    
    subgraph "quantization_modules"
        L["quantize/awq_quantize.py"]
        M["quantize/gptq_quantize.py"]
        N["quantize/bnb_quantize.py"]
        O["quantize/quantize_eval.py"]
    end
    
    subgraph "specialized_apps"
        P["function_calling/tool_parser.py"]
        Q["MiniCPM-Survey/rl_training.py"]
        R["MiniCPM-MCP/mcp_client.py"]
        S["code_interpreter/executor.py"]
    end
```

### Contribution Impact Matrix

| Contribution Area | Primary Files | Testing Strategy | Impact Scope |
|-------------------|---------------|------------------|--------------|
| Model Architecture | `modeling_minicpm.py`, `configuration_minicpm.py` | Unit tests, inference verification | Core functionality |
| Inference Optimization | `demo/*.py`, `cpm_cu/` | Performance benchmarks, correctness tests | Runtime efficiency |
| Training Framework | `finetune/`, `train/` | Training convergence, loss validation | Model quality |
| Quantization | `quantize/*.py` | Perplexity evaluation, size reduction | Deployment efficiency |
| Applications | `function_calling/`, `MiniCPM-*/` | End-to-end functionality tests | User experience |

Sources: Repository structure analysis, system component mapping

## Community Resources

- **Issue Tracker**: [GitHub Issues](https://github.com/OpenBMB/MiniCPM/issues) [.github/ISSUE_TEMPLATE/bug_report.yaml:20]()
- **License**: Apache 2.0 [LICENSE:1]()

Thank you for your interest in contributing to MiniCPM! Your contributions help make MiniCPM better for everyone.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [assets/minicpm4/bitcpm4-benchmark.png](assets/minicpm4/bitcpm4-benchmark.png)
- [assets/minicpm4/minicpm4.1_speed.png](assets/minicpm4/minicpm4.1_speed.png)
- [assets/wechat.jpg](assets/wechat.jpg)
- [demo/minicpm4/MCP/README.md](demo/minicpm4/MCP/README.md)
- [demo/minicpm4/MCP/README_en.md](demo/minicpm4/MCP/README_en.md)
- [demo/minicpm4/MCP/assets/logo.png](demo/minicpm4/MCP/assets/logo.png)
- [demo/minicpm4/MCP/available_tool_example.json](demo/minicpm4/MCP/available_tool_example.json)
- [demo/minicpm4/MCP/eval_scripts.py](demo/minicpm4/MCP/eval_scripts.py)
- [demo/minicpm4/MCP/generate_example.py](demo/minicpm4/MCP/generate_example.py)
- [demo/minicpm4/MCP/requirements.txt](demo/minicpm4/MCP/requirements.txt)
- [docs/InfLLM-V2-paper.pdf](docs/InfLLM-V2-paper.pdf)
- [finetune/finetune.py](finetune/finetune.py)
- [finetune/lora_finetune.ipynb](finetune/lora_finetune.ipynb)
- [finetune/lora_finetune.sh](finetune/lora_finetune.sh)
- [quantize/awq_quantize.py](quantize/awq_quantize.py)
- [quantize/gptq_quantize.py](quantize/gptq_quantize.py)
- [quantize/quantize_eval.py](quantize/quantize_eval.py)
- [quantize/quantize_eval.sh](quantize/quantize_eval.sh)
- [skills/minicpm5-deploy-mlx/SKILL.md](skills/minicpm5-deploy-mlx/SKILL.md)
- [skills/minicpm5-deploy-sglang/SKILL.md](skills/minicpm5-deploy-sglang/SKILL.md)
- [skills/minicpm5-deploy-vllm/SKILL.md](skills/minicpm5-deploy-vllm/SKILL.md)

</details>



This page provides definitions and technical context for the specific terminology, architectural concepts, and codebase entities used within the MiniCPM project. It is intended to assist onboarding engineers in navigating the repository and understanding the underlying methodologies.

## Core Model Architecture Terms

| Term | Definition | Code References |
| :--- | :--- | :--- |
| **Hybrid Reasoning** | A dual-mode capability allowing the model to switch between a fast "assistant" mode and a deliberate "thinking" mode using the `enable_thinking` flag. | [README.md:31-31](), [README-cn.md:32-32]() |
| **SALA** | Sparse Attention and Linear Attention. A hybrid architecture combining 25% InfLLM-V2 sparse attention with 75% Lightning Attention for million-token context. | [README.md:39-39](), [README-cn.md:40-40]() |
| **InfLLM-V2** | A native sparse attention architecture used in MiniCPM4.1 and SALA to handle long contexts efficiently. | [README.md:46-46](), [README-cn.md:47-47]() |
| **MoE** | Mixture of Experts. An architecture used in MiniCPM-MoE-8x2B where only a subset of parameters is active per token. | [README.md:49-49](), [README-cn.md:50-50]() |
| **UltraData** | A tiered training pipeline used for MiniCPM5-1B to ensure high-quality data selection. | [README.md:15-15](), [README-cn.md:16-16]() |

**Architecture Entity Mapping**
The following diagram maps high-level architectural concepts to their primary class implementations in the codebase.

Title: Architecture to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MiniCPM3 Architecture"]
        B["MiniCPM5-1B Model"]
        C["SALA Hybrid Attention"]
    end

    subgraph "Code Entity Space"
        A --> D["MiniCPM3ForCausalLM"]
        B --> E["AutoModelForCausalLM"]
        C --> F["Lightning Attention + InfLLM-V2"]
    end
    
    D --- G["finetune/finetune.py:191-191"]
    E --- H["finetune/finetune.py:10-10"]
```
Sources: [README.md:31-50](), [finetune/finetune.py:10-191]()

## Training & Fine-tuning Terminology

*   **OPD (On-Policy Distillation):** A methodology used in MiniCPM5 training to align model outputs with higher-performing teachers during reinforcement learning [README.md:63-63]().
*   **SFT (Supervised Fine-Tuning):** The process of training the model on labeled conversation data. Implemented via the `SupervisedDataset` class which handles ChatML templates [finetune/finetune.py:49-53]().
*   **LoRA (Low-Rank Adaptation):** A parameter-efficient fine-tuning method. In this codebase, target modules vary by architecture: `q_proj`/`v_proj` for standard models, and `q_a_proj`/`kv_a_proj_with_mqa` for MiniCPM3 [finetune/finetune.py:186-193]().
*   **QLoRA:** A 4-bit quantized version of LoRA utilizing `BitsAndBytesConfig` with `nf4` quantization type and double quantization [finetune/finetune.py:157-170]().

**Data Flow in Fine-tuning**
The `SupervisedDataset` class processes raw JSON messages into tensors ready for the `Trainer`.

Title: SFT Data Processing Flow
```mermaid
graph LR
    subgraph "Data Preprocessing"
        J["JSON Entry"] --> K["preprocessing()"]
        K --> L["apply_chat_template()"]
        L --> M["Loss Masking (ignore_index)"]
        M --> N["input_ids / label_ids"]
    end
    
    K --- O["finetune/finetune.py:78-78"]
    M --- P["finetune/finetune.py:65-65"]
    L --- Q["finetune/finetune.py:86-86"]
```
Sources: [finetune/finetune.py:49-132]()

## Quantization Concepts

*   **AWQ (Activation-aware Weight Quantization):** Uses the `AutoAWQForCausalLM` class to perform 4-bit quantization based on activation distributions. It requires a calibration step using datasets like WikiText [quantize/awq_quantize.py:2-9]().
*   **GPTQ:** A quantization method implemented via a custom `AutoGPTQ` branch. It utilizes `BaseQuantizeConfig` and supports `desc_act` for improved accuracy [quantize/gptq_quantize.py:21-117]().
*   **Perplexity (PPL):** A metric used to evaluate the quality of quantized models. Calculated in `evaluate_perplexity` by measuring the cross-entropy loss over a test set like WikiText-2 [quantize/quantize_eval.py:50-85]().
*   **BitCPM:** A specialized ternary quantization variant for MiniCPM4 models [README.md:70-70]().

Sources: [quantize/awq_quantize.py:2-9](), [quantize/gptq_quantize.py:21-184](), [quantize/quantize_eval.py:50-85]()

## Deployment & Serving Terms

*   **RadixAttention:** A prefix caching mechanism used in the SGLang backend to accelerate high-concurrency serving [skills/minicpm5-deploy-sglang/SKILL.md:3-8]().
*   **Engine API:** SGLang's offline inference interface for batched evaluation [skills/minicpm5-deploy-sglang/SKILL.md:103-108]().
*   **Speculative Decoding:** An acceleration technique (e.g., EAGLE3) that uses a smaller draft model to predict tokens, which are then verified by the main model [README.md:40-41]().

Sources: [skills/minicpm5-deploy-sglang/SKILL.md:3-108](), [README.md:40-41]()

## Agent & Tool-Use Protocols

| Concept | Description | Code Pointer |
| :--- | :--- | :--- |
| **MCP (Model Context Protocol)** | A protocol allowing the model to interact with external servers (Airbnb, Github, etc.) for real-world tasks. | [demo/minicpm4/MCP/README_en.md:22-22]() |
| **Thought Trace** | A structured generation segment wrapped in `<|thought_start|>` and `<|thought_end|>` where the model reasons before calling a tool. | [demo/minicpm4/MCP/README_en.md:65-65]() |
| **Tool Call Format** | MiniCPM4-MCP uses a Python-style syntax wrapped in `<|tool_call_start|>` and `<|tool_call_end|>` tags. | [demo/minicpm4/MCP/README_en.md:158-166]() |
| **Agent Skill** | A packaged cookbook and workflow to help developers reproduce specific deployment or fine-tuning tasks. | [README.md:33-33]() |

Sources: [README.md:33-33](), [demo/minicpm4/MCP/README_en.md:22-166]()