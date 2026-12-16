<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2.5 · page 6 Local Deployment · fetched 2026-12-14 -->

# Local Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/sglang_deploy_guide.md](docs/sglang_deploy_guide.md)
- [docs/transformers_deploy_guide.md](docs/transformers_deploy_guide.md)
- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)

</details>



This document provides an overview of locally deploying MiniMax-M2.5 models on your own GPU infrastructure. It covers deployment options, hardware requirements, inference engine selection, and the general deployment workflow.

For cloud-based access, see [API Platform](#5). For the web-based Agent interface, see [MiniMax Agent Platform](#4). For specific deployment engine setup, see child pages: [SGLang Deployment](#6.2), [vLLM Deployment](#6.3), or [Transformers Deployment](#6.4).

## Purpose and Scope

Local deployment enables self-hosting of MiniMax-M2.5 models on dedicated GPU clusters. This approach provides:

- **Full control** over inference infrastructure and data privacy
- **No per-token costs** after initial hardware investment
- **Customizable serving configuration** (memory allocation, parallelism strategies)
- **Tool calling support** with built-in parsers (SGLang, vLLM) or manual parsing (Transformers)

This page introduces the deployment workflow, hardware considerations, and inference engine options. Detailed setup instructions for each engine are in dedicated child pages.

## When to Choose Local Deployment

Local deployment is appropriate when:

- **Data privacy** requirements prevent cloud API usage
- **High throughput** needs justify GPU cluster investment
- **Custom infrastructure** integration is required (internal networks, specialized hardware)
- **Predictable costs** are preferred over pay-per-token pricing
- **Multiple long-running agents** will operate continuously

Cloud API deployment via [API Platform](#5) is simpler for:
- Initial evaluation and prototyping
- Variable workload patterns
- No infrastructure management capacity

The breakeven point depends on usage patterns. At 100 tokens/second continuous operation, cloud costs approximately $1/hour for M2.5-Lightning [README.md:131-133]().

Sources: [README.md:187-208]()

## Deployment Architecture Overview

```mermaid
graph TB
    subgraph "Model Distribution"
        HF["HuggingFace Hub<br/>MiniMaxAI/MiniMax-M2.5"]
        MS["ModelScope<br/>(CN Mirror)"]
    end
    
    subgraph "Local Infrastructure"
        GPU4["4x GPU Cluster<br/>96GB VRAM each<br/>384GB total"]
        GPU8["8x GPU Cluster<br/>144GB VRAM each<br/>1152GB total"]
    end
    
    subgraph "Inference Engines"
        SGLang["SGLang<br/>python -m sglang.launch_server"]
        vLLM["vLLM<br/>vllm serve"]
        Trans["Transformers<br/>AutoModelForCausalLM"]
        KTrans["KTransformers"]
    end
    
    subgraph "Parser Support"
        AutoParser["Automatic Parsing<br/>--tool-call-parser minimax-m2<br/>--reasoning-parser minimax-append-think"]
        ManualParser["Manual Parsing<br/>parse_tool_calls()<br/>convert_param_value()"]
    end
    
    subgraph "API Interface"
        OpenAI["OpenAI-Compatible API<br/>/v1/chat/completions"]
        Direct["Direct Python API<br/>model.generate()"]
    end
    
    HF --> GPU4
    HF --> GPU8
    MS --> GPU4
    MS --> GPU8
    
    GPU4 --> SGLang
    GPU4 --> vLLM
    GPU4 --> Trans
    GPU8 --> SGLang
    GPU8 --> vLLM
    GPU8 --> Trans
    GPU4 --> KTrans
    GPU8 --> KTrans
    
    SGLang --> AutoParser
    vLLM --> AutoParser
    Trans --> ManualParser
    KTrans --> ManualParser
    
    SGLang --> OpenAI
    vLLM --> OpenAI
    Trans --> Direct
    
    AutoParser -.->|enables| OpenAI
    ManualParser -.->|requires custom code| Direct
```

**Deployment Architecture**: Models are downloaded from HuggingFace Hub (or ModelScope mirror for CN users) to local GPU infrastructure. Four inference engines are supported, each with different parallelism strategies and API interfaces. SGLang and vLLM provide automatic tool call parsing with OpenAI-compatible APIs, while Transformers requires manual parsing with direct Python API access.

Sources: [README.md:187-208](), [docs/sglang_deploy_guide.md:1-112](), [docs/vllm_deploy_guide.md:1-118](), [docs/transformers_deploy_guide.md:1-93]()

## Model Artifacts and Requirements

### Model Files

The M2.5 model consists of:

| Component | Size | Description |
|-----------|------|-------------|
| Model weights | 220 GB | Stored as safetensors files on HuggingFace Hub |
| KV Cache | 240 GB per 1M tokens | Dynamic memory allocation during inference |
| Configuration | < 1 MB | `generation_config.json`, tokenizer files |

The model is distributed via:
- **HuggingFace Hub**: `MiniMaxAI/MiniMax-M2.5` [README.md:189]()
- **ModelScope**: `MiniMax/MiniMax-M2.5` (CN mirror) [README.md:41-42]()

All deployment guides reference the same model artifacts. Only the `model-path` or `MODEL_PATH` parameter changes between engines.

Sources: [README.md:189](), [docs/sglang_deploy_guide.md:11-13](), [docs/vllm_deploy_guide.md:11-13](), [docs/transformers_deploy_guide.md:9-11]()

### Hardware Requirements

| Configuration | Total VRAM | KV Cache Capacity | Max Sequence Length |
|---------------|------------|-------------------|---------------------|
| 4x 96GB GPU | 384 GB | 400K tokens aggregate | 196K per sequence |
| 8x 144GB GPU | 1152 GB | 3M tokens aggregate | 196K per sequence |

**GPU Requirements**:
- Compute capability: 7.0 or higher [docs/sglang_deploy_guide.md:25]()
- 220 GB for weights + additional memory for KV Cache [docs/sglang_deploy_guide.md:27]()
- 240 GB per 1M context tokens [docs/sglang_deploy_guide.md:27]()

**Important**: The 196K token limit applies to individual sequences. The aggregate KV Cache capacity determines how many concurrent sequences can be served [docs/sglang_deploy_guide.md:35]().

For detailed memory calculations and optimization strategies, see [Hardware Requirements and Configuration](#6.5).

Sources: [docs/sglang_deploy_guide.md:23-35](), [docs/vllm_deploy_guide.md:23-35]()

## Inference Engine Comparison

```mermaid
graph LR
    subgraph "Engine Selection Decision Tree"
        Start["Local Deployment Need"]
        
        Start --> Q1{"Need OpenAI API<br/>compatibility?"}
        
        Q1 -->|Yes| Q2{"Automatic tool<br/>parsing required?"}
        Q1 -->|No| TransChoice["Transformers<br/>Direct Python API"]
        
        Q2 -->|Yes| EngineChoice{"Preference?"}
        Q2 -->|No, manual parsing OK| TransChoice
        
        EngineChoice -->|High performance| SGLangChoice["SGLang<br/>Recommended"]
        EngineChoice -->|High throughput| vLLMChoice["vLLM<br/>Recommended"]
        EngineChoice -->|Alternative| KTransChoice["KTransformers"]
    end
    
    subgraph "Configuration Details"
        SGLangChoice --> SGLangConfig["--tp-size 4/8<br/>--ep-size 8 (8 GPU)<br/>--tool-call-parser minimax-m2"]
        vLLMChoice --> vLLMConfig["--tensor-parallel-size 4/8<br/>--enable_expert_parallel (8 GPU)<br/>--tool-call-parser minimax_m2"]
        TransChoice --> TransConfig["AutoModelForCausalLM<br/>device_map=auto<br/>manual parse_tool_calls()"]
    end
```

**Engine Selection Decision Tree**: Choose based on API requirements and tool calling needs. SGLang and vLLM both offer automatic tool parsing with OpenAI-compatible APIs, while Transformers requires manual parsing but provides direct Python control.

### Feature Matrix

| Feature | SGLang | vLLM | Transformers | KTransformers |
|---------|--------|------|--------------|---------------|
| Automatic tool parsing | ✓ `minimax-m2` | ✓ `minimax_m2` | ✗ Manual required | ✗ Manual required |
| Reasoning parser | ✓ `minimax-append-think` | ✓ `minimax_m2_append_think` | ✗ Manual required | ✗ Manual required |
| OpenAI API compatibility | ✓ `/v1/chat/completions` | ✓ `/v1/chat/completions` | ✗ Python only | ✗ Python only |
| Tensor parallelism | ✓ `--tp-size` | ✓ `--tensor-parallel-size` | ✓ `device_map="auto"` | ✓ Custom |
| Expert parallelism | ✓ `--ep-size` | ✓ `--enable_expert_parallel` | ✗ | ✗ |
| Recommended for | High performance | High throughput | Direct control | Alternative |

**SGLang** and **vLLM** are marked as "recommended" in [README.md:195-199]() because they include built-in parser support for `minimax-m2` tool calling format and `minimax-append-think` reasoning format.

For detailed engine comparison and selection guidance, see [Choosing a Deployment Method](#6.1).

Sources: [README.md:191-208](), [docs/sglang_deploy_guide.md:54-78](), [docs/vllm_deploy_guide.md:52-69](), [docs/transformers_deploy_guide.md:41-67]()

## Parallelism Strategies

### 4-GPU Configuration

```mermaid
graph TB
    subgraph "Tensor Parallelism Only"
        Model["MiniMax-M2.5<br/>220GB weights"]
        
        Model --> GPU1["GPU 0<br/>55GB weight shard"]
        Model --> GPU2["GPU 1<br/>55GB weight shard"]
        Model --> GPU3["GPU 2<br/>55GB weight shard"]
        Model --> GPU4["GPU 3<br/>55GB weight shard"]
        
        GPU1 --> Combine["Tensor dimension<br/>sharding only"]
        GPU2 --> Combine
        GPU3 --> Combine
        GPU4 --> Combine
    end
    
    subgraph "Configuration Flags"
        SGLang4["SGLang: --tp-size 4"]
        vLLM4["vLLM: --tensor-parallel-size 4"]
    end
    
    Combine -.-> SGLang4
    Combine -.-> vLLM4
```

**4-GPU Parallelism**: Uses tensor parallelism only (`--tp-size 4` or `--tensor-parallel-size 4`). Each GPU holds a 55GB shard of model weights. No expert parallelism is enabled in this configuration.

### 8-GPU Configuration

```mermaid
graph TB
    subgraph "Tensor + Expert Parallelism"
        Model["MiniMax-M2.5<br/>220GB weights<br/>MoE experts"]
        
        Model --> TP1["Tensor Parallel Group 1<br/>4 GPUs"]
        Model --> TP2["Tensor Parallel Group 2<br/>4 GPUs"]
        
        TP1 --> GPU1["GPU 0-3<br/>Weight shards"]
        TP2 --> GPU2["GPU 4-7<br/>Weight shards"]
        
        GPU1 --> EP["Expert Parallel<br/>Different experts on each group"]
        GPU2 --> EP
    end
    
    subgraph "Configuration Flags"
        SGLang8["SGLang: --tp-size 8 --ep-size 8"]
        vLLM8["vLLM: --tensor-parallel-size 8 --enable_expert_parallel"]
    end
    
    EP -.-> SGLang8
    EP -.-> vLLM8
```

**8-GPU Parallelism**: Combines tensor parallelism (`--tp-size 8`) with expert parallelism (`--ep-size 8` or `--enable_expert_parallel`). This configuration distributes MoE experts across GPU groups for higher throughput.

Sources: [docs/sglang_deploy_guide.md:50-78](), [docs/vllm_deploy_guide.md:51-69]()

## Deployment Workflow

### Step 1: Environment Setup

All engines require Python 3.9-3.12 and a virtual environment:

```bash
# Using uv (recommended)
uv venv
source .venv/bin/activate

# Install chosen engine
uv pip install sglang  # or vllm, or transformers==4.57.1
```

### Step 2: Model Download

Models are automatically downloaded from HuggingFace Hub on first run. To use a mirror:

```bash
# For CN users
export HF_ENDPOINT=https://hf-mirror.com
```

The `trust_remote_code=True` flag is required for all engines [docs/transformers_deploy_guide.md:50]() because M2.5 uses custom modeling code.

### Step 3: Server Launch

**SGLang** (recommended for high performance):
```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2.5 \
    --tp-size 4 \
    --tool-call-parser minimax-m2 \
    --reasoning-parser minimax-append-think \
    --trust-remote-code \
    --port 8000
```

**vLLM** (recommended for high throughput):
```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2.5 \
    --tensor-parallel-size 4 \
    --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think \
    --trust-remote-code
```

For complete setup instructions including 8-GPU configurations, see:
- [SGLang Deployment](#6.2)
- [vLLM Deployment](#6.3)
- [Transformers Deployment](#6.4)

Sources: [docs/sglang_deploy_guide.md:38-78](), [docs/vllm_deploy_guide.md:38-69](), [docs/transformers_deploy_guide.md:30-67]()

## Parser Configuration

### Tool Call Parser

The `minimax-m2` (SGLang) or `minimax_m2` (vLLM) parser enables automatic tool call extraction:

- Input: Tool definitions in JSON Schema format
- Model output: `<minimax:tool_call>` XML tags
- Parser output: Structured `tool_calls` array in OpenAI format

Without this parser, tool calls must be manually parsed from raw model output. See [Manual Tool Call Parsing](#7.3) for implementation details.

### Reasoning Parser

The `minimax-append-think` (SGLang) or `minimax_m2_append_think` (vLLM) parser handles reasoning tokens:

- Model output: `<minimax:think>` XML tags with reasoning content
- Parser behavior: Separates reasoning from final response
- API response: Reasoning not included in message content

These parsers are specified at server startup and apply to all requests:

```bash
# SGLang
--tool-call-parser minimax-m2 \
--reasoning-parser minimax-append-think

# vLLM
--tool-call-parser minimax_m2 \
--reasoning-parser minimax_m2_append_think
```

For comprehensive tool calling workflows, see [Tool Calling](#7).

Sources: [docs/sglang_deploy_guide.md:57-58](), [docs/sglang_deploy_guide.md:75-76](), [docs/vllm_deploy_guide.md:57-58](), [docs/vllm_deploy_guide.md:67-68]()

## Testing Deployment

After server startup, test the OpenAI-compatible endpoint:

```bash
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
        "model": "MiniMaxAI/MiniMax-M2.5",
        "messages": [
            {"role": "system", "content": [{"type": "text", "text": "You are a helpful assistant."}]},
            {"role": "user", "content": [{"type": "text", "text": "Who won the world series in 2020?"}]}
        ]
    }'
```

The response format matches OpenAI's chat completion API. For SGLang and vLLM, the OpenAI Python SDK can be used directly:

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="not-used"
)

response = client.chat.completions.create(
    model="MiniMaxAI/MiniMax-M2.5",
    messages=[
        {"role": "user", "content": "What is 2+2?"}
    ]
)
```

For Transformers deployment, use the Python API directly as shown in [docs/transformers_deploy_guide.md:41-67]().

Sources: [docs/sglang_deploy_guide.md:80-94](), [docs/vllm_deploy_guide.md:71-85]()

## Recommended Inference Parameters

For optimal performance, use these generation parameters [README.md:211-212]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `temperature` | 1.0 | Balances creativity and consistency |
| `top_p` | 0.95 | Nucleus sampling threshold |
| `top_k` | 40 | Token sampling limit |

Default system prompt [README.md:213-215]():
```
You are a helpful assistant. Your name is MiniMax-M2.5 and is built by MiniMax.
```

These parameters are configured differently per engine:
- **SGLang/vLLM**: Pass in API request body
- **Transformers**: Set in `GenerationConfig` object or `model.generation_config`

Sources: [README.md:210-216]()

## Common Deployment Issues

### Network and Access Issues

**Problem**: Cannot download model from HuggingFace  
**Solution**: Use HuggingFace mirror [docs/transformers_deploy_guide.md:76]()
```bash
export HF_ENDPOINT=https://hf-mirror.com
```

### Model Loading Issues

**Problem**: "MiniMax-M2 model is not currently supported"  
**Solution**: 
- **SGLang**: Upgrade to v0.5.4.post1 or later [docs/sglang_deploy_guide.md:100]()
- **vLLM**: Upgrade to latest stable version [docs/vllm_deploy_guide.md:91]()
- **Transformers**: Ensure `trust_remote_code=True` [docs/transformers_deploy_guide.md:81]()

### Runtime Issues

**Problem**: `torch.AcceleratorError: CUDA error: an illegal memory access`  
**Solution**: Add CUDA graph configuration to vLLM [docs/vllm_deploy_guide.md:94-103]()
```bash
--compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"
```

**Problem**: Output is garbled  
**Solution**: Upgrade vLLM to nightly version after commit `cf3eacfe58fa9e745c2854782ada884a9f992cf7` [docs/vllm_deploy_guide.md:107]()

For comprehensive troubleshooting across all engines, see [Deployment Troubleshooting](#6.6).

Sources: [docs/sglang_deploy_guide.md:96-111](), [docs/vllm_deploy_guide.md:87-118](), [docs/transformers_deploy_guide.md:69-91]()

## Applicable Models

The deployment instructions in this section and child pages apply to all M2-series models:

- `MiniMaxAI/MiniMax-M2.5` (current release)
- `MiniMaxAI/MiniMax-M2.1` (previous version)
- `MiniMaxAI/MiniMax-M2` (original version)

Only the `model-path` or `MODEL_PATH` parameter needs to change. All other configuration remains identical.

Sources: [docs/sglang_deploy_guide.md:8-15](), [docs/vllm_deploy_guide.md:8-15](), [docs/transformers_deploy_guide.md:6-13]()

## Support

For deployment assistance:
- Email: [model@minimax.io](mailto:model@minimax.io)
- GitHub Issues: [MiniMax-AI repositories](https://github.com/MiniMax-AI)

Sources: [docs/sglang_deploy_guide.md:104-111](), [README.md:221-223]()

---

