<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM · page 1 Introduction to MiniCPM · fetched 2026-11-26 -->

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

