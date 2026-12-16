<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · page 1 ChatGLM2-6B Overview · fetched 2026-11-19 -->

# ChatGLM2-6B Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the ChatGLM2-6B repository, introducing the second-generation bilingual (Chinese-English) conversational model, its architectural improvements over the first-generation ChatGLM-6B, and the surrounding ecosystem. This page focuses on understanding what ChatGLM2-6B is, its variants, and how it fits into the broader GLM model family.

For detailed information about specific aspects of the system:
- Installation and basic usage: see [Getting Started](#2)
- Deployment configurations: see [Deployment Options](#3)
- Fine-tuning procedures: see [Fine-Tuning](#4)
- Benchmark results and evaluation: see [Evaluation & Benchmarks](#5)
- Technical architecture details: see [Model Architecture & Technical Details](#6)

**Sources**: [README.md:34-48](), [README_EN.md:33-48]()

---

## What is ChatGLM2-6B?

ChatGLM2-6B is an open-source bilingual (Chinese-English) conversational language model with 6 billion parameters, developed by Tsinghua University's Knowledge Engineering Group (KEG). It is the second-generation version of ChatGLM-6B, built upon the GLM (General Language Model) architecture with a hybrid objective function.

The model underwent pre-training on 1.4 trillion bilingual tokens and subsequent human preference alignment training. The repository provides not just the model weights, but a complete ecosystem including multiple deployment interfaces (web demos, CLI, APIs), fine-tuning scripts (P-Tuning v2 and full fine-tuning), and evaluation tools.

**Key Characteristics**:
| Attribute | Value |
|-----------|-------|
| **Parameters** | 6 billion (6B) |
| **Languages** | Chinese and English (bilingual) |
| **Context Length** | 32K tokens (base model), 8K (dialogue training) |
| **Pre-training Data** | 1.4T bilingual tokens |
| **Base Architecture** | GLM with hybrid objective function |
| **License** | Apache 2.0 (code), Model License (weights, free for academic and commercial use after registration) |

**Sources**: [README.md:36-41](), [README_EN.md:35-40]()

---

## Historical Context and Model Evolution

ChatGLM2-6B is part of the GLM model family lineage. Understanding its position in this evolution clarifies the architectural decisions and capabilities.

### GLM Model Family Timeline

```mermaid
graph LR
    GLM["GLM<br/>(ACL 2022)<br/>Hybrid Objective"]
    GLM130B["GLM-130B<br/>(ICLR 2023)<br/>130B params"]
    ChatGLM1["ChatGLM-6B<br/>(First Gen)<br/>2K context"]
    ChatGLM2["ChatGLM2-6B<br/>(Second Gen)<br/>32K context<br/>THIS REPOSITORY"]
    ChatGLM232K["ChatGLM2-6B-32K<br/>(Long Context)"]
    CodeGeeX2["CodeGeeX2<br/>(Code Enhanced)"]
    ChatGLM212B["ChatGLM2-12B<br/>(Larger Variant)"]
    GLM4["GLM-4<br/>(Latest Gen)<br/>GLM-4-9B open source"]
    
    GLM --> GLM130B
    GLM130B --> ChatGLM1
    ChatGLM1 --> ChatGLM2
    ChatGLM2 --> ChatGLM232K
    ChatGLM2 --> CodeGeeX2
    ChatGLM2 --> ChatGLM212B
    ChatGLM2 -.-> GLM4
    
    style ChatGLM2 fill:#f9f9f9,stroke:#333,stroke-width:3px
```

**Evolution Path**:
- **GLM (2022)**: Introduced the hybrid objective function combining autoregressive and autoencoding tasks
- **GLM-130B (2023)**: Scaled to 130 billion parameters with bilingual capabilities
- **ChatGLM-6B (First Generation)**: Compressed capabilities into a 6B model with 2K context, optimized for deployment
- **ChatGLM2-6B (This Repository)**: Second generation with 32K context, 42% faster inference, and major performance improvements
- **GLM-4 (2024)**: Latest generation with advanced features (System Prompt, Function Call, Retrieval, Web Search)

**Sources**: [README.md:3-11](), [README.md:16-30](), [README_EN.md:10-30]()

---

## Core Improvements Over ChatGLM-6B

ChatGLM2-6B introduces four major improvements over the first-generation model:

### 1. Performance Gains

Substantial improvements across standard benchmarks through upgraded base model architecture:

| Benchmark | Metric | ChatGLM-6B | ChatGLM2-6B | Improvement |
|-----------|--------|------------|-------------|-------------|
| **MMLU** (English) | Average Accuracy | 40.63% | 45.46% | **+23%** |
| **C-Eval** (Chinese) | Average Accuracy | 38.9% | 50.1% | **+33%** |
| **GSM8K** (Math) | Accuracy | 4.82% | 28.05% | **+571%** |
| **BBH** (Reasoning) | Accuracy | 18.73% | 30.00% | **+60%** |

**Sources**: [README.md:38](), [README.md:69-121]()

### 2. Extended Context Length

FlashAttention-based architecture enables significant context expansion:

- **Base model context**: 2K → **32K tokens** (16× increase)
- **Dialogue training context**: 8K tokens
- **Specialized variant**: ChatGLM2-6B-32K for long-document understanding
- Evaluated on LongBench benchmark with competitive performance

**Sources**: [README.md:39](), [README.md:50](), [README_EN.md:38]()

### 3. Inference Efficiency

Multi-Query Attention (MQA) optimization delivers speed and memory improvements:

| Metric | ChatGLM-6B | ChatGLM2-6B | Improvement |
|--------|------------|-------------|-------------|
| **Inference Speed** | 31.49 tok/s | 44.62 tok/s | **+42%** |
| **Max Dialogue Length** (INT4, 6GB VRAM) | 1,119 tokens | 8,192+ tokens | **+633%** |

**Memory Requirements by Quantization**:

| Quantization Level | Encoding 2048 Tokens | Generating 8192 Tokens |
|-------------------|---------------------|----------------------|
| **FP16 / BF16** | 13.1 GB | 12.8 GB |
| **INT8** | 8.2 GB | 8.1 GB |
| **INT4** | 5.5 GB | 5.1 GB |

**Sources**: [README.md:40](), [README.md:123-149](), [README_EN.md:105-131]()

### 4. Open License

- **Academic research**: Completely open without restrictions
- **Commercial use**: Free after completing registration questionnaire
- **Code license**: Apache 2.0

**Sources**: [README.md:41](), [README.md:350-352]()

---

## Repository Structure and Code Organization

The repository is organized into deployment interfaces, fine-tuning tools, and evaluation scripts. This diagram maps the high-level system organization to actual code files:

```mermaid
graph TB
    subgraph "User Interfaces"
        WebGradio["web_demo.py<br/>Gradio Web UI<br/>with mdtex2html formatting"]
        WebStreamlit["web_demo2.py<br/>Streamlit Web UI<br/>with session state"]
        CLI["cli_demo.py<br/>Terminal Interface<br/>with streaming"]
    end
    
    subgraph "API Servers"
        FastAPI["api.py<br/>FastAPI Server<br/>POST /"]
        OpenAI["openai_api.py<br/>OpenAI-Compatible API<br/>POST /v1/chat/completions"]
    end
    
    subgraph "Core Model Loading"
        Utils["utils.py<br/>load_model_on_gpus()<br/>auto_configure_device_map()"]
        Tokenizer["AutoTokenizer.from_pretrained()"]
        Model["AutoModel.from_pretrained()<br/>model.chat()<br/>model.stream_chat()"]
    end
    
    subgraph "Fine-tuning System"
        PTuning["ptuning/main.py<br/>PrefixEncoder training<br/>PRE_SEQ_LEN parameter"]
        PTScripts["ptuning/train.sh<br/>ptuning/evaluate.sh<br/>ptuning/web_demo.sh"]
        FullFT["ptuning/ds_train_finetune.sh<br/>DeepSpeed configuration"]
    end
    
    subgraph "Evaluation"
        CEval["evaluation/evaluate_ceval.py<br/>C-Eval benchmark<br/>two-pass prediction"]
    end
    
    WebGradio --> Model
    WebStreamlit --> Model
    CLI --> Model
    FastAPI --> Model
    OpenAI --> Model
    
    Model --> Tokenizer
    Model --> Utils
    
    PTuning --> Model
    PTScripts --> PTuning
    FullFT --> Model
    
    CEval --> Model
    
    style Model fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Code Files and Their Roles**:

| File Path | Primary Function | Key Classes/Functions |
|-----------|-----------------|----------------------|
| `web_demo.py` | Gradio web interface | `model.chat()`, `mdtex2html.convert()` |
| `web_demo2.py` | Streamlit web interface | `st.session_state`, streaming display |
| `cli_demo.py` | Command-line interface | `signal.signal()`, `model.stream_chat()` |
| `api.py` | FastAPI server | `@app.post("/")`, `torch_gc()` |
| `openai_api.py` | OpenAI-compatible API | `@app.post("/v1/chat/completions")`, SSE streaming |
| `utils.py` | Multi-GPU utilities | `load_model_on_gpus()`, `auto_configure_device_map()` |
| `ptuning/main.py` | P-Tuning v2 training | `PrefixEncoder`, `Seq2SeqTrainer` |
| `evaluation/evaluate_ceval.py` | C-Eval benchmarking | Two-pass evaluation logic |

**Sources**: [README.md:233-348](), [web_demo.py:1-80](), [cli_demo.py:1-90](), [api.py:1-50](), [openai_api.py:1-150](), [utils.py:1-60]()

---

## Model Variants and Precision Options

ChatGLM2-6B is available in multiple variants optimized for different hardware constraints and use cases:

### Base Model Variants

```mermaid
graph TB
    Base["ChatGLM2-6B Base<br/>THUDM/chatglm2-6b<br/>6B parameters"]
    
    Base --> FP16["FP16/BF16 Precision<br/>13.1 GB VRAM<br/>Best quality"]
    Base --> INT8["INT8 Quantized<br/>model.quantize(8)<br/>8.2 GB VRAM"]
    Base --> INT4["INT4 Quantized<br/>model.quantize(4)<br/>5.5 GB VRAM<br/>~1.5% quality loss"]
    
    Base --> Variants["Specialized Variants"]
    Variants --> LongCtx["ChatGLM2-6B-32K<br/>THUDM/chatglm2-6b-32k<br/>Extended context variant"]
    Variants --> Code["CodeGeeX2<br/>Code pre-training added<br/>Enhanced coding ability"]
    Variants --> Large["ChatGLM2-12B<br/>12B parameters<br/>Better performance"]
```

### Precision-Performance Trade-offs

| Variant | Loading Code | VRAM Required | MMLU Accuracy | C-Eval Accuracy | Quality Loss |
|---------|-------------|---------------|---------------|-----------------|--------------|
| **FP16/BF16** | `AutoModel.from_pretrained("THUDM/chatglm2-6b").cuda()` | 13.1 GB | 45.47% | 53.57% | Baseline |
| **INT8** | `AutoModel.from_pretrained(...).quantize(8).cuda()` | 8.2 GB | ~44% | ~52% | Minimal |
| **INT4** | `AutoModel.from_pretrained(...).quantize(4).cuda()` | 5.5 GB | 43.13% | 50.30% | ~1.5% |
| **CPU (FP32)** | `AutoModel.from_pretrained(...).float()` | 32 GB RAM | Same as FP16 | Same as FP16 | None (slower) |
| **CPU (INT4)** | `AutoModel.from_pretrained("THUDM/chatglm2-6b-int4").float()` | 16 GB RAM | 43.13% | 50.30% | ~1.5% (slowest) |

**Sources**: [README.md:135-149](), [README.md:305-338](), [README_EN.md:240-256]()

---

## Ecosystem and External Integration

ChatGLM2-6B exists within a broader ecosystem of tools, platforms, and related projects:

### Official Ecosystem

**Commercial Platforms**:
- **chatglm.cn**: Web interface for latest GLM models including GLM-4
- **API Platform** (open.bigmodel.cn): Production API access to GLM-4-0520, GLM-4-air, GLM-4-airx, GLM-4-flash, GLM-3-Turbo, CharacterGLM-3, CogView-3
  - Supports: System Prompt, Function Call, Retrieval, Web Search
- **GLM-4-9B**: Open-source latest generation model

**Sources**: [README.md:16-30](), [README_EN.md:10-30]()

### Community Accelerators

| Project | Description | Performance |
|---------|-------------|-------------|
| **fastllm** | Cross-platform acceleration | 10,000+ tok/s batch inference, 4-5 tok/s on mobile (Snapdragon 865) |
| **chatglm.cpp** | CPU quantization (llama.cpp-style) | Real-time on MacBook |
| **ChatGLM2-TPU** | TPU acceleration for edge devices | ~5 tok/s on BM1684X (16T@FP16, 16GB memory) |

**Sources**: [README.md:56-60](), [README_EN.md:51-55]()

### Integration Projects

- **Chuanhu Chat**: Universal UI supporting multiple LLMs including ChatGLM2-6B
- **ChatGPT-Next-Web**: Compatible with OpenAI API implementation via `openai_api.py`
- **Cloud Deployment Tutorials**: Tencent Cloud, Heywhale platform guides

**Sources**: [README.md:62-67](), [README.md:281-300]()

---

## Loading and Basic Usage Pattern

The standard pattern for loading and using ChatGLM2-6B follows the Hugging Face Transformers API:

```python
from transformers import AutoTokenizer, AutoModel

# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True, device='cuda')
model = model.eval()

# Single-turn conversation
response, history = model.chat(tokenizer, "你好", history=[])

# Multi-turn conversation (history preserved)
response, history = model.chat(tokenizer, "晚上睡不着应该怎么办", history=history)
```

**Key Methods**:
- `model.chat(tokenizer, query, history)`: Synchronous generation, returns complete response
- `model.stream_chat(tokenizer, query, history)`: Streaming generation, yields incremental tokens
- `model.quantize(bits)`: Apply INT4 or INT8 quantization

**Version Pinning**:
```python
# Fix model implementation version for compatibility
model = AutoModel.from_pretrained("THUDM/chatglm2-6b", revision="v1.0", ...)
```

**Sources**: [README.md:188-212](), [README_EN.md:168-191]()

---

## Deployment and Hardware Requirements Summary

ChatGLM2-6B supports diverse deployment scenarios from high-end data center GPUs to consumer CPUs:

| Hardware Target | Recommended Precision | Memory/VRAM | Inference Speed | Use Case |
|----------------|----------------------|-------------|-----------------|----------|
| **A100/V100 GPU** | FP16/BF16 | 13.1 GB | 44.62 tok/s | Production, best quality |
| **RTX 3090** | FP16/BF16 or INT8 | 13-24 GB | ~40 tok/s | Development, research |
| **RTX 3060 Ti** | INT8 | 8 GB | ~35 tok/s | Mid-range deployment |
| **RTX 3050** | INT4 | 6 GB | ~30 tok/s | Consumer hardware |
| **Multi-GPU** | FP16 split | Distributed | Scalable | Large batch inference |
| **CPU (Server)** | FP32 | 32 GB RAM | ~5 tok/s | No GPU available |
| **CPU (Consumer)** | INT4 | 16 GB RAM | ~2 tok/s | Minimal hardware |
| **Mac (Apple Silicon)** | FP16 via MPS | 13 GB | ~10 tok/s | Mac deployment |
| **Edge (BM1684X)** | INT4 via TPU | 16 GB | ~5 tok/s | Edge inference |

**Sources**: [README.md:135-141](), [README.md:303-348](), [README_EN.md:238-267]()

---

## License and Usage Terms

The repository uses a dual licensing approach:

- **Code License**: Apache 2.0 (permissive open-source)
- **Model Weights License**: ChatGLM2-6B Model License
  - **Academic Research**: Fully open, no restrictions
  - **Commercial Use**: Free after completing [registration questionnaire](https://open.bigmodel.cn/mla/form)
  - **Restrictions**: Prohibited for military purposes, illegal activities, or services without safety assessment

**Important Disclaimers**:
- The project team has NOT developed any official applications (web, Android, iOS, Windows) based on ChatGLM2-6B
- Due to model size (6B parameters), output accuracy cannot be guaranteed
- Users are responsible for compliance with applicable laws and regulations

For detailed license terms, see [License & Legal Information](#8).

**Sources**: [README.md:41](), [README.md:44-48](), [README.md:350-352](), [README_EN.md:40](), [README_EN.md:269-271]()

---

## Related Documentation

This overview provides the foundation for understanding ChatGLM2-6B. For detailed information:

- **Technical Deep Dive**: [Model Architecture & Technical Details](#6) - GLM architecture, FlashAttention, Multi-Query Attention
- **Getting Started**: [Installation & Dependencies](#2.1), [Basic Usage & Model Loading](#2.2)
- **Deployment Guides**: [Web Demonstrations](#3.1), [API Deployment](#3.3), [Hardware Configurations](#3.4)
- **Customization**: [P-Tuning v2](#4.1), [Full Fine-Tuning](#4.2), [Custom Datasets](#4.3)
- **Performance Analysis**: [C-Eval Benchmark](#5.1), [Performance Metrics & Results](#5.2)
- **Troubleshooting**: [Troubleshooting & FAQ](#7)

**Sources**: [README.md:1-369](), [README_EN.md:1-286]()

---

