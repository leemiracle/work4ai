<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Intern-S1 · page 4 Deployment Options · fetched 2026-11-22 -->

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)

</details>



This document provides comprehensive guidance for deploying Intern-S1 and Intern-S1-mini models in production environments. It covers hardware requirements, supported inference engines, model formats, and configuration options for creating OpenAI-compatible API servers.

For information about basic model loading and inference using transformers, see [Getting Started](#3). For advanced features like tool calling and thinking mode configuration, see [Advanced Features](#5).

## Overview

The Intern-S1 model family supports deployment through multiple inference engines, each optimized for different hardware configurations and use cases. All deployment options provide OpenAI-compatible APIs for seamless integration with existing applications.

```mermaid
graph TB
    subgraph "Model Repositories"
        HF["🤗 HuggingFace<br/>internlm/Intern-S1"]
        MS["🔶 ModelScope<br/>Shanghai_AI_Laboratory/Intern-S1"]
    end
    
    subgraph "Model Formats"
        BF16["BF16 Models<br/>internlm/Intern-S1"]
        FP8["FP8 Models<br/>internlm/Intern-S1-FP8"]
        GGUF["GGUF Models<br/>internlm/Intern-S1-GGUF"]
    end
    
    subgraph "Inference Engines"
        LMD["lmdeploy<br/>serve api_server"]
        VLLM["vllm<br/>serve"]
        SGL["sglang<br/>launch_server"]
        OLL["ollama<br/>run"]
    end
    
    subgraph "API Layer"
        API["OpenAI Compatible API<br/>/v1/chat/completions"]
    end
    
    HF --> BF16
    HF --> FP8
    HF --> GGUF
    MS --> BF16
    MS --> FP8
    MS --> GGUF
    
    BF16 --> LMD
    FP8 --> LMD
    BF16 --> VLLM
    FP8 --> VLLM
    BF16 --> SGL
    FP8 --> SGL
    GGUF --> OLL
    
    LMD --> API
    VLLM --> API
    SGL --> API
    OLL --> API
```

**Deployment Architecture Overview**

Sources: [README.md:243-288](), [README_zh-CN.md:242-287]()

## Hardware Requirements

The minimum hardware requirements vary significantly based on the model variant and precision format chosen for deployment.

| Model | A100 (GPUs) | H800 (GPUs) | H100 (GPUs) | H200 (GPUs) |
|-------|-------------|-------------|-------------|-------------|
| `internlm/Intern-S1` | 8 | 8 | 8 | 4 |
| `internlm/Intern-S1-FP8` | - | 4 | 4 | 2 |
| `internlm/Intern-S1-mini` | 1 | 1 | 1 | 1 |
| `internlm/Intern-S1-mini-FP8` | - | 1 | 1 | 1 |

**Key Hardware Considerations:**

- **Full Precision Models**: Require more GPU memory but offer maximum compatibility
- **FP8 Models**: Provide significant memory savings with minimal quality loss on supported hardware
- **Mini Variants**: Designed for single-GPU deployment while maintaining strong performance

Sources: [README.md:245-252](), [README_zh-CN.md:244-251]()

## Model Formats and Repositories

Intern-S1 models are available in multiple formats across different repositories to accommodate various deployment scenarios.

```mermaid
graph LR
    subgraph "Intern-S1 Full Model"
        S1_BF16["internlm/Intern-S1<br/>BF16 Format"]
        S1_FP8["internlm/Intern-S1-FP8<br/>FP8 Format"]
        S1_GGUF["internlm/Intern-S1-GGUF<br/>GGUF Format"]
    end
    
    subgraph "Intern-S1-mini Model"
        MINI_BF16["internlm/Intern-S1-mini<br/>BF16 Format"]
        MINI_FP8["internlm/Intern-S1-mini-FP8<br/>FP8 Format"]
        MINI_GGUF["internlm/Intern-S1-mini-GGUF<br/>GGUF Format"]
    end
    
    subgraph "Repository Mirrors"
        HF_REPO["HuggingFace Hub<br/>internlm/*"]
        MS_REPO["ModelScope<br/>Shanghai_AI_Laboratory/*"]
    end
    
    S1_BF16 --> HF_REPO
    S1_FP8 --> HF_REPO
    S1_GGUF --> HF_REPO
    MINI_BF16 --> HF_REPO
    MINI_FP8 --> HF_REPO
    MINI_GGUF --> HF_REPO
    
    S1_BF16 --> MS_REPO
    S1_FP8 --> MS_REPO
    S1_GGUF --> MS_REPO
    MINI_BF16 --> MS_REPO
    MINI_FP8 --> MS_REPO
```

**Model Format Selection Guide**

Sources: [README.md:37-49](), [README_zh-CN.md:37-49]()

## Inference Engine Deployment

### LMDeploy

LMDeploy provides optimized inference with built-in support for Intern-S1 specific features including reasoning parsing and tool calling.

```bash
lmdeploy serve api_server internlm/Intern-S1 --reasoning-parser intern-s1 --tool-call-parser intern-s1 --tp 8
```

**Key LMDeploy Parameters:**
- `--reasoning-parser intern-s1`: Enables specialized reasoning parsing for Intern-S1
- `--tool-call-parser intern-s1`: Configures tool calling functionality
- `--tp 8`: Sets tensor parallelism for multi-GPU deployment

```mermaid
graph TB
    subgraph "LMDeploy Deployment Flow"
        CMD["lmdeploy serve api_server"]
        MODEL["internlm/Intern-S1"]
        PARAMS["--reasoning-parser intern-s1<br/>--tool-call-parser intern-s1<br/>--tp 8"]
        SERVER["API Server<br/>http://0.0.0.0:23333"]
    end
    
    subgraph "Client Integration"
        OPENAI["OpenAI Client<br/>base_url=http://0.0.0.0:23333/v1"]
        FEATURES["enable_thinking<br/>tool_calls<br/>chat.completions.create"]
    end
    
    CMD --> MODEL
    CMD --> PARAMS
    MODEL --> SERVER
    PARAMS --> SERVER
    SERVER --> OPENAI
    OPENAI --> FEATURES
```

**LMDeploy Integration Architecture**

Sources: [README.md:256-260](), [README_zh-CN.md:255-259]()

### VLLM

VLLM offers high-throughput inference with efficient memory management and tensor parallelism support.

```bash
vllm serve internlm/Intern-S1 --tensor-parallel-size 8 --trust-remote-code
```

**Key VLLM Parameters:**
- `--tensor-parallel-size 8`: Distributes model across 8 GPUs
- `--trust-remote-code`: Enables custom model code execution

For thinking mode control with VLLM, use the `chat_template_kwargs` configuration:

```python
extra_body={
    "chat_template_kwargs": {"enable_thinking": False}
}
```

Sources: [README.md:262-266](), [README_zh-CN.md:261-265](), [README.md:505-511](), [README_zh-CN.md:504-510]()

### SGLang

SGLang provides flexible inference with advanced grammar and generation control capabilities.

```bash
python3 -m sglang.launch_server \
    --model-path internlm/Intern-S1 \
    --trust-remote-code \
    --tp 8 \
    --grammar-backend none
```

**Key SGLang Parameters:**
- `--model-path`: Specifies the model repository path
- `--tp 8`: Configures tensor parallelism
- `--grammar-backend none`: Disables grammar constraints for general use

Sources: [README.md:268-276](), [README_zh-CN.md:267-275]()

### Ollama

Ollama specializes in local deployment with simplified model management and GGUF format support.

```bash
# Install ollama
curl -fsSL https://ollama.com/install.sh | sh

# Fetch model
ollama pull internlm/interns1

# Run model
ollama run internlm/interns1

# API endpoint: http://localhost:11434/v1
```

**Ollama Deployment Workflow:**

```mermaid
sequenceDiagram
    participant User
    participant Ollama as "Ollama CLI"
    participant Registry as "Model Registry"
    participant Server as "Local Server"
    participant Client as "OpenAI Client"
    
    User->>Ollama: "ollama pull internlm/interns1"
    Ollama->>Registry: Download GGUF model
    Registry-->>Ollama: Model files
    
    User->>Ollama: "ollama run internlm/interns1"
    Ollama->>Server: Start local server
    Server-->>Ollama: "http://localhost:11434"
    
    User->>Client: Configure base_url
    Client->>Server: "/v1/chat/completions"
    Server-->>Client: Model response
```

**Ollama Local Deployment Sequence**

Sources: [README.md:278-288](), [README_zh-CN.md:277-287]()

## OpenAI API Compatibility

All inference engines provide OpenAI-compatible APIs, enabling seamless integration with existing applications using the OpenAI Python client.

```python
from openai import OpenAI

client = OpenAI(
    api_key="EMPTY",
    base_url="http://0.0.0.0:23333/v1"  # LMDeploy endpoint
)

response = client.chat.completions.create(
    model=model_name,
    messages=messages,
    max_tokens=32768,
    temperature=0.7,
    top_p=0.8,
    extra_body={
        "enable_thinking": False,
        "spaces_between_special_tokens": False
    }
)
```

### Engine-Specific Configuration

**LMDeploy Configuration:**
- Direct support for `enable_thinking` parameter
- Built-in reasoning and tool call parsers
- Native support for Intern-S1 specific features

**VLLM/SGLang Configuration:**
- Use `chat_template_kwargs` for thinking mode control
- Requires `trust_remote_code=True` for custom model implementations

```mermaid
graph TB
    subgraph "API Compatibility Layer"
        CLIENT["OpenAI Python Client"]
        ENDPOINT["/v1/chat/completions"]
    end
    
    subgraph "Engine-Specific Adaptations"
        LMD_CONFIG["LMDeploy<br/>enable_thinking: bool<br/>reasoning-parser: intern-s1"]
        VLLM_CONFIG["VLLM/SGLang<br/>chat_template_kwargs<br/>enable_thinking: bool"]
        OLLAMA_CONFIG["Ollama<br/>Standard OpenAI params<br/>localhost:11434"]
    end
    
    subgraph "Model Features"
        THINKING["Thinking Mode Control"]
        TOOLS["Tool Calling"]
        MULTIMODAL["Multimodal Input"]
    end
    
    CLIENT --> ENDPOINT
    ENDPOINT --> LMD_CONFIG
    ENDPOINT --> VLLM_CONFIG
    ENDPOINT --> OLLAMA_CONFIG
    
    LMD_CONFIG --> THINKING
    LMD_CONFIG --> TOOLS
    VLLM_CONFIG --> THINKING
    OLLAMA_CONFIG --> MULTIMODAL
```

**Cross-Engine API Compatibility**

Sources: [README.md:412-503](), [README_zh-CN.md:411-502](), [README.md:466-511](), [README_zh-CN.md:465-510]()

## Performance Optimization

### Recommended Sampling Parameters

For optimal generation quality, use the following hyperparameters:

**Intern-S1:**
```python
top_p = 1.0
top_k = 50
min_p = 0.0
temperature = 0.7
```

**Intern-S1-mini:**
```python
top_p = 1.0
top_k = 50
min_p = 0.0
temperature = 0.8
```

### Memory and Throughput Considerations

- **FP8 Models**: Reduce memory usage by ~50% with minimal quality degradation
- **Tensor Parallelism**: Scale across multiple GPUs using `--tp` or `--tensor-parallel-size`
- **Batch Processing**: Configure batch sizes based on available GPU memory
- **Context Length**: Maximum supported context is 32,768 tokens

Sources: [README.md:123-143](), [README_zh-CN.md:122-142]()

## Troubleshooting Common Issues

### Version Compatibility
- **LMDeploy**: Requires version ≥0.9.2
- **VLLM**: Requires version ≥0.10.1
- **Transformers**: Requires version ≥4.53.0

### GPU Memory Requirements
- Monitor GPU memory usage during initialization
- Use FP8 models for memory-constrained environments
- Consider model sharding for very large deployments

### Network Configuration
- Ensure proper firewall rules for API endpoints
- Configure load balancing for production deployments
- Set appropriate timeout values for large context processing

Sources: [README.md:256](), [README.md:262](), [README.md:149](), [README_zh-CN.md:255](), [README_zh-CN.md:261](), [README_zh-CN.md:148]()

---

