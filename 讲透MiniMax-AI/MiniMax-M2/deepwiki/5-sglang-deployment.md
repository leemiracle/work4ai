<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2 · page 5 SGLang Deployment · fetched 2026-12-14 -->

# SGLang Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sglang_deploy_guide.md](docs/sglang_deploy_guide.md)
- [docs/sglang_deploy_guide_cn.md](docs/sglang_deploy_guide_cn.md)

</details>



This page provides a comprehensive guide for deploying the MiniMax-M2 model using the SGLang inference engine. SGLang is a high-performance serving framework optimized for throughput, memory efficiency, and batch processing. This guide covers environment setup, configuration options for different hardware setups, and troubleshooting common deployment issues.

For vLLM-based deployment, see [vLLM Deployment](#6). For information about tool calling configuration with SGLang, see [Tool Calling System](#7). For general deployment decisions and hardware requirements, see [Getting Started](#4).

## Overview

SGLang provides day-0 support for MiniMax-M2 with built-in parsers for both the tool calling system and interleaved thinking features. The deployment process involves installing SGLang from source, launching the server with appropriate configuration parameters, and verifying the OpenAI-compatible API endpoint.

**Deployment Architecture Overview**

```mermaid
graph TB
    subgraph "Installation Layer"
        Git["git clone<br/>sgl-project/sglang<br/>v0.5.4.post1+"]
        Install["pip install -e python"]
    end
    
    subgraph "Model Layer"
        HF["HuggingFace Hub<br/>MiniMaxAI/MiniMax-M2"]
        Cache["Local Model Cache<br/>~220GB weights"]
    end
    
    subgraph "SGLang Server Process"
        Launch["python -m sglang.launch_server"]
        Config["Configuration Parameters<br/>--model-path<br/>--tp-size / --ep-size<br/>--tool-call-parser<br/>--reasoning-parser"]
        Parsers["Built-in Parsers<br/>minimax-m2<br/>minimax-append-think"]
    end
    
    subgraph "Runtime Components"
        TP["Tensor Parallelism<br/>Splits model across GPUs"]
        EP["Expert Parallelism<br/>8-GPU only"]
        Memory["Memory Management<br/>--mem-fraction-static 0.85"]
    end
    
    subgraph "API Layer"
        OpenAI["OpenAI-Compatible API<br/>/v1/chat/completions<br/>Port 8000"]
    end
    
    Git --> Install
    Install --> Launch
    Launch --> Config
    Config --> Parsers
    Config --> HF
    HF --> Cache
    Cache --> TP
    Cache --> EP
    TP --> Memory
    EP --> Memory
    Memory --> OpenAI
    Parsers --> OpenAI
    
    style Launch fill:#f0f0f0
    style Parsers fill:#f0f0f0
    style OpenAI fill:#f0f0f0
```

Sources: [docs/sglang_deploy_guide.md:1-119](), [docs/sglang_deploy_guide_cn.md:1-116]()

## Environment Setup

### System Requirements

The following table summarizes the minimum and recommended system requirements for deploying MiniMax-M2 with SGLang:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Operating System | Linux | Required for SGLang compatibility |
| Python Version | 3.9 - 3.12 | Use virtual environment recommended |
| GPU Compute Capability | ≥ 7.0 | NVIDIA GPUs only |
| Model Weights Storage | 220 GB | Downloaded from HuggingFace Hub |
| Context Memory | 240 GB per 1M tokens | Scales linearly with context length |
| Minimum Configuration | 4x 96GB GPUs | Supports up to 400K tokens |
| Extended Configuration | 8x 144GB GPUs | Supports up to 3M tokens |

Sources: [docs/sglang_deploy_guide.md:15-31](), [docs/sglang_deploy_guide_cn.md:15-31]()

### Installation Process

SGLang must be installed from source to ensure compatibility with MiniMax-M2. The installation requires cloning the specific version tag and installing the Python package in editable mode.

**Installation Steps:**

1. Clone the SGLang repository at version `v0.5.4.post1` or later:

```bash
git clone -b v0.5.4.post1 https://github.com/sgl-project/sglang.git
cd sglang
```

2. Install Python dependencies:

```bash
pip install --upgrade pip
pip install -e "python"
```

The `-e` flag installs the package in editable mode, allowing for easier debugging and customization if needed.

**Important Notes:**
- Always use a fresh virtual environment (venv, conda, or uv) to avoid dependency conflicts
- Version `v0.5.4.post1` or later is required for MiniMax-M2 support
- The installation process will compile certain components, which may take several minutes

Sources: [docs/sglang_deploy_guide.md:33-46](), [docs/sglang_deploy_guide_cn.md:33-45]()

## 4-GPU Configuration

The 4-GPU configuration is designed for deployments requiring up to 400,000 context tokens. This setup uses tensor parallelism to distribute the model across 4 GPUs, each requiring at least 96GB of VRAM.

### Hardware Specifications

| Parameter | Value |
|-----------|-------|
| GPU Count | 4 |
| VRAM per GPU | 96GB minimum |
| Total VRAM | 384GB |
| Max Context Length | ~400,000 tokens |
| Parallelism Strategy | Tensor Parallelism only |

### Launch Command

```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2 \
    --tp-size 4 \
    --tool-call-parser minimax-m2 \
    --reasoning-parser minimax-append-think \
    --host 0.0.0.0 \
    --trust-remote-code \
    --port 8000 \
    --mem-fraction-static 0.85
```

### Parameter Breakdown

- `--model-path MiniMaxAI/MiniMax-M2`: Specifies the HuggingFace model identifier. SGLang will automatically download and cache the model weights.
- `--tp-size 4`: Sets tensor parallelism size to 4, distributing the model's layers across 4 GPUs.
- `--tool-call-parser minimax-m2`: Enables the built-in parser for MiniMax-M2's XML-based tool calling format.
- `--reasoning-parser minimax-append-think`: Activates the parser that handles `The Los Angeles Dodgers won the World Series in 2020..."}
        ]
      },
      "finish_reason": "stop"
    }
  ]
}
```

**Note:** The response will include `<think>` tags as part of the model's interleaved thinking process. These tags should be preserved in subsequent conversation turns (see [Message Format Requirements](#8.2)).

Sources: [docs/sglang_deploy_guide.md:79-93](), [docs/sglang_deploy_guide_cn.md:78-92]()

## SGLang Troubleshooting

### HuggingFace Network Issues

**Problem:** Unable to download model weights from HuggingFace Hub due to network connectivity issues or geographic restrictions.

**Solution:** Configure an alternative HuggingFace endpoint before launching the server:

```bash
export HF_ENDPOINT=https://hf-mirror.com
```

This environment variable redirects all HuggingFace API calls to a mirror service. Common mirrors include:
- `https://hf-mirror.com` (General purpose)
- `https://hf-endpoints.huggingface.co` (Official alternative endpoint)

The mirror must be set before running `python -m sglang.launch_server` to take effect during model download.

Sources: [docs/sglang_deploy_guide.md:97-103](), [docs/sglang_deploy_guide_cn.md:96-102]()

### Version Compatibility: "MiniMax-M2 model is not currently supported"

**Problem:** Error message indicating MiniMax-M2 model is not recognized by the installed SGLang version.

**Root Cause:** SGLang versions prior to `v0.5.4.post1` do not include the necessary model configuration and parser implementations for MiniMax-M2.

**Solution:** Upgrade to SGLang version `v0.5.4.post1` or later:

```bash
# Remove existing installation
pip uninstall sglang -y

# Install from specific version tag
git clone -b v0.5.4.post1 https://github.com/sgl-project/sglang.git
cd sglang
pip install -e "python"
```

**Verification:** After installation, check the version:

```bash
python -c "import sglang; print(sglang.__version__)"
```

The output should show `0.5.4.post1` or higher.

Sources: [docs/sglang_deploy_guide.md:105-107](), [docs/sglang_deploy_guide_cn.md:104-106]()

### GPU Memory Errors (OOM)

**Problem:** Out-of-memory errors during model loading or inference, despite having sufficient total VRAM.

**Common Causes:**
1. **Insufficient per-GPU memory:** Each GPU must have at least 96GB (4-GPU) or 144GB (8-GPU)
2. **Context length exceeds capacity:** Requested context length exceeds available KV cache
3. **Memory fragmentation:** Previous processes left GPU memory in fragmented state

**Solutions:**

1. **Verify GPU memory availability:**
```bash
nvidia-smi
```

2. **Reduce memory fraction if loading fails:**
```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2 \
    --tp-size 4 \
    --mem-fraction-static 0.75 \
    # ... other parameters
```

3. **Clear GPU memory before deployment:**
```bash
# Reset all GPU state
sudo nvidia-smi --gpu-reset
```

4. **Reduce context length in requests:** If OOM occurs during inference, limit the `max_tokens` parameter in API requests.

### Parser Configuration Warnings

**Problem:** Server launches successfully but tool calling or thinking tags are not properly handled.

**Diagnosis:** Check server logs for parser initialization messages:
```
INFO: Tool call parser: minimax-m2
INFO: Reasoning parser: minimax-append-think
```

**Solution:** Ensure both parser parameters are specified in the launch command. Missing parsers will result in:
- Tool calls returned as raw text instead of structured format
- `<think>` tags not preserved in conversation history, degrading model performance

Correct configuration:
```bash
python -m sglang.launch_server \
    --tool-call-parser minimax-m2 \
    --reasoning-parser minimax-append-think \
    # ... other parameters
```

## Getting Support

For issues not covered in this troubleshooting guide:

- **Email support:** Contact [model@minimax.io](mailto:model@minimax.io) for technical assistance
- **GitHub issues:** Submit issues at [https://github.com/MiniMax-AI](https://github.com/MiniMax-AI)
- **Community:** Check existing issues for similar problems and solutions

When reporting issues, include:
1. SGLang version (`sglang.__version__`)
2. GPU configuration (model, VRAM, count)
3. Full launch command used
4. Complete error message and stack trace

Sources: [docs/sglang_deploy_guide.md:109-118](), [docs/sglang_deploy_guide_cn.md:108-115]()

---

