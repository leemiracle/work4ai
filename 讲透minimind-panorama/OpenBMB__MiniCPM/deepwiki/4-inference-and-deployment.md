<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM · page 4 Inference and Deployment · fetched 2026-11-26 -->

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

