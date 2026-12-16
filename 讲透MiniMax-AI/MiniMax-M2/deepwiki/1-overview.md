<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2 · page 1 Overview · fetched 2026-12-14 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This wiki documents the MiniMax-M2 repository located at https://github.com/MiniMax-AI/MiniMax-M2. This repository provides deployment guides, documentation, and configuration information for the MiniMax-M2 model, a 230-billion parameter Mixture-of-Experts (MoE) model with 10-billion active parameters optimized for coding and agentic workflows.

This overview covers the model's design philosophy, available deployment paths, repository structure, and critical operational requirements. For detailed architecture information, see [Model Architecture](#2). For deployment instructions, see [SGLang Deployment](#5) or [vLLM Deployment](#6). For tool calling integration, see [Tool Calling System](#7).

**Sources:** [README.md:1-170]()

---

## MiniMax-M2 Model Characteristics

MiniMax-M2 is a Mixture-of-Experts model with the following technical specifications:

| Parameter | Value |
|-----------|-------|
| Total Parameters | 230 billion |
| Active Parameters | 10 billion |
| Architecture | MoE (Mixture-of-Experts) |
| Context Length | 400K tokens (4-GPU) / 3M tokens (8-GPU) |
| Model Weights Size | ~220GB |
| License | MIT |

The "MiniMax" naming reflects two design goals:
- **Mini**: Compact active parameter footprint (10B) enabling fast inference, lower latency, and better unit economics
- **Max**: Maximum capability through 230B total parameters distributed via MoE architecture

This design targets interactive workflows requiring responsive feedback cycles, such as compile-run-test loops, browse-retrieve-cite chains, and agentic tool use scenarios.

**Sources:** [README.md:44-46](), [README.md:121-131]()

---

## Repository Structure and Contents

### MiniMax-M2 Repository File Organization

```mermaid
graph TD
    Root["Repository Root"]
    
    Root --> README["README.md<br/>(Main documentation)"]
    Root --> LICENSE["LICENSE<br/>(MIT License)"]
    Root --> DocsDir["docs/<br/>(Deployment guides)"]
    Root --> FiguresDir["figures/<br/>(Assets)"]
    
    DocsDir --> SGLangEN["sglang_deploy_guide.md"]
    DocsDir --> SGLangCN["sglang_deploy_guide_cn.md"]
    DocsDir --> vLLMEN["vllm_deploy_guide.md"]
    DocsDir --> vLLMCN["vllm_deploy_guide_cn.md"]
    DocsDir --> ToolEN["tool_calling_guide.md"]
    DocsDir --> ToolCN["tool_calling_guide_cn.md"]
    
    FiguresDir --> Bench["Bench.png"]
    FiguresDir --> LogoDark["MiniMaxLogo-Dark.png"]
    FiguresDir --> LogoLight["MiniMaxLogo-Light.png"]
```

The repository contains documentation rather than model code. The actual model weights are hosted on HuggingFace at `MiniMaxAI/MiniMax-M2`.

### Primary Documentation Files

| File | Purpose | Links To |
|------|---------|----------|
| `README.md` | Entry point with benchmarks and quick start | All guides |
| `docs/sglang_deploy_guide.md` | SGLang deployment instructions | SGLang inference engine |
| `docs/vllm_deploy_guide.md` | vLLM deployment instructions | vLLM inference engine |
| `docs/tool_calling_guide.md` | Tool calling XML format and parsing | Tool calling API |

**Sources:** [README.md:1-170]()

---

## Deployment Architecture

MiniMax-M2 can be accessed through three primary paths: hosted API, SGLang-based self-hosting, or vLLM-based self-hosting.

### Deployment Paths from User to Model

```mermaid
graph TB
    subgraph "User Access Points"
        WebUI["Web Interface<br/>agent.minimax.io"]
        APIUser["API Client<br/>(OpenAI SDK compatible)"]
        LocalUser["Local Deployment User"]
    end
    
    subgraph "Hosted Services"
        PlatformAPI["MiniMax Platform API<br/>platform.minimax.io/docs"]
    end
    
    subgraph "Self-Hosted SGLang"
        SGLang4GPU["SGLang Server<br/>python -m sglang.launch_server<br/>--tp-size=4<br/>--port 30000"]
        SGLang8GPU["SGLang Server<br/>python -m sglang.launch_server<br/>--tp-size=8 --ep-size=8<br/>--port 30000"]
    end
    
    subgraph "Self-Hosted vLLM"
        vLLM4GPU["vLLM Server<br/>vllm serve<br/>--tensor-parallel-size=4<br/>--port 8000"]
        vLLM8GPU["vLLM Server<br/>vllm serve<br/>--tensor-parallel-size=8<br/>--enable-expert-parallel<br/>--port 8000"]
    end
    
    subgraph "Model Source"
        HFRepo["HuggingFace Hub<br/>MiniMaxAI/MiniMax-M2"]
    end
    
    WebUI --> PlatformAPI
    APIUser --> PlatformAPI
    APIUser --> SGLang4GPU
    APIUser --> SGLang8GPU
    APIUser --> vLLM4GPU
    APIUser --> vLLM8GPU
    LocalUser --> SGLang4GPU
    LocalUser --> SGLang8GPU
    LocalUser --> vLLM4GPU
    LocalUser --> vLLM8GPU
    
    PlatformAPI -.->|"Uses weights from"| HFRepo
    SGLang4GPU --> HFRepo
    SGLang8GPU --> HFRepo
    vLLM4GPU --> HFRepo
    vLLM8GPU --> HFRepo
```

### Hardware Requirements by Configuration

| Configuration | GPUs Required | VRAM per GPU | Context Length | Parallelism Flags |
|---------------|---------------|--------------|----------------|-------------------|
| SGLang 4-GPU | 4 | 96GB | 400K tokens | `--tp-size=4` |
| SGLang 8-GPU | 8 | 144GB | 3M tokens | `--tp-size=8 --ep-size=8` |
| vLLM 4-GPU | 4 | 96GB | 400K tokens | `--tensor-parallel-size=4` |
| vLLM 8-GPU | 8 | 144GB | 3M tokens | `--tensor-parallel-size=8 --enable-expert-parallel` |

All configurations require GPU compute capability ≥7.0. The model weights occupy approximately 220GB of disk space.

**Sources:** [README.md:147-158]()

---

## Critical Operational Requirements

### Interleaved Thinking Tag Preservation

MiniMax-M2 uses `` tags to wrap reasoning content in the model's output. **These tags MUST be preserved in message history when passed back to the model.** Removing these tags will degrade model performance.

Example output format:
```

Final response content
```

When constructing conversation history for subsequent requests, the entire message including `<think>` tags must be retained in the assistant message content.

### Recommended Inference Parameters

The following parameters are recommended for optimal performance:

| Parameter | Value |
|-----------|-------|
| `temperature` | 1.0 |
| `top_p` | 0.95 |
| `top_k` | 40 |

### Parser Configuration Requirements

When deploying with SGLang or vLLM, specific parser configurations must be set:

**For SGLang:**
```bash
--tool-call-parser minimax-m2
--reasoning-parser minimax_m2_append_think
```

**For vLLM:**
```bash
--tool-call-parser minimax-m2
--reasoning-parser minimax_m2_append_think
```

These parsers handle the XML-based tool calling format and ensure proper preservation of `<think>` tags in conversation history.

**Sources:** [README.md:159-163]()

---

## Model Access and Integration Points

### Access Methods Mapped to Repository Documentation

```mermaid
graph LR
    subgraph "Access Decision"
        Start["User Needs<br/>MiniMax-M2"]
    end
    
    subgraph "Hosted Option"
        API["Use Platform API<br/>platform.minimax.io"]
        WebAgent["Use MiniMax Agent<br/>agent.minimax.io"]
    end
    
    subgraph "Self-Hosted Options"
        ChooseEngine["Choose Inference Engine"]
        SGLangDocs["Read docs/sglang_deploy_guide.md"]
        vLLMDocs["Read docs/vllm_deploy_guide.md"]
    end
    
    subgraph "Feature Integration"
        ToolDocs["Read docs/tool_calling_guide.md"]
    end
    
    Start -->|"No infrastructure"| API
    Start -->|"No infrastructure"| WebAgent
    Start -->|"Has GPUs"| ChooseEngine
    
    ChooseEngine -->|"Choose SGLang"| SGLangDocs
    ChooseEngine -->|"Choose vLLM"| vLLMDocs
    
    API --> ToolDocs
    SGLangDocs --> ToolDocs
    vLLMDocs --> ToolDocs
```

### HuggingFace Model Repository Structure

The model is hosted at `MiniMaxAI/MiniMax-M2` on HuggingFace. To download:

```bash
# Clone the repository
git lfs install
git clone https://huggingface.co/MiniMaxAI/MiniMax-M2

# Or download specific files
huggingface-cli download MiniMaxAI/MiniMax-M2
```

The repository includes model weights in safetensors format and configuration files required by both SGLang and vLLM inference engines.

**Sources:** [README.md:140-158]()

---

## Performance Profile

### Benchmark Categories

MiniMax-M2 is evaluated across two primary benchmark categories:

1. **Coding & Agentic Benchmarks** (see [Coding & Agentic Benchmarks](#3.1)):
   - SWE-bench Verified: 69.4%
   - Multi-SWE-Bench: 36.2%
   - Terminal-Bench: 46.3%
   - BrowseComp: 44.0%
   - ArtifactsBench: 66.8%

2. **Intelligence Benchmarks** (see [Intelligence Benchmarks](#3.2)):
   - Artificial Analysis Intelligence Score: 61
   - AIME25: 78%
   - MMLU-Pro: 82%
   - GPQA-Diamond: 78%
   - LiveCodeBench: 83%

These benchmarks demonstrate the model's capability in real-world developer workflows including multi-file editing, command execution, web browsing, and tool use scenarios.

**Sources:** [README.md:66-118]()

---

## Key Capabilities

### Interleaved Thinking

The model generates reasoning content wrapped in `<think>` tags during inference. This capability is detailed in [Interleaved Thinking System](#2.2). The thinking content must be preserved in conversation history—this is a hard requirement that affects model quality.

### Tool Calling

MiniMax-M2 supports function calling through an XML-based protocol. Tools are defined using JSON Schema and the model generates invocations in XML format:

```xml
<minimax:tool_call>
<invoke name="function_name">
<parameter name="param1">value1</parameter>
<parameter name="param2">value2</parameter>
</invoke>
</minimax:tool_call>
```

The tool calling system is documented in detail in [Tool Calling System](#7), including parser implementation and integration patterns.

**Sources:** [README.md:164-166]()

---

## Navigation Guide

This wiki is organized into the following major sections:

| Section | Wiki Page | Purpose |
|---------|-----------|---------|
| Model Design | [Model Architecture](#2) | MoE architecture and thinking system |
| Performance | [Performance & Benchmarks](#3) | Evaluation results and comparisons |
| Initial Setup | [Getting Started](#4) | Deployment decision framework |
| SGLang Path | [SGLang Deployment](#5) | Complete SGLang setup guide |
| vLLM Path | [vLLM Deployment](#6) | Complete vLLM setup guide |
| Tool Integration | [Tool Calling System](#7) | XML format and parsing implementation |
| API Details | [API Reference](#8) | Parameters and message formatting |
| Legal | [License and Contributing](#9) | MIT license and contribution guidelines |

For first-time users:
1. Read this overview to understand the model and repository
2. Review [Getting Started](#4) to choose a deployment path
3. Follow either [SGLang Deployment](#5) or [vLLM Deployment](#6)
4. If implementing tool calling, consult [Tool Calling System](#7)
5. Reference [API Reference](#8) for parameter tuning and message formatting

**Sources:** [README.md:1-170]()

---

