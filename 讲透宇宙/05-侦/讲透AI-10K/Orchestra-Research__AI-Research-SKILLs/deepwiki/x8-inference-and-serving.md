<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Inference and Serving · fetched 2026-11-19 -->

# Inference and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-fine-tuning/peft/SKILL.md](03-fine-tuning/peft/SKILL.md)
- [03-fine-tuning/peft/references/advanced-usage.md](03-fine-tuning/peft/references/advanced-usage.md)
- [03-fine-tuning/peft/references/troubleshooting.md](03-fine-tuning/peft/references/troubleshooting.md)
- [10-optimization/awq/SKILL.md](10-optimization/awq/SKILL.md)
- [10-optimization/awq/references/advanced-usage.md](10-optimization/awq/references/advanced-usage.md)
- [10-optimization/awq/references/troubleshooting.md](10-optimization/awq/references/troubleshooting.md)
- [10-optimization/bitsandbytes/SKILL.md](10-optimization/bitsandbytes/SKILL.md)
- [10-optimization/flash-attention/SKILL.md](10-optimization/flash-attention/SKILL.md)
- [10-optimization/flash-attention/references/benchmarks.md](10-optimization/flash-attention/references/benchmarks.md)
- [10-optimization/flash-attention/references/transformers-integration.md](10-optimization/flash-attention/references/transformers-integration.md)
- [10-optimization/gguf/SKILL.md](10-optimization/gguf/SKILL.md)
- [10-optimization/gguf/references/advanced-usage.md](10-optimization/gguf/references/advanced-usage.md)
- [10-optimization/gguf/references/troubleshooting.md](10-optimization/gguf/references/troubleshooting.md)
- [10-optimization/gptq/SKILL.md](10-optimization/gptq/SKILL.md)
- [10-optimization/hqq/SKILL.md](10-optimization/hqq/SKILL.md)
- [10-optimization/hqq/references/advanced-usage.md](10-optimization/hqq/references/advanced-usage.md)
- [10-optimization/hqq/references/troubleshooting.md](10-optimization/hqq/references/troubleshooting.md)
- [11-evaluation/lm-evaluation-harness/SKILL.md](11-evaluation/lm-evaluation-harness/SKILL.md)
- [12-inference-serving/llama-cpp/SKILL.md](12-inference-serving/llama-cpp/SKILL.md)
- [12-inference-serving/sglang/SKILL.md](12-inference-serving/sglang/SKILL.md)
- [12-inference-serving/tensorrt-llm/SKILL.md](12-inference-serving/tensorrt-llm/SKILL.md)
- [12-inference-serving/vllm/SKILL.md](12-inference-serving/vllm/SKILL.md)
- [12-inference-serving/vllm/references/optimization.md](12-inference-serving/vllm/references/optimization.md)
- [12-inference-serving/vllm/references/quantization.md](12-inference-serving/vllm/references/quantization.md)
- [12-inference-serving/vllm/references/server-deployment.md](12-inference-serving/vllm/references/server-deployment.md)
- [12-inference-serving/vllm/references/troubleshooting.md](12-inference-serving/vllm/references/troubleshooting.md)
- [14-agents/autogpt/SKILL.md](14-agents/autogpt/SKILL.md)
- [14-agents/autogpt/references/advanced-usage.md](14-agents/autogpt/references/advanced-usage.md)
- [14-agents/autogpt/references/troubleshooting.md](14-agents/autogpt/references/troubleshooting.md)
- [14-agents/crewai/SKILL.md](14-agents/crewai/SKILL.md)
- [14-agents/crewai/references/flows.md](14-agents/crewai/references/flows.md)
- [14-agents/crewai/references/tools.md](14-agents/crewai/references/tools.md)
- [14-agents/crewai/references/troubleshooting.md](14-agents/crewai/references/troubleshooting.md)
- [15-rag/qdrant/SKILL.md](15-rag/qdrant/SKILL.md)
- [17-observability/phoenix/SKILL.md](17-observability/phoenix/SKILL.md)
- [17-observability/phoenix/references/advanced-usage.md](17-observability/phoenix/references/advanced-usage.md)
- [anthropic_official_docs/best_practices.md](anthropic_official_docs/best_practices.md)
- [anthropic_official_docs/skills_overview.md](anthropic_official_docs/skills_overview.md)

</details>



This page documents the inference and serving skills available in the AI Research Skills repository, specifically those in the `10-inference-serving/` category. These skills provide expert guidance for deploying and running large language models in production environments with optimal performance and efficiency.

**Scope:** This page covers the repository's inference engine skills (vLLM, TensorRT-LLM, SGLang, llama.cpp), their organizational structure, selection criteria, and integration patterns. For distributed training of models before inference, see [Distributed Training](#5.3.5). For evaluation of model outputs, see [Evaluation and Benchmarking](#5.3.4). For fine-tuning models, see [Post-Training and Alignment](#5.3.1).

---

## Overview

The `10-inference-serving/` category contains skills for four major inference engines, each optimized for different deployment scenarios. These skills follow the repository's standard structure with a concise SKILL.md file (200-500 lines) serving as a navigation hub, plus comprehensive reference documentation in the `references/` subdirectory.

### Inference Skills Architecture

```mermaid
graph TB
    subgraph "Repository: 10-inference-serving/"
        vLLM["vllm/<br/>SKILL.md + references/"]
        TRT["tensorrt-llm/<br/>SKILL.md + references/"]
        SGLang["sglang/<br/>SKILL.md + references/"]
        Llama["llama.cpp/<br/>SKILL.md + references/"]
    end
    
    subgraph "Skill Structure Pattern"
        SkillMD["SKILL.md<br/>200-500 lines<br/>YAML frontmatter"]
        Refs["references/<br/>300KB+ docs<br/>One level deep"]
        Scripts["scripts/<br/>(optional)"]
        Assets["assets/<br/>(optional)"]
        
        SkillMD --> Refs
        SkillMD --> Scripts
        SkillMD --> Assets
    end
    
    subgraph "Distribution Channels"
        Claude["Claude Code Plugin<br/>marketplace.json"]
        NPM["npm CLI<br/>~/.orchestra-skills/"]
        Direct["Direct Download<br/>Git clone"]
    end
    
    subgraph "Usage in AI Agents"
        Agent["AI Coding Agent<br/>(Claude/Cursor/Gemini)"]
        Context["Skill loaded in context"]
        Query["User: 'Deploy vLLM'"]
        Response["Agent uses skill knowledge"]
    end
    
    vLLM -.example.-> SkillMD
    
    vLLM --> Claude
    TRT --> NPM
    SGLang --> Direct
    Llama --> Claude
    
    Claude --> Agent
    NPM --> Agent
    Direct --> Agent
    
    Agent --> Context
    Context --> Query
    Query --> Response
```

**Sources:** [anthropic_official_docs/skills_overview.md](), [anthropic_official_docs/best_practices.md]()

---

## Skill Organization

Each inference skill in `10-inference-serving/` follows the repository's progressive disclosure pattern:

### Directory Structure

```
10-inference-serving/
├── vllm/
│   ├── SKILL.md                    # 200-500 line overview
│   ├── references/
│   │   ├── quickstart.md           # Getting started guide
│   │   ├── api_reference.md        # API documentation
│   │   ├── performance_tuning.md   # Optimization tips
│   │   ├── distributed_serving.md  # Multi-GPU/node setup
│   │   └── troubleshooting.md      # Common issues
│   ├── scripts/
│   │   └── benchmark.py            # Performance testing
│   └── assets/
│       └── config_template.yaml    # Example configs
├── tensorrt-llm/
│   ├── SKILL.md
│   └── references/
├── sglang/
│   ├── SKILL.md
│   └── references/
└── llama.cpp/
    ├── SKILL.md
    └── references/
```

### YAML Frontmatter Structure

All inference skills use standardized YAML frontmatter for metadata:

```yaml
---
name: vllm                          # Skill identifier
description: Expert guidance for...  # One-line summary
version: 1.0.0                      # Semantic versioning
author: Orchestra Research          # Author field (for badge classification)
license: MIT                        # License
tags: [Inference, Serving, vLLM, GPU, Performance]  # Discovery tags
dependencies: [vllm, torch, transformers]  # Required packages
---
```

The `author` field is critical for the automated sync pipeline: skills with "Orchestra" in the author receive "Official" badges when synced to the Orchestra marketplace, while others receive "Community" badges.

**Sources:** [12-inference-serving/vllm/SKILL.md:1-9]()

---

## Featured Inference Engines

### vLLM ⭐ (Industry Standard)

```mermaid
graph LR
    subgraph "vLLM Architecture"
        API["vLLM Server<br/>OpenAI-compatible API"]
        Engine["PagedAttention Engine<br/>Memory-efficient KV cache"]
        Scheduler["Continuous Batching<br/>Request scheduler"]
        Backend["GPU Backend<br/>CUDA/ROCm"]
    end
    
    subgraph "Key Features"
        F1["2-4× higher throughput<br/>vs naive batching"]
        F2["Dynamic batching<br/>No padding waste"]
        F3["Quantization support<br/>AWQ, GPTQ/FP8"]
        F4["Multi-GPU/node<br/>Tensor parallelism"]
    end
    
    subgraph "Integration Points"
        I1["Ray Serve"]
        I2["FastAPI"]
        I3["LangChain"]
        I4["OpenAI Python SDK"]
    end
    
    API --> Engine
    Engine --> Scheduler
    Scheduler --> Backend
    
    Engine --> F1
    Scheduler --> F2
    Backend --> F3
    Backend --> F4
    
    API --> I1
    API --> I2
    API --> I3
    API --> I4
```

**When to use vLLM:**
- Production deployments requiring high throughput (1000+ requests/sec)
- Multi-GPU/multi-node inference (tensor parallelism built-in)
- OpenAI API compatibility required
- Dynamic workloads with variable batch sizes

**Skill location:** `12-inference-serving/vllm/SKILL.md`

**Key characteristics:**
- **Throughput optimization:** PagedAttention reduces memory fragmentation by 50-70%, enabling 2-4× higher throughput [12-inference-serving/vllm/SKILL.md:13]()
- **Request batching:** Continuous batching processes requests as they arrive, no padding waste [12-inference-serving/vllm/SKILL.md:13]()
- **Model support:** LLaMA, Mistral, Qwen, Gemma, GPT-NeoX (20+ model families)
- **Quantization:** Native AWQ, GPTQ, FP8 support for 3-4× memory reduction [12-inference-serving/vllm/SKILL.md:7]()

**Sources:** [12-inference-serving/vllm/SKILL.md:1-9](), [12-inference-serving/vllm/SKILL.md:11-17]()

---

### TensorRT-LLM (Maximum Performance)

```mermaid
graph TB
    subgraph "TensorRT-LLM Pipeline"
        Model["PyTorch/HF Model"]
        Convert["TensorRT Engine Builder<br/>Optimization + compilation"]
        Engine["Optimized Engine<br/>.engine file"]
        Runtime["TensorRT Runtime<br/>Inference execution"]
    end
    
    subgraph "Optimizations"
        O1["Kernel fusion<br/>Operator-level"]
        O2["Graph optimization<br/>Layer-level"]
        O3["Precision calibration<br/>FP16/INT8/INT4"]
        O4["Tensor Core utilization<br/>Hardware-specific"]
    end
    
    subgraph "Deployment Modes"
        D1["C++ runtime<br/>Lowest latency"]
        D2["Python bindings<br/>Development"]
        D3["Triton Inference Server<br/>Production serving"]
    end
    
    Model --> Convert
    Convert --> Engine
    Engine --> Runtime
    
    Convert --> O1
    Convert --> O2
    Convert --> O3
    Convert --> O4
    
    Runtime --> D1
    Runtime --> D2
    Runtime --> D3
```

**When to use TensorRT-LLM:**
- Latency-critical applications (< 10ms per token)
- NVIDIA GPU deployments (A100, H100, L40S)
- Static workloads with predictable batch sizes
- Maximum hardware utilization required (80-90% GPU efficiency)

**Skill location:** `12-inference-serving/tensorrt-llm/SKILL.md`

**Key characteristics:**
- **Performance ceiling:** 30-50% faster than vLLM on NVIDIA hardware
- **Compilation required:** Model-to-engine conversion adds deployment complexity
- **Memory efficiency:** Aggressive optimizations reduce memory footprint by 40-60%
- **Triton integration:** First-class support for NVIDIA Triton Inference Server

**Sources:** [12-inference-serving/tensorrt-llm/SKILL.md]()

---

### SGLang (Structured Generation)

```mermaid
graph LR
    subgraph "SGLang Specialization"
        RadixTree["RadixAttention<br/>Shared prefix caching"]
        Grammar["Constrained decoding<br/>JSON/regex/grammar"]
        MultiModal["Multi-modal support<br/>Vision-language models"]
    end
    
    subgraph "Use Cases"
        UC1["JSON API responses<br/>Guaranteed schema"]
        UC2["Regex-constrained output<br/>Phone numbers, dates"]
        UC3["Function calling<br/>Tool use"]
        UC4["Image captioning<br/>VLMs"]
    end
    
    subgraph "Backend"
        vLLMBackend["vLLM engine<br/>(under the hood)"]
        CustomKernels["SGLang kernels<br/>Prefix matching"]
    end
    
    RadixTree --> UC1
    Grammar --> UC2
    Grammar --> UC3
    MultiModal --> UC4
    
    RadixTree --> vLLMBackend
    Grammar --> CustomKernels
```

**When to use SGLang:**
- Structured output requirements (JSON, XML, specific formats)
- Multi-modal workloads (vision-language models)
- High prefix reuse (chatbots with system prompts)
- Constrained generation (regex patterns, grammars)

**Skill location:** `12-inference-serving/sglang/SKILL.md`

**Key characteristics:**
- **RadixAttention:** 3-5× faster for workloads with shared prefixes
- **Constrained decoding:** Native support for JSON schema, regex, CFG
- **VLM support:** LLaVA, Qwen-VL, CogVLM, VILA
- **vLLM compatibility:** Built on vLLM engine, easy migration

**Sources:** [12-inference-serving/sglang/SKILL.md]()

---

### llama.cpp (CPU/Edge Deployment)

```mermaid
graph TB
    subgraph "llama.cpp Design"
        GGUF["GGUF format<br/>Quantized models"]
        CPU["CPU inference<br/>AVX2/AVX512"]
        Mobile["Mobile/edge<br/>ARM NEON"]
        GPU["GPU offloading<br/>CUDA/Metal/Vulkan"]
    end
    
    subgraph "Quantization Levels"
        Q1["Q2_K, Q3_K<br/>2-3 bits, 4× compression"]
        Q2["Q4_K_M<br/>4 bits, balanced"]
        Q3["Q5_K_M<br/>5 bits, quality"]
        Q4["Q8_0<br/>8 bits, minimal loss"]
    end
    
    subgraph "Deployment Targets"
        T1["MacBook/laptop<br/>Local inference"]
        T2["Raspberry Pi<br/>Edge devices"]
        T3["Mobile phones<br/>On-device AI"]
        T4["Server CPU<br/>No GPU required"]
    end
    
    GGUF --> Q1
    GGUF --> Q2
    GGUF --> Q3
    GGUF --> Q4
    
    CPU --> T1
    Mobile --> T2
    Mobile --> T3
    CPU --> T4
```

**When to use llama.cpp:**
- No GPU available (CPU-only servers, laptops)
- Edge/mobile deployment (on-device inference)
- Extreme memory constraints (< 8GB RAM)
- Privacy-critical applications (no cloud inference)

**Skill location:** `12-inference-serving/llama-cpp/SKILL.md`

**Key characteristics:**
- **CPU optimization:** AVX2/AVX512 SIMD instructions, 5-10× faster than naive PyTorch CPU
- **Quantization:** 2-8 bit quantization, 70-95% model size reduction [10-optimization/gguf/SKILL.md:1-9]()
- **Cross-platform:** Windows, macOS, Linux, iOS, Android
- **Metal/Vulkan:** GPU acceleration on Apple Silicon and consumer GPUs

**Sources:** [12-inference-serving/llama-cpp/SKILL.md](), [10-optimization/gguf/SKILL.md:1-9]()

---

## Selection Guide

### Decision Matrix

```mermaid
graph TD
    Start["Select Inference Engine"]
    
    GPU{"GPU<br/>available?"}
    Latency{"Latency<br/>< 10ms?"}
    Structured{"Structured<br/>output?"}
    Scale{"Multi-GPU<br/>needed?"}
    
    Start --> GPU
    
    GPU -->|No| LlamaCPP["llama.cpp<br/>CPU/edge optimized"]
    
    GPU -->|Yes| Latency
    Latency -->|Yes| TRT["TensorRT-LLM<br/>Maximum performance"]
    
    Latency -->|No| Structured
    Structured -->|Yes| SGLang["SGLang<br/>Constrained generation"]
    
    Structured -->|No| Scale
    Scale -->|Yes| vLLM["vLLM<br/>Distributed serving"]
    Scale -->|No| vLLM
```

### Performance Comparison

| Metric | vLLM | TensorRT-LLM | SGLang | llama.cpp |
|--------|------|--------------|--------|-----------|
| **Throughput (requests/sec)** | 500-2000 | 1000-3000 | 400-1500 | 10-50 |
| **Latency (ms/token)** | 10-30 | 5-15 | 15-40 | 50-200 |
| **GPU memory (70B model)** | 140GB | 100GB | 140GB | N/A |
| **Multi-GPU support** | Native | Native | Native | Partial |
| **Setup complexity** | Low | High | Medium | Low |
| **OpenAI API compat** | ✅ Full | ⚠️ Via Triton | ✅ Full | ✅ Full |
| **Quantization** | AWQ, GPTQ, FP8 | FP8, INT4 | AWQ, GPTQ | GGUF (2-8bit) |

**Sources:** [12-inference-serving/vllm/SKILL.md:231-235](), [12-inference-serving/vllm/references/quantization.md](), [10-optimization/gguf/SKILL.md:1-9]()

---

## Integration Patterns

### Pattern 1: Ray Integration (Distributed Inference)

```mermaid
graph TB
    subgraph "Ray Serve + vLLM"
        RayServe["Ray Serve<br/>Load balancing"]
        vLLMReplica1["vLLM Replica 1<br/>GPU 0-1"]
        vLLMReplica2["vLLM Replica 2<br/>GPU 2-3"]
        vLLMReplica3["vLLM Replica 3<br/>GPU 4-5"]
    end
    
    subgraph "Request Flow"
        Client["Client requests"]
        Router["Ray router"]
        Autoscaler["Ray autoscaler"]
    end
    
    Client --> Router
    Router --> RayServe
    RayServe --> vLLMReplica1
    RayServe --> vLLMReplica2
    RayServe --> vLLMReplica3
    
    Autoscaler --> RayServe
```

**Implementation reference:** Ray Train uses vLLM for fast generation via `use_vllm=True` parameter.

**Sources:** [12-inference-serving/vllm/references/server-deployment.md]()

---

### Pattern 2: Training-to-Inference Pipeline

```mermaid
sequenceDiagram
    participant Train as "Training<br/>(Ray Train/DeepSpeed)"
    participant Save as "Model Checkpoint<br/>(HuggingFace format)"
    participant Convert as "Optional Conversion<br/>(TensorRT/GGUF)"
    participant Serve as "Inference Engine<br/>(vLLM/TRT/llama.cpp)"
    participant API as "API Endpoint<br/>(OpenAI-compatible)"
    
    Train->>Save: Save checkpoint
    Note over Save: model.safetensors<br/>config.json
    
    Save->>Convert: Convert format
    Note over Convert: For TRT: build engine<br/>For llama.cpp: quantize GGUF
    
    Convert->>Serve: Load model
    Note over Serve: Initialize engine<br/>Allocate GPU memory
    
    Serve->>API: Start server
    Note over API: http://0.0.0.0:8000/v1/completions
```

**Workflow steps:**

1. **Training** (see [Distributed Training](#5.3.5)): Fine-tune model with DeepSpeed, FSDP, or Ray Train
2. **Checkpointing**: Save in HuggingFace format (`.safetensors` + `config.json`)
3. **Optional conversion**:
   - TensorRT-LLM: Build optimized engine (`.engine` file)
   - llama.cpp: Quantize to GGUF format (2-8 bit)
4. **Serving**: Load into inference engine
5. **API exposure**: OpenAI-compatible endpoint

**Sources:** [12-inference-serving/vllm/references/server-deployment.md](), [10-optimization/gguf/SKILL.md:1-9]()

---

### Pattern 3: Batch Inference with Ray Data

```mermaid
graph LR
    subgraph "Ray Data Pipeline"
        Data["Dataset<br/>(Parquet/CSV)"]
        Transform["Preprocess<br/>(tokenization)"]
        Inference["Batch Inference<br/>(vLLM)"]
        Results["Output<br/>(predictions)"]
    end
    
    subgraph "Scaling"
        Workers["Ray workers<br/>(4-16 GPUs)"]
        vLLMPool["vLLM instances<br/>(1 per worker)"]
    end
    
    Data --> Transform
    Transform --> Inference
    Inference --> Results
    
    Inference --> Workers
    Workers --> vLLMPool
```

**Use case:** Processing large datasets for evaluation, dataset generation, or data augmentation.

**Implementation pattern:**

```python
# Pseudocode structure (not actual code)
# Reference: ray.data.read_parquet() pattern
# Reference: ray.data.map_batches() for inference
# See: 12-inference-serving/vllm/SKILL.md:140-150
```

**Sources:** [12-inference-serving/vllm/SKILL.md:140-150]()

---

## Common Workflows

### Workflow 1: Deploy vLLM on Single GPU

**Prerequisites checklist:**
- [ ] CUDA 11.8+ or 12.1+
- [ ] PyTorch 2.0+
- [ ] GPU with 16GB+ VRAM (for 7B models)
- [ ] HuggingFace model checkpoint

**Step-by-step:**

1. **Installation**:
   ```bash
   pip install vllm
   ```
   [12-inference-serving/vllm/SKILL.md:18-20]()

2. **Model loading**:
   ```python
   from vllm import LLM, SamplingParams

   llm = LLM(model="meta-llama/Llama-3-8B-Instruct")
   sampling = SamplingParams(temperature=0.7, max_tokens=256)

   outputs = llm.generate(["Explain quantum computing"], sampling)
   print(outputs[0].outputs[0].text)
   ```
   [12-inference-serving/vllm/SKILL.md:23-30]()

3. **Server startup**:
   ```bash
   vllm serve meta-llama/Llama-3-8B-Instruct
   ```
   [12-inference-serving/vllm/SKILL.md:34]()

4. **Request inference**:
   ```python
   from openai import OpenAI
   client = OpenAI(base_url='http://localhost:8000/v1', api_key='EMPTY')
   print(client.chat.completions.create(
       model='meta-llama/Llama-3-8B-Instruct',
       messages=[{'role': 'user', 'content': 'Hello!'}]
   ).choices[0].message.content)
   ```
   [12-inference-serving/vllm/SKILL.md:39-45]()

**Sources:** [12-inference-serving/vllm/SKILL.md:18-45]()

---

### Workflow 2: Multi-GPU Inference with Tensor Parallelism

```mermaid
graph TB
    subgraph "Model Sharding (70B across 4 GPUs)"
        L1["Layers 0-20<br/>GPU 0"]
        L2["Layers 21-40<br/>GPU 1"]
        L3["Layers 41-60<br/>GPU 2"]
        L4["Layers 61-80<br/>GPU 3"]
    end
    
    subgraph "Communication"
        NCCL["NCCL all-reduce<br/>Gradient sync"]
    end
    
    Input["Input tokens"]
    
    Input --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> Output["Output tokens"]
    
    L1 -.->NCCL
    L2 -.->NCCL
    L3 -.->NCCL
    L4 -.->NCCL
```

**Configuration pattern:**

```bash
vllm serve meta-llama/Llama-2-70b-hf \
  --tensor-parallel-size 4 \
  --gpu-memory-utilization 0.9 \
  --quantization awq \
  --port 8000
```
[12-inference-serving/vllm/SKILL.md:75-80]()

**Sources:** [12-inference-serving/vllm/SKILL.md:75-80]()

---

### Workflow 3: Quantized Inference (Memory-Constrained)

**Quantization comparison:**

| Method | Bits | Compression | Quality Loss | Speed |
|--------|------|-------------|--------------|-------|
| **FP16** (baseline) | 16 | 1× | 0% | 1× |
| **AWQ** | 4 | 4× | 1-2% | 1.2-1.5× |
| **GPTQ** | 4 | 4× | 1-3% | 1.1-1.3× |
| **bitsandbytes** | 4/8 | 2-4× | <1% | 1.0-1.2× |
| **HQQ** | 2-8 | 2-8× | 1-5% | 1.0-1.5× |
| **GGUF Q4_K_M** | 4 | 4× | 1-2% | 0.5-0.8× (CPU) |

**Selection guide:**
- **GPU inference (speed/quality balance):** AWQ [10-optimization/awq/SKILL.md:1-9](), GPTQ [10-optimization/gptq/SKILL.md:1-9](), HQQ [10-optimization/hqq/SKILL.md:1-9]()
- **GPU inference (memory saving):** bitsandbytes [10-optimization/bitsandbytes/SKILL.md:1-9]()
- **CPU inference:** GGUF Q4_K_M or Q5_K_M [10-optimization/gguf/SKILL.md:1-9]()
- **Extreme compression:** GGUF Q2_K (8× compression, 5-10% quality loss) [10-optimization/gguf/SKILL.md:1-9]()

**Sources:** [10-optimization/awq/SKILL.md:1-9](), [10-optimization/gptq/SKILL.md:1-9](), [10-optimization/bitsandbytes/SKILL.md:1-9](), [10-optimization/gguf/SKILL.md:1-9](), [10-optimization/hqq/SKILL.md:1-9]()

---

### Workflow 4: Constrained JSON Generation (SGLang)

```mermaid
graph LR
    subgraph "SGLang Constraint Flow"
        Prompt["Input prompt"]
        Schema["JSON schema<br/>constraint"]
        Generate["Constrained<br/>generation"]
        Validate["Auto-validated<br/>JSON output"]
    end
    
    subgraph "Backend"
        Grammar["Grammar FSM<br/>Token filtering"]
        vLLMEngine["vLLM engine"]
    end
    
    Prompt --> Generate
    Schema --> Grammar
    Grammar --> Generate
    Generate --> Validate
    
    Generate --> vLLMEngine
```

**Use case:** API responses, function calling, structured data extraction.

**Pattern characteristics:**
- Guarantees valid JSON (no post-processing needed)
- 10-30% slower than unconstrained generation
- Prevents hallucinated field names or malformed output

**Sources:** [12-inference-serving/sglang/SKILL.md]()

---

## Performance Characteristics

### Memory Usage Patterns

```mermaid
graph TB
    subgraph "Model Sizes (FP16)"
        S1["7B params<br/>14GB"]
        S2["13B params<br/>26GB"]
        S3["70B params<br/>140GB"]
        S4["405B params<br/>810GB"]
    end
    
    subgraph "Optimization Strategies"
        O1["Quantization<br/>4× reduction"]
        O2["Tensor Parallelism<br/>Split across GPUs"]
        O3["PagedAttention<br/>50-70% KV cache saving"]
    end
    
    subgraph "Deployment Examples"
        E1["7B on 1× A100 (80GB)<br/>vLLM + AWQ = 3.5GB"]
        E2["70B on 4× A100 (80GB)<br/>TP=4 = 35GB/GPU"]
        E3["405B on 16× H100 (80GB)<br/>TP=16 = 50GB/GPU"]
    end
    
    S1 --> O1
    S3 --> O2
    S3 --> O3
    
    O1 --> E1
    O2 --> E2
    O2 --> E3
```

**Key insights:**
- **Baseline memory:** Model params × 2 bytes (FP16) + KV cache (variable)
- **KV cache:** 10-50% of total memory for long sequences (4096+ tokens)
- **Quantization wins:** 4-bit = 4× memory reduction, enables 4× larger models [10-optimization/bitsandbytes/SKILL.md:37-49]()
- **Multi-GPU scaling:** Near-linear up to 8 GPUs, efficiency drops beyond 16

**Sources:** [10-optimization/bitsandbytes/SKILL.md:37-49]()

---

### Latency Breakdown

```mermaid
graph LR
    subgraph "Request Timeline"
        T1["Network<br/>1-5ms"]
        T2["Tokenization<br/>0.5-2ms"]
        T3["Prefill<br/>10-100ms"]
        T4["Decode<br/>5-20ms per token"]
        T5["Detokenization<br/>0.5-1ms"]
        T6["Network<br/>1-5ms"]
    end
    
    Total["Total latency:<br/>First token: T1+T2+T3<br/>Subsequent: T4 each<br/>Last token: +T5+T6"]
    
    T1 --> T2
    T2 --> T3
    T3 --> T4
    T4 --> T5
    T5 --> T6
    T6 --> Total
```

**Optimization priorities:**

1. **Prefill phase** (one-time cost):
   - Dominates short responses (< 50 tokens)
   - Optimize with Flash Attention [10-optimization/flash-attention/SKILL.md:1-9](), tensor cores
   - TensorRT-LLM: 2-3× faster prefill than vLLM

2. **Decode phase** (per-token cost):
   - Dominates long responses (> 100 tokens)
   - Optimize with continuous batching, quantization
   - vLLM: Best decode throughput due to PagedAttention

3. **Batching strategy**:
   - Static batching: Pad to max length (wasteful)
   - Continuous batching (vLLM/SGLang): No padding, 2-4× higher throughput

**Sources:** [10-optimization/flash-attention/SKILL.md:1-9]()

---

## Skill Distribution and Access

### Installation Methods

```mermaid
graph TB
    subgraph "Distribution Channels"
        Claude["Claude Code Plugin<br/>.claude-plugin/marketplace.json"]
        NPM["npm CLI<br/>@orchestra-research/ai-research-skills"]
        Git["Direct Download<br/>git clone"]
    end
    
    subgraph "Local Storage"
        Canonical["~/.orchestra-skills/<br/>10-inference-serving/"]
        ClaudeDir["~/.claude/skills/"]
        CursorDir["~/.cursor/skills/"]
    end
    
    subgraph "Agent Integration"
        Agent["AI Coding Agent"]
        Context["Skill loaded in context"]
    end
    
    Claude --> ClaudeDir
    NPM --> Canonical
    Git --> Canonical
    
    Canonical -.symlink.-> ClaudeDir
    Canonical -.symlink.-> CursorDir
    
    ClaudeDir --> Agent
    CursorDir --> Agent
    Agent --> Context
```

**Installation commands:**

```bash
# Method 1: Claude Code native
/plugin install inference-serving@ai-research-skills

# Method 2: npm CLI (cross-agent)
npx @orchestra-research/ai-research-skills

# Method 3: Direct download
git clone https://github.com/Orchestra-Research/AI-Research-SKILLs.git
cd AI-Research-SKILLs/10-inference-serving/
```

**Sources:** [14-agents/autogpt/SKILL.md:40-58]()

---

## Integration with Other Skills

### Upstream Dependencies

```mermaid
graph TB
    subgraph "Training Skills"
        Train1["08-distributed-training/<br/>DeepSpeed, FSDP, Ray Train"]
        Train2["03-fine-tuning/<br/>Axolotl, Unsloth, PEFT"]
        Train3["06-post-training/<br/>VERL, GRPO, TRL"]
    end
    
    subgraph "Inference Skills"
        Infer["10-inference-serving/<br/>vLLM, TensorRT-LLM, SGLang, llama.cpp"]
    end
    
    subgraph "Downstream Usage"
        Eval["11-evaluation/<br/>NeMo Evaluator, LM Eval Harness"]
        Deploy["18-deployment-apis/<br/>FastAPI, BentoML, Modal"]
        Agents["13-agents-frameworks/<br/>LangChain, LlamaIndex"]
    end
    
    Train1 --> Infer
    Train2 --> Infer
    Train3 --> Infer
    
    Infer --> Eval
    Infer --> Deploy
    Infer --> Agents
```

**Typical workflow:**

1. **Train** model with [Distributed Training](#5.3.5) or [Post-Training and Alignment](#5.3.1)
2. **Deploy** with inference skill (this page)
3. **Evaluate** with [Evaluation and Benchmarking](#5.3.4)
4. **Integrate** into applications with agents-frameworks (13-agents-frameworks/)

**Sources:** [11-evaluation/lm-evaluation-harness/SKILL.md:1-9](), [14-agents/autogpt/SKILL.md:1-9](), [14-agents/crewai/SKILL.md:1-9](), [15-rag/qdrant/SKILL.md:1-9]()

---

## Automation and CI/CD

### Automated Sync Pipeline

The inference skills are automatically synced to the Orchestra marketplace via GitHub Actions when changes are merged to main:

```mermaid
sequenceDiagram
    participant Dev as "Contributor"
    participant PR as "Pull Request"
    participant Main as "main branch"
    participant GHA as "GitHub Actions<br/>.github/workflows/sync-skills.yml"
    participant API as "Orchestra API<br/>/api/admin/sync-github-skill"
    participant DB as "Orchestra Database"
    
    Dev->>PR: Update 10-inference-serving/vllm/
    PR->>Main: Merge
    Main->>GHA: Trigger workflow
    
    Note over GHA: Detect changed files<br/>git diff HEAD^..HEAD
    
    GHA->>GHA: Extract YAML frontmatter<br/>author field
    
    alt author contains "Orchestra"
        GHA->>API: POST with source=orchestra
        Note over API: Official badge
    else
        GHA->>API: POST with source=community
        Note over API: Community badge
    end
    
    API->>DB: Update research_skills table
    DB->>DB: Visible on marketplace
```

**Key automation components:**

1. **Change detection**: `git diff HEAD^..HEAD` identifies modified skills
2. **Metadata extraction**: YAML frontmatter parsed for skill metadata
3. **Author-based classification**: "Orchestra" in author → Official badge
4. **ZIP creation**: Entire skill directory (SKILL.md + references/) archived
5. **API upload**: Posted to Orchestra marketplace with badge designation

**Sources:** [14-agents/autogpt/references/advanced-usage.md:200-237]()

---

## Best Practices

### Skill Selection Flowchart

```mermaid
graph TD
    Start["Select Inference Engine"]
    
    Q1{"Budget<br/>constraints?"}
    Q2{"GPU<br/>available?"}
    Q3{"Latency<br/>SLA?"}
    Q4{"Output<br/>format?"}
    Q5{"Scale<br/>requirements?"}
    
    Start --> Q1
    
    Q1 -->|"Tight budget<br/>(< $100/mo)"| LlamaCPP["llama.cpp<br/>Free tier CPU/edge"]
    
    Q1 -->|"Normal budget"| Q2
    
    Q2 -->|No| LlamaCPP
    
    Q2 -->|Yes| Q3
    
    Q3 -->|"< 10ms/token"| TRT["TensorRT-LLM<br/>Premium performance"]
    
    Q3 -->|"> 10ms/token"| Q4
    
    Q4 -->|"Structured<br/>(JSON/regex)"| SGLang["SGLang<br/>Constrained generation"]
    
    Q4 -->|"Free-form text"| Q5
    
    Q5 -->|"Single GPU"| vLLM["vLLM<br/>General purpose"]
    Q5 -->|"Multi-GPU/node"| vLLM
```

### Common Pitfalls

| Issue | Symptom | Solution | Skill Reference |
|-------|---------|----------|-----------------|
| **OOM errors** | CUDA out of memory | Enable quantization (AWQ/GPTQ/bitsandbytes/HQQ), reduce max_model_len | [12-inference-serving/vllm/references/troubleshooting.md](), [10-optimization/bitsandbytes/SKILL.md:51-77](), [10-optimization/hqq/references/troubleshooting.md:53-90]() |
| **Slow prefill** | High first-token latency | Use Flash Attention, reduce context length | [10-optimization/flash-attention/SKILL.md:91-112]() |
| **Low throughput** | < 100 req/sec on A100 | Enable continuous batching, tune max_batch_total_tokens | [12-inference-serving/vllm/references/optimization.md]() |
| **Format violations** | JSON parsing errors | Use SGLang constrained decoding | [12-inference-serving/sglang/SKILL.md]() |
| **CPU bottleneck** | GPU utilization < 50% | Increase num_workers, use pinned memory | [10-optimization/gguf/references/troubleshooting.md:291-311]() |

**Sources:** [12-inference-serving/vllm/references/troubleshooting.md](), [10-optimization/bitsandbytes/SKILL.md:51-77](), [10-optimization/hqq/references/troubleshooting.md:53-90](), [10-optimization/flash-attention/SKILL.md:91-112](), [12-inference-serving/vllm/references/optimization.md](), [12-inference-serving/sglang/SKILL.md](), [10-optimization/gguf/references/troubleshooting.md:291-311]()

---

## Resources

### Official Documentation Links

- **vLLM**: https://docs.vllm.ai/
- **TensorRT-LLM**: https://github.com/NVIDIA/TensorRT-LLM
- **SGLang**: https://github.com/sgl-project/sglang
- **llama.cpp**: https://github.com/ggerganov/llama.cpp

### Related Repository Skills

- **[Distributed Training](#5.3.5)**: Train models before inference
- **[Post-Training and Alignment](#5.3.1)**: Fine-tune with RLHF/DPO
- **[Evaluation and Benchmarking](#5.3.4)**: Evaluate inference quality
- **[Optimization (09-optimization/)](#diagram-4-skills-landscape)**: Flash Attention, quantization techniques

### Contributing to Inference Skills

To add or update inference skills:

1. Follow skill creation guide: [Contributing](#6)
2. Use scrapers for documentation: `unified_scraper.py` (see [Skill Creation Guide](#6.2))
3. Maintain 200-500 line SKILL.md + 300KB+ references
4. Include YAML frontmatter with `author: Orchestra Research` for official badge
5. Update `.claude-plugin/marketplace.json` for Claude Code discovery

**Validation checklist:**
- [ ] SKILL.md follows progressive disclosure pattern
- [ ] References organized one level deep
- [ ] Code examples include language annotations
- [ ] YAML frontmatter valid
- [ ] Performance benchmarks included
- [ ] Integration patterns documented

**Sources:** [14-agents/autogpt/references/advanced-usage.md:232-237]()

---

