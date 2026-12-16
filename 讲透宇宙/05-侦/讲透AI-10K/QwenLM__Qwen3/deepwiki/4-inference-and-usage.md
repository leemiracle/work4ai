<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3 · page 4 Inference and Usage · fetched 2026-11-19 -->

# Inference and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/deployment/vllm.po](docs/locales/zh_CN/LC_MESSAGES/deployment/vllm.po)
- [docs/locales/zh_CN/LC_MESSAGES/inference/transformers.po](docs/locales/zh_CN/LC_MESSAGES/inference/transformers.po)
- [docs/source/deployment/sglang.md](docs/source/deployment/sglang.md)
- [docs/source/deployment/vllm.md](docs/source/deployment/vllm.md)
- [docs/source/inference/transformers.md](docs/source/inference/transformers.md)

</details>



This section provides comprehensive guidance on different inference methods and usage patterns for Qwen3 models. It covers direct model usage with Transformers, high-performance serving frameworks, local inference options, and advanced features like thinking mode control and function calling.

For deployment and production serving configurations, see [Deployment and Serving](#4). For model optimization techniques, see [Model Optimization](#5).

## Overview of Inference Methods

Qwen3 models support multiple inference approaches, each optimized for different use cases and deployment scenarios. The choice of inference method depends on factors such as performance requirements, hardware constraints, and integration needs.

### Inference Framework Ecosystem

```mermaid
graph TB
    subgraph "Direct Model Usage"
        HF["Hugging Face Transformers<br/>pipeline() interface<br/>AutoModelForCausalLM"]
        MS["ModelScope<br/>AutoModelForCausalLM<br/>AutoTokenizer"]
    end
    
    subgraph "High-Performance Serving"
        VLLM["vLLM<br/>OpenAI API Compatible<br/>PagedAttention"]
        SGL["SGLang<br/>SGL Kernel Optimization<br/>Reasoning Parser"]
        TGI["Text Generation Inference<br/>Hugging Face Official<br/>Speculative Decoding"]
    end
    
    subgraph "Local Inference"
        LLAMA["llama.cpp<br/>GGUF Format<br/>Quantization Support"]
        OLL["Ollama<br/>Model Management<br/>User-friendly CLI"]
        MLX["MLX-LM<br/>Apple Silicon<br/>Metal Acceleration"]
    end
    
    subgraph "Core Model Features"
        THINK["Thinking Mode Control<br/>enable_thinking parameter<br/>Chat Template Management"]
        FUNC["Function Calling<br/>Tool Integration<br/>qwen25 parser"]
        QUANT["Quantization Support<br/>FP8, AWQ, GGUF<br/>Memory Optimization"]
    end
    
    HF --> THINK
    HF --> FUNC
    HF --> QUANT
    MS --> THINK
    MS --> FUNC
    
    VLLM --> THINK
    VLLM --> FUNC
    VLLM --> QUANT
    SGL --> THINK
    SGL --> FUNC
    SGL --> QUANT
    TGI --> THINK
    TGI --> FUNC
    
    LLAMA --> QUANT
    OLL --> QUANT
    MLX --> QUANT
    
    style THINK fill:#f9f9f9
    style FUNC fill:#f9f9f9
    style QUANT fill:#f9f9f9
```

**Framework Selection Criteria:**

| Framework | Best For | Performance | Setup Complexity | Features |
|-----------|----------|-------------|------------------|----------|
| Transformers | Research, prototyping | Moderate | Low | Full model access, streaming |
| vLLM | Production serving | High | Moderate | OpenAI API, reasoning parser |
| SGLang | Complex workflows | High | Moderate | Advanced reasoning, tool calls |
| llama.cpp | Resource-constrained | Variable | Low | Quantization, cross-platform |
| Ollama | Local development | Moderate | Very Low | Model management, easy setup |

Sources: [docs/source/getting_started/quickstart.md:4-5](), [docs/source/deployment/vllm.md:3-5](), [docs/source/deployment/sglang.md:3](), [docs/source/inference/transformers.md:3-4]()

### Core Inference Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        PROMPT["User Prompt"]
        TEMPLATE["Chat Template<br/>apply_chat_template()"]
        TOKENS["Tokenized Input<br/>model_inputs"]
    end
    
    subgraph "Model Execution"
        GEN["model.generate()<br/>SamplingParams<br/>GenerationConfig"]
        THINK_PROC["Thinking Processing<br/>enable_thinking<br/>reasoning_content"]
    end
    
    subgraph "Output Processing"
        DECODE["Token Decoding<br/>tokenizer.decode()"]
        PARSE["Response Parsing<br/>thinking/content split<br/>tool_calls extraction"]
        RESP["Final Response"]
    end
    
    PROMPT --> TEMPLATE
    TEMPLATE --> TOKENS
    TOKENS --> GEN
    GEN --> THINK_PROC
    THINK_PROC --> DECODE
    DECODE --> PARSE
    PARSE --> RESP
    
    subgraph "Configuration"
        TEMP["temperature<br/>top_p, top_k<br/>max_tokens"]
        CHAT["chat_template_kwargs<br/>enable_thinking<br/>reasoning_parser"]
    end
    
    TEMP -.-> GEN
    CHAT -.-> TEMPLATE
```

Sources: [docs/source/getting_started/quickstart.md:45-50](), [docs/source/inference/transformers.md:66-71](), [docs/source/deployment/vllm.md:76-87]()

## Model Variants and Usage Patterns

Qwen3 provides different model variants optimized for specific use cases:

### Model Types and Capabilities

| Model Type | Thinking Mode | Use Case | Recommended Settings |
|------------|---------------|----------|---------------------|
| Qwen3-Instruct-2507 | Non-thinking only | Direct responses, efficiency | `temperature=0.7, top_p=0.8` |
| Qwen3-Thinking-2507 | Thinking only | Complex reasoning | `temperature=0.6, top_p=0.95` |
| Qwen3 (Hybrid) | Both modes | Flexible applications | Mode-specific settings |
| Qwen3-MoE | Both modes | Large-scale inference | Expert parallel support |

### Thinking Mode Control Mechanisms

```mermaid
graph TB
    subgraph "Hard Switch Control"
        HARD_ON["enable_thinking=True<br/>Forces thinking mode"]
        HARD_OFF["enable_thinking=False<br/>Disables thinking completely"]
        TEMPLATE_CTRL["Custom Chat Template<br/>qwen3_nonthinking.jinja"]
    end
    
    subgraph "Soft Switch Control"
        SOFT_THINK["/think command<br/>User instruction"]
        SOFT_NO["/no_think command<br/>User instruction"]
        CONTEXT["Conversation Context<br/>Follows latest instruction"]
    end
    
    subgraph "Implementation"
        APPLY_TEMPLATE["apply_chat_template()<br/>chat_template_kwargs"]
        GENERATION["model.generate()<br/>SamplingParams"]
        PARSING["Response Parsing<br/>reasoning_content extraction"]
    end
    
    HARD_ON --> APPLY_TEMPLATE
    HARD_OFF --> APPLY_TEMPLATE
    TEMPLATE_CTRL --> APPLY_TEMPLATE
    
    SOFT_THINK --> APPLY_TEMPLATE
    SOFT_NO --> APPLY_TEMPLATE
    CONTEXT --> APPLY_TEMPLATE
    
    APPLY_TEMPLATE --> GENERATION
    GENERATION --> PARSING
```

Sources: [docs/source/getting_started/quickstart.md:204-219](), [docs/source/deployment/vllm.md:103-105](), [docs/source/inference/transformers.md:77-98]()

## Framework-Specific Implementation Details

### Transformers Integration

The Transformers framework provides the most direct access to Qwen3 models through the `pipeline()` interface and direct model instantiation:

**Key Classes and Methods:**
- `AutoModelForCausalLM.from_pretrained()` - Model loading
- `AutoTokenizer.from_pretrained()` - Tokenizer initialization  
- `pipeline("text-generation")` - High-level interface
- `apply_chat_template()` - Message formatting with thinking control
- `TextStreamer` / `TextIteratorStreamer` - Streaming support

### High-Performance Serving Integration

Production serving frameworks implement OpenAI-compatible APIs with advanced features:

**vLLM Specific Features:**
- `vllm serve` command with tensor parallelism
- `--enable-reasoning --reasoning-parser qwen3` for thinking content
- `--enable-auto-tool-choice --tool-call-parser hermes` for function calls
- `chat_template_kwargs` for thinking control

**SGLang Specific Features:**
- `sglang.launch_server` with reasoning parser support
- `--reasoning-parser qwen3` for structured thinking output
- `--tool-call-parser qwen25` for function calling
- Advanced structured output support

Sources: [docs/source/inference/transformers.md:20-41](), [docs/source/deployment/vllm.md:24-37](), [docs/source/deployment/sglang.md:23-38]()

## Quantization and Optimization

Qwen3 supports multiple quantization approaches for memory and compute optimization:

### Available Quantization Methods

```mermaid
graph TB
    subgraph "Pre-quantized Models"
        FP8["FP8 Models<br/>Qwen/Qwen3-8B-FP8<br/>Block-wise quantization"]
        AWQ["AWQ Models<br/>Qwen/Qwen3-8B-AWQ<br/>Activation-aware quantization"]
    end
    
    subgraph "GGUF Quantization"
        CONVERT["convert-hf-to-gguf.py<br/>Model conversion"]
        QUANTIZE["llama-quantize<br/>Q4_K_M, Q8_0 presets"]
        IMATRIX["llama-imatrix<br/>Importance matrix calibration"]
    end
    
    subgraph "Runtime Support"
        GPU_CAPS["GPU Compute Capability<br/>>8.9 for FP8 w8a8<br/>Ampere for FP8 w8a16"]
        FRAMEWORKS["Framework Support<br/>vLLM, SGLang, Transformers<br/>llama.cpp, Ollama"]
    end
    
    FP8 --> FRAMEWORKS
    AWQ --> FRAMEWORKS
    CONVERT --> QUANTIZE
    QUANTIZE --> FRAMEWORKS
    IMATRIX --> QUANTIZE
    
    GPU_CAPS -.-> FP8
    GPU_CAPS -.-> FRAMEWORKS
```

**Quantization Performance Characteristics:**
- **FP8**: Best performance on modern GPUs (Ada Lovelace, Hopper), ~50% memory reduction
- **AWQ**: Good balance of quality and efficiency, broad GPU support
- **GGUF**: Maximum compatibility, extensive quantization options (Q4_K_M to Q8_0)

Sources: [docs/source/deployment/vllm.md:224-249](), [docs/source/quantization/llama.cpp.md:40-51](), [docs/source/inference/transformers.md:137-158]()

## Context Length and Memory Management

Qwen3 models support context lengths up to 32,768 tokens in pretraining, with extension capabilities:

### Context Extension Mechanisms

| Method | Max Length | Performance Impact | Framework Support |
|--------|------------|-------------------|------------------|
| Default | 32,768 tokens | Optimal | All frameworks |
| YaRN Scaling | 131,072+ tokens | Degraded on short text | vLLM, SGLang, Transformers |
| Custom Config | Variable | Depends on scaling factor | Framework-specific |

**Implementation Examples:**
- vLLM: `--rope-scaling '{"rope_type":"yarn","factor":4.0}'`
- SGLang: `--json-model-override-args '{"rope_scaling":{"rope_type":"yarn"}}'`
- Transformers: `rope_scaling` in model config or pipeline arguments

Sources: [docs/source/deployment/vllm.md:254-273](), [docs/source/deployment/sglang.md:225-244](), [docs/source/inference/transformers.md:170-218]()

## Next Steps

This overview covers the fundamental approaches to Qwen3 inference. For detailed implementation guidance:

- **Direct Usage**: See [Using Transformers Framework](#3.1) for pipeline interfaces and streaming
- **Local Deployment**: See [Local Inference Options](#3.2) for llama.cpp, Ollama, and specialized hardware
- **Function Calling**: See [Function Calling and Tool Use](#3.3) for tool integration patterns
- **Advanced Features**: See [Thinking Mode Control](#3.4) for reasoning capabilities and optimization

For production deployment considerations, refer to [Deployment and Serving](#4) which covers scaling, monitoring, and infrastructure requirements.

---

