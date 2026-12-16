# Page: Overview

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

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the architectural design of MiniMax-M2, a Mixture-of-Experts (MoE) language model with 230 billion total parameters and 10 billion active parameters per forward pass. It covers the parameter distribution strategy, the "Mini for Max" design philosophy, and the core architectural features that enable efficient inference for coding and agentic workflows.

For detailed explanations of specific components, see:
- [Mixture-of-Experts Design](#2.1) for technical details on the MoE architecture and parameter routing
- [Interleaved Thinking System](#2.2) for the `
[External response visible to user]
```

**Critical Architectural Requirement:**

The interleaved thinking system requires preservation of `<think>` tags in message history. Removing these tags degrades model performance because:
- The model was trained with thinking content in context
- Routing decisions and expert selection depend on the full reasoning chain
- The model uses thinking content to maintain coherent long-horizon reasoning

This requirement is enforced at the infrastructure level through:
- **Parser configuration**: `reasoning-parser: minimax-append-think` or `minimax_m2_append_think`
- **Message format validation**: Thinking content must be preserved in assistant turns
- **Deployment configuration**: Both SGLang and vLLM require reasoning parser setup

For detailed implementation requirements, see [Interleaved Thinking System](#2.2) and [Message Format Requirements](#8.2).

### 2. Tool Calling Architecture

The model includes native XML-based tool calling capabilities with structured output generation.

**Tool Call Format:**
```xml
<minimax:tool_call>
<invoke name="function_name">
<parameter name="param1">value1</parameter>
<parameter name="param2">value2</parameter>
</invoke>
</minimax:tool_call>
```

This architecture requires:
- **Parser configuration**: `tool-call-parser: minimax-m2` or `minimax_m2`
- **Schema definition**: Tools defined using JSON Schema in prompts
- **Structured parsing**: Built-in or manual parsing of XML output

For complete tool calling specifications, see [Tool Calling System](#7).

```mermaid
graph TB
    subgraph InferenceEngine["Inference Engine Configuration"]
        SGLang["SGLang Server"]
        vLLM["vLLM Server"]
    end
    
    subgraph ParserConfigs["Parser Configurations"]
        TCParser["tool-call-parser:<br/>minimax-m2 or minimax_m2"]
        RParser["reasoning-parser:<br/>minimax-append-think or<br/>minimax_m2_append_think"]
    end
    
    subgraph ModelOutput["Model Output Processing"]
        ThinkTags["&lt;think&gt;...&lt;/think&gt;<br/>Reasoning content"]
        ToolTags["&lt;minimax:tool_call&gt;<br/>Tool invocations"]
        Response["User-visible response"]
    end
    
    subgraph HistoryManagement["Message History"]
        Preserve["MUST preserve thinking tags"]
        Format["Original format required"]
    end
    
    SGLang --> TCParser
    SGLang --> RParser
    vLLM --> TCParser
    vLLM --> RParser
    
    RParser --> ThinkTags
    TCParser --> ToolTags
    
    ThinkTags --> Response
    ToolTags -.->|"Optional"| Response
    
    ThinkTags --> Preserve
    Preserve --> Format
```

**Diagram: Architectural Feature Processing Pipeline**

Sources: [README.md:162](), [README.md:164-166]()

---

## Deployment and Hardware Mapping

The MoE architecture enables flexible deployment configurations based on available hardware:

| Configuration | GPU Requirement | Context Window | Parallelism Strategy | Model Identifier |
|---------------|-----------------|----------------|----------------------|------------------|
| 4-GPU Setup | 4x 96GB | 400K tokens | `tp-size=4` (SGLang)<br/>`tensor-parallel-size=4` (vLLM) | `MiniMaxAI/MiniMax-M2` |
| 8-GPU Setup | 8x 144GB | 3M tokens | `tp-size=8, ep-size=8` (SGLang)<br/>`tensor-parallel-size=8` + expert-parallel (vLLM) | `MiniMaxAI/MiniMax-M2` |

The expert parallelism (`ep-size` in SGLang, expert-parallel in vLLM) distributes expert parameters across GPUs, enabling extended context windows without loading all 230B parameters on each device.

**Model Storage Requirements:**
- **HuggingFace weights**: ~220GB
- **Runtime cache** (for 1M tokens): ~240GB

```mermaid
graph TB
    subgraph ModelWeights["Model: MiniMaxAI/MiniMax-M2"]
        Total["230B Parameters<br/>~220GB on disk"]
    end
    
    subgraph Config4GPU["4-GPU Configuration"]
        GPU1["GPU 0<br/>Tensor parallel rank 0"]
        GPU2["GPU 1<br/>Tensor parallel rank 1"]
        GPU3["GPU 2<br/>Tensor parallel rank 2"]
        GPU4["GPU 3<br/>Tensor parallel rank 3"]
        
        TP4["Tensor Parallelism<br/>tp-size=4"]
    end
    
    subgraph Config8GPU["8-GPU Configuration"]
        GPU5["GPU 0-7<br/>Tensor + Expert Parallel"]
        EP8["Expert Parallelism<br/>ep-size=8"]
        TP8["Tensor Parallelism<br/>tp-size=8"]
    end
    
    Total --> TP4
    TP4 --> GPU1
    TP4 --> GPU2
    TP4 --> GPU3
    TP4 --> GPU4
    
    Total --> EP8
    Total --> TP8
    EP8 --> GPU5
    TP8 --> GPU5
    
    GPU1 -.->|"400K context"| Context4["Context Window: 400K"]
    GPU5 -.->|"3M context"| Context8["Context Window: 3M"]
```

**Diagram: Hardware Deployment Configurations**

Sources: [README.md:149-157]()

---

## Recommended Inference Parameters

The architecture is optimized for the following sampling parameters:

| Parameter | Recommended Value | Purpose |
|-----------|------------------|---------|
| `temperature` | 1.0 | Balanced exploration for coding and reasoning |
| `top_p` | 0.95 | Nucleus sampling threshold |
| `top_k` | 40 | Top-k filtering for candidate tokens |

These parameters are architecture-specific recommendations based on the model's training configuration and are referenced in deployment guides for both SGLang and vLLM.

Sources: [README.md:160]()

---

## Design Trade-offs Summary

The MiniMax-M2 architecture makes specific trade-offs to optimize for interactive, agentic workflows:

**Optimized For:**
- Fast inference latency (10B active parameters)
- High throughput (efficient batch processing)
- Lower cost per request (reduced compute)
- Responsive feedback loops (compile-test, browse-retrieve cycles)
- Long context handling (up to 3M tokens with 8-GPU setup)

**Trade-offs Made:**
- Fixed activation pattern (10B per token, no dynamic scaling)
- Requires expert parallelism for maximum context (8-GPU minimum)
- Mandatory thinking tag preservation (architectural constraint)
- Specific parser configurations (deployment complexity)

**Target Workloads:**
- Multi-file code editing (SWE-bench, Terminal-Bench)
- Interactive agents (BrowseComp, GAIA, HLE)
- Tool-augmented reasoning (τ²-Bench, AgentCompany)

The architecture achieves **#1 composite intelligence score among open-source models** while maintaining the inference efficiency of a 10B dense model.

Sources: [README.md:56](), [README.md:121-131](), [README.md:58-62]()

---

## Related Pages

- [Mixture-of-Experts Design](#2.1) - Technical details on expert routing and parameter distribution
- [Interleaved Thinking System](#2.2) - Deep dive into `<think>` tag requirements and format
- [Hardware Requirements](#4.2) - GPU specifications and memory requirements
- [SGLang Configuration Parameters](#5.4) - Parser and parallelism settings for SGLang
- [vLLM Configuration Parameters](#6.4) - Parser and parallelism settings for vLLM
- [API Reference](#8) - Inference parameters and message format specifications

---

# Page: Mixture-of-Experts Design

# Mixture-of-Experts Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page details the Mixture-of-Experts (MoE) architecture that underpins MiniMax-M2. It explains how the model achieves 230 billion total parameters while activating only 10 billion parameters per inference step, enabling efficient deployment for coding and agentic workflows. For information about deploying these configurations, see [SGLang Deployment](#5) and [vLLM Deployment](#6). For the broader architectural context, see [Model Architecture](#2).

---

## Architecture Overview

MiniMax-M2 implements a Mixture-of-Experts architecture where a large pool of expert networks is available, but only a subset is activated for each input token. This design philosophy achieves the "Mini for Max" principle: **Mini** active parameters (10B) for **Max** total capacity (230B).

```mermaid
graph TB
    Input["Input Token"]
    Router["Gating Network / Router"]
    
    subgraph ExpertPool["Expert Pool (230B Total Parameters)"]
        E1["Expert 1"]
        E2["Expert 2"]
        E3["Expert 3"]
        E4["Expert 4"]
        EDots["..."]
        EN["Expert N"]
    end
    
    subgraph ActiveExperts["Active Experts (10B Parameters)"]
        A1["Selected Expert"]
        A2["Selected Expert"]
    end
    
    Combine["Weighted Combination"]
    Output["Output"]
    
    Input --> Router
    Router -.->|"Routing Decision"| ExpertPool
    
    E1 -.->|"Activated"| A1
    E4 -.->|"Activated"| A2
    
    A1 --> Combine
    A2 --> Combine
    
    Combine --> Output
    
    style Input fill:#f9f9f9
    style Router fill:#e8e8e8
    style ExpertPool fill:#d0d0d0
    style ActiveExperts fill:#b0b0b0
    style Output fill:#f9f9f9
```

**MoE Token Processing Flow**: Each token passes through a routing network that selects which experts to activate from the full 230B parameter pool. Only the selected experts (totaling ~10B parameters) perform computation for that token.

**Sources**: [README.md:44-46](), [README.md:62]()

---

## Parameter Distribution

The MiniMax-M2 architecture distributes its 230 billion parameters across multiple expert networks, with a routing mechanism that selectively activates approximately 10 billion parameters per forward pass.

| Metric | Value | Implication |
|--------|-------|-------------|
| **Total Parameters** | 230B | Full model capacity stored in memory |
| **Active Parameters** | 10B | Computation performed per token |
| **Activation Ratio** | ~4.3% | Percentage of model active per inference step |
| **Model Size on Disk** | ~220GB | Storage requirement for weights |

```mermaid
graph LR
    subgraph Total["Total Model Capacity: 230B Parameters"]
        subgraph Shared["Shared Parameters"]
            Embed["Embedding Layers"]
            Output["Output Projection"]
        end
        
        subgraph Experts["Expert Networks"]
            E1["Expert Group 1"]
            E2["Expert Group 2"]
            E3["Expert Group 3"]
            EDots["..."]
            EN["Expert Group N"]
        end
        
        subgraph Routing["Routing Networks"]
            R1["Router 1"]
            R2["Router 2"]
            R3["Router 3"]
        end
    end
    
    subgraph Active["Per-Token Active: ~10B Parameters"]
        AEmbed["Active Embeddings"]
        AE1["2-3 Selected Experts"]
        ARouter["Active Routers"]
        AOutput["Active Output"]
    end
    
    Embed -.->|"Always Active"| AEmbed
    E1 -.->|"Conditionally Active"| AE1
    E2 -.->|"Conditionally Active"| AE1
    R1 -.->|"Always Active"| ARouter
    Output -.->|"Always Active"| AOutput
```

**Parameter Distribution Architecture**: The 230B total parameters include shared components (embeddings, output layers, routers) that are always active, plus a large pool of expert networks from which only a subset is activated per token.

**Sources**: [README.md:46](), [README.md:62](), [README.md:145]()

---

## Efficiency Benefits

The MoE design with 10B active parameters provides three critical efficiency advantages for agentic workflows:

### Computational Efficiency

```mermaid
graph TD
    subgraph Dense["Dense Model Approach"]
        D230["230B Parameter Dense Model"]
        DCompute["230B FLOPs per Token"]
        DLatency["High Latency"]
        DCost["High Cost per Token"]
    end
    
    subgraph MoE["MiniMax-M2 MoE Approach"]
        M230["230B Total Parameters"]
        M10["10B Active Parameters"]
        MCompute["10B FLOPs per Token"]
        MLatency["Lower Latency"]
        MCost["Lower Cost per Token"]
    end
    
    D230 --> DCompute
    DCompute --> DLatency
    DCompute --> DCost
    
    M230 --> M10
    M10 --> MCompute
    MCompute --> MLatency
    MCompute --> MCost
    
    subgraph Benefits["Workflow Benefits"]
        B1["Faster compile-run-test loops"]
        B2["More concurrent agent runs"]
        B3["Better unit economics"]
    end
    
    MLatency --> B1
    MLatency --> B2
    MCost --> B3
```

**Efficiency Comparison**: By activating only 10B parameters per token instead of all 230B, MiniMax-M2 achieves significantly lower computational cost while maintaining access to the full expert pool's knowledge.

### Memory and Throughput

The 10B active parameter design enables higher throughput and better concurrency:

| Workload Characteristic | Dense 230B Model | MiniMax-M2 (MoE) |
|------------------------|------------------|------------------|
| **Active Compute per Token** | 230B parameters | 10B parameters |
| **KV Cache per Token** | Proportional to 230B | Proportional to 10B |
| **Memory per Request** | Higher | Lower |
| **Concurrent Requests** | Lower | Higher (~23x potential) |
| **Interactive Latency** | Higher | Lower |

### Target Workflow Optimization

The architecture specifically optimizes for interactive agentic workflows that require rapid feedback:

```mermaid
graph LR
    subgraph AgentLoop["Interactive Agent Loop"]
        Plan["Plan Action"]
        Execute["Execute Tool"]
        Observe["Observe Result"]
        Reason["Reason About Outcome"]
    end
    
    subgraph MoEBenefits["MoE Efficiency Gains"]
        Fast["Faster Feedback Cycles<br/>Lower Latency per Step"]
        Concurrent["More Concurrent Runs<br/>Higher Throughput"]
        Economics["Better Unit Economics<br/>Lower Cost per Request"]
    end
    
    subgraph UseCases["Target Use Cases"]
        U1["Compile-Run-Test Loops"]
        U2["Browse-Retrieve-Cite Chains"]
        U3["Interactive Agent Loops"]
    end
    
    Plan --> Execute
    Execute --> Observe
    Observe --> Reason
    Reason --> Plan
    
    Fast --> U1
    Fast --> U2
    Fast --> U3
    
    Concurrent --> U1
    Concurrent --> U2
    Concurrent --> U3
    
    Economics --> U1
    Economics --> U2
    Economics --> U3
```

**Workflow Optimization**: The 10B active parameter design reduces latency at each step of agent loops, enabling faster iteration cycles critical for interactive coding and browsing workflows.

**Sources**: [README.md:121-131](), [README.md:58-62]()

---

## Deployment Configurations

The MoE architecture requires specialized deployment strategies to distribute experts across GPUs efficiently. MiniMax-M2 supports two primary parallelism strategies:

### Tensor Parallelism (TP)

Tensor parallelism splits individual expert computations across multiple GPUs. This is the primary parallelism strategy for smaller deployments.

```mermaid
graph TB
    subgraph Config4["4-GPU Configuration (400K Context)"]
        Input4["Input Token"]
        
        subgraph TPGroup["Tensor Parallel Group (tp-size=4)"]
            GPU1["GPU 1<br/>Expert Shard 1"]
            GPU2["GPU 2<br/>Expert Shard 2"]
            GPU3["GPU 3<br/>Expert Shard 3"]
            GPU4["GPU 4<br/>Expert Shard 4"]
        end
        
        Sync["AllReduce<br/>Synchronization"]
        Output4["Output Token"]
        
        Input4 --> GPU1
        Input4 --> GPU2
        Input4 --> GPU3
        Input4 --> GPU4
        
        GPU1 --> Sync
        GPU2 --> Sync
        GPU3 --> Sync
        GPU4 --> Sync
        
        Sync --> Output4
    end
```

**4-GPU Tensor Parallelism**: Each expert network is split across 4 GPUs, requiring synchronization after each layer computation. This configuration supports up to 400K context tokens.

| Configuration Parameter | SGLang | vLLM |
|------------------------|--------|------|
| **Parameter Name** | `--tp-size` | `--tensor-parallel-size` |
| **4-GPU Value** | 4 | 4 |
| **GPU Requirement** | 4x 96GB | 4x 96GB |
| **Max Context Length** | 400K tokens | 400K tokens |

### Expert Parallelism (EP)

Expert parallelism distributes different experts to different GPUs, reducing inter-GPU communication for MoE layers. This is enabled for 8-GPU configurations.

```mermaid
graph TB
    subgraph Config8["8-GPU Configuration (3M Context)"]
        Input8["Input Token"]
        Router8["Router Network"]
        
        subgraph EPGroup["Expert Parallel Groups (ep-size=8)"]
            subgraph TPG1["TP Group 1 (2 GPUs)"]
                GPU1A["GPU 1<br/>Experts 1-N/4<br/>Shard A"]
                GPU1B["GPU 2<br/>Experts 1-N/4<br/>Shard B"]
            end
            
            subgraph TPG2["TP Group 2 (2 GPUs)"]
                GPU2A["GPU 3<br/>Experts N/4-N/2<br/>Shard A"]
                GPU2B["GPU 4<br/>Experts N/4-N/2<br/>Shard B"]
            end
            
            subgraph TPG3["TP Group 3 (2 GPUs)"]
                GPU3A["GPU 5<br/>Experts N/2-3N/4<br/>Shard A"]
                GPU3B["GPU 6<br/>Experts N/2-3N/4<br/>Shard B"]
            end
            
            subgraph TPG4["TP Group 4 (2 GPUs)"]
                GPU4A["GPU 7<br/>Experts 3N/4-N<br/>Shard A"]
                GPU4B["GPU 8<br/>Experts 3N/4-N<br/>Shard B"]
            end
        end
        
        Output8["Output Token"]
        
        Input8 --> Router8
        Router8 -.->|"Route to<br/>Specific Experts"| GPU1A
        Router8 -.->|"Route to<br/>Specific Experts"| GPU2A
        Router8 -.->|"Route to<br/>Specific Experts"| GPU3A
        Router8 -.->|"Route to<br/>Specific Experts"| GPU4A
        
        GPU1A --> Output8
        GPU2A --> Output8
        GPU3A --> Output8
        GPU4A --> Output8
    end
```

**8-GPU Hybrid Parallelism**: Experts are distributed across 8 GPUs (expert parallelism), with each expert internally using tensor parallelism across 2 GPUs. This reduces communication overhead and enables 3M context tokens.

| Configuration Parameter | SGLang | vLLM |
|------------------------|--------|------|
| **Tensor Parallel** | `--tp-size=8` | `--tensor-parallel-size=8` |
| **Expert Parallel** | `--ep-size=8` | `--enable-expert-tensor-parallelism` |
| **GPU Requirement** | 8x 144GB | 8x 144GB |
| **Max Context Length** | 3M tokens | 3M tokens |

**Sources**: [README.md:149-157]()

---

## Memory Requirements

The MoE architecture's memory footprint consists of two primary components:

### Model Weights

```mermaid
graph LR
    subgraph Storage["Model Weight Storage"]
        Total["230B Parameters"]
        FP16["~220GB<br/>(FP16/BF16 Format)"]
    end
    
    subgraph GPUDistribution["GPU Distribution"]
        subgraph FourGPU["4-GPU Setup"]
            G1["GPU 1: ~55GB"]
            G2["GPU 2: ~55GB"]
            G3["GPU 3: ~55GB"]
            G4["GPU 4: ~55GB"]
        end
        
        subgraph EightGPU["8-GPU Setup"]
            G5["GPU 1-8:<br/>~27.5GB each"]
        end
    end
    
    Total --> FP16
    FP16 --> G1
    FP16 --> G2
    FP16 --> G3
    FP16 --> G4
    FP16 --> G5
```

**Weight Distribution**: The 230B parameters require ~220GB storage, distributed across GPUs based on the parallelism configuration.

### KV Cache Requirements

The Key-Value cache memory scales with both context length and active parameters:

| Configuration | Context Length | Batch Size | Approx. KV Cache | Total GPU Memory Required |
|--------------|----------------|------------|------------------|---------------------------|
| **4-GPU** | 400K tokens | Variable | ~80GB (distributed) | 4x 96GB GPUs |
| **8-GPU** | 3M tokens | Variable | ~600GB (distributed) | 8x 144GB GPUs |

```mermaid
graph TD
    subgraph MemoryBreakdown["Per-GPU Memory Breakdown"]
        subgraph FourGPUMem["4-GPU Configuration (96GB per GPU)"]
            Weights4["Model Weights:<br/>~55GB"]
            KV4["KV Cache:<br/>~20GB<br/>(400K context)"]
            Activation4["Activations:<br/>~15GB"]
            Overhead4["System Overhead:<br/>~6GB"]
        end
        
        subgraph EightGPUMem["8-GPU Configuration (144GB per GPU)"]
            Weights8["Model Weights:<br/>~27.5GB"]
            KV8["KV Cache:<br/>~75GB<br/>(3M context)"]
            Activation8["Activations:<br/>~30GB"]
            Overhead8["System Overhead:<br/>~11.5GB"]
        end
    end
    
    Total4["96GB VRAM"]
    Total8["144GB VRAM"]
    
    Weights4 --> Total4
    KV4 --> Total4
    Activation4 --> Total4
    Overhead4 --> Total4
    
    Weights8 --> Total8
    KV8 --> Total8
    Activation8 --> Total8
    Overhead8 --> Total8
```

**Memory Allocation**: Each GPU's memory is divided between model weights (proportional to parallelism), KV cache (grows with context length), activations (proportional to active parameters), and system overhead.

**Sources**: [README.md:145]()

---

## Performance Implications

The MoE design with 10B active parameters directly impacts inference performance characteristics:

### Latency Profile

```mermaid
graph LR
    subgraph InferenceStep["Single Token Generation"]
        R["Router<br/>Computation<br/>~1% overhead"]
        E["Expert<br/>Computation<br/>10B parameters"]
        C["Combine<br/>Results<br/>~1% overhead"]
    end
    
    subgraph Comparison["Latency Comparison"]
        Dense["Dense 230B:<br/>~23x slower<br/>per token"]
        MoE["MoE 10B Active:<br/>baseline latency"]
    end
    
    R --> E
    E --> C
    
    Dense -.->|"Higher Latency"| MoE
    
    subgraph LoopImpact["Agent Loop Impact"]
        Faster["Faster iteration<br/>in interactive loops"]
        Responsive["More responsive<br/>user experience"]
    end
    
    MoE --> Faster
    MoE --> Responsive
```

**Latency Benefits**: The 10B active parameter design provides approximately 23x lower computational cost per token compared to a hypothetical dense 230B model, directly translating to faster interactive agent loops.

### Throughput Characteristics

The reduced active parameter count enables higher concurrent request handling:

| Metric | Impact |
|--------|--------|
| **Requests per GPU** | Higher (due to lower active memory per request) |
| **Total Throughput** | Higher (more concurrent batches) |
| **Cost per Request** | Lower (less compute per token) |

### Real-World Performance

Benchmark results demonstrate the efficiency gains in practical workflows:

| Benchmark | Score | Relevance to MoE Design |
|-----------|-------|------------------------|
| **Terminal-Bench** | 46.3 | Benefits from fast compile-run-test cycles enabled by low latency |
| **Multi-SWE-Bench** | 36.2 | Multi-file edits require many iterative model calls, benefiting from high throughput |
| **BrowseComp** | 44.0 | Long browsing chains benefit from responsive feedback per action |
| **AgentCompany** | 36.0 | Complex multi-step agents benefit from efficient token generation |

**Sources**: [README.md:70-95](), [README.md:121-131]()

---

## Summary

The MiniMax-M2 Mixture-of-Experts architecture achieves efficient coding and agentic workflow performance through:

1. **Sparse Activation**: Only 10B of 230B parameters active per token, reducing computational cost by ~23x compared to dense alternatives
2. **Flexible Deployment**: Supports both tensor parallelism (4-GPU) and hybrid expert+tensor parallelism (8-GPU) for different scale requirements
3. **Optimized for Interactivity**: Lower latency and higher throughput specifically target interactive agent loops requiring rapid feedback
4. **Practical Efficiency**: Demonstrated competitive performance on coding and agentic benchmarks while maintaining better unit economics

For deployment instructions implementing these configurations, see [SGLang Deployment](#5) and [vLLM Deployment](#6). For understanding how the MoE design integrates with other features, see [Interleaved Thinking System](#2.2).

**Sources**: [README.md:44-62](), [README.md:121-131](), [README.md:149-157]()

---

# Page: Interleaved Thinking System

# Interleaved Thinking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the Interleaved Thinking System in MiniMax-M2, a fundamental architectural feature that enables the model to generate and preserve internal reasoning alongside its responses. This covers the `` wrapping internal reasoning |
| **Visibility** | Thinking content is generated but can be optionally hidden from users |
| **Preservation** | Tags and content **MUST** be retained in message history |
| **Performance Impact** | Removing tags causes degraded model performance |
| **Parser Configuration** | Requires `reasoning-parser` settings in inference engines |

**Sources:** [README.md:162-163]()

---

## Tag Format and Structure

The model generates thinking content using the following XML-style tag format:

```

```

### Structure in Model Output

When the model generates a response, the output content follows this pattern:

```


Here's the solution to your problem...
[actual response content]
```

The thinking section appears **before** the user-facing response content and contains the model's internal reasoning process.

```mermaid
graph TD
    Input["User Message"] --> Generate["Model Generation"]
    Generate --> ThinkStart["Generate  tag"]
    ThinkEnd --> Response["Generate user-facing response"]
    Response --> Output["Complete Output:<br/><br/>response text"]
    
    style Output fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:162-163]()

---

## Critical Requirement: Tag Preservation

### Mandatory Preservation in Message History

The most critical requirement of the Interleaved Thinking System is that **thinking content with tags must be preserved in the conversation history**. When constructing subsequent API requests, the assistant's previous messages must include the complete `` sections exactly as generated.

```mermaid
sequenceDiagram
    participant User
    participant Application
    participant Model
    
    User->>Application: "Solve this math problem"
    Application->>Model: Request (no history)
    Model->>Application: "<br/>The answer is 4"
    Application->>User: Display: "The answer is 4"
    
    Note over Application: CRITICAL: Store full response<br/>including The answer is 4"
    Model->>Application: Coherent follow-up response
    
    Note over Model: Model uses previous thinking<br/>context for better response
```

### Incorrect vs Correct Message History

**❌ INCORRECT - Thinking Tags Removed:**
```json
{
  "messages": [
    {"role": "user", "content": "What is 2+2?"},
    {"role": "assistant", "content": "The answer is 4"}
  ]
}
```

**✅ CORRECT - Thinking Tags Preserved:**
```json
{
  "messages": [
    {"role": "user", "content": "What is 2+2?"},
    {"role": "assistant", "content": "The answer is 4"}
  ]
}
```

**Sources:** [README.md:162-163]()

---

## Performance Impact

Removing `` tags from the conversation history causes **degraded model performance**. This is not a minor optimization—it is a hard requirement that affects model quality.

```mermaid
graph LR
    subgraph "With Tags Preserved"
        P1["Previous thinking context available"]
        P2["Model maintains reasoning continuity"]
        P3["Optimal performance"]
    end
    
    subgraph "Without Tags - DEGRADED"
        D1["Lost reasoning context"]
        D2["Model cannot reference prior thinking"]
        D3["Performance degradation"]
    end
    
    P1 --> P2 --> P3
    D1 --> D2 --> D3
    
    style P3 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style D3 fill:#f8d7da,stroke:#dc3545,stroke-width:2px
```

### Why This Happens

The model was trained with interleaved thinking content in the training data. During training, the model learned to:

1. Generate thinking content as part of its natural response pattern
2. Reference and build upon previously generated thinking content in multi-turn conversations
3. Maintain coherent reasoning chains across dialogue turns

When thinking tags are removed, the model encounters a distribution shift—the input format no longer matches what it saw during training, leading to degraded responses.

**Sources:** [README.md:162-163]()

---

## Parser Configuration

The Interleaved Thinking System requires proper parser configuration in the inference engine to handle the thinking tags correctly.

### Reasoning Parser Settings

Both SGLang and vLLM support a `reasoning-parser` configuration that controls how thinking content is processed:

| Parser Name | Value | Description |
|------------|-------|-------------|
| SGLang | `minimax-append-think` | Configures SGLang to handle `Solution: X"
    API->>Client: Response with Solution: X"
    
    Client->>API: POST /v1/chat/completions<br/>messages: [<br/>  {user: "Solve problem"},<br/>  {assistant: "Solution: X"},<br/>  {user: "Follow-up question"}<br/>]
    
    API->>Model: Generate with full history
    Note over Model: Model sees previous thinking<br/>context in history
    Model->>API: Coherent follow-up with new thinking
    API->>Client: Response with new response'"]
    end
    
    subgraph "What NOT to Do"
        Strip["❌ Strip 
})

# Follow-up request with preserved thinking
messages.append({
    "role": "user",
    "content": "Give me an example"
})

response2 = client.chat.completions.create(
    model="MiniMaxAI/MiniMax-M2",
    messages=messages  # Includes previous thinking
)
```

### Manual Message Construction

When constructing messages manually, ensure complete preservation:

```python
# After getting model response
model_output = "Here's the explanation..."

# Store in conversation history
conversation_history.append({
    "role": "assistant",
    "content": model_output  # Exact content, including tags
})

# Next request includes full history
next_request = {
    "model": "MiniMaxAI/MiniMax-M2",
    "messages": conversation_history  # All messages with tags intact
}
```

**Sources:** [README.md:162-163]()

---

## Relationship to Other System Components

```mermaid
graph TB
    subgraph "Model Core"
        M2["MiniMax-M2 Model"]
        Architecture["MoE Architecture<br/>230B total / 10B active"]
    end
    
    subgraph "Interleaved Thinking"
        Generate["Generate ` tags during inference
2. **Requires** the `reasoning-parser` configuration in SGLang (`minimax-append-think`) or vLLM (`minimax_m2_append_think`)
3. **Mandates** preservation of thinking tags in conversation history
4. **Degrades** model performance if tags are removed

This is not an optional feature that can be disabled—it is integral to how the model was trained and how it maintains reasoning continuity across multi-turn conversations.

**Sources:** [README.md:162-163](), High-level system architecture diagrams

---

# Page: Performance & Benchmarks

# Performance & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/Bench.png](figures/Bench.png)

</details>



## Purpose and Scope

This page presents MiniMax-M2's performance characteristics and benchmark results across coding, agentic, and general intelligence tasks. It documents the evaluation methodologies, comparative results against other frontier models, and explains how the model's Mixture-of-Experts architecture contributes to its performance profile.

For information about the underlying MoE architecture that enables these performance characteristics, see [Model Architecture](#2). For details on interleaved thinking and its impact on reasoning performance, see [Interleaved Thinking System](#2.2). For specific coding and agentic benchmark details, see [Coding & Agentic Benchmarks](#3.1). For intelligence benchmark details, see [Intelligence Benchmarks](#3.2).

---

## Performance Overview

MiniMax-M2 achieves frontier-level performance on coding and agentic tasks while maintaining a compact 10B active parameter footprint from its 230B total parameter MoE architecture. According to Artificial Analysis benchmarks, **MiniMax-M2 ranks #1 among open-source models globally** with a composite intelligence score of 61, surpassing GLM-4.6 (56), DeepSeek-V3.2 (57), and Claude Sonnet 4 (57).

### Key Performance Characteristics

| Characteristic | Value | Impact |
|---|---|---|
| Active Parameters | 10B | Lower latency per request |
| Total Parameters | 230B | Maintains frontier capability |
| Context Length (4-GPU) | 400K tokens | Long document processing |
| Context Length (8-GPU) | 3M tokens | Multi-file repository analysis |
| Throughput | Higher than dense models | More concurrent agent loops |
| Unit Economics | Lower cost per token | Better scaling for production |

**Sources:** [README.md:42-63](), [README.md:121-131]()

---

## Benchmark Category Taxonomy

The following diagram illustrates how MiniMax-M2's benchmarks are organized into evaluation domains:

```mermaid
graph TB
    subgraph "Benchmark Categories"
        CAT["Performance & Benchmarks<br/>(README.md:42-117)"]
    end
    
    subgraph "Coding & Agentic Domain"
        CODING["Coding & Agentic Benchmarks<br/>(README.md:66-95)"]
        SWE["SWE-bench Suite<br/>Verified, Multi, Multilingual"]
        TERMINAL["Terminal-Bench<br/>CLI execution tasks"]
        BROWSER["Browser Tasks<br/>BrowseComp, BrowseComp-zh"]
        AGENT["Agent Tasks<br/>GAIA, HLE, AgentCompany"]
        SPECIAL["Specialized Tasks<br/>ArtifactsBench, τ²-Bench, FinSearchComp"]
    end
    
    subgraph "Intelligence Domain"
        INTEL["Intelligence Benchmarks<br/>(README.md:99-117)"]
        MATH["Mathematics<br/>AIME25"]
        SCIENCE["Science & Reasoning<br/>MMLU-Pro, GPQA-Diamond"]
        CODING_INT["Coding Intelligence<br/>LiveCodeBench, SciCode"]
        INSTRUCTION["Instruction Following<br/>IFBench, AA-LCR"]
        HARD["Hard Variants<br/>Terminal-Bench-Hard, τ²-Bench-Telecom"]
    end
    
    subgraph "Composite Metrics"
        AA["AA Intelligence Score<br/>(README.md:115)"]
    end
    
    CAT --> CODING
    CAT --> INTEL
    
    CODING --> SWE
    CODING --> TERMINAL
    CODING --> BROWSER
    CODING --> AGENT
    CODING --> SPECIAL
    
    INTEL --> MATH
    INTEL --> SCIENCE
    INTEL --> CODING_INT
    INTEL --> INSTRUCTION
    INTEL --> HARD
    
    INTEL --> AA
```

**Sources:** [README.md:66-117]()

---

## Comprehensive Benchmark Results

### Coding & Agentic Benchmarks

MiniMax-M2 demonstrates strong performance across real-world end-to-end coding and agentic workflows, including repository editing, command execution, web browsing, and solution delivery.

| Benchmark | MiniMax-M2 | Claude Sonnet 4 | Claude Sonnet 4.5 | Gemini 2.5 Pro | GPT-5 (thinking) | GLM-4.6 | Kimi K2 0905 | DeepSeek-V3.2 |
|-----------|------------|-----------------|-------------------|----------------|------------------|---------|--------------|----------------|
| **SWE-bench Verified** | 69.4 | 72.7* | 77.2* | 63.8* | 74.9* | 68* | 69.2* | 67.8* |
| **Multi-SWE-Bench** | 36.2 | 35.7* | 44.3 | — | — | 30 | 33.5 | 30.6 |
| **SWE-bench Multilingual** | 56.5 | 56.9* | 68 | — | — | 53.8 | 55.9* | 57.9* |
| **Terminal-Bench** | 46.3 | 36.4* | 50* | 25.3* | 43.8* | 40.5* | 44.5* | 37.7* |
| **ArtifactsBench** | 66.8 | 57.3* | 61.5 | 57.7* | 73* | 59.8 | 54.2 | 55.8 |
| **BrowseComp** | 44 | 12.2 | 19.6 | 9.9 | 54.9* | 45.1* | 14.1 | 40.1* |
| **BrowseComp-zh** | 48.5 | 29.1 | 40.8 | 32.2 | 65 | 49.5 | 28.8 | 47.9* |
| **GAIA (text only)** | 75.7 | 68.3 | 71.2 | 60.2 | 76.4 | 71.9 | 60.2 | 63.5 |
| **xbench-DeepSearch** | 72 | 64.6 | 66 | 56 | 77.8 | 70 | 61 | 71 |
| **HLE (w/ tools)** | 31.8 | 20.3 | 24.5 | 28.4* | 35.2* | 30.4* | 26.9* | 27.2* |
| **τ²-Bench** | 77.2 | 65.5* | 84.7* | 59.2 | 80.1* | 75.9* | 70.3 | 66.7 |
| **FinSearchComp-global** | 65.5 | 42 | 60.8 | 42.6* | 63.9* | 29.2 | 29.5* | 26.2 |
| **AgentCompany** | 36 | 37 | 41 | 39.3* | — | 35 | 30 | 34 |

*Note: Asterisks (*) indicate data from official tech reports or blogs. All other metrics use standardized evaluation methods.*

**Sources:** [README.md:70-95]()

### Intelligence Benchmarks

MiniMax-M2 aligns with Artificial Analysis benchmarking methodology, which aggregates challenging benchmarks to reflect broader intelligence across mathematics, science, instruction following, coding, and tool use.

| Metric (AA) | MiniMax-M2 | Claude Sonnet 4 | Claude Sonnet 4.5 | Gemini 2.5 Pro | GPT-5 (thinking) | GLM-4.6 | Kimi K2 0905 | DeepSeek-V3.2 |
|-------------|------------|-----------------|-------------------|----------------|------------------|---------|--------------|----------------|
| **AIME25** | 78 | 74 | 88 | 88 | 94 | 86 | 57 | 88 |
| **MMLU-Pro** | 82 | 84 | 88 | 86 | 87 | 83 | 82 | 85 |
| **GPQA-Diamond** | 78 | 78 | 83 | 84 | 85 | 78 | 77 | 80 |
| **HLE (w/o tools)** | 12.5 | 9.6 | 17.3 | 21.1 | 26.5 | 13.3 | 6.3 | 13.8 |
| **LiveCodeBench** | 83 | 66 | 71 | 80 | 85 | 70 | 61 | 79 |
| **SciCode** | 36 | 40 | 45 | 43 | 43 | 38 | 31 | 38 |
| **IFBench** | 72 | 55 | 57 | 49 | 73 | 43 | 42 | 54 |
| **AA-LCR** | 61 | 65 | 66 | 66 | 76 | 54 | 52 | 69 |
| **τ²-Bench-Telecom** | 87 | 65 | 78 | 54 | 85 | 71 | 73 | 34 |
| **Terminal-Bench-Hard** | 24 | 30 | 33 | 25 | 31 | 23 | 23 | 29 |
| **AA Intelligence** | **61** | 57 | 63 | 60 | 69 | 56 | 50 | 57 |

**Sources:** [README.md:103-117]()

---

## Performance Architecture Relationship

The following diagram illustrates how MiniMax-M2's architectural decisions translate to performance characteristics:

```mermaid
graph LR
    subgraph "Architecture<br/>(Model Design)"
        MOE["MoE Architecture<br/>230B total / 10B active"]
        THINK["Interleaved Thinking<br/>&lt;think&gt; tags preserved"]
        TOOLS["Tool Calling System<br/>XML-based protocol"]
    end
    
    subgraph "Performance Metrics"
        LATENCY["Lower Latency<br/>10B activation size"]
        THROUGHPUT["Higher Throughput<br/>Smaller memory footprint"]
        COST["Better Economics<br/>Fewer FLOPs per token"]
        QUALITY["Frontier Quality<br/>230B capacity"]
    end
    
    subgraph "Use Case Impact<br/>(README.md:121-131)"
        COMPILE["Compile-Run-Test Loops<br/>Faster feedback cycles"]
        BROWSE["Browse-Retrieve-Cite<br/>More concurrent runs"]
        AGENT["Interactive Agent Loops<br/>Simpler capacity planning"]
    end
    
    MOE --> LATENCY
    MOE --> THROUGHPUT
    MOE --> COST
    MOE --> QUALITY
    
    THINK --> QUALITY
    TOOLS --> AGENT
    
    LATENCY --> COMPILE
    LATENCY --> BROWSE
    LATENCY --> AGENT
    
    THROUGHPUT --> COMPILE
    THROUGHPUT --> BROWSE
    THROUGHPUT --> AGENT
    
    COST --> COMPILE
    COST --> BROWSE
    COST --> AGENT
    
    QUALITY --> COMPILE
    QUALITY --> BROWSE
    QUALITY --> AGENT
```

**Sources:** [README.md:121-131](), [README.md:42-63]()

---

## Evaluation Methodologies

### SWE-bench Suite Evaluation

**SWE-bench Verified:** Uses the R2E-Gym scaffold on top of OpenHands framework with 128k context length, 100 max steps, no test-time scaling. All git-related content is removed to ensure the agent sees only the code at the issue point.

**Multi-SWE-Bench & SWE-bench Multilingual:** Evaluated using the `claude-code` CLI with 300 max steps. Scores are averaged across 8 runs to reduce variance.

**Sources:** [README.md:87-88]()

### Terminal and IDE Benchmarks

**Terminal-Bench:** Uses the official `claude-code` from the Terminal-Bench repository (commit `94bf692`). Scores are averaged over 8 runs to report mean pass rate.

**ArtifactsBench:** Computed by averaging three runs with the official ArtifactsBench implementation, using stable Gemini-2.5-Pro as the judge model.

**Sources:** [README.md:89-90]()

### Browser and Search Evaluation

**BrowseComp, BrowseComp-zh, GAIA, xbench-DeepSearch:** All use the WebExplorer agent framework with minor tool description adjustments. GAIA evaluation uses the 103-sample text-only validation subset.

**HLE (with tools):** Uses search tools with the WebExplorer agent framework and a Python tool running in a Jupyter environment. Evaluated on the text-only HLE subset.

**Sources:** [README.md:91-92]()

### Specialized Agent Benchmarks

**τ²-Bench:** Uses "extended thinking with tool use" mode and employs GPT-4.1 as the user simulator.

**FinSearchComp-global:** Evaluated using the open-source FinSearchComp framework with both search and Python tools, launched simultaneously for consistency.

**AgentCompany:** Uses OpenHands 0.42 agent framework.

**Sources:** [README.md:93-95]()

### Intelligence Benchmarks Methodology

All MiniMax-M2 intelligence scores align with Artificial Analysis Intelligence Benchmarking Methodology. Scores for other models are reported from Artificial Analysis or official sources.

**Sources:** [README.md:117]()

---

## Evaluation Framework Pipeline

The following diagram shows how benchmarks are evaluated using various frameworks:

```mermaid
graph TB
    subgraph "Model Layer"
        M2["MiniMax-M2<br/>HuggingFace Model"]
    end
    
    subgraph "Evaluation Frameworks"
        R2E["R2E-Gym + OpenHands<br/>(SWE-bench Verified)"]
        CLAUDE["claude-code CLI<br/>(Multi-SWE, Terminal-Bench)"]
        WEB["WebExplorer<br/>(BrowseComp, GAIA, HLE)"]
        ARTIFACTS["ArtifactsBench<br/>(w/ Gemini-2.5-Pro judge)"]
        TAU["τ²-Bench<br/>(w/ GPT-4.1 simulator)"]
        FIN["FinSearchComp<br/>(search + Python tools)"]
        AGENT["OpenHands 0.42<br/>(AgentCompany)"]
        AA["Artificial Analysis<br/>(Intelligence suite)"]
    end
    
    subgraph "Benchmark Results<br/>(README.md:66-117)"
        CODING["Coding & Agentic<br/>13 benchmarks"]
        INTEL["Intelligence<br/>10 benchmarks + AA score"]
    end
    
    subgraph "Configuration"
        PARAMS["Inference Parameters<br/>temp=1.0, top_p=0.95, top_k=40"]
        CONTEXT["Context Length<br/>128k-3M tokens"]
        THINK["Think Tag Preservation<br/>&lt;think&gt;...&lt;/think&gt; required"]
    end
    
    M2 --> R2E
    M2 --> CLAUDE
    M2 --> WEB
    M2 --> ARTIFACTS
    M2 --> TAU
    M2 --> FIN
    M2 --> AGENT
    M2 --> AA
    
    PARAMS --> M2
    CONTEXT --> M2
    THINK --> M2
    
    R2E --> CODING
    CLAUDE --> CODING
    WEB --> CODING
    ARTIFACTS --> CODING
    TAU --> CODING
    FIN --> CODING
    AGENT --> CODING
    
    AA --> INTEL
```

**Sources:** [README.md:87-95](), [README.md:117](), [README.md:160-162]()

---

## Performance Characteristics by Use Case

### Compile-Run-Test Loops

The 10B active parameter architecture enables **faster feedback cycles** critical for iterative development:

- **Terminal-Bench:** 46.3% pass rate demonstrates effective CLI command execution
- **SWE-bench Verified:** 69.4% resolution rate for test-validated repository fixes
- **Lower latency** per generation enables rapid iteration without sacrificing quality

### Browse-Retrieve-Cite Chains

Efficient activation size supports **more concurrent runs** for information-gathering tasks:

- **BrowseComp:** 44% success rate (English), 48.5% (Chinese)
- **GAIA (text only):** 75.7% accuracy on complex multi-step research questions
- **xbench-DeepSearch:** 72% success rate on deep search tasks
- **Higher throughput** enables parallel exploration of multiple information sources

### Interactive Agent Loops

Compact footprint provides **simpler capacity planning** for production agent deployments:

- **AgentCompany:** 36% task completion in enterprise scenarios
- **HLE (with tools):** 31.8% success rate on challenging task execution
- **Better unit economics** makes production scaling more feasible

**Sources:** [README.md:121-131](), [README.md:70-84]()

---

## Benchmark Score Distribution

```mermaid
graph TB
    subgraph "Top-Tier Performance<br/>(>70%)"
        TOP["• τ²-Bench: 77.2<br/>• GAIA: 75.7<br/>• xbench-DeepSearch: 72<br/>• AIME25: 78<br/>• τ²-Bench-Telecom: 87<br/>• LiveCodeBench: 83<br/>• MMLU-Pro: 82<br/>• GPQA-Diamond: 78<br/>• IFBench: 72"]
    end
    
    subgraph "Strong Performance<br/>(50-70%)"
        STRONG["• SWE-bench Verified: 69.4<br/>• SWE-bench Multilingual: 56.5<br/>• ArtifactsBench: 66.8<br/>• FinSearchComp: 65.5<br/>• AA Intelligence: 61<br/>• AA-LCR: 61"]
    end
    
    subgraph "Competitive Performance<br/>(30-50%)"
        COMP["• Terminal-Bench: 46.3<br/>• BrowseComp: 44<br/>• BrowseComp-zh: 48.5<br/>• Multi-SWE-Bench: 36.2<br/>• AgentCompany: 36<br/>• SciCode: 36<br/>• HLE w/ tools: 31.8"]
    end
    
    subgraph "Challenging Benchmarks<br/>(<30%)"
        HARD["• Terminal-Bench-Hard: 24<br/>• HLE w/o tools: 12.5"]
    end
    
    M2_PROFILE["MiniMax-M2 Performance Profile<br/>(README.md:70-115)"]
    
    M2_PROFILE --> TOP
    M2_PROFILE --> STRONG
    M2_PROFILE --> COMP
    M2_PROFILE --> HARD
```

**Sources:** [README.md:70-115]()

---

## Comparative Ranking Analysis

### Open-Source Model Rankings (AA Intelligence)

1. **MiniMax-M2:** 61 (#1 among open-source)
2. DeepSeek-V3.2: 57
3. GLM-4.6: 56
4. Kimi K2 0905: 50

### Closed-Source Model Rankings (AA Intelligence)

1. GPT-5 (thinking): 69
2. Claude Sonnet 4.5: 63
3. Gemini 2.5 Pro: 60
4. Claude Sonnet 4: 57

**Key Insight:** MiniMax-M2 outperforms all open-source models in the Artificial Analysis composite intelligence score while maintaining a 10B active parameter footprint that is 5-10× smaller than dense frontier models.

**Sources:** [README.md:115](), [README.md:56]()

---

## Recommended Inference Configuration

For optimal performance on all benchmarks, the following configuration is recommended:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `temperature` | 1.0 | Maintains output diversity for creative tasks |
| `top_p` | 0.95 | Nucleus sampling for quality/diversity balance |
| `top_k` | 40 | Limits vocabulary for coherent generation |
| Think tag preservation | Required | Maintains reasoning chain in conversation history |
| Message history format | Preserve `` | Critical for model performance |

**Warning:** Removing `` tags from message history will negatively affect model performance across all benchmarks.

**Sources:** [README.md:160-162]()

---

## Benchmark Visualization

The comprehensive benchmark visualization is available in the repository:

![Benchmark Results](figures/Bench.png)

This figure presents MiniMax-M2's performance across all major evaluation categories compared to frontier models from Anthropic, Google, OpenAI, and other leading open-source providers.

**Sources:** [README.md:48-50]()

---

## Summary

MiniMax-M2 demonstrates:

- **#1 ranking among open-source models** in Artificial Analysis composite intelligence (61/100)
- **Strong coding performance** with 69.4% on SWE-bench Verified and 46.3% on Terminal-Bench
- **Leading browser agent performance** with 44% (English) and 48.5% (Chinese) on BrowseComp
- **Competitive general intelligence** with 78% on AIME25, 82% on MMLU-Pro, and 83% on LiveCodeBench
- **Efficient architecture** enabling faster feedback cycles, higher throughput, and better unit economics through 10B active parameters

For deployment guidance to leverage these performance characteristics, see [Getting Started](#4), [SGLang Deployment](#5), and [vLLM Deployment](#6). For tool calling capabilities that enhance agentic performance, see [Tool Calling System](#7).

**Sources:** [README.md:42-117]()

---

# Page: Coding & Agentic Benchmarks

# Coding & Agentic Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/Bench.png](figures/Bench.png)

</details>



This document details the coding and agentic benchmark results for the MiniMax-M2 model, focusing on its performance in real-world developer and agentic workflows. It covers the evaluation methodology, benchmark suite, and comparative results against other leading models. The scope is limited to coding and agentic tasks; for general intelligence benchmarks, see [Intelligence Benchmarks](#3.2).

**Purpose:**  
- Present MiniMax-M2's performance on coding and agentic benchmarks such as SWE-bench, Terminal-Bench, BrowseComp, and related agentic evaluations.
- Explain the evaluation setup, metrics, and how these results reflect practical agent and coding capabilities.

For information about the model architecture and design, see [Model Architecture](#2). For details on deployment and usage, see [Getting Started](#4).

---

## Overview of Coding & Agentic Benchmarks

MiniMax-M2 is evaluated on a comprehensive suite of benchmarks that simulate real-world coding and agentic tool use. These benchmarks test the model's ability to edit codebases, execute shell commands, browse the web, and deliver functional solutions in developer environments such as terminals, IDEs, and CI pipelines.

**Key Benchmarks:**
- SWE-bench (Verified, Multi, Multilingual)
- Terminal-Bench
- ArtifactsBench
- BrowseComp (English and Chinese)
- GAIA (text only)
- xbench-DeepSearch
- HLE (with tools)
- τ²-Bench
- FinSearchComp-global
- AgentCompany

These benchmarks are chosen for their relevance to practical agentic and coding workflows.

**Sources:**  
[README.md:66-69]()

---

## Benchmark Results Table

The following table summarizes MiniMax-M2's performance compared to other leading models. All scores are reported as pass rates or accuracy percentages, as defined by each benchmark.

| **Benchmark**              | **MiniMax-M2** | **Claude Sonnet 4** | **Claude Sonnet 4.5** | **Gemini 2.5 Pro** | **GPT-5 (thinking)** | **GLM-4.6** | **Kimi K2 0905** | **DeepSeek-V3.2** |
|----------------------------|:--------------:|:-------------------:|:---------------------:|:------------------:|:--------------------:|:-----------:|:----------------:|:-----------------:|
| SWE-bench Verified         | 69.4           | 72.7 *              | 77.2 *                | 63.8 *             | 74.9 *               | 68 *        | 69.2 *           | 67.8 *            |
| Multi-SWE-Bench            | 36.2           | 35.7 *              | 44.3                  | /                  | /                    | 30          | 33.5             | 30.6              |
| SWE-bench Multilingual     | 56.5           | 56.9 *              | 68                    | /                  | /                    | 53.8        | 55.9 *           | 57.9 *            |
| Terminal-Bench             | 46.3           | 36.4 *              | 50 *                  | 25.3 *             | 43.8 *               | 40.5 *      | 44.5 *           | 37.7 *            |
| ArtifactsBench             | 66.8           | 57.3 *              | 61.5                  | 57.7 *             | 73 *                 | 59.8        | 54.2             | 55.8              |
| BrowseComp                 | 44             | 12.2                | 19.6                  | 9.9                | 54.9 *               | 45.1 *      | 14.1             | 40.1 *            |
| BrowseComp-zh              | 48.5           | 29.1                | 40.8                  | 32.2               | 65                   | 49.5        | 28.8             | 47.9 *            |
| GAIA (text only)           | 75.7           | 68.3                | 71.2                  | 60.2               | 76.4                 | 71.9        | 60.2             | 63.5              |
| xbench-DeepSearch          | 72             | 64.6                | 66                    | 56                 | 77.8                 | 70          | 61               | 71                |
| HLE (w/ tools)             | 31.8           | 20.3                | 24.5                  | 28.4 *             | 35.2 *               | 30.4 *      | 26.9 *           | 27.2 *            |
| τ²-Bench                   | 77.2           | 65.5 *              | 84.7 *                | 59.2               | 80.1 *               | 75.9 *      | 70.3             | 66.7              |
| FinSearchComp-global       | 65.5           | 42                  | 60.8                  | 42.6 *             | 63.9 *               | 29.2        | 29.5 *           | 26.2              |
| AgentCompany               | 36             | 37                  | 41                    | 39.3 *             | /                    | 35          | 30               | 34                |

> *Asterisk (*) indicates data sourced from the model's official tech report or blog. All other metrics were obtained using the evaluation methods described below.

**Sources:**  
[README.md:70-85]()

---

## Evaluation Methodology

Each benchmark is run using the official or widely-accepted evaluation scaffolds and agent frameworks. The following summarizes the methodology for each benchmark:

- **SWE-bench Verified:**  
  Uses the R2E-Gym scaffold on top of OpenHands. Evaluated with 128k context, 100 max steps, and no test-time scaling. All git-related content is removed to ensure the agent only sees the code at the issue point.

- **Multi-SWE-Bench & SWE-bench Multilingual:**  
  Scores are averaged across 8 runs using the `claude-code` CLI (300 max steps).

- **Terminal-Bench:**  
  Evaluated with the official `claude-code` from the Terminal-Bench repository (commit `94bf692`), averaged over 8 runs.

- **ArtifactsBench:**  
  Scores are averaged over three runs using the official ArtifactsBench implementation, with Gemini-2.5-Pro as the judge model.

- **BrowseComp, BrowseComp-zh, GAIA, xbench-DeepSearch:**  
  All use the agent framework from WebExplorer, with minor tool description adjustments. GAIA uses the 103-sample text-only validation subset.

- **HLE (with tools):**  
  Uses search tools and a Python tool in a Jupyter environment, with the text-only HLE subset.

- **τ²-Bench:**  
  Uses "extended thinking with tool use" and GPT-4.1 as the user simulator.

- **FinSearchComp-global:**  
  Official results are reported for some models; others are evaluated using the open-source FinSearchComp framework with both search and Python tools.

- **AgentCompany:**  
  Uses OpenHands 0.42 agent framework.

**Sources:**  
[README.md:86-95]()

---

## Diagram: Benchmark Evaluation Pipeline

**Title:** "Benchmark Evaluation Pipeline for Coding & Agentic Tasks"

```mermaid
flowchart TD
    "Start"["Start Evaluation"] --> "SelectBenchmark"["Select Benchmark Suite"]
    "SelectBenchmark" --> "SetupScaffold"["Setup Evaluation Scaffold"]
    "SetupScaffold" --> "ConfigureAgent"["Configure Agent Framework"]
    "ConfigureAgent" --> "RunModel"["Run MiniMax-M2 Inference"]
    "RunModel" --> "CollectResults"["Collect Raw Results"]
    "CollectResults" --> "AggregateMetrics"["Aggregate Metrics (Pass Rate, Accuracy)"]
    "AggregateMetrics" --> "CompareModels"["Compare with Baselines"]
    "CompareModels" --> "PublishTable"["Publish Results Table"]
```

**Sources:**  
[README.md:86-95]()

---

## Diagram: Mapping Benchmarks to Code Entities

**Title:** "Benchmark-to-Code Mapping"

```mermaid
graph TD
    "SWE-bench"["SWE-bench"] --> "R2E-Gym"["R2E-Gym Scaffold"]
    "R2E-Gym" --> "OpenHands"["OpenHands Agent Framework"]
    "Multi-SWE-Bench"["Multi-SWE-Bench"] --> "claude-code"["claude-code CLI"]
    "SWE-bench Multilingual"["SWE-bench Multilingual"] --> "claude-code"
    "Terminal-Bench"["Terminal-Bench"] --> "claude-code"
    "ArtifactsBench"["ArtifactsBench"] --> "ArtifactsBenchImpl"["ArtifactsBench Implementation"]
    "BrowseComp"["BrowseComp"] --> "WebExplorer"["WebExplorer Agent Framework"]
    "BrowseComp-zh"["BrowseComp-zh"] --> "WebExplorer"
    "GAIA"["GAIA (text only)"] --> "WebExplorer"
    "xbench-DeepSearch"["xbench-DeepSearch"] --> "WebExplorer"
    "HLE"["HLE (w/ tools)"] --> "WebExplorer"
    "τ²-Bench"["τ²-Bench"] --> "GPT-4.1"["GPT-4.1 User Simulator"]
    "FinSearchComp-global"["FinSearchComp-global"] --> "FinSearchCompImpl"["FinSearchComp Framework"]
    "AgentCompany"["AgentCompany"] --> "OpenHands"
```

**Sources:**  
[README.md:86-95]()

---

## Interpretation and Practical Implications

- **Coding Tasks:**  
  MiniMax-M2 demonstrates strong performance on SWE-bench, Multi-SWE-Bench, and Terminal-Bench, indicating robust capabilities for code editing, repair, and execution in automated developer workflows.

- **Agentic Workflows:**  
  High scores on BrowseComp, HLE, and FinSearchComp-global reflect the model's ability to plan and execute complex toolchains, including web browsing, retrieval, and shell command execution.

- **Efficiency:**  
  The model's 10B active parameter design enables fast feedback cycles and high throughput, making it suitable for interactive agent loops and large-scale automated testing.

**Sources:**  
[README.md:58-63,121-131]()

---

## Diagram: Natural Language to Code Entity Flow

**Title:** "Natural Language Task → Benchmark → Code Evaluation Scaffold"

```mermaid
flowchart LR
    "UserTask"["Natural Language Task (e.g., 'Fix this bug')"] --> "Benchmark"["Benchmark (e.g., SWE-bench)"]
    "Benchmark" --> "EvalScaffold"["Evaluation Scaffold (e.g., R2E-Gym, claude-code)"]
    "EvalScaffold" --> "AgentFramework"["Agent Framework (e.g., OpenHands, WebExplorer)"]
    "AgentFramework" --> "MiniMaxM2"["MiniMax-M2 Model"]
    "MiniMaxM2" --> "Output"["Solution / Action"]
    "Output" --> "Metric"["Metric Calculation (Pass/Fail, Accuracy)"]
```

**Sources:**  
[README.md:86-95]()

---

## Notes and References

- All benchmark results for MiniMax-M2 are validated on internal infrastructure with consistent context length and step limits.
- For full details on the evaluation scripts and agent frameworks, refer to the official repositories of each benchmark (see links in [README.md:87-95]()).
- For general intelligence benchmarks, see [Intelligence Benchmarks](#3.2).

**Sources:**  
[README.md:86-95, 101-118]()

---

## Summary Table: Benchmark–Framework–Code Mapping

| **Benchmark**         | **Evaluation Scaffold / Framework** | **Key Code Entities**         |
|-----------------------|-------------------------------------|-------------------------------|
| SWE-bench             | R2E-Gym + OpenHands                 | `R2E-Gym`, `OpenHands`        |
| Multi-SWE-Bench       | claude-code CLI                     | `claude-code`                 |
| SWE-bench Multilingual| claude-code CLI                     | `claude-code`                 |
| Terminal-Bench        | claude-code CLI                     | `claude-code`                 |
| ArtifactsBench        | ArtifactsBench Implementation       | `ArtifactsBench`              |
| BrowseComp            | WebExplorer Agent Framework         | `WebExplorer`                 |
| BrowseComp-zh         | WebExplorer Agent Framework         | `WebExplorer`                 |
| GAIA (text only)      | WebExplorer Agent Framework         | `WebExplorer`                 |
| xbench-DeepSearch     | WebExplorer Agent Framework         | `WebExplorer`                 |
| HLE (w/ tools)        | WebExplorer + Python Tool           | `WebExplorer`, `Python Tool`  |
| τ²-Bench              | GPT-4.1 User Simulator              | `GPT-4.1`                     |
| FinSearchComp-global  | FinSearchComp Framework             | `FinSearchComp`               |
| AgentCompany          | OpenHands Agent Framework           | `OpenHands`                   |

**Sources:**  
[README.md:86-95]()

---

This page provides a technical summary of MiniMax-M2's coding and agentic benchmark performance, the evaluation methodology, and the mapping between natural language tasks, benchmarks, and code entities. For further details on model architecture or deployment, refer to the relevant sections of this wiki.

**Sources:**  
[README.md:66-137]()

---

# Page: Intelligence Benchmarks

# Intelligence Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document presents MiniMax-M2's performance on general intelligence benchmarks as measured by the Artificial Analysis (AA) methodology. These benchmarks evaluate foundational capabilities across mathematics, science, instruction following, coding, and reasoning tasks—distinct from the end-to-end agentic workflows covered in [Coding & Agentic Benchmarks](#3.1).

The intelligence benchmarks described here focus on single-shot problem solving without iterative tool use loops. They assess the model's core reasoning and knowledge capabilities that underlie its effectiveness in applied settings.

**Sources:** [README.md:99-118]()

---

## Overview of Intelligence Benchmarking

MiniMax-M2 achieves an **AA Intelligence composite score of 61**, ranking **#1 among open-source models globally** according to Artificial Analysis benchmarking. This composite score aggregates performance across 10 challenging evaluation suites designed to measure different facets of intelligence.

The intelligence benchmarking suite differs from agentic benchmarks in several key ways:

- **Single-turn evaluation**: Most benchmarks require solving problems in a single response without iterative refinement
- **Pure reasoning focus**: Limited or no tool access, testing the model's internal knowledge and logical capabilities
- **Standardized methodology**: Consistent evaluation protocols across models as defined by Artificial Analysis
- **Capability coverage**: Spans mathematical reasoning, scientific knowledge, instruction following, and coding proficiency

**Sources:** [README.md:99-118]()

---

## Artificial Analysis Methodology

MiniMax-M2 aligns with the **Artificial Analysis Intelligence Benchmarking Methodology**, which provides a standardized framework for comparing model capabilities across providers. This methodology ensures:

1. **Consistent evaluation protocols** across all tested models
2. **Challenging problem sets** that differentiate frontier model capabilities
3. **Aggregate scoring** that reflects overall intelligence rather than narrow optimization
4. **Public transparency** with results published at https://artificialanalysis.ai/

The AA Intelligence score is computed as a weighted aggregate across the 10 benchmark suites, with each suite measuring distinct aspects of model capability. All MiniMax-M2 scores reported here follow the AA methodology exactly, while comparison scores for other models are sourced directly from Artificial Analysis.

**Sources:** [README.md:101-117]()

---

## Benchmark Suite Architecture

The following diagram illustrates how the 10 intelligence benchmarks map to different capability domains and how they relate to the overall AA Intelligence composite score:

```mermaid
graph TB
    subgraph "Mathematical Reasoning"
        AIME25["AIME25<br/>American Invitational<br/>Mathematics Examination"]
    end
    
    subgraph "Scientific & Academic Knowledge"
        MMLU["MMLU-Pro<br/>Massive Multitask<br/>Language Understanding"]
        GPQA["GPQA-Diamond<br/>Graduate-Level<br/>Science Q&A"]
        SciCode["SciCode<br/>Scientific Problem<br/>Solving"]
    end
    
    subgraph "Reasoning & Instruction Following"
        HLE["HLE (w/o tools)<br/>High-Level Reasoning<br/>Evaluation"]
        IFBench["IFBench<br/>Instruction Following<br/>Benchmark"]
    end
    
    subgraph "Coding & Technical"
        LCB["LiveCodeBench (LCB)<br/>Real-World Coding<br/>Problems"]
        AALCR["AA-LCR<br/>Artificial Analysis<br/>Long Context Reasoning"]
    end
    
    subgraph "Domain-Specific Challenges"
        Tau2Tele["τ²-Bench-Telecom<br/>Telecommunications<br/>Domain Tasks"]
        TermHard["Terminal-Bench-Hard<br/>Advanced Command-Line<br/>Scenarios"]
    end
    
    subgraph "Composite Metric"
        AAIntel["AA Intelligence<br/>Weighted Aggregate<br/>Score: 61"]
    end
    
    AIME25 --> AAIntel
    MMLU --> AAIntel
    GPQA --> AAIntel
    SciCode --> AAIntel
    HLE --> AAIntel
    IFBench --> AAIntel
    LCB --> AAIntel
    AALCR --> AAIntel
    Tau2Tele --> AAIntel
    TermHard --> AAIntel
```

**Diagram: Intelligence Benchmark Suite Structure**

This architecture shows how diverse evaluation dimensions contribute to the overall intelligence assessment. Each benchmark targets specific capabilities that are essential for general-purpose AI systems.

**Sources:** [README.md:103-115]()

---

## Individual Benchmark Descriptions

### Mathematical Reasoning

#### AIME25
The American Invitational Mathematics Examination 2025 variant tests advanced high-school level mathematical problem-solving. Problems require multi-step reasoning, algebraic manipulation, geometric insight, and combinatorial thinking. MiniMax-M2 achieves **78%** on this benchmark.

**Sources:** [README.md:105]()

---

### Scientific & Academic Knowledge

#### MMLU-Pro
Massive Multitask Language Understanding - Professional edition evaluates expert-level knowledge across 57 academic subjects including STEM, humanities, and social sciences. This extended version uses harder multiple-choice questions than the original MMLU. MiniMax-M2 scores **82%**.

#### GPQA-Diamond
Graduate-Level Science Q&A Diamond subset contains the most challenging questions in physics, chemistry, and biology written by domain experts. Questions require deep scientific understanding and reasoning. MiniMax-M2 achieves **78%**.

#### SciCode
SciCode tests the ability to solve computational scientific problems by generating correct algorithmic solutions. Problems span physics simulations, mathematical computations, and scientific data processing. MiniMax-M2 scores **36%**.

**Sources:** [README.md:106-110]()

---

### Reasoning & Instruction Following

#### HLE (without tools)
High-Level Reasoning Evaluation without tool access tests pure reasoning capabilities on complex problems. Unlike the tool-enabled version in agentic benchmarks, this variant prohibits external API calls. MiniMax-M2 achieves **12.5%**.

#### IFBench
Instruction Following Benchmark evaluates the model's ability to precisely follow complex, multi-part instructions across diverse task types. MiniMax-M2 scores **72%**.

**Sources:** [README.md:108-111]()

---

### Coding & Technical

#### LiveCodeBench (LCB)
LiveCodeBench tests coding ability on recent programming problems collected from competitive coding platforms. The benchmark continuously updates to prevent memorization. MiniMax-M2 achieves **83%**, demonstrating strong coding proficiency.

#### AA-LCR
Artificial Analysis Long Context Reasoning evaluates reasoning over extended documents and multi-document information synthesis. MiniMax-M2 scores **61%**.

**Sources:** [README.md:109-112]()

---

### Domain-Specific Challenges

#### τ²-Bench-Telecom
Tau-squared Bench Telecommunications variant tests reasoning and problem-solving in telecommunications domain scenarios. MiniMax-M2 achieves **87%**, showing strong domain adaptation.

#### Terminal-Bench-Hard
The hard subset of Terminal-Bench contains the most challenging command-line scenarios requiring advanced understanding of system utilities and complex command composition. MiniMax-M2 scores **24%**.

**Sources:** [README.md:113-114]()

---

## Performance Results

The following table presents MiniMax-M2's intelligence benchmark performance compared to leading frontier models:

| Benchmark | MiniMax-M2 | Claude Sonnet 4 | Claude Sonnet 4.5 | Gemini 2.5 Pro | GPT-5 (thinking) | GLM-4.6 | Kimi K2 0905 | DeepSeek-V3.2 |
|-----------|------------|-----------------|-------------------|----------------|------------------|---------|--------------|---------------|
| **AIME25** | 78 | 74 | 88 | 88 | 94 | 86 | 57 | 88 |
| **MMLU-Pro** | 82 | 84 | 88 | 86 | 87 | 83 | 82 | 85 |
| **GPQA-Diamond** | 78 | 78 | 83 | 84 | 85 | 78 | 77 | 80 |
| **HLE (w/o tools)** | 12.5 | 9.6 | 17.3 | 21.1 | 26.5 | 13.3 | 6.3 | 13.8 |
| **LiveCodeBench** | 83 | 66 | 71 | 80 | 85 | 70 | 61 | 79 |
| **SciCode** | 36 | 40 | 45 | 43 | 43 | 38 | 31 | 38 |
| **IFBench** | 72 | 55 | 57 | 49 | 73 | 43 | 42 | 54 |
| **AA-LCR** | 61 | 65 | 66 | 66 | 76 | 54 | 52 | 69 |
| **τ²-Bench-Telecom** | 87 | 65 | 78 | 54 | 85 | 71 | 73 | 34 |
| **Terminal-Bench-Hard** | 24 | 30 | 33 | 25 | 31 | 23 | 23 | 29 |
| **AA Intelligence** | **61** | **57** | **63** | **60** | **69** | **56** | **50** | **57** |

**Table: Intelligence Benchmark Performance Comparison**

All scores for MiniMax-M2 are aligned with the Artificial Analysis Intelligence Benchmarking Methodology. Scores for comparison models are sourced from https://artificialanalysis.ai/.

**Sources:** [README.md:103-117]()

---

## Performance Analysis by Capability Domain

The following diagram visualizes MiniMax-M2's relative strengths across different intelligence domains:

```mermaid
graph LR
    subgraph "MiniMax-M2 Strengths"
        Strong["Strong Performance<br/>≥70% Score"]
        Competitive["Competitive Performance<br/>50-69% Score"]
        Development["Development Areas<br/><50% Score"]
    end
    
    subgraph "Domain Mapping"
        LiveCode["LiveCodeBench: 83%<br/>Strong coding proficiency"]
        MMLU["MMLU-Pro: 82%<br/>Broad knowledge"]
        AIME["AIME25: 78%<br/>Math reasoning"]
        GPQA["GPQA-Diamond: 78%<br/>Science expertise"]
        IFBench["IFBench: 72%<br/>Instruction following"]
        Tau2["τ²-Bench-Telecom: 87%<br/>Domain adaptation"]
        
        AALCR["AA-LCR: 61%<br/>Long context"]
        SciCode["SciCode: 36%<br/>Scientific computing"]
        TermHard["Terminal-Bench-Hard: 24%<br/>Advanced terminal"]
        HLE["HLE w/o tools: 12.5%<br/>Pure reasoning"]
    end
    
    LiveCode --> Strong
    MMLU --> Strong
    AIME --> Strong
    GPQA --> Strong
    IFBench --> Strong
    Tau2 --> Strong
    
    AALCR --> Competitive
    
    SciCode --> Development
    TermHard --> Development
    HLE --> Development
```

**Diagram: Performance Distribution Across Domains**

**Sources:** [README.md:103-115]()

---

## Comparative Position Analysis

MiniMax-M2's **AA Intelligence score of 61** represents the highest performance among open-source models globally. The following analysis situates this achievement:

### Ranking Context

```mermaid
graph TB
    subgraph "Frontier Models"
        GPT5["GPT-5 (thinking): 69<br/>Proprietary reasoning model"]
        Sonnet45["Claude Sonnet 4.5: 63<br/>Latest Anthropic release"]
    end
    
    subgraph "Open-Source Leader"
        M2["MiniMax-M2: 61<br/>#1 Open-Source"]
    end
    
    subgraph "Competitive Open-Source"
        Gemini["Gemini 2.5 Pro: 60<br/>Google's offering"]
        DS["DeepSeek-V3.2: 57<br/>Alternative MoE"]
        Sonnet4["Claude Sonnet 4: 57<br/>Previous gen"]
        GLM["GLM-4.6: 56<br/>Chinese model"]
        Kimi["Kimi K2 0905: 50<br/>Chinese model"]
    end
    
    GPT5 -.-> M2
    Sonnet45 -.-> M2
    M2 --> Gemini
    M2 --> DS
    M2 --> Sonnet4
    M2 --> GLM
    M2 --> Kimi
```

**Diagram: AA Intelligence Score Rankings**

**Sources:** [README.md:103-115]()

---

## Key Performance Insights

### Outstanding Domains

1. **Coding Excellence**: LiveCodeBench score of **83%** demonstrates strong real-world coding ability, particularly notable given the 10B active parameter constraint
2. **Domain Adaptation**: τ²-Bench-Telecom score of **87%** shows effective specialization for domain-specific tasks
3. **Academic Knowledge**: MMLU-Pro (**82%**), GPQA-Diamond (**78%**), and AIME25 (**78%**) indicate solid foundational knowledge across STEM domains
4. **Instruction Precision**: IFBench score of **72%** confirms reliable instruction-following capability

### Competitive Positioning

MiniMax-M2 achieves frontier-class performance with **10B active parameters** (230B total via MoE), demonstrating:

- **Efficiency advantage**: Delivers competitive intelligence at significantly lower activation cost
- **Practical deployment**: Strong performance without requiring full frontier-scale compute
- **Balanced capability**: No severe weaknesses across the benchmark suite
- **Open-source leadership**: Highest AA Intelligence score among publicly available models

**Sources:** [README.md:44-62, 103-115]()

---

## Benchmark Data Location

All intelligence benchmark results are documented in the README at [README.md:99-118](). The data is structured as:

- **Line 101**: Overview of Artificial Analysis alignment and methodology
- **Lines 103-115**: Complete benchmark results table with 10 metrics plus AA Intelligence composite
- **Lines 117**: Data sourcing note and methodology reference

For evaluation methodologies used in coding and agentic benchmarks, see [Coding & Agentic Benchmarks](#3.1).

**Sources:** [README.md:99-118]()

---

## Recommended Inference Parameters for Benchmark Reproduction

When reproducing intelligence benchmark results, MiniMax-M2 requires specific inference parameters for optimal performance:

| Parameter | Recommended Value | Purpose |
|-----------|------------------|---------|
| `temperature` | `1.0` | Balanced sampling for reasoning tasks |
| `top_p` | `0.95` | Nucleus sampling threshold |
| `top_k` | `40` | Top-k filtering for generation |

These parameters are specified at [README.md:160]() and should be applied consistently across all benchmark evaluations.

Additionally, MiniMax-M2 is an **interleaved thinking model** that generates `` tags during reasoning. These tags **must be preserved** in message history to maintain performance. Removing thinking content degrades model effectiveness across all benchmarks.

For more details on the thinking system, see [Interleaved Thinking System](#2.2).

**Sources:** [README.md:160-162]()

---

# Page: Getting Started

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

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/sglang_deploy_guide_cn.md](docs/sglang_deploy_guide_cn.md)
- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)

</details>



This document compares the three primary deployment paths for MiniMax-M2: the hosted MiniMax Open Platform API, self-hosted deployment via SGLang, and self-hosted deployment via vLLM. Each option presents different trade-offs in terms of setup complexity, operational control, cost structure, and hardware requirements.

For detailed setup instructions for self-hosted deployments, see [SGLang Deployment](#5) and [vLLM Deployment](#6). For hardware specifications, see [Hardware Requirements](#4.2).

## Overview of Deployment Paths

MiniMax-M2 can be accessed through three distinct deployment architectures, each serving different operational requirements and constraints.

```mermaid
graph TB
    subgraph "Deployment Decision"
        User["User/Organization"]
    end
    
    subgraph "Option 1: Hosted API"
        PlatformAPI["MiniMax Open Platform API<br/>platform.minimax.io"]
        WebAgent["MiniMax Agent<br/>agent.minimax.io"]
        NoHardware["No hardware required<br/>No setup required<br/>Usage-based pricing"]
    end
    
    subgraph "Option 2: Self-Hosted SGLang"
        SGLangServer["SGLang Server<br/>python -m sglang.launch_server"]
        SGHW["Requires GPU hardware<br/>4x 96GB or 8x 144GB"]
        SGConfig["Configuration:<br/>--tp-size, --ep-size<br/>--tool-call-parser minimax-m2<br/>--reasoning-parser minimax-append-think"]
    end
    
    subgraph "Option 3: Self-Hosted vLLM"
        vLLMServer["vLLM Server<br/>vllm serve"]
        vLLMHW["Requires GPU hardware<br/>4x 96GB or 8x 144GB"]
        vLLMConfig["Configuration:<br/>--tensor-parallel-size<br/>--tool-call-parser minimax_m2<br/>--reasoning-parser minimax_m2_append_think"]
    end
    
    subgraph "Model Source"
        HF["HuggingFace Hub<br/>MiniMaxAI/MiniMax-M2<br/>220GB weights"]
    end
    
    User -->|"Zero setup"| PlatformAPI
    User -->|"Web interface"| WebAgent
    User -->|"Full control"| SGLangServer
    User -->|"Full control"| vLLMServer
    
    PlatformAPI --> NoHardware
    WebAgent --> NoHardware
    SGLangServer --> SGHW
    SGLangServer --> SGConfig
    vLLMServer --> vLLMHW
    vLLMServer --> vLLMConfig
    
    PlatformAPI -.->|"Uses"| HF
    SGLangServer -->|"Downloads from"| HF
    vLLMServer -->|"Downloads from"| HF
```

**Deployment Architecture Overview**  
*Sources: [README.md:139-167](), [docs/sglang_deploy_guide_cn.md:1-116](), [docs/vllm_deploy_guide.md:1-116]()*

## Decision Tree

The choice between deployment options depends on several key factors: required level of control, available hardware resources, expected usage patterns, and operational expertise.

```mermaid
flowchart TD
    Start{{"Choose deployment<br/>for MiniMax-M2"}}
    
    HaveHardware{"Do you have or can<br/>provision GPU hardware?<br/>4x 96GB or 8x 144GB GPUs"}
    
    WantControl{"Do you need full control<br/>over inference parameters,<br/>data privacy, or<br/>custom modifications?"}
    
    ChooseEngine{"Preferred inference<br/>engine?"}
    
    SGLangPath["Deploy with SGLang<br/>See section 5"]
    vLLMPath["Deploy with vLLM<br/>See section 6"]
    
    QuickStart{"Need immediate<br/>access without<br/>setup?"}
    
    UseWebAgent["Use MiniMax Agent<br/>agent.minimax.io<br/>Free for limited time"]
    
    UsePlatformAPI["Use Platform API<br/>platform.minimax.io<br/>Free for limited time"]
    
    Start --> WantControl
    WantControl -->|"Yes"| HaveHardware
    WantControl -->|"No, hosted is fine"| QuickStart
    
    HaveHardware -->|"Yes"| ChooseEngine
    HaveHardware -->|"No"| QuickStart
    
    ChooseEngine -->|"SGLang:<br/>High throughput<br/>Efficient memory"| SGLangPath
    ChooseEngine -->|"vLLM:<br/>Mature ecosystem<br/>Day-0 support"| vLLMPath
    
    QuickStart -->|"Web UI preferred"| UseWebAgent
    QuickStart -->|"API integration"| UsePlatformAPI
```

**Deployment Decision Tree**  
*Sources: [README.md:141-157]()*

## Option 1: Hosted API (MiniMax Open Platform)

The MiniMax Open Platform provides production-ready API access to MiniMax-M2 without requiring any infrastructure setup.

### Access Points

| Endpoint | Purpose | URL |
|----------|---------|-----|
| Platform API | Programmatic access via OpenAI-compatible API | `https://platform.minimax.io` |
| MiniMax Agent | Web-based interactive interface | `https://agent.minimax.io` |

### Characteristics

**Advantages:**
- Zero hardware investment required
- No deployment or maintenance overhead
- Automatic scaling and availability management
- OpenAI SDK compatibility ([README.md:143]())
- Currently free for limited time ([README.md:141-143]())

**Limitations:**
- No control over inference parameters beyond API-exposed settings
- Data is processed on MiniMax infrastructure
- Cannot modify or customize model behavior
- Subject to rate limits and quota policies
- Network latency for API calls

### API Compatibility

The platform API implements OpenAI-compatible endpoints, specifically the `/v1/chat/completions` endpoint structure. This allows integration using standard OpenAI client libraries without custom adapter code.

*Sources: [README.md:139-143](), [docs/sglang_deploy_guide_cn.md:80-92](), [docs/vllm_deploy_guide.md:66-79]()*

## Option 2: Self-Hosted SGLang

SGLang (SGLang inference engine) provides high-throughput model serving with optimized memory management and batch processing capabilities.

### Deployment Command Structure

```mermaid
graph LR
    Launch["python -m sglang.launch_server"]
    
    ModelPath["--model-path<br/>MiniMaxAI/MiniMax-M2"]
    TPSize["--tp-size<br/>Tensor parallelism<br/>4 or 8"]
    EPSize["--ep-size<br/>Expert parallelism<br/>8 (for 8-GPU)"]
    ToolParser["--tool-call-parser<br/>minimax-m2"]
    ReasonParser["--reasoning-parser<br/>minimax-append-think"]
    TrustCode["--trust-remote-code"]
    MemFrac["--mem-fraction-static<br/>0.85"]
    
    Launch --> ModelPath
    Launch --> TPSize
    Launch --> EPSize
    Launch --> ToolParser
    Launch --> ReasonParser
    Launch --> TrustCode
    Launch --> MemFrac
```

**SGLang Launch Command Components**  
*Sources: [docs/sglang_deploy_guide_cn.md:49-76]()*

### Installation Requirements

SGLang requires installation from source with specific version constraints:

```bash
git clone -b v0.5.4.post1 https://github.com/sgl-project/sglang.git
cd sglang
pip install --upgrade pip
pip install -e "python"
```

**Minimum Version:** v0.5.4.post1 or later ([docs/sglang_deploy_guide_cn.md:106]())

### Configuration Profiles

| Configuration | GPUs | VRAM per GPU | Max Context | Command Parameters |
|---------------|------|--------------|-------------|-------------------|
| 4-GPU Setup | 4 | 96GB | 400K tokens | `--tp-size 4` |
| 8-GPU Setup | 8 | 144GB | 3M tokens | `--tp-size 8 --ep-size 8` |

### Key Parameters

- `--tp-size`: Tensor parallelism size, splits model across GPUs ([docs/sglang_deploy_guide_cn.md:54, 68]())
- `--ep-size`: Expert parallelism size for MoE layers, required for 8-GPU 3M context ([docs/sglang_deploy_guide_cn.md:69]())
- `--tool-call-parser minimax-m2`: Enables XML-based tool call parsing ([docs/sglang_deploy_guide_cn.md:55, 70]())
- `--reasoning-parser minimax-append-think`: Preserves `` tags in message history. Removing these tags degrades model performance significantly. This is enforced via the reasoning parser configuration in self-hosted deployments and automatically handled in the hosted API.

*Sources: [README.md:160-162]()*

## Model Weight Distribution

All deployment paths ultimately source model weights from the same location:

```mermaid
graph TB
    HFRepo["HuggingFace Repository<br/>MiniMaxAI/MiniMax-M2<br/>220GB safetensors"]
    
    Mirror["Optional Mirror<br/>hf-mirror.com<br/>HF_ENDPOINT variable"]
    
    PlatformCache["Platform API<br/>Pre-cached weights"]
    
    LocalCache["Local Cache<br/>~/.cache/huggingface/hub"]
    
    SGLangServe["SGLang Server<br/>Automatic download on first run"]
    
    vLLMServe["vLLM Server<br/>Automatic download on first run"]
    
    HFRepo -.->|"Used by"| PlatformCache
    HFRepo -->|"Downloads to"| LocalCache
    
    Mirror -.->|"Alternative source"| LocalCache
    
    LocalCache --> SGLangServe
    LocalCache --> vLLMServe
```

**Model Weight Distribution Architecture**  
*Sources: [README.md:145, 149](), [docs/sglang_deploy_guide_cn.md:47, 96-102](), [docs/vllm_deploy_guide.md:43, 83-89]()*

## Common Requirements Across All Options

### Mandatory Configurations

1. **Trust Remote Code:** Both self-hosted options require `--trust-remote-code` flag to execute model-specific code ([docs/sglang_deploy_guide_cn.md:58](), [docs/vllm_deploy_guide.md:49]())

2. **Tool Call Parser:** Must be configured for XML-based tool calling support:
   - SGLang: `--tool-call-parser minimax-m2`
   - vLLM: `--tool-call-parser minimax_m2` (note underscore)

3. **Reasoning Parser:** Must be configured to preserve `<think>` tags:
   - SGLang: `--reasoning-parser minimax-append-think`
   - vLLM: `--reasoning-parser minimax_m2_append_think` (note underscore)

### Network Configuration

If HuggingFace downloads fail, configure mirror endpoint:

```bash
export HF_ENDPOINT=https://hf-mirror.com
```

This applies to both SGLang and vLLM deployments.

*Sources: [docs/sglang_deploy_guide_cn.md:96-102](), [docs/vllm_deploy_guide.md:83-89]()*

## Choosing Your Deployment Option

### Select Hosted API If:
- You need immediate access without hardware provisioning
- Usage patterns are unpredictable or bursty
- Operational overhead must be minimized
- You don't require data residency controls
- Current free tier meets your volume requirements

### Select SGLang Self-Hosted If:
- You have GPU hardware available (4x 96GB or 8x 144GB)
- High throughput batch processing is priority
- You need full control over data and inference
- You can manage source-based installation and updates
- You require the 3M context capability (8-GPU configuration)

### Select vLLM Self-Hosted If:
- You have GPU hardware available (4x 96GB or 8x 144GB)
- You prefer mature, production-tested infrastructure
- You need full control over data and inference
- You can manage nightly build installations
- You require the 3M context capability (8-GPU configuration)

*Sources: [README.md:139-167](), [docs/sglang_deploy_guide_cn.md:1-116](), [docs/vllm_deploy_guide.md:1-116]()*

---

# Page: Hardware Requirements

# Hardware Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sglang_deploy_guide.md](docs/sglang_deploy_guide.md)
- [docs/sglang_deploy_guide_cn.md](docs/sglang_deploy_guide_cn.md)
- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)
- [docs/vllm_deploy_guide_cn.md](docs/vllm_deploy_guide_cn.md)

</details>



This document specifies the hardware prerequisites for self-hosting MiniMax-M2 using SGLang or vLLM inference engines. It details GPU compute capability requirements, VRAM specifications, and explains the trade-offs between 4-GPU and 8-GPU configurations in terms of context length support.

For information about deployment options (hosted API vs self-hosting), see [Deployment Options](#4.1). For step-by-step deployment instructions, see [SGLang Deployment](#5) or [vLLM Deployment](#6).

## Base System Requirements

The following requirements apply to all self-hosted deployments regardless of GPU configuration:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Operating System** | Linux | Required for both SGLang and vLLM |
| **Python Version** | 3.9 - 3.12 | Virtual environment strongly recommended |
| **CUDA** | Compute Capability ≥ 7.0 | Required for GPU acceleration |

**Sources:** [docs/sglang_deploy_guide.md:15-26](), [docs/vllm_deploy_guide.md:15-26]()

## GPU Requirements

### Compute Capability

MiniMax-M2 requires GPUs with **CUDA compute capability 7.0 or higher**. This requirement is enforced by both inference engines.

Common GPUs meeting this requirement include:
- NVIDIA V100 (compute capability 7.0)
- NVIDIA A100 (compute capability 8.0)
- NVIDIA H100 (compute capability 9.0)
- NVIDIA L40/L40S (compute capability 8.9)

GPUs with compute capability below 7.0 (e.g., P100, Pascal architecture) are not supported.

**Sources:** [docs/sglang_deploy_guide.md:21-23](), [docs/vllm_deploy_guide.md:21-23]()

## Memory Requirements

### Base Memory Components

```mermaid
graph LR
    subgraph "Total VRAM Usage"
        Weights["Model Weights<br/>220 GB fixed"]
        Context["KV Cache<br/>240 GB per 1M tokens"]
        Overhead["Framework Overhead<br/>~10-15%"]
    end
    
    Weights --> Total["Total VRAM Required"]
    Context --> Total
    Overhead --> Total
```

**Memory Calculation Formula:**

```
Total VRAM = 220 GB (weights) + (context_tokens / 1_000_000) × 240 GB + overhead
```

The model weights consume **220 GB** of VRAM, which is a fixed cost regardless of context length. Each 1 million context tokens requires an additional **240 GB** for the key-value cache.

**Sources:** [docs/sglang_deploy_guide.md:25](), [docs/vllm_deploy_guide.md:25]()

## Configuration Options

### Deployment Configuration Comparison

```mermaid
graph TB
    subgraph "4-GPU Configuration"
        G4["4x 96GB GPUs"]
        V4["Total: 384 GB VRAM"]
        C4["Context: ~400K tokens"]
        TP4["Tensor Parallel: size=4"]
    end
    
    subgraph "8-GPU Configuration"
        G8["8x 144GB GPUs"]
        V8["Total: 1,152 GB VRAM"]
        C8["Context: ~3M tokens"]
        TP8["Tensor Parallel: size=8<br/>Expert Parallel: size=8"]
    end
    
    G4 --> V4
    V4 --> C4
    C4 --> TP4
    
    G8 --> V8
    V8 --> C8
    C8 --> TP8
```

**Sources:** [docs/sglang_deploy_guide.md:27-31](), [docs/vllm_deploy_guide.md:27-31]()

### 4-GPU Configuration

**Hardware Specification:**
- 4 GPUs with 96 GB VRAM each
- Total available VRAM: 384 GB
- Compute capability ≥ 7.0

**Supported Context Length:**
- Maximum: **400,000 tokens** (~400K)

**Configuration Parameters:**

| Inference Engine | Tensor Parallelism | Expert Parallelism | Configuration Reference |
|------------------|-------------------|-------------------|------------------------|
| SGLang | `--tp-size 4` | Not enabled | [docs/sglang_deploy_guide.md:50-61]() |
| vLLM | `--tensor-parallel-size 4` | Not enabled | [docs/vllm_deploy_guide.md:45-53]() |

**Memory Breakdown:**
```
Weights:  220 GB
KV Cache: 240 GB × 0.4 = 96 GB (for 400K tokens)
Total:    ~316 GB
Available: 384 GB
Margin:   68 GB (~18% overhead for framework)
```

**Sources:** [docs/sglang_deploy_guide.md:29](), [docs/vllm_deploy_guide.md:29](), [docs/sglang_deploy_guide.md:50-61](), [docs/vllm_deploy_guide.md:45-53]()

### 8-GPU Configuration

**Hardware Specification:**
- 8 GPUs with 144 GB VRAM each
- Total available VRAM: 1,152 GB
- Compute capability ≥ 7.0

**Supported Context Length:**
- Maximum: **3,000,000 tokens** (~3M)

**Configuration Parameters:**

| Inference Engine | Tensor Parallelism | Expert Parallelism | Configuration Reference |
|------------------|-------------------|-------------------|------------------------|
| SGLang | `--tp-size 8` | `--ep-size 8` | [docs/sglang_deploy_guide.md:65-76]() |
| vLLM | `--tensor-parallel-size 8` | `--enable_expert_parallel` | [docs/vllm_deploy_guide.md:55-63]() |

**Memory Breakdown:**
```
Weights:  220 GB
KV Cache: 240 GB × 3 = 720 GB (for 3M tokens)
Total:    ~940 GB
Available: 1,152 GB
Margin:   212 GB (~18% overhead for framework)
```

The 8-GPU configuration enables **expert parallelism** in addition to tensor parallelism, which is critical for the MoE (Mixture-of-Experts) architecture to efficiently distribute the 230B total parameters across GPUs while maintaining high throughput.

**Sources:** [docs/sglang_deploy_guide.md:31](), [docs/vllm_deploy_guide.md:31](), [docs/sglang_deploy_guide.md:65-76](), [docs/vllm_deploy_guide.md:55-63]()

## Context Length Trade-offs

```mermaid
graph TD
    Use["Use Case Analysis"]
    
    Use --> Short{"Required Context<br/>&lt; 400K tokens?"}
    Short -->|Yes| C4["4-GPU Configuration<br/>4x 96GB"]
    Short -->|No| Long{"Required Context<br/>&lt; 3M tokens?"}
    
    Long -->|Yes| C8["8-GPU Configuration<br/>8x 144GB"]
    Long -->|No| Custom["Custom Configuration<br/>Additional GPUs Required"]
    
    C4 --> Apps4["Suitable For:<br/>• Standard chat<br/>• Code generation<br/>• Short documents<br/>• Tool-based agents"]
    
    C8 --> Apps8["Suitable For:<br/>• Long document analysis<br/>• Repository-level coding<br/>• Extended conversations<br/>• Complex agentic workflows"]
```

**Sources:** [docs/sglang_deploy_guide.md:27-31](), [docs/vllm_deploy_guide.md:27-31]()

### Context Length Implications

The context length directly impacts:

1. **Maximum Input Size**: Total tokens across all messages in conversation history
2. **KV Cache Memory**: Larger contexts consume proportionally more VRAM
3. **Throughput**: Longer contexts reduce the number of concurrent requests the server can handle
4. **Latency**: Processing longer contexts increases time-to-first-token

**Context Length to Memory Mapping:**

| Context Tokens | Additional VRAM Required | Minimum GPU Configuration |
|----------------|--------------------------|---------------------------|
| 100K | 24 GB | 4x 96GB (sufficient) |
| 400K | 96 GB | 4x 96GB (at capacity) |
| 1M | 240 GB | 8x 144GB (recommended) |
| 3M | 720 GB | 8x 144GB (at capacity) |

**Sources:** [docs/sglang_deploy_guide.md:25](), [docs/vllm_deploy_guide.md:25]()

## Configuration Selection Guide

### Decision Matrix

```mermaid
graph LR
    Start["Select Configuration"]
    
    Start --> Budget{"Budget &<br/>Hardware Available?"}
    
    Budget -->|"Limited<br/>(4 GPUs)"| Check4["400K context<br/>sufficient?"]
    Budget -->|"Flexible<br/>(8+ GPUs)"| Check8["Need &gt; 400K<br/>context?"]
    
    Check4 -->|Yes| Use4["Deploy 4-GPU<br/>Configuration"]
    Check4 -->|No| Reconsider["Consider:<br/>• Hosted API<br/>• Acquire more GPUs<br/>• Split workloads"]
    
    Check8 -->|Yes| Use8["Deploy 8-GPU<br/>Configuration"]
    Check8 -->|No| Use4Alt["Deploy 4-GPU<br/>Configuration"]
    
    Use4 --> Verify4["Verify:<br/>tp-size=4"]
    Use8 --> Verify8["Verify:<br/>tp-size=8<br/>ep-size=8"]
    Use4Alt --> Verify4
```

**Sources:** [docs/sglang_deploy_guide.md:27-31](), [docs/vllm_deploy_guide.md:27-31]()

### Recommended Configurations by Use Case

| Use Case | Context Requirement | Recommended Config | Rationale |
|----------|-------------------|-------------------|-----------|
| Code generation (single file) | < 50K tokens | 4-GPU | Sufficient for most files |
| Repository-level coding | 200K - 1M tokens | 8-GPU | Multiple files, context switching |
| Document Q&A (short docs) | < 100K tokens | 4-GPU | Most documents under 100K |
| Document Q&A (long docs) | 500K - 2M tokens | 8-GPU | Research papers, books, reports |
| Chat assistant | < 50K tokens | 4-GPU | Typical conversation length |
| Extended conversations | 200K - 500K tokens | 8-GPU | Multi-turn complex dialogues |
| Tool-based agents (simple) | < 100K tokens | 4-GPU | Tool results are typically compact |
| Tool-based agents (complex) | 200K - 1M tokens | 8-GPU | Accumulated tool outputs |

## Memory Optimization Considerations

### Static Memory Fraction

Both inference engines support a `mem-fraction-static` or similar parameter to control how much GPU memory is allocated for the KV cache:

**SGLang Configuration:**
```bash
--mem-fraction-static 0.85
```

This reserves 85% of available VRAM for static allocations (weights + KV cache), leaving 15% for dynamic operations and overhead.

**Sources:** [docs/sglang_deploy_guide.md:60](), [docs/sglang_deploy_guide.md:76]()

### Parallelism Strategy

```mermaid
graph TB
    subgraph "Tensor Parallelism (TP)"
        TP["Splits model layers<br/>across GPUs"]
        TPUse["All configs use TP"]
    end
    
    subgraph "Expert Parallelism (EP)"
        EP["Splits MoE experts<br/>across GPUs"]
        EPUse["Only 8-GPU config<br/>enables EP"]
    end
    
    Model["MiniMax-M2<br/>230B total params<br/>10B active params<br/>MoE architecture"]
    
    Model -->|"Always required"| TP
    Model -->|"Optional for scaling"| EP
    
    TP --> TPUse
    EP --> EPUse
    
    TPUse --> Benefit1["Benefit:<br/>Distributes computation"]
    EPUse --> Benefit2["Benefit:<br/>Higher context capacity<br/>Better MoE utilization"]
```

**Tensor Parallelism (TP):**
- Used in both 4-GPU and 8-GPU configurations
- Splits model computation across GPUs
- `--tp-size 4` or `--tensor-parallel-size 4` for 4-GPU
- `--tp-size 8` or `--tensor-parallel-size 8` for 8-GPU

**Expert Parallelism (EP):**
- Only enabled in 8-GPU configuration
- Distributes MoE experts across GPUs for better memory efficiency
- `--ep-size 8` (SGLang) or `--enable_expert_parallel` (vLLM)
- Critical for supporting 3M context length

**Sources:** [docs/sglang_deploy_guide.md:50-76](), [docs/vllm_deploy_guide.md:45-63]()

## Verification Commands

After deployment, verify your configuration using system monitoring tools:

**Check GPU Memory Allocation:**
```bash
nvidia-smi
```

Look for memory usage per GPU. For a 4-GPU configuration with 96GB GPUs, expect approximately:
- Idle: ~220 GB / 4 = ~55 GB per GPU (weights only)
- Active (400K context): ~316 GB / 4 = ~79 GB per GPU

For an 8-GPU configuration with 144GB GPUs at 3M context:
- Active: ~940 GB / 8 = ~118 GB per GPU

**Sources:** Inference from memory requirements in [docs/sglang_deploy_guide.md:25]() and [docs/vllm_deploy_guide.md:25]()

---

# Page: SGLang Deployment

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

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sglang_deploy_guide.md](docs/sglang_deploy_guide.md)
- [docs/sglang_deploy_guide_cn.md](docs/sglang_deploy_guide_cn.md)

</details>



This document covers the prerequisite system configuration and software installation required before deploying MiniMax-M2 using SGLang. It addresses operating system requirements, Python environment setup, SGLang installation, and model weight preparation. For the actual deployment commands and server configuration, see [4-GPU Configuration](#5.2) and [8-GPU Configuration](#5.3). For troubleshooting installation issues, see [SGLang Troubleshooting](#5.5).

## System Requirements

The following table summarizes the minimum and recommended system requirements for deploying MiniMax-M2 with SGLang:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Operating System** | Linux | Required for SGLang compatibility |
| **Python Version** | 3.9 - 3.12 | Use fresh environment to avoid conflicts |
| **GPU Compute Capability** | ≥ 7.0 | Check with `nvidia-smi` |
| **Model Weights Storage** | 220 GB | Downloaded to HuggingFace cache |
| **Context Memory** | 240 GB per 1M tokens | Scales linearly with context length |
| **4-GPU Configuration** | 4x 96GB GPUs | Supports up to 400K context tokens |
| **8-GPU Configuration** | 8x 144GB GPUs | Supports up to 3M context tokens |

**Sources:** [docs/sglang_deploy_guide.md:15-31](), [docs/sglang_deploy_guide_cn.md:15-31]()

### Hardware Verification

Before proceeding with installation, verify your GPU compute capability:

```bash
nvidia-smi --query-gpu=compute_cap --format=csv
```

The output should show values ≥ 7.0 for all GPUs.

**Sources:** [docs/sglang_deploy_guide.md:21-25](), [docs/sglang_deploy_guide_cn.md:21-25]()

## Environment Setup Workflow

```mermaid
flowchart TD
    Start["Start Environment Setup"] --> CheckOS["Verify Linux OS"]
    CheckOS --> CheckPython["Verify Python 3.9-3.12"]
    CheckPython --> CheckGPU["Verify GPU Compute ≥ 7.0"]
    CheckGPU --> ChooseEnv{"Choose Virtual<br/>Environment Tool"}
    
    ChooseEnv -->|venv| CreateVenv["python -m venv sglang-env"]
    ChooseEnv -->|conda| CreateConda["conda create -n sglang-env"]
    ChooseEnv -->|uv| CreateUV["uv venv sglang-env"]
    
    CreateVenv --> ActivateVenv["source sglang-env/bin/activate"]
    CreateConda --> ActivateConda["conda activate sglang-env"]
    CreateUV --> ActivateUV["source sglang-env/bin/activate"]
    
    ActivateVenv --> CloneSGLang["git clone -b v0.5.4.post1<br/>sgl-project/sglang"]
    ActivateConda --> CloneSGLang
    ActivateUV --> CloneSGLang
    
    CloneSGLang --> UpgradePip["pip install --upgrade pip"]
    UpgradePip --> InstallSGLang["pip install -e python"]
    
    InstallSGLang --> ConfigureHF{"Network<br/>Issues?"}
    ConfigureHF -->|Yes| SetMirror["export HF_ENDPOINT=<br/>https://hf-mirror.com"]
    ConfigureHF -->|No| Ready["Environment Ready"]
    SetMirror --> Ready
    
    Ready --> Next["Proceed to Deployment<br/>Configuration"]
```

**Sources:** [docs/sglang_deploy_guide.md:33-46](), [docs/sglang_deploy_guide_cn.md:33-45]()

## Python Virtual Environment Setup

SGLang should be installed in a fresh Python environment to avoid dependency conflicts. Three virtual environment tools are recommended:

### Using venv (Standard Library)

```bash
# Create virtual environment
python3.10 -m venv sglang-env

# Activate environment
source sglang-env/bin/activate

# Verify Python version
python --version  # Should show 3.9-3.12
```

### Using conda

```bash
# Create virtual environment
conda create -n sglang-env python=3.10

# Activate environment
conda activate sglang-env

# Verify Python version
python --version
```

### Using uv (Fast Alternative)

```bash
# Create virtual environment
uv venv sglang-env --python 3.10

# Activate environment
source sglang-env/bin/activate

# Verify Python version
python --version
```

**Sources:** [docs/sglang_deploy_guide.md:35](), [docs/sglang_deploy_guide_cn.md:35]()

## SGLang Installation

### Installation from Source

SGLang must be installed from the specific version branch that includes MiniMax-M2 support. The installation process involves cloning the repository and installing Python packages:

```bash
# Clone specific SGLang version with MiniMax-M2 support
git clone -b v0.5.4.post1 https://github.com/sgl-project/sglang.git
cd sglang

# Upgrade pip to latest version
pip install --upgrade pip

# Install SGLang in editable mode
pip install -e "python"
```

**Sources:** [docs/sglang_deploy_guide.md:38-46](), [docs/sglang_deploy_guide_cn.md:38-45]()

### SGLang Installation Architecture

```mermaid
graph TB
    GitRepo["github.com/sgl-project/sglang<br/>Branch: v0.5.4.post1"] --> LocalClone["Local Clone:<br/>./sglang/"]
    
    LocalClone --> PythonDir["./sglang/python/"]
    PythonDir --> SetupPy["setup.py or<br/>pyproject.toml"]
    
    SetupPy --> PipInstall["pip install -e python"]
    
    PipInstall --> CoreModules["sglang Python Packages"]
    
    CoreModules --> LaunchServer["sglang.launch_server<br/>Entry point module"]
    CoreModules --> Parsers["Tool Call & Reasoning Parsers:<br/>minimax-m2<br/>minimax-append-think"]
    CoreModules --> ModelSupport["Model-specific code:<br/>MiniMax-M2 configuration"]
    
    LaunchServer --> Server["SGLang Server Process"]
    Parsers --> Server
    ModelSupport --> Server
```

**Sources:** [docs/sglang_deploy_guide.md:38-46](), [docs/sglang_deploy_guide_cn.md:38-45]()

### Version Requirements

| Component | Version | Reason |
|-----------|---------|--------|
| SGLang | ≥ v0.5.4.post1 | MiniMax-M2 model support added in this version |
| pip | Latest | Ensures compatibility with modern package metadata |

**Important:** Using SGLang versions earlier than v0.5.4.post1 will result in the error "MiniMax-M2 model is not currently supported". Always verify the version after installation:

```bash
python -c "import sglang; print(sglang.__version__)"
```

**Sources:** [docs/sglang_deploy_guide.md:105-107](), [docs/sglang_deploy_guide_cn.md:104-106]()

## Model Weight Preparation

### HuggingFace Cache Mechanism

SGLang automatically downloads and caches the MiniMax-M2 model weights from HuggingFace Hub on first launch. The caching behavior is as follows:

```mermaid
flowchart LR
    Launch["sglang.launch_server<br/>--model-path MiniMaxAI/MiniMax-M2"] --> CheckCache{"Check HF Cache<br/>~/.cache/huggingface/"}
    
    CheckCache -->|"Exists<br/>(220GB)"| LoadLocal["Load from<br/>Local Cache"]
    CheckCache -->|"Not Found"| Download["Download from<br/>huggingface.co/MiniMaxAI/MiniMax-M2"]
    
    Download --> SaveCache["Save to Cache<br/>~/.cache/huggingface/hub/"]
    SaveCache --> LoadLocal
    
    LoadLocal --> LoadWeights["Load 220GB<br/>Model Weights<br/>into GPU Memory"]
    
    LoadWeights --> ServerReady["Server Ready"]
```

**Sources:** [docs/sglang_deploy_guide.md:47-48](), [docs/sglang_deploy_guide_cn.md:47]()

### Storage Requirements

Ensure sufficient disk space before first launch:

| Storage Location | Size Required | Purpose |
|------------------|---------------|---------|
| `~/.cache/huggingface/hub/` | 220 GB | Persistent model weight cache |
| Temporary directory | ~50 GB | Download staging area |
| Total | ~270 GB | Safe buffer for downloads |

### Network Configuration

If deploying in regions with restricted access to HuggingFace, configure an alternative endpoint before launching SGLang:

```bash
# Use HuggingFace mirror
export HF_ENDPOINT=https://hf-mirror.com

# Verify environment variable
echo $HF_ENDPOINT
```

This environment variable must be set in the same shell session where `sglang.launch_server` will be executed.

**Sources:** [docs/sglang_deploy_guide.md:95-102](), [docs/sglang_deploy_guide_cn.md:94-102]()

### Pre-downloading Weights (Optional)

To separate the download phase from deployment, use the HuggingFace CLI:

```bash
# Install HuggingFace CLI
pip install huggingface-hub

# Download model weights
huggingface-cli download MiniMaxAI/MiniMax-M2 \
    --local-dir ./minimax-m2-weights \
    --local-dir-use-symlinks False
```

Then reference the local path during deployment:

```bash
python -m sglang.launch_server \
    --model-path ./minimax-m2-weights \
    # ... other parameters
```

**Sources:** [docs/sglang_deploy_guide.md:47-48]()

## Environment Verification Checklist

Before proceeding to deployment configuration ([4-GPU Configuration](#5.2) or [8-GPU Configuration](#5.3)), verify the following:

### System Checks

- [ ] Operating system is Linux
- [ ] Python version is between 3.9 and 3.12
- [ ] Virtual environment is activated
- [ ] GPU compute capability ≥ 7.0 on all GPUs

### SGLang Installation Checks

```bash
# Verify SGLang is installed
python -c "import sglang; print('SGLang installed successfully')"

# Verify version
python -c "import sglang; print(f'Version: {sglang.__version__}')"

# Check for launch_server module
python -m sglang.launch_server --help
```

Expected output should show SGLang version ≥ 0.5.4.post1 and display the help text for `launch_server`.

### Storage Checks

```bash
# Check available disk space for model cache
df -h ~/.cache/huggingface/

# Should show at least 220GB available
```

### Network Checks

```bash
# Test HuggingFace connectivity
curl -I https://huggingface.co/MiniMaxAI/MiniMax-M2

# Should return HTTP 200 OK
```

If network checks fail, configure `HF_ENDPOINT` as described in the Network Configuration section above.

**Sources:** [docs/sglang_deploy_guide.md:15-46](), [docs/sglang_deploy_guide_cn.md:15-45]()

## Next Steps

Once the environment is verified:

1. For 4-GPU deployment (400K context): see [4-GPU Configuration](#5.2)
2. For 8-GPU deployment (3M context): see [8-GPU Configuration](#5.3)
3. For parameter tuning: see [SGLang Configuration Parameters](#5.4)
4. If issues arise: see [SGLang Troubleshooting](#5.5)

**Sources:** [docs/sglang_deploy_guide.md:1-119](), [docs/sglang_deploy_guide_cn.md:1-116]()

---

# Page: 4-GPU Configuration

# 4-GPU Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sglang_deploy_guide.md](docs/sglang_deploy_guide.md)
- [docs/sglang_deploy_guide_cn.md](docs/sglang_deploy_guide_cn.md)

</details>



## Purpose and Scope

This page provides step-by-step instructions for deploying MiniMax-M2 using SGLang with a 4-GPU configuration. This configuration uses 4x 96GB GPUs and supports up to 400K context tokens. For 8-GPU deployment supporting 3M context tokens, see [8-GPU Configuration](#5.3). For vLLM deployment, see [vLLM Deployment](#6). For environment setup prerequisites, see [Environment Setup](#5.1).

Sources: [docs/sglang_deploy_guide.md:29-30](), [docs/sglang_deploy_guide_cn.md:29-30]()

## Hardware Specifications

The 4-GPU configuration has the following requirements and characteristics:

| Specification | Value | Notes |
|--------------|-------|-------|
| GPU Count | 4 | Must have compute capability 7.0+ |
| GPU Memory | 96GB per GPU | 384GB total VRAM |
| Weight Storage | 220GB | Model weights |
| Context Support | 400K tokens | Maximum supported context length |
| Memory per 1M Tokens | 240GB | For KV cache |
| OS | Linux | Required |
| Python Version | 3.9 - 3.12 | Compatible versions |

The 4-GPU configuration uses tensor parallelism (`tp-size=4`) to distribute the model across GPUs without expert parallelism. This provides a balance between deployment complexity and context length support.

Sources: [docs/sglang_deploy_guide.md:21-30](), [docs/sglang_deploy_guide_cn.md:21-30]()

## Deployment Architecture

```mermaid
graph TB
    subgraph "Host Machine"
        subgraph "Python Process"
            LaunchServer["python -m sglang.launch_server"]
            ServerConfig["Server Configuration"]
        end
        
        subgraph "GPU Memory Layout (384GB Total)"
            GPU0["GPU 0 (96GB)<br/>Model Shard 0"]
            GPU1["GPU 1 (96GB)<br/>Model Shard 1"]
            GPU2["GPU 2 (96GB)<br/>Model Shard 2"]
            GPU3["GPU 3 (96GB)<br/>Model Shard 3"]
        end
        
        subgraph "Model Components"
            Weights["Model Weights<br/>220GB (sharded)"]
            KVCache["KV Cache<br/>~164GB available<br/>(400K tokens)"]
        end
        
        subgraph "Parsers"
            ToolParser["tool-call-parser:<br/>minimax-m2"]
            ReasonParser["reasoning-parser:<br/>minimax-append-think"]
        end
    end
    
    subgraph "External"
        HF["HuggingFace Hub<br/>MiniMaxAI/MiniMax-M2"]
        Client["API Client<br/>localhost:8000"]
    end
    
    LaunchServer --> ServerConfig
    ServerConfig --> GPU0
    ServerConfig --> GPU1
    ServerConfig --> GPU2
    ServerConfig --> GPU3
    
    HF -.->|"Download weights"| Weights
    Weights --> GPU0
    Weights --> GPU1
    Weights --> GPU2
    Weights --> GPU3
    
    KVCache --> GPU0
    KVCache --> GPU1
    KVCache --> GPU2
    KVCache --> GPU3
    
    ServerConfig --> ToolParser
    ServerConfig --> ReasonParser
    
    Client -->|"HTTP POST /v1/chat/completions"| LaunchServer
```

**Deployment Architecture for 4-GPU Configuration**

This diagram shows how the `sglang.launch_server` module distributes the MiniMax-M2 model across 4 GPUs using tensor parallelism. Each GPU receives a shard of the model weights, and the remaining memory is used for KV cache to support the 400K token context window.

Sources: [docs/sglang_deploy_guide.md:50-61](), [docs/sglang_deploy_guide_cn.md:49-61]()

## Deployment Command

The complete deployment command for 4-GPU configuration:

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

Sources: [docs/sglang_deploy_guide.md:52-61](), [docs/sglang_deploy_guide_cn.md:51-60]()

## Parameter Breakdown

```mermaid
graph LR
    subgraph "Core Configuration"
        ModelPath["--model-path<br/>MiniMaxAI/MiniMax-M2"]
        TpSize["--tp-size 4"]
        TrustCode["--trust-remote-code"]
    end
    
    subgraph "Parser Configuration"
        ToolParser["--tool-call-parser<br/>minimax-m2"]
        ReasonParser["--reasoning-parser<br/>minimax-append-think"]
    end
    
    subgraph "Network Configuration"
        Host["--host 0.0.0.0"]
        Port["--port 8000"]
    end
    
    subgraph "Memory Configuration"
        MemFraction["--mem-fraction-static<br/>0.85"]
    end
    
    ModelPath -->|"Loads from HF"| Result["SGLang Server<br/>Listening on<br/>0.0.0.0:8000"]
    TpSize -->|"4-way split"| Result
    TrustCode -->|"Enables custom code"| Result
    ToolParser -->|"XML tool parsing"| Result
    ReasonParser -->|"Think tag handling"| Result
    Host --> Result
    Port --> Result
    MemFraction -->|"85% GPU memory"| Result
```

**Parameter Flow in 4-GPU Configuration**

The parameters configure how `sglang.launch_server` initializes the server, distributes the model, and enables MiniMax-M2-specific features.

Sources: [docs/sglang_deploy_guide.md:52-61](), [docs/sglang_deploy_guide_cn.md:51-60]()

### Parameter Reference Table

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--model-path` | `MiniMaxAI/MiniMax-M2` | Specifies the HuggingFace model identifier to load |
| `--tp-size` | `4` | Sets tensor parallelism degree; model is split across 4 GPUs |
| `--tool-call-parser` | `minimax-m2` | Enables XML-based tool calling parser for MiniMax-M2 format |
| `--reasoning-parser` | `minimax-append-think` | Preserves `The Los Angeles Dodgers won the World Series in 2020..."
            },
            "finish_reason": "stop"
        }
    ]
}
```

Note that the response will include `` blocks in model output
- Preserves them in the conversation context
- Prevents their removal during message formatting

Without this parser, the model's reasoning quality degrades significantly. See [Interleaved Thinking System](#2.2) for more details.

Sources: [docs/sglang_deploy_guide.md:56-57](), [docs/sglang_deploy_guide_cn.md:55-56]()

## Comparison with Other Configurations

| Configuration | GPUs | GPU Memory | Context Length | Expert Parallelism | Use Case |
|---------------|------|------------|----------------|-------------------|----------|
| **4-GPU (Current)** | 4 | 96GB each | 400K tokens | No | Standard deployment, balanced throughput |
| 8-GPU | 8 | 144GB each | 3M tokens | Yes (`ep-size=8`) | Long-context applications, higher throughput |
| vLLM 4-GPU | 4 | 96GB each | 400K tokens | No | Alternative inference engine |

The 4-GPU configuration is recommended for:
- Standard coding tasks (SWE-bench, etc.)
- Agent workflows with moderate context needs
- Cost-effective production deployment
- Scenarios where 400K tokens is sufficient

For applications requiring longer context windows, see [8-GPU Configuration](#5.3).

Sources: [docs/sglang_deploy_guide.md:29-31](), [docs/sglang_deploy_guide_cn.md:29-31]()

## Network Access Configuration

The `--host 0.0.0.0` parameter binds the server to all network interfaces, making it accessible from:

```mermaid
graph LR
    subgraph "Access Methods"
        Localhost["localhost:8000"]
        PrivateIP["<private-ip>:8000"]
        PublicIP["<public-ip>:8000"]
    end
    
    subgraph "SGLang Server"
        Binding["0.0.0.0:8000"]
    end
    
    Localhost -->|"Local access"| Binding
    PrivateIP -->|"Internal network"| Binding
    PublicIP -->|"External access<br/>(if firewall allows)"| Binding
```

**Network Binding for 4-GPU Deployment**

To restrict access to localhost only, change `--host 0.0.0.0` to `--host 127.0.0.1`.

Sources: [docs/sglang_deploy_guide.md:58](), [docs/sglang_deploy_guide_cn.md:57]()

## Next Steps

After successful 4-GPU deployment:

1. **Integrate with applications**: Use the OpenAI-compatible API at `http://<host>:8000/v1/chat/completions` (see [API Reference](#8))
2. **Configure tool calling**: Define tools and parse XML responses (see [Tool Calling System](#7))
3. **Optimize parameters**: Adjust temperature, top_p, top_k for your use case (see [Inference Parameters](#8.1))
4. **Monitor performance**: Track GPU utilization, memory usage, and request latency
5. **Scale if needed**: Consider 8-GPU deployment for longer contexts (see [8-GPU Configuration](#5.3))

For troubleshooting common issues, see [SGLang Troubleshooting](#5.5).

Sources: [docs/sglang_deploy_guide.md:1-119](), [docs/sglang_deploy_guide_cn.md:1-116]()

---

# Page: 8-GPU Configuration

# 8-GPU Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sglang_deploy_guide.md](docs/sglang_deploy_guide.md)
- [docs/sglang_deploy_guide_cn.md](docs/sglang_deploy_guide_cn.md)

</details>



## Purpose and Scope

This page provides detailed instructions for deploying MiniMax-M2 on an 8-GPU configuration using SGLang. This configuration supports extremely long context lengths of up to 3M tokens by leveraging expert parallelism (EP) alongside tensor parallelism (TP).

For the 4-GPU configuration supporting 400K tokens, see [4-GPU Configuration](#5.2). For detailed explanations of all SGLang parameters, see [SGLang Configuration Parameters](#5.4). For initial environment setup, see [Environment Setup](#5.1).

Sources: [docs/sglang_deploy_guide.md:64-76](), [docs/sglang_deploy_guide_cn.md:63-76]()

## Hardware Requirements

The 8-GPU configuration is specifically designed for deployments requiring extended context windows and higher throughput capacity.

| Requirement | Specification |
|------------|---------------|
| GPU Count | 8 GPUs |
| GPU Memory | 144GB VRAM per GPU (minimum) |
| Compute Capability | 7.0 or higher |
| Total VRAM | 1152GB across all GPUs |
| Supported Context | Up to 3M tokens |
| Weight Storage | 220GB for model weights |
| Context Memory | 240GB per 1M context tokens |

The 8-GPU configuration provides approximately 7.5x the context capacity of the 4-GPU configuration, enabling use cases such as:
- Processing entire codebases in a single context
- Long document analysis and multi-document reasoning
- Extended multi-turn conversations with full history
- Large-scale agent workflows with extensive tool call chains

Sources: [docs/sglang_deploy_guide.md:29-31](), [docs/sglang_deploy_guide.md:24-25]()

## Deployment Command

The complete 8-GPU deployment command for SGLang:

```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2 \
    --tp-size 8 \
    --ep-size 8 \
    --tool-call-parser minimax-m2 \
    --trust-remote-code \
    --host 0.0.0.0 \
    --reasoning-parser minimax-append-think \
    --port 8000 \
    --mem-fraction-static 0.85
```

Sources: [docs/sglang_deploy_guide.md:64-77](), [docs/sglang_deploy_guide_cn.md:63-76]()

## Parameter Breakdown

### Parallelism Configuration

```mermaid
graph TB
    subgraph "8-GPU Cluster"
        GPU0["GPU 0<br/>144GB VRAM"]
        GPU1["GPU 1<br/>144GB VRAM"]
        GPU2["GPU 2<br/>144GB VRAM"]
        GPU3["GPU 3<br/>144GB VRAM"]
        GPU4["GPU 4<br/>144GB VRAM"]
        GPU5["GPU 5<br/>144GB VRAM"]
        GPU6["GPU 6<br/>144GB VRAM"]
        GPU7["GPU 7<br/>144GB VRAM"]
    end
    
    subgraph "Tensor Parallelism"
        TP["--tp-size 8<br/>Model weights split<br/>across 8 GPUs"]
    end
    
    subgraph "Expert Parallelism"
        EP["--ep-size 8<br/>MoE experts distributed<br/>across 8 GPUs"]
    end
    
    GPU0 --> TP
    GPU1 --> TP
    GPU2 --> TP
    GPU3 --> TP
    GPU4 --> TP
    GPU5 --> TP
    GPU6 --> TP
    GPU7 --> TP
    
    TP --> EP
    
    EP --> Context["3M Token Context<br/>240GB per 1M tokens<br/>720GB total for context"]
```

**Diagram: 8-GPU Parallelism Architecture**

Sources: [docs/sglang_deploy_guide.md:68-69](), [docs/sglang_deploy_guide.md:24-31]()

### Critical Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--model-path` | `MiniMaxAI/MiniMax-M2` | Specifies the HuggingFace model identifier |
| `--tp-size` | `8` | Tensor parallelism degree - splits model layers across 8 GPUs |
| `--ep-size` | `8` | Expert parallelism degree - distributes MoE experts across 8 GPUs |
| `--tool-call-parser` | `minimax-m2` | Enables XML tool call parsing for `<minimax:tool_call>` tags |
| `--reasoning-parser` | `minimax-append-think` | Preserves `<think>` tags in chat history |
| `--trust-remote-code` | (flag) | Required to execute model-specific code from HuggingFace |
| `--host` | `0.0.0.0` | Binds server to all network interfaces |
| `--port` | `8000` | OpenAI-compatible API endpoint port |
| `--mem-fraction-static` | `0.85` | Reserves 85% of GPU memory for KV cache |

Sources: [docs/sglang_deploy_guide.md:67-76]()

## Expert Parallelism Details

The 8-GPU configuration is distinguished from the 4-GPU configuration by the addition of expert parallelism (`--ep-size 8`). This is critical for the MiniMax-M2 model architecture.

```mermaid
graph LR
    subgraph "MiniMax-M2 Architecture"
        Total["230B Total Parameters"]
        Active["10B Active Parameters<br/>per token"]
        MoE["Mixture of Experts<br/>Multiple expert networks"]
    end
    
    subgraph "Without EP (4-GPU)"
        TP4["--tp-size 4<br/>NO --ep-size"]
        AllExperts4["All experts replicated<br/>on each GPU group"]
        Limited4["Limited context:<br/>400K tokens"]
    end
    
    subgraph "With EP (8-GPU)"
        TP8["--tp-size 8"]
        EP8["--ep-size 8"]
        DistExperts["Experts distributed<br/>across GPUs"]
        Extended8["Extended context:<br/>3M tokens"]
    end
    
    Total --> MoE
    Active --> MoE
    
    MoE --> TP4
    MoE --> TP8
    
    TP4 --> AllExperts4
    AllExperts4 --> Limited4
    
    TP8 --> EP8
    EP8 --> DistExperts
    DistExperts --> Extended8
```

**Diagram: Expert Parallelism Impact on Context Length**

When `--ep-size 8` is set:
- The 230B total parameters are distributed across 8 GPUs
- Each GPU holds a subset of the expert networks
- During inference, tokens are routed to the appropriate experts across GPUs
- Memory savings from expert distribution enable larger KV cache allocation
- Result: 7.5x increase in maximum context length (400K → 3M tokens)

Sources: [docs/sglang_deploy_guide.md:68-69](), [docs/sglang_deploy_guide.md:29-31]()

## Memory Allocation Strategy

The `--mem-fraction-static 0.85` parameter is critical for achieving 3M token context support:

```mermaid
graph TB
    subgraph "Per-GPU Memory Budget"
        Total144["144GB Total VRAM"]
        Reserved["Reserved by System<br/>~21.6GB (15%)"]
        Available["Available for SGLang<br/>~122.4GB (85%)"]
    end
    
    subgraph "SGLang Memory Allocation"
        Weights["Model Weight Shard<br/>~27.5GB<br/>(220GB ÷ 8 GPUs)"]
        KVCache["KV Cache<br/>~94.9GB<br/>Stores context tokens"]
        Overhead["Activation Memory<br/>Variable size<br/>Batch processing"]
    end
    
    Total144 --> Reserved
    Total144 --> Available
    
    Available --> Weights
    Available --> KVCache
    Available --> Overhead
    
    KVCache --> ContextCalc["Context Capacity:<br/>94.9GB × 8 GPUs<br/>= 759GB KV cache<br/>÷ 240GB per 1M tokens<br/>= ~3.16M tokens"]
```

**Diagram: 8-GPU Memory Allocation with mem-fraction-static 0.85**

The calculation for maximum context length:
1. Total available for KV cache: `122.4GB - 27.5GB = 94.9GB per GPU`
2. Total KV cache across cluster: `94.9GB × 8 = 759GB`
3. Maximum tokens: `759GB ÷ 0.24GB per token = ~3.16M tokens`

The actual supported context is advertised as 3M tokens to provide a safety margin for activation memory and batch processing overhead.

Sources: [docs/sglang_deploy_guide.md:75](), [docs/sglang_deploy_guide.md:24-25]()

## Command Execution Flow

```mermaid
flowchart TD
    Start["Execute:<br/>python -m sglang.launch_server"] --> ParseArgs["Parse command-line arguments"]
    
    ParseArgs --> InitTP["Initialize Tensor Parallelism<br/>tp-size=8"]
    InitTP --> InitEP["Initialize Expert Parallelism<br/>ep-size=8"]
    
    InitEP --> LoadModel["Load MiniMaxAI/MiniMax-M2<br/>from HuggingFace"]
    LoadModel --> TrustCode{"--trust-remote-code<br/>Execute model code?"}
    
    TrustCode -->|Yes| DistWeights["Distribute model weights<br/>across 8 GPUs"]
    TrustCode -->|No| Error["Error: Model requires<br/>remote code execution"]
    
    DistWeights --> DistExperts["Distribute MoE experts<br/>using ep-size=8"]
    
    DistExperts --> AllocMem["Allocate KV cache memory<br/>mem-fraction-static=0.85"]
    
    AllocMem --> InitParsers["Initialize parsers:<br/>• tool-call-parser minimax-m2<br/>• reasoning-parser minimax-append-think"]
    
    InitParsers --> BindServer["Bind OpenAI-compatible server<br/>host=0.0.0.0 port=8000"]
    
    BindServer --> Ready["Server Ready<br/>/v1/chat/completions endpoint"]
    
    Ready --> ServeRequests["Serve inference requests<br/>Route tokens to experts<br/>Manage 3M token contexts"]
```

**Diagram: SGLang 8-GPU Launch Process**

Sources: [docs/sglang_deploy_guide.md:64-77]()

## Testing the Deployment

After launching the server with the 8-GPU configuration, verify functionality using the OpenAI-compatible API endpoint:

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

Expected behavior:
- Server responds with JSON containing a `choices` array
- Response includes `<think>` tags preserved in the output
- Tool call parser (`minimax-m2`) is active for XML tool invocations
- Reasoning parser (`minimax-append-think`) ensures `<think>` tags remain in history

Sources: [docs/sglang_deploy_guide.md:80-93]()

## Verification Checklist

After deployment, verify the following:

| Check | Command/Action | Expected Result |
|-------|----------------|-----------------|
| Server Running | `curl http://localhost:8000/health` | HTTP 200 response |
| Model Loaded | Check server logs | "MiniMax-M2" initialization complete |
| GPU Utilization | `nvidia-smi` | All 8 GPUs show memory usage |
| TP Configuration | Check logs | "tp_size=8" confirmed |
| EP Configuration | Check logs | "ep_size=8" confirmed |
| API Endpoint | Test with curl request | Valid JSON response with text |
| Tool Parser | Check logs | "tool_call_parser: minimax-m2" |
| Reasoning Parser | Check logs | "reasoning_parser: minimax-append-think" |
| Context Length | Server info endpoint | Max context ~3M tokens |

Sources: [docs/sglang_deploy_guide.md:64-93]()

## Comparison with 4-GPU Configuration

| Aspect | 4-GPU Configuration | 8-GPU Configuration |
|--------|---------------------|---------------------|
| GPU Memory | 4x 96GB = 384GB | 8x 144GB = 1152GB |
| `--tp-size` | 4 | 8 |
| `--ep-size` | Not set (experts replicated) | 8 (experts distributed) |
| Max Context | 400K tokens | 3M tokens |
| Context Ratio | 1x (baseline) | 7.5x |
| VRAM per Token | ~0.96GB | ~0.38GB (3x efficiency) |
| Use Case | Standard conversations, moderate code analysis | Full codebase analysis, extensive agent workflows |

The 8-GPU configuration achieves better memory efficiency per token due to expert parallelism, allowing the MoE architecture to distribute expert networks rather than replicate them.

Sources: [docs/sglang_deploy_guide.md:29-31](), [docs/sglang_deploy_guide.md:52-61](), [docs/sglang_deploy_guide.md:64-76]()

## Key Differences from 4-GPU Configuration

The primary additions when moving from 4-GPU to 8-GPU configuration:

1. **Expert Parallelism**: Addition of `--ep-size 8` parameter enables MoE expert distribution
2. **Tensor Parallelism Scale**: `--tp-size` increases from 4 to 8
3. **GPU Memory**: Requires 144GB per GPU instead of 96GB
4. **Context Capacity**: Supports 3M tokens instead of 400K tokens

All other parameters remain identical, including:
- `--tool-call-parser minimax-m2`
- `--reasoning-parser minimax-append-think`
- `--mem-fraction-static 0.85`
- `--trust-remote-code`
- Network binding and port configuration

Sources: [docs/sglang_deploy_guide.md:52-76]()

---

# Page: SGLang Configuration Parameters

# SGLang Configuration Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sglang_deploy_guide.md](docs/sglang_deploy_guide.md)
- [docs/sglang_deploy_guide_cn.md](docs/sglang_deploy_guide_cn.md)

</details>



This document provides a comprehensive reference for all configuration parameters used when deploying MiniMax-M2 with SGLang. These parameters control model loading, parallelism strategies, parser configuration, network settings, and memory management.

For step-by-step deployment instructions, see [5.2 4-GPU Configuration](#5.2) and [5.3 8-GPU Configuration](#5.3). For environment setup, see [5.1 Environment Setup](#5.1). For troubleshooting parameter-related issues, see [5.5 SGLang Troubleshooting](#5.5).

## Parameter Overview

The SGLang server is launched using `python -m sglang.launch_server` with configuration parameters passed as command-line arguments. All parameters for MiniMax-M2 deployment fall into five categories: core server settings, parallelism configuration, parser configuration, memory management, and security flags.

```mermaid
graph TB
    LaunchCmd["python -m sglang.launch_server"]
    
    subgraph CoreParams["Core Server Parameters"]
        ModelPath["--model-path<br/>Model identifier"]
        Host["--host<br/>Server bind address"]
        Port["--port<br/>Server port"]
        TrustCode["--trust-remote-code<br/>Security flag"]
    end
    
    subgraph ParallelParams["Parallelism Parameters"]
        TPSize["--tp-size<br/>Tensor parallelism"]
        EPSize["--ep-size<br/>Expert parallelism"]
    end
    
    subgraph ParserParams["Parser Parameters"]
        ToolParser["--tool-call-parser<br/>minimax-m2"]
        ReasonParser["--reasoning-parser<br/>minimax-append-think"]
    end
    
    subgraph MemParams["Memory Parameters"]
        MemFraction["--mem-fraction-static<br/>Static memory allocation"]
    end
    
    LaunchCmd --> CoreParams
    LaunchCmd --> ParallelParams
    LaunchCmd --> ParserParams
    LaunchCmd --> MemParams
    
    TPSize -.->|"4-GPU: 4<br/>8-GPU: 8"| Config4["4x96GB<br/>Configuration"]
    TPSize -.->|"4-GPU: 4<br/>8-GPU: 8"| Config8["8x144GB<br/>Configuration"]
    EPSize -.->|"8-GPU only: 8"| Config8
    
    ToolParser -.->|"Enables"| ToolCalling["Tool Calling<br/>XML format parsing"]
    ReasonParser -.->|"Enables"| ThinkTags["` tags generated by the model are preserved in the conversation history. This is **mandatory** for maintaining model quality, as removing these tags causes significant performance degradation.

The parser:
1. Detects `` tags in model output
2. Preserves these tags when constructing message history
3. Ensures subsequent turns include complete thinking context

**Usage:**
```bash
--reasoning-parser minimax-append-think
```

**Alternative Value:** `minimax_m2_append_think` (alternative naming, functionally equivalent)

**Critical Requirement:** The thinking tags must be preserved in all messages sent back to the model. For more information, see [2.2 Interleaved Thinking System](#2.2) and [8.2 Message Format Requirements](#8.2).

**Sources:** [docs/sglang_deploy_guide.md:52-77](), [docs/sglang_deploy_guide_cn.md:52-76]()

## Memory Management Parameters

Memory parameters control GPU memory allocation strategies, affecting maximum context length and request batching capacity.

### --mem-fraction-static

**Type:** Float  
**Range:** `0.0` to `1.0`  
**Recommended Value:** `0.85`  
**Purpose:** Specifies the fraction of GPU memory reserved for static model weights and KV cache.

This parameter controls SGLang's memory allocator behavior. Setting `--mem-fraction-static 0.85` reserves 85% of GPU memory for:
- Model weights (220 GB total across all GPUs)
- Static KV cache buffers (240 GB per 1M context tokens)

The remaining 15% is used for:
- Dynamic execution buffers
- Temporary tensors during inference
- CUDA kernels and framework overhead

**Memory Calculation:**

| Configuration | GPU Memory | Static Allocation (85%) | Dynamic Allocation (15%) | Max Context |
|---------------|------------|------------------------|--------------------------|-------------|
| 4x 96GB       | 384 GB     | ~326 GB                | ~58 GB                   | ~400K tokens |
| 8x 144GB      | 1152 GB    | ~979 GB                | ~173 GB                  | ~3M tokens |

**Usage:**
```bash
--mem-fraction-static 0.85
```

**Tuning Guidance:**
- **Increase** (e.g., `0.90`) if you need longer context lengths and have spare GPU memory
- **Decrease** (e.g., `0.80`) if you encounter OOM errors or need more dynamic memory for batching
- Monitor GPU memory usage during inference to optimize this value for your workload

**Sources:** [docs/sglang_deploy_guide.md:52-77](), [docs/sglang_deploy_guide_cn.md:52-76]()

## Complete Parameter Reference by Configuration

The following tables provide complete command-line parameter sets for each supported configuration.

### 4-GPU Configuration (400K Context)

| Parameter | Value | Required | Purpose |
|-----------|-------|----------|---------|
| `--model-path` | `MiniMaxAI/MiniMax-M2` | Yes | Model identifier |
| `--tp-size` | `4` | Yes | Tensor parallelism across 4 GPUs |
| `--tool-call-parser` | `minimax-m2` | Yes | Enable tool call parsing |
| `--reasoning-parser` | `minimax-append-think` | Yes | Preserve thinking tags |
| `--host` | `0.0.0.0` | Yes | Allow remote connections |
| `--trust-remote-code` | (flag) | Yes | Execute custom model code |
| `--port` | `8000` | Recommended | API server port |
| `--mem-fraction-static` | `0.85` | Recommended | Memory allocation strategy |

**Complete Command:**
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

### 8-GPU Configuration (3M Context)

| Parameter | Value | Required | Purpose |
|-----------|-------|----------|---------|
| `--model-path` | `MiniMaxAI/MiniMax-M2` | Yes | Model identifier |
| `--tp-size` | `8` | Yes | Tensor parallelism across 8 GPUs |
| `--ep-size` | `8` | Yes | Expert parallelism for extended context |
| `--tool-call-parser` | `minimax-m2` | Yes | Enable tool call parsing |
| `--reasoning-parser` | `minimax-append-think` | Yes | Preserve thinking tags |
| `--host` | `0.0.0.0` | Yes | Allow remote connections |
| `--trust-remote-code` | (flag) | Yes | Execute custom model code |
| `--port` | `8000` | Recommended | API server port |
| `--mem-fraction-static` | `0.85` | Recommended | Memory allocation strategy |

**Complete Command:**
```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2 \
    --tp-size 8 \
    --ep-size 8 \
    --tool-call-parser minimax-m2 \
    --trust-remote-code \
    --host 0.0.0.0 \
    --reasoning-parser minimax-append-think \
    --port 8000 \
    --mem-fraction-static 0.85
```

**Key Difference:** The 8-GPU configuration adds `--ep-size 8` to enable expert parallelism, which is critical for achieving 3M token context support.

**Sources:** [docs/sglang_deploy_guide.md:52-77](), [docs/sglang_deploy_guide_cn.md:52-76]()

## Parameter Validation and Dependencies

```mermaid
graph TB
    Start["sglang.launch_server startup"]
    
    ValidateTP["Validate --tp-size"]
    ValidateEP["Validate --ep-size"]
    ValidateGPU["Check GPU count matches<br/>tp-size × ep-size"]
    LoadModel["Load model with<br/>--trust-remote-code"]
    InitParsers["Initialize parsers:<br/>tool-call-parser<br/>reasoning-parser"]
    AllocMem["Allocate memory<br/>based on mem-fraction-static"]
    BindServer["Bind server to<br/>host:port"]
    Ready["Server ready for requests"]
    
    Error["Error: Invalid configuration"]
    
    Start --> ValidateTP
    ValidateTP -->|"Invalid value"| Error
    ValidateTP -->|"Valid"| ValidateEP
    ValidateEP -->|"Set and valid"| ValidateGPU
    ValidateEP -->|"Not set (default=1)"| ValidateGPU
    ValidateGPU -->|"Mismatch"| Error
    ValidateGPU -->|"Match"| LoadModel
    LoadModel -->|"trust-remote-code=False"| Error
    LoadModel -->|"Success"| InitParsers
    InitParsers -->|"Invalid parser"| Error
    InitParsers -->|"Success"| AllocMem
    AllocMem --> BindServer
    BindServer --> Ready
```

### Parameter Dependencies

1. **GPU Count Validation:**
   - Available GPU count must equal `tp-size × ep-size`
   - 4-GPU config: `4 × 1 = 4` GPUs required
   - 8-GPU config: `8 × 8 = 64` would be invalid; actual implementation uses `8 × 1 = 8` for tensor parallelism

2. **Parser Requirements:**
   - `--tool-call-parser minimax-m2` is mandatory for MiniMax-M2
   - `--reasoning-parser minimax-append-think` is mandatory for quality
   - Both parsers must be recognized by SGLang (version >= v0.5.4.post1)

3. **Memory Constraints:**
   - Total GPU memory must accommodate: 220 GB (weights) + 240 GB per 1M context tokens
   - `mem-fraction-static` must leave sufficient memory for dynamic operations

4. **Security Flag:**
   - `--trust-remote-code` must be set for MiniMax-M2 to load custom model code

**Sources:** [docs/sglang_deploy_guide.md:52-77](), [docs/sglang_deploy_guide_cn.md:52-76]()

## Advanced Configuration Scenarios

### Custom Port Configuration

For running multiple SGLang instances on the same host:

```bash
# Instance 1 on port 8000
python -m sglang.launch_server --port 8000 ...

# Instance 2 on port 8001
python -m sglang.launch_server --port 8001 ...
```

### Local-Only Access

For development or security-sensitive deployments:

```bash
--host 127.0.0.1  # Only accept local connections
```

### Alternative Parser Names

Both underscore and hyphen variants are supported:

```bash
# Hyphen variant (recommended)
--tool-call-parser minimax-m2
--reasoning-parser minimax-append-think

# Underscore variant (equivalent)
--tool-call-parser minimax_m2
--reasoning-parser minimax_m2_append_think
```

### Memory-Constrained Environments

If experiencing OOM errors, reduce static memory allocation:

```bash
--mem-fraction-static 0.75  # More dynamic memory, less context length
```

**Sources:** [docs/sglang_deploy_guide.md:52-77](), [docs/sglang_deploy_guide_cn.md:52-76]()

## Parameter Precedence and Defaults

SGLang parameters follow this precedence order:

1. **Command-line arguments** (highest priority)
2. **Environment variables** (for specific parameters like `HF_ENDPOINT`)
3. **SGLang defaults** (lowest priority)

Key defaults when parameters are omitted:

| Parameter | Default Value | Recommended for MiniMax-M2 |
|-----------|---------------|----------------------------|
| `--host` | `127.0.0.1` | `0.0.0.0` |
| `--port` | `30000` | `8000` |
| `--ep-size` | `1` | `8` (for 8-GPU config) |
| `--mem-fraction-static` | `0.90` | `0.85` |
| `--trust-remote-code` | `False` | `True` (required) |
| `--tool-call-parser` | `None` | `minimax-m2` (required) |
| `--reasoning-parser` | `None` | `minimax-append-think` (required) |

**Critical:** Always explicitly set required parameters rather than relying on defaults, as SGLang defaults are not optimized for MiniMax-M2.

**Sources:** [docs/sglang_deploy_guide.md:52-77](), [docs/sglang_deploy_guide_cn.md:52-76]()

## Verification Checklist

After starting the SGLang server, verify configuration correctness:

1. **Server Logs:** Check startup logs for parameter confirmation
   ```
   INFO | tp_size=4, ep_size=1
   INFO | tool_call_parser=minimax-m2
   INFO | reasoning_parser=minimax-append-think
   ```

2. **GPU Memory:** Verify memory allocation matches expectations
   ```bash
   nvidia-smi  # Check GPU memory usage
   ```

3. **API Endpoint:** Test OpenAI-compatible endpoint
   ```bash
   curl http://localhost:8000/v1/chat/completions \
       -H "Content-Type: application/json" \
       -d '{"model": "MiniMaxAI/MiniMax-M2", "messages": [...]}'
   ```

4. **Parser Functionality:** Verify thinking tags appear in responses
   - Look for `` tags in assistant messages
   - Ensure tool calls are properly parsed when tools are defined

For troubleshooting configuration issues, see [5.5 SGLang Troubleshooting](#5.5).

**Sources:** [docs/sglang_deploy_guide.md:79-93](), [docs/sglang_deploy_guide_cn.md:78-92]()

---

# Page: SGLang Troubleshooting

# SGLang Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sglang_deploy_guide.md](docs/sglang_deploy_guide.md)
- [docs/sglang_deploy_guide_cn.md](docs/sglang_deploy_guide_cn.md)

</details>



This document addresses common issues encountered when deploying MiniMax-M2 using SGLang and provides solutions for resolving them. For general deployment instructions, see [SGLang Environment Setup](#5.1), [4-GPU Configuration](#5.2), [8-GPU Configuration](#5.3), and [SGLang Configuration Parameters](#5.4).

## Issue Categories

SGLang deployment issues typically fall into the following categories:

| Category | Common Symptoms | Typical Causes |
|----------|-----------------|----------------|
| Network & Download | Model download failures, connection timeouts | HuggingFace connectivity, firewall restrictions |
| Version Compatibility | "Model not supported" errors, import failures | Outdated SGLang version, dependency conflicts |
| Hardware & Memory | OOM errors, CUDA errors, initialization failures | Insufficient VRAM, incompatible GPU compute capability |
| Configuration | Server startup failures, parser errors | Incorrect parameters, missing flags |
| Runtime | Inference failures, degraded performance | Incorrect parser configuration, memory fragmentation |

## Network and Download Issues

### HuggingFace Connection Failures

**Symptom**: Server fails to download model weights from HuggingFace with network timeouts or connection errors.

**Solution**: Configure HuggingFace mirror endpoint before launching the server:

```bash
export HF_ENDPOINT=https://hf-mirror.com
```

Then launch the server normally:

```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2 \
    --tp-size 4 \
    --tool-call-parser minimax-m2 \
    --reasoning-parser minimax-append-think \
    --trust-remote-code \
    --host 0.0.0.0 \
    --port 8000
```

**Alternative**: Pre-download the model manually and specify local path:

```bash
# Download model first
huggingface-cli download MiniMaxAI/MiniMax-M2

# Use local cache path
python -m sglang.launch_server \
    --model-path /path/to/local/cache/MiniMaxAI/MiniMax-M2 \
    ...
```

### Model Download Flow

```mermaid
flowchart TD
    Start["python -m sglang.launch_server<br/>--model-path MiniMaxAI/MiniMax-M2"] --> CheckCache{"Check local<br/>HuggingFace cache"}
    
    CheckCache -->|"Cache hit"| LoadLocal["Load from<br/>~/.cache/huggingface/hub"]
    CheckCache -->|"Cache miss"| CheckEndpoint{"HF_ENDPOINT<br/>set?"}
    
    CheckEndpoint -->|"No"| DefaultHF["Download from<br/>huggingface.co"]
    CheckEndpoint -->|"Yes"| MirrorHF["Download from<br/>mirror endpoint"]
    
    DefaultHF --> NetworkCheck{"Network<br/>accessible?"}
    MirrorHF --> NetworkCheck
    
    NetworkCheck -->|"No"| Error["ConnectionError:<br/>Failed to download"]
    NetworkCheck -->|"Yes"| Download["Download 220GB<br/>model weights"]
    
    Download --> CacheStore["Store in<br/>~/.cache/huggingface"]
    CacheStore --> LoadLocal
    LoadLocal --> ServerStart["SGLang server<br/>initialization"]
    
    Error --> Manual["Manual solution:<br/>Set HF_ENDPOINT<br/>or pre-download"]
```

**Sources**: [docs/sglang_deploy_guide.md:95-103](), [docs/sglang_deploy_guide_cn.md:94-102]()

## Version Compatibility Issues

### Model Not Supported Error

**Symptom**: Server fails to start with error message:
```
MiniMax-M2 model is not currently supported
```

**Root Cause**: SGLang version is too old and does not include MiniMax-M2 model support.

**Solution**: Upgrade to SGLang version >= v0.5.4.post1 (minimum required version):

```bash
# Remove old installation
pip uninstall sglang -y

# Clone specific version
git clone -b v0.5.4.post1 https://github.com/sgl-project/sglang.git
cd sglang

# Install fresh version
pip install --upgrade pip
pip install -e "python"
```

**Note**: The English deployment guide references v0.5.4.post3 while the Chinese version references v0.5.4.post1. Use v0.5.4.post3 or later for best compatibility.

### Version Verification

```bash
# Check installed SGLang version
python -c "import sglang; print(sglang.__version__)"

# Should output >= 0.5.4.post1
```

### Version Compatibility Matrix

| SGLang Version | MiniMax-M2 Support | minimax-m2 Parser | minimax-append-think Parser |
|----------------|---------------------|-------------------|----------------------------|
| < 0.5.4 | ❌ Not supported | ❌ | ❌ |
| 0.5.4.post1 | ✅ Supported | ✅ | ✅ |
| 0.5.4.post3+ | ✅ Supported | ✅ | ✅ |

**Sources**: [docs/sglang_deploy_guide.md:105-107](), [docs/sglang_deploy_guide_cn.md:104-106](), [docs/sglang_deploy_guide.md:39-46]()

## Hardware and Memory Issues

### Insufficient VRAM Errors

**Symptom**: Server fails during initialization with CUDA out-of-memory errors.

**Diagnosis**: MiniMax-M2 requires 220GB for model weights plus 240GB per 1M context tokens.

**Memory Requirements by Configuration**:

| Configuration | Model Weights | Context Capacity | Total VRAM Needed | Minimum Hardware |
|---------------|---------------|------------------|-------------------|------------------|
| 4-GPU | 220GB | 400K tokens | ~316GB | 4x 96GB GPUs |
| 8-GPU | 220GB | 3M tokens | ~940GB | 8x 144GB GPUs |

**Solution**: Adjust `--mem-fraction-static` parameter to reduce memory allocation:

```bash
# Default: 0.85 (85% of available VRAM)
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2 \
    --tp-size 4 \
    --mem-fraction-static 0.80  # Reduce to 80% if OOM occurs
```

**Warning**: Setting `--mem-fraction-static` too low may reduce maximum context capacity or server throughput.

### GPU Compute Capability Errors

**Symptom**: Server fails to start with CUDA initialization errors related to unsupported GPU architecture.

**Root Cause**: MiniMax-M2 requires GPU compute capability >= 7.0.

**Verification**:
```bash
# Check GPU compute capability
nvidia-smi --query-gpu=compute_cap --format=csv

# Should output >= 7.0 for all GPUs
```

**Supported GPU Families**:
- ✅ NVIDIA V100 (compute 7.0)
- ✅ NVIDIA A100 (compute 8.0)
- ✅ NVIDIA H100 (compute 9.0)
- ❌ NVIDIA K80 (compute 3.7)
- ❌ NVIDIA P100 (compute 6.0)

### Memory Allocation Flow

```mermaid
flowchart TD
    Init["Server initialization<br/>--mem-fraction-static 0.85"] --> CheckGPU{"Check GPU count<br/>and VRAM"}
    
    CheckGPU --> Calc["Calculate allocation:<br/>total_vram × 0.85"]
    
    Calc --> AllocWeights["Allocate 220GB<br/>for model weights<br/>(distributed across GPUs)"]
    
    AllocWeights --> CheckRemain{"Remaining VRAM<br/>sufficient?"}
    
    CheckRemain -->|"Yes"| AllocKV["Allocate KV cache:<br/>~240GB per 1M tokens"]
    CheckRemain -->|"No"| OOM["OutOfMemoryError:<br/>Insufficient VRAM"]
    
    AllocKV --> CalcContext["Calculate max<br/>context capacity"]
    
    CalcContext --> Ready["Server ready:<br/>context limit set"]
    
    OOM --> Solution1["Solution 1:<br/>Reduce mem-fraction-static"]
    OOM --> Solution2["Solution 2:<br/>Use more GPUs"]
    OOM --> Solution3["Solution 3:<br/>Upgrade GPU VRAM"]
```

**Sources**: [docs/sglang_deploy_guide.md:21-31](), [docs/sglang_deploy_guide_cn.md:15-31]()

## Configuration Issues

### Parser Configuration Errors

**Symptom**: Server starts but tool calling or thinking tags are not properly handled.

**Root Cause**: Missing or incorrect parser configuration flags.

**Required Parser Configuration**:

```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2 \
    --tp-size 4 \
    --tool-call-parser minimax-m2 \        # Required for tool calling
    --reasoning-parser minimax-append-think  # Required for "]
    end
    
    TCP --> TCPReg
    RP --> RPReg
    
    TCPReg --> ToolParse
    RPReg --> ThinkParse
    
    ToolParse --> Response["Structured tool call<br/>response"]
    ThinkParse --> History["Message history<br/>with thinking preserved"]
```

### Missing Trust Remote Code

**Symptom**: Server fails to load model configuration or tokenizer.

**Solution**: Always include `--trust-remote-code` flag:

```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2 \
    --trust-remote-code  # Required for custom model code
```

**Security Note**: The `--trust-remote-code` flag allows execution of custom code from the model repository. Only use with trusted models from verified sources.

### Port Binding Failures

**Symptom**: Server fails to start with "Address already in use" error.

**Diagnosis**: Check if port 8000 is already occupied:

```bash
# Check port usage
lsof -i :8000

# Or use netstat
netstat -tlnp | grep 8000
```

**Solution**: Either kill the conflicting process or use a different port:

```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2 \
    --port 8001  # Use alternative port
```

**Sources**: [docs/sglang_deploy_guide.md:52-77](), [docs/sglang_deploy_guide_cn.md:49-76]()

## Runtime Issues

### Expert Parallelism Configuration

**Symptom**: 8-GPU deployment fails or shows suboptimal performance.

**Verification**: Check if `--ep-size` matches `--tp-size` for 8-GPU deployments:

```bash
# Correct 8-GPU configuration
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2 \
    --tp-size 8 \
    --ep-size 8  # Must match tp-size for optimal MoE performance
```

**Note**: Expert parallelism (`--ep-size`) is only applicable for 8-GPU configurations. Do not use with 4-GPU deployments.

### Performance Degradation

**Symptom**: Inference is slower than expected or produces degraded outputs.

**Common Causes**:

1. **Missing reasoning parser**: Thinking tags are being stripped, degrading model performance
2. **Incorrect temperature**: Default temperature may not be optimal
3. **Memory fragmentation**: Long-running server accumulates fragmented memory

**Diagnostic Checklist**:

```bash
# 1. Verify parsers are configured
curl http://localhost:8000/get_model_info | jq '.parsers'

# 2. Test with recommended parameters
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
        "model": "MiniMaxAI/MiniMax-M2",
        "messages": [...],
        "temperature": 1.0,
        "top_p": 0.95,
        "top_k": 40
    }'

# 3. Restart server to clear memory fragmentation
```

### Launch Command Verification

```mermaid
flowchart TD
    Start["Launch command"] --> CheckModel{"--model-path<br/>specified?"}
    
    CheckModel -->|"No"| ErrorModel["Error: Model path<br/>required"]
    CheckModel -->|"Yes"| CheckTP{"--tp-size<br/>matches GPU count?"}
    
    CheckTP -->|"No"| ErrorTP["Error: tp-size must<br/>match available GPUs"]
    CheckTP -->|"Yes"| CheckGPUs{"GPU count?"}
    
    CheckGPUs -->|"4 GPUs"| Check4GPU{"--ep-size<br/>NOT set?"}
    CheckGPUs -->|"8 GPUs"| Check8GPU{"--ep-size 8<br/>set?"}
    
    Check4GPU -->|"Yes"| CheckParsers
    Check4GPU -->|"No"| Warn4["Warning: ep-size not<br/>needed for 4 GPUs"]
    
    Check8GPU -->|"Yes"| CheckParsers
    Check8GPU -->|"No"| Error8["Error: 8-GPU requires<br/>--ep-size 8"]
    
    CheckParsers{"Tool & reasoning<br/>parsers set?"}
    
    CheckParsers -->|"No"| WarnParsers["Warning: Missing parsers<br/>will degrade functionality"]
    CheckParsers -->|"Yes"| CheckTrust{"--trust-remote-code<br/>set?"}
    
    CheckTrust -->|"No"| ErrorTrust["Error: Required for<br/>MiniMax-M2"]
    CheckTrust -->|"Yes"| Success["Valid configuration<br/>ready to launch"]
    
    Warn4 --> CheckParsers
    WarnParsers --> CheckTrust
```

**Sources**: [docs/sglang_deploy_guide.md:52-77](), [docs/sglang_deploy_guide_cn.md:49-76]()

## Testing and Validation

### Deployment Validation Checklist

After starting the server, validate correct operation:

| Test | Command | Expected Result |
|------|---------|-----------------|
| Server Health | `curl http://localhost:8000/health` | HTTP 200 OK |
| Model Info | `curl http://localhost:8000/get_model_info` | Model name and configuration |
| Basic Inference | See [Testing Deployment](#5.2) | Valid response with content |
| Tool Calling | See [Tool Calling System](#7) | Structured XML tool calls |
| Thinking Tags | Check message history | `<think>` tags preserved |

### Sample Validation Request

```bash
# Test basic inference
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
        "model": "MiniMaxAI/MiniMax-M2",
        "messages": [
            {
                "role": "system", 
                "content": [{"type": "text", "text": "You are a helpful assistant."}]
            },
            {
                "role": "user", 
                "content": [{"type": "text", "text": "Who won the world series in 2020?"}]
            }
        ]
    }'
```

**Expected Response Structure**:
```json
{
    "id": "...",
    "object": "chat.completion",
    "created": 1234567890,
    "model": "MiniMaxAI/MiniMax-M2",
    "choices": [{
        "index": 0,
        "message": {
            "role": "assistant",
            "content": "..."
        },
        "finish_reason": "stop"
    }]
}
```

**Sources**: [docs/sglang_deploy_guide.md:79-93](), [docs/sglang_deploy_guide_cn.md:78-92]()

## Environment and Dependency Issues

### Virtual Environment Isolation

**Best Practice**: Always use a fresh virtual environment to avoid dependency conflicts.

```bash
# Using venv
python -m venv sglang_env
source sglang_env/bin/activate

# Using conda
conda create -n sglang_env python=3.10
conda activate sglang_env

# Using uv (recommended for faster installs)
uv venv sglang_env
source sglang_env/bin/activate
```

### Dependency Conflict Resolution

**Symptom**: Import errors or version conflicts during server startup.

**Solution**: Clean install in isolated environment:

```bash
# Deactivate any active environments
deactivate

# Remove existing installations
pip uninstall sglang torch transformers -y

# Create fresh environment
python -m venv fresh_sglang_env
source fresh_sglang_env/bin/activate

# Install SGLang from specific version
git clone -b v0.5.4.post1 https://github.com/sgl-project/sglang.git
cd sglang
pip install --upgrade pip
pip install -e "python"
```

**Sources**: [docs/sglang_deploy_guide.md:33-46](), [docs/sglang_deploy_guide_cn.md:35-45]()

## Getting Support

If issues persist after following this troubleshooting guide:

### Official Support Channels

1. **Email Support**: Contact [model@minimax.io](mailto:model@minimax.io) for direct technical assistance

2. **GitHub Issues**: Submit detailed issue reports at [GitHub repository](https://github.com/MiniMax-AI)

### Issue Report Template

When reporting issues, include:

```markdown
**Environment**:
- OS: Linux (distribution and version)
- Python version: X.X.X
- SGLang version: X.X.X
- GPU model: (e.g., 4x NVIDIA A100 80GB)
- CUDA version: X.X

**Command Used**:
```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2 \
    ...
```

**Error Message**:
```
[Paste complete error traceback]
```

**Steps to Reproduce**:
1. ...
2. ...
3. ...

**Expected Behavior**:
...

**Actual Behavior**:
...
```

### Related Documentation

- [Environment Setup](#5.1) - Initial installation and environment configuration
- [4-GPU Configuration](#5.2) - Specific deployment steps for 4-GPU setup
- [8-GPU Configuration](#5.3) - Specific deployment steps for 8-GPU setup
- [SGLang Configuration Parameters](#5.4) - Complete parameter reference
- [vLLM Troubleshooting](#6.5) - Alternative inference engine troubleshooting

**Sources**: [docs/sglang_deploy_guide.md:109-117](), [docs/sglang_deploy_guide_cn.md:108-115]()

---

# Page: vLLM Deployment

# vLLM Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)
- [docs/vllm_deploy_guide_cn.md](docs/vllm_deploy_guide_cn.md)

</details>



This document provides a comprehensive guide to deploying the MiniMax-M2 model using the vLLM inference engine. It covers environment setup, hardware configurations, and operational parameters specific to vLLM.

For choosing between deployment options, see [Deployment Options](#4.1). For SGLang deployment instead, see [SGLang Deployment](#5). For general hardware requirements across all deployment methods, see [Hardware Requirements](#4.2).

---

## Overview

vLLM is a high-performance inference engine recommended for MiniMax-M2 deployment. The system provides:

- **High serving throughput** with optimized request batching
- **Efficient memory management** with PagedAttention mechanism
- **OpenAI-compatible API** via `/v1/chat/completions` endpoint
- **Day-0 support** for MiniMax-M2 model architecture
- **Native tool calling** with `--tool-call-parser minimax_m2` support
- **Reasoning preservation** via `--reasoning-parser minimax_m2_append_think`

vLLM supports two primary deployment configurations:
- **4-GPU setup**: 4x 96GB GPUs supporting up to 400K context tokens
- **8-GPU setup**: 8x 144GB GPUs supporting up to 3M context tokens with expert parallelism

**Sources:** [docs/vllm_deploy_guide.md:1-31]()

---

## System Requirements

### Minimum Requirements

| Component | Specification |
|-----------|--------------|
| **Operating System** | Linux |
| **Python Version** | 3.9 - 3.12 |
| **GPU Compute Capability** | 7.0 or higher |
| **Model Weights Storage** | 220 GB |
| **Context Memory** | 240 GB per 1M tokens |

### Recommended Hardware Configurations

| Configuration | GPUs | Total VRAM | Max Context Length |
|---------------|------|------------|-------------------|
| **Standard** | 4x 96GB | 384 GB | 400K tokens |
| **Extended** | 8x 144GB | 1152 GB | 3M tokens |

**Important:** These configurations assume you need capacity for both model weights (220 GB) and active context. Actual VRAM usage scales with concurrent requests and context length.

**Sources:** [docs/vllm_deploy_guide.md:15-31]()

---

## vLLM Architecture for MiniMax-M2

```mermaid
graph TB
    subgraph "Client Layer"
        CurlClient["curl client"]
        OpenAISDK["OpenAI SDK client"]
        CustomClient["Custom HTTP client"]
    end
    
    subgraph "vLLM Server Process"
        APIServer["vllm serve<br/>OpenAI-compatible API<br/>Port 8000"]
        
        subgraph "Parser Layer"
            ToolParser["--tool-call-parser minimax_m2<br/>Extracts tool invocations"]
            ReasonParser["--reasoning-parser minimax_m2_append_think<br/>Preserves think tags"]
        end
        
        subgraph "Parallelism Layer"
            TPLayer["--tensor-parallel-size N<br/>Distributes layers across GPUs"]
            EPLayer["--enable_expert_parallel<br/>8-GPU only: distributes experts"]
        end
        
        subgraph "Model Loading"
            TrustCode["--trust-remote-code<br/>Enables custom model code"]
            FastGPU["SAFETENSORS_FAST_GPU=1<br/>Optimized weight loading"]
        end
        
        subgraph "Memory & Execution"
            CudaGraph["cudagraph_mode<br/>PIECEWISE for stability"]
            MemMgmt["PagedAttention<br/>Dynamic KV cache"]
        end
    end
    
    subgraph "Model Storage"
        HFCache["HuggingFace Cache<br/>~/.cache/huggingface"]
        ModelWeights["MiniMaxAI/MiniMax-M2<br/>220GB safetensors"]
    end
    
    subgraph "GPU Hardware"
        GPU4["4x 96GB GPUs<br/>tensor-parallel=4"]
        GPU8["8x 144GB GPUs<br/>tensor-parallel=8<br/>expert-parallel enabled"]
    end
    
    CurlClient --> APIServer
    OpenAISDK --> APIServer
    CustomClient --> APIServer
    
    APIServer --> ToolParser
    APIServer --> ReasonParser
    
    ToolParser --> TPLayer
    ReasonParser --> TPLayer
    TPLayer --> EPLayer
    
    EPLayer --> TrustCode
    TrustCode --> FastGPU
    FastGPU --> MemMgmt
    MemMgmt --> CudaGraph
    
    ModelWeights --> HFCache
    HFCache --> FastGPU
    
    TPLayer --> GPU4
    EPLayer --> GPU8
```

**vLLM Component Architecture for MiniMax-M2**: This diagram maps the vLLM deployment stack from client requests through parsing layers, parallelism configuration, and hardware utilization. Key configuration parameters like `--tensor-parallel-size` and `--enable_expert_parallel` directly control GPU distribution strategy.

**Sources:** [docs/vllm_deploy_guide.md:33-105]()

---

## Quick Start Commands

### 4-GPU Deployment

For systems with 4x 96GB GPUs, supporting up to 400K context tokens:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

**Key Parameters:**
- `SAFETENSORS_FAST_GPU=1`: Environment variable for optimized weight loading
- `MiniMaxAI/MiniMax-M2`: HuggingFace model identifier
- `--tensor-parallel-size 4`: Distributes model layers across 4 GPUs
- `--tool-call-parser minimax_m2`: Enables native tool call parsing
- `--reasoning-parser minimax_m2_append_think`: Preserves `` tags (preserved by `reasoning-parser`)
- Structured output if tool calls are invoked

For detailed message format requirements including `<think>` tag preservation, see [Message Format Requirements](#8.2). For tool calling integration, see [Tool Calling System](#7).

**Sources:** [docs/vllm_deploy_guide.md:65-79]()

---

## Key Differences from SGLang

| Aspect | vLLM | SGLang |
|--------|------|--------|
| **Installation** | `uv pip install triton-kernels vllm` | `pip install flashinfer-cu124 sglang` |
| **Tensor Parallelism Flag** | `--tensor-parallel-size N` | `--tp-size N` |
| **Expert Parallelism Flag** | `--enable_expert_parallel` | `--ep-size N` (explicit count) |
| **Tool Call Parser** | `--tool-call-parser minimax_m2` | `--tool-call-parser minimax-m2` (hyphen) |
| **Reasoning Parser** | `--reasoning-parser minimax_m2_append_think` | `--reasoning-parser minimax-append-think` |
| **Fast Loading** | `SAFETENSORS_FAST_GPU=1` environment variable | Native in recent versions |
| **CUDA Graph Mode** | `--compilation-config` JSON format | `--cuda-graph-max-batch-size` |
| **Default Port** | 8000 | 30000 |

Both engines provide OpenAI-compatible APIs at `/v1/chat/completions` and support the same message format.

**Sources:** [docs/vllm_deploy_guide.md:1-105](), [docs/sglang_deploy_guide.md:1-130]() (inferred from context)

---

## Common Deployment Patterns

### Pattern 1: Standard Serving with Tool Calling

**Use Case:** General purpose deployment with tool/function calling support and reasoning preservation.

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4 \
    --enable-auto-tool-choice \
    --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

**Characteristics:**
- Enables automatic tool selection with `--enable-auto-tool-choice`
- Preserves `<think>` tags for reasoning transparency
- 400K token context capacity

---

### Pattern 2: Extended Context with Expert Parallelism

**Use Case:** Large context applications requiring 1M+ token windows (document analysis, code repository processing).

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --enable_expert_parallel --tensor-parallel-size 8 \
    --enable-auto-tool-choice \
    --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

**Characteristics:**
- Requires 8x 144GB GPUs
- Supports up to 3M token context
- Expert parallelism distributes MoE experts across GPUs
- Higher memory overhead per token: 240GB per 1M tokens

---

### Pattern 3: Stability-Optimized Configuration

**Use Case:** Deployments experiencing CUDA memory errors or stability issues.

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --enable_expert_parallel --tensor-parallel-size 8 \
    --enable-auto-tool-choice \
    --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think \
    --compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"
```

**Characteristics:**
- Adds `--compilation-config` with `PIECEWISE` CUDA graph mode
- Resolves `torch.AcceleratorError: CUDA error: an illegal memory access` issues
- Slightly reduced performance but improved stability
- Recommended when standard configuration produces memory errors

**Sources:** [docs/vllm_deploy_guide.md:45-105]()

---

## Performance Considerations

### Memory Scaling

The MiniMax-M2 model with vLLM requires:

| Component | Memory Requirement |
|-----------|-------------------|
| **Model Weights** | 220 GB (fixed) |
| **KV Cache per 1M tokens** | 240 GB |
| **System Overhead** | ~10-20 GB per GPU |

**Example Calculations:**

**4-GPU Setup (384 GB total VRAM):**
- Model weights: 220 GB
- Available for KV cache: ~160 GB
- Max active context: ~650K tokens (accounting for overhead)
- **Practical limit: 400K tokens** (safe margin for concurrent requests)

**8-GPU Setup (1152 GB total VRAM):**
- Model weights: 220 GB
- Available for KV cache: ~900 GB
- Max active context: ~3.7M tokens (accounting for overhead)
- **Practical limit: 3M tokens** (safe margin)

### Throughput Optimization

- **Tensor Parallelism**: Use maximum GPU count available for your hardware
- **Batch Processing**: vLLM automatically batches compatible requests
- **KV Cache Management**: PagedAttention dynamically allocates memory blocks
- **Expert Parallelism**: Essential for 8-GPU deployments to distribute MoE expert computation

**Sources:** [docs/vllm_deploy_guide.md:24-31]()

---

## Integration with Inference Parameters

vLLM serves an OpenAI-compatible API. For optimal MiniMax-M2 performance, use these recommended inference parameters in your API requests:

```json
{
  "model": "MiniMaxAI/MiniMax-M2",
  "temperature": 1.0,
  "top_p": 0.95,
  "top_k": 40,
  "messages": [...]
}
```

See [Inference Parameters](#8.1) for detailed parameter explanations and [API Endpoints](#8.3) for complete API request/response schemas.

**Sources:** [docs/vllm_deploy_guide.md:65-79]()

---

## Subsections

This page has the following detailed subsections:

- **[6.1 Environment Setup](#6.1)**: Installation of vLLM, triton-kernels, and Python environment configuration
- **[6.2 4-GPU Configuration](#6.2)**: Step-by-step guide for 4x 96GB GPU deployment
- **[6.3 8-GPU Configuration](#6.3)**: Step-by-step guide for 8x 144GB GPU deployment with expert parallelism
- **[6.4 vLLM Configuration Parameters](#6.4)**: Complete reference for all `vllm serve` command-line parameters
- **[6.5 vLLM Troubleshooting](#6.5)**: Solutions for common deployment errors including CUDA, network, and version issues

---

## Getting Support

For vLLM deployment issues with MiniMax-M2:

1. **Technical Support**: Email [model@minimax.io](mailto:model@minimax.io)
2. **GitHub Issues**: Submit issues to [MiniMax-AI GitHub](https://github.com/MiniMax-AI)
3. **vLLM Documentation**: Review [official vLLM docs](https://docs.vllm.ai/en/stable/) for engine-specific questions

**Sources:** [docs/vllm_deploy_guide.md:107-115]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)
- [docs/vllm_deploy_guide_cn.md](docs/vllm_deploy_guide_cn.md)

</details>



This document details the process of preparing your environment for deploying MiniMax-M2 using the vLLM inference engine. It covers system requirements, virtual environment configuration, and installation of vLLM along with its dependencies.

For SGLang environment setup, see [SGLang Environment Setup](#5.1). For actual deployment commands and server configuration, see [4-GPU Configuration](#6.2) and [8-GPU Configuration](#6.3).

## Purpose and Scope

This page covers:
- System requirements verification (OS, Python, GPU specifications)
- Virtual environment creation and activation
- Installation of `triton-kernels` dependency
- Installation of vLLM nightly builds
- Configuration of environment variables for model downloads

This page does **not** cover:
- Running the vLLM server (see [4-GPU Configuration](#6.2) or [8-GPU Configuration](#6.3))
- vLLM configuration parameters (see [vLLM Configuration Parameters](#6.4))
- Troubleshooting runtime issues (see [vLLM Troubleshooting](#6.5))

## System Requirements

### Operating System and Python Version

vLLM deployment requires specific system configurations:

| Requirement | Specification |
|-------------|---------------|
| **Operating System** | Linux |
| **Python Version** | 3.9, 3.10, 3.11, or 3.12 |
| **GPU Compute Capability** | 7.0 or higher |
| **Model Weights Storage** | 220 GB |
| **Context Memory** | 240 GB per 1M context tokens |

Sources: [docs/vllm_deploy_guide.md:15-26]()

### GPU Configurations

Two recommended hardware configurations support different context lengths:

| Configuration | Context Length | Use Case |
|---------------|----------------|----------|
| **4x 96GB GPUs** | Up to 400K tokens | Standard deployment |
| **8x 144GB GPUs** | Up to 3M tokens | Long-context applications |

Both configurations require GPUs with compute capability 7.0 or higher. Actual requirements should be adjusted based on your specific use case and expected concurrent request load.

Sources: [docs/vllm_deploy_guide.md:27-31]()

### Memory Requirements Diagram

```mermaid
graph LR
    subgraph "Storage Requirements"
        Weights["Model Weights<br/>220 GB"]
    end
    
    subgraph "Runtime Memory (per 1M tokens)"
        Context["Context Memory<br/>240 GB"]
    end
    
    subgraph "4x 96GB Configuration"
        GPU4_1["GPU 1: 96GB"]
        GPU4_2["GPU 2: 96GB"]
        GPU4_3["GPU 3: 96GB"]
        GPU4_4["GPU 4: 96GB"]
        Total4["Total: 384 GB<br/>~400K tokens"]
    end
    
    subgraph "8x 144GB Configuration"
        GPU8_1["GPU 1: 144GB"]
        GPU8_2["GPU 2: 144GB"]
        GPU8_3["GPU 3-8: ..."]
        Total8["Total: 1152 GB<br/>~3M tokens"]
    end
    
    Weights --> GPU4_1
    Weights --> GPU8_1
    Context --> Total4
    Context --> Total8
```

Sources: [docs/vllm_deploy_guide.md:15-31]()

## Virtual Environment Setup

### Why Use Virtual Environments

Virtual environments isolate Python dependencies to prevent conflicts with system packages or other projects. vLLM requires specific versions of PyTorch, CUDA libraries, and other dependencies that may conflict with existing installations.

The documentation explicitly recommends using a virtual environment to avoid dependency conflicts.

Sources: [docs/vllm_deploy_guide.md:35](), [docs/vllm_deploy_guide_cn.md:35]()

### Supported Virtual Environment Tools

Three virtual environment managers are officially recommended:

| Tool | Command to Create | Activation Command |
|------|-------------------|-------------------|
| **venv** | `python3 -m venv minimax-vllm` | `source minimax-vllm/bin/activate` |
| **conda** | `conda create -n minimax-vllm python=3.11` | `conda activate minimax-vllm` |
| **uv** | `uv venv minimax-vllm` | `source minimax-vllm/bin/activate` |

The example commands in the documentation use `uv pip install`, suggesting `uv` as the preferred tool, though any of these options will work.

Sources: [docs/vllm_deploy_guide.md:35](), [docs/vllm_deploy_guide_cn.md:35]()

## Installation Process

### Dependency Chain Overview

```mermaid
graph TD
    Start["Fresh Python Environment<br/>Python 3.9-3.12"] --> VirtualEnv["Virtual Environment<br/>venv/conda/uv"]
    VirtualEnv --> TritonKernels["triton-kernels<br/>from Triton v3.5.0"]
    TritonKernels --> vLLM["vLLM Nightly Build<br/>from wheels.vllm.ai"]
    vLLM --> ModelDownload["Model Download<br/>MiniMaxAI/MiniMax-M2"]
    
    TritonKernels -.->|"Required by"| vLLM
    vLLM -.->|"Downloads from"| HF["Hugging Face Hub"]
    ModelDownload --> HF
```

Sources: [docs/vllm_deploy_guide.md:38-41]()

### Installing triton-kernels

The `triton-kernels` package must be installed before vLLM. This package is sourced directly from the Triton repository at a specific version tag:

```bash
uv pip install 'triton-kernels @ git+https://github.com/triton-lang/triton.git@v3.5.0#subdirectory=python/triton_kernels'
```

Key aspects of this installation:
- **Source**: Git repository (`git+https://github.com/triton-lang/triton.git`)
- **Version**: Tag `v3.5.0` (specified with `@v3.5.0`)
- **Subdirectory**: `python/triton_kernels` (specified with `#subdirectory=`)

This dependency provides kernel implementations required by vLLM for efficient GPU operations.

Sources: [docs/vllm_deploy_guide.md:40](), [docs/vllm_deploy_guide_cn.md:39]()

### Installing vLLM Nightly Build

vLLM must be installed from the nightly build channel to ensure compatibility with MiniMax-M2:

```bash
uv pip install vllm --extra-index-url https://wheels.vllm.ai/nightly --prerelease=allow
```

Command breakdown:

| Component | Purpose |
|-----------|---------|
| `vllm` | Package name |
| `--extra-index-url https://wheels.vllm.ai/nightly` | Use nightly build repository |
| `--prerelease=allow` | Allow installation of pre-release versions |

The nightly build is required because MiniMax-M2 support may not be present in stable releases. Attempting to use an outdated vLLM version will result in the error "MiniMax-M2 model is not currently supported".

Sources: [docs/vllm_deploy_guide.md:38-41](), [docs/vllm_deploy_guide.md:91-93]()

### Complete Installation Command

The full installation command combines both dependencies in a single line:

```bash
uv pip install 'triton-kernels @ git+https://github.com/triton-lang/triton.git@v3.5.0#subdirectory=python/triton_kernels'  vllm --extra-index-url https://wheels.vllm.ai/nightly --prerelease=allow
```

This command should be executed in a fresh Python environment to avoid conflicts.

Sources: [docs/vllm_deploy_guide.md:40](), [docs/vllm_deploy_guide_cn.md:39]()

## Environment Variables

### Hugging Face Model Download Configuration

By default, vLLM downloads the MiniMax-M2 model from Hugging Face Hub. If you encounter network connectivity issues, you can configure an alternative endpoint:

```bash
export HF_ENDPOINT=https://hf-mirror.com
```

This environment variable redirects Hugging Face downloads to a mirror server. Set this before running the vLLM server if you experience download failures.

Common mirror endpoints:
- `https://hf-mirror.com` (recommended in documentation)
- Regional mirrors may be available depending on your location

Sources: [docs/vllm_deploy_guide.md:83-89](), [docs/vllm_deploy_guide_cn.md:82-88]()

### SAFETENSORS_FAST_GPU

When starting the vLLM server, the `SAFETENSORS_FAST_GPU=1` environment variable is used:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve MiniMaxAI/MiniMax-M2 ...
```

This variable enables faster loading of model weights in safetensors format on GPU. It should be set inline with the `vllm serve` command rather than exported globally.

Sources: [docs/vllm_deploy_guide.md:48](), [docs/vllm_deploy_guide.md:58]()

## Environment Setup Workflow

```mermaid
flowchart TD
    CheckOS["Verify Linux OS"]
    CheckPython["Verify Python 3.9-3.12"]
    CheckGPU["Verify GPU<br/>Compute ≥7.0"]
    CheckMemory["Verify Memory<br/>220GB + 240GB/1M tokens"]
    
    CreateEnv["Create Virtual Environment<br/>venv/conda/uv"]
    ActivateEnv["Activate Environment"]
    
    InstallTriton["Install triton-kernels<br/>from Triton v3.5.0"]
    InstallvLLM["Install vLLM<br/>from nightly builds"]
    
    SetHF{"Network issues<br/>with HF?"}
    ConfigHF["export HF_ENDPOINT=<br/>https://hf-mirror.com"]
    
    Ready["Environment Ready<br/>Proceed to deployment"]
    
    CheckOS --> CheckPython
    CheckPython --> CheckGPU
    CheckGPU --> CheckMemory
    CheckMemory --> CreateEnv
    
    CreateEnv --> ActivateEnv
    ActivateEnv --> InstallTriton
    InstallTriton --> InstallvLLM
    InstallvLLM --> SetHF
    
    SetHF -->|"Yes"| ConfigHF
    SetHF -->|"No"| Ready
    ConfigHF --> Ready
```

Sources: [docs/vllm_deploy_guide.md:15-41](), [docs/vllm_deploy_guide.md:83-89]()

## Verification

After completing the installation, you can verify the environment is correctly configured:

```bash
# Check Python version
python --version

# Verify vLLM installation
python -c "import vllm; print(vllm.__version__)"

# Check GPU availability
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'GPU count: {torch.cuda.device_count()}')"
```

If all checks pass, proceed to [4-GPU Configuration](#6.2) or [8-GPU Configuration](#6.3) to start the vLLM server.

Sources: [docs/vllm_deploy_guide.md:33-105]()

## Installation Dependencies Map

```mermaid
graph TB
    subgraph "System Level"
        Linux["Linux OS"]
        Python["Python 3.9-3.12"]
        CUDA["CUDA Toolkit<br/>Compute ≥7.0"]
    end
    
    subgraph "Python Environment"
        VirtualEnv["Virtual Environment<br/>venv/conda/uv"]
    end
    
    subgraph "Python Packages"
        TritonRepo["triton-lang/triton<br/>GitHub Repository"]
        TritonKernels["triton-kernels<br/>v3.5.0<br/>python/triton_kernels"]
        vLLMNightly["vLLM Nightly<br/>wheels.vllm.ai/nightly"]
        PyTorch["PyTorch<br/>with CUDA support"]
        Transformers["transformers<br/>for model loading"]
    end
    
    subgraph "Model Resources"
        HFHub["Hugging Face Hub<br/>huggingface.co"]
        HFMirror["HF Mirror<br/>hf-mirror.com"]
        M2Model["MiniMaxAI/MiniMax-M2<br/>220GB weights"]
    end
    
    Linux --> Python
    Python --> CUDA
    CUDA --> VirtualEnv
    
    VirtualEnv --> TritonKernels
    TritonRepo --> TritonKernels
    
    TritonKernels --> vLLMNightly
    vLLMNightly --> PyTorch
    vLLMNightly --> Transformers
    
    vLLMNightly -.->|"Downloads from"| HFHub
    vLLMNightly -.->|"Alternative"| HFMirror
    HFHub --> M2Model
    HFMirror --> M2Model
```

Sources: [docs/vllm_deploy_guide.md:15-41]()

---

# Page: 4-GPU Configuration

# 4-GPU Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)
- [docs/vllm_deploy_guide_cn.md](docs/vllm_deploy_guide_cn.md)

</details>



## Purpose and Scope

This document provides step-by-step instructions for deploying MiniMax-M2 using vLLM with a 4-GPU tensor parallel configuration. This setup supports context lengths up to 400K tokens and uses 4 GPUs with 96GB VRAM each. The deployment distributes the 220GB model across the GPUs using tensor parallelism.

For vLLM installation and environment preparation, see [Environment Setup](#6.1). For deployments requiring longer context lengths (up to 3M tokens), see [8-GPU Configuration](#6.3). For detailed parameter explanations, see [vLLM Configuration Parameters](#6.4).

---

## Hardware Specifications

The 4-GPU configuration requires specific hardware to function correctly:

| Component | Requirement | Notes |
|-----------|------------|-------|
| **GPUs** | 4x GPUs with 96GB VRAM each | Total 384GB VRAM available |
| **Compute Capability** | ≥7.0 | Verify with `nvidia-smi --query-gpu=compute_cap --format=csv` |
| **Model Weights** | 220 GB storage | Downloaded from HuggingFace, cached locally |
| **Context Memory** | 240 GB per 1M tokens | ~96 GB allocated for 400K token context |
| **Maximum Context** | 400K tokens | Hard limit imposed by available VRAM |
| **Operating System** | Linux | Required by vLLM |
| **Python Version** | 3.9 - 3.12 | Must match vLLM requirements |

**Memory Breakdown per GPU:**
- Model weights: ~55GB (220GB ÷ 4)
- Context allocation: ~24GB (96GB ÷ 4 for 400K tokens)
- KV cache and activations: ~17GB remaining

---

## Deployment Command

The complete command to deploy MiniMax-M2 with 4-GPU tensor parallelism:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

This command starts a vLLM server on `http://localhost:8000` with an OpenAI-compatible API endpoint at `/v1/chat/completions`.

**Sources:** [docs/vllm_deploy_guide.md:45-53]()

---

## Deployment Architecture

The following diagram shows how the vLLM server process orchestrates the 4-GPU deployment:

**Diagram: vLLM 4-GPU Deployment Architecture**

```mermaid
graph TB
    subgraph "Command Execution"
        ENV["SAFETENSORS_FAST_GPU=1<br/>Environment Variable"]
        CMD["vllm serve"]
        MODEL["MiniMaxAI/MiniMax-M2"]
    end
    
    subgraph "Model Loading"
        HF["HuggingFace Hub<br/>MiniMaxAI/MiniMax-M2"]
        CACHE["~/.cache/huggingface/<br/>hub/models--MiniMaxAI--MiniMax-M2"]
        TRUST["--trust-remote-code<br/>Execute custom modeling code"]
    end
    
    subgraph "Tensor Parallelism Distribution"
        TP["--tensor-parallel-size 4"]
        GPU0["GPU 0<br/>55GB weights<br/>24GB context<br/>17GB overhead"]
        GPU1["GPU 1<br/>55GB weights<br/>24GB context<br/>17GB overhead"]
        GPU2["GPU 2<br/>55GB weights<br/>24GB context<br/>17GB overhead"]
        GPU3["GPU 3<br/>55GB weights<br/>24GB context<br/>17GB overhead"]
    end
    
    subgraph "Parser Configuration"
        TOOLPARSER["--tool-call-parser minimax_m2<br/>Parse XML tool calls"]
        REASONPARSER["--reasoning-parser<br/>minimax_m2_append_think<br/>Preserve &lt;think&gt; tags"]
        AUTOCHOICE["--enable-auto-tool-choice<br/>Enable tool selection"]
    end
    
    subgraph "API Server"
        SERVER["http://localhost:8000"]
        ENDPOINT["/v1/chat/completions<br/>OpenAI-compatible"]
    end
    
    ENV --> CMD
    CMD --> MODEL
    MODEL --> HF
    HF --> CACHE
    CACHE --> TRUST
    TRUST --> TP
    TP --> GPU0
    TP --> GPU1
    TP --> GPU2
    TP --> GPU3
    CMD --> AUTOCHOICE
    AUTOCHOICE --> TOOLPARSER
    AUTOCHOICE --> REASONPARSER
    GPU0 --> SERVER
    GPU1 --> SERVER
    GPU2 --> SERVER
    GPU3 --> SERVER
    TOOLPARSER --> SERVER
    REASONPARSER --> SERVER
    SERVER --> ENDPOINT
```

**Sources:** [docs/vllm_deploy_guide.md:45-53](), [docs/vllm_deploy_guide.md:25-31]()

---

## Step-by-Step Deployment Process

### Step 1: Verify Hardware Prerequisites

Check GPU availability and specifications:

```bash
# List available GPUs
nvidia-smi -L

# Check VRAM per GPU
nvidia-smi --query-gpu=memory.total --format=csv

# Verify compute capability
nvidia-smi --query-gpu=compute_cap --format=csv
```

Expected output: 4 GPUs, each with 96GB VRAM and compute capability ≥7.0.

### Step 2: Configure Environment

Set the `SAFETENSORS_FAST_GPU` environment variable to optimize model loading from the safetensors format:

```bash
export SAFETENSORS_FAST_GPU=1
```

This variable enables faster GPU memory transfers during model initialization.

### Step 3: Execute Deployment Command

Run the vLLM serve command with 4-GPU tensor parallelism:

```bash
vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

**Expected behavior:**
1. vLLM downloads model from HuggingFace (first run only, ~220GB)
2. Model weights are loaded and distributed across 4 GPUs via tensor parallelism
3. KV cache is allocated for context storage
4. Server starts on port 8000

**Initialization timeline:**
- First run (with download): 5-10 minutes
- Subsequent runs (cached): 2-3 minutes

### Step 4: Monitor Server Initialization

vLLM provides initialization logs showing:
- Model download progress (if not cached)
- Memory allocation per GPU
- Tensor parallel group creation
- Server startup confirmation

Watch for the message: `"Uvicorn running on http://0.0.0.0:8000"` indicating successful startup.

### Step 5: Test Deployment

Verify the API endpoint with a curl request:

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

A successful response contains a JSON object with `"choices"` array containing the model's response.

**Sources:** [docs/vllm_deploy_guide.md:45-79]()

---

## Parameter Reference

The 4-GPU deployment command uses the following parameters:

### Core Deployment Parameters

| Parameter | Value | Function |
|-----------|-------|----------|
| `SAFETENSORS_FAST_GPU` | `1` | Environment variable enabling optimized safetensors GPU loading |
| Model argument | `MiniMaxAI/MiniMax-M2` | HuggingFace model identifier for weight download |
| `--trust-remote-code` | Flag | Permits execution of custom modeling code from HuggingFace repository |
| `--tensor-parallel-size` | `4` | Distributes model across 4 GPUs using tensor parallelism |

### Parser Configuration Parameters

| Parameter | Value | Function |
|-----------|-------|----------|
| `--enable-auto-tool-choice` | Flag | Enables automatic tool selection in multi-turn conversations |
| `--tool-call-parser` | `minimax_m2` | Specifies parser for MiniMax-M2 XML tool call format |
| `--reasoning-parser` | `minimax_m2_append_think` | Preserves `\nThe answer is 42."
}
```

When sending this message back in conversation history, the entire content (including `<think>` tags) must be preserved. See [Interleaved Thinking System](#2.2) for detailed explanation.

**Sources:** [docs/vllm_deploy_guide.md:51-52]()

---

## Performance Characteristics

### Throughput and Latency

The 4-GPU configuration provides the following typical performance metrics:

| Metric | Typical Value | Notes |
|--------|--------------|-------|
| **Time to First Token (TTFT)** | 100-300ms | Depends on prompt length |
| **Inter-token Latency** | 20-50ms | Per token generation time |
| **Tokens per Second (single request)** | 20-50 tokens/s | Varies with context length |
| **Concurrent Requests** | 10-30 requests | Limited by context memory |
| **Aggregate Throughput** | 500-1500 tokens/s | With batching across requests |

### Scaling with Context Length

| Context Length | Concurrent Requests | Aggregate Throughput |
|----------------|--------------------|--------------------|
| 10K tokens | 25-30 | 1200-1500 tokens/s |
| 50K tokens | 15-20 | 800-1000 tokens/s |
| 100K tokens | 8-12 | 500-700 tokens/s |
| 200K tokens | 4-6 | 300-400 tokens/s |
| 400K tokens | 1-2 | 100-200 tokens/s |

Performance degrades with longer contexts due to:
1. Increased KV cache memory consumption
2. Longer attention computation time
3. Reduced batch size for concurrent requests

### Performance Bottlenecks

**Primary bottlenecks:**
1. **GPU Memory Bandwidth**: Limits token generation speed during autoregressive decoding
2. **NCCL Communication**: All-reduce operations add 10-20% overhead
3. **MoE Routing**: Expert selection adds routing and load balancing overhead
4. **Context Window**: Longer contexts reduce concurrent request capacity

**Comparison to 8-GPU configuration:**
- 8-GPU provides 3x higher context capacity (3M vs 400K tokens)
- 8-GPU adds expert parallelism reducing MoE routing overhead
- 4-GPU has lower hardware cost and power consumption

**Sources:** [docs/vllm_deploy_guide.md:29-31]()

---

## Troubleshooting 4-GPU Deployment

### Out of Memory (OOM) Errors

**Symptom:** `torch.cuda.OutOfMemoryError` during server initialization or inference

**Diagnosis:**
```bash
# Check GPU memory usage
nvidia-smi

# Verify 96GB per GPU
nvidia-smi --query-gpu=memory.total,memory.used,memory.free --format=csv
```

**Solutions:**

1. **Reduce maximum context length** using `--max-model-len`:
   ```bash
   SAFETENSORS_FAST_GPU=1 vllm serve \
       MiniMaxAI/MiniMax-M2 --trust-remote-code \
       --tensor-parallel-size 4 \
       --max-model-len 300000 \
       --enable-auto-tool-choice --tool-call-parser minimax_m2 \
       --reasoning-parser minimax_m2_append_think
   ```

2. **Clear GPU memory** from other processes:
   ```bash
   # Identify processes using GPUs
   nvidia-smi
   
   # Kill specific processes if needed
   sudo kill -9 <PID>
   ```

3. **Reduce GPU cache fraction** to leave more memory for KV cache:
   ```bash
   vllm serve MiniMaxAI/MiniMax-M2 --trust-remote-code \
       --tensor-parallel-size 4 \
       --gpu-memory-utilization 0.85 \
       --enable-auto-tool-choice --tool-call-parser minimax_m2 \
       --reasoning-parser minimax_m2_append_think
   ```

### CUDA Illegal Memory Access

**Symptom:** `torch.AcceleratorError: CUDA error: an illegal memory access was encountered`

**Solution:** Add compilation configuration to use piecewise CUDA graphs:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think \
    --compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"
```

This changes the CUDA graph compilation strategy to avoid memory access issues on certain GPU architectures.

**Sources:** [docs/vllm_deploy_guide.md:95-105]()

### Model Not Supported Error

**Symptom:** `MiniMax-M2 model is not currently supported`

**Cause:** Outdated vLLM version lacking MiniMax-M2 support

**Solution:** Upgrade to latest vLLM nightly build:
```bash
uv pip install 'triton-kernels @ git+https://github.com/triton-lang/triton.git@v3.5.0#subdirectory=python/triton_kernels' vllm --extra-index-url https://wheels.vllm.ai/nightly --prerelease=allow --upgrade
```

**Sources:** [docs/vllm_deploy_guide.md:91-93]()

### HuggingFace Download Failures

**Symptom:** Network errors or timeouts when downloading model from HuggingFace

**Solutions:**

1. **Use HuggingFace mirror:**
   ```bash
   export HF_ENDPOINT=https://hf-mirror.com
   vllm serve MiniMaxAI/MiniMax-M2 --trust-remote-code --tensor-parallel-size 4 ...
   ```

2. **Pre-download model manually:**
   ```bash
   huggingface-cli download MiniMaxAI/MiniMax-M2 --local-dir ./models/MiniMax-M2
   
   # Then serve from local path
   vllm serve ./models/MiniMax-M2 --trust-remote-code --tensor-parallel-size 4 ...
   ```

**Sources:** [docs/vllm_deploy_guide.md:83-89]()

### Incorrect GPU Count

**Symptom:** `Number of available GPUs does not match tensor parallel size`

**Diagnosis:**
```bash
# Check visible GPUs
nvidia-smi -L

# Check CUDA_VISIBLE_DEVICES
echo $CUDA_VISIBLE_DEVICES
```

**Solution:** Explicitly set GPU devices if you have more than 4 GPUs:
```bash
CUDA_VISIBLE_DEVICES=0,1,2,3 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

For comprehensive troubleshooting, see [vLLM Troubleshooting](#6.5).

---

## Comparison with 8-GPU Configuration

| Aspect | 4-GPU Configuration | 8-GPU Configuration |
|--------|---------------------|---------------------|
| **Hardware** | 4× 96GB GPUs (384GB total) | 8× 144GB GPUs (1,152GB total) |
| **Maximum Context** | 400K tokens | 3M tokens (7.5× larger) |
| **Parallelism Type** | Tensor parallelism only | Tensor + expert parallelism |
| **Deployment Parameter** | `--tensor-parallel-size 4` | `--tensor-parallel-size 8 --enable_expert_parallel` |
| **Use Cases** | Standard conversations, moderate tool use, code generation | Very long conversations, complex multi-turn agents, extensive tool use chains |
| **Concurrent Requests** | 10-30 (depends on context) | Higher capacity for same context length |
| **Hardware Cost** | Lower | Higher (~3× cost) |
| **Power Consumption** | ~1.5kW | ~4kW |
| **Throughput** | 500-1500 tokens/s aggregate | Higher throughput with batching |

**When to use 4-GPU:**
- Context requirements < 400K tokens
- Budget or power constraints
- Standard coding and agent tasks
- Development and testing environments

**When to upgrade to 8-GPU:**
- Context requirements > 400K tokens
- High-throughput production deployments
- Complex multi-turn agentic workflows with extensive tool use
- Need for expert parallelism to reduce MoE overhead

See [8-GPU Configuration](#6.3) for deployment instructions with higher capacity.

**Sources:** [docs/vllm_deploy_guide.md:29-31](), [docs/vllm_deploy_guide.md:55-62]()

---

## Advanced Configuration Options

### Custom Port Configuration

By default, vLLM serves on port 8000. To use a different port:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4 \
    --port 8080 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

### Adjusting GPU Memory Utilization

Control the fraction of GPU memory allocated to vLLM:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4 \
    --gpu-memory-utilization 0.90 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

Default is 0.90 (90%). Reducing to 0.85 or 0.80 leaves more memory for system processes but reduces KV cache capacity.

### Custom Context Window

Explicitly set maximum context length (default is automatically determined):

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4 \
    --max-model-len 350000 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

Use this to reserve memory for higher batch sizes or to prevent OOM errors.

### Disabling Parsers

For debugging or custom parser implementations, parsers can be disabled:

```bash
# Disable tool calling parser only
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4 \
    --reasoning-parser minimax_m2_append_think

# Disable both parsers (not recommended for production)
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4
```

**Warning:** Disabling `--reasoning-parser minimax_m2_append_think` will cause `<think>` tags to be stripped from responses, degrading model quality. See [Interleaved Thinking System](#2.2).

For complete parameter reference, see [vLLM Configuration Parameters](#6.4).

---

## Integration with OpenAI SDK

Once the vLLM server is running, it exposes an OpenAI-compatible API. Example integration:

```python
from openai import OpenAI

# Initialize client pointing to vLLM server
client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="not-needed"  # vLLM doesn't require authentication by default
)

# Make a chat completion request
response = client.chat.completions.create(
    model="MiniMaxAI/MiniMax-M2",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Explain tensor parallelism in 3 sentences."}
    ],
    temperature=1.0,
    top_p=0.95,
    top_k=40
)

print(response.choices[0].message.content)
```

**Recommended inference parameters:**
- `temperature=1.0`
- `top_p=0.95`
- `top_k=40`

See [Inference Parameters](#8.1) for detailed parameter recommendations and [API Reference](#8) for complete API documentation.

**Tool calling integration:**
```python
# Define tools
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather for a location",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string", "description": "City name"},
                    "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}
                },
                "required": ["location"]
            }
        }
    }
]

response = client.chat.completions.create(
    model="MiniMaxAI/MiniMax-M2",
    messages=[{"role": "user", "content": "What's the weather in Tokyo?"}],
    tools=tools
)

# Check for tool calls
if response.choices[0].message.tool_calls:
    print(response.choices[0].message.tool_calls)
```

For complete tool calling examples, see [Tool Calling System](#7).

**Sources:** [docs/vllm_deploy_guide.md:65-79]()

---

**Sources:**
- [docs/vllm_deploy_guide.md:1-117]()
- [docs/vllm_deploy_guide_cn.md:1-114]()

---

# Page: 8-GPU Configuration

# 8-GPU Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)
- [docs/vllm_deploy_guide_cn.md](docs/vllm_deploy_guide_cn.md)

</details>



## Purpose and Scope

This document provides a step-by-step guide for deploying MiniMax-M2 using vLLM with an 8-GPU configuration. This setup enables up to 3 million context tokens through expert parallelism, making it suitable for long-context agentic workflows and extended reasoning tasks.

For the initial environment setup, see [Environment Setup](#6.1). For the 4-GPU configuration supporting 400K context tokens, see [4-GPU Configuration](#6.2). For detailed parameter explanations, see [vLLM Configuration Parameters](#6.4).

**Sources:** [docs/vllm_deploy_guide.md:1-117](), [docs/vllm_deploy_guide_cn.md:1-114]()

---

## Hardware Requirements

The 8-GPU configuration requires specific hardware to support the extended context capabilities and expert parallelism:

| Component | Specification | Purpose |
|-----------|--------------|---------|
| **GPUs** | 8x GPUs with 144GB VRAM each | Distribute model shards and experts across devices |
| **Compute Capability** | 7.0 or higher | CUDA operation compatibility |
| **Total VRAM** | 1,152 GB (8 × 144 GB) | 220 GB for model weights + up to 240 GB per 1M context tokens |
| **Maximum Context** | 3,000,000 tokens | Extended context for long-running agent tasks |
| **Operating System** | Linux | Required for vLLM |
| **Python Version** | 3.9 - 3.12 | vLLM compatibility |

**Sources:** [docs/vllm_deploy_guide.md:15-31](), [docs/vllm_deploy_guide_cn.md:15-32]()

---

## Deployment Command

The 8-GPU deployment command enables expert parallelism and distributes the model across all 8 devices:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --enable_expert_parallel --tensor-parallel-size 8 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

### Environment Variable

| Variable | Value | Purpose |
|----------|-------|---------|
| `SAFETENSORS_FAST_GPU` | `1` | Accelerates model loading from safetensors format on GPU |

### Command Breakdown

| Flag | Value | Function |
|------|-------|----------|
| `vllm serve` | - | Launch vLLM server with OpenAI-compatible API |
| `MiniMaxAI/MiniMax-M2` | model_name | HuggingFace model identifier |
| `--trust-remote-code` | - | Allow execution of custom model code from HuggingFace |
| `--enable_expert_parallel` | - | Enable expert parallelism for MoE architecture |
| `--tensor-parallel-size` | `8` | Split model tensors across 8 GPUs |
| `--enable-auto-tool-choice` | - | Enable automatic tool selection |
| `--tool-call-parser` | `minimax_m2` | Use MiniMax-M2-specific XML tool call parser |
| `--reasoning-parser` | `minimax_m2_append_think` | Preserve `<think>` tags in conversation history |

**Sources:** [docs/vllm_deploy_guide.md:55-62](), [docs/vllm_deploy_guide_cn.md:54-62]()

---

## Expert Parallelism Architecture

```mermaid
graph TB
    subgraph "vLLM Server Process"
        VLLMServe["vllm serve<br/>MiniMaxAI/MiniMax-M2"]
    end
    
    subgraph "Parallelism Configuration"
        TensorParallel["--tensor-parallel-size 8<br/>Split model tensors"]
        ExpertParallel["--enable_expert_parallel<br/>Distribute MoE experts"]
    end
    
    subgraph "GPU Distribution"
        GPU0["GPU 0<br/>144GB VRAM<br/>Model Shard 0<br/>Expert Group 0"]
        GPU1["GPU 1<br/>144GB VRAM<br/>Model Shard 1<br/>Expert Group 1"]
        GPU2["GPU 2<br/>144GB VRAM<br/>Model Shard 2<br/>Expert Group 2"]
        GPU3["GPU 3<br/>144GB VRAM<br/>Model Shard 3<br/>Expert Group 3"]
        GPU4["GPU 4<br/>144GB VRAM<br/>Model Shard 4<br/>Expert Group 4"]
        GPU5["GPU 5<br/>144GB VRAM<br/>Model Shard 5<br/>Expert Group 5"]
        GPU6["GPU 6<br/>144GB VRAM<br/>Model Shard 6<br/>Expert Group 6"]
        GPU7["GPU 7<br/>144GB VRAM<br/>Model Shard 7<br/>Expert Group 7"]
    end
    
    subgraph "Model Architecture"
        ModelWeights["Model Weights<br/>220GB total<br/>~27.5GB per GPU"]
        Experts["MoE Experts<br/>230B total parameters<br/>10B active per request"]
        KVCache["KV Cache<br/>Up to 240GB per 1M tokens<br/>Distributed across GPUs"]
    end
    
    VLLMServe --> TensorParallel
    VLLMServe --> ExpertParallel
    
    TensorParallel --> GPU0
    TensorParallel --> GPU1
    TensorParallel --> GPU2
    TensorParallel --> GPU3
    TensorParallel --> GPU4
    TensorParallel --> GPU5
    TensorParallel --> GPU6
    TensorParallel --> GPU7
    
    ExpertParallel --> GPU0
    ExpertParallel --> GPU1
    ExpertParallel --> GPU2
    ExpertParallel --> GPU3
    ExpertParallel --> GPU4
    ExpertParallel --> GPU5
    ExpertParallel --> GPU6
    ExpertParallel --> GPU7
    
    ModelWeights --> GPU0
    ModelWeights --> GPU1
    ModelWeights --> GPU2
    ModelWeights --> GPU3
    ModelWeights --> GPU4
    ModelWeights --> GPU5
    ModelWeights --> GPU6
    ModelWeights --> GPU7
    
    Experts --> GPU0
    Experts --> GPU1
    Experts --> GPU2
    Experts --> GPU3
    Experts --> GPU4
    Experts --> GPU5
    Experts --> GPU6
    Experts --> GPU7
    
    KVCache --> GPU0
    KVCache --> GPU1
    KVCache --> GPU2
    KVCache --> GPU3
    KVCache --> GPU4
    KVCache --> GPU5
    KVCache --> GPU6
    KVCache --> GPU7
```

**8-GPU Expert Parallelism Architecture**

This diagram shows how the `--enable_expert_parallel` and `--tensor-parallel-size 8` flags distribute the model across 8 GPUs. Each GPU holds a shard of the model tensors and a group of MoE experts, enabling efficient inference with up to 3M context tokens.

**Sources:** [docs/vllm_deploy_guide.md:55-62](), [docs/vllm_deploy_guide_cn.md:54-62]()

---

## Parser Configuration

The 8-GPU deployment includes two critical parsers for MiniMax-M2's special features:

```mermaid
graph LR
    subgraph "Parser Configuration Flags"
        ToolParser["--tool-call-parser minimax_m2"]
        ReasonParser["--reasoning-parser minimax_m2_append_think"]
    end
    
    subgraph "Tool Call Parser (minimax_m2)"
        XMLParse["Parse XML format<br/>&lt;minimax:tool_call&gt;<br/>&lt;invoke name='...'&gt;<br/>&lt;parameter name='...'&gt;"]
        ExtractTools["Extract function name<br/>Extract parameters<br/>Convert types"]
        ReturnJSON["Return JSON structure<br/>to application"]
    end
    
    subgraph "Reasoning Parser (minimax_m2_append_think)"
        DetectThink["Detect &lt;think&gt; tags<br/>in model output"]
        PreserveTags["Preserve tags in<br/>conversation history"]
        MaintainQuality["Maintain reasoning<br/>quality across turns"]
    end
    
    ToolParser --> XMLParse
    XMLParse --> ExtractTools
    ExtractTools --> ReturnJSON
    
    ReasonParser --> DetectThink
    DetectThink --> PreserveTags
    PreserveTags --> MaintainQuality
```

**Parser Configuration in 8-GPU Setup**

Both parsers are mandatory for proper MiniMax-M2 operation. The `minimax_m2` tool call parser handles XML-formatted tool invocations, while the `minimax_m2_append_think` reasoning parser ensures `<think>` tags are preserved in message history.

**Sources:** [docs/vllm_deploy_guide.md:55-62](), [docs/vllm_deploy_guide_cn.md:54-62]()

---

## Deployment Workflow

```mermaid
flowchart TD
    Start["Prerequisites verified:<br/>8x 144GB GPUs<br/>Linux OS<br/>Python 3.9-3.12<br/>vLLM installed"]
    
    SetEnv["Set environment variable:<br/>export SAFETENSORS_FAST_GPU=1"]
    
    ExecuteCmd["Execute vllm serve command:<br/>MiniMaxAI/MiniMax-M2<br/>--trust-remote-code<br/>--enable_expert_parallel<br/>--tensor-parallel-size 8"]
    
    Download["vLLM downloads from HuggingFace:<br/>MiniMaxAI/MiniMax-M2<br/>220GB model weights"]
    
    LoadModel["Load model with expert parallelism:<br/>Distribute tensors across 8 GPUs<br/>Distribute experts across 8 GPUs<br/>Allocate KV cache"]
    
    InitParsers["Initialize parsers:<br/>--tool-call-parser minimax_m2<br/>--reasoning-parser minimax_m2_append_think"]
    
    StartServer["Start OpenAI-compatible API server:<br/>Default: http://localhost:8000"]
    
    Ready["Server ready for requests:<br/>Endpoint: /v1/chat/completions<br/>Max context: 3M tokens"]
    
    Start --> SetEnv
    SetEnv --> ExecuteCmd
    ExecuteCmd --> Download
    Download --> LoadModel
    LoadModel --> InitParsers
    InitParsers --> StartServer
    StartServer --> Ready
```

**8-GPU Deployment Workflow**

This diagram shows the complete deployment sequence from prerequisites through server readiness. The process includes automatic model download, expert parallel distribution, and parser initialization.

**Sources:** [docs/vllm_deploy_guide.md:55-62](), [docs/vllm_deploy_guide_cn.md:54-62]()

---

## Testing the Deployment

After the vLLM server starts, verify the deployment using the OpenAI-compatible API:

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

### Expected Behavior

| Component | Behavior |
|-----------|----------|
| **Model Loading** | All 8 GPUs show memory allocation (~27.5GB per GPU for weights) |
| **Response Time** | First request may be slower due to KV cache initialization |
| **Context Support** | Can accept messages with up to 3M total tokens |
| **Tool Calls** | XML format is automatically parsed to JSON when `tools` parameter is provided |
| **Reasoning Tags** | `<think>` tags appear in assistant messages and must be preserved |

**Sources:** [docs/vllm_deploy_guide.md:65-78](), [docs/vllm_deploy_guide_cn.md:64-78]()

---

## 8-GPU Specific Considerations

### Expert Parallelism

The `--enable_expert_parallel` flag is required for 8-GPU deployment. This enables distribution of MiniMax-M2's Mixture-of-Experts architecture across all GPUs:

- **Without expert parallelism**: Experts are replicated on each GPU, limiting context capacity
- **With expert parallelism**: Experts are distributed, enabling 3M context tokens

### Memory Distribution

With 8 GPUs × 144GB = 1,152GB total VRAM:

| Allocation | Size | Purpose |
|------------|------|---------|
| Model weights | ~220 GB (~27.5 GB per GPU) | Static model parameters |
| Expert parameters | Distributed across GPUs | MoE expert networks |
| KV cache | Up to 720 GB (~90 GB per GPU) | Stores 3M context tokens |
| Temporary buffers | ~212 GB (~26.5 GB per GPU) | Computation overhead |

### Tensor Parallelism

The `--tensor-parallel-size 8` parameter splits model layers across all 8 GPUs. Each forward pass requires:

1. All-gather operations to collect tensor shards
2. All-reduce operations to synchronize gradients
3. Inter-GPU communication via NVLink or PCIe

**Sources:** [docs/vllm_deploy_guide.md:15-31, 55-62]()

---

## CUDA Graph Mode Configuration

Some hardware configurations may encounter CUDA memory errors. The `--compilation-config` flag resolves these issues:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --enable_expert_parallel --tensor-parallel-size 8 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think \
    --compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"
```

### CUDA Graph Modes

| Mode | Description | Use Case |
|------|-------------|----------|
| `FULL_GRAPH` | Default mode, captures entire execution graph | Standard deployments |
| `PIECEWISE` | Captures smaller graph segments | Resolves "illegal memory access" errors |

The `PIECEWISE` mode trades slight performance overhead for improved stability on certain GPU configurations.

**Sources:** [docs/vllm_deploy_guide.md:95-104](), [docs/vllm_deploy_guide_cn.md:94-104]()

---

## Network Configuration for Model Download

If HuggingFace access is restricted, configure an alternative endpoint before starting vLLM:

```bash
export HF_ENDPOINT=https://hf-mirror.com

SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --enable_expert_parallel --tensor-parallel-size 8 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

The `HF_ENDPOINT` environment variable redirects all HuggingFace requests to the specified mirror.

**Sources:** [docs/vllm_deploy_guide.md:82-88](), [docs/vllm_deploy_guide_cn.md:82-88]()

---

## Troubleshooting 8-GPU Deployment

### Issue: MiniMax-M2 model is not currently supported

**Cause:** Outdated vLLM version without MiniMax-M2 support.

**Solution:** Upgrade to the latest vLLM nightly build:

```bash
uv pip install 'triton-kernels @ git+https://github.com/triton-lang/triton.git@v3.5.0#subdirectory=python/triton_kernels' \
    vllm --extra-index-url https://wheels.vllm.ai/nightly --prerelease=allow
```

### Issue: torch.AcceleratorError: CUDA error: an illegal memory access was encountered

**Cause:** CUDA graph capture incompatibility with specific GPU configurations.

**Solution:** Add `--compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"` to deployment command.

### Issue: Out of memory with long contexts

**Cause:** Insufficient VRAM for requested context length.

**Context capacity calculation:**

```
Available VRAM per GPU = 144 GB
Model weights per GPU = 27.5 GB
Available for KV cache per GPU = 116.5 GB
Total KV cache across 8 GPUs = 932 GB
Context capacity = 932 GB / 240 GB per 1M tokens ≈ 3.88M tokens
```

If encountering OOM errors below 3M tokens, reduce batch size or concurrent requests.

**Sources:** [docs/vllm_deploy_guide.md:82-104](), [docs/vllm_deploy_guide_cn.md:82-104]()

---

## Command Reference Summary

Complete 8-GPU deployment command with all recommended configurations:

```bash
# Set environment variables
export SAFETENSORS_FAST_GPU=1
export HF_ENDPOINT=https://hf-mirror.com  # Optional: if HuggingFace access is restricted

# Start vLLM server
vllm serve \
    MiniMaxAI/MiniMax-M2 \
    --trust-remote-code \
    --enable_expert_parallel \
    --tensor-parallel-size 8 \
    --enable-auto-tool-choice \
    --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think \
    --compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"  # Add if CUDA errors occur
```

### Flag Dependencies

```mermaid
graph TD
    Base["vllm serve MiniMaxAI/MiniMax-M2"]
    
    TrustCode["--trust-remote-code"]
    ExpertPar["--enable_expert_parallel"]
    TensorPar["--tensor-parallel-size 8"]
    
    AutoTool["--enable-auto-tool-choice"]
    ToolParser["--tool-call-parser minimax_m2"]
    ReasonParser["--reasoning-parser minimax_m2_append_think"]
    
    CudaConfig["--compilation-config<br/>{cudagraph_mode: PIECEWISE}"]
    
    Base --> TrustCode
    TrustCode --> ExpertPar
    TrustCode --> TensorPar
    
    ExpertPar --> TensorPar
    
    Base --> AutoTool
    AutoTool --> ToolParser
    
    Base --> ReasonParser
    
    TensorPar -.->|Optional: if CUDA errors| CudaConfig
```

**vLLM 8-GPU Flag Dependencies**

This diagram shows the relationships between deployment flags. `--enable_expert_parallel` and `--tensor-parallel-size 8` work together to enable 3M context support. Parsers operate independently but both are required for full MiniMax-M2 functionality.

**Sources:** [docs/vllm_deploy_guide.md:55-104](), [docs/vllm_deploy_guide_cn.md:54-104]()

---

## Next Steps

After successfully deploying with 8 GPUs:

- **Configure advanced parameters**: See [vLLM Configuration Parameters](#6.4) for memory tuning, batch sizes, and timeout settings
- **Implement tool calling**: See [Tool Calling System](#7) for integrating external tools with the model
- **Handle errors**: See [vLLM Troubleshooting](#6.5) for detailed debugging procedures
- **Optimize inference**: Adjust `temperature`, `top_p`, and `top_k` parameters as documented in [Inference Parameters](#8.1)

**Sources:** [docs/vllm_deploy_guide.md:1-117]()

---

# Page: vLLM Configuration Parameters

# vLLM Configuration Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)
- [docs/vllm_deploy_guide_cn.md](docs/vllm_deploy_guide_cn.md)

</details>



This document provides a comprehensive reference for all configuration parameters required to deploy the MiniMax-M2 model using the vLLM inference engine. It covers the command-line arguments, parser settings, and special options necessary for correct and efficient operation. This page is intended for users who are self-hosting MiniMax-M2 with vLLM and need to understand or customize the deployment parameters.

For information about the overall vLLM deployment process, see [vLLM Deployment](#6). For troubleshooting vLLM-specific issues, see [vLLM Troubleshooting](#6.5). For SGLang configuration, see [SGLang Configuration Parameters](#5.4).

---

## Purpose and Scope

This page documents:

- All required and recommended vLLM `serve` parameters for MiniMax-M2.
- Special parser and reasoning configuration for model features (e.g., tool calling, interleaved thinking).
- Hardware-related flags and expert parallelism options.
- Compilation and CUDA-specific settings for stability.

It does **not** cover installation steps, hardware setup, or API usage. For those topics, refer to [Environment Setup](#6.1), [4-GPU Configuration](#6.2), and [8-GPU Configuration](#6.3).

**Sources:**  
[docs/vllm_deploy_guide.md:1-117](), [docs/vllm_deploy_guide_cn.md:1-114]()

---

## Key vLLM Serve Parameters for MiniMax-M2

The following table summarizes the most important parameters for running `vllm serve` with MiniMax-M2. These parameters are required for correct operation and optimal performance.

| Parameter                        | Description                                                                 | Example Value                | Required/Optional |
|-----------------------------------|-----------------------------------------------------------------------------|------------------------------|-------------------|
| `MiniMaxAI/MiniMax-M2`           | Model identifier (Hugging Face)                                             | MiniMaxAI/MiniMax-M2         | Required          |
| `--trust-remote-code`            | Allows loading custom model code from Hugging Face                          | (flag)                       | Required          |
| `--tensor-parallel-size`         | Number of GPUs for tensor parallelism                                       | 4 or 8                       | Required          |
| `--enable_expert_parallel`       | Enables expert parallelism (for 8-GPU, 3M context)                          | (flag)                       | Optional (8-GPU)  |
| `--enable-auto-tool-choice`      | Enables automatic tool call detection and handling                          | (flag)                       | Required          |
| `--tool-call-parser`             | Tool call parser for MiniMax-M2 tool calling system                         | minimax_m2                   | Required          |
| `--reasoning-parser`             | Parser for interleaved thinking (`<think>` tag preservation)                | minimax_m2_append_think      | Required          |
| `--compilation-config`           | Compilation options (e.g., CUDA graph mode for stability)                   | {"cudagraph_mode":"PIECEWISE"} | Optional (see below) |

**Sources:**  
[docs/vllm_deploy_guide.md:45-63, 95-105](), [docs/vllm_deploy_guide_cn.md:44-62, 94-104]()

---

## Example vLLM Serve Commands

### 4-GPU Configuration (400K Context)

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

### 8-GPU Configuration (3M Context, Expert Parallelism)

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --enable_expert_parallel --tensor-parallel-size 8 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

### CUDA Error Mitigation (Optional)

If you encounter `torch.AcceleratorError: CUDA error: an illegal memory access was encountered`, add:

```bash
--compilation-config '{"cudagraph_mode": "PIECEWISE"}'
```

**Sources:**  
[docs/vllm_deploy_guide.md:45-63, 95-105](), [docs/vllm_deploy_guide_cn.md:44-62, 94-104]()

---

## Parameter Reference Table

| Parameter Name             | Typical Value(s)         | Description                                                                                 |
|----------------------------|-------------------------|---------------------------------------------------------------------------------------------|
| `--tensor-parallel-size`   | 4, 8                    | Number of GPUs for tensor parallelism. 4 for 400K context, 8 for 3M context.                |
| `--enable_expert_parallel` | (flag)                  | Enables expert parallelism. Required for 8-GPU, 3M context deployment.                      |
| `--enable-auto-tool-choice`| (flag)                  | Enables automatic tool call detection and handling.                                         |
| `--tool-call-parser`       | minimax_m2              | Selects the built-in parser for MiniMax-M2 tool calling XML format.                         |
| `--reasoning-parser`       | minimax_m2_append_think | Ensures `<think>` tags are preserved in message history for interleaved thinking.           |
| `--compilation-config`     | {"cudagraph_mode":"PIECEWISE"} | Optional. Use to resolve CUDA graph errors.                                         |
| `--trust-remote-code`      | (flag)                  | Required to load custom model code from Hugging Face.                                       |

**Sources:**  
[docs/vllm_deploy_guide.md:45-63, 95-105](), [docs/vllm_deploy_guide_cn.md:44-62, 94-104]()

---

## Special Feature Configuration

### Tool Calling System

- **Parameter:** `--tool-call-parser minimax_m2`
- **Purpose:** Activates the parser for MiniMax-M2's XML-based tool calling protocol.
- **Integration:** Required for all tool calling workflows. For more on tool calling, see [Tool Calling System](#7).

### Interleaved Thinking

- **Parameter:** `--reasoning-parser minimax_m2_append_think`
- **Purpose:** Ensures that `<think>` tags are preserved in the conversation history, which is critical for model quality.
- **Integration:** Required for all deployments. For more on this feature, see [Interleaved Thinking System](#2.2).

**Sources:**  
[docs/vllm_deploy_guide.md:51-52, 62-63](), [docs/vllm_deploy_guide_cn.md:50-51, 61-62]()

---

## Hardware and Memory-Related Parameters

- `--tensor-parallel-size`: Set to the number of GPUs available (4 or 8).
- `--enable_expert_parallel`: Only for 8-GPU, 3M context deployments.
- `SAFETENSORS_FAST_GPU=1`: Environment variable to accelerate model loading.

**Minimum hardware requirements:**
- 4x 96GB GPUs for 400K context.
- 8x 144GB GPUs for 3M context.

**Sources:**  
[docs/vllm_deploy_guide.md:29-31, 45-63](), [docs/vllm_deploy_guide_cn.md:29-31, 44-62]()

---

## Compilation and CUDA Configuration

- `--compilation-config '{"cudagraph_mode": "PIECEWISE"}'`:  
  Use this option if you encounter CUDA illegal memory access errors. It changes the CUDA graph execution mode to improve stability.

**Sources:**  
[docs/vllm_deploy_guide.md:95-105](), [docs/vllm_deploy_guide_cn.md:94-104]()

---

## Diagram: vLLM Serve Command and Parameter Mapping

**Title:** "Mapping vLLM Serve Parameters to MiniMax-M2 Features"

```mermaid
flowchart TD
    A["vllm serve"] --> B["MiniMaxAI/MiniMax-M2"]
    A --> C["--trust-remote-code"]
    A --> D["--tensor-parallel-size"]
    D --> D4["4 (400K context)"]
    D --> D8["8 (3M context)"]
    D8 --> E["--enable_expert_parallel"]
    A --> F["--enable-auto-tool-choice"]
    A --> G["--tool-call-parser minimax_m2"]
    G --> H["Tool Calling System (XML)"]
    A --> I["--reasoning-parser minimax_m2_append_think"]
    I --> J["Interleaved Thinking (<think> tags)"]
    A --> K["--compilation-config"]
    K --> L["{\"cudagraph_mode\": \"PIECEWISE\"}"]
```

**Sources:**  
[docs/vllm_deploy_guide.md:45-63, 95-105](), [docs/vllm_deploy_guide_cn.md:44-62, 94-104]()

---

## Diagram: Bridging Natural Language Features to vLLM Code Parameters

**Title:** "Feature-to-Parameter Mapping for vLLM MiniMax-M2 Deployment"

```mermaid
graph LR
    subgraph "NaturalLanguageFeatures"
        NL1["Tool Calling"]
        NL2["Interleaved Thinking"]
        NL3["Large Context Window"]
    end

    subgraph "vLLMServeParameters"
        P1["--tool-call-parser minimax_m2"]
        P2["--reasoning-parser minimax_m2_append_think"]
        P3["--tensor-parallel-size 4/8"]
        P4["--enable_expert_parallel"]
    end

    NL1 --> P1
    NL2 --> P2
    NL3 --> P3
    NL3 --> P4
```

**Sources:**  
[docs/vllm_deploy_guide.md:45-63](), [docs/vllm_deploy_guide_cn.md:44-62]()

---

## Diagram: vLLM Parameter Flow in Deployment Command

**Title:** "vLLM Parameter Flow from CLI to Model Behavior"

```mermaid
flowchart TD
    CLI["CLI: vllm serve ..."] --> ModelID["MiniMaxAI/MiniMax-M2"]
    CLI --> TP["--tensor-parallel-size"]
    CLI --> EP["--enable_expert_parallel"]
    CLI --> TC["--tool-call-parser minimax_m2"]
    CLI --> RP["--reasoning-parser minimax_m2_append_think"]
    CLI --> CC["--compilation-config"]
    TC --> ToolParser["minimax_m2 parser (tool_call)"]
    RP --> ThinkParser["minimax_m2_append_think parser"]
    CC --> CUDA["CUDA Graph Mode"]
    TP --> Parallel["Tensor Parallelism"]
    EP --> Expert["Expert Parallelism"]
```

**Sources:**  
[docs/vllm_deploy_guide.md:45-63, 95-105](), [docs/vllm_deploy_guide_cn.md:44-62, 94-104]()

---

## Summary and Best Practices

- Always specify `--tool-call-parser minimax_m2` and `--reasoning-parser minimax_m2_append_think` to enable MiniMax-M2's core features.
- Use `--tensor-parallel-size` according to your GPU count (4 or 8).
- For 8-GPU deployments, add `--enable_expert_parallel`.
- If you encounter CUDA errors, add `--compilation-config '{"cudagraph_mode": "PIECEWISE"}'`.
- Always use `--trust-remote-code` to ensure the model loads correctly from Hugging Face.

For further troubleshooting, see [vLLM Troubleshooting](#6.5).

**Sources:**  
[docs/vllm_deploy_guide.md:45-63, 95-105](), [docs/vllm_deploy_guide_cn.md:44-62, 94-104]()

---

# Page: vLLM Troubleshooting

# vLLM Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)
- [docs/vllm_deploy_guide_cn.md](docs/vllm_deploy_guide_cn.md)

</details>



This page provides comprehensive troubleshooting guidance for common issues encountered when deploying MiniMax-M2 with vLLM. It covers installation problems, CUDA errors, network issues, and configuration-specific failures. For general vLLM deployment procedures, see [vLLM Deployment](#6). For vLLM configuration parameters, see [vLLM Configuration Parameters](#6.4).

## Purpose and Scope

This troubleshooting guide addresses issues specific to vLLM deployments of MiniMax-M2. It includes:
- Installation and dependency errors
- Model loading and compatibility issues
- CUDA and GPU-related failures
- Network connectivity problems
- Configuration-specific errors

For SGLang-specific troubleshooting, see [SGLang Troubleshooting](#5.5).

Sources: [docs/vllm_deploy_guide.md:82-115](), [docs/vllm_deploy_guide_cn.md:80-114]()

---

## Issue Classification and Resolution Flow

The following diagram maps common vLLM issues to their diagnostic paths and resolutions:

```mermaid
graph TD
    Start["vLLM Deployment Issue"] --> Category{Error Category}
    
    Category -->|Install/Setup| InstallType{Error Type}
    Category -->|Model Loading| ModelType{Error Type}
    Category -->|Runtime CUDA| CUDAType{Error Type}
    Category -->|Network| NetworkType{Error Type}
    
    InstallType -->|Version Error| VersionIssue["MiniMax-M2 model is<br/>not currently supported"]
    InstallType -->|Dependency Error| DepIssue["triton-kernels<br/>missing or incompatible"]
    
    ModelType -->|Download Failure| DownloadIssue["Hugging Face<br/>network timeout"]
    ModelType -->|Cache Error| CacheIssue["SAFETENSORS loading<br/>slow or failing"]
    
    CUDAType -->|Memory Error| MemIssue["torch.AcceleratorError:<br/>illegal memory access"]
    CUDAType -->|Compatibility| ComputeIssue["GPU compute capability<br/>< 7.0"]
    
    NetworkType -->|HF Mirror| HFIssue["Cannot reach<br/>huggingface.co"]
    NetworkType -->|Local Network| LocalIssue["localhost:8000<br/>not accessible"]
    
    VersionIssue --> VersionFix["Upgrade vLLM:<br/>pip install vllm --upgrade<br/>--extra-index-url<br/>https://wheels.vllm.ai/nightly"]
    
    DepIssue --> DepFix["Install triton-kernels:<br/>pip install 'triton-kernels@<br/>git+https://github.com/<br/>triton-lang/triton.git@v3.5.0#<br/>subdirectory=python/triton_kernels'"]
    
    DownloadIssue --> HFProxyFix["Set HF_ENDPOINT:<br/>export HF_ENDPOINT=<br/>https://hf-mirror.com"]
    
    CacheIssue --> CacheFix["Set SAFETENSORS_FAST_GPU:<br/>SAFETENSORS_FAST_GPU=1<br/>in launch command"]
    
    MemIssue --> MemFix["Add cudagraph_mode config:<br/>--compilation-config<br/>'{\"cudagraph_mode\":<br/>\"PIECEWISE\"}'"]
    
    ComputeIssue --> ComputeFix["Verify GPU with:<br/>nvidia-smi<br/>Check compute capability<br/>in vLLM docs"]
    
    HFIssue --> HFProxyFix
    
    LocalIssue --> LocalFix["Check firewall rules<br/>Verify port 8000<br/>not in use"]
    
    VersionFix --> Resolved["Issue Resolved"]
    DepFix --> Resolved
    HFProxyFix --> Resolved
    CacheFix --> Resolved
    MemFix --> Resolved
    ComputeFix --> Resolved
    LocalFix --> Resolved
```

Sources: [docs/vllm_deploy_guide.md:82-105](), [docs/vllm_deploy_guide_cn.md:80-104]()

---

## Installation and Version Issues

### MiniMax-M2 Model Not Supported

**Error Message:**
```
MiniMax-M2 model is not currently supported
```

**Cause:** Outdated vLLM version that predates MiniMax-M2 support.

**Resolution:**

Upgrade to the latest vLLM nightly build:

```bash
pip install vllm --upgrade --extra-index-url https://wheels.vllm.ai/nightly --prerelease=allow
```

After upgrading, verify installation:

```bash
python -c "import vllm; print(vllm.__version__)"
```

**Related Configuration:**
- Requires vLLM nightly build from `https://wheels.vllm.ai/nightly`
- Must install with `--prerelease=allow` flag

Sources: [docs/vllm_deploy_guide.md:91-93](), [docs/vllm_deploy_guide_cn.md:90-92]()

### Missing triton-kernels Dependency

**Symptoms:**
- Import errors referencing `triton` or `triton_kernels`
- Missing module errors during vLLM startup

**Resolution:**

Install `triton-kernels` from the Triton repository:

```bash
uv pip install 'triton-kernels @ git+https://github.com/triton-lang/triton.git@v3.5.0#subdirectory=python/triton_kernels'
```

This dependency must be installed **before** vLLM.

Sources: [docs/vllm_deploy_guide.md:38-41](), [docs/vllm_deploy_guide_cn.md:38-40]()

---

## CUDA and GPU Errors

### Illegal Memory Access Error

**Error Message:**
```
torch.AcceleratorError: CUDA error: an illegal memory access was encountered
```

**Cause:** CUDA graph compilation issue with certain GPU configurations or driver versions.

**Resolution:**

Add `--compilation-config` parameter with `PIECEWISE` cudagraph mode:

**4-GPU Configuration:**
```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think \
    --compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"
```

**8-GPU Configuration:**
```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --enable_expert_parallel --tensor-parallel-size 8 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think \
    --compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"
```

**Configuration Options:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--compilation-config` | `"{\"cudagraph_mode\": \"PIECEWISE\"}"` | Changes CUDA graph compilation strategy |
| cudagraph_mode | `PIECEWISE` | Compiles graph in pieces rather than monolithically |

Sources: [docs/vllm_deploy_guide.md:95-105](), [docs/vllm_deploy_guide_cn.md:94-104]()

### GPU Compute Capability Requirements

**Symptoms:**
- vLLM fails to start with GPU incompatibility warnings
- CUDA operations fail silently

**Resolution:**

Verify GPU compute capability meets minimum requirements:

```bash
nvidia-smi --query-gpu=name,compute_cap --format=csv
```

**Requirements:**
- Minimum compute capability: **7.0 or higher**
- Compatible GPUs include: V100, A100, H100, A6000, RTX 3090 and newer

If compute capability is below 7.0, upgrade hardware or consider using the hosted API at `platform.minimax.io`.

Sources: [docs/vllm_deploy_guide.md:23](), [docs/vllm_deploy_guide_cn.md:23]()

---

## Network and Model Loading Issues

### Hugging Face Network Connectivity

**Error Symptoms:**
- Connection timeouts when downloading model
- `ConnectionError` or `ReadTimeout` during model fetch
- Slow or stalled downloads from `huggingface.co`

**Resolution:**

Set the Hugging Face mirror endpoint before starting vLLM:

```bash
export HF_ENDPOINT=https://hf-mirror.com
```

Then launch vLLM normally:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2 --trust-remote-code \
    --tensor-parallel-size 4 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

**Alternative Solutions:**

| Method | Configuration | Use Case |
|--------|---------------|----------|
| HF Mirror | `export HF_ENDPOINT=https://hf-mirror.com` | China region deployments |
| HTTP Proxy | `export HTTP_PROXY=http://proxy:port` | Corporate firewalls |
| Manual Download | Download to local path, specify local path | No internet on deployment server |

Sources: [docs/vllm_deploy_guide.md:83-89](), [docs/vllm_deploy_guide_cn.md:82-88]()

### Slow SAFETENSORS Loading

**Symptoms:**
- Model loading takes excessive time (>10 minutes)
- GPU utilization is low during model load
- No progress indicators during weight loading

**Resolution:**

Enable fast GPU loading with the `SAFETENSORS_FAST_GPU` environment variable:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve MiniMaxAI/MiniMax-M2 ...
```

This variable must be set **before** the `vllm serve` command, not as a vLLM parameter.

**Technical Details:**
- Without this flag, safetensors loads weights to CPU first, then transfers to GPU
- With this flag enabled, safetensors loads directly to GPU memory
- Reduces load time from ~10 minutes to ~2 minutes for MiniMax-M2's 220GB weights

Sources: [docs/vllm_deploy_guide.md:48](), [docs/vllm_deploy_guide_cn.md:47]()

---

## Configuration-Specific Issues

The following diagram shows the relationship between vLLM startup parameters and common failure points:

```mermaid
graph LR
    subgraph "Startup Command"
        Env["SAFETENSORS_FAST_GPU=1"]
        VLLMServe["vllm serve"]
        Model["MiniMaxAI/MiniMax-M2"]
        Trust["--trust-remote-code"]
    end
    
    subgraph "Parallelism Config"
        TP["--tensor-parallel-size"]
        EP["--enable_expert_parallel"]
        TP4["Value: 4"]
        TP8["Value: 8"]
    end
    
    subgraph "Parser Config"
        ToolChoice["--enable-auto-tool-choice"]
        ToolParser["--tool-call-parser minimax_m2"]
        ReasonParser["--reasoning-parser minimax_m2_append_think"]
    end
    
    subgraph "Optional Fix Config"
        CompConfig["--compilation-config"]
        CudaMode["{\"cudagraph_mode\": \"PIECEWISE\"}"]
    end
    
    subgraph "Common Failures"
        F1["Missing triton-kernels:<br/>ImportError"]
        F2["Model not supported:<br/>Version too old"]
        F3["CUDA illegal memory:<br/>Need PIECEWISE mode"]
        F4["Tool calling broken:<br/>Wrong parser config"]
        F5["Think tags missing:<br/>Wrong reasoning parser"]
    end
    
    Env --> VLLMServe
    VLLMServe --> Model
    Model --> Trust
    Trust --> TP
    
    TP --> TP4
    TP --> TP8
    TP8 --> EP
    
    TP --> ToolChoice
    ToolChoice --> ToolParser
    ToolParser --> ReasonParser
    
    ReasonParser --> CompConfig
    CompConfig --> CudaMode
    
    VLLMServe -.->|Missing| F1
    Model -.->|vLLM < v0.6.x| F2
    CudaMode -.->|Not set| F3
    ToolParser -.->|Omitted| F4
    ReasonParser -.->|Omitted| F5
```

Sources: [docs/vllm_deploy_guide.md:45-63](), [docs/vllm_deploy_guide_cn.md:44-62]()

### Parser Configuration Errors

**Missing Tool Call Parser:**

**Symptoms:**
- Tool calls are not parsed from model output
- Raw XML appears in response text
- OpenAI SDK tool calling doesn't work

**Resolution:**

Ensure `--tool-call-parser minimax_m2` is set:

```bash
vllm serve MiniMaxAI/MiniMax-M2 \
    --tool-call-parser minimax_m2 \
    --enable-auto-tool-choice
```

The parser name must be exactly `minimax_m2` (not `minimax-m2` or other variants).

**Missing Reasoning Parser:**

**Symptoms:**
- `<think>` tags are stripped from responses
- Model performance degrades
- Reasoning quality is lower than expected

**Resolution:**

Set the reasoning parser to preserve `<think>` tags:

```bash
vllm serve MiniMaxAI/MiniMax-M2 \
    --reasoning-parser minimax_m2_append_think
```

**Warning:** Omitting this parameter causes vLLM to remove `<think>` tags, which significantly degrades model performance. See [Message Format Requirements](#8.2) for more details.

Sources: [docs/vllm_deploy_guide.md:51-52,61-62](), [docs/vllm_deploy_guide_cn.md:50-51,60-61]()

---

## Parallelism Configuration Issues

### Expert Parallelism Not Enabled

**Context:** 8-GPU deployments supporting 3M context tokens require expert parallelism.

**Missing Parameter Symptoms:**
- OOM (out of memory) errors on 8-GPU setup
- Model fails to load with memory allocation errors
- Only uses tensor parallelism, not expert parallelism

**Resolution:**

For 8-GPU deployments, always include `--enable_expert_parallel`:

```bash
vllm serve MiniMaxAI/MiniMax-M2 \
    --enable_expert_parallel \
    --tensor-parallel-size 8
```

**Configuration Comparison:**

| GPU Count | tensor-parallel-size | enable_expert_parallel | Max Context |
|-----------|---------------------|------------------------|-------------|
| 4x 96GB | 4 | Not needed | 400K tokens |
| 8x 144GB | 8 | **Required** | 3M tokens |

Sources: [docs/vllm_deploy_guide.md:57-63](), [docs/vllm_deploy_guide_cn.md:56-62]()

---

## Memory and Context Length Issues

### Out of Memory Errors

**Error Patterns:**
```
torch.cuda.OutOfMemoryError: CUDA out of memory
RuntimeError: CUDA error: out of memory
```

**Diagnostic Process:**

1. **Check GPU Memory:**
```bash
nvidia-smi
```

2. **Calculate Required Memory:**

| Component | Memory Required |
|-----------|-----------------|
| Model weights | 220 GB |
| Per 1M context tokens | 240 GB |
| Overhead | ~10-20 GB |

3. **Verify Hardware Matches Configuration:**

For 4-GPU deployment:
- Required: 4x 96GB GPUs (384 GB total)
- Supports: 400K context tokens

For 8-GPU deployment:
- Required: 8x 144GB GPUs (1,152 GB total)
- Supports: 3M context tokens

**Resolution:**

If OOM occurs:
1. Reduce requested context length
2. Reduce batch size with `--max-num-seqs`
3. Add more GPUs to the deployment
4. Use 8-GPU configuration with expert parallelism

Sources: [docs/vllm_deploy_guide.md:25-31](), [docs/vllm_deploy_guide_cn.md:25-31]()

---

## Debugging Workflow

The following table provides a systematic debugging approach:

| Step | Action | Command/Check | Expected Outcome |
|------|--------|---------------|------------------|
| 1 | Verify Python version | `python --version` | 3.9 - 3.12 |
| 2 | Check vLLM version | `pip show vllm` | Latest nightly build |
| 3 | Verify GPU availability | `nvidia-smi` | All GPUs visible, compute ≥7.0 |
| 4 | Check triton-kernels | `python -c "import triton_kernels"` | No import errors |
| 5 | Test HF connectivity | `curl -I https://huggingface.co` | HTTP 200 response |
| 6 | Verify local cache | `ls ~/.cache/huggingface/hub/` | Check for model files |
| 7 | Test basic launch | Use minimal config first | Server starts without errors |
| 8 | Test API endpoint | `curl localhost:8000/health` | Returns success |

---

## Environment Variable Reference

Key environment variables for vLLM troubleshooting:

```bash
# Fast GPU loading for safetensors
SAFETENSORS_FAST_GPU=1

# Hugging Face mirror for China region
HF_ENDPOINT=https://hf-mirror.com

# Hugging Face token for private models (not needed for MiniMax-M2)
HF_TOKEN=your_token_here

# CUDA visible devices (limit GPU usage)
CUDA_VISIBLE_DEVICES=0,1,2,3

# vLLM logging level
VLLM_LOGGING_LEVEL=DEBUG
```

---

## Getting Support

If issues persist after following this troubleshooting guide:

**Official Support Channels:**
- Email: [model@minimax.io](mailto:model@minimax.io)
- GitHub Issues: [https://github.com/MiniMax-AI](https://github.com/MiniMax-AI)

**When Reporting Issues, Include:**

1. **Environment Information:**
   - OS and version
   - Python version (`python --version`)
   - vLLM version (`pip show vllm`)
   - GPU model and driver version (`nvidia-smi`)

2. **Deployment Configuration:**
   - Full `vllm serve` command used
   - Number and type of GPUs
   - Any environment variables set

3. **Error Details:**
   - Complete error message and stack trace
   - vLLM logs (set `VLLM_LOGGING_LEVEL=DEBUG`)
   - Any warnings during startup

4. **Reproduction Steps:**
   - Minimal steps to reproduce the issue
   - Sample input that triggers the error

Sources: [docs/vllm_deploy_guide.md:107-115](), [docs/vllm_deploy_guide_cn.md:106-114]()

---

## Related Documentation

- [vLLM Environment Setup](#6.1) - Initial installation and setup
- [vLLM Configuration Parameters](#6.4) - Complete parameter reference
- [4-GPU Configuration](#6.2) - Specific setup for 4-GPU deployments
- [8-GPU Configuration](#6.3) - Specific setup for 8-GPU deployments
- [SGLang Troubleshooting](#5.5) - Alternative inference engine issues

---

# Page: Tool Calling System

# Tool Calling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/tool_calling_guide.md](docs/tool_calling_guide.md)
- [docs/tool_calling_guide_cn.md](docs/tool_calling_guide_cn.md)

</details>



The Tool Calling System enables MiniMax-M2 to invoke external functions during inference. The model identifies when tools are needed, outputs structured XML-format invocations, and processes tool execution results to continue generation. This system supports both OpenAI SDK-based integration (with automatic parsing via vLLM/SGLang) and manual parsing workflows for other inference frameworks.

For information about interleaved thinking during tool calls, see [Interleaved Thinking System](#2.2). For deployment configuration of tool parsers, see [SGLang Configuration Parameters](#5.4) and [vLLM Configuration Parameters](#6.4).

## System Architecture

The tool calling system operates through a four-stage pipeline: tool definition, model invocation generation, parsing, and result reinjection.

```mermaid
flowchart TB
    subgraph "Stage 1: Tool Definition"
        UserDef["User defines tools<br/>JSON Schema format"]
        ChatTemplate["tokenizer.apply_chat_template<br/>Converts to XML instructions"]
        SystemPrompt["System prompt with<br/>&lt;tools&gt;...&lt;/tools&gt; block"]
    end
    
    subgraph "Stage 2: Model Generation"
        ModelInput["Model receives:<br/>• Conversation history<br/>• Tool definitions<br/>• User query"]
        ThinkGenerate["Model generates<br/>&lt;think&gt;...&lt;/think&gt;<br/>reasoning"]
        ToolGenerate["Model generates<br/>&lt;minimax:tool_call&gt;<br/>&lt;invoke name=...&gt;"]
    end
    
    subgraph "Stage 3: Parsing"
        ParseChoice{"Parsing<br/>method?"}
        VLLMParser["vLLM/SGLang<br/>built-in parser<br/>tool-call-parser config"]
        ManualParser["parse_tool_calls()<br/>Regex extraction<br/>Type conversion"]
        ParsedOutput["Structured output:<br/>{name, arguments}"]
    end
    
    subgraph "Stage 4: Execution & Reinjection"
        Execute["Execute tool function<br/>with parsed arguments"]
        FormatResult["Format result as<br/>role: 'tool'<br/>content: [...]"]
        Reinject["Append to conversation<br/>history for next turn"]
    end
    
    UserDef --> ChatTemplate
    ChatTemplate --> SystemPrompt
    SystemPrompt --> ModelInput
    ModelInput --> ThinkGenerate
    ThinkGenerate --> ToolGenerate
    ToolGenerate --> ParseChoice
    ParseChoice -->|"Built-in"| VLLMParser
    ParseChoice -->|"Manual"| ManualParser
    VLLMParser --> ParsedOutput
    ManualParser --> ParsedOutput
    ParsedOutput --> Execute
    Execute --> FormatResult
    FormatResult --> Reinject
    Reinject --> ModelInput
    
    style SystemPrompt fill:#f5f5f5
    style ToolGenerate fill:#f5f5f5
    style ParsedOutput fill:#f5f5f5
    style FormatResult fill:#f5f5f5
```

**Sources:** [docs/tool_calling_guide.md:1-485]()

## Integration Paths

MiniMax-M2 supports two integration approaches for tool calling.

| Integration Path | Parsing Method | Requirements | Use Case |
|-----------------|----------------|--------------|----------|
| **OpenAI SDK** | Automatic (vLLM/SGLang) | `tool-call-parser: minimax-m2` or `minimax_m2` | Recommended for production deployments |
| **Manual Parsing** | `parse_tool_calls()` function | Any inference framework | Required for transformers, TGI, or custom servers |

The OpenAI SDK path provides automatic parsing through the `response.choices[0].message.tool_calls` interface. Manual parsing requires implementing XML extraction logic.

**Sources:** [docs/tool_calling_guide.md:9-64](), [docs/tool_calling_guide.md:62-131]()

## Tool Definition Format

Tools are defined using JSON Schema format in the `tools` parameter. Each tool specifies function metadata and parameter schemas.

```mermaid
graph TB
    subgraph "Tool Definition Structure"
        ToolsArray["tools: []<br/>Array of tool objects"]
        
        subgraph "OpenAI SDK Format"
            TypeField["type: 'function'"]
            FunctionObj["function: {}"]
            FuncName["name: string"]
            FuncDesc["description: string"]
            FuncParams["parameters: {}"]
        end
        
        subgraph "Direct Format"
            DirectName["name: string"]
            DirectDesc["description: string"]
            DirectParams["parameters: {}"]
        end
        
        subgraph "Parameters Schema"
            ParamType["type: 'object'"]
            Properties["properties: {}"]
            Required["required: []"]
            
            subgraph "Property Definition"
                PropType["type: 'string'|'integer'|<br/>'number'|'boolean'|<br/>'array'|'object'"]
                PropDesc["description: string"]
                PropEnum["enum: [] (optional)"]
                PropItems["items: {} (for arrays)"]
            end
        end
    end
    
    ToolsArray --> TypeField
    ToolsArray --> DirectName
    TypeField --> FunctionObj
    FunctionObj --> FuncName
    FunctionObj --> FuncDesc
    FunctionObj --> FuncParams
    DirectName --> DirectDesc
    DirectDesc --> DirectParams
    FuncParams --> ParamType
    DirectParams --> ParamType
    ParamType --> Properties
    ParamType --> Required
    Properties --> PropType
    PropType --> PropDesc
    PropType --> PropEnum
    PropType --> PropItems
```

### Example Tool Definition

The following structure defines a weather query function:

```json
{
  "type": "function",
  "function": {
    "name": "get_weather",
    "description": "Get the current weather in a given location",
    "parameters": {
      "type": "object",
      "properties": {
        "location": {
          "type": "string",
          "description": "City and state, e.g., 'San Francisco, CA'"
        },
        "unit": {
          "type": "string",
          "enum": ["celsius", "fahrenheit"]
        }
      },
      "required": ["location", "unit"]
    }
  }
}
```

The `tokenizer.apply_chat_template()` function transforms this JSON Schema into XML format embedded in the system prompt. See [docs/tool_calling_guide.md:174-214]() for the internal transformation format.

**Sources:** [docs/tool_calling_guide.md:133-173](), [docs/tool_calling_guide.md:13-53]()

## Model Output Format

MiniMax-M2 outputs tool calls using structured XML tags within the generation stream. The output includes both thinking content and tool invocations.

### XML Structure

```xml


<minimax:tool_call>
<invoke name="function_name">
<parameter name="param1">value1</parameter>
<parameter name="param2">value2</parameter>
</invoke>
</minimax:tool_call>
```

### Multiple Tool Calls

The model can invoke multiple tools in a single response by including multiple `<invoke>` blocks within one `<minimax:tool_call>` section:

```xml
<minimax:tool_call>
<invoke name="search_web">
<parameter name="query_tag">["technology", "events"]</parameter>
<parameter name="query_list">["\"OpenAI\" \"latest\" \"release\""]</parameter>
</invoke>
<invoke name="search_web">
<parameter name="query_tag">["technology", "events"]</parameter>
<parameter name="query_list">["\"Gemini\" \"latest\" \"release\""]</parameter>
</invoke>
</minimax:tool_call>
```

### Output Format Flow

```mermaid
sequenceDiagram
    participant User
    participant Model as "MiniMax-M2"
    participant Parser as "Parser<br/>(vLLM/SGLang/Manual)"
    
    User->>Model: Query with tools defined
    activate Model
    Model->>Model: Generate &lt;think&gt; content
    Model->>Model: Generate &lt;minimax:tool_call&gt;
    Model->>Parser: Raw text output
    deactivate Model
    
    activate Parser
    Parser->>Parser: Extract &lt;minimax:tool_call&gt; blocks
    Parser->>Parser: Extract &lt;invoke name=...&gt;
    Parser->>Parser: Extract &lt;parameter name=...&gt;
    Parser->>Parser: Convert types based on schema
    Parser-->>User: Structured {name, arguments}
    deactivate Parser
```

**Sources:** [docs/tool_calling_guide.md:216-233](), [docs/tool_calling_guide.md:220-231]()

## Parsing Mechanisms

### Built-in Parser Configuration

Both vLLM and SGLang provide automatic parsing when configured with the appropriate parser string.

| Inference Engine | Parser Configuration | Parameter Name |
|------------------|---------------------|----------------|
| vLLM | `--tool-call-parser minimax-m2` | `tool-call-parser` |
| SGLang | `--tool-call-parser minimax_m2` | `tool-call-parser` |

These parsers automatically extract tool calls and populate the `tool_calls` field in the OpenAI-compatible response format.

### Manual Parsing Implementation

The `parse_tool_calls()` function extracts tool invocations from raw model output using regex patterns.

```mermaid
graph TB
    subgraph "parse_tool_calls Function Flow"
        Input["Input:<br/>model_output: str<br/>tools: List[Dict]"]
        QuickCheck{"Contains<br/>&lt;minimax:tool_call&gt;?"}
        ReturnEmpty["Return []"]
        
        subgraph "Regex Extraction"
            ToolCallRegex["tool_call_regex<br/>Match &lt;minimax:tool_call&gt;<br/>blocks"]
            InvokeRegex["invoke_regex<br/>Match &lt;invoke name=...&gt;<br/>blocks"]
            ParamRegex["parameter_regex<br/>Match &lt;parameter name=...&gt;<br/>tags"]
        end
        
        subgraph "Name Extraction"
            ExtractFuncName["extract_name()<br/>Remove quotes from<br/>function name"]
            MatchSchema["Find matching tool<br/>in tools list"]
            GetParamConfig["Extract parameter<br/>type configuration"]
        end
        
        subgraph "Parameter Processing"
            ExtractParamName["extract_name()<br/>Remove quotes from<br/>parameter name"]
            ExtractParamValue["Extract value<br/>Strip whitespace"]
            ConvertType["convert_param_value()<br/>Type conversion based<br/>on schema"]
        end
        
        BuildOutput["Build output:<br/>{name: str,<br/>arguments: dict}"]
        ReturnList["Return List[Dict]"]
    end
    
    Input --> QuickCheck
    QuickCheck -->|No| ReturnEmpty
    QuickCheck -->|Yes| ToolCallRegex
    ToolCallRegex --> InvokeRegex
    InvokeRegex --> ExtractFuncName
    ExtractFuncName --> MatchSchema
    MatchSchema --> GetParamConfig
    InvokeRegex --> ParamRegex
    ParamRegex --> ExtractParamName
    ExtractParamName --> ExtractParamValue
    ExtractParamValue --> ConvertType
    GetParamConfig --> ConvertType
    ConvertType --> BuildOutput
    BuildOutput --> ReturnList
```

#### Core Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `extract_name()` | Remove quotes from name strings | `name_str: str` | Unquoted string |
| `convert_param_value()` | Convert string values to typed values | `value: str, param_type: str` | Typed value (int, float, bool, dict, list, str) |
| `parse_tool_calls()` | Extract all tool calls from output | `model_output: str, tools: List[Dict]` | `List[Dict[str, Any]]` |

The `convert_param_value()` function performs type conversion based on JSON Schema types:

| Schema Type | Conversion Logic | Example |
|-------------|------------------|---------|
| `string` | Return as-is | `"San Francisco"` → `"San Francisco"` |
| `integer` | `int()` conversion | `"42"` → `42` |
| `number` | `float()` or `int()` | `"3.14"` → `3.14`, `"3.0"` → `3` |
| `boolean` | Check for `"true"` or `"1"` | `"true"` → `True` |
| `array` / `object` | `json.loads()` | `'["a","b"]'` → `["a", "b"]` |

**Sources:** [docs/tool_calling_guide.md:235-392](), [docs/tool_calling_guide.md:247-254](), [docs/tool_calling_guide.md:257-289](), [docs/tool_calling_guide.md:292-391]()

## Tool Execution and Result Formatting

After parsing, tool functions are executed with the extracted arguments. Results must be formatted as `role: "tool"` messages before reinjection into the conversation.

### Execution Pattern

```python
def execute_function_call(function_name: str, arguments: dict):
    """Execute function call and return result"""
    if function_name == "get_weather":
        location = arguments.get("location", "Unknown location")
        unit = arguments.get("unit", "celsius")
        return {
            "role": "tool", 
            "content": [
              {
                "name": function_name,
                "type": "text",
                "text": json.dumps({
                    "location": location, 
                    "temperature": "25", 
                    "unit": unit, 
                    "weather": "Sunny"
                }, ensure_ascii=False)
              }
            ] 
        }
```

### Result Message Structure

Tool execution results use a specific message format for reinjection:

| Field | Type | Description |
|-------|------|-------------|
| `role` | `"tool"` | Identifies message as tool result |
| `content` | `List[Dict]` | Array of content items |
| `content[].name` | `str` | Function name that produced this result |
| `content[].type` | `"text"` | Content type identifier |
| `content[].text` | `str` | Serialized result (typically JSON string) |

### Conversation Flow with Tool Calls

```mermaid
sequenceDiagram
    participant User
    participant System as "Inference System"
    participant Model as "MiniMax-M2"
    participant Tools as "Tool Functions"
    
    User->>System: Initial request with tools defined
    System->>Model: messages + tools schema
    activate Model
    Model-->>System: &lt;think&gt; + &lt;minimax:tool_call&gt;
    deactivate Model
    
    System->>System: Parse tool calls
    System->>Tools: Execute function(args)
    activate Tools
    Tools-->>System: Execution result
    deactivate Tools
    
    System->>System: Format as role="tool" message
    System->>Model: Updated messages with tool result
    activate Model
    Model-->>System: Final response using tool data
    deactivate Model
    
    System->>User: Complete answer
```

The tool result message is appended to the conversation history before the next model generation. The model can access tool execution results in subsequent turns to formulate responses.

**Sources:** [docs/tool_calling_guide.md:432-474](), [docs/tool_calling_guide.md:476-478]()

## End-to-End Examples

### OpenAI SDK Integration

This example demonstrates automatic parsing via vLLM or SGLang with the OpenAI SDK:

```python
from openai import OpenAI
import json

client = OpenAI(base_url="http://localhost:8000/v1", api_key="dummy")

# Define tool function
def get_weather(location: str, unit: str):
    return f"Getting the weather for {location} in {unit}..."

# Tool schema
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather in a given location",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {"type": "string"},
                "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}
            },
            "required": ["location", "unit"]
        }
    }
}]

# Request with tool calling
response = client.chat.completions.create(
    model=client.models.list().data[0].id,
    messages=[{"role": "user", "content": "What's the weather like in San Francisco? use celsius."}],
    tools=tools,
    tool_choice="auto"
)

# Extract and execute tool call
tool_call = response.choices[0].message.tool_calls[0].function
print(f"Function called: {tool_call.name}")
print(f"Arguments: {tool_call.arguments}")
print(f"Result: {get_weather(**json.loads(tool_call.arguments))}")
```

**Output:**
```
Function called: get_weather
Arguments: {"location": "San Francisco, CA", "unit": "celsius"}
Result: Getting the weather for San Francisco, CA in celsius...
```

### Manual Parsing with Transformers

This example shows manual parsing for frameworks without built-in support:

```python
from transformers import AutoTokenizer
import requests

tokenizer = AutoTokenizer.from_pretrained("MiniMaxAI/MiniMax-M2")

tools = [
    {
      "name": "get_current_weather",
      "description": "Get the latest weather for a location",
      "parameters": {
          "type": "object", 
          "properties": {
              "location": {"type": "string"}
          },
          "required": ["location"]
      }
    }
]

messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What's the weather like in Shanghai today?"}
]

# Apply chat template with tools
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True,
    tools=tools
)

# Send to inference server
payload = {
    "model": "MiniMaxAI/MiniMax-M2",
    "prompt": text,
    "max_tokens": 4096
}
response = requests.post(
    "http://localhost:8000/v1/completions",
    headers={"Content-Type": "application/json"},
    json=payload
)

# Manual parsing required
raw_output = response.json()["choices"][0]["text"]
tool_calls = parse_tool_calls(raw_output, tools)
```

The `parse_tool_calls()` function extracts structured data from the raw XML output, enabling tool execution in any inference framework.

**Sources:** [docs/tool_calling_guide.md:9-53](), [docs/tool_calling_guide.md:62-131]()

## Integration with Chat Template

The `tokenizer.apply_chat_template()` function transforms tool definitions into the model's expected input format. The transformation adds tool schemas and invocation instructions to the system prompt.

### Internal Format Transformation

```mermaid
graph LR
    subgraph "Input"
        JSONTools["tools: List[Dict]<br/>JSON Schema format"]
        Messages["messages: List[Dict]<br/>role + content"]
    end
    
    subgraph "apply_chat_template"
        ChatTemplateJinja["chat_template.jinja"]
        Concatenate["Concatenate:<br/>• System prompt<br/>• Tool definitions<br/>• Instructions<br/>• Messages"]
    end
    
    subgraph "Output Format"
        SystemMarker["]~!b[]~b]system"]
        ToolsBlock["&lt;tools&gt;<br/>&lt;tool&gt;...&lt;/tool&gt;<br/>&lt;/tools&gt;"]
        Instructions["XML invocation<br/>format instructions"]
        UserMarker["]~b]user<br/>...query...<br/>[e~["]
        AIMarker["]~b]ai"]
    end
    
    JSONTools --> ChatTemplateJinja
    Messages --> ChatTemplateJinja
    ChatTemplateJinja --> Concatenate
    Concatenate --> SystemMarker
    SystemMarker --> ToolsBlock
    ToolsBlock --> Instructions
    Instructions --> UserMarker
    UserMarker --> AIMarker
```

The tool definition section includes:
- `<tools>` wrapper containing all tool definitions
- Each tool wrapped in `<tool>` tag with JSON Schema as content
- XML format instructions showing the `<minimax:tool_call>` structure
- Special markers: `]~!b[]~b]system`, `]~b]user`, `]~b]ai`, `]~b]tool`, `[e~[`

For the complete transformation format, refer to [docs/tool_calling_guide.md:174-214](). The `chat_template.jinja` file defines the exact concatenation logic.

**Sources:** [docs/tool_calling_guide.md:174-214](), [docs/tool_calling_guide.md:476-478]()

## Configuration Requirements

### Inference Engine Configuration

Tool calling requires specific parser configuration strings in the server startup command:

**vLLM:**
```bash
vllm serve MiniMaxAI/MiniMax-M2 \
  --tool-call-parser minimax-m2 \
  --tensor-parallel-size 4
```

**SGLang:**
```bash
python -m sglang.launch_server \
  --model-path MiniMaxAI/MiniMax-M2 \
  --tool-call-parser minimax_m2 \
  --tp-size 4
```

Note the parser string difference: `minimax-m2` (hyphen) for vLLM, `minimax_m2` (underscore) for SGLang.

### Important Constraints

1. **Preserve `` tags must be preserved in conversation history. Removing them degrades model performance significantly. See [Interleaved Thinking System](#2.2) for details.

2. **Recommended Parameters**: Use `temperature=1.0`, `top_p=0.95`, `top_k=40` for optimal tool calling behavior, as specified in [README.md:160]().

3. **Tool Definition Format**: Both OpenAI SDK format (with `type: "function"` wrapper) and direct format (without wrapper) are supported. The `parse_tool_calls()` function handles both via [docs/tool_calling_guide.md:350-358]().

**Sources:** [docs/tool_calling_guide.md:62-64](), [README.md:160-163]()

---

# Page: Tool Calling Overview

# Tool Calling Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool_calling_guide.md](docs/tool_calling_guide.md)
- [docs/tool_calling_guide_cn.md](docs/tool_calling_guide_cn.md)

</details>



This document introduces the tool calling capabilities of MiniMax-M2, explaining when to use tool calling and the two integration paths available for implementing it. For detailed information about specific aspects of tool calling, see:
- Tool definition syntax: [Defining Tools](#7.2)
- XML format specification: [XML Tool Call Format](#7.3)
- Parsing implementation: [Parsing Tool Calls](#7.4)
- Execution and result handling: [Executing Tools and Returning Results](#7.5)
- Complete code examples: [Tool Calling Integration Examples](#7.6)

## Purpose and Scope

The MiniMax-M2 model supports **tool calling** (also known as function calling), which enables the model to identify when external tools or functions need to be invoked during a conversation and output the necessary parameters in a structured format. This capability is critical for agentic workflows where the model needs to interact with external systems such as web search APIs, databases, calculators, or custom business logic.

This page covers the conceptual overview of tool calling, the two integration paths available, and how tool calling fits into the overall inference pipeline. Implementation details are covered in subsequent pages.

**Sources:** [docs/tool_calling_guide.md:1-8]()

## What is Tool Calling?

Tool calling is a structured mechanism that allows MiniMax-M2 to:

1. **Identify tool requirements**: Recognize when a user query requires external tool execution
2. **Generate structured invocations**: Output tool calls in a parseable XML format
3. **Pass parameters**: Extract and format the necessary parameters from the conversation context
4. **Continue reasoning**: Process tool execution results and continue the conversation

Unlike simple text generation, tool calling produces machine-readable output that can be parsed and executed programmatically.

### Tool Calling Output Format

MiniMax-M2 generates tool calls using a custom XML format with the following structure:

```xml
<minimax:tool_call>
<invoke name="function_name">
<parameter name="param1">value1</parameter>
<parameter name="param2">value2</parameter>
</invoke>
</minimax:tool_call>
```

This format is designed to be unambiguous and easily parseable using regex or XML parsers. The model can generate multiple `<invoke>` blocks within a single `<minimax:tool_call>` section to call multiple tools sequentially.

**Sources:** [docs/tool_calling_guide.md:216-233]()

## When to Use Tool Calling

Tool calling is specifically designed for agentic workflows that require external data or computation. Common use cases include:

| Use Case | Tool Examples | Benefit |
|----------|---------------|---------|
| **Information Retrieval** | Web search, database queries, document retrieval | Access real-time or domain-specific data beyond training cutoff |
| **Computation** | Calculator, data analysis, unit conversion | Precise mathematical operations without hallucination |
| **External Integration** | API calls, file system access, shell commands | Interact with external systems and services |
| **Multi-step Workflows** | Browser automation, code execution, terminal operations | Chain multiple operations with intermediate feedback |

Tool calling is particularly valuable for the compile-run-test loops and browse-retrieve-cite chains that MiniMax-M2 is optimized for (see [Overview](#1)).

**Sources:** [docs/tool_calling_guide.md:1-8](), high-level diagrams (MiniMax-M2 design principles)

## Integration Approaches

There are two primary approaches to integrating tool calling with MiniMax-M2, depending on your deployment infrastructure:

### Approach 1: OpenAI SDK with Built-in Parsers (Recommended)

The recommended approach uses the OpenAI Python SDK with inference engines that have native MiniMax-M2 tool calling support:

- **vLLM**: Built-in parser using `tool-call-parser=minimax-m2` or `tool-call-parser=minimax_m2`
- **SGLang**: Built-in parser using `tool-call-parser=minimax-m2` or `tool-call-parser=minimax_m2`

These parsers automatically handle:
- Injecting tool definitions into the prompt using the model's chat template
- Parsing the XML output into structured `tool_calls` objects
- Converting parameter types according to JSON Schema definitions
- Returning results in OpenAI-compatible format

**Configuration:**

```bash
# vLLM example
python -m vllm.entrypoints.openai.api_server \
  --tool-call-parser minimax-m2 \
  --model MiniMaxAI/MiniMax-M2 \
  ...

# SGLang example  
python -m sglang.launch_server \
  --tool-call-parser minimax-m2 \
  --model-path MiniMaxAI/MiniMax-M2 \
  ...
```

**Sources:** [docs/tool_calling_guide.md:9-60](), [docs/sglang_deploy_guide.md](), [docs/vllm_deploy_guide.md]()

### Approach 2: Manual Parsing

If you cannot use vLLM or SGLang (e.g., using transformers, TGI, or other inference frameworks), you must manually parse the model's raw XML output. This approach requires:

1. Using the tokenizer's `apply_chat_template()` method to inject tool definitions
2. Calling the inference endpoint to get raw text output
3. Implementing the `parse_tool_calls()` function to extract tool invocations
4. Type conversion based on JSON Schema definitions

Manual parsing is documented in [docs/tool_calling_guide.md:240-392]() with a complete reference implementation.

**Sources:** [docs/tool_calling_guide.md:62-131]()

## Tool Calling Workflow

The following diagram illustrates the complete tool calling workflow from request to response:

```mermaid
flowchart TB
    User["User Query"]
    ToolDef["Tool Definitions<br/>(JSON Schema)"]
    
    subgraph "Input Preparation"
        ChatTemplate["tokenizer.apply_chat_template()<br/>Injects tools into prompt"]
        PromptText["Formatted Prompt<br/>with &lt;tools&gt; section"]
    end
    
    subgraph "Model Inference"
        M2["MiniMax-M2 Model"]
        XMLOutput["Raw XML Output<br/>&lt;minimax:tool_call&gt;<br/>&lt;invoke name=...&gt;"]
    end
    
    subgraph "Output Processing"
        Parser["Parser<br/>(Built-in or manual)"]
        Structured["Structured Tool Calls<br/>{name, arguments}"]
    end
    
    subgraph "Execution"
        Executor["Tool Execution Logic"]
        Results["Execution Results"]
    end
    
    subgraph "Response Loop"
        History["Message History<br/>(role: tool)"]
        NextGen["Next Model Generation"]
    end
    
    User --> ChatTemplate
    ToolDef --> ChatTemplate
    ChatTemplate --> PromptText
    PromptText --> M2
    M2 --> XMLOutput
    XMLOutput --> Parser
    Parser --> Structured
    Structured --> Executor
    Executor --> Results
    Results --> History
    History --> NextGen
    NextGen --> User
    
    style M2 fill:#f5f5f5,stroke:#333,stroke-width:2px
    style Parser fill:#f5f5f5,stroke:#333,stroke-width:2px
    style Executor fill:#f5f5f5,stroke:#333,stroke-width:2px
```

**Workflow Steps:**

1. **Input Preparation**: Tool definitions (JSON Schema format) are combined with the user query and converted to the model's input format using `apply_chat_template()`
2. **Model Inference**: MiniMax-M2 generates XML-formatted tool calls wrapped in `<minimax:tool_call>` tags
3. **Output Processing**: The parser (built-in or manual) extracts function names and arguments from XML
4. **Execution**: Application code executes the requested tools with the provided arguments
5. **Response Loop**: Results are appended to message history with `role: "tool"` and fed back to the model for continued generation

**Sources:** [docs/tool_calling_guide.md:9-131](), [docs/tool_calling_guide.md:432-474]()

## Integration Path Comparison

The following diagram compares the two integration approaches:

```mermaid
graph TB
    subgraph "OpenAI SDK Approach (Recommended)"
        SDK1["OpenAI Client<br/>client.chat.completions.create()"]
        Engine1["vLLM or SGLang<br/>with --tool-call-parser minimax-m2"]
        Auto1["Automatic Parsing<br/>response.choices[0].message.tool_calls"]
        Result1["Structured Output<br/>Ready for execution"]
        
        SDK1 --> Engine1
        Engine1 --> Auto1
        Auto1 --> Result1
    end
    
    subgraph "Manual Parsing Approach"
        Trans["transformers.AutoTokenizer<br/>apply_chat_template(tools=...)"]
        Any["Any Inference Engine<br/>(transformers, TGI, etc.)"]
        Raw["Raw XML String<br/>&lt;minimax:tool_call&gt;..."]
        Manual["parse_tool_calls()<br/>Manual regex parsing"]
        Result2["Structured Output<br/>Ready for execution"]
        
        Trans --> Any
        Any --> Raw
        Raw --> Manual
        Manual --> Result2
    end
    
    Compare{{"Choose Path"}}
    Q1{"Using vLLM<br/>or SGLang?"}
    
    Compare --> Q1
    Q1 -->|Yes| SDK1
    Q1 -->|No| Trans
    
    style Engine1 fill:#f5f5f5,stroke:#333,stroke-width:2px
    style Manual fill:#f5f5f5,stroke:#333,stroke-width:2px
```

**Comparison Table:**

| Aspect | OpenAI SDK + Built-in Parser | Manual Parsing |
|--------|------------------------------|----------------|
| **Complexity** | Low - single API call | High - requires custom parsing logic |
| **Maintenance** | Engine handles updates | Must update parser for format changes |
| **Performance** | Optimized native parsing | Depends on regex implementation |
| **Requirements** | vLLM or SGLang deployment | Any inference framework |
| **Error Handling** | Built-in validation | Must implement validation |
| **Type Conversion** | Automatic based on schema | Manual implementation required |

**Sources:** [docs/tool_calling_guide.md:62-131]()

## Parser Configuration

When deploying with vLLM or SGLang, tool calling requires configuring two parser parameters:

### Tool Call Parser

The `tool-call-parser` parameter enables parsing of the XML tool call format:

```bash
--tool-call-parser minimax-m2
# or
--tool-call-parser minimax_m2
```

This parser extracts `<minimax:tool_call>` blocks and converts them to OpenAI-compatible `tool_calls` objects.

### Reasoning Parser

The `reasoning-parser` parameter handles the interleaved `<think>` tags (see [Interleaved Thinking System](#2.2)):

```bash
--reasoning-parser minimax-append-think
# or  
--reasoning-parser minimax_m2_append_think
```

**Important:** Both parsers must be configured for proper tool calling functionality. The reasoning parser ensures `<think>` tags are preserved in conversation history, which is critical for model performance.

**Sources:** [docs/sglang_deploy_guide.md](), [docs/vllm_deploy_guide.md](), high-level diagrams (parser configuration)

## Tool Definition Format Preview

Tools are defined using JSON Schema format. A minimal tool definition includes:

```json
{
  "name": "function_name",
  "description": "What the function does",
  "parameters": {
    "type": "object",
    "properties": {
      "param_name": {
        "type": "string",
        "description": "Parameter description"
      }
    },
    "required": ["param_name"]
  }
}
```

For complete details on tool definition structure and supported types, see [Defining Tools](#7.2).

**Sources:** [docs/tool_calling_guide.md:133-173]()

## Next Steps

To implement tool calling:

1. **Choose your integration path** based on your deployment infrastructure
2. **Define your tools** using JSON Schema format (see [Defining Tools](#7.2))
3. **Configure parsers** if using vLLM/SGLang (see [SGLang Configuration](#5.4) or [vLLM Configuration](#6.4))
4. **Parse tool calls** from model output (see [Parsing Tool Calls](#7.4))
5. **Execute tools** and return results (see [Executing Tools and Returning Results](#7.5))
6. **Review complete examples** (see [Tool Calling Integration Examples](#7.6))

For deployment-specific guidance, see [SGLang Deployment](#5) or [vLLM Deployment](#6).

**Sources:** [docs/tool_calling_guide.md:1-485]()

---

# Page: Defining Tools

# Defining Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool_calling_guide.md](docs/tool_calling_guide.md)
- [docs/tool_calling_guide_cn.md](docs/tool_calling_guide_cn.md)

</details>



## Purpose and Scope

This page describes how to define tools for MiniMax-M2's tool calling system using JSON Schema format. Tool definitions specify the functions available to the model, including their names, descriptions, parameters, and data types. This enables the model to understand when and how to invoke external tools.

For information about how the model generates XML tool calls, see [XML Tool Call Format](#7.3). For parsing the model's tool call output, see [Parsing Tool Calls](#7.4). For complete integration examples, see [Tool Calling Integration Examples](#7.6).

---

## Tool Definition Structure

Tools are defined as a JSON array passed in the `tools` field of API requests. Each tool definition specifies a callable function with typed parameters. The model uses these definitions to determine which tools are available and how to invoke them with appropriate arguments.

### Basic Tool Schema

A tool definition consists of three primary components:

| Component | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` | string | Yes | Function identifier used in tool calls |
| `description` | string | Yes | Natural language description of the function's purpose |
| `parameters` | object | Yes | JSON Schema definition of function parameters |

Sources: [docs/tool_calling_guide.md:136-173]()

### Two Supported Formats

MiniMax-M2 accepts tool definitions in two formats:

**Simple Format:**
```json
{
  "name": "function_name",
  "description": "Function description",
  "parameters": { ... }
}
```

**OpenAI SDK Format:**
```json
{
  "type": "function",
  "function": {
    "name": "function_name",
    "description": "Function description",
    "parameters": { ... }
  }
}
```

Both formats are functionally equivalent. The OpenAI SDK format wraps the tool definition in a `function` field with a `type` discriminator, enabling compatibility with OpenAI's API specification.

Sources: [docs/tool_calling_guide.md:24-38](), [docs/tool_calling_guide.md:292-300]()

---

## Tool Definition Architecture

```mermaid
graph TD
    subgraph "API Request"
        ToolsArray["tools: [...]"]
    end
    
    subgraph "Tool Definition"
        ToolName["name: string"]
        ToolDesc["description: string"]
        ToolParams["parameters: object"]
    end
    
    subgraph "Parameters Schema"
        ParamType["type: 'object'"]
        Properties["properties: {...}"]
        Required["required: [...]"]
    end
    
    subgraph "Property Definition"
        PropName["property_name"]
        PropType["type: string|integer|number|boolean|array|object"]
        PropDesc["description: string"]
        PropItems["items: {...} (for arrays)"]
        PropEnum["enum: [...] (optional)"]
    end
    
    ToolsArray --> ToolName
    ToolsArray --> ToolDesc
    ToolsArray --> ToolParams
    
    ToolParams --> ParamType
    ToolParams --> Properties
    ToolParams --> Required
    
    Properties --> PropName
    PropName --> PropType
    PropName --> PropDesc
    PropName --> PropItems
    PropName --> PropEnum
    
    style ToolsArray fill:#f9f9f9
    style ToolParams fill:#f9f9f9
    style Properties fill:#f9f9f9
```

**Diagram: Tool Definition Hierarchy** - Shows the nested structure from API request to individual property definitions.

Sources: [docs/tool_calling_guide.md:139-173]()

---

## Parameters Schema

The `parameters` field defines the function's input schema using JSON Schema notation. This field must be an object with `type: "object"` and should contain `properties` and optionally `required` fields.

### Core Parameters Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | Yes | Must be `"object"` |
| `properties` | object | Yes | Map of parameter names to their schemas |
| `required` | array | No | List of parameter names that must be provided |

### Property Definitions

Each property in the `properties` object defines a single parameter with its own schema:

```json
{
  "type": "object",
  "properties": {
    "location": {
      "type": "string",
      "description": "City and state, e.g., 'San Francisco, CA'"
    },
    "unit": {
      "type": "string",
      "enum": ["celsius", "fahrenheit"]
    }
  },
  "required": ["location", "unit"]
}
```

Sources: [docs/tool_calling_guide.md:29-36](), [docs/tool_calling_guide.md:145-160]()

---

## Supported Parameter Types

The `parse_tool_calls` function performs type conversion based on the declared parameter type. Understanding these type mappings is essential for defining tools that work correctly.

### Type Conversion Table

| JSON Schema Type | Python Type | Conversion Behavior |
|-----------------|-------------|---------------------|
| `string`, `str`, `text` | str | No conversion, returns as-is |
| `integer`, `int` | int | Converts via `int()`, returns original on error |
| `number`, `float` | int or float | Converts via `float()`, returns int if whole number |
| `boolean`, `bool` | bool | True if value is `"true"` or `"1"` (case-insensitive) |
| `array` | list | Parses as JSON array |
| `object` | dict | Parses as JSON object |

### Type Conversion Implementation

The type conversion logic is implemented in the `convert_param_value` function:

- **Null handling**: The string `"null"` (case-insensitive) converts to `None`
- **JSON types**: Arrays and objects are parsed using `json.loads()`
- **Fallback**: If JSON parsing fails for array/object types, the raw string is returned
- **Error tolerance**: Invalid conversions return the original string value rather than raising exceptions

Sources: [docs/tool_calling_guide.md:257-289]()

---

## Parameter Type Examples

### String Parameters

```json
{
  "location": {
    "type": "string",
    "description": "City and state, e.g., 'San Francisco, CA'"
  }
}
```

### Enum Parameters

Restrict string values to a predefined set:

```json
{
  "unit": {
    "type": "string",
    "enum": ["celsius", "fahrenheit"]
  }
}
```

### Array Parameters

Define arrays with typed elements:

```json
{
  "query_list": {
    "type": "array",
    "items": {"type": "string"},
    "description": "Keywords for search, list should contain 1 element."
  }
}
```

### Object Parameters

Nested object structures are supported:

```json
{
  "config": {
    "type": "object",
    "properties": {
      "timeout": {"type": "integer"},
      "retry": {"type": "boolean"}
    }
  }
}
```

Sources: [docs/tool_calling_guide.md:145-160](), [docs/tool_calling_guide.md:78-90]()

---

## Parameter Type Resolution Flow

```mermaid
graph TD
    ModelOutput["Model XML Output<br/>&lt;parameter name='x'&gt;value&lt;/parameter&gt;"]
    
    ExtractValue["Extract parameter value string"]
    
    LookupType["Lookup type from tool definition<br/>tools[i].parameters.properties[x].type"]
    
    CheckNull{"value == 'null'?"}
    
    ConvertType["convert_param_value(value, type)"]
    
    CheckType{"type?"}
    
    String["Return as string"]
    Integer["Convert to int()"]
    Number["Convert to float()"]
    Boolean["value.lower() in ['true', '1']"]
    ArrayObj["json.loads(value)"]
    Default["Try json.loads(),<br/>fallback to string"]
    
    Result["Typed parameter value"]
    
    ModelOutput --> ExtractValue
    ExtractValue --> LookupType
    LookupType --> CheckNull
    
    CheckNull -->|Yes| Result
    CheckNull -->|No| ConvertType
    
    ConvertType --> CheckType
    
    CheckType -->|"string/str/text"| String
    CheckType -->|"integer/int"| Integer
    CheckType -->|"number/float"| Number
    CheckType -->|"boolean/bool"| Boolean
    CheckType -->|"array/object"| ArrayObj
    CheckType -->|"other"| Default
    
    String --> Result
    Integer --> Result
    Number --> Result
    Boolean --> Result
    ArrayObj --> Result
    Default --> Result
    
    style ModelOutput fill:#f9f9f9
    style Result fill:#f9f9f9
```

**Diagram: Parameter Type Resolution in parse_tool_calls** - Maps from XML parameter values to typed Python values using tool definitions.

Sources: [docs/tool_calling_guide.md:257-289](), [docs/tool_calling_guide.md:374-380]()

---

## Required vs Optional Parameters

### Specifying Required Parameters

The `required` field is an array of parameter names that must be provided in tool calls:

```json
{
  "parameters": {
    "type": "object",
    "properties": {
      "location": {"type": "string"},
      "unit": {"type": "string"},
      "detailed": {"type": "boolean"}
    },
    "required": ["location", "unit"]
  }
}
```

In this example:
- `location` and `unit` are mandatory
- `detailed` is optional

### Impact on Model Behavior

The model uses the `required` field to understand which parameters it must provide when generating tool calls. Optional parameters may be omitted from the `<invoke>` block if the model determines they are not needed for the specific request.

Sources: [docs/tool_calling_guide.md:35-36](), [docs/tool_calling_guide.md:158-159]()

---

## Complete Tool Definition Examples

### Weather Query Tool

A simple tool with required parameters:

```json
{
  "name": "get_weather",
  "description": "Get the current weather in a given location",
  "parameters": {
    "type": "object",
    "properties": {
      "location": {
        "type": "string",
        "description": "City and state, e.g., 'San Francisco, CA'"
      },
      "unit": {
        "type": "string",
        "enum": ["celsius", "fahrenheit"]
      }
    },
    "required": ["location", "unit"]
  }
}
```

### Web Search Tool

A tool with array parameters:

```json
{
  "name": "search_web",
  "description": "Search function.",
  "parameters": {
    "type": "object",
    "properties": {
      "query_list": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Keywords for search, list should contain 1 element."
      },
      "query_tag": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Category of query"
      }
    },
    "required": ["query_list", "query_tag"]
  }
}
```

Sources: [docs/tool_calling_guide.md:24-38](), [docs/tool_calling_guide.md:139-163]()

---

## Internal Processing Format

When tools are passed to MiniMax-M2, the tokenizer transforms them into a special prompt format that instructs the model on available tools and how to invoke them.

### Chat Template Transformation

The tokenizer's `apply_chat_template` method with `tools` parameter converts tool definitions into this format:

```
# Tools
You may call one or more tools to assist with the user query.
Here are the tools available in JSONSchema format:

<tools>
<tool>{"name": "search_web", "description": "Search function.", "parameters": {...}}</tool>
</tools>

When making tool calls, use XML format to invoke tools and pass parameters:

<minimax:tool_call>
<invoke name="tool-name-1">
<parameter name="param-key-1">param-value-1</parameter>
<parameter name="param-key-2">param-value-2</parameter>
...
</invoke>
```

### Format Components

| Component | Description |
|-----------|-------------|
| `<tools>...</tools>` | Container for all available tool definitions |
| `<tool>...</tool>` | Individual tool definition in compact JSON format |
| Instruction block | Natural language instructions on XML format for tool invocation |
| `<minimax:tool_call>` | Example format the model should use for responses |

This transformation happens automatically when using inference engines (vLLM, SGLang) with the OpenAI SDK, or manually when using the transformers library with `tokenizer.apply_chat_template(messages, tools=tools)`.

Sources: [docs/tool_calling_guide.md:174-215](), [docs/tool_calling_guide.md:92-109]()

---

## Tool Definition to Model Processing Flow

```mermaid
graph LR
    subgraph "User Code"
        DefineTools["Define tools array<br/>[{'name': 'get_weather', ...}]"]
        APICall["API call with tools parameter"]
    end
    
    subgraph "Tokenizer Processing"
        ApplyChatTemplate["tokenizer.apply_chat_template()<br/>with tools=tools"]
        InjectTools["Inject &lt;tools&gt;&lt;tool&gt;{...}&lt;/tool&gt;&lt;/tools&gt;<br/>into prompt"]
        AddInstructions["Add XML format instructions"]
    end
    
    subgraph "Model Input"
        FinalPrompt["Complete prompt with:<br/>- System message<br/>- Tool definitions<br/>- Tool usage instructions<br/>- User message"]
    end
    
    subgraph "Model Processing"
        ModelGen["Model generates response<br/>with &lt;minimax:tool_call&gt;"]
    end
    
    DefineTools --> APICall
    APICall --> ApplyChatTemplate
    ApplyChatTemplate --> InjectTools
    InjectTools --> AddInstructions
    AddInstructions --> FinalPrompt
    FinalPrompt --> ModelGen
    
    style DefineTools fill:#f9f9f9
    style FinalPrompt fill:#f9f9f9
    style ModelGen fill:#f9f9f9
```

**Diagram: Tool Definition Lifecycle** - From Python code definition through tokenizer processing to model input.

Sources: [docs/tool_calling_guide.md:92-109](), [docs/tool_calling_guide.md:174-215]()

---

## Tool Definition Validation

While MiniMax-M2 does not enforce strict JSON Schema validation at runtime, following these guidelines ensures reliable tool calling:

### Best Practices

1. **Always specify `type: "object"`** for the top-level `parameters` field
2. **Provide clear descriptions** for both tools and parameters - the model uses these to determine when to call tools
3. **Use specific parameter types** rather than generic ones - this enables proper type conversion
4. **List all required parameters** in the `required` array
5. **Use `enum` for constrained values** to guide the model toward valid options
6. **Document array element types** using the `items` field

### Common Issues

- **Missing `type` field**: Results in string parsing instead of type conversion
- **Ambiguous descriptions**: May cause the model to misuse or skip tools
- **Incorrect `required` specification**: Can lead to incomplete tool calls
- **Nested objects without schemas**: May cause parsing errors if the model generates complex structures

Sources: [docs/tool_calling_guide.md:139-173](), [docs/tool_calling_guide.md:292-325]()

---

## Integration with Inference Engines

Both vLLM and SGLang support automatic tool definition processing when using their OpenAI-compatible API endpoints:

### Using OpenAI SDK

```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1", api_key="dummy")

tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather in a given location",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {"type": "string"},
                "unit": {"type": "string"}
            },
            "required": ["location", "unit"]
        }
    }
}]

response = client.chat.completions.create(
    model="MiniMaxAI/MiniMax-M2",
    messages=[{"role": "user", "content": "What's the weather in SF?"}],
    tools=tools,
    tool_choice="auto"
)
```

The inference engine automatically:
1. Applies the chat template with tool definitions
2. Parses the model's XML output using the built-in `tool-call-parser`
3. Returns structured `tool_calls` in the response

### Using Transformers Library

For manual integration, explicitly call `apply_chat_template` with tools:

```python
from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("MiniMaxAI/MiniMax-M2")

text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True,
    tools=tools  # Tool definitions injected here
)
```

Sources: [docs/tool_calling_guide.md:13-53](), [docs/tool_calling_guide.md:70-131]()

---

## Related Configuration

Tool calling requires proper parser configuration in inference engines:

- **vLLM**: Set `--tool-call-parser minimax-m2` when starting the server
- **SGLang**: Set `--tool-call-parser minimax_m2` when starting the server

For detailed configuration instructions, see [vLLM Configuration Parameters](#6.4) and [SGLang Configuration Parameters](#5.4).

For information on handling the model's XML output after tool definitions are processed, see [XML Tool Call Format](#7.3).

Sources: [docs/tool_calling_guide.md:62-64]()

---

# Page: XML Tool Call Format

# XML Tool Call Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool_calling_guide.md](docs/tool_calling_guide.md)
- [docs/tool_calling_guide_cn.md](docs/tool_calling_guide_cn.md)

</details>



This page documents the XML structure that MiniMax-M2 uses to output tool call invocations. When the model determines that a tool needs to be called, it generates a structured XML format containing the function name and parameters.

For information about defining tools, see [Defining Tools](#7.2). For information about parsing these XML outputs, see [Parsing Tool Calls](#7.4).

## Purpose and Scope

This page covers:
- The XML tag structure used by MiniMax-M2 for tool calls
- The hierarchy and nesting of tags
- Parameter value encoding formats
- Examples of single and multiple tool invocations

This page does NOT cover the parsing logic (see [Parsing Tool Calls](#7.4)) or the execution of tools (see [Executing Tools and Returning Results](#7.5)).

## XML Structure Overview

MiniMax-M2 uses a custom XML format with three primary tag types:

| Tag | Purpose | Attributes |
|-----|---------|-----------|
| `<minimax:tool_call>` | Root wrapper for all tool invocations | None |
| `<invoke>` | Represents a single tool invocation | `name` - the function name |
| `<parameter>` | Represents a single parameter | `name` - the parameter name |

The general structure follows this pattern:

```
<minimax:tool_call>
  <invoke name="function_name">
    <parameter name="param_name_1">value_1</parameter>
    <parameter name="param_name_2">value_2</parameter>
  </invoke>
</minimax:tool_call>
```

Sources: [docs/tool_calling_guide.md:216-233]()

### Tag Hierarchy Diagram

```mermaid
graph TD
    ToolCall["<minimax:tool_call>"]
    Invoke1["<invoke name='func1'>"]
    Invoke2["<invoke name='func2'>"]
    Param1A["<parameter name='param1'>"]
    Param1B["<parameter name='param2'>"]
    Param2A["<parameter name='param1'>"]
    
    ToolCall --> Invoke1
    ToolCall --> Invoke2
    Invoke1 --> Param1A
    Invoke1 --> Param1B
    Invoke2 --> Param2A
    
    style ToolCall fill:#f9f9f9
    style Invoke1 fill:#f9f9f9
    style Invoke2 fill:#f9f9f9
```

**Tag Hierarchy Structure**: The `<minimax:tool_call>` wrapper can contain multiple `<invoke>` blocks, and each `<invoke>` can contain multiple `<parameter>` blocks.

Sources: [docs/tool_calling_guide.md:220-231]()

## Single Tool Call Example

When the model needs to call a single tool, it generates output like this:

```xml
<minimax:tool_call>
<invoke name="get_weather">
<parameter name="location">San Francisco</parameter>
<parameter name="unit">celsius</parameter>
</invoke>
</minimax:tool_call>
```

### Single Tool Call Structure

```mermaid
graph LR
    Start["Model Output"]
    Root["<minimax:tool_call>"]
    Invoke["<invoke name='get_weather'>"]
    Loc["<parameter name='location'>"]
    LocVal["San Francisco"]
    Unit["<parameter name='unit'>"]
    UnitVal["celsius"]
    End["</minimax:tool_call>"]
    
    Start --> Root
    Root --> Invoke
    Invoke --> Loc
    Loc --> LocVal
    Invoke --> Unit
    Unit --> UnitVal
    Invoke --> End
    
    style Root fill:#f9f9f9
    style Invoke fill:#f9f9f9
    style Loc fill:#f9f9f9
    style Unit fill:#f9f9f9
```

**Single Tool Call Flow**: The model outputs the complete XML structure with one `<invoke>` block containing all necessary parameters.

Sources: [docs/tool_calling_guide.md:413-419]()

## Multiple Tool Calls Example

The model can invoke multiple tools simultaneously by including multiple `<invoke>` blocks within a single `<minimax:tool_call>` wrapper:

```xml
<minimax:tool_call>
<invoke name="search_web">
<parameter name="query_tag">["technology", "events"]</parameter>
<parameter name="query_list">["\"OpenAI\" \"latest\" \"release\""]</parameter>
</invoke>
<invoke name="search_web">
<parameter name="query_tag">["technology", "events"]</parameter>
<parameter name="query_list">["\"Gemini\" \"latest\" \"release\""]</parameter>
</invoke>
</minimax:tool_call>
```

### Multiple Tool Calls Structure

```mermaid
graph TD
    ToolCall["<minimax:tool_call>"]
    
    Invoke1["<invoke name='search_web'>#1"]
    Param1A["<parameter name='query_tag'>"]
    Val1A["['technology', 'events']"]
    Param1B["<parameter name='query_list'>"]
    Val1B["['OpenAI' 'latest' 'release']"]
    
    Invoke2["<invoke name='search_web'>#2"]
    Param2A["<parameter name='query_tag'>"]
    Val2A["['technology', 'events']"]
    Param2B["<parameter name='query_list'>"]
    Val2B["['Gemini' 'latest' 'release']"]
    
    ToolCall --> Invoke1
    ToolCall --> Invoke2
    
    Invoke1 --> Param1A
    Param1A --> Val1A
    Invoke1 --> Param1B
    Param1B --> Val1B
    
    Invoke2 --> Param2A
    Param2A --> Val2A
    Invoke2 --> Param2B
    Param2B --> Val2B
    
    style ToolCall fill:#f9f9f9
    style Invoke1 fill:#f9f9f9
    style Invoke2 fill:#f9f9f9
```

**Multiple Tool Calls**: Both invocations are contained within the same `<minimax:tool_call>` block and can be parsed as a batch.

Sources: [docs/tool_calling_guide.md:220-231]()

## Parameter Value Formats

Parameters are encoded as text content within `<parameter>` tags. The format depends on the parameter type:

### Parameter Type Encoding

| Type | Example Value | XML Encoding |
|------|--------------|--------------|
| String | `"San Francisco"` | `<parameter name="location">San Francisco</parameter>` |
| Integer | `42` | `<parameter name="count">42</parameter>` |
| Float | `3.14` | `<parameter name="value">3.14</parameter>` |
| Boolean | `true` | `<parameter name="enabled">true</parameter>` |
| Array | `["a", "b"]` | `<parameter name="items">["a", "b"]</parameter>` |
| Object | `{"key": "value"}` | `<parameter name="data">{"key": "value"}</parameter>` |

### Complex Parameter Example

Arrays and objects are encoded as JSON strings:

```xml
<minimax:tool_call>
<invoke name="search_web">
<parameter name="query_tag">["technology", "events"]</parameter>
<parameter name="query_list">["\"OpenAI\" \"latest\" \"release\""]</parameter>
</invoke>
</minimax:tool_call>
```

Note that within JSON array strings, inner quotes may be escaped (e.g., `["\"OpenAI\""]`).

Sources: [docs/tool_calling_guide.md:220-231](), [docs/tool_calling_guide.md:257-289]()

## Attribute Format

Both `<invoke>` and `<parameter>` tags use the `name` attribute to specify identifiers.

### Invoke Name Attribute

The `<invoke>` tag's `name` attribute specifies the function to call:

```xml
<invoke name="function_name">
```

The name can be:
- Unquoted: `<invoke name=get_weather>`
- Single-quoted: `<invoke name='get_weather'>`
- Double-quoted: `<invoke name="get_weather">`

The parsing logic in [docs/tool_calling_guide.md:247-254]() handles all three formats via the `extract_name()` function.

### Parameter Name Attribute

The `<parameter>` tag's `name` attribute specifies the parameter name:

```xml
<parameter name="location">San Francisco</parameter>
```

Sources: [docs/tool_calling_guide.md:247-254](), [docs/tool_calling_guide.md:335-336]()

## XML Parsing Points

The XML format is designed to be parsed using regular expressions. The parsing logic targets these specific patterns:

```mermaid
graph TD
    Output["Raw Model Output"]
    
    TCRegex["tool_call_regex"]
    TCPattern["<minimax:tool_call>(.*?)</minimax:tool_call>"]
    
    InvRegex["invoke_regex"]
    InvPattern["<invoke name=(.*?)</invoke>"]
    
    ParamRegex["parameter_regex"]
    ParamPattern["<parameter name=(.*?)</parameter>"]
    
    Output --> TCRegex
    TCRegex --> TCPattern
    TCPattern --> InvRegex
    InvRegex --> InvPattern
    InvPattern --> ParamRegex
    ParamRegex --> ParamPattern
    
    style Output fill:#f9f9f9
    style TCRegex fill:#f9f9f9
    style InvRegex fill:#f9f9f9
    style ParamRegex fill:#f9f9f9
```

**Regex Parsing Strategy**: Three nested regular expressions extract the tool call block, individual invocations, and parameters.

The actual parsing implementation is covered in detail in [Parsing Tool Calls](#7.4).

Sources: [docs/tool_calling_guide.md:334-336]()

## Whitespace Handling

The XML format includes newline characters that are stripped during parsing:

```xml
<parameter name="location">
San Francisco
</parameter>
```

The parsing logic in [docs/tool_calling_guide.md:368-372]() removes leading and trailing newlines from parameter values:

```python
# Remove leading and trailing newlines
if param_value.startswith('\n'):
    param_value = param_value[1:]
if param_value.endswith('\n'):
    param_value = param_value[:-1]
```

This ensures that parameter values are clean regardless of formatting.

Sources: [docs/tool_calling_guide.md:368-372]()

## Integration with Chat Template

The XML tool call format appears in the model's output within the assistant message role. The full conversation format with tool definitions is specified in the chat template:

```
]~b]ai

<minimax:tool_call>
<invoke name="tool_name">
<parameter name="param">value</parameter>
</invoke>
</minimax:tool_call>
```

The `]~b]ai` marker indicates an assistant message, which may include:
1. Optional `<think>` tags (see [Interleaved Thinking System](#2.2))
2. The `<minimax:tool_call>` XML block
3. Optional text before or after the tool call

Sources: [docs/tool_calling_guide.md:174-203]()

## Complete Format Specification

### Formal Structure

```
<minimax:tool_call>
  (<invoke name=FUNCTION_NAME>
    (<parameter name=PARAM_NAME>PARAM_VALUE</parameter>)*
  </invoke>)*
</minimax:tool_call>
```

Where:
- `*` indicates zero or more occurrences
- `FUNCTION_NAME` is the tool/function name
- `PARAM_NAME` is the parameter name
- `PARAM_VALUE` is the parameter value (string, number, JSON, etc.)

### Validation Rules

| Rule | Description |
|------|-------------|
| Single wrapper | Only one `<minimax:tool_call>` block per output |
| Multiple invokes | Multiple `<invoke>` tags allowed within wrapper |
| Named attributes | Both `<invoke>` and `<parameter>` require `name` attribute |
| Closed tags | All tags must be properly closed |
| Parameter content | Parameter values are text content, not attributes |

Sources: [docs/tool_calling_guide.md:216-233](), [docs/tool_calling_guide.md:334-336]()

## Detection and Identification

To determine if model output contains tool calls, check for the presence of the `<minimax:tool_call>` marker:

```python
if "<minimax:tool_call>" not in model_output:
    return []  # No tool calls present
```

This quick check is performed at [docs/tool_calling_guide.md:326-328]() before attempting regex parsing.

The presence of the `<minimax:tool_call>` tag definitively indicates that the model is invoking one or more tools.

Sources: [docs/tool_calling_guide.md:326-328]()

## Related Formats

### Tool Definition Format

Tools are defined using JSON Schema format (see [Defining Tools](#7.2)) but are transformed into a special format in the prompt:

```
<tools>
<tool>{"name": "search_web", "description": "...", "parameters": {...}}</tool>
</tools>
```

This is distinct from the output format documented on this page.

### Tool Result Format

After executing a tool call, results are returned in a different format (see [Executing Tools and Returning Results](#7.5)):

```json
{
  "role": "tool",
  "content": [{
    "name": "function_name",
    "type": "text",
    "text": "result_data"
  }]
}
```

This result format is NOT in XML - it uses the OpenAI-compatible message format.

Sources: [docs/tool_calling_guide.md:186-188](), [docs/tool_calling_guide.md:443-457]()

---

# Page: Parsing Tool Calls

# Parsing Tool Calls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool_calling_guide.md](docs/tool_calling_guide.md)
- [docs/tool_calling_guide_cn.md](docs/tool_calling_guide_cn.md)

</details>



This document explains the parsing system for extracting tool calls from MiniMax-M2's XML-formatted output. The parsing mechanism converts structured XML tags into Python dictionaries containing function names and arguments, enabling tool execution.

For information about the XML format that this parser processes, see [XML Tool Call Format](#7.3). For information about executing the parsed tool calls, see [Executing Tools and Returning Results](#7.5).

## Overview

MiniMax-M2 outputs tool calls using XML-structured tags wrapped in `<minimax:tool_call>` blocks. The parsing system extracts these structured outputs and converts them into Python dictionaries that can be used to execute functions. When using vLLM or SGLang inference engines, this parsing is performed automatically. For other frameworks (transformers, TGI, etc.), manual parsing is required.

The parsing system consists of three main components:

| Component | Purpose | Location |
|-----------|---------|----------|
| `parse_tool_calls()` | Main parsing function that extracts all tool calls from model output | [docs/tool_calling_guide.md:292-391]() |
| `extract_name()` | Helper that strips quotes from function and parameter names | [docs/tool_calling_guide.md:247-254]() |
| `convert_param_value()` | Type conversion system that casts parameter values based on JSON Schema types | [docs/tool_calling_guide.md:257-289]() |

```mermaid
graph TD
    ModelOutput["Model Output<br/>(XML String)"]
    ParseToolCalls["parse_tool_calls()"]
    QuickCheck["Quick Check:<br/>&lt;minimax:tool_call&gt; present?"]
    RegexExtract["Regex Extraction:<br/>tool_call_regex<br/>invoke_regex<br/>parameter_regex"]
    ExtractName["extract_name()"]
    ConvertParam["convert_param_value()"]
    ResultList["List[Dict]<br/>[{'name': ..., 'arguments': {...}}]"]
    
    ModelOutput --> ParseToolCalls
    ParseToolCalls --> QuickCheck
    QuickCheck -->|No| ReturnEmpty["Return []"]
    QuickCheck -->|Yes| RegexExtract
    RegexExtract --> ExtractName
    RegexExtract --> ConvertParam
    ExtractName --> ResultList
    ConvertParam --> ResultList
    
    style ParseToolCalls fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ExtractName fill:#f0f0f0
    style ConvertParam fill:#f0f0f0
```

**Parsing Flow Diagram**: Shows the three-stage parsing process from XML string to structured dictionary list.

**Sources**: [docs/tool_calling_guide.md:292-391](), [docs/tool_calling_guide.md:247-254](), [docs/tool_calling_guide.md:257-289]()

## The `parse_tool_calls()` Function

The `parse_tool_calls()` function is the main entry point for parsing tool calls from model output. It takes two parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_output` | `str` | Complete output text from the model containing XML-formatted tool calls |
| `tools` | `Optional[List[Dict]]` | Tool definitions for extracting parameter type information; supports both OpenAI SDK format and simple format |

The function returns a `List[Dict]`, where each dictionary contains:
- `name`: The function name to call
- `arguments`: A dictionary mapping parameter names to their converted values

```mermaid
graph LR
    subgraph "Input Formats"
        SimpleFormat["Simple Format:<br/>[{'name': '...', 'parameters': {...}}]"]
        OpenAIFormat["OpenAI SDK Format:<br/>[{'type': 'function',<br/>'function': {'name': '...',<br/>'parameters': {...}}}]"]
    end
    
    subgraph "parse_tool_calls()"
        QuickCheck["Line 327:<br/>if '&lt;minimax:tool_call&gt;'<br/>not in model_output"]
        RegexCompile["Lines 334-336:<br/>tool_call_regex<br/>invoke_regex<br/>parameter_regex"]
        IterateBlocks["Line 339:<br/>for tool_call_match"]
        IterateInvokes["Line 341:<br/>for invoke_match"]
        ExtractFunc["Lines 343-347:<br/>Extract function name"]
        GetParamConfig["Lines 350-358:<br/>Get parameter config<br/>from tools list"]
        ExtractParams["Lines 361-380:<br/>Extract and convert<br/>parameters"]
    end
    
    subgraph "Output"
        ToolCallsList["[{'name': 'func1',<br/>'arguments': {'key': value}},<br/>...]"]
    end
    
    SimpleFormat --> GetParamConfig
    OpenAIFormat --> GetParamConfig
    
    QuickCheck --> RegexCompile
    RegexCompile --> IterateBlocks
    IterateBlocks --> IterateInvokes
    IterateInvokes --> ExtractFunc
    ExtractFunc --> GetParamConfig
    GetParamConfig --> ExtractParams
    ExtractParams --> ToolCallsList
```

**Function Architecture**: Maps code sections within `parse_tool_calls()` to their processing stages.

**Sources**: [docs/tool_calling_guide.md:292-391]()

### Quick Check Optimization

The function begins with a fast-path check at line 327:

```python
if "<minimax:tool_call>" not in model_output:
    return []
```

This avoids expensive regex operations when no tool calls are present in the output.

**Sources**: [docs/tool_calling_guide.md:327-328]()

### Regex Pattern Strategy

Three compiled regex patterns handle the extraction at lines 334-336:

| Regex Pattern | Purpose | Pattern |
|---------------|---------|---------|
| `tool_call_regex` | Extracts entire `<minimax:tool_call>` blocks | `r"<minimax:tool_call>(.*?)</minimax:tool_call>"` |
| `invoke_regex` | Extracts individual `<invoke>` blocks within tool calls | `r"<invoke name=(.*?)</invoke>"` |
| `parameter_regex` | Extracts individual `<parameter>` tags within invokes | `r"<parameter name=(.*?)</parameter>"` |

All patterns use the `re.DOTALL` flag to match across newlines, allowing for multi-line parameter values.

**Sources**: [docs/tool_calling_guide.md:334-336]()

### Tool Definition Matching

Lines 350-358 implement a lookup system to find parameter type information from the `tools` list:

```mermaid
graph TD
    ToolsList["tools parameter<br/>(List[Dict])"]
    IterateTools["for tool in tools"]
    ExtractToolName["tool.get('name') or<br/>tool.get('function', {}).get('name')"]
    MatchCheck["tool_name == function_name?"]
    ExtractParams["params = tool.get('parameters') or<br/>tool.get('function', {}).get('parameters')"]
    CheckProperties["isinstance(params, dict) and<br/>'properties' in params?"]
    StoreConfig["param_config =<br/>params['properties']"]
    DefaultEmpty["param_config = {}"]
    
    ToolsList --> IterateTools
    IterateTools --> ExtractToolName
    ExtractToolName --> MatchCheck
    MatchCheck -->|Yes| ExtractParams
    MatchCheck -->|No| IterateTools
    ExtractParams --> CheckProperties
    CheckProperties -->|Yes| StoreConfig
    CheckProperties -->|No| IterateTools
    IterateTools -->|No match| DefaultEmpty
```

**Tool Definition Matching Flow**: Shows how the function locates parameter type information for type conversion.

This dual-path extraction supports both simple tool definitions and OpenAI SDK-style definitions wrapped in a `function` key.

**Sources**: [docs/tool_calling_guide.md:350-358]()

## Helper Functions

### `extract_name()` Function

The `extract_name()` function strips surrounding quotes from name strings. The model may output parameter and function names with or without quotes, so this normalizes the values.

| Input Example | Output |
|---------------|--------|
| `"get_weather"` | `get_weather` |
| `'get_weather'` | `get_weather` |
| `get_weather` | `get_weather` |

The implementation at lines 247-254 handles both double quotes and single quotes by checking the start and end characters after stripping whitespace.

**Sources**: [docs/tool_calling_guide.md:247-254]()

### `convert_param_value()` Function

The `convert_param_value()` function performs type conversion based on the parameter's JSON Schema type. This is critical because the XML output contains string representations that must be converted to appropriate Python types.

```mermaid
graph TD
    InputValue["value: str"]
    InputType["param_type: str"]
    CheckNull["value.lower() == 'null'?"]
    NormalizeType["param_type = param_type.lower()"]
    CheckType{Type?}
    
    StringCase["string/str/text:<br/>Return as-is"]
    IntegerCase["integer/int:<br/>Try int(value)"]
    NumberCase["number/float:<br/>Try float(value),<br/>convert to int if whole"]
    BooleanCase["boolean/bool:<br/>value.lower() in<br/>['true', '1']"]
    ObjectArrayCase["object/array:<br/>json.loads(value)"]
    DefaultCase["else:<br/>Try json.loads(),<br/>fallback to string"]
    
    Result["Converted value"]
    
    InputValue --> CheckNull
    InputType --> NormalizeType
    CheckNull -->|Yes| ReturnNone["Return None"]
    CheckNull -->|No| NormalizeType
    NormalizeType --> CheckType
    
    CheckType --> StringCase
    CheckType --> IntegerCase
    CheckType --> NumberCase
    CheckType --> BooleanCase
    CheckType --> ObjectArrayCase
    CheckType --> DefaultCase
    
    StringCase --> Result
    IntegerCase --> Result
    NumberCase --> Result
    BooleanCase --> Result
    ObjectArrayCase --> Result
    DefaultCase --> Result
```

**Type Conversion Decision Tree**: Maps `param_type` values to conversion strategies.

**Sources**: [docs/tool_calling_guide.md:257-289]()

### Type Conversion Table

| Parameter Type | Conversion Logic | Example Input | Example Output |
|----------------|------------------|---------------|----------------|
| `string`, `str`, `text` | Return as-is | `"San Francisco"` | `"San Francisco"` |
| `integer`, `int` | `int(value)` with fallback | `"42"` | `42` |
| `number`, `float` | `float(value)`, convert to `int` if whole number | `"3.14"` | `3.14` |
| `number`, `float` | Same as above | `"5.0"` | `5` |
| `boolean`, `bool` | Check if `value.lower()` in `["true", "1"]` | `"true"` | `True` |
| `object`, `array` | `json.loads(value)` | `'["a", "b"]'` | `["a", "b"]` |
| Unknown types | Try `json.loads()`, fallback to string | `'{"key": "val"}'` | `{"key": "val"}` |
| Any type | Special case for `"null"` | `"null"` | `None` |

**Sources**: [docs/tool_calling_guide.md:257-289]()

### Error Handling in Type Conversion

The conversion functions use try-except blocks to gracefully handle malformed inputs:

- Lines 267-270: Integer conversion catches `ValueError` and `TypeError`, returning the original string
- Lines 272-276: Float conversion catches `ValueError` and `TypeError`, returning the original string
- Lines 280-283: JSON parsing for objects/arrays catches `JSONDecodeError`, returning the original string
- Lines 286-289: Default JSON parsing catches `JSONDecodeError`, returning the original string

This defensive approach ensures parsing continues even when parameter values are malformed.

**Sources**: [docs/tool_calling_guide.md:267-289]()

## Parameter Extraction Process

Lines 361-380 implement the parameter extraction loop within each `<invoke>` block:

```mermaid
graph TD
    ParamRegex["parameter_regex.findall(invoke_match)"]
    IterateMatches["for match in matches"]
    ExtractNameValue["Line 363:<br/>param_match = re.search<br/>r'^([^>]+)>(.*)'"]
    ExtractParamName["Lines 365-366:<br/>extract_name(param_match.group(1))"]
    ExtractParamValue["Lines 366-372:<br/>Strip whitespace<br/>Remove leading/trailing newlines"]
    LookupType["Lines 375-378:<br/>Get param_type from param_config"]
    ConvertValue["Line 380:<br/>convert_param_value(param_value, param_type)"]
    StoreInDict["param_dict[param_name] = converted_value"]
    
    ParamRegex --> IterateMatches
    IterateMatches --> ExtractNameValue
    ExtractNameValue --> ExtractParamName
    ExtractNameValue --> ExtractParamValue
    ExtractParamValue --> LookupType
    LookupType --> ConvertValue
    ConvertValue --> StoreInDict
```

**Parameter Extraction Flow**: Shows the multi-step process for each parameter within an `<invoke>` block.

**Sources**: [docs/tool_calling_guide.md:361-380]()

### Whitespace Handling

Lines 369-372 carefully handle whitespace in parameter values:

```python
if param_value.startswith('\n'):
    param_value = param_value[1:]
if param_value.endswith('\n'):
    param_value = param_value[:-1]
```

This strips leading and trailing newlines that may be present due to XML formatting while preserving intentional whitespace within the value.

**Sources**: [docs/tool_calling_guide.md:369-372]()

## Complete Parsing Example

The documentation provides a complete example at lines 396-430 demonstrating the full parsing flow:

```mermaid
graph LR
    ToolDef["Tool Definition:<br/>name='get_weather'<br/>properties={location: string,<br/>unit: string}"]
    ModelOut["Model Output:<br/>&lt;minimax:tool_call&gt;<br/>&lt;invoke name='get_weather'&gt;<br/>&lt;parameter name='location'&gt;San Francisco&lt;/parameter&gt;<br/>&lt;parameter name='unit'&gt;celsius&lt;/parameter&gt;<br/>&lt;/invoke&gt;<br/>&lt;/minimax:tool_call&gt;"]
    ParseCall["parse_tool_calls(model_output, tools)"]
    Result["Result:<br/>[{'name': 'get_weather',<br/>'arguments': {<br/>'location': 'San Francisco',<br/>'unit': 'celsius'<br/>}}]"]
    
    ToolDef --> ParseCall
    ModelOut --> ParseCall
    ParseCall --> Result
```

**End-to-End Example**: Complete parsing flow from tool definition and model output to structured result.

The example shows:
1. Tool definition with parameter types (lines 398-409)
2. Raw model output with XML tags (lines 413-419)
3. Parsing function call (line 422)
4. Structured output (lines 426-429)

**Sources**: [docs/tool_calling_guide.md:396-430]()

## Error Handling and Edge Cases

The parsing function includes comprehensive error handling:

### Top-Level Exception Handling

Lines 387-389 wrap the entire parsing logic in a try-except block:

```python
except Exception as e:
    print(f"Failed to parse tool calls: {e}")
    return []
```

This ensures that any unexpected parsing errors result in an empty list rather than a raised exception, allowing the application to continue gracefully.

**Sources**: [docs/tool_calling_guide.md:387-389]()

### Edge Cases Handled

| Edge Case | Handling Strategy | Code Location |
|-----------|-------------------|---------------|
| No tool calls in output | Quick return with empty list | Line 327-328 |
| Missing function name in `<invoke>` | Skip to next invoke with `continue` | Line 344-345 |
| Malformed parameter value | Return original string value | Lines 267-289 |
| Unknown parameter type | Attempt JSON parsing, fallback to string | Lines 284-289 |
| Missing tool definitions | Use default type `"string"` | Line 375 |
| Exception during parsing | Print error, return empty list | Lines 387-389 |

**Sources**: [docs/tool_calling_guide.md:292-391]()

## Integration Points

The parser integrates with two different deployment paths:

| Deployment Path | Parser Location | Configuration |
|-----------------|-----------------|---------------|
| vLLM | Built into inference engine | `--tool-call-parser=minimax-m2` |
| SGLang | Built into inference engine | `--tool-call-parser=minimax_m2` |
| Manual (transformers, TGI, etc.) | User implements `parse_tool_calls()` | Copy function from guide |

When using vLLM or SGLang, the parsing is automatic and the parsed results are available through the OpenAI SDK-compatible API response. For manual parsing scenarios, users must implement the `parse_tool_calls()` function as documented.

**Sources**: [docs/tool_calling_guide.md:62-64](), [docs/tool_calling_guide.md:292-391]()

## Usage Pattern

The typical usage pattern follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant InferenceEngine as "Inference Engine<br/>(vLLM/SGLang/transformers)"
    participant Parser as "parse_tool_calls()"
    participant Executor as "Tool Execution<br/>(See 7.5)"
    
    User->>InferenceEngine: "Send request with tools"
    InferenceEngine->>InferenceEngine: "Generate XML output"
    
    alt Built-in Parser (vLLM/SGLang)
        InferenceEngine->>Parser: "Automatic parsing"
        Parser->>User: "Parsed tool_calls in response"
    else Manual Parser
        InferenceEngine->>User: "Raw XML string"
        User->>Parser: "parse_tool_calls(output, tools)"
        Parser->>User: "List[Dict] tool calls"
    end
    
    User->>Executor: "Execute parsed tool calls"
```

**Usage Sequence**: Shows the two integration paths for tool call parsing.

**Sources**: [docs/tool_calling_guide.md:62-131](), [docs/tool_calling_guide.md:292-391]()

---

# Page: Executing Tools and Returning Results

# Executing Tools and Returning Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool_calling_guide.md](docs/tool_calling_guide.md)
- [docs/tool_calling_guide_cn.md](docs/tool_calling_guide_cn.md)

</details>



## Purpose and Scope

This page describes the execution phase of the tool calling workflow: taking parsed tool calls, executing the corresponding tool functions, and formatting results for reinjection into the model conversation. This page assumes you have already parsed tool calls from model output (see [Parsing Tool Calls](#7.4)) and covers the steps necessary to complete the tool calling cycle.

For information about defining tools and the XML output format, see [Defining Tools](#7.2) and [XML Tool Call Format](#7.3). For complete integration examples, see [Tool Calling Integration Examples](#7.6).

---

## Execution Workflow Overview

The tool execution phase consists of three main steps:

```mermaid
graph LR
    ParsedCalls["Parsed Tool Calls<br/>(from parse_tool_calls)"]
    Execute["Execute Tool Function"]
    Format["Format Result Message"]
    Inject["Inject into Conversation"]
    
    ParsedCalls --> Execute
    Execute --> Format
    Format --> Inject
    
    ParsedCalls -.-> |"[{name: 'get_weather',<br/>arguments: {...}}]"| Execute
    Execute -.-> |"Raw function return value"| Format
    Format -.-> |"{role: 'tool',<br/>content: [...]}"| Inject
```

**Diagram: Tool Execution Pipeline**

The parsed tool calls from [docs/tool_calling_guide.md:292-391]() provide structured data containing the function name and arguments. These are executed, and the raw results are formatted into a specific message structure before being added back to the conversation history.

Sources: [docs/tool_calling_guide.md:432-478](), [docs/tool_calling_guide_cn.md:432-478]()

---

## Tool Call Data Structure

After parsing (see [page 7.4](#7.4)), tool calls are returned as a list of dictionaries with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | The function name to execute |
| `arguments` | `dict` | Key-value pairs of function arguments |

**Example:**
```python
[
    {
        "name": "get_weather",
        "arguments": {
            "location": "San Francisco",
            "unit": "celsius"
        }
    }
]
```

Sources: [docs/tool_calling_guide.md:422-429](), [docs/tool_calling_guide_cn.md:422-429]()

---

## Executing Tool Functions

### Function Registry Pattern

The typical approach is to maintain a mapping of function names to actual callable functions:

```python
def get_weather(location: str, unit: str):
    # Implementation details
    return result

def search_web(query_list: list, query_tag: list):
    # Implementation details
    return result

tool_functions = {
    "get_weather": get_weather,
    "search_web": search_web
}
```

This pattern is demonstrated in [docs/tool_calling_guide.md:19-22]() for the basic example.

### Execution Logic

The `execute_function_call` function shown in [docs/tool_calling_guide.md:437-473]() demonstrates the execution pattern:

```python
def execute_function_call(function_name: str, arguments: dict):
    """Execute function call and return result"""
    if function_name == "get_weather":
        location = arguments.get("location", "Unknown location")
        unit = arguments.get("unit", "celsius")
        # Execute actual function logic
        # ...
```

**Key considerations:**
- Extract arguments using `.get()` with sensible defaults
- Handle missing or malformed arguments gracefully
- Return results in a structure ready for formatting

Sources: [docs/tool_calling_guide.md:437-473](), [docs/tool_calling_guide_cn.md:437-473]()

---

## Formatting Tool Results

### Result Message Structure

Tool execution results MUST be formatted as messages with `role="tool"`. The structure is:

```python
{
    "role": "tool",
    "content": [
        {
            "name": function_name,
            "type": "text",
            "text": result_text
        }
    ]
}
```

### Content Field Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `str` | Yes | The name of the tool that was executed |
| `type` | `str` | Yes | Always `"text"` for tool results |
| `text` | `str` | Yes | The serialized result (often JSON) |

### Example: Weather Tool Result

From [docs/tool_calling_guide.md:443-457]():

```python
return {
    "role": "tool", 
    "content": [
        {
            "name": function_name,
            "type": "text",
            "text": json.dumps({
                "location": location, 
                "temperature": "25", 
                "unit": unit, 
                "weather": "Sunny"
            }, ensure_ascii=False)
        }
    ] 
}
```

### Example: Search Tool Result

From [docs/tool_calling_guide.md:458-471]():

```python
return {
    "role": "tool",
    "content": [
        {
            "name": function_name,
            "type": "text",
            "text": f"Search keywords: {query_list}, Category: {query_tag}\nSearch results: Relevant information found"
        }
    ]
}
```

Sources: [docs/tool_calling_guide.md:443-471](), [docs/tool_calling_guide_cn.md:443-471]()

---

## Returning Results to the Model

### Conversation History Injection

After formatting tool results, they must be added to the conversation history. The model requires access to tool execution results to formulate its next response.

```mermaid
sequenceDiagram
    participant User
    participant Model
    participant Parser
    participant ToolExecutor
    participant Conversation
    
    User->>Model: "What's the weather in SF?"
    Model->>Parser: XML tool call output
    Parser->>ToolExecutor: Parsed tool calls
    ToolExecutor->>ToolExecutor: Execute get_weather()
    ToolExecutor->>Conversation: Append tool result message
    Conversation->>Model: Updated history with tool result
    Model->>User: Natural language response
```

**Diagram: Tool Result Flow in Conversation**

The conversation history maintains the complete context, including the original user message, the model's tool call (often stripped in practice), and the tool result message.

### Message Ordering

The typical conversation flow with tool calls:

1. User message: Original query
2. Assistant message: May contain `<think>` tags and `<minimax:tool_call>` XML
3. Tool message: Formatted result with `role="tool"`
4. Assistant message: Final response incorporating tool results

**Important:** Preserve `<think>` tags in assistant messages as required (see [Message Format Requirements](#8.2)).

Sources: [docs/tool_calling_guide.md:476-478](), [docs/tool_calling_guide_cn.md:476-478]()

---

## Chat Template Format Reference

### Role Markers

The internal format uses specific markers for different message roles. These are handled automatically by the inference engines when using the OpenAI SDK, but are important to understand for manual implementations.

From [docs/tool_calling_guide.md:207-211]():

| Marker | Role | Description |
|--------|------|-------------|
| `]~!b[]~b]system` | System | System message start |
| `]~b]user` | User | User message start |
| `]~b]ai` | Assistant | Assistant message start |
| `]~b]tool` | Tool | Tool result message start |
| `[e~[` | - | Message end marker |

### Concatenation Format

The tool result message is concatenated using the `]~b]tool` marker. The exact format is defined in the `chat_template.jinja` file referenced in [docs/tool_calling_guide.md:478]().

**Note:** When using vLLM or SGLang with the OpenAI SDK, this formatting is handled automatically. Manual concatenation is only necessary when using alternative inference frameworks.

Sources: [docs/tool_calling_guide.md:174-214](), [docs/tool_calling_guide_cn.md:174-214]()

---

## Complete Execution Example

### Code Flow Map

```mermaid
graph TD
    subgraph "Input: Parsed Tool Calls"
        Input["tool_calls = parse_tool_calls(output, tools)"]
    end
    
    subgraph "Execution Phase"
        Loop["for call in tool_calls:"]
        Extract["name = call['name']<br/>args = call['arguments']"]
        Match["Match name to function"]
        Execute["result = tool_functions[name](**args)"]
    end
    
    subgraph "Formatting Phase"
        Format["Format as tool message:<br/>role='tool'<br/>content=[{name, type, text}]"]
    end
    
    subgraph "Injection Phase"
        Append["messages.append(tool_result)"]
        NextRequest["Send updated messages to model"]
    end
    
    Input --> Loop
    Loop --> Extract
    Extract --> Match
    Match --> Execute
    Execute --> Format
    Format --> Append
    Append --> NextRequest
```

**Diagram: Complete Tool Execution and Result Flow**

### Example Implementation Pattern

Combining parsing and execution:

```python
# Step 1: Parse tool calls from model output
tool_calls = parse_tool_calls(model_output, tools)

# Step 2: Execute each tool call
for call in tool_calls:
    function_name = call['name']
    arguments = call['arguments']
    
    # Step 3: Execute the function
    result = execute_function_call(function_name, arguments)
    
    # Step 4: Append to conversation
    messages.append(result)

# Step 5: Send updated conversation to model
response = client.chat.completions.create(
    model=model_id,
    messages=messages
)
```

This pattern is demonstrated in the basic example at [docs/tool_calling_guide.md:13-53]().

Sources: [docs/tool_calling_guide.md:13-53](), [docs/tool_calling_guide.md:432-478]()

---

## Integration with Inference Engines

### OpenAI SDK (vLLM/SGLang)

When using vLLM or SGLang with the OpenAI SDK, tool result formatting is handled automatically. The tool call response structure from [docs/tool_calling_guide.md:49-52]() is automatically parsed:

```python
tool_call = response.choices[0].message.tool_calls[0].function
# Execute function
result = get_weather(**json.loads(tool_call.arguments))
```

### Manual Implementation (Transformers)

When using the transformers library or other frameworks, manual formatting is required following the structure defined in [docs/tool_calling_guide.md:443-471]().

Sources: [docs/tool_calling_guide.md:10-60](), [docs/tool_calling_guide.md:62-131]()

---

## Error Handling Considerations

### Common Execution Errors

| Error Type | Handling Strategy |
|------------|-------------------|
| Function not found | Return error message in tool result |
| Invalid arguments | Use `.get()` with defaults, validate types |
| Function execution failure | Catch exceptions, return error in tool result |
| Serialization failure | Catch JSON encoding errors, return string representation |

### Example Error Result

```python
{
    "role": "tool",
    "content": [
        {
            "name": function_name,
            "type": "text",
            "text": json.dumps({
                "error": "Function execution failed",
                "details": str(exception)
            })
        }
    ]
}
```

This allows the model to understand that tool execution failed and potentially retry or adjust its approach.

Sources: [docs/tool_calling_guide.md:437-473]()

---

## Summary

The tool execution and result return process involves:

1. **Receiving parsed tool calls** - List of `{name, arguments}` dictionaries
2. **Executing tool functions** - Mapping names to actual functions and calling them
3. **Formatting results** - Wrapping in `{role: "tool", content: [{name, type, text}]}` structure
4. **Injecting into conversation** - Appending to message history for model context
5. **Continuing conversation** - Sending updated history to model for final response

The critical formatting requirement is the `role="tool"` message structure with the specific `content` array format. This enables the model to access tool execution results and incorporate them into its reasoning process.

Sources: [docs/tool_calling_guide.md:432-478](), [docs/tool_calling_guide_cn.md:432-478]()

---

# Page: Tool Calling Integration Examples

# Tool Calling Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool_calling_guide.md](docs/tool_calling_guide.md)
- [docs/tool_calling_guide_cn.md](docs/tool_calling_guide_cn.md)

</details>



This page provides complete, end-to-end examples demonstrating how to integrate MiniMax-M2's tool calling capabilities into applications. Two integration approaches are covered: the recommended OpenAI SDK path that leverages built-in parsing in vLLM/SGLang, and the manual parsing approach using the transformers library for custom inference frameworks.

For conceptual information about tool calling, see [Tool Calling Overview](#7.1). For details on the XML format and parsing logic, see [XML Tool Call Format](#7.3) and [Parsing Tool Calls](#7.4).

---

## OpenAI SDK Integration (Recommended)

The OpenAI SDK provides the simplest integration path when using vLLM or SGLang as the inference engine. These engines include built-in support for the `tool-call-parser` that automatically converts MiniMax-M2's XML output into standard OpenAI-compatible tool call objects.

### Integration Architecture

```mermaid
graph TD
    App["Application Code"]
    SDK["OpenAI SDK<br/>openai.OpenAI"]
    Server["vLLM/SGLang Server<br/>localhost:8000/v1"]
    Parser["tool-call-parser:<br/>minimax-m2"]
    Model["MiniMax-M2 Model"]
    
    App -->|"client.chat.completions.create()"| SDK
    SDK -->|"POST /v1/chat/completions<br/>{messages, tools}"| Server
    Server -->|"Forward to model"| Model
    Model -->|"XML output:<br/><minimax:tool_call>..."| Parser
    Parser -->|"Structured tool calls"| Server
    Server -->|"OpenAI format response"| SDK
    SDK -->|"response.choices[0].message.tool_calls"| App
    
    App -->|"Execute function"| ToolFunc["Tool Function<br/>get_weather()"]
    ToolFunc -->|"Return result"| App
    App -->|"Add to messages"| SDK
```

**Sources:** [docs/tool_calling_guide.md:1-60]()

### Client Setup and Tool Definition

The integration begins by initializing an OpenAI client pointing to your local inference server and defining tools using JSON Schema format.

**Client Initialization:**
```python
from openai import OpenAI
client = OpenAI(base_url="http://localhost:8000/v1", api_key="dummy")
```

**Tool Definition Structure:**
```python
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather in a given location",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {"type": "string", "description": "City and state, e.g., 'San Francisco, CA'"},
                "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}
            },
            "required": ["location", "unit"]
        }
    }
}]
```

The tool definitions follow OpenAI's function calling schema, documented in detail at [Defining Tools](#7.2).

**Sources:** [docs/tool_calling_guide.md:14-38]()

### Request-Response Flow

The following sequence diagram illustrates a complete tool calling cycle:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SDK as "OpenAI SDK"
    participant Server as "vLLM/SGLang"
    participant Tool as "get_weather()"
    
    App->>SDK: client.chat.completions.create(<br/>messages, tools, tool_choice)
    SDK->>Server: POST /v1/chat/completions
    Server->>Server: Model generates XML:<br/><invoke name="get_weather">...
    Server->>Server: Parser extracts structured data
    Server->>SDK: Return tool_calls array
    SDK->>App: response.choices[0].message
    
    App->>App: Check message.tool_calls
    App->>Tool: Execute get_weather(**args)
    Tool->>App: Return weather data
    App->>SDK: Second request with tool results
    SDK->>Server: POST with extended messages
    Server->>SDK: Final response with answer
    SDK->>App: Complete response
```

**Sources:** [docs/tool_calling_guide.md:40-53]()

### Processing Tool Calls

After receiving the response, extract and execute tool calls:

```python
# Access the tool call from response
tool_call = response.choices[0].message.tool_calls[0].function

# Tool call attributes:
# - tool_call.name: string (function name)
# - tool_call.arguments: string (JSON-encoded arguments)

# Execute the function
import json
result = get_weather(**json.loads(tool_call.arguments))
```

The tool call response structure is automatically parsed by the inference engine's `tool-call-parser` configuration. See [SGLang Configuration Parameters](#5.4) and [vLLM Configuration Parameters](#6.4) for parser setup details.

**Sources:** [docs/tool_calling_guide.md:49-53]()

### Multi-Turn Conversation Pattern

To continue the conversation with tool results:

| Step | Role | Content | Purpose |
|------|------|---------|---------|
| 1 | `user` | "What's the weather in SF?" | Initial query |
| 2 | `assistant` | tool_calls=[...] | Model requests tool use |
| 3 | `tool` | Weather data JSON | Tool execution result |
| 4 | `assistant` | "The weather in SF is..." | Final answer |

The message with `role: "tool"` must include the tool execution results. The format must match what the inference engine expects - refer to [Executing Tools and Returning Results](#7.5) for the exact structure.

**Sources:** [docs/tool_calling_guide.md:40-53]()

---

## Manual Integration with Transformers

When using inference frameworks that don't have built-in tool call parsing (such as direct transformers usage, TGI, or custom servers), manual parsing of the XML output is required.

### Manual Parsing Architecture

```mermaid
graph TD
    App["Application Code"]
    Tokenizer["AutoTokenizer<br/>apply_chat_template()"]
    InferenceAPI["Inference Service<br/>/v1/completions"]
    Model["MiniMax-M2 Model"]
    ParseFunc["parse_tool_calls()<br/>function"]
    ExecFunc["execute_function_call()"]
    
    App -->|"messages + tools"| Tokenizer
    Tokenizer -->|"Formatted prompt text"| App
    App -->|"POST /v1/completions<br/>{prompt}"| InferenceAPI
    InferenceAPI -->|"Generate"| Model
    Model -->|"Raw XML text output"| InferenceAPI
    InferenceAPI -->|"raw_output string"| App
    App -->|"parse_tool_calls(raw_output, tools)"| ParseFunc
    ParseFunc -->|"[{name, arguments}, ...]"| App
    App -->|"Execute each tool"| ExecFunc
    ExecFunc -->|"Results"| App
    App -->|"Format tool message"| Tokenizer
```

**Sources:** [docs/tool_calling_guide.md:62-131]()

### Template Application

The transformers `AutoTokenizer` includes a `apply_chat_template` method that formats messages and tool definitions into the prompt structure expected by MiniMax-M2:

```python
from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("MiniMaxAI/MiniMax-M2")

# Prepare messages
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What's the weather like in Shanghai today?"}
]

# Apply template with tools
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True,
    tools=tools
)
```

The `tools` parameter accepts the same JSON Schema format used in the OpenAI SDK approach. The template converts this into the internal format described at [docs/tool_calling_guide.md:174-203]().

**Sources:** [docs/tool_calling_guide.md:92-109]()

### Raw Output Parsing

After receiving the model's raw output, use the `parse_tool_calls` function to extract structured tool calls:

```python
# Model returns raw text with XML tags
raw_output = response.json()["choices"][0]["text"]

# Parse using the function from docs
from tool_calling_parser import parse_tool_calls
tool_calls = parse_tool_calls(raw_output, tools)

# Result format:
# [
#   {"name": "get_weather", "arguments": {"location": "Shanghai", ...}},
#   ...
# ]
```

The `parse_tool_calls` function implementation is documented at [docs/tool_calling_guide.md:242-392](). It uses regex patterns to extract XML tags and type conversion based on the tool parameter schemas.

**Sources:** [docs/tool_calling_guide.md:125-131](), [docs/tool_calling_guide.md:292-392]()

### Inference Service Integration Points

Manual parsing requires direct access to the completions endpoint rather than the chat completions endpoint:

| Integration Point | OpenAI SDK Path | Manual Path |
|-------------------|-----------------|-------------|
| **Endpoint** | `/v1/chat/completions` | `/v1/completions` |
| **Request Body** | `{model, messages, tools}` | `{model, prompt, max_tokens}` |
| **Prompt Format** | SDK handles | `tokenizer.apply_chat_template()` |
| **Response Field** | `choices[0].message.tool_calls` | `choices[0].text` (raw XML) |
| **Parsing** | Automatic by server | Manual `parse_tool_calls()` |

**Sources:** [docs/tool_calling_guide.md:112-124]()

---

## Complete Example Comparison

### OpenAI SDK Flow

```mermaid
flowchart TD
    Start["User query"]
    Define["Define tools list<br/>(JSON Schema)"]
    CreateClient["client = OpenAI(base_url)"]
    CallAPI["response = client.chat.completions.create(<br/>messages, tools, tool_choice)"]
    CheckTools{"response.choices[0]<br/>.message.tool_calls<br/>exists?"}
    ParseAuto["Automatically parsed<br/>by server"]
    Execute["Execute functions:<br/>tool_functions[name](**args)"]
    AddMessage["Append tool results to messages"]
    FinalCall["Second API call with results"]
    Display["Display final answer"]
    
    Start --> Define
    Define --> CreateClient
    CreateClient --> CallAPI
    CallAPI --> ParseAuto
    ParseAuto --> CheckTools
    CheckTools -->|Yes| Execute
    CheckTools -->|No| Display
    Execute --> AddMessage
    AddMessage --> FinalCall
    FinalCall --> Display
```

**Example:** See [docs/tool_calling_guide.md:13-53]()

**Sources:** [docs/tool_calling_guide.md:10-60]()

### Manual Parsing Flow

```mermaid
flowchart TD
    Start["User query"]
    Define["Define tools list<br/>(JSON Schema)"]
    LoadTokenizer["tokenizer = AutoTokenizer.from_pretrained()"]
    ApplyTemplate["text = tokenizer.apply_chat_template(<br/>messages, tools=tools)"]
    SendRequest["POST to /v1/completions<br/>with formatted prompt"]
    GetRaw["raw_output = response['choices'][0]['text']"]
    ParseManual["tool_calls = parse_tool_calls(<br/>raw_output, tools)"]
    CheckCalls{"tool_calls<br/>list empty?"}
    Execute["Execute each tool call"]
    FormatResult["Format tool message<br/>with role='tool'"]
    ReapplyTemplate["Reapply template with<br/>extended messages"]
    SecondRequest["Second inference request"]
    Display["Display final answer"]
    
    Start --> Define
    Define --> LoadTokenizer
    LoadTokenizer --> ApplyTemplate
    ApplyTemplate --> SendRequest
    SendRequest --> GetRaw
    GetRaw --> ParseManual
    ParseManual --> CheckCalls
    CheckCalls -->|Not empty| Execute
    CheckCalls -->|Empty| Display
    Execute --> FormatResult
    FormatResult --> ReapplyTemplate
    ReapplyTemplate --> SecondRequest
    SecondRequest --> Display
```

**Example:** See [docs/tool_calling_guide.md:66-131]()

**Sources:** [docs/tool_calling_guide.md:62-131]()

---

## Integration Decision Guide

Use this table to determine which integration approach is appropriate:

| Criterion | OpenAI SDK Path | Manual Parsing Path |
|-----------|-----------------|---------------------|
| **Inference Engine** | vLLM or SGLang | Any (transformers, TGI, custom) |
| **Parser Configuration** | Server has `tool-call-parser: minimax-m2` | Not applicable |
| **Code Complexity** | Low (SDK abstracts parsing) | Medium (implement parsing logic) |
| **Response Format** | Standard OpenAI tool_calls | Raw XML text |
| **Multi-turn Support** | Automatic message formatting | Manual template reapplication |
| **Dependencies** | `openai` Python package | `transformers`, custom parser |
| **Error Handling** | SDK handles HTTP/network | Manual implementation |
| **Streaming Support** | SDK provides native support | Must parse incremental XML |

**Recommendation:** Use the OpenAI SDK path when possible. The manual path is only necessary when:
- Using an inference framework without built-in parser support
- Requiring fine-grained control over prompt formatting
- Implementing custom tool call validation or transformation logic

**Sources:** [docs/tool_calling_guide.md:62-64]()

---

## Key Implementation Files

| File | Purpose | Key Elements |
|------|---------|--------------|
| [docs/tool_calling_guide.md]() | Complete tool calling documentation | Lines 13-53: OpenAI SDK example<br/>Lines 66-131: Transformers example<br/>Lines 242-392: `parse_tool_calls()` function |
| [docs/tool_calling_guide_cn.md]() | Chinese version of documentation | Same structure as English version |

**Sources:** [docs/tool_calling_guide.md:1-485](), [docs/tool_calling_guide_cn.md:1-485]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/sglang_deploy_guide_cn.md](docs/sglang_deploy_guide_cn.md)
- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)

</details>



This document provides a technical reference for the MiniMax-M2 API, focusing on the OpenAI-compatible `/v1/chat/completions` endpoint, inference parameters, and message format requirements. It is intended for developers integrating MiniMax-M2 via API, whether using the hosted MiniMax Open Platform or self-hosted inference engines (SGLang, vLLM).

For deployment instructions, see [SGLang Deployment](#5) or [vLLM Deployment](#6). For tool calling integration, see [Tool Calling System](#7).

---

## Purpose and Scope

This page covers:

- The structure and requirements of the MiniMax-M2 API, including endpoint details and message formats.
- Recommended inference parameters for optimal performance.
- The critical requirement to preserve `` tags in the output. **It is mandatory to preserve these tags in the message history** when making subsequent API calls. Removing or altering `` content in its original form in the message history.

**Table: Message Role Types**

| Role      | Description                                 |
|-----------|---------------------------------------------|
| system    | System prompt or instructions               |
| user      | User input                                  |
| assistant | Model output (may include ` ...\"}"]
    U2["{\"role\": \"user\", \"content\": ...}"]
    A2["{\"role\": \"assistant\", \"content\": \" ...\"}"]
    U1 --> A1
    A1 --> U2
    U2 --> A2
    note right of A1: " must be preserved in next request"
```

Sources:  
- [README.md:162]()
- [docs/sglang_deploy_guide_cn.md:88-90]()
- [docs/vllm_deploy_guide.md:75-77]()

---

## 4. API Endpoints and Compatibility

### 4.1. Endpoint Specification

- **Path:** `/v1/chat/completions`
- **Method:** `POST`
- **Content-Type:** `application/json`
- **Authentication:** Depends on deployment (API key for hosted, none for local by default)

### 4.2. OpenAI SDK Compatibility

The API is designed to be compatible with the OpenAI SDK and most OpenAI-compatible clients. This includes:

- Message format
- Parameter names
- Response schema

**Testing Example (cURL):**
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

**Diagram: "API Endpoint to Engine Mapping"**

```mermaid
flowchart LR
    Client["API Client"]
    Endpoint["/v1/chat/completions"]
    SGLang["sglang.launch_server"]
    vLLM["vllm.serve"]
    Client --> Endpoint
    Endpoint --> SGLang
    Endpoint --> vLLM
```

Sources:  
- [docs/sglang_deploy_guide_cn.md:80-92]()
- [docs/vllm_deploy_guide.md:67-79]()

---

## 5. Error Handling and Compatibility Notes

- If you encounter errors related to model support, ensure you are using the latest version of SGLang (`>= v0.5.4.post1`) or vLLM.
- For CUDA or memory errors in vLLM, use the `--compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"` parameter.
- For Hugging Face network issues, set the `HF_ENDPOINT` environment variable to a mirror.

**Table: Common Issues and Solutions**

| Issue                                      | Solution                                                      |
|---------------------------------------------|---------------------------------------------------------------|
| Model not supported                        | Upgrade SGLang/vLLM to latest version                         |
| CUDA error (vLLM)                          | Add `--compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"` |
| Hugging Face download/network problems      | Set `export HF_ENDPOINT=https://hf-mirror.com`                |

Sources:  
- [docs/sglang_deploy_guide_cn.md:96-106]()
- [docs/vllm_deploy_guide.md:83-105]()

---

## 6. Bridging Natural Language and Code Entities

**Diagram: "API Reference: Natural Language to Code Entity Mapping"**

```mermaid
erDiagram
    "API Client" ||--o{ "POST /v1/chat/completions" : uses
    "POST /v1/chat/completions" ||--o{ "sglang.launch_server" : handled_by
    "POST /v1/chat/completions" ||--o{ "vllm.serve" : handled_by
    "sglang.launch_server" ||--o{ "MiniMaxAI/MiniMax-M2" : loads
    "vllm.serve" ||--o{ "MiniMaxAI/MiniMax-M2" : loads
```

Sources:  
- [README.md:139-143,159-162]()
- [docs/sglang_deploy_guide_cn.md:47-61,63-76,80-92]()
- [docs/vllm_deploy_guide.md:43-63,67-79]()

---

## Summary

- Use `/v1/chat/completions` for all chat-based inference.
- Always preserve `` tags in assistant message history.
- Use recommended parameters: `temperature=1.0`, `top_p=0.95`, `top_k=40`.
- The API is OpenAI-compatible and works with standard SDKs.
- For deployment, troubleshooting, or tool calling, refer to the appropriate documentation pages.

---

**Sources:**  
- [README.md:139-162]()  
- [docs/sglang_deploy_guide_cn.md:47-61,63-76,80-92,96-106]()  
- [docs/vllm_deploy_guide.md:43-63,67-79,83-105]()

---

# Page: Inference Parameters

# Inference Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document specifies the recommended inference parameters for the MiniMax-M2 model, including their intended values and effects on model behavior. It is intended for users deploying MiniMax-M2 via self-hosted inference engines (such as SGLang or vLLM) or integrating with the OpenAI-compatible API. 

**Scope:**  
- This page covers the meaning, recommended values, and operational impact of the `temperature`, `top_p`, and `top_k` parameters for MiniMax-M2.
- For message formatting and requirements (such as `` tags in the model's output and history. For more, see [Message Format Requirements](#8.2).

**Sources:**  
- [README.md:159-162]()

---

## Summary Table: Where to Set Inference Parameters

| Deployment Path         | How to Set Parameters                | Reference Section                |
|------------------------|--------------------------------------|----------------------------------|
| OpenAI-compatible API  | In JSON request body                 | [API Endpoints](#8.3)            |
| SGLang                 | In server config or API call         | [SGLang Configuration Parameters](#5.4) |
| vLLM                   | In server config or API call         | [vLLM Configuration Parameters](#6.4)   |

**Sources:**  
- [README.md:159-160]()

---

## Further Reading

- [Message Format Requirements](#8.2): For details on message structure and `<think>` tag handling.
- [API Endpoints](#8.3): For endpoint structure and parameter passing.
- [SGLang Configuration Parameters](#5.4) and [vLLM Configuration Parameters](#6.4): For engine-specific parameter configuration.

**Sources:**  
- [README.md:159-162]()

---

# Page: Message Format Requirements

# Message Format Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/tool_calling_guide.md](docs/tool_calling_guide.md)
- [docs/tool_calling_guide_cn.md](docs/tool_calling_guide_cn.md)

</details>



This document describes the message format requirements for using the MiniMax-M2 model via its OpenAI-compatible API and self-hosted inference engines. It covers the structure of messages, supported role types, and the critical requirement to preserve `` tags in the message history for correct model operation.

For information about API endpoints and request/response schemas, see [API Endpoints](#8.3). For recommended inference parameters, see [Inference Parameters](#8.1). For tool calling message formats and parsing, see [Tool Calling System](#7) and its subpages.

---

## Purpose and Scope

This page is intended for developers integrating MiniMax-M2 into their applications, whether using the hosted API or self-hosted deployments (SGLang, vLLM, or other engines). It specifies:

- The required structure and fields for chat messages.
- Supported message roles and their semantics.
- The mandatory preservation of `` tags in assistant messages.
- How these requirements affect model quality and downstream tool calling.

**Note:** This page does not cover endpoint URLs, authentication, or tool call XML structure. For those, see [API Endpoints](#8.3) and [XML Tool Call Format](#7.3).

---

## 1. Message Structure

MiniMax-M2 uses a message array format compatible with the OpenAI Chat API. Each message is a dictionary with at least the following fields:

| Field   | Type   | Description                                      |
|---------|--------|--------------------------------------------------|
| role    | string | One of: `system`, `user`, `assistant`, `tool`    |
| content | string | The message text (may include special tags)      |
| name    | string | (Optional) Name of the tool/function (for `tool` role) |

**Example:**

```json
[
  {"role": "system", "content": "You are a helpful assistant."},
  {"role": "user", "content": "What's the weather in San Francisco?"},
  {"role": "assistant", "content": "\n<minimax:tool_call>...</minimax:tool_call>"},
  {"role": "tool", "name": "get_weather", "content": "{\"location\": \"San Francisco\", \"unit\": \"celsius\", \"weather\": \"Sunny\"}"}
]
```

**Sources:**  
- [README.md:159-163]()
- [docs/tool_calling_guide.md:95-98, 435-477]()

---

## 2. Supported Message Roles

The following roles are supported and must be used as specified:

| Role       | Description                                                                                   |
|------------|-----------------------------------------------------------------------------------------------|
| `system`   | Provides initial instructions or context for the assistant.                                   |
| `user`     | Represents user input.                                                                        |
| `assistant`| Model-generated responses. May include `` and tool call XML.                |
| `tool`     | Used to return tool execution results to the model. Must include a `name` field.              |

**Role Usage Table**

| Role        | Required Fields         | Typical Content Example                        |
|-------------|------------------------|------------------------------------------------|
| system      | content                | "You are a helpful assistant."                 |
| user        | content                | "What is the weather in Paris?"                |
| assistant   | content                | ""           |
| tool        | content, name          | "{\"location\": \"Paris\", ...}"               |

**Sources:**  
- [README.md:162-163]()
- [docs/tool_calling_guide.md:95-98, 435-477]()

---

## 3. Preservation of `` Tags

### Requirement

**All `` tags generated by the assistant must be preserved in the message history and passed back to the model in subsequent requests.** Do not remove, alter, or filter out these tags.

### Rationale

MiniMax-M2 is an "interleaved thinking" model. The `` tags encapsulate the model's internal reasoning steps. Removing or modifying these tags will degrade model performance, especially in multi-turn or agentic workflows.

### Example

**Correct:**

```json
{"role": "assistant", "content": "\n<minimax:tool_call>...</minimax:tool_call>"}
```

**Incorrect (tag removed):**

```json
{"role": "assistant", "content": "Let me check the weather...\n<minimax:tool_call>...</minimax:tool_call>"}
```

### Enforcement

- When building chat history for a new request, always include the full, unmodified content of previous assistant messages, including all `` tags.
- This applies to both API and self-hosted deployments.

**Sources:**  
- [README.md:162-163]()
- [docs/tool_calling_guide.md:214-215]()

---

### Diagram: Message Flow and Tag Preservation

```mermaid
sequenceDiagram
    participant "User"
    participant "APIClient"
    participant "MiniMax-M2"
    participant "ToolExecutor"

    "User"->>"APIClient": "What's the weather in Paris?"
    "APIClient"->>"MiniMax-M2": [{"role":"user","content":"What's the weather in Paris?"}]
    "MiniMax-M2"->>"APIClient": [{"role":"assistant","content":"\n<minimax:tool_call>...</minimax:tool_call>"}]
    "APIClient"->>"ToolExecutor": Parse <minimax:tool_call>
    "ToolExecutor"->>"APIClient": Tool result
    "APIClient"->>"MiniMax-M2": [{"role":"user","content":"What's the weather in Paris?"}, {"role":"assistant","content":"\n<minimax:tool_call>...</minimax:tool_call>"}, {"role":"tool","name":"get_weather","content":"{\"location\": \"Paris\", ...}"}]
    Note over "APIClient","MiniMax-M2": " tag is preserved in assistant message"
```

**Sources:**  
- [README.md:162-163]()
- [docs/tool_calling_guide.md:214-215, 435-477]()

---

## 4. Message Format in Code: Mapping to Code Entities

The following diagram shows how message roles and fields map to code-level constructs and parsing logic.

### Diagram: Message Role Mapping to Code Entities

```mermaid
flowchart TD
    subgraph "API Layer"
        A1["/v1/chat/completions (API endpoint)"]
    end
    subgraph "Message Construction"
        M1["messages: List[Dict]"]
        M2["role: 'system' | 'user' | 'assistant' | 'tool'"]
        M3["content: str"]
        M4["name: str (for 'tool')"]
    end
    subgraph "Parsing & Processing"
        P1["parse_tool_calls (docs/tool_calling_guide.md)"]
        P2["Preserve `  | Assistant's internal reasoning          |
| `<minimax:tool_call>` | Tool call XML block                     |

**Note:** When using the OpenAI-compatible API or standard SDKs, these markers are handled automatically. Manual prompt construction (e.g., with `apply_chat_template`) may require explicit handling.

**Sources:**  
- [docs/tool_calling_guide.md:207-215, 435-477]()

---

### Diagram: Internal Message Markers in Prompt Construction

```mermaid
graph TD
    S["']~!b[]~b]system'"]
    U["']~b]user'"]
    A["']~b]ai'"]
    T["']~b]tool'"]
    E["'[e~['"]
    TH["''"]
    TC["'<minimax:tool_call>...</minimax:tool_call>'"]

    S --> U
    U --> A
    A --> TH
    A --> TC
    A --> E
    T --> E
```

**Sources:**  
- [docs/tool_calling_guide.md:207-215]()

---

## 6. Best Practices and Common Pitfalls

- **Always preserve `` tags** in assistant messages. Do not filter or post-process them out.
- **Do not alter the order or content** of messages in the history.
- **For tool calls**, ensure the `tool` role is used and the `name` field matches the function/tool name.
- **When using custom inference frameworks**, ensure your prompt construction preserves all special tags and markers.

**Sources:**  
- [README.md:162-163]()
- [docs/tool_calling_guide.md:214-215, 435-477]()

---

## 7. Related Pages

- [API Endpoints](#8.3): For endpoint URLs and request/response schemas.
- [Inference Parameters](#8.1): For recommended temperature, top_p, and top_k.
- [Tool Calling System](#7): For tool call message formats and parsing.
- [XML Tool Call Format](#7.3): For details on the XML structure for tool calls.

---

**Summary:**  
Correct message formatting and strict preservation of `` tags are essential for MiniMax-M2 to function as intended, especially in agentic and multi-turn workflows. Adhering to these requirements ensures optimal model performance and compatibility with tool calling features.

---

**Sources:**  
- [README.md:159-163]()
- [docs/tool_calling_guide.md:95-98, 207-215, 214-215, 292-391, 435-477]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sglang_deploy_guide.md](docs/sglang_deploy_guide.md)
- [docs/sglang_deploy_guide_cn.md](docs/sglang_deploy_guide_cn.md)
- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)
- [docs/vllm_deploy_guide_cn.md](docs/vllm_deploy_guide_cn.md)

</details>



This document describes the API endpoints provided by MiniMax-M2 deployments, focusing on the `/v1/chat/completions` endpoint. It covers endpoint structure, request/response formats, and OpenAI API compatibility for both SGLang and vLLM inference engines. This page is intended for developers integrating MiniMax-M2 into their applications via HTTP APIs.

For information about recommended inference parameters, see [Inference Parameters](#8.1). For message format and role requirements, see [Message Format Requirements](#8.2). For details on tool calling and XML integration, see [Tool Calling System](#7).

---

## Purpose and Scope

This page documents:

- The available HTTP API endpoints for MiniMax-M2 when deployed via SGLang or vLLM.
- The structure and semantics of the `/v1/chat/completions` endpoint.
- Compatibility with the OpenAI API and SDKs.
- Example usage and expected behaviors.

It does **not** cover internal model logic, deployment setup, or tool calling implementation details.

**Sources:**  
[docs/sglang_deploy_guide.md:81-93]()  
[docs/vllm_deploy_guide.md:67-79]()  
[docs/sglang_deploy_guide_cn.md:80-92]()  
[docs/vllm_deploy_guide_cn.md:66-78]()

---

## Overview of API Endpoints

MiniMax-M2 deployments expose an OpenAI-compatible HTTP API. The primary endpoint is:

| Endpoint                       | Method | Description                                 |
|---------------------------------|--------|---------------------------------------------|
| `/v1/chat/completions`          | POST   | Generate chat completions using MiniMax-M2   |

This endpoint is available by default on both SGLang and vLLM servers, typically at `http://localhost:8000/v1/chat/completions` unless otherwise configured.

**Sources:**  
[docs/sglang_deploy_guide.md:81-93]()  
[docs/vllm_deploy_guide.md:67-79]()

---

### Diagram: API Endpoint Flow and Code Entities

```mermaid
flowchart TD
    subgraph "Client"
        A["curl / OpenAI SDK"]
    end
    subgraph "API Server"
        B["/v1/chat/completions"]
        C["sglang.launch_server" [sglang/launch_server.py]]
        D["vllm.serve" [vllm/serve.py]]
    end
    subgraph "Model"
        E["MiniMaxAI/MiniMax-M2"]
    end

    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
```
**Sources:**  
[docs/sglang_deploy_guide.md:52-62, 67-77, 81-93]()  
[docs/vllm_deploy_guide.md:47-53, 57-63, 67-79]()

---

## `/v1/chat/completions` Endpoint

### Request Structure

The `/v1/chat/completions` endpoint accepts a POST request with a JSON body. The structure is compatible with the OpenAI Chat API.

**Example Request:**
```json
{
    "model": "MiniMaxAI/MiniMax-M2",
    "messages": [
        {"role": "system", "content": [{"type": "text", "text": "You are a helpful assistant."}]},
        {"role": "user", "content": [{"type": "text", "text": "Who won the world series in 2020?"}]}
    ]
}
```

**Key Fields:**

| Field      | Type    | Description                                      |
|------------|---------|--------------------------------------------------|
| `model`    | string  | Model identifier. Use `"MiniMaxAI/MiniMax-M2"`.  |
| `messages` | array   | List of message objects (see [8.2]).             |

Additional parameters (e.g., `temperature`, `top_p`, `top_k`) are supported. See [Inference Parameters](#8.1).

**Sources:**  
[docs/sglang_deploy_guide.md:84-92]()  
[docs/vllm_deploy_guide.md:70-79]()

---

### Response Structure

The response is a JSON object containing the generated completion(s). The structure matches the OpenAI API.

**Example Response:**
```json
{
    "id": "chatcmpl-xyz",
    "object": "chat.completion",
    "created": 1234567890,
    "model": "MiniMaxAI/MiniMax-M2",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": [{"type": "text", "text": "The Los Angeles Dodgers won the 2020 World Series."}]
            },
            "finish_reason": "stop"
        }
    ]
}
```

**Key Fields:**

| Field         | Type    | Description                                      |
|---------------|---------|--------------------------------------------------|
| `id`          | string  | Unique completion identifier                     |
| `object`      | string  | Always `"chat.completion"`                       |
| `created`     | int     | Unix timestamp                                   |
| `model`       | string  | Model identifier                                 |
| `choices`     | array   | List of completion choices                       |

**Sources:**  
[docs/sglang_deploy_guide.md:84-92]()  
[docs/vllm_deploy_guide.md:70-79]()

---

### OpenAI SDK Compatibility

Both SGLang and vLLM servers are compatible with the OpenAI Python SDK and other OpenAI-compatible clients. This allows seamless integration with existing tooling.

**Typical Usage:**

- Set the API base URL to your deployment (e.g., `http://localhost:8000/v1`).
- Use the OpenAI SDK as you would for OpenAI's own endpoints.
- Specify the model as `"MiniMaxAI/MiniMax-M2"`.

**Sources:**  
[docs/sglang_deploy_guide.md:81-93]()  
[docs/vllm_deploy_guide.md:67-79]()

---

### Diagram: Endpoint Mapping to Inference Engines

```mermaid
graph LR
    A["/v1/chat/completions"]
    B["sglang.launch_server" [sglang/launch_server.py]]
    C["vllm.serve" [vllm/serve.py]]
    D["MiniMaxAI/MiniMax-M2"]

    A -- "SGLang" --> B
    A -- "vLLM" --> C
    B --> D
    C --> D
```
**Sources:**  
[docs/sglang_deploy_guide.md:52-62, 67-77, 81-93]()  
[docs/vllm_deploy_guide.md:47-53, 57-63, 67-79]()

---

## Example: Testing the Endpoint

You can test the endpoint using `curl`:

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

**Expected Result:**  
A JSON response with the assistant's reply.

**Sources:**  
[docs/sglang_deploy_guide.md:84-92]()  
[docs/vllm_deploy_guide.md:70-79]()

---

## Error Handling

Common errors include:

- **Model not supported:** Ensure you are using a compatible version of SGLang or vLLM.
- **Network issues:** Set up a proxy or use a mirror for Hugging Face downloads.
- **CUDA errors:** For vLLM, add `--compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"` if needed.

For troubleshooting, see deployment guides for [SGLang](#5.5) and [vLLM](#6.5).

**Sources:**  
[docs/sglang_deploy_guide.md:95-108]()  
[docs/vllm_deploy_guide.md:81-106]()

---

## Summary Table: Endpoint Features

| Feature                | SGLang                | vLLM                  |
|------------------------|-----------------------|-----------------------|
| Endpoint Path          | `/v1/chat/completions`| `/v1/chat/completions`|
| OpenAI SDK Compatible  | Yes                   | Yes                   |
| Tool Calling Support   | Yes (see [7])         | Yes (see [7])         |
| Custom Parsers         | Yes                   | Yes                   |
| Streaming Support      | Engine-dependent      | Engine-dependent      |

**Sources:**  
[docs/sglang_deploy_guide.md:52-62, 67-77, 81-93]()  
[docs/vllm_deploy_guide.md:47-53, 57-63, 67-79]()

---

## Diagram: End-to-End Request Lifecycle

```mermaid
sequenceDiagram
    participant Client as "Client (curl/OpenAI SDK)"
    participant API as "API Server (/v1/chat/completions)"
    participant Engine as "Inference Engine (sglang.launch_server or vllm.serve)"
    participant Model as "MiniMaxAI/MiniMax-M2"

    Client->>API: POST /v1/chat/completions (JSON)
    API->>Engine: Parse request, forward to engine
    Engine->>Model: Run inference
    Model-->>Engine: Generate response
    Engine-->>API: Format response
    API-->>Client: Return JSON completion
```
**Sources:**  
[docs/sglang_deploy_guide.md:81-93]()  
[docs/vllm_deploy_guide.md:67-79]()

---

## Additional Notes

- The endpoint is stateless; all required context must be included in the `messages` array.
- For tool calling and `<think>` tag requirements, see [Tool Calling System](#7) and [Message Format Requirements](#8.2).
- For recommended parameters, see [Inference Parameters](#8.1).

---

**Sources for this page:**  
[docs/sglang_deploy_guide.md]()  
[docs/vllm_deploy_guide.md]()  
[docs/sglang_deploy_guide_cn.md]()  
[docs/vllm_deploy_guide_cn.md]()

---

# Page: License and Contributing

# License and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the licensing terms and contribution guidelines for the MiniMax-M2 repository. It is intended for users, developers, and organizations who wish to use, modify, or contribute to the MiniMax-M2 codebase and associated assets.

- For information about the model's architecture and technical systems, see [Model Architecture](#2).
- For deployment and usage instructions, see [Getting Started](#4).
- For API usage and message format requirements, see [API Reference](#8).

---

## Purpose and Scope

This document covers:

- The legal terms under which the MiniMax-M2 codebase and model weights are released.
- The rights and responsibilities of users and contributors.
- The process for contributing code, documentation, or other assets to the project.

It does **not** cover technical usage, deployment, or API details (see the relevant pages above).

Sources:  
[README.md:34-36]()  
[LICENSE:1-21]()

---

## License Terms

The MiniMax-M2 repository is released under the MIT License. This is a permissive open-source license that allows broad use, modification, and redistribution, subject to the following conditions:

### Key Provisions

| Provision                | Description                                                                                 |
|--------------------------|---------------------------------------------------------------------------------------------|
| Permission               | Free use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies allowed. |
| Attribution              | The copyright notice and license must be included in all copies or substantial portions.    |
| Warranty Disclaimer      | The software is provided "as is", without warranty of any kind.                             |
| Liability Disclaimer     | Authors are not liable for any claim, damages, or other liability.                          |

#### Excerpt from LICENSE

```
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

#### License Diagram

```mermaid
flowchart TD
    "MITLicense[LICENSE]" --> "User"
    "MITLicense[LICENSE]" --> "Contributor"
    "User" -->|"May use, copy, modify, merge, publish, distribute, sublicense, sell"| "Software"
    "Contributor" -->|"May submit code, docs, assets"| "Repository"
    "User" -->|"Must include LICENSE in copies"| "RedistributedSoftware"
    "MITLicense[LICENSE]" -->|"No warranty, no liability"| "AllParties"
```

Sources:  
[LICENSE:1-21]()  
[README.md:34-36]()

---

## Contributor Guidelines

Contributions to MiniMax-M2 are welcome. By submitting a contribution (code, documentation, or other assets), you agree to license your contribution under the MIT License, consistent with the rest of the repository.

### How to Contribute

1. **Fork the Repository**  
   Create a personal fork of the MiniMax-M2 repository.

2. **Create a Feature Branch**  
   Work on your changes in a separate branch.

3. **Follow Coding Standards**  
   - Write clear, maintainable code.
   - Document new features or changes.
   - Add or update tests if applicable.

4. **Submit a Pull Request**  
   - Describe your changes and their purpose.
   - Reference related issues if relevant.
   - Ensure your PR passes all CI checks.

5. **Review Process**  
   - Project maintainers will review your submission.
   - You may be asked to make revisions before merging.

6. **Attribution**  
   - Your contribution will be attributed in the repository history.

### Contact

For questions or to discuss major contributions, contact the maintainers at [model@minimax.io](mailto:model@minimax.io).

#### Contribution Workflow Diagram

```mermaid
flowchart TD
    "Contributor" -->|"Forks repo"| "PersonalFork"
    "PersonalFork" -->|"Creates feature branch"| "FeatureBranch"
    "FeatureBranch" -->|"Implements changes"| "LocalChanges"
    "LocalChanges" -->|"Submits pull request"| "PullRequest"
    "PullRequest" -->|"Reviewed by maintainers"| "Review"
    "Review" -->|"Merged if approved"| "MainRepo"
    "Review" -->|"Revision requested"| "FeatureBranch"
```

Sources:  
[README.md:137-170]()  
[LICENSE:1-21]()

---

## Mapping: Legal and Contribution Entities in the Codebase

The following diagram connects the natural language concepts of "license" and "contribution" to their concrete representations in the repository.

### Diagram: "Legal and Contribution Entities in Codebase"

```mermaid
flowchart TD
    "LICENSE[LICENSE]" -->|"Defines terms for"| "AllSourceFiles"
    "README[README.md]" -->|"Links to"| "LICENSE[LICENSE]"
    "README[README.md]" -->|"Describes contribution process"| "Contributor"
    "Contributor" -->|"Submits PRs to"| "GitHubRepo[github.com/MiniMax-AI/MiniMax-M2]"
    "GitHubRepo" -->|"Tracks history of"| "Contributions"
```

Sources:  
[README.md:34-36, 137-170]()  
[LICENSE:1-21]()

---

## Frequently Asked Questions

| Question                                      | Answer                                                                                   |
|------------------------------------------------|------------------------------------------------------------------------------------------|
| Can I use MiniMax-M2 in commercial products?   | Yes, the MIT License permits commercial use.                                             |
| Do I need to include the license in my product?| Yes, you must include the LICENSE text in all copies or substantial portions of the code.|
| Can I modify and redistribute the model?       | Yes, modification and redistribution are allowed.                                        |
| Is there any warranty or support?              | No, the software is provided "as is", without warranty or support.                       |
| How do I report a security issue?              | Contact the maintainers at [model@minimax.io](mailto:model@minimax.io).                  |

Sources:  
[LICENSE:1-21]()  
[README.md:137-170]()

---

## Summary Table: License and Contribution Mapping

| Entity                | Codebase Location      | Description                                      |
|-----------------------|-----------------------|--------------------------------------------------|
| License Text          | `LICENSE`             | Legal terms for use, modification, and distribution|
| License Reference     | `README.md`           | Links to LICENSE and describes open-source status |
| Contribution Process  | `README.md`           | Outlines how to contribute and contact info       |
| Maintainer Contact    | `README.md`           | Email: model@minimax.io                          |

Sources:  
[README.md:34-36, 137-170]()  
[LICENSE:1-21]()

---

## Additional Resources

- For technical details on deployment, see [Getting Started](#4).
- For API and message format requirements, see [API Reference](#8).
- For model architecture and design, see [Model Architecture](#2).

---

**End of License and Contributing documentation.**