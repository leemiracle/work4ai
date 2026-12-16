<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3 · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/locales/zh_CN/LC_MESSAGES/run_locally/mlx-lm.po](docs/locales/zh_CN/LC_MESSAGES/run_locally/mlx-lm.po)

</details>



This document provides a comprehensive introduction to the Qwen3 system, covering its model architecture, deployment options, core capabilities, and integration patterns. Qwen3 is a family of large language models that supports both traditional instruction-following and advanced reasoning through thinking modes, with extensive tooling for deployment across various platforms and hardware configurations.

For specific implementation details on running models locally, see [Local Execution with llama.cpp](#4.1) and [Local Execution with Ollama](#4.2). For production deployment scenarios, see [Deployment and Serving](#5). For function calling and agent workflows, see [Function Calling and Tool Use](#4.3).

## Model Architecture and Variants

Qwen3 consists of multiple model families with different architectural approaches and capabilities. The system supports both dense and Mixture-of-Experts (MoE) architectures across various parameter scales.

### Qwen3 Model Family Structure

```mermaid
graph TB
    subgraph "Qwen3-2507 Series"
        INSTRUCT_2507["Qwen3-Instruct-2507<br/>Non-thinking Mode"]
        THINKING_2507["Qwen3-Thinking-2507<br/>Reasoning Mode"]
    end
    
    subgraph "Model Sizes"
        SIZE_235B["235B-A22B<br/>MoE Architecture"]
        SIZE_30B["30B-A3B<br/>MoE Architecture"]  
        SIZE_4B["4B<br/>Dense Architecture"]
        SIZE_8B["8B<br/>Dense Architecture"]
    end
    
    subgraph "Core Components"
        TOKENIZER["AutoTokenizer<br/>apply_chat_template()"]
        MODEL["AutoModelForCausalLM<br/>generate()"]
        CHAT_TEMPLATE["Chat Template<br/>thinking/non-thinking"]
    end
    
    INSTRUCT_2507 --> SIZE_235B
    INSTRUCT_2507 --> SIZE_30B
    INSTRUCT_2507 --> SIZE_4B
    
    THINKING_2507 --> SIZE_235B
    THINKING_2507 --> SIZE_30B
    THINKING_2507 --> SIZE_4B
    
    SIZE_235B --> TOKENIZER
    SIZE_30B --> MODEL
    SIZE_4B --> CHAT_TEMPLATE
    
    SIZE_8B --> TOKENIZER
```

**Sources:** [README.md:28-43](), [README.md:92-133](), [README.md:136-191]()

The Qwen3-Instruct-2507 variants focus on general-purpose instruction following without thinking content generation, while Qwen3-Thinking-2507 variants include explicit reasoning through `` blocks for complex problem-solving scenarios.

## Core Capabilities

### Thinking Mode Architecture

```mermaid
flowchart TD
    INPUT["User Input"] --> CHAT_TEMPLATE["tokenizer.apply_chat_template()"]
    CHAT_TEMPLATE --> MODE_CHECK{"Model Type"}
    
    MODE_CHECK -->|Instruct-2507| DIRECT_GEN["Direct Generation<br/>max_new_tokens=16384"]
    MODE_CHECK -->|Thinking-2507| THINK_GEN["Thinking Generation<br/>max_new_tokens=32768"]
    
    THINK_GEN --> PARSE_THINK["Parse thinking content<br/>token_id 151668 (</think>)"]
    PARSE_THINK --> EXTRACT_CONTENT["Extract final response<br/>after </think> tag"]
    
    DIRECT_GEN --> OUTPUT["Final Response"]
    EXTRACT_CONTENT --> OUTPUT
    
    subgraph "Legacy Qwen3 (Hybrid Mode)"
        LEGACY_INPUT["User Input"] --> ENABLE_THINKING{"enable_thinking parameter"}
        ENABLE_THINKING -->|False| NO_THINK["Non-thinking Mode"]
        ENABLE_THINKING -->|True| THINK_MODE["Thinking Mode"]
    end
```

**Sources:** [README.md:172-191](), [README.md:195-204]()

### Function Calling and Tool Integration

The system supports comprehensive tool use capabilities through multiple integration patterns:

```mermaid
graph TB
    subgraph "Tool Use Protocols"
        HERMES_XML["Hermes-style<br/>XML Format"]
        OPENAI_TOOLS["OpenAI Tools<br/>JSON Schema"]
        MCP_CONFIG["MCP Configuration<br/>Tool Definitions"]
    end
    
    subgraph "Integration Frameworks"
        QWEN_AGENT["Qwen-Agent<br/>github.com/QwenLM/Qwen-Agent"]
        LANGCHAIN["LangChain<br/>RAG & Chains"]
        LLAMAINDEX["LlamaIndex<br/>Document Retrieval"]
    end
    
    subgraph "Deployment Backends"
        TRANSFORMERS_TOOLS["Direct Transformers<br/>Python Integration"]
        VLLM_TOOLS["vLLM Server<br/>--enable-auto-tool-choice"]
        SGLANG_TOOLS["SGLang Server<br/>--reasoning-parser"]
        LLAMACPP_TOOLS["llama.cpp<br/>--reasoning-format deepseek"]
        OLLAMA_TOOLS["Ollama<br/>Tool Use Support"]
    end
    
    HERMES_XML --> QWEN_AGENT
    OPENAI_TOOLS --> LANGCHAIN
    MCP_CONFIG --> LLAMAINDEX
    
    QWEN_AGENT --> TRANSFORMERS_TOOLS
    LANGCHAIN --> VLLM_TOOLS
    LLAMAINDEX --> SGLANG_TOOLS
    
    TRANSFORMERS_TOOLS --> LLAMACPP_TOOLS
    VLLM_TOOLS --> OLLAMA_TOOLS
```

**Sources:** [README.md:383-388](), [README.md:328-330](), [README.md:353-355]()

## Deployment Ecosystem

### Local Execution Options

```mermaid
graph TB
    subgraph "Direct Library Usage"
        TRANSFORMERS["transformers>=4.51.0<br/>AutoModelForCausalLM"]
        MODELSCOPE["ModelScope<br/>China Alternative"]
    end
    
    subgraph "Optimized Local Engines"
        LLAMACPP["llama.cpp>=b5401<br/>./llama-cli, ./llama-server"]
        OLLAMA["Ollama>=v0.9.0<br/>ollama serve, ollama run"]
        MLX["mlx-lm>=0.24.0<br/>Apple Silicon"]
        EXECUTORCH["ExecuTorch<br/>Mobile/Edge Devices"]
        MNN["Alibaba MNN<br/>Mobile Optimization"]
    end
    
    subgraph "Model Formats"
        GGUF["GGUF Format<br/>Quantized Models"]
        MLX_FORMAT["MLX Format<br/>Apple Silicon"]
        PYTORCH["PyTorch Format<br/>Standard Checkpoints"]
    end
    
    TRANSFORMERS --> PYTORCH
    LLAMACPP --> GGUF
    OLLAMA --> GGUF
    MLX --> MLX_FORMAT
    
    EXECUTORCH --> PYTORCH
    MNN --> PYTORCH
```

**Sources:** [README.md:215-238](), [README.md:239-274](), [README.md:287-297]()

### Production Serving Infrastructure

```mermaid
graph TB
    subgraph "High-Performance Serving"
        SGLANG["SGLang>=0.4.6.post1<br/>sglang.launch_server"]
        VLLM["vLLM>=0.9.0<br/>vllm serve"]
        TENSORRT["TensorRT-LLM>=0.20.0rc3<br/>trtllm-serve"]
    end
    
    subgraph "API Standards"
        OPENAI_API["OpenAI Compatible API<br/>/v1/chat/completions"]
        REASONING_API["Reasoning Extensions<br/>reasoning_content field"]
    end
    
    subgraph "Configuration Parameters"
        CONTEXT_LENGTH["--context-length 262144<br/>--max-model-len 262144"]
        REASONING_PARSER["--reasoning-parser deepseek-r1<br/>--reasoning-parser qwen3"]
        ENABLE_REASONING["--enable-reasoning<br/>--enable-auto-tool-choice"]
    end
    
    SGLANG --> OPENAI_API
    VLLM --> OPENAI_API
    TENSORRT --> OPENAI_API
    
    OPENAI_API --> REASONING_API
    
    CONTEXT_LENGTH --> SGLANG
    REASONING_PARSER --> VLLM
    ENABLE_REASONING --> TENSORRT
```

**Sources:** [README.md:306-364](), [README.md:312-330](), [README.md:332-355]()

## Integration and Application Framework

### Multi-Platform Deployment Architecture

```mermaid
flowchart LR
    subgraph "Cloud Deployment"
        SKYPILOT["SkyPilot<br/>Multi-cloud Orchestration"]
        DSTACK["dstack<br/>Auto-scaling"]
        ALIBABA_CLOUD["Alibaba Cloud<br/>Model Studio"]
    end
    
    subgraph "Specialized Hardware"
        GCU["GCU Support<br/>GraphCore Units"]
        ASCEND["Ascend NPUs<br/>MindIE Platform"]
        NVIDIA["NVIDIA GPUs<br/>TensorRT-LLM"]
        APPLE_SILICON["Apple Silicon<br/>MLX-LM"]
    end
    
    subgraph "Development Tools"
        BENCHMARKS["Speed Benchmarking<br/>Performance Testing"]
        EVALUATION["Evaluation Framework<br/>ARC-AGI & Others"]
        QUANTIZATION["Model Optimization<br/>GPTQ, AWQ, GGUF"]
    end
    
    SKYPILOT --> NVIDIA
    DSTACK --> ASCEND
    ALIBABA_CLOUD --> GCU
    
    APPLE_SILICON --> BENCHMARKS
    NVIDIA --> EVALUATION
    GCU --> QUANTIZATION
```

**Sources:** [README.md:299-304](), [README.md:365-368](), [README.md:83-84]()

### Training and Fine-tuning Ecosystem

The Qwen3 system integrates with multiple training frameworks for model customization and fine-tuning:

| Framework | Purpose | Key Features |
|-----------|---------|--------------|
| **Axolotl** | Fine-tuning | SFT, DPO, GRPO support |
| **LLaMA-Factory** | Training Pipeline | Comprehensive training suite |
| **Swift (MS-SWIFT)** | ModelScope Integration | China-optimized training |
| **UnSloth** | Efficient Training | Memory-optimized fine-tuning |

**Sources:** [README.md:390-393]()

## System Integration Points

The Qwen3 ecosystem provides multiple entry points for different use cases:

- **Direct Integration**: Through `transformers` library with `AutoModelForCausalLM` and `AutoTokenizer` classes
- **API Servers**: OpenAI-compatible endpoints via SGLang, vLLM, and TensorRT-LLM
- **Local Tools**: Command-line interfaces through llama.cpp and Ollama platforms  
- **Agent Frameworks**: Integration with Qwen-Agent, LangChain, and LlamaIndex for complex workflows
- **Mobile/Edge**: Deployment through ExecuTorch and MNN for resource-constrained environments

**Sources:** [README.md:87-191](), [README.md:215-297](), [README.md:306-378](), [README.md:381-393]()

---

