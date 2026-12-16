<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2.5 · page 1 Overview · fetched 2026-12-14 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the MiniMax-M2.5 model ecosystem, including its architecture, capabilities, model variants, and access methods. MiniMax-M2.5 is a frontier language model optimized for agentic workflows, particularly excelling in coding, tool-based search, and office productivity tasks.

For deployment instructions, see [Local Deployment](#6). For API integration details, see [API Platform](#5). For tool calling implementation, see [Tool Calling](#7). For training architecture details, see [Training Architecture](#8).

**Sources:** [README.md:1-250]()

---

## What is MiniMax-M2.5

MiniMax-M2.5 is a 220GB language model trained via reinforcement learning in over 200,000 complex real-world environments. The model achieves state-of-the-art performance on coding benchmarks (80.2% on SWE-Bench Verified, 51.3% on Multi-SWE-Bench), search tasks (76.3% on BrowseComp), and office productivity scenarios.

The model is trained using the **Forge RL framework**, an agent-native reinforcement learning system that decouples training-inference engines from agent scaffolds. This architecture enables the model to generalize across different agent harnesses and tool environments.

### Key Characteristics

| Characteristic | Value |
|---|---|
| Model Size | 220GB |
| Training Environments | 200,000+ real-world scenarios |
| Programming Languages | 10+ (Go, C, C++, TypeScript, Rust, Kotlin, Python, Java, JavaScript, PHP, Lua, Dart, Ruby) |
| Training Framework | Forge RL with CISPO algorithm |
| Context Management | Built-in parsers for tool calls and reasoning |

**Sources:** [README.md:57-79](), [README.md:143-161]()

---

## Model Variants

MiniMax-M2.5 is available in two variants that differ in throughput but are identical in capability:

### MiniMax-M2.5

- **Throughput:** 50 tokens per second (TPS)
- **Pricing:** $0.15/M input tokens, $1.2/M output tokens
- **Use Case:** Cost-optimized deployment for applications where lower throughput is acceptable
- **Hourly Cost:** $0.30 running continuously at 50 TPS

### MiniMax-M2.5-Lightning

- **Throughput:** 100 tokens per second (TPS)
- **Pricing:** $0.3/M input tokens, $2.4/M output tokens
- **Use Case:** Performance-optimized deployment requiring rapid token generation
- **Hourly Cost:** $1.00 running continuously at 100 TPS

Both variants support caching and deliver 2-10x faster throughput than competing frontier models.

```mermaid
graph TB
    subgraph "Model Variants"
        M25["MiniMax-M2.5<br/>50 TPS<br/>$0.15/$1.2 per M tokens"]
        M25L["MiniMax-M2.5-Lightning<br/>100 TPS<br/>$0.3/$2.4 per M tokens"]
    end
    
    subgraph "Shared Characteristics"
        Size["220GB model size"]
        Cap["Identical capabilities"]
        Cache["Caching support"]
    end
    
    M25 --> Size
    M25L --> Size
    M25 --> Cap
    M25L --> Cap
    M25 --> Cache
    M25L --> Cache
    
    subgraph "Deployment Targets"
        API["platform.minimax.io"]
        Agent["agent.minimax.io"]
        Local["Local GPU clusters"]
    end
    
    M25 --> API
    M25L --> API
    M25 --> Agent
    M25L --> Agent
    M25 --> Local
    M25L --> Local
```

**Diagram 1:** Model variant comparison showing throughput, pricing, and deployment targets

**Sources:** [README.md:129-133]()

---

## Key Capabilities

### Coding

The model was trained on over 200,000 real-world development environments spanning the full software lifecycle: system design (0-to-1), development (1-to-10), feature iteration (10-to-90), and testing (90-to-100). It covers full-stack projects across Web, Android, iOS, and Windows platforms.

**Performance Metrics:**
- SWE-Bench Verified: 80.2%
- Multi-SWE-Bench: 51.3%
- VIBE-Pro (internal): On par with Opus 4.5
- Droid harness: 79.7% (vs. Opus 4.6: 78.9%)
- OpenCode harness: 76.1% (vs. Opus 4.6: 75.9%)

The model exhibits "spec-writing tendency" where it decomposes features, structure, and UI design before writing code, mimicking experienced software architects.

### Search and Tool Calling

The model achieves industry-leading performance on search and tool use benchmarks:

**Performance Metrics:**
- BrowseComp: 76.3% (with context management)
- RISE (Realistic Interactive Search Evaluation): Expert-level performance on real-world professional tasks

The model demonstrates improved decision-making, solving problems with ~20% fewer rounds compared to M2.1 while maintaining higher accuracy. It integrates two specialized parsers:
- `minimax-m2`: Tool call parser
- `minimax-append-think`: Reasoning parser

### Office Work

The model was trained with input from senior professionals in finance, law, and social sciences to produce deliverable-quality outputs. It integrates deeply with Office Skills for Word formatting, PowerPoint editing, and Excel financial modeling.

**Performance Metrics:**
- GDPval-MM (internal Cowork Agent evaluation): 59.0% average win rate vs. mainstream models
- MEWC (Excel esports competitions): Evaluated on 179 problems from 2021-2026
- Finance Modeling (internal): End-to-end research and analysis via Excel tools

**Sources:** [README.md:65-122]()

---

## System Architecture

### High-Level Component Overview

```mermaid
graph TB
    subgraph "Core Model Artifacts"
        Weights["Model Weights<br/>220GB<br/>HuggingFace: MiniMaxAI/MiniMax-M2.5"]
        GenConfig["Generation Config<br/>temperature=1.0<br/>top_p=0.95<br/>top_k=40"]
        SysPrompt["System Prompt<br/>'You are a helpful assistant...'"]
    end
    
    subgraph "User Access Layers"
        AgentWeb["agent.minimax.io<br/>Web interface"]
        APIPlat["platform.minimax.io<br/>API endpoint"]
        CodingPlan["Coding Plan<br/>Specialized pricing"]
    end
    
    subgraph "Local Deployment Engines"
        SGLang["SGLang<br/>docs/sglang_deploy_guide.md<br/>Built-in minimax-m2 parser"]
        vLLM["vLLM<br/>docs/vllm_deploy_guide.md<br/>Built-in minimax-m2 parser"]
        Trans["Transformers<br/>docs/transformers_deploy_guide.md<br/>Manual parsing required"]
        KTrans["KTransformers<br/>External guide"]
    end
    
    subgraph "Tool Calling System"
        ToolGuide["docs/tool_calling_guide.md"]
        M2Parser["minimax-m2 parser"]
        ThinkParser["minimax-append-think parser"]
    end
    
    subgraph "Training Foundation"
        Forge["Forge RL Framework<br/>200k+ environments"]
        CISPO["CISPO algorithm<br/>MoE stability"]
    end
    
    Forge --> Weights
    CISPO --> Weights
    Weights --> AgentWeb
    Weights --> APIPlat
    Weights --> SGLang
    Weights --> vLLM
    Weights --> Trans
    Weights --> KTrans
    
    GenConfig --> SGLang
    GenConfig --> vLLM
    GenConfig --> Trans
    
    SGLang --> M2Parser
    vLLM --> M2Parser
    Trans -.->|manual| M2Parser
    
    M2Parser --> ToolGuide
    ThinkParser --> ToolGuide
    
    APIPlat --> CodingPlan
```

**Diagram 2:** Complete system architecture showing model artifacts, deployment engines, and documentation

**Sources:** [README.md:187-220]()

---

### Deployment Configuration Mapping

The following diagram shows how deployment choices map to specific configuration files and parameters:

```mermaid
graph LR
    subgraph "Hardware Configuration"
        GPU4["4 GPU Setup<br/>Tensor Parallelism: 4<br/>Expert Parallelism: 1"]
        GPU8["8 GPU Setup<br/>Tensor Parallelism: 4<br/>Expert Parallelism: 2"]
    end
    
    subgraph "Inference Engine Selection"
        ChoiceSGL["SGLang"]
        ChoiceVLLM["vLLM"]
        ChoiceTrans["Transformers"]
    end
    
    subgraph "Configuration Files"
        SGLGuide["docs/sglang_deploy_guide.md"]
        VLLMGuide["docs/vllm_deploy_guide.md"]
        TransGuide["docs/transformers_deploy_guide.md"]
    end
    
    subgraph "Parser Configuration"
        AutoParser["Automatic Parsing<br/>response_format parameter"]
        ManualParser["Manual Parsing<br/>parse_tool_calls function"]
    end
    
    GPU4 --> ChoiceSGL
    GPU8 --> ChoiceSGL
    GPU4 --> ChoiceVLLM
    GPU8 --> ChoiceVLLM
    GPU4 --> ChoiceTrans
    GPU8 --> ChoiceTrans
    
    ChoiceSGL --> SGLGuide
    ChoiceVLLM --> VLLMGuide
    ChoiceTrans --> TransGuide
    
    SGLGuide --> AutoParser
    VLLMGuide --> AutoParser
    TransGuide --> ManualParser
```

**Diagram 3:** Deployment decision tree mapping hardware to configuration files and parser implementations

**Sources:** [README.md:191-208]()

---

## Access Methods

Users can access MiniMax-M2.5 through three primary methods:

### 1. MiniMax Agent Platform

**URL:** `https://agent.minimax.io/`

The Agent platform provides a web interface for agentic workflows with built-in Office Skills and Expert creation capabilities. The model is fully deployed in MAX mode, which automatically detects file types and loads appropriate skills (Word, PowerPoint, Excel).

Users have created over 10,000 custom Experts that combine Office Skills with domain-specific expertise. See [MiniMax Agent Platform](#4) for details.

### 2. MiniMax API Platform

**URL:** `https://platform.minimax.io/`

Programmatic access via OpenAI-compatible SDK. The API supports:
- Standard text generation endpoint
- Coding Plan with specialized pricing: `https://platform.minimax.io/subscribe/coding-plan`
- Built-in tool calling with automatic parsing
- Caching support

See [API Platform](#5) for integration details.

### 3. Local Deployment

Download model from: `https://huggingface.co/MiniMaxAI/MiniMax-M2.5`

Four inference engines are supported:

| Engine | Built-in Parser | Guide Location | Recommended |
|---|---|---|---|
| SGLang | ✓ | `docs/sglang_deploy_guide.md` | Yes |
| vLLM | ✓ | `docs/vllm_deploy_guide.md` | Yes |
| Transformers | ✗ | `docs/transformers_deploy_guide.md` | No |
| KTransformers | ? | External | No |

SGLang and vLLM are recommended due to built-in `minimax-m2` parser support. See [Local Deployment](#6) for hardware requirements and setup instructions.

**Sources:** [README.md:179-220]()

---

## Training Foundation

### Forge RL Framework

The model is trained using the **Forge RL framework**, an agent-native reinforcement learning system with the following characteristics:

1. **Intermediary Layer Architecture:** Fully decouples the training-inference engine from agent scaffolds, enabling arbitrary agent integration
2. **Generalization Optimization:** Trains the model to generalize across different agent frameworks and tool environments
3. **Tree-Structured Merging:** Achieves ~40x training speedup through sample batching strategies
4. **Asynchronous Scheduling:** Balances system throughput against sample off-policyness

### CISPO Algorithm

The model uses the **CISPO (Constrained Policy Optimization)** algorithm to ensure stability during large-scale training of Mixture-of-Experts (MoE) models. This algorithm addresses the unique challenges of training MoE architectures at scale.

### Process Reward Mechanism

To handle the credit assignment problem in long-context agent rollouts, the training incorporates:
- End-to-end generation quality monitoring
- Task completion time evaluation through agent trajectories
- Intelligence-speed trade-off optimization aligned with user experience

```mermaid
graph TB
    subgraph "Training Inputs"
        Envs["200,000+ Training Environments<br/>10+ languages<br/>Multiple platforms"]
        Experts["Professional Input<br/>Finance, Law, Social Sciences"]
    end
    
    subgraph "Forge RL Framework"
        IntLayer["Intermediary Layer<br/>Agent-engine decoupling"]
        TreeMerge["Tree-Structured Merging<br/>40x speedup"]
        AsyncSched["Asynchronous Scheduling<br/>Throughput optimization"]
    end
    
    subgraph "RL Algorithm"
        CISPO_Alg["CISPO Algorithm<br/>MoE stability"]
        ProcReward["Process Reward<br/>Quality monitoring<br/>Time evaluation"]
    end
    
    subgraph "Output"
        M25Model["MiniMax-M2.5<br/>220GB weights<br/>Generation config"]
    end
    
    Envs --> IntLayer
    Experts --> IntLayer
    IntLayer --> TreeMerge
    TreeMerge --> AsyncSched
    AsyncSched --> CISPO_Alg
    CISPO_Alg --> ProcReward
    ProcReward --> M25Model
```

**Diagram 4:** Training pipeline showing Forge RL framework components and algorithm flow

**Sources:** [README.md:143-161]()

---

## Performance and Efficiency

### Task Completion Efficiency

The model demonstrates significant improvements in task completion efficiency compared to previous generations:

- **Token Efficiency:** 3.52M tokens per SWE-Bench Verified task (vs. M2.1: 3.72M)
- **Time Efficiency:** 22.8 minutes average per task (vs. M2.1: 31.3 minutes)
- **Speed Improvement:** 37% faster than M2.1
- **Cost Efficiency:** 10% of Claude Opus 4.6 cost per task

### Generalization Performance

The model shows improved generalization across different agent harnesses:
- Maintains high performance on unfamiliar scaffolding environments
- Reduces number of rounds required to solve agentic tasks by ~20%
- Demonstrates stable performance across multiple harness implementations (Droid, OpenCode, Claude Code)

**Sources:** [README.md:123-142]()

---

## Repository Structure

The repository is organized with bilingual documentation for international users:

```
MiniMax-M2.5/
├── README.md                              # Primary documentation
├── LICENSE                                # Modified MIT License
├── docs/
│   ├── sglang_deploy_guide.md            # SGLang English guide
│   ├── sglang_deploy_guide_cn.md         # SGLang Chinese guide
│   ├── vllm_deploy_guide.md              # vLLM English guide
│   ├── vllm_deploy_guide_cn.md           # vLLM Chinese guide
│   ├── transformers_deploy_guide.md      # Transformers English guide
│   ├── transformers_deploy_guide_cn.md   # Transformers Chinese guide
│   ├── tool_calling_guide.md             # Tool calling English guide
│   └── tool_calling_guide_cn.md          # Tool calling Chinese guide
└── figures/
    ├── bench_*.png                        # Benchmark visualization
    ├── rl_*.png                           # RL training visualization
    └── MiniMaxLogo-*.png                  # Brand assets
```

All major deployment guides exist in both English (`*.md`) and Chinese (`*_cn.md`) versions. See [Support and Contact](#11) for assistance channels.

**Sources:** [README.md:1-250]()

---

## Recommended Configuration

### Generation Parameters

```
temperature = 1.0
top_p = 0.95
top_k = 40
```

### System Prompt

```
You are a helpful assistant. Your name is MiniMax-M2.5 and is built by MiniMax.
```

These parameters are recommended for optimal performance across all deployment methods.

**Sources:** [README.md:210-215]()

---

## Next Steps

- To get started with the model, see [Getting Started](#2)
- For capability benchmarks and detailed performance analysis, see [Performance and Benchmarks](#9)
- For tool calling implementation, see [Tool Calling](#7)
- For local deployment instructions, see [Local Deployment](#6)
- For licensing information, see [License and Terms](#10)

---

