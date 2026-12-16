<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2 · page 4 Getting Started · fetched 2026-12-14 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/sglang_deploy_guide_cn.md](docs/sglang_deploy_guide_cn.md)
- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)

</details>



This page guides you through your first steps with MiniMax-M2, helping you choose the right deployment path and understand the initial setup requirements. The goal is to get you from zero to a working MiniMax-M2 deployment as quickly as possible.

This page covers the decision-making process for getting started. For detailed deployment instructions, see [SGLang Deployment](#5) or [vLLM Deployment](#6). For information about specific features like tool calling, see [Tool Calling System](#7).

---

## Deployment Decision Tree

MiniMax-M2 can be accessed through three primary paths. The following diagram maps your journey from initial discovery to a running system:

```mermaid
flowchart TD
    Start["Start: Need MiniMax-M2 Access"]
    
    NeedControl{"Need control<br/>over infrastructure?"}
    
    HostedAPI["Use Hosted API<br/>platform.minimax.io"]
    WebUI["Use Web Interface<br/>agent.minimax.io"]
    SelfHost["Self-Host Model<br/>Download from HuggingFace"]
    
    HaveGPU{"Have GPU<br/>infrastructure?"}
    
    ChooseEngine{"Choose Inference Engine"}
    
    SGLang["SGLang<br/>sglang.launch_server"]
    vLLM["vLLM<br/>vllm serve"]
    
    CheckHardware{"GPU Configuration"}
    
    FourGPU["4x 96GB GPUs<br/>400K context tokens<br/>tp-size=4 or tensor-parallel-size=4"]
    EightGPU["8x 144GB GPUs<br/>3M context tokens<br/>tp-size=8/ep-size=8 or tensor-parallel-size=8"]
    
    ConfigParsers["Configure Required Parsers<br/>--tool-call-parser minimax-m2<br/>--reasoning-parser minimax-append-think"]
    
    TestAPI["Test /v1/chat/completions endpoint"]
    
    Start --> NeedControl
    
    NeedControl -->|"No, use managed"| HostedAPI
    NeedControl -->|"Just want to try"| WebUI
    NeedControl -->|"Yes, need control"| SelfHost
    
    SelfHost --> HaveGPU
    
    HaveGPU -->|"Yes"| ChooseEngine
    HaveGPU -->|"No"| HostedAPI
    
    ChooseEngine -->|"High throughput focus"| SGLang
    ChooseEngine -->|"Efficient memory focus"| vLLM
    
    SGLang --> CheckHardware
    vLLM --> CheckHardware
    
    CheckHardware -->|"4x 96GB available"| FourGPU
    CheckHardware -->|"8x 144GB available"| EightGPU
    
    FourGPU --> ConfigParsers
    EightGPU --> ConfigParsers
    
    ConfigParsers --> TestAPI
```

**Sources:** [README.md:139-167]()

---

## Access Methods Comparison

MiniMax-M2 provides three distinct access methods, each optimized for different use cases:

| Access Method | Endpoint/Location | Setup Complexity | Control Level | Cost Model | Best For |
|--------------|-------------------|------------------|---------------|------------|----------|
| **Web Interface** | `agent.minimax.io` | None | Minimal | Free (limited time) | Quick experimentation, demo usage |
| **Hosted API** | `platform.minimax.io` | Minimal (API key) | Medium | Free (limited time), then usage-based | Production apps without infrastructure |
| **Self-Hosted** | Local deployment | High | Full | Hardware + electricity | Custom deployments, data privacy, high volume |

### Hosted API Details

The MiniMax Open Platform provides an OpenAI-compatible API endpoint that requires no infrastructure setup:

- **Endpoint:** `platform.minimax.io/docs/guides/text-generation`
- **Authentication:** API key from platform registration
- **SDK Compatibility:** Works with OpenAI Python SDK
- **Availability:** Currently free for limited time

**Sources:** [README.md:139-143]()

### Self-Hosted Deployment Details

Self-hosting downloads model weights from HuggingFace and serves them using a local inference engine:

- **Model Repository:** `MiniMaxAI/MiniMax-M2` on HuggingFace Hub
- **Model Size:** 220GB (weights) + 240GB per 1M context tokens (KV cache)
- **Supported Engines:** SGLang (`sglang.launch_server`) and vLLM (`vllm serve`)
- **License:** MIT License allows commercial use

**Sources:** [README.md:145-158](), [docs/sglang_deploy_guide_cn.md:1-32](), [docs/vllm_deploy_guide.md:1-32]()

---

## System Requirements Mapping

The following diagram maps hardware configurations to their capabilities and maps them to the actual command-line parameters used:

```mermaid
graph TB
    subgraph HardwareOptions["Hardware Configuration Options"]
        GPU4["4x 96GB GPUs<br/>Total VRAM: 384GB"]
        GPU8["8x 144GB GPUs<br/>Total VRAM: 1152GB"]
    end
    
    subgraph Capabilities["Supported Capabilities"]
        Context400K["Max Context: 400K tokens<br/>Memory: 220GB weights + 96GB KV cache"]
        Context3M["Max Context: 3M tokens<br/>Memory: 220GB weights + 720GB KV cache"]
    end
    
    subgraph SGLangParams["SGLang Parameters"]
        SG4["python -m sglang.launch_server<br/>--tp-size 4<br/>--mem-fraction-static 0.85"]
        SG8["python -m sglang.launch_server<br/>--tp-size 8<br/>--ep-size 8<br/>--mem-fraction-static 0.85"]
    end
    
    subgraph vLLMParams["vLLM Parameters"]
        VL4["vllm serve<br/>--tensor-parallel-size 4"]
        VL8["vllm serve<br/>--tensor-parallel-size 8<br/>--enable_expert_parallel"]
    end
    
    GPU4 --> Context400K
    GPU8 --> Context3M
    
    Context400K --> SG4
    Context400K --> VL4
    
    Context3M --> SG8
    Context3M --> VL8
```

**Sources:** [docs/sglang_deploy_guide_cn.md:15-32](), [docs/vllm_deploy_guide.md:16-32]()

### Minimum Hardware Requirements

All self-hosted deployments require:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Operating System** | Linux | No Windows/macOS support for deployment |
| **Python Version** | 3.9 - 3.12 | Use virtual environment (venv, conda, uv) |
| **GPU Compute Capability** | ≥ 7.0 | Check with `nvidia-smi` or GPU specifications |
| **Base VRAM** | 220GB | For model weights (MoE architecture) |
| **Context VRAM** | 240GB per 1M tokens | For KV cache storage |
| **Network** | HuggingFace access | Downloads ~220GB on first run |

**Sources:** [docs/sglang_deploy_guide_cn.md:15-32](), [docs/vllm_deploy_guide.md:16-32]()

### Configuration Examples

**4-GPU Configuration (400K Context):**
- Total VRAM: 4 × 96GB = 384GB
- Weights: 220GB
- KV Cache Available: ~160GB
- Max Context: 400K tokens (≈ 96GB KV cache)
- Parallelism: Tensor parallelism only

**8-GPU Configuration (3M Context):**
- Total VRAM: 8 × 144GB = 1,152GB
- Weights: 220GB
- KV Cache Available: ~930GB
- Max Context: 3M tokens (≈ 720GB KV cache)
- Parallelism: Tensor + Expert parallelism (MoE optimized)

**Sources:** [docs/sglang_deploy_guide_cn.md:28-31](), [docs/vllm_deploy_guide.md:28-31]()

---

## Inference Engine Selection

Both SGLang and vLLM provide day-0 support for MiniMax-M2, but they have different optimization focuses:

```mermaid
graph LR
    subgraph ModelWeights["Model: MiniMax-M2<br/>230B total / 10B active<br/>MoE Architecture"]
        HF["HuggingFace Hub<br/>MiniMaxAI/MiniMax-M2"]
    end
    
    subgraph SGLangPath["SGLang Deployment Path"]
        SGInstall["git clone sglang<br/>pip install -e python"]
        SGLaunch["sglang.launch_server<br/>module"]
        SGFeatures["High Throughput<br/>RadixAttention<br/>Batch Processing"]
    end
    
    subgraph vLLMPath["vLLM Deployment Path"]
        VLInstall["pip install vllm<br/>+ triton-kernels"]
        VLServe["vllm serve<br/>CLI command"]
        VLFeatures["Efficient Memory<br/>PagedAttention<br/>Continuous Batching"]
    end
    
    HF --> SGInstall
    HF --> VLInstall
    
    SGInstall --> SGLaunch
    VLInstall --> VLServe
    
    SGLaunch --> SGFeatures
    VLServe --> VLFeatures
```

**Sources:** [README.md:147-158]()

### SGLang Characteristics

- **Repository:** `github.com/sgl-project/sglang`
- **Installation:** Source installation from git (`pip install -e "python"`)
- **Launch Command:** `python -m sglang.launch_server`
- **Key Feature:** RadixAttention for prefix caching
- **Recommended For:** High-throughput serving, batch processing
- **Day-0 Support:** Version ≥ v0.5.4.post1

**Sources:** [README.md:151-153](), [docs/sglang_deploy_guide_cn.md:1-45]()

### vLLM Characteristics

- **Repository:** `docs.vllm.ai`
- **Installation:** PyPI package with nightly wheels
- **Launch Command:** `vllm serve`
- **Key Feature:** PagedAttention for memory efficiency
- **Recommended For:** Memory-constrained environments
- **Day-0 Support:** Nightly builds with `--prerelease=allow`

**Sources:** [README.md:155-157](), [docs/vllm_deploy_guide.md:1-42]()

---

## Critical Configuration Requirements

Regardless of which deployment path you choose, MiniMax-M2 requires specific configurations to function correctly:

### Required Parser Configuration

Both inference engines MUST be configured with two specialized parsers:

```mermaid
graph TD
    Model["MiniMax-M2 Model"]
    
    subgraph ParserConfig["Required Parser Configuration"]
        ToolParser["--tool-call-parser<br/>Value: minimax-m2 or minimax_m2"]
        ReasonParser["--reasoning-parser<br/>Value: minimax-append-think or minimax_m2_append_think"]
    end
    
    subgraph Functionality["Enabled Functionality"]
        ToolCalls["Tool Call Parsing<br/>XML format: &lt;minimax:tool_call&gt;<br/>&lt;invoke name=...&gt;"]
        ThinkTags["Thinking Tag Preservation<br/>Format: &lt;think&gt;...&lt;/think&gt;<br/>MUST preserve in history"]
    end
    
    Model --> ToolParser
    Model --> ReasonParser
    
    ToolParser --> ToolCalls
    ReasonParser --> ThinkTags
```

**SGLang Example:**
```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2 \
    --tool-call-parser minimax-m2 \
    --reasoning-parser minimax-append-think
```

**vLLM Example:**
```bash
vllm serve MiniMaxAI/MiniMax-M2 \
    --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

**Sources:** [docs/sglang_deploy_guide_cn.md:49-76](), [docs/vllm_deploy_guide.md:45-63]()

### Recommended Inference Parameters

The following parameters are recommended for optimal model performance:

| Parameter | Recommended Value | Purpose |
|-----------|------------------|---------|
| `temperature` | `1.0` | Balances creativity with coherence |
| `top_p` | `0.95` | Nucleus sampling threshold |
| `top_k` | `40` | Limits token candidates per step |

These parameters should be set in API requests to the `/v1/chat/completions` endpoint.

**Sources:** [README.md:159-161]()

### Critical: Thinking Tag Preservation

**IMPORTANT:** MiniMax-M2 is an interleaved thinking model. The model generates content wrapped in `` tags during inference. These tags MUST be preserved in message history when passed back to the model.

**Correct Usage:**
```json
{
  "messages": [
    {
      "role": "assistant",
      "content": "The answer is 42."
    },
    {
      "role": "user",
      "content": "Can you explain further?"
    }
  ]
}
```

**Impact of Removal:** Removing `` tags from history will **negatively affect model performance**. The reasoning parser (`minimax-append-think` / `minimax_m2_append_think`) ensures these tags are properly handled.

**Sources:** [README.md:162-163]()

---

## Quick Start Commands

Once you've made your deployment decisions, use these commands to get started:

### Testing the Hosted API

```bash
curl https://api.minimax.io/v1/chat/completions \
    -H "Authorization: Bearer YOUR_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{
        "model": "MiniMax-M2",
        "messages": [
            {"role": "user", "content": "Hello!"}
        ],
        "temperature": 1.0,
        "top_p": 0.95,
        "top_k": 40
    }'
```

### Testing Self-Hosted Deployment

After starting either SGLang or vLLM server (see [SGLang Deployment](#5) or [vLLM Deployment](#6)):

```bash
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
        "model": "MiniMaxAI/MiniMax-M2",
        "messages": [
            {"role": "system", "content": [{"type": "text", "text": "You are a helpful assistant."}]},
            {"role": "user", "content": [{"type": "text", "text": "Who won the world series in 2020?"}]}
        ]
    }'
```

**Sources:** [docs/sglang_deploy_guide_cn.md:78-92](), [docs/vllm_deploy_guide.md:65-79]()

---

## Next Steps

After completing initial setup:

1. **For detailed deployment:** See [SGLang Deployment](#5) or [vLLM Deployment](#6)
2. **For tool calling:** See [Tool Calling System](#7)
3. **For API details:** See [API Reference](#8)
4. **For troubleshooting:** See [SGLang Troubleshooting](#5.5) or [vLLM Troubleshooting](#6.5)

**Sources:** [README.md:1-170]()

---

