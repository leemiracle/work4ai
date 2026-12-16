# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document guides users through the initial setup and access to MiniMax-M2.5 based on their specific needs. It covers three primary access methods: cloud API integration, web-based Agent platform, and local deployment. For detailed information about model capabilities, see [Model Capabilities](#3). For in-depth local deployment configuration, see [Local Deployment](#6). For tool calling implementation, see [Tool Calling](#7).

## Access Method Decision Tree

The first decision when using MiniMax-M2.5 is choosing your access method. This depends on your use case, infrastructure, and requirements for control versus convenience.

```mermaid
flowchart TD
    Start["User needs MiniMax-M2.5"]
    
    Start --> UseCase{"Primary use case?"}
    
    UseCase -->|"Interactive agentic workflows<br/>Office automation<br/>No coding required"| AgentPlatform["MiniMax Agent Platform<br/>agent.minimax.io"]
    
    UseCase -->|"API integration<br/>Production applications<br/>No infrastructure management"| CloudAPI{"Specialized coding?"}
    
    UseCase -->|"Self-hosting required<br/>Custom infrastructure<br/>Data privacy needs"| LocalDeploy{"Have GPU resources?"}
    
    CloudAPI -->|"General purpose"| GeneralAPI["API Platform<br/>platform.minimax.io<br/>$0.3-2.4/M tokens"]
    CloudAPI -->|"Coding-focused"| CodingAPI["Coding Plan<br/>platform.minimax.io/subscribe/coding-plan"]
    
    LocalDeploy -->|"4x or 8x GPUs available"| EngineChoice{"Choose engine"}
    LocalDeploy -->|"Need hardware guidance"| HWGuide["See Hardware Requirements<br/>Section 6.5"]
    
    EngineChoice -->|"Recommended<br/>Auto parser support"| SGLang["SGLang deployment<br/>docs/sglang_deploy_guide.md"]
    EngineChoice -->|"Recommended<br/>Auto parser support"| vLLM["vLLM deployment<br/>docs/vllm_deploy_guide.md"]
    EngineChoice -->|"Direct control"| Transformers["Transformers deployment<br/>docs/transformers_deploy_guide.md"]
    EngineChoice -->|"Alternative"| KTrans["KTransformers deployment<br/>External guide"]
    
    AgentPlatform --> AgentFeatures["Office Skills<br/>Custom Experts<br/>MAX Mode"]
    
    GeneralAPI --> Setup["OpenAI SDK compatible<br/>See API Platform section"]
    CodingAPI --> Setup
    
    SGLang --> LocalSetup["See Local Deployment<br/>Section 6.2"]
    vLLM --> LocalSetup
    Transformers --> LocalSetup
    KTrans --> LocalSetup
    
    HWGuide --> EngineChoice
```

**Decision Tree: Choosing Your Access Method**

Sources: [README.md:181-208]()

## Cloud API Quick Start

### MiniMax API Platform

The MiniMax API Platform provides cloud-hosted access to both M2.5 (50 TPS) and M2.5-Lightning (100 TPS) without infrastructure management.

**Access URL**: `https://platform.minimax.io/`

**Pricing**:
- **M2.5-Lightning**: $0.3/M input tokens, $2.4/M output tokens (100 TPS)
- **M2.5**: Half the cost of M2.5-Lightning (50 TPS)
- Both variants support caching

**OpenAI SDK Compatibility**: The API is compatible with OpenAI SDK, enabling drop-in replacement for existing applications.

**Quick Start Steps**:
1. Register at `https://platform.minimax.io/`
2. Obtain API key from platform dashboard
3. Configure SDK with MiniMax endpoint
4. Use OpenAI-compatible API calls

For detailed API usage, pricing structures, and recommended inference parameters, see [API Platform](#5).

### MiniMax Coding Plan

For coding-focused use cases, a specialized Coding Plan is available at `https://platform.minimax.io/subscribe/coding-plan`.

This plan is optimized for:
- SWE-Bench tasks
- Multi-repository code generation
- Full-stack development workflows
- Extended context coding sessions

For coding performance benchmarks, see [Coding Benchmarks](#9.1).

Sources: [README.md:181-185](), [README.md:129-133]()

## MiniMax Agent Platform Quick Start

### Agent Platform Overview

The MiniMax Agent Platform provides a web-based interface for agentic workflows with M2.5 fully deployed.

**Access URL**: `https://agent.minimax.io/`

```mermaid
graph TB
    subgraph "Agent Platform Core Systems"
        AgentURL["agent.minimax.io<br/>Web Interface"]
        
        subgraph "MAX Mode System"
            MAXMode["MAX Mode<br/>Auto file type detection"]
            FileDetection["File type detection logic"]
        end
        
        subgraph "Office Skills"
            WordSkill["Word Skills<br/>Formatting & templates"]
            PPTSkill["PowerPoint Skills<br/>Design & editing"]
            ExcelSkill["Excel Skills<br/>Calculations & analysis"]
        end
        
        subgraph "Expert System"
            ExpertDB["10,000+ Custom Experts<br/>User-created combinations"]
            ResearchExpert["Research Expert<br/>Framework + Word"]
            FinanceExpert["Financial Expert<br/>Models + Excel"]
        end
        
        M25Model["MiniMax-M2.5<br/>Fully deployed backend"]
    end
    
    AgentURL --> MAXMode
    MAXMode --> FileDetection
    
    FileDetection -->|".docx detected"| WordSkill
    FileDetection -->|".pptx detected"| PPTSkill
    FileDetection -->|".xlsx detected"| ExcelSkill
    
    AgentURL --> ExpertDB
    ExpertDB --> ResearchExpert
    ExpertDB --> FinanceExpert
    
    WordSkill --> M25Model
    PPTSkill --> M25Model
    ExcelSkill --> M25Model
    ResearchExpert --> M25Model
    FinanceExpert --> M25Model
```

**Agent Platform Architecture: Core Systems and Components**

### Key Features

**MAX Mode**: Automatically detects file types (`.docx`, `.pptx`, `.xlsx`) and loads corresponding Office Skills to improve task output quality.

**Office Skills**: Standardized capabilities for:
- Word formatting and template generation
- PowerPoint design and editing
- Excel calculations and financial modeling

**Custom Experts**: Users can combine Office Skills with domain-specific expertise to create reusable Experts. As of the latest data, over 10,000 Experts have been created by users.

**Autonomous Task Completion**: M2.5 handles multi-turn workflows autonomously, including data fetching, logic organization, and properly formatted output generation.

For detailed Agent platform documentation, see [MiniMax Agent Platform](#4).

Sources: [README.md:165-176](), [README.md:181]()

## Local Deployment Quick Start

### Prerequisites

Local deployment requires GPU infrastructure. The model supports deployment on either 4-GPU or 8-GPU configurations.

**Model Repository**: `https://huggingface.co/MiniMaxAI/MiniMax-M2.5`

**Model Size**: 220GB (requires significant storage and VRAM)

**Minimum GPU Requirements**:
- 4x GPUs with sufficient VRAM for tensor/expert parallelism
- 8x GPUs for optimal performance
- CUDA-compatible GPUs

For detailed hardware requirements, KV cache capacity calculations, and memory allocation strategies, see [Hardware Requirements and Configuration](#6.5).

### Deployment Engine Selection

```mermaid
graph LR
    subgraph "Deployment Engine Options"
        HFRepo["huggingface.co/MiniMaxAI/MiniMax-M2.5<br/>Model weights + config"]
        
        subgraph "Recommended Engines"
            SGLang["SGLang<br/>docs/sglang_deploy_guide.md"]
            vLLM["vLLM<br/>docs/vllm_deploy_guide.md"]
        end
        
        subgraph "Alternative Engines"
            Transformers["Transformers<br/>docs/transformers_deploy_guide.md"]
            KTrans["KTransformers<br/>External guide"]
        end
        
        subgraph "Parser Support"
            AutoParser["Built-in parser<br/>minimax-m2, minimax-append-think"]
            ManualParser["Manual parsing<br/>parse_tool_calls function"]
        end
    end
    
    HFRepo --> SGLang
    HFRepo --> vLLM
    HFRepo --> Transformers
    HFRepo --> KTrans
    
    SGLang --> AutoParser
    vLLM --> AutoParser
    Transformers --> ManualParser
    KTrans -.-> ManualParser
    
    AutoParser --> ToolCalling["Tool calling workflows<br/>docs/tool_calling_guide.md"]
    ManualParser --> ToolCalling
```

**Deployment Engine Architecture: Parser Support Matrix**

### Engine Comparison

| Engine | Parser Support | Recommended Use Case | Guide Section |
|--------|---------------|---------------------|---------------|
| **SGLang** | Built-in `minimax-m2`, `minimax-append-think` | High performance with automatic tool parsing | [SGLang Deployment](#6.2) |
| **vLLM** | Built-in `minimax-m2`, `minimax-append-think` | High throughput with automatic tool parsing | [vLLM Deployment](#6.3) |
| **Transformers** | Manual parsing required | Direct control, custom inference pipelines | [Transformers Deployment](#6.4) |
| **KTransformers** | Manual parsing required | Alternative deployment option | External guide |

**Recommendation**: Use SGLang or vLLM for automatic parser support, which simplifies tool calling implementation.

For detailed engine comparison and selection guidance, see [Choosing a Deployment Method](#6.1).

### SGLang Quick Start

SGLang provides high-performance inference with built-in parser support.

**Installation**:
```bash
# Install SGLang with required dependencies
pip install "sglang[all]"
```

**Basic Launch Command** (4-GPU configuration):
```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2.5 \
    --tp 4 \
    --ep 1 \
    --trust-remote-code \
    --chat-template minimax-m2
```

**Parser Configuration**: Set `--chat-template minimax-m2` to enable automatic tool call parsing. For reasoning mode, use `--chat-template minimax-append-think`.

For complete SGLang deployment instructions, tensor/expert parallelism configuration, and troubleshooting, see [SGLang Deployment](#6.2).

Sources: [README.md:193-195]()

### vLLM Quick Start

vLLM provides high-throughput inference with built-in parser support.

**Installation**:
```bash
# Install vLLM with required dependencies
pip install vllm
```

**Basic Launch Command** (4-GPU configuration):
```bash
python -m vllm.entrypoints.openai.api_server \
    --model MiniMaxAI/MiniMax-M2.5 \
    --tensor-parallel-size 4 \
    --trust-remote-code \
    --enable-chunked-prefill \
    --chat-template minimax-m2
```

**Parser Configuration**: Set `--chat-template minimax-m2` to enable automatic tool call parsing. CUDA graphs are recommended to be disabled for this model.

For complete vLLM deployment instructions, CUDA graph settings, and parallelism configuration, see [vLLM Deployment](#6.3).

Sources: [README.md:197-199]()

### Transformers Quick Start

Transformers provides direct control over model loading and inference with manual parsing requirements.

**Installation**:
```bash
pip install transformers torch
```

**Basic Model Loading**:
```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained(
    "MiniMaxAI/MiniMax-M2.5",
    device_map="auto",
    trust_remote_code=True
)

tokenizer = AutoTokenizer.from_pretrained(
    "MiniMaxAI/MiniMax-M2.5",
    trust_remote_code=True
)
```

**Tool Call Parsing**: Unlike SGLang and vLLM, Transformers requires manual parsing using the `parse_tool_calls` function provided in the generation configuration.

For complete Transformers deployment instructions, generation config usage, and manual parsing implementation, see [Transformers Deployment](#6.4) and [Manual Tool Call Parsing](#7.3).

Sources: [README.md:201-203]()

## Common Configuration

### Recommended Inference Parameters

Regardless of access method, the following parameters are recommended for optimal performance:

| Parameter | Recommended Value | Purpose |
|-----------|------------------|---------|
| `temperature` | `1.0` | Balances creativity and determinism |
| `top_p` | `0.95` | Nucleus sampling threshold |
| `top_k` | `40` | Top-k sampling limit |

### Default System Prompt

```
You are a helpful assistant. Your name is MiniMax-M2.5 and is built by MiniMax.
```

This system prompt is used across all deployment methods unless explicitly overridden for specific use cases.

Sources: [README.md:210-215]()

## Tool Calling Setup

MiniMax-M2.5 supports tool calling across all deployment methods with different implementation approaches.

```mermaid
graph TB
    subgraph "Tool Calling Implementation Paths"
        ToolDef["Tool JSON Schema<br/>name, description, parameters"]
        
        subgraph "Cloud Deployment"
            CloudAPI["API Platform<br/>platform.minimax.io"]
            CloudSDK["OpenAI SDK"]
        end
        
        subgraph "Local with Auto Parser"
            SGLangServer["SGLang Server<br/>--chat-template minimax-m2"]
            vLLMServer["vLLM Server<br/>--chat-template minimax-m2"]
        end
        
        subgraph "Local with Manual Parser"
            TransServer["Transformers Server"]
            ParseFunc["parse_tool_calls function<br/>generation_config"]
        end
        
        subgraph "Model Output"
            ToolCallTag["<minimax:tool_call> tags<br/>XML format"]
        end
    end
    
    ToolDef --> CloudAPI
    ToolDef --> SGLangServer
    ToolDef --> vLLMServer
    ToolDef --> TransServer
    
    CloudAPI --> CloudSDK
    CloudSDK --> AutoParse["Automatic parsing<br/>tool_calls field"]
    
    SGLangServer --> AutoParse
    vLLMServer --> AutoParse
    
    TransServer --> ToolCallTag
    ToolCallTag --> ParseFunc
    ParseFunc --> ManualParse["Manual extraction<br/>convert_param_value"]
    
    AutoParse --> Execute["Function execution<br/>execute_function_call"]
    ManualParse --> Execute
```

**Tool Calling Implementation: Automatic vs Manual Parsing Paths**

### Automatic Parsing (Recommended)

**Available with**:
- Cloud API Platform
- SGLang local deployment
- vLLM local deployment

**Setup**: Configure parser during server launch:
- SGLang: `--chat-template minimax-m2`
- vLLM: `--chat-template minimax-m2`

**Advantage**: Automatic extraction of tool calls into structured `tool_calls` field, compatible with OpenAI SDK patterns.

### Manual Parsing

**Required with**:
- Transformers local deployment
- KTransformers local deployment

**Implementation**: Use `parse_tool_calls` function from model's generation configuration to extract tool calls from `<minimax:tool_call>` XML tags.

For comprehensive tool calling documentation, including tool definition format, parsing implementation, and execution patterns, see [Tool Calling](#7).

Sources: [README.md:217-219]()

## Next Steps

Based on your chosen access method:

### If Using Cloud API
1. Review detailed API documentation at [API Platform](#5)
2. Learn about tool calling patterns at [Tool Calling](#7)
3. Explore coding benchmarks at [Coding Benchmarks](#9.1)
4. Check pricing and efficiency at [Efficiency and Cost Analysis](#9.4)

### If Using Agent Platform
1. Understand Office Skills and Experts at [MiniMax Agent Platform](#4)
2. Review autonomous task capabilities at [Model Capabilities](#3)
3. Explore office work benchmarks at [Agent and Office Work Benchmarks](#9.3)

### If Deploying Locally
1. Select deployment engine at [Choosing a Deployment Method](#6.1)
2. Review hardware requirements at [Hardware Requirements and Configuration](#6.5)
3. Follow engine-specific guide:
   - [SGLang Deployment](#6.2)
   - [vLLM Deployment](#6.3)
   - [Transformers Deployment](#6.4)
4. Implement tool calling at [Tool Calling](#7)
5. Reference troubleshooting at [Deployment Troubleshooting](#6.6)

### General Resources
- Model capabilities overview: [Model Capabilities](#3)
- Performance benchmarks: [Performance and Benchmarks](#9)
- Training architecture: [Training Architecture](#8)
- License information: [License and Terms](#10)
- Support channels: [Support and Contact](#11)

## Deployment Comparison Matrix

| Aspect | Cloud API | Agent Platform | Local Deployment |
|--------|-----------|----------------|------------------|
| **Infrastructure** | None required | None required | 4x or 8x GPUs required |
| **Cost Model** | Per-token pricing | Included in platform | Hardware + electricity |
| **Latency** | Network dependent | Network dependent | Local network only |
| **Customization** | API parameters | Pre-built workflows | Full control |
| **Tool Parsing** | Automatic | Built-in | Automatic (SGLang/vLLM) or Manual (Transformers) |
| **Best For** | Production APIs | Business users, automation | Data privacy, custom infrastructure |
| **Setup Time** | Minutes | Immediate | Hours (deployment + configuration) |

Sources: [README.md:179-208]()

---

# Page: Model Capabilities

# Model Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/bench_12.png](figures/bench_12.png)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of MiniMax-M2.5's capabilities across coding, search and tool use, office work, and general agentic behaviors. It covers benchmark performance, specialized skills, and the model's reasoning characteristics that enable complex task completion.

For deployment options to access these capabilities, see [Getting Started](#2). For benchmark methodologies and detailed performance comparisons, see [Performance and Benchmarks](#9). For the Agent platform's interface to these capabilities, see [MiniMax Agent Platform](#4). For programmatic access patterns, see [API Platform](#5).

---

## Coding Performance

### Overview

MiniMax-M2.5 achieves state-of-the-art coding performance with **80.2% on SWE-Bench Verified** and **51.3% on Multi-SWE-Bench**. The model was trained on over 10 programming languages across more than 200,000 real-world environments, enabling reliable performance across the entire software development lifecycle.

**Sources:** [README.md:59-80]()

### Supported Languages and Environments

M2.5 supports multilingual development across:

| Language Category | Languages Supported |
|------------------|---------------------|
| Systems Programming | C, C++, Rust, Go |
| Object-Oriented | Java, Kotlin, Dart |
| Scripting | Python, JavaScript, TypeScript, PHP, Ruby, Lua |

The model handles full-stack projects spanning multiple platforms:

- **Web**: Server-side APIs, business logic, databases, frontend
- **Mobile**: Android, iOS native applications
- **Desktop**: Windows applications
- **Full-stack**: End-to-end system integration

**Sources:** [README.md:79-80]()

### Development Lifecycle Capabilities

```mermaid
graph LR
    subgraph "0-to-1: System Design"
        SpecWriting["Spec Writing<br/>Architecture planning"]
        EnvSetup["Environment Setup<br/>Toolchain configuration"]
    end
    
    subgraph "1-to-10: Initial Development"
        SystemDev["System Development<br/>Core implementation"]
        APIDesign["API Design<br/>Interface definition"]
        DatabaseDesign["Database Schema<br/>Data modeling"]
    end
    
    subgraph "10-to-90: Feature Iteration"
        FeatureImpl["Feature Implementation<br/>Incremental development"]
        BusinessLogic["Business Logic<br/>Domain functionality"]
    end
    
    subgraph "90-to-100: Quality Assurance"
        CodeReview["Code Review<br/>Quality assessment"]
        SystemTesting["System Testing<br/>Integration validation"]
    end
    
    SpecWriting --> EnvSetup
    EnvSetup --> SystemDev
    SystemDev --> APIDesign
    APIDesign --> DatabaseDesign
    DatabaseDesign --> FeatureImpl
    FeatureImpl --> BusinessLogic
    BusinessLogic --> CodeReview
    CodeReview --> SystemTesting
```

The model exhibits a **spec-writing tendency** where it actively decomposes and plans features, structure, and UI design from the perspective of an experienced software architect before writing any code.

**Sources:** [README.md:77-80]()

### Benchmark Performance

#### SWE-Bench Family

| Benchmark | M2.5 Score | Notes |
|-----------|-----------|-------|
| SWE-Bench Verified | 80.2% | SOTA performance |
| Multi-SWE-Bench | 51.3% | Multilingual evaluation |
| SWE-Bench Pro | [See page 9] | Extended complexity |

The model demonstrates strong generalization across different evaluation harnesses:
- **Droid harness**: 79.7% (M2.5) vs 78.9% (Claude Opus 4.6)
- **OpenCode harness**: 76.1% (M2.5) vs 75.9% (Claude Opus 4.6)

**Sources:** [README.md:65-94]()

#### VIBE-Pro Benchmark

VIBE-Pro is an internal benchmark that evaluates full-stack development capabilities with significantly increased task complexity. M2.5 performs on par with Claude Opus 4.5, validating its ability to handle complex, multi-component systems.

The benchmark uses `Claude Code` as the scaffolding to automatically verify interaction logic and visual effects. Scores are computed through a unified pipeline including requirements set, containerized deployment, and dynamic interaction environment.

**Sources:** [README.md:81-89](), [README.md:242]()

#### Terminal Bench 2

Terminal Bench 2 evaluates command-line interface interaction and system administration tasks. Evaluation uses `Claude Code 2.0.64` as scaffolding with standardized sandbox specifications (8-core CPU, 16 GB memory, 7,200 second timeout).

**Sources:** [README.md:241]()

---

## Search and Tool Use Capabilities

### Search Performance Architecture

```mermaid
graph TB
    subgraph "Search Task Types"
        SimpleSearch["Simple Search<br/>Single query resolution"]
        ComplexSearch["Complex Search<br/>Multi-step information retrieval"]
        DeepExploration["Deep Exploration<br/>Information-dense webpage analysis"]
    end
    
    subgraph "Benchmark Evaluations"
        BrowseComp["BrowseComp<br/>76.3% with context management"]
        WideSearch["Wide Search<br/>WebExplorer framework"]
        RISE["RISE<br/>Real-world professional tasks"]
    end
    
    subgraph "Model Capabilities"
        ContextMgmt["Context Management<br/>30% threshold discard policy"]
        TokenEfficiency["Token Efficiency<br/>~20% fewer rounds vs M2.1"]
        PrecisionSearch["Precision Search<br/>Optimal round selection"]
    end
    
    SimpleSearch --> BrowseComp
    ComplexSearch --> WideSearch
    DeepExploration --> RISE
    
    BrowseComp --> ContextMgmt
    WideSearch --> TokenEfficiency
    RISE --> PrecisionSearch
```

**Sources:** [README.md:95-110]()

### BrowseComp Performance

M2.5 achieves **76.3% on BrowseComp** with context management. The evaluation uses the `WebExplorer` agent framework with a policy that discards all history when token usage exceeds 30% of maximum context.

**Sources:** [README.md:59](), [README.md:243]()

### RISE: Realistic Interactive Search Evaluation

RISE is an internal benchmark measuring search capabilities on real-world professional tasks performed by human experts. The benchmark evaluates:

- Multi-step information retrieval
- Complex web interaction reasoning
- Deep exploration across information-dense webpages

The evaluation framework uses `Playwright`-based browser tool suite on top of the `WebExplorer` agent framework.

**Sources:** [README.md:107-108](), [README.md:245]()

### Efficiency Improvements in Agentic Search

M2.5 demonstrates better decision-making compared to predecessors:

| Metric | Improvement |
|--------|-------------|
| Search Rounds | ~20% fewer rounds vs M2.1 |
| Token Efficiency | Better results with less token usage |
| Context Management | Optimal discard strategies |

The model has learned to solve problems with more precise search rounds, indicating progression toward more efficient reasoning paths.

**Sources:** [README.md:109-110]()

### Wide Search Benchmark

Wide Search evaluates the model's ability to handle broad information retrieval tasks. Uses the same `WebExplorer` agent framework for consistent evaluation.

**Sources:** [README.md:244]()

---

## Office Work Capabilities

### Office Skills System

```mermaid
graph TB
    subgraph "Office Skills Layer"
        WordSkills["Word Skills<br/>Formatting & template generation"]
        PPTSkills["PowerPoint Skills<br/>Design & editing automation"]
        ExcelSkills["Excel Skills<br/>Calculations & modeling"]
    end
    
    subgraph "Domain Integration"
        FinanceExpert["Finance Expert<br/>Modeling standards + Excel"]
        ResearchExpert["Research Expert<br/>Framework SOP + Word"]
        CustomExperts["10,000+ Custom Experts<br/>User-created combinations"]
    end
    
    subgraph "Evaluation Framework"
        GDPvalMM["GDPval-MM<br/>Deliverable quality assessment"]
        TrajectoryEval["Trajectory Professionalism<br/>Pairwise comparison"]
        TokenCost["Token Cost Monitoring<br/>Productivity estimation"]
    end
    
    subgraph "Benchmark Results"
        WinRate["59.0% Average Win Rate<br/>vs mainstream models"]
        MEWC["MEWC Score<br/>Excel competition problems"]
        FinanceModeling["Finance Modeling<br/>Expert-designed rubrics"]
    end
    
    WordSkills --> ResearchExpert
    ExcelSkills --> FinanceExpert
    
    ResearchExpert --> GDPvalMM
    FinanceExpert --> GDPvalMM
    CustomExperts --> GDPvalMM
    
    GDPvalMM --> TrajectoryEval
    TrajectoryEval --> TokenCost
    TokenCost --> WinRate
    
    ExcelSkills --> MEWC
    ExcelSkills --> FinanceModeling
```

**Sources:** [README.md:112-122](), [README.md:169-176]()

### GDPval-MM Evaluation Framework

GDPval-MM is an internal cowork agent evaluation framework that assesses office work capabilities through multiple dimensions:

**Evaluation Components:**

1. **Deliverable Quality**: Assessment of final output correctness and completeness
2. **Trajectory Professionalism**: Evaluation of the agent's work process and decision-making
3. **Token Cost Monitoring**: Real-world productivity estimation across entire workflows

The framework uses pairwise comparison with LLM-as-a-judge to perform win/tie/loss judgments on complete trajectories. Average token cost per task is calculated based on vendor official API pricing (without caching).

**Performance:** M2.5 achieved **59.0% average win rate** in comparisons against other mainstream models.

**Sources:** [README.md:113](), [README.md:246]()

### Excel Capabilities

#### MEWC Benchmark

The Microsoft Excel World Championship (MEWC) benchmark comprises 179 problems from main and regional divisions of Excel esports competitions from 2021-2026. It evaluates:

- Understanding of competition Excel spreadsheets
- Excel tool usage for problem completion
- Calculation accuracy (cell-by-cell comparison)

**Sources:** [README.md:247]()

#### Finance Modeling Benchmark

The Finance Modeling benchmark contains financial modeling problems constructed by industry experts, involving:

- End-to-end research and analysis tasks
- Excel tool integration
- Expert-designed scoring rubrics
- Validation over 3 runs

**Sources:** [README.md:248]()

### Industry Collaboration

M2.5's office work training involved thorough collaboration with senior professionals in:

- **Finance**: Modeling standards, risk control logic
- **Law**: Document preparation, compliance
- **Social Sciences**: Research frameworks, analytical logic

These professionals:
- Designed requirements
- Provided feedback
- Participated in standard definition
- Directly contributed to data construction

This process brought tacit industry knowledge into the model's training pipeline.

**Sources:** [README.md:113]()

---

## Agentic Behaviors

### Task Decomposition and Planning

```mermaid
graph LR
    subgraph "Task Analysis Phase"
        TaskInput["Task Input<br/>User requirements"]
        Decomposition["Optimal Decomposition<br/>RL-incentivized planning"]
        SubtaskPlan["Subtask Planning<br/>Execution sequence"]
    end
    
    subgraph "Execution Phase"
        ToolSelection["Tool Selection<br/>Appropriate API choice"]
        ParallelCalling["Parallel Tool Calling<br/>Concurrent operations"]
        ContextMgmt["Context Management<br/>History optimization"]
    end
    
    subgraph "Efficiency Outcomes"
        TokenEfficiency["Token Efficiency<br/>3.52M avg vs 3.72M M2.1"]
        TimeEfficiency["Time Efficiency<br/>22.8 min vs 31.3 min"]
        CostEfficiency["Cost Efficiency<br/>10% of Claude Opus 4.6"]
    end
    
    TaskInput --> Decomposition
    Decomposition --> SubtaskPlan
    SubtaskPlan --> ToolSelection
    ToolSelection --> ParallelCalling
    ParallelCalling --> ContextMgmt
    
    Decomposition --> TokenEfficiency
    ParallelCalling --> TimeEfficiency
    TokenEfficiency --> CostEfficiency
    TimeEfficiency --> CostEfficiency
```

**Sources:** [README.md:123-128]()

### Efficient Reasoning

M2.5's reinforcement learning setup incentivizes efficient reasoning and optimal task decomposition. This results in practical performance improvements:

**SWE-Bench Verified Efficiency Metrics:**

| Metric | M2.5 | M2.1 | Improvement |
|--------|------|------|-------------|
| Avg Tokens/Task | 3.52M | 3.72M | More efficient |
| Avg Runtime | 22.8 min | 31.3 min | 37% faster |
| Runtime vs Opus 4.6 | 22.8 min | - | On par (22.9 min) |
| Cost vs Opus 4.6 | 10% | - | 10x cheaper |

**Sources:** [README.md:127-128]()

### Parallel Tool Calling

The model supports parallel tool calling, enabling concurrent operations that significantly reduce end-to-end task completion time. This capability emerged during training and contributes to the 37% speed improvement over M2.1.

**Sources:** [README.md:127]()

### Autonomous Task Completion

In production deployment at MiniMax:

- **30% of overall company tasks** autonomously completed by M2.5
- Functions covered: R&D, product, sales, HR, finance
- **80% of newly committed code** generated by M2.5 in coding scenarios

Over 10,000 custom Experts have been created by users on the MiniMax Agent platform, demonstrating the model's extensibility and real-world effectiveness.

**Sources:** [README.md:177-178](), [README.md:175]()

---

## General Reasoning and Performance

### Reasoning Benchmarks

M2.5's general reasoning capabilities are evaluated across multiple dimensions:

| Benchmark | M2.5 Score | Domain |
|-----------|-----------|--------|
| AIME25 | 86.3 | Mathematical reasoning |
| GPQA-D | 85.2 | Graduate-level science |
| HLE w/o tools | 19.4 | Higher-level reasoning |
| SciCode | 44.4 | Scientific code generation |
| IFBench | 70.0 | Instruction following |
| AA-LCR | 69.5 | Logic and common reasoning |

These scores are obtained through internal testing based on public evaluation sets covered by the Artificial Analysis Intelligence Index leaderboard.

**Sources:** [README.md:230-249]()

### Reasoning Characteristics

The model exhibits several reasoning patterns that differentiate it from previous generations:

**Architecture-Level Thinking:**
- Decomposes projects from software architect perspective
- Plans features, structure, and UI design before implementation
- Emerged organically during training (spec-writing tendency)

**Efficient Decision-Making:**
- Optimal path selection for problem resolution
- Reduced iteration rounds while maintaining accuracy
- Better token efficiency across all task types

**Generalization:**
- Stable performance across unfamiliar scaffolding environments
- Strong out-of-distribution harness performance
- Consistent behavior across different deployment contexts

**Sources:** [README.md:77-78](), [README.md:109-110]()

### Model Variants

Two model variants provide different speed-intelligence trade-offs:

| Variant | Throughput | Capabilities | Use Case |
|---------|-----------|--------------|----------|
| M2.5 | 50 TPS | Full capabilities | Cost-sensitive workloads |
| M2.5-Lightning | 100 TPS | Identical capabilities | Time-sensitive workloads |

Both variants support caching and deliver identical capability performance. The Lightning variant provides 2x throughput compared to other frontier models.

**Sources:** [README.md:131-133]()

### Training Foundation

M2.5's capabilities emerge from training in 200,000+ real-world environments spanning:

- Multiple programming languages and frameworks
- Professional workflows (finance, law, research)
- Search and information retrieval tasks
- Office automation scenarios
- Complex multi-turn agentic workflows

The Forge RL framework's agent-native design enables optimization for generalization across different scaffolds and tools. See [Training Architecture](#8) for detailed information on the training methodology.

**Sources:** [README.md:79](), [README.md:145-162]()

---

## Summary: Capability Integration

M2.5 integrates multiple specialized capabilities into a unified model that handles complex, multi-step workflows. The combination of:

1. **Strong coding fundamentals** (80.2% SWE-Bench Verified)
2. **Effective search and tool use** (76.3% BrowseComp)
3. **Professional office work** (59.0% win rate on GDPval-MM)
4. **Efficient agentic reasoning** (37% faster, 10% cost)

...enables deployment as a comprehensive agent capable of autonomous task completion across diverse professional domains.

For information on accessing these capabilities through cloud APIs, see [API Platform](#5). For deploying locally with full capability access, see [Local Deployment](#6). For tool calling integration patterns, see [Tool Calling](#7).

**Sources:** [README.md:57-178]()

---

# Page: MiniMax Agent Platform

# MiniMax Agent Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the MiniMax Agent Platform (agent.minimax.io), a web-based agentic interface where M2.5 delivers autonomous task completion capabilities. The platform provides Office Skills (Word, PowerPoint, Excel), a user-created Expert system, and MAX mode for automatic file type detection. For programmatic API access, see [API Platform](#5). For local deployment options, see [Local Deployment](#6).

Sources: [README.md:1-250]()

---

## Platform Overview

The MiniMax Agent Platform is a production deployment of the M2.5 model designed for agentic workflows. It is accessible at https://agent.minimax.io/ and serves as the primary interface for users who need autonomous task completion rather than direct API integration.

**Key Characteristics:**
- **Fully Deployed M2.5**: The M2.5 model has been completely integrated into the platform, providing the full range of model capabilities including tool calling, reasoning, and multi-turn task execution.
- **Standardized Office Skills**: Core information-processing capabilities for Word, PowerPoint, and Excel are deeply integrated as reusable skills.
- **Expert System**: Over 10,000 user-created Experts that combine Office Skills with domain-specific expertise.
- **Autonomous Operation**: The platform handles multi-turn workflows without manual intervention, with quality validation through the GDPval-MM framework.

Sources: [README.md:165-177](), [README.md:181]()

```mermaid
graph TB
    Users["Users"]
    AgentPlatform["agent.minimax.io<br/>MiniMax Agent Platform"]
    M25Model["MiniMax-M2.5 Model<br/>Fully Deployed"]
    
    subgraph "Core Capabilities"
        MAXMode["MAX Mode<br/>File Type Detection"]
        OfficeSkills["Office Skills<br/>Word/PPT/Excel"]
        ExpertSystem["Expert System<br/>10,000+ Custom Experts"]
    end
    
    subgraph "Execution Layer"
        ToolCalling["Tool Calling System<br/>minimax-m2 parser"]
        Reasoning["Reasoning System<br/>minimax-append-think"]
        Autonomous["Autonomous Execution<br/>Multi-turn Workflows"]
    end
    
    QualityValidation["GDPval-MM Framework<br/>Quality Validation"]
    
    Users --> AgentPlatform
    AgentPlatform --> MAXMode
    AgentPlatform --> OfficeSkills
    AgentPlatform --> ExpertSystem
    
    MAXMode --> M25Model
    OfficeSkills --> M25Model
    ExpertSystem --> M25Model
    
    M25Model --> ToolCalling
    M25Model --> Reasoning
    
    ToolCalling --> Autonomous
    Reasoning --> Autonomous
    
    Autonomous --> QualityValidation
```

**Diagram: MiniMax Agent Platform Architecture Overview**

Sources: [README.md:165-177]()

---

## MAX Mode

MAX Mode is the platform's intelligent file type detection system that automatically loads the appropriate Office Skills based on the file extension of uploaded documents.

**Detection Mechanism:**
- Detects `.docx` files → loads Word Skills
- Detects `.pptx` files → loads PowerPoint Skills  
- Detects `.xlsx` files → loads Excel Skills

This automatic skill loading improves task output quality by ensuring that the correct formatting, editing, and calculation capabilities are available for the specific file type being processed.

Sources: [README.md:169-170]()

```mermaid
flowchart LR
    Upload["User Uploads File"]
    
    MAXMode["MAX Mode<br/>File Type Detection"]
    
    DocxDetect{".docx<br/>detected?"}
    PptxDetect{".pptx<br/>detected?"}
    XlsxDetect{".xlsx<br/>detected?"}
    
    WordSkill["Load Word Skills<br/>Formatting & Templates"]
    PPTSkill["Load PowerPoint Skills<br/>Design & Editing"]
    ExcelSkill["Load Excel Skills<br/>Calculations & Analysis"]
    
    M25Process["M2.5 Model Processing<br/>with Loaded Skills"]
    
    Upload --> MAXMode
    MAXMode --> DocxDetect
    
    DocxDetect -->|Yes| WordSkill
    DocxDetect -->|No| PptxDetect
    
    PptxDetect -->|Yes| PPTSkill
    PptxDetect -->|No| XlsxDetect
    
    XlsxDetect -->|Yes| ExcelSkill
    
    WordSkill --> M25Process
    PPTSkill --> M25Process
    ExcelSkill --> M25Process
```

**Diagram: MAX Mode File Type Detection and Skill Loading**

Sources: [README.md:169-170]()

---

## Office Skills

Office Skills are standardized, reusable capabilities distilled from core information-processing tasks. These skills are deeply integrated into the MiniMax Agent Platform and provide structured approaches to document creation, presentation editing, and spreadsheet calculations.

### Word Skills

Word Skills handle document formatting, template application, and structured text generation. Rather than producing raw blocks of text, Word Skills ensure outputs follow proper document formatting standards.

**Capabilities:**
- Document formatting and structure
- Template application
- Style management
- Section organization

**Use Case Example**: When combined with a research framework SOP (Standard Operating Procedure), Word Skills enable the Agent to automatically fetch data, organize analytical logic, and output properly formatted research reports following the established framework structure.

Sources: [README.md:169-174]()

### PowerPoint Skills

PowerPoint Skills manage presentation design, slide editing, and visual layout tasks.

**Capabilities:**
- Slide design and layout
- Content organization across slides
- Visual formatting
- Template application

Sources: [README.md:169]()

### Excel Skills

Excel Skills provide spreadsheet calculation, data analysis, and financial modeling capabilities. These skills are particularly important for complex financial workflows.

**Capabilities:**
- Formula creation and validation
- Data calculations
- Financial modeling
- Risk control logic implementation

**Use Case Example**: When combined with an organization's proprietary modeling standards, Excel Skills enable the Agent to follow specific risk control logic and calculation standards to automatically generate and validate complex financial models, rather than producing basic spreadsheets.

Sources: [README.md:169-174](), [README.md:247-248]()

```mermaid
graph TB
    subgraph "Word Skills"
        WordFormat["Document Formatting"]
        WordTemplate["Template Application"]
        WordStructure["Section Organization"]
    end
    
    subgraph "PowerPoint Skills"
        PPTDesign["Slide Design"]
        PPTLayout["Content Layout"]
        PPTFormat["Visual Formatting"]
    end
    
    subgraph "Excel Skills"
        ExcelCalc["Formula Calculations"]
        ExcelModel["Financial Modeling"]
        ExcelValidation["Data Validation"]
    end
    
    M25Core["M2.5 Model Core"]
    
    WordFormat --> M25Core
    WordTemplate --> M25Core
    WordStructure --> M25Core
    
    PPTDesign --> M25Core
    PPTLayout --> M25Core
    PPTFormat --> M25Core
    
    ExcelCalc --> M25Core
    ExcelModel --> M25Core
    ExcelValidation --> M25Core
    
    M25Core --> ToolSystem["Tool Calling System"]
    M25Core --> ReasoningSystem["Reasoning System"]
```

**Diagram: Office Skills Integration with M2.5 Core**

Sources: [README.md:169-174]()

---

## Expert System

The Expert System allows users to create reusable Experts by combining Office Skills with domain-specific industry expertise. This creates tailored agents for specific task scenarios that maintain both technical capability (via Office Skills) and domain knowledge.

### Expert Architecture

An Expert is composed of:
1. **Office Skill(s)**: One or more of Word, PowerPoint, or Excel Skills
2. **Domain Expertise**: Industry-specific knowledge, frameworks, SOPs, or standards
3. **Task Context**: Specific scenario or use case definition

**Expert Count**: As of the documentation date, users have built over 10,000 Experts on the platform, and this number continues to grow.

Sources: [README.md:171-176]()

### Research Expert Example

**Composition**:
- Office Skill: Word Skills
- Domain Expertise: Mature research framework SOP
- Task Context: Industry research and analysis

**Workflow**:
1. Agent receives research task
2. Follows established research framework structure
3. Automatically fetches required data
4. Organizes analytical logic according to SOP
5. Outputs properly formatted research report using Word Skills

Sources: [README.md:173-174]()

### Financial Modeling Expert Example

**Composition**:
- Office Skill: Excel Skills
- Domain Expertise: Organization's proprietary modeling standards
- Task Context: Financial modeling and validation

**Workflow**:
1. Agent receives financial modeling task
2. Applies specific risk control logic
3. Follows organization's calculation standards
4. Automatically generates complex financial models
5. Validates outputs using Excel Skills

Sources: [README.md:173-174]()

### Pre-Built Expert Suites

MiniMax has also built multiple sets of deeply optimized, ready-to-use Expert suites on the platform for high-frequency scenarios:
- Office work
- Finance
- Programming

Sources: [README.md:175-176]()

```mermaid
graph TB
    User["User Defines Expert"]
    
    subgraph "Expert Components"
        OfficeSkillSelect["Select Office Skills<br/>Word/PPT/Excel"]
        DomainKnowledge["Add Domain Expertise<br/>SOPs/Standards/Frameworks"]
        TaskContext["Define Task Scenario"]
    end
    
    ExpertInstance["Created Expert<br/>Reusable Agent"]
    
    subgraph "Example: Research Expert"
        ResearchSOP["Research Framework SOP"]
        WordSkillsR["Word Skills"]
        ResearchExpert["Research Expert"]
    end
    
    subgraph "Example: Finance Expert"
        FinanceStandards["Modeling Standards"]
        ExcelSkillsF["Excel Skills"]
        FinanceExpert["Financial Modeling Expert"]
    end
    
    ExpertLibrary["Expert Library<br/>10,000+ User-Created Experts"]
    
    User --> OfficeSkillSelect
    User --> DomainKnowledge
    User --> TaskContext
    
    OfficeSkillSelect --> ExpertInstance
    DomainKnowledge --> ExpertInstance
    TaskContext --> ExpertInstance
    
    ResearchSOP --> ResearchExpert
    WordSkillsR --> ResearchExpert
    
    FinanceStandards --> FinanceExpert
    ExcelSkillsF --> FinanceExpert
    
    ExpertInstance --> ExpertLibrary
    ResearchExpert --> ExpertLibrary
    FinanceExpert --> ExpertLibrary
```

**Diagram: Expert System Architecture and Creation Flow**

Sources: [README.md:171-176]()

---

## Integration with M2.5 Model

The Agent Platform leverages the full capabilities of the M2.5 model, which has been extensively trained with reinforcement learning in hundreds of thousands of complex real-world environments. This training specifically focused on agentic tasks, tool use, and long-horizon task completion.

### Model Capabilities in Agent Context

**Tool Calling**: The platform uses the `minimax-m2` parser for structured tool invocation, enabling the Agent to call Office Skills and external tools as needed during task execution.

**Reasoning**: The `minimax-append-think` reasoning system allows the model to plan task decomposition and execution strategies before taking action.

**Multi-Turn Execution**: The model handles complex workflows that span multiple turns of interaction, maintaining context and task state throughout the process.

Sources: [README.md:57-61](), [README.md:167]()

```mermaid
flowchart TB
    TaskInput["User Task Input"]
    
    subgraph "M2.5 Model Core"
        TaskAnalysis["Task Analysis"]
        Decomposition["Task Decomposition<br/>minimax-append-think"]
        Planning["Execution Planning"]
    end
    
    subgraph "Execution Systems"
        ToolParser["Tool Calling Parser<br/>minimax-m2"]
        SkillInvoke["Office Skills Invocation"]
        ExpertInvoke["Expert Invocation"]
        ExternalTools["External Tool Calls"]
    end
    
    subgraph "Multi-Turn Loop"
        Execute["Execute Current Step"]
        ValidateStep["Validate Step Output"]
        NextStep{More Steps?}
        Continue["Continue to Next Step"]
        Complete["Task Complete"]
    end
    
    QualityCheck["GDPval-MM Validation<br/>Quality & Professionalism"]
    
    TaskInput --> TaskAnalysis
    TaskAnalysis --> Decomposition
    Decomposition --> Planning
    
    Planning --> ToolParser
    ToolParser --> SkillInvoke
    ToolParser --> ExpertInvoke
    ToolParser --> ExternalTools
    
    SkillInvoke --> Execute
    ExpertInvoke --> Execute
    ExternalTools --> Execute
    
    Execute --> ValidateStep
    ValidateStep --> NextStep
    
    NextStep -->|Yes| Continue
    NextStep -->|No| Complete
    
    Continue --> Planning
    Complete --> QualityCheck
```

**Diagram: M2.5 Model Integration and Task Execution Flow**

Sources: [README.md:57-61](), [README.md:167]()

---

## Autonomous Task Completion

The Agent Platform is designed for autonomous multi-turn task completion, where the M2.5 model handles complex workflows without requiring manual intervention at each step.

### Autonomous Execution Characteristics

**Multi-Turn Workflows**: Tasks are automatically decomposed into multiple steps, with the Agent executing each step sequentially while maintaining context across turns.

**Efficient Decision-Making**: Compared to previous generations, M2.5 demonstrates significantly improved decision-making:
- Approximately 20% fewer rounds needed to complete tasks
- More precise search and tool use patterns
- Better token efficiency (average 3.52M tokens vs 3.72M for M2.1 on SWE-Bench Verified)

**Speed**: Task completion is 37% faster than M2.1, matching the speed of Claude Opus 4.6 (22.8 minutes vs 31.3 minutes average on SWE-Bench Verified).

Sources: [README.md:109-110](), [README.md:125-128]()

### Quality Validation: GDPval-MM Framework

The platform uses the GDPval-MM (GDP Validation - MiniMax) framework to assess both the quality of deliverables and the professionalism of the agent's execution trajectory.

**Validation Dimensions**:
1. **Deliverable Quality**: Final output meets task requirements and quality standards
2. **Trajectory Professionalism**: Agent's execution path demonstrates efficient, logical task decomposition and tool use
3. **Token Cost Monitoring**: Tracks token usage across entire workflow to estimate real-world productivity gains

**Evaluation Method**: Pairwise comparisons against other models, where an LLM-as-a-judge performs win/tie/loss judgments on complete trajectories.

**Performance**: M2.5 achieved an average win rate of 59.0% in comparisons against mainstream models on the GDPval-MM benchmark.

Sources: [README.md:113-114](), [README.md:246]()

```mermaid
graph TB
    TaskStart["Task Initiated"]
    
    subgraph "Autonomous Execution Loop"
        StepPlan["Plan Current Step"]
        SelectTool["Select Tools/Skills"]
        ExecuteStep["Execute Step"]
        CaptureOutput["Capture Output"]
        EvaluateProgress["Evaluate Progress"]
        DecideNext{Task Complete?}
    end
    
    subgraph "GDPval-MM Validation"
        DeliverableQuality["Assess Deliverable Quality<br/>Requirements Met?"]
        TrajectoryProf["Assess Trajectory Professionalism<br/>Efficient Execution?"]
        TokenCost["Monitor Token Cost<br/>Productivity Estimate"]
        PairwiseCompare["Pairwise Comparison<br/>LLM-as-a-Judge"]
    end
    
    FinalOutput["Final Task Output"]
    ValidationReport["Validation Report<br/>Quality Score & Metrics"]
    
    TaskStart --> StepPlan
    StepPlan --> SelectTool
    SelectTool --> ExecuteStep
    ExecuteStep --> CaptureOutput
    CaptureOutput --> EvaluateProgress
    EvaluateProgress --> DecideNext
    
    DecideNext -->|No| StepPlan
    DecideNext -->|Yes| FinalOutput
    
    FinalOutput --> DeliverableQuality
    FinalOutput --> TrajectoryProf
    
    CaptureOutput --> TokenCost
    
    DeliverableQuality --> PairwiseCompare
    TrajectoryProf --> PairwiseCompare
    TokenCost --> PairwiseCompare
    
    PairwiseCompare --> ValidationReport
```

**Diagram: Autonomous Task Completion and GDPval-MM Validation Workflow**

Sources: [README.md:109-110](), [README.md:113-114](), [README.md:125-128](), [README.md:246]()

---

## Real-World Usage and Impact

### Internal Adoption at MiniMax

MiniMax itself has been among the first to benefit from M2.5's capabilities through the Agent Platform. The model's integration into daily operations demonstrates real-world viability of autonomous agent systems.

**Overall Task Automation**:
- **30% of overall tasks** are autonomously completed by M2.5
- Tasks span multiple functions: R&D, product, sales, HR, and finance
- Penetration rate continues to rise

**Coding Scenarios**:
- **80% of newly committed code** is generated by M2.5
- Demonstrates particularly strong performance in development workflows
- Encompasses full development lifecycle: system design, environment setup, development, iteration, code review, and testing

Sources: [README.md:177-178]()

### Training Environment Scale

The M2.5 model's effectiveness in the Agent Platform is attributed to its extensive training:
- Trained in **over 200,000 real-world environments**
- Covers **10+ programming languages** (Go, C, C++, TypeScript, Rust, Kotlin, Python, Java, JavaScript, PHP, Lua, Dart, Ruby)
- Spans multiple platforms: Web, Android, iOS, Windows
- Includes full-stack development: server-side APIs, business logic, databases, and frontend

Sources: [README.md:79-80](), [README.md:145]()

```mermaid
graph LR
    subgraph "MiniMax Internal Usage"
        RD["R&D<br/>80% code generation"]
        Product["Product<br/>Autonomous tasks"]
        Sales["Sales<br/>Autonomous tasks"]
        HR["HR<br/>Autonomous tasks"]
        Finance["Finance<br/>Autonomous tasks"]
    end
    
    AgentPlatform["MiniMax Agent Platform<br/>agent.minimax.io"]
    
    M25Model["M2.5 Model<br/>200k+ training environments"]
    
    subgraph "Metrics"
        TaskAutomation["30% Overall Task Automation<br/>Across all functions"]
        CodeGeneration["80% New Code Generated<br/>In coding scenarios"]
        Penetration["Rising Penetration Rate<br/>Continuous growth"]
    end
    
    RD --> AgentPlatform
    Product --> AgentPlatform
    Sales --> AgentPlatform
    HR --> AgentPlatform
    Finance --> AgentPlatform
    
    AgentPlatform --> M25Model
    
    M25Model --> TaskAutomation
    M25Model --> CodeGeneration
    M25Model --> Penetration
```

**Diagram: Real-World Usage Metrics at MiniMax**

Sources: [README.md:177-178]()

---

## Access and Getting Started

To access the MiniMax Agent Platform:

**URL**: https://agent.minimax.io/

**Related Resources**:
- For API-based integration instead of web-based agent interface, see [API Platform](#5)
- For self-hosted deployment, see [Local Deployment](#6)
- For tool calling implementation details, see [Tool Calling](#7)

Sources: [README.md:181]()

---

# Page: API Platform

# API Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the MiniMax API Platform (platform.minimax.io), which provides programmatic access to MiniMax-M2.5 models via HTTP API. This page documents pricing, model variants, recommended inference parameters, and API access patterns.

For web-based agentic workflows, see [MiniMax Agent Platform](#4). For self-hosted deployments, see [Local Deployment](#6). For tool calling functionality across all platforms, see [Tool Calling](#7).

**Sources:** [README.md:1-250]()

---

## Platform Overview

The MiniMax API Platform provides cloud-hosted inference for both M2.5 model variants with OpenAI SDK compatibility. The platform handles infrastructure, scaling, and model serving, allowing developers to integrate M2.5 capabilities into applications via HTTP requests.

```mermaid
graph TB
    subgraph "Client Applications"
        App1["Application Code"]
        App2["OpenAI SDK"]
    end
    
    subgraph "API Platform"
        Endpoint["platform.minimax.io"]
        Auth["Authentication Layer"]
        Router["Model Router"]
    end
    
    subgraph "Model Instances"
        M25["M2.5<br/>50 TPS<br/>$0.15/$1.2 per M tokens"]
        M25L["M2.5-Lightning<br/>100 TPS<br/>$0.3/$2.4 per M tokens"]
    end
    
    App1 -->|"HTTP POST"| Endpoint
    App2 -->|"Compatible API"| Endpoint
    Endpoint --> Auth
    Auth --> Router
    Router -->|"Select based on model param"| M25
    Router -->|"Select based on model param"| M25L
    
    M25 -->|"Response with tool_calls"| Router
    M25L -->|"Response with tool_calls"| Router
    Router --> Endpoint
    Endpoint -->|"JSON Response"| App1
    Endpoint -->|"JSON Response"| App2
```

**Diagram: API Platform Request Flow**

The platform exposes models through an OpenAI-compatible endpoint, allowing direct HTTP requests or usage through the OpenAI SDK. The authentication layer validates API keys, and the router selects the appropriate model instance based on request parameters.

**Sources:** [README.md:24-26](), [README.md:129-133](), [README.md:183]()

---

## Model Variants

The API Platform serves two model variants with identical capabilities but different throughput characteristics:

| Model | Throughput | Input Price | Output Price | Use Case |
|-------|-----------|-------------|--------------|----------|
| **M2.5** | 50 TPS | $0.15/M tokens | $1.2/M tokens | Cost-optimized applications, background processing |
| **M2.5-Lightning** | 100 TPS | $0.3/M tokens | $2.4/M tokens | Real-time applications, interactive agents |

Both variants support prompt caching to reduce costs for repeated context.

### Throughput and Cost Analysis

```mermaid
graph LR
    subgraph "M2.5 (50 TPS)"
        Cost50["Continuous Operation Cost"]
        Cost50Hour["$0.30/hour"]
        Cost50Year["$2,500/year"]
    end
    
    subgraph "M2.5-Lightning (100 TPS)"
        Cost100["Continuous Operation Cost"]
        Cost100Hour["$1.00/hour"]
        Cost100Year["$10,000/year"]
    end
    
    subgraph "Cost Efficiency"
        Comparison["vs Claude Opus 4.6:<br/>10% of cost per task"]
        Runtime["SWE-Bench runtime:<br/>22.8 min (M2.5)<br/>22.9 min (Opus 4.6)"]
    end
    
    Cost50 --> Cost50Hour
    Cost50Hour --> Cost50Year
    Cost100 --> Cost100Hour
    Cost100Hour --> Cost100Year
    
    Cost50Year --> Comparison
    Cost100Year --> Comparison
    Comparison --> Runtime
```

**Diagram: Model Variant Cost Structure**

At continuous 50 TPS output, M2.5 costs $0.30/hour. At 100 TPS, M2.5-Lightning costs $1.00/hour. On SWE-Bench Verified tasks, M2.5 averaged 3.52M tokens per task with 22.8-minute runtime, achieving 10% of Claude Opus 4.6's cost while matching its speed.

**Sources:** [README.md:129-133](), [README.md:125-128]()

---

## Pricing Structure

### Standard Pricing

- **M2.5**: $0.15 per million input tokens, $1.2 per million output tokens
- **M2.5-Lightning**: $0.3 per million input tokens, $2.4 per million output tokens
- **Caching**: Both models support prompt caching (pricing details via platform documentation)

### Coding Plan

The platform offers a specialized Coding Plan for development workflows at [platform.minimax.io/subscribe/coding-plan](). This plan provides optimized pricing for coding-intensive applications.

```mermaid
graph TD
    Developer["Developer"]
    
    Developer --> Decision{"Workload Type?"}
    
    Decision -->|"Coding-heavy<br/>(>80% coding tasks)"| CodingPlan["Coding Plan<br/>platform.minimax.io/subscribe/coding-plan"]
    Decision -->|"Mixed workload"| StandardPlan["Standard API<br/>Token-based pricing"]
    Decision -->|"Real-time required"| LightningModel["M2.5-Lightning<br/>$0.3/$2.4 per M tokens"]
    Decision -->|"Cost-optimized"| StandardModel["M2.5<br/>$0.15/$1.2 per M tokens"]
    
    CodingPlan --> Benefits["Optimized for:<br/>- SWE-Bench workflows<br/>- Multi-turn coding<br/>- Repository operations"]
    
    StandardPlan --> LightningModel
    StandardPlan --> StandardModel
    
    LightningModel --> Caching["Prompt Caching<br/>reduces repeated context cost"]
    StandardModel --> Caching
```

**Diagram: Pricing Plan Selection**

**Sources:** [README.md:185](), [README.md:129-133]()

---

## Recommended Inference Parameters

The platform supports standard LLM generation parameters. The following configuration achieves optimal performance across benchmarks:

### Default Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `temperature` | `1.0` | Balanced creativity and coherence |
| `top_p` | `0.95` | Nucleus sampling threshold |
| `top_k` | `40` | Top-k sampling limit |

### System Prompt

Default system prompt for M2.5 models:

```
You are a helpful assistant. Your name is MiniMax-M2.5 and is built by MiniMax.
```

This prompt can be overridden in API requests to customize model behavior for specific applications.

**Sources:** [README.md:210-215]()

---

## API Access Patterns

### OpenAI SDK Compatibility

The platform provides OpenAI SDK-compatible endpoints, allowing drop-in replacement of OpenAI API calls:

```mermaid
graph TB
    subgraph "Request Structure"
        Request["HTTP POST Request"]
        Headers["Headers:<br/>Authorization: Bearer API_KEY<br/>Content-Type: application/json"]
        Body["Request Body:<br/>model: string<br/>messages: array<br/>temperature: float<br/>top_p: float<br/>top_k: int<br/>tools: array (optional)"]
    end
    
    subgraph "Platform Processing"
        Validate["Validate API Key"]
        Parse["Parse Request Params"]
        SelectModel["Select Model Variant"]
        Inference["Run Inference"]
    end
    
    subgraph "Response Structure"
        Response["HTTP Response"]
        RespBody["Response Body:<br/>id: string<br/>model: string<br/>choices: array<br/>usage: object<br/>tool_calls: array (if tools used)"]
    end
    
    Request --> Headers
    Request --> Body
    Headers --> Validate
    Body --> Parse
    Validate --> Parse
    Parse --> SelectModel
    SelectModel --> Inference
    Inference --> Response
    Response --> RespBody
```

**Diagram: API Request/Response Structure**

The `model` parameter in the request body selects between M2.5 and M2.5-Lightning variants. The `messages` array follows the OpenAI chat completion format with `role` and `content` fields.

**Sources:** [README.md:24-26]()

---

## Tool Calling Integration

The API Platform supports tool calling with automatic parsing in responses. When tools are provided in the request, the model generates tool calls using internal `<minimax:tool_call>` tags, which the platform automatically parses into structured `tool_calls` arrays in the response.

```mermaid
graph LR
    subgraph "Request with Tools"
        ReqTools["tools: [<br/>  {name, description, parameters}<br/>]"]
        ReqMessages["messages: [<br/>  {role: user, content: query}<br/>]"]
    end
    
    subgraph "Platform Processing"
        Convert["Convert JSON tools<br/>to XML format"]
        ModelGen["M2.5 generates<br/><minimax:tool_call> tags"]
        AutoParse["Built-in Parser<br/>extracts tool_calls"]
    end
    
    subgraph "Response with Tool Calls"
        RespChoice["choices[0].message:<br/>  role: assistant<br/>  content: null<br/>  tool_calls: [...]"]
        RespTool["tool_calls[0]:<br/>  id: string<br/>  type: function<br/>  function:<br/>    name: string<br/>    arguments: string (JSON)"]
    end
    
    ReqTools --> Convert
    ReqMessages --> Convert
    Convert --> ModelGen
    ModelGen --> AutoParse
    AutoParse --> RespChoice
    RespChoice --> RespTool
```

**Diagram: Tool Calling Request/Response Flow**

For detailed tool definition format, execution patterns, and multi-turn workflows, see [Tool Calling](#7). The API Platform handles tool call parsing automatically, unlike local Transformers deployments which require manual parsing.

**Sources:** [README.md:218-219]()

---

## Access Pattern Decision Tree

```mermaid
graph TD
    Start["Developer/Application"]
    
    Start --> Need{"Requirements?"}
    
    Need -->|"Programmatic integration<br/>Custom application logic"| API["Use API Platform"]
    Need -->|"Web-based workflows<br/>Office file manipulation"| Agent["Use Agent Platform<br/>See page 4"]
    Need -->|"Self-hosting required<br/>Data privacy needs"| Local["Use Local Deployment<br/>See page 6"]
    
    API --> ModelChoice{"Latency needs?"}
    
    ModelChoice -->|"Real-time responses<br/>Interactive UX"| Lightning["M2.5-Lightning<br/>100 TPS, $0.3/$2.4"]
    ModelChoice -->|"Background processing<br/>Cost-optimized"| Standard["M2.5<br/>50 TPS, $0.15/$1.2"]
    
    Lightning --> ToolChoice{"Need tools?"}
    Standard --> ToolChoice
    
    ToolChoice -->|"Yes"| ToolDoc["Define tools array<br/>See Tool Calling page 7"]
    ToolChoice -->|"No"| DirectCall["Direct completion API"]
    
    ToolDoc --> Implement["Implement tool execution<br/>Return results as tool messages"]
    DirectCall --> Implement
    Implement --> Complete["Multi-turn conversation"]
```

**Diagram: API Access Pattern Selection**

The API Platform is optimal for programmatic integration where applications need to invoke M2.5 capabilities via code. For interactive web-based work with Office files, the Agent Platform provides a pre-built interface. For self-hosting requirements, local deployment options are available.

**Sources:** [README.md:181-185]()

---

## Performance Characteristics

### Token Efficiency

M2.5 demonstrates improved token efficiency compared to previous generations:

- **SWE-Bench Verified**: Average 3.52M tokens per task (vs 3.72M for M2.1)
- **Task Completion Time**: 22.8 minutes average (37% faster than M2.1's 31.3 minutes)
- **Cost per Task**: 10% of Claude Opus 4.6's cost with equivalent runtime

### Throughput Guarantees

- **M2.5**: Steady 50 tokens per second output
- **M2.5-Lightning**: Steady 100 tokens per second output (2x faster than comparable frontier models)

These throughput rates enable predictable latency and cost estimation for production deployments.

**Sources:** [README.md:125-128]()

---

## Summary

The MiniMax API Platform provides cloud-hosted access to M2.5 models with OpenAI SDK compatibility. Two model variants offer throughput/cost trade-offs: M2.5 at 50 TPS ($0.15/$1.2 per M tokens) and M2.5-Lightning at 100 TPS ($0.3/$2.4 per M tokens). The platform includes automatic tool call parsing, prompt caching support, and a specialized Coding Plan for development workflows. Recommended parameters are `temperature=1.0`, `top_p=0.95`, `top_k=40`.

For tool calling implementation details, see [Tool Calling](#7). For alternative deployment options, see [MiniMax Agent Platform](#4) or [Local Deployment](#6).

**Sources:** [README.md:1-250]()

---

# Page: Local Deployment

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

# Page: Choosing a Deployment Method

# Choosing a Deployment Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/sglang_deploy_guide.md](docs/sglang_deploy_guide.md)
- [docs/transformers_deploy_guide.md](docs/transformers_deploy_guide.md)
- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)

</details>



This document compares the four supported inference engines for local deployment of MiniMax-M2.5: SGLang, vLLM, Transformers, and KTransformers. It explains the trade-offs between performance, ease of use, parser support, and configuration complexity to help you select the appropriate deployment method for your infrastructure and use case.

For detailed setup instructions for each engine, see [SGLang Deployment](#6.2), [vLLM Deployment](#6.3), and [Transformers Deployment](#6.4). For hardware requirements and capacity planning, see [Hardware Requirements and Configuration](#6.5). For tool calling functionality after deployment, see [Tool Calling](#7).

## Deployment Options Overview

MiniMax-M2.5 supports four inference engines for local deployment. The following table summarizes the key characteristics of each option:

| Engine | Status | Parser Support | Configuration | Best For |
|--------|--------|----------------|---------------|----------|
| **SGLang** | Recommended | Built-in (`minimax-m2`, `minimax-append-think`) | 4 or 8 GPUs with TP/EP | High performance with automatic tool parsing |
| **vLLM** | Recommended | Built-in (`minimax_m2`, `minimax_m2_append_think`) | 4 or 8 GPUs with TP/EP | High throughput with automatic tool parsing |
| **Transformers** | Supported | Manual parsing required | Direct model loading | Development, testing, full control |
| **KTransformers** | Supported | External documentation | See external guide | Alternative deployment option |

Sources: [README.md:188-208](), [docs/sglang_deploy_guide.md:1-111](), [docs/vllm_deploy_guide.md:1-118](), [docs/transformers_deploy_guide.md:1-92]()

## Parser Support Architecture

The primary differentiator between deployment engines is automatic parser support for tool calling and reasoning features. The following diagram shows how parser support integrates at the deployment layer:

**Deployment Engine Parser Integration**

```mermaid
graph TB
    subgraph DeploymentOptions["Deployment Options"]
        SGLang["SGLang Engine<br/>--tool-call-parser minimax-m2<br/>--reasoning-parser minimax-append-think"]
        vLLM["vLLM Engine<br/>--tool-call-parser minimax_m2<br/>--reasoning-parser minimax_m2_append_think"]
        Transformers["Transformers Library<br/>AutoModelForCausalLM.from_pretrained"]
        KTransformers["KTransformers Engine"]
    end
    
    subgraph ParserLayer["Parser Layer"]
        AutoParse["Automatic Parsing<br/>Built into engine"]
        ManualParse["Manual Parsing<br/>parse_tool_calls function"]
    end
    
    subgraph ModelOutput["Model Output"]
        ToolCallXML["<minimax:tool_call> tags"]
        ThinkXML["<minimax:think> tags"]
    end
    
    subgraph ClientAccess["Client Access"]
        OpenAISDK["OpenAI SDK Compatible<br/>tool_calls field populated"]
        DirectResponse["Direct Response<br/>XML in text output"]
    end
    
    SGLang --> AutoParse
    vLLM --> AutoParse
    Transformers --> ManualParse
    KTransformers -.->|varies| ManualParse
    
    AutoParse --> ToolCallXML
    AutoParse --> ThinkXML
    ManualParse --> ToolCallXML
    ManualParse --> ThinkXML
    
    AutoParse --> OpenAISDK
    ManualParse --> DirectResponse
```

Sources: [docs/sglang_deploy_guide.md:54-78](), [docs/vllm_deploy_guide.md:52-69](), [docs/transformers_deploy_guide.md:40-67](), [README.md:217-219]()

### Built-in Parser Support

SGLang and vLLM provide built-in parser support through command-line flags that automatically extract and format tool calls from model output:

**SGLang Parser Configuration:**
- `--tool-call-parser minimax-m2`: Parses `<minimax:tool_call>` tags
- `--reasoning-parser minimax-append-think`: Parses `<minimax:think>` reasoning tags

**vLLM Parser Configuration:**
- `--tool-call-parser minimax_m2`: Parses `<minimax:tool_call>` tags (note underscore)
- `--reasoning-parser minimax_m2_append_think`: Parses reasoning tags
- `--enable-auto-tool-choice`: Enables automatic tool selection

With built-in parsers, the OpenAI-compatible API endpoint automatically populates the `tool_calls` field in responses, eliminating the need for client-side XML parsing.

Sources: [docs/sglang_deploy_guide.md:54-78](), [docs/vllm_deploy_guide.md:52-69]()

### Manual Parser Requirement

Transformers deployment requires manual parsing of tool calls. The model outputs XML tags directly in the text response, and you must implement parsing logic to extract and process tool calls. This provides full control over parsing behavior but increases integration complexity.

Sources: [docs/transformers_deploy_guide.md:40-67]()

## Engine-Specific Characteristics

### SGLang

**Configuration Command:**
```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2.5 \
    --tp-size 4 \
    --tool-call-parser minimax-m2 \
    --reasoning-parser minimax-append-think \
    --host 0.0.0.0 \
    --trust-remote-code \
    --port 8000 \
    --mem-fraction-static 0.85
```

**Key Features:**
- Tensor parallelism via `--tp-size` (4 or 8)
- Expert parallelism via `--ep-size` (8-GPU configuration only)
- Static memory fraction control via `--mem-fraction-static 0.85`
- Automatic model download from HuggingFace Hub
- OpenAI-compatible API endpoint at `/v1/chat/completions`

**Recommended For:** Users requiring high-performance inference with automatic tool parsing, particularly for production deployments where throughput and parser integration are critical.

Sources: [docs/sglang_deploy_guide.md:40-78](), [README.md:193-195]()

### vLLM

**Configuration Command:**
```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2.5 --trust-remote-code \
    --tensor-parallel-size 4 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

**Key Features:**
- Tensor parallelism via `--tensor-parallel-size` (4 or 8)
- Expert parallelism via `--enable_expert_parallel` (8-GPU configuration)
- Fast GPU loading via `SAFETENSORS_FAST_GPU=1` environment variable
- CUDA graph mode configuration via `--compilation-config` for compatibility
- Automatic model download from HuggingFace Hub
- OpenAI-compatible API endpoint

**Known Issues:**
- May require `--compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"` to resolve CUDA memory access errors
- Output corruption in older versions (requires post-[cf3eacfe58fa9e745c2854782ada884a9f992cf7]() commit)

**Recommended For:** Users requiring high throughput and batch request processing, with built-in parser support for tool calling workflows.

Sources: [docs/vllm_deploy_guide.md:40-107](), [README.md:197-199]()

### Transformers

**Direct Model Loading:**
```python
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig
import torch

MODEL_PATH = "MiniMaxAI/MiniMax-M2.5"

model = AutoModelForCausalLM.from_pretrained(
    MODEL_PATH,
    device_map="auto",
    trust_remote_code=True,
)
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
```

**Key Features:**
- Direct Python API without server deployment
- Automatic device mapping via `device_map="auto"`
- Full control over generation configuration via `model.generation_config`
- Manual parsing required for tool calls
- Suitable for single-sequence inference

**Recommended For:** Development, testing, research, or scenarios requiring direct programmatic control over model inference without server infrastructure.

Sources: [docs/transformers_deploy_guide.md:30-67](), [README.md:201-203]()

### KTransformers

KTransformers is supported with external documentation maintained by the ktransformers project. Refer to the official KTransformers guide for deployment instructions specific to MiniMax-M2.5.

Sources: [README.md:205-207]()

## Deployment Decision Matrix

The following diagram provides a decision tree for selecting the appropriate deployment engine:

**Deployment Engine Selection Decision Tree**

```mermaid
graph TD
    Start["Local Deployment Required"]
    
    Start --> Question1{"Need tool calling<br/>with automatic parsing?"}
    
    Question1 -->|Yes| Question2{"Primary requirement?"}
    Question1 -->|No| Question3{"Deployment target?"}
    
    Question2 -->|"High performance<br/>production serving"| SGLangChoice["SGLang<br/>--tool-call-parser minimax-m2"]
    Question2 -->|"High throughput<br/>batch processing"| vLLMChoice["vLLM<br/>--tool-call-parser minimax_m2"]
    
    Question3 -->|"Server with<br/>API endpoint"| Question4{"Parser needed?"}
    Question3 -->|"Direct Python<br/>integration"| TransformersChoice["Transformers<br/>AutoModelForCausalLM"]
    
    Question4 -->|Yes| Question2
    Question4 -->|No| ServerNoParser{"Prefer engine?"}
    
    ServerNoParser -->|SGLang| SGLangNoParser["SGLang<br/>without parser flags"]
    ServerNoParser -->|vLLM| vLLMNoParser["vLLM<br/>without parser flags"]
    ServerNoParser -->|Alternative| KTransChoice["KTransformers<br/>external guide"]
    
    SGLangChoice --> Hardware["See Hardware Requirements<br/>section 6.5"]
    vLLMChoice --> Hardware
    TransformersChoice --> Hardware
    SGLangNoParser --> Hardware
    vLLMNoParser --> Hardware
    KTransChoice --> Hardware
```

Sources: [README.md:188-208](), [docs/sglang_deploy_guide.md:1-111](), [docs/vllm_deploy_guide.md:1-118](), [docs/transformers_deploy_guide.md:1-92]()

## Parallelism Strategy Comparison

All recommended engines support tensor parallelism (TP) for distributing model layers across GPUs. The 8-GPU configuration additionally supports expert parallelism (EP) for distributing MoE experts:

| Configuration | SGLang Flags | vLLM Flags | KV Cache Capacity |
|---------------|--------------|------------|-------------------|
| **4-GPU (96GB each)** | `--tp-size 4` | `--tensor-parallel-size 4` | 400K tokens aggregate |
| **8-GPU (144GB each)** | `--tp-size 8 --ep-size 8` | `--tensor-parallel-size 8 --enable_expert_parallel` | 3M tokens aggregate |

**Important Note:** The maximum context length per individual sequence remains **196K tokens** regardless of hardware configuration. The aggregate capacity refers to total KV cache across all concurrent requests.

Sources: [docs/sglang_deploy_guide.md:26-35](), [docs/vllm_deploy_guide.md:28-35]()

## Performance Characteristics

### SGLang Performance Profile

- Optimized for serving throughput
- Intelligent memory management with configurable `--mem-fraction-static`
- Efficient batch request processing
- Strong production deployment track record

### vLLM Performance Profile

- High throughput batch processing
- PagedAttention for efficient memory utilization
- Continuous batching for improved throughput
- May require CUDA graph configuration tuning

### Transformers Performance Profile

- Direct inference without server overhead
- Suitable for single-sequence processing
- Full control over generation parameters
- Not optimized for concurrent request serving

Sources: [docs/sglang_deploy_guide.md:1-6](), [docs/vllm_deploy_guide.md:1-6]()

## API Compatibility

Both SGLang and vLLM provide OpenAI-compatible API endpoints, enabling seamless integration with existing OpenAI SDK-based applications:

**API Endpoint Structure:**
```
POST http://localhost:8000/v1/chat/completions

{
  "model": "MiniMaxAI/MiniMax-M2.5",
  "messages": [
    {"role": "system", "content": [{"type": "text", "text": "..."}]},
    {"role": "user", "content": [{"type": "text", "text": "..."}]}
  ]
}
```

With built-in parsers enabled, tool calls appear automatically in the response:

```json
{
  "choices": [
    {
      "message": {
        "role": "assistant",
        "tool_calls": [
          {
            "id": "...",
            "type": "function",
            "function": {
              "name": "function_name",
              "arguments": "{...}"
            }
          }
        ]
      }
    }
  ]
}
```

Sources: [docs/sglang_deploy_guide.md:80-94](), [docs/vllm_deploy_guide.md:71-85]()

## Common Requirements Across All Engines

Regardless of the chosen deployment engine, all local deployments share common requirements:

### System Requirements
- **OS:** Linux
- **Python:** 3.9 - 3.12
- **GPU Compute Capability:** 7.0 or higher
- **Model Weights:** 220 GB storage
- **KV Cache Memory:** 240 GB per 1M context tokens

### Model Download
All engines automatically download the model from HuggingFace Hub on first run. The model path is specified as:
- `MiniMaxAI/MiniMax-M2.5` (M2.5)
- `MiniMaxAI/MiniMax-M2.1` (M2.1)
- `MiniMaxAI/MiniMax-M2` (M2)

### Trust Remote Code
All deployments require `trust_remote_code=True` or `--trust-remote-code` flag due to custom model architecture implementations in the model repository.

Sources: [docs/sglang_deploy_guide.md:17-35](), [docs/vllm_deploy_guide.md:17-35](), [docs/transformers_deploy_guide.md:15-27]()

## Recommendation Summary

**Use SGLang if:**
- You need production-grade serving with high performance
- Tool calling with automatic parsing is required
- You want strong community support and documentation
- Memory management configurability is important

**Use vLLM if:**
- You need maximum throughput for batch processing
- Tool calling with automatic parsing is required
- PagedAttention memory efficiency is valuable
- You prefer the vLLM ecosystem

**Use Transformers if:**
- You're developing or testing
- You need direct programmatic control
- You don't require server infrastructure
- You can implement manual tool call parsing

**Use KTransformers if:**
- You have specific requirements met by ktransformers
- You prefer their deployment approach
- You can follow external documentation

For production deployments with tool calling, **SGLang and vLLM are strongly recommended** due to built-in parser support that eliminates manual XML parsing complexity.

Sources: [README.md:188-208]()

## Next Steps

After selecting a deployment engine:

1. Review detailed deployment instructions:
   - [SGLang Deployment](#6.2) for SGLang-specific setup
   - [vLLM Deployment](#6.3) for vLLM-specific setup
   - [Transformers Deployment](#6.4) for Transformers-specific setup

2. Verify hardware meets requirements: [Hardware Requirements and Configuration](#6.5)

3. Configure tool calling if needed: [Tool Calling](#7)

4. Review troubleshooting for common issues: [Deployment Troubleshooting](#6.6)

Sources: [README.md:188-219]()

---

# Page: SGLang Deployment

# SGLang Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sglang_deploy_guide.md](docs/sglang_deploy_guide.md)
- [docs/sglang_deploy_guide_cn.md](docs/sglang_deploy_guide_cn.md)

</details>



This document provides a complete guide to deploying MiniMax-M2.5 models using the SGLang inference engine. SGLang is the recommended deployment method due to its high-performance serving throughput, intelligent memory management, and built-in support for MiniMax's custom parsers. For comparisons with other deployment methods, see [Choosing a Deployment Method](#6.1). For tool calling capabilities enabled by SGLang's parsers, see [Automatic Tool Call Parsing](#7.2).

**Sources:** [docs/sglang_deploy_guide.md:1-6]()

---

## Overview

SGLang (SGL-Project) is a high-performance inference engine that provides:
- Excellent serving throughput and batch request processing
- Efficient KV cache memory management
- Native support for `minimax-m2` tool call parser and `minimax-append-think` reasoning parser
- OpenAI-compatible API endpoints
- Automatic model downloading from HuggingFace Hub

SGLang is recommended over other engines when automatic tool call parsing and high-throughput serving are priorities. It supports tensor parallelism (TP) and expert parallelism (EP) for distributed inference across multiple GPUs.

**Sources:** [docs/sglang_deploy_guide.md:5-6]()

---

## Applicable Models

This deployment guide applies to the following model families from HuggingFace Hub:

| Model | HuggingFace Path |
|-------|------------------|
| MiniMax-M2.5 | `MiniMaxAI/MiniMax-M2.5` |
| MiniMax-M2.1 | `MiniMaxAI/MiniMax-M2.1` |
| MiniMax-M2 | `MiniMaxAI/MiniMax-M2` |

The deployment process is identical across all models—only the `--model-path` parameter needs to be changed.

**Sources:** [docs/sglang_deploy_guide.md:7-15]()

---

## System Requirements

### Operating System and Python

- **Operating System:** Linux
- **Python Version:** 3.9, 3.10, 3.11, or 3.12
- **GPU Requirements:** CUDA compute capability 7.0 or higher

### Memory Requirements

The MiniMax-M2.5 model has specific memory requirements:

| Component | Memory Required |
|-----------|----------------|
| Model Weights | 220 GB |
| KV Cache (per 1M context tokens) | 240 GB |

### Recommended GPU Configurations

| Configuration | Total KV Cache Capacity | Use Case |
|--------------|------------------------|----------|
| **4x 96GB GPUs** | 400K tokens aggregate | Medium-scale serving, development |
| **8x 144GB GPUs** | Up to 3M tokens aggregate | Production, high-concurrency serving |

> **Important:** The aggregate KV Cache capacity represents the total across all concurrent requests. The maximum context length per individual sequence remains **196K tokens** regardless of configuration.

**Sources:** [docs/sglang_deploy_guide.md:17-35]()

---

## Environment Setup

### Creating a Virtual Environment

It is strongly recommended to use a fresh Python virtual environment to avoid dependency conflicts. SGLang can be installed using any Python environment manager:

**Using uv (recommended):**
```bash
uv venv
source .venv/bin/activate
uv pip install sglang
```

**Using conda:**
```bash
conda create -n sglang python=3.11
conda activate sglang
pip install sglang
```

**Using venv:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install sglang
```

### Version Requirements

Ensure SGLang version is **>= v0.5.4.post1** for full MiniMax-M2.5 support. Earlier versions do not support the `minimax-m2` parser.

**Sources:** [docs/sglang_deploy_guide.md:37-47](), [docs/sglang_deploy_guide.md:98-100]()

---

## SGLang Architecture and Parallelism Strategies

### SGLang Server Components

```mermaid
graph TB
    subgraph "Client Layer"
        Client["Client Application"]
    end
    
    subgraph "SGLang Server Process"
        API["OpenAI-Compatible API<br/>/v1/chat/completions"]
        Router["Request Router<br/>Batch Processing"]
        
        subgraph "Parser Layer"
            ToolParser["--tool-call-parser minimax-m2"]
            ReasonParser["--reasoning-parser minimax-append-think"]
        end
        
        subgraph "Memory Management"
            KVCache["KV Cache Manager<br/>--mem-fraction-static 0.85"]
        end
    end
    
    subgraph "Model Execution Layer"
        direction LR
        
        subgraph "4-GPU Configuration"
            TP4["Tensor Parallelism<br/>--tp-size 4"]
            GPU0_4["GPU 0"]
            GPU1_4["GPU 1"]
            GPU2_4["GPU 2"]
            GPU3_4["GPU 3"]
            
            TP4 --> GPU0_4
            TP4 --> GPU1_4
            TP4 --> GPU2_4
            TP4 --> GPU3_4
        end
        
        subgraph "8-GPU Configuration"
            TP8["Tensor Parallelism<br/>--tp-size 8"]
            EP8["Expert Parallelism<br/>--ep-size 8"]
            GPU0_8["GPU 0-7"]
            
            TP8 --> GPU0_8
            EP8 --> GPU0_8
        end
    end
    
    subgraph "Model Storage"
        HF["HuggingFace Hub<br/>MiniMaxAI/MiniMax-M2.5"]
    end
    
    Client -->|HTTP POST| API
    API --> Router
    Router --> ToolParser
    Router --> ReasonParser
    Router --> KVCache
    
    KVCache --> TP4
    KVCache --> TP8
    
    HF -.->|--model-path<br/>Auto-download| TP4
    HF -.->|--model-path<br/>Auto-download| TP8
```

**Diagram: SGLang Server Architecture and GPU Distribution**

This diagram shows how SGLang's command-line parameters map to server components. The `--tool-call-parser` and `--reasoning-parser` flags configure the parser layer, while `--tp-size` and `--ep-size` control GPU distribution strategies.

**Sources:** [docs/sglang_deploy_guide.md:54-78]()

### Parallelism Strategies

```mermaid
graph TB
    subgraph "Tensor Parallelism (TP)"
        TPDesc["Splits model layers across GPUs<br/>All GPUs process same sequence"]
        TPUse["Use: --tp-size N<br/>Required for all configurations"]
    end
    
    subgraph "Expert Parallelism (EP)"
        EPDesc["Splits MoE experts across GPUs<br/>Different GPUs handle different experts"]
        EPUse["Use: --ep-size N<br/>Optional, recommended for 8-GPU"]
    end
    
    subgraph "4-GPU Strategy"
        FourGPU["TP only<br/>--tp-size 4"]
        FourBehavior["Each GPU holds 1/4 of model<br/>All GPUs active per token"]
    end
    
    subgraph "8-GPU Strategy"
        EightGPU["TP + EP<br/>--tp-size 8 --ep-size 8"]
        EightBehavior["Each GPU holds 1/8 of model<br/>+ Experts distributed<br/>Better MoE efficiency"]
    end
    
    TPDesc --> TPUse
    EPDesc --> EPUse
    
    TPUse --> FourGPU
    FourGPU --> FourBehavior
    
    TPUse --> EightGPU
    EPUse --> EightGPU
    EightGPU --> EightBehavior
```

**Diagram: Tensor Parallelism vs Expert Parallelism**

**Tensor Parallelism (TP):** Distributes model weights and computation across GPUs. All GPUs participate in processing every token. Required for models exceeding single-GPU memory capacity.

**Expert Parallelism (EP):** Distributes MoE (Mixture of Experts) experts across GPUs. Different experts can be processed by different GPUs, improving efficiency for MoE architectures like MiniMax-M2.5.

**Sources:** [docs/sglang_deploy_guide.md:52-78]()

---

## 4-GPU Deployment Configuration

### Launch Command

The 4-GPU configuration uses tensor parallelism only:

```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2.5 \
    --tp-size 4 \
    --tool-call-parser minimax-m2 \
    --reasoning-parser minimax-append-think \
    --host 0.0.0.0 \
    --trust-remote-code \
    --port 8000 \
    --mem-fraction-static 0.85
```

### Parameter Explanation

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--model-path` | `MiniMaxAI/MiniMax-M2.5` | HuggingFace model identifier; auto-downloads on first run |
| `--tp-size` | `4` | Tensor parallelism across 4 GPUs |
| `--tool-call-parser` | `minimax-m2` | Enables automatic parsing of `<minimax:tool_call>` tags |
| `--reasoning-parser` | `minimax-append-think` | Enables reasoning token extraction and formatting |
| `--host` | `0.0.0.0` | Binds server to all network interfaces |
| `--trust-remote-code` | (flag) | Required to execute custom model code from HuggingFace |
| `--port` | `8000` | Server listening port for HTTP API |
| `--mem-fraction-static` | `0.85` | Allocates 85% of GPU memory for static model weights and KV cache |

### Expected Behavior

When launched successfully:
1. SGLang downloads model weights from HuggingFace (first run only, ~220GB)
2. Model shards are distributed across 4 GPUs
3. Server starts listening on `http://0.0.0.0:8000`
4. OpenAI-compatible API becomes available at `/v1/chat/completions`
5. Parsers are automatically applied to model outputs

**Sources:** [docs/sglang_deploy_guide.md:50-63]()

---

## 8-GPU Deployment Configuration

### Launch Command

The 8-GPU configuration combines tensor parallelism and expert parallelism:

```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2.5 \
    --tp-size 8 \
    --ep-size 8 \
    --tool-call-parser minimax-m2 \
    --trust-remote-code \
    --host 0.0.0.0 \
    --reasoning-parser minimax-append-think \
    --port 8000 \
    --mem-fraction-static 0.85
```

### Key Differences from 4-GPU Configuration

| Aspect | 4-GPU | 8-GPU |
|--------|-------|-------|
| `--tp-size` | 4 | 8 |
| `--ep-size` | Not used | 8 (MoE expert distribution) |
| KV Cache Capacity | ~400K tokens | ~3M tokens |
| Throughput | Lower | Higher |
| MoE Efficiency | Standard | Optimized |

### Expert Parallelism Benefits

The `--ep-size 8` parameter enables MoE expert parallelism, which:
- Distributes the 8 experts in MiniMax-M2.5's MoE layers across 8 GPUs
- Reduces per-GPU memory pressure for expert weights
- Improves throughput by parallelizing expert computations
- Essential for maximizing 8-GPU configuration efficiency

**Sources:** [docs/sglang_deploy_guide.md:65-78]()

---

## Parser Configuration

### Built-in Parser Support

SGLang provides native support for MiniMax's custom output parsers through command-line flags:

```mermaid
graph LR
    subgraph "Model Output"
        RawOutput["Raw Generation<br/>with XML tags"]
    end
    
    subgraph "Parser Layer"
        ToolParser["minimax-m2<br/>Tool Call Parser"]
        ReasonParser["minimax-append-think<br/>Reasoning Parser"]
    end
    
    subgraph "Structured Output"
        ToolCalls["tool_calls Array<br/>OpenAI-compatible"]
        ThinkContent["Reasoning Content<br/>Separated from response"]
    end
    
    RawOutput -->|"<minimax:tool_call>"| ToolParser
    RawOutput -->|"<minimax:think>"| ReasonParser
    
    ToolParser --> ToolCalls
    ReasonParser --> ThinkContent
```

**Diagram: SGLang Parser Pipeline**

### Tool Call Parser

**Flag:** `--tool-call-parser minimax-m2`

Automatically extracts tool calls from model output that contains `<minimax:tool_call>` XML tags. The parser:
- Identifies tool call boundaries in raw output
- Extracts function names and arguments
- Converts to OpenAI-compatible `tool_calls` array in API response
- Removes XML tags from visible content

For details on tool call format and usage, see [Tool Definition Format](#7.1) and [Automatic Tool Call Parsing](#7.2).

### Reasoning Parser

**Flag:** `--reasoning-parser minimax-append-think`

Processes reasoning tokens enclosed in `<minimax:think>` tags. The parser:
- Separates reasoning content from final response
- Can be configured to include or exclude reasoning in output
- Useful for observing model's chain-of-thought process

**Sources:** [docs/sglang_deploy_guide.md:54-78]()

---

## Testing Deployment

### Basic Health Check

After starting the SGLang server, verify it is running correctly with a simple curl request:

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

### Expected Response Structure

A successful response follows the OpenAI Chat Completion format:

```json
{
  "id": "chatcmpl-...",
  "object": "chat.completion",
  "created": 1234567890,
  "model": "MiniMaxAI/MiniMax-M2.5",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "The Los Angeles Dodgers won the World Series in 2020..."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 25,
    "completion_tokens": 15,
    "total_tokens": 40
  }
}
```

### Testing Tool Calls

To verify the `minimax-m2` parser is working, send a request with tools defined:

```bash
curl http://localhost:8000/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
        "model": "MiniMaxAI/MiniMax-M2.5",
        "messages": [
            {"role": "user", "content": [{"type": "text", "text": "What is the weather in San Francisco?"}]}
        ],
        "tools": [
            {
                "type": "function",
                "function": {
                    "name": "get_weather",
                    "description": "Get weather information",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "location": {"type": "string"}
                        },
                        "required": ["location"]
                    }
                }
            }
        ]
    }'
```

If the parser is functioning correctly, the response will include a `tool_calls` array instead of text content. For more details, see [Automatic Tool Call Parsing](#7.2).

**Sources:** [docs/sglang_deploy_guide.md:80-94]()

---

## Request Flow Through SGLang

```mermaid
sequenceDiagram
    participant Client
    participant SGLangAPI as "SGLang API<br/>/v1/chat/completions"
    participant Router as "Request Router"
    participant KVCache as "KV Cache Manager"
    participant ModelTP as "Model (TP distributed)"
    participant ToolParser as "minimax-m2 Parser"
    participant ReasonParser as "minimax-append-think Parser"
    
    Client->>SGLangAPI: POST /v1/chat/completions<br/>{messages, tools}
    SGLangAPI->>Router: Route request
    Router->>KVCache: Allocate KV Cache<br/>(mem-fraction-static 0.85)
    KVCache-->>Router: Cache slots allocated
    
    Router->>ModelTP: Forward to model<br/>(tp-size N GPUs)
    ModelTP->>ModelTP: Generate tokens<br/>across GPU shards
    ModelTP-->>Router: Raw output with<br/><minimax:tool_call> tags
    
    Router->>ToolParser: Parse tool calls
    ToolParser-->>Router: Structured tool_calls array
    
    Router->>ReasonParser: Extract reasoning
    ReasonParser-->>Router: Separated think content
    
    Router->>SGLangAPI: Formatted response
    SGLangAPI-->>Client: OpenAI-compatible JSON<br/>{choices, tool_calls, usage}
```

**Diagram: Request Processing Pipeline in SGLang**

This sequence diagram shows how a request flows through SGLang components, from API reception through model execution and parser application.

**Sources:** [docs/sglang_deploy_guide.md:54-94]()

---

## Common Issues and Troubleshooting

### Version Compatibility Error

**Error message:**
```
MiniMax-M2 model is not currently supported
```

**Solution:**
Upgrade SGLang to version >= v0.5.4.post1:

```bash
pip install --upgrade sglang
```

Earlier versions do not include the `minimax-m2` tool call parser.

### HuggingFace Network Issues

**Symptom:** Model download fails or times out during first launch.

**Solution:**
Configure HuggingFace mirror endpoint before launching:

```bash
export HF_ENDPOINT=https://hf-mirror.com
python -m sglang.launch_server ...
```

### Trust Remote Code Error

**Error message:**
```
Cannot load model without trust_remote_code=True
```

**Solution:**
Ensure `--trust-remote-code` flag is included in launch command. This flag is required because MiniMax models include custom modeling code.

### Out of Memory (OOM) Errors

**Symptom:** Server crashes with CUDA out of memory errors.

**Solutions:**
1. Reduce `--mem-fraction-static` from 0.85 to 0.75 or 0.70
2. Ensure GPU configuration matches requirements (4x 96GB or 8x 144GB)
3. Check for other processes using GPU memory
4. Verify model weights are being correctly sharded across all GPUs

For additional troubleshooting guidance, see [Deployment Troubleshooting](#6.6).

**Sources:** [docs/sglang_deploy_guide.md:96-109](), [docs/sglang_deploy_guide_cn.md:98-108]()

---

## Getting Support

If you encounter issues not covered in this guide:

- **Email:** Contact technical support at [model@minimax.io](mailto:model@minimax.io)
- **GitHub:** Submit an issue at [github.com/MiniMax-AI](https://github.com/MiniMax-AI)
- **Documentation:** Review SGLang's official documentation for infrastructure-specific issues

When reporting issues, include:
- SGLang version (`pip show sglang`)
- GPU configuration and CUDA version
- Full launch command used
- Complete error messages and stack traces

**Sources:** [docs/sglang_deploy_guide.md:102-110]()

---

## Summary

SGLang deployment provides:
- **High Performance:** Optimized serving throughput and memory management
- **Automatic Parsing:** Built-in support for `minimax-m2` and `minimax-append-think` parsers
- **Flexible Scaling:** 4-GPU or 8-GPU configurations with TP and EP parallelism
- **API Compatibility:** OpenAI-compatible endpoints for easy integration
- **Production Ready:** Robust batch processing and KV cache management

For next steps:
- Learn about tool calling: [Tool Calling](#7)
- Compare with vLLM: [vLLM Deployment](#6.3)
- Configure hardware: [Hardware Requirements and Configuration](#6.5)

**Sources:** [docs/sglang_deploy_guide.md:1-111]()

---

# Page: vLLM Deployment

# vLLM Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)
- [docs/vllm_deploy_guide_cn.md](docs/vllm_deploy_guide_cn.md)

</details>



This page provides a complete guide to deploying MiniMax-M2.5 models using vLLM, a high-performance inference engine designed for large language model serving. vLLM offers excellent throughput, efficient memory management, and intelligent batch request processing.

For comparisons with other deployment methods, see [Choosing a Deployment Method](#6.1). For hardware planning details, see [Hardware Requirements and Configuration](#6.5). For tool calling implementation with vLLM's automatic parsing, see [Automatic Tool Call Parsing](#7.2).

**Scope**: This document covers vLLM-specific deployment including environment setup, GPU configurations, parallelism strategies, parser configuration, and vLLM-specific troubleshooting. General deployment issues are covered in [Deployment Troubleshooting](#6.6).

---

## Applicable Models

vLLM deployment supports the following MiniMax models with identical configuration:

| Model | HuggingFace ID |
|-------|----------------|
| MiniMax-M2.5 | `MiniMaxAI/MiniMax-M2.5` |
| MiniMax-M2.1 | `MiniMaxAI/MiniMax-M2.1` |
| MiniMax-M2 | `MiniMaxAI/MiniMax-M2` |

The deployment commands are identical across models; only the model identifier changes.

**Sources**: [docs/vllm_deploy_guide.md:7-15]()

---

## System Requirements

### Operating System and Python

- **OS**: Linux (required)
- **Python**: 3.9 - 3.12
- **GPU Compute Capability**: 7.0 or higher

### Memory Requirements

| Component | Memory Required |
|-----------|----------------|
| Model Weights | 220 GB |
| KV Cache (per 1M context tokens) | 240 GB |

### Recommended GPU Configurations

| Configuration | Total KV Cache Capacity | Notes |
|--------------|------------------------|-------|
| 96GB × 4 GPUs | 400K tokens (aggregate) | Suitable for moderate concurrency |
| 144GB × 8 GPUs | 3M tokens (aggregate) | High concurrency support |

> **Important**: The values represent total aggregate KV Cache capacity across all concurrent requests. The maximum single sequence length remains **196K tokens**.

**Sources**: [docs/vllm_deploy_guide.md:17-36]()

---

## Installation and Environment Setup

### Creating a Virtual Environment

Use a virtual environment to avoid dependency conflicts. The guide recommends `uv`, but `venv` or `conda` work equivalently:

```bash
uv venv
source .venv/bin/activate
uv pip install vllm --torch-backend=auto
```

The `--torch-backend=auto` flag enables automatic detection of the appropriate PyTorch CUDA backend.

**Sources**: [docs/vllm_deploy_guide.md:37-47]()

---

## Deployment Architecture

### vLLM Service Architecture

```mermaid
graph TB
    subgraph "vLLM Server Process"
        ServeCmd["vllm serve<br/>MiniMaxAI/MiniMax-M2.5"]
        
        subgraph "Configuration Flags"
            TrustRemote["--trust-remote-code"]
            TensorParallel["--tensor-parallel-size"]
            ExpertParallel["--enable_expert_parallel"]
            ToolParser["--tool-call-parser minimax_m2"]
            ReasoningParser["--reasoning-parser minimax_m2_append_think"]
            AutoTool["--enable-auto-tool-choice"]
            CudaGraph["--compilation-config"]
        end
        
        subgraph "Parallelism Layer"
            TPWorkers["Tensor Parallel Workers<br/>(4 or 8 GPUs)"]
            EPWorkers["Expert Parallel Workers<br/>(8 GPUs only)"]
        end
        
        subgraph "Model Components"
            Weights["Model Weights<br/>(220GB, sharded)"]
            KVCache["KV Cache<br/>(distributed across GPUs)"]
            MoEExperts["MoE Expert Layers<br/>(parallelized when EP enabled)"]
        end
        
        subgraph "Parser Layer"
            MinimaxM2Parser["minimax_m2 parser<br/>(tool calls)"]
            AppendThinkParser["minimax_m2_append_think<br/>(reasoning)"]
        end
    end
    
    subgraph "Client Access"
        OpenAIAPI["OpenAI-compatible API<br/>localhost:8000/v1/chat/completions"]
    end
    
    ServeCmd --> TrustRemote
    ServeCmd --> TensorParallel
    ServeCmd --> ExpertParallel
    ServeCmd --> ToolParser
    ServeCmd --> ReasoningParser
    ServeCmd --> AutoTool
    ServeCmd --> CudaGraph
    
    TensorParallel --> TPWorkers
    ExpertParallel --> EPWorkers
    
    TPWorkers --> Weights
    TPWorkers --> KVCache
    EPWorkers --> MoEExperts
    
    ToolParser --> MinimaxM2Parser
    ReasoningParser --> AppendThinkParser
    
    ServeCmd --> OpenAIAPI
    MinimaxM2Parser --> OpenAIAPI
    AppendThinkParser --> OpenAIAPI
```

**Sources**: [docs/vllm_deploy_guide.md:51-69](), [docs/vllm_deploy_guide.md:54-59]()

---

## GPU Configuration Strategies

### 4-GPU Configuration

The 4-GPU configuration uses **tensor parallelism** to distribute model layers across GPUs:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2.5 --trust-remote-code \
    --tensor-parallel-size 4 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

**Key parameters**:
- `SAFETENSORS_FAST_GPU=1`: Environment variable for faster weight loading
- `--tensor-parallel-size 4`: Shard model across 4 GPUs
- No `--enable_expert_parallel`: MoE experts replicated on each GPU

**Sources**: [docs/vllm_deploy_guide.md:51-59]()

### 8-GPU Configuration

The 8-GPU configuration combines **tensor parallelism** with **expert parallelism** for MoE layers:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2.5 --trust-remote-code \
    --enable_expert_parallel --tensor-parallel-size 8 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think
```

**Key differences from 4-GPU**:
- `--enable_expert_parallel`: Distributes MoE experts across GPUs
- `--tensor-parallel-size 8`: Shard base model across 8 GPUs

**Sources**: [docs/vllm_deploy_guide.md:61-69]()

### Parallelism Strategy Comparison

```mermaid
graph LR
    subgraph "4-GPU Configuration"
        TP4["Tensor Parallelism<br/>--tensor-parallel-size 4"]
        GPU1_4["GPU 0: Model Shard 1<br/>+ All Experts"]
        GPU2_4["GPU 1: Model Shard 2<br/>+ All Experts"]
        GPU3_4["GPU 2: Model Shard 3<br/>+ All Experts"]
        GPU4_4["GPU 3: Model Shard 4<br/>+ All Experts"]
        
        TP4 --> GPU1_4
        TP4 --> GPU2_4
        TP4 --> GPU3_4
        TP4 --> GPU4_4
    end
    
    subgraph "8-GPU Configuration"
        TP8["Tensor Parallelism<br/>--tensor-parallel-size 8"]
        EP["Expert Parallelism<br/>--enable_expert_parallel"]
        
        GPU1_8["GPU 0: Model Shard 1<br/>+ Expert Subset A"]
        GPU2_8["GPU 1: Model Shard 2<br/>+ Expert Subset B"]
        GPU3_8["GPU 2: Model Shard 3<br/>+ Expert Subset C"]
        GPU4_8["GPU 3: Model Shard 4<br/>+ Expert Subset D"]
        GPU5_8["GPU 4: Model Shard 5<br/>+ Expert Subset E"]
        GPU6_8["GPU 5: Model Shard 6<br/>+ Expert Subset F"]
        GPU7_8["GPU 6: Model Shard 7<br/>+ Expert Subset G"]
        GPU8_8["GPU 7: Model Shard 8<br/>+ Expert Subset H"]
        
        TP8 --> GPU1_8
        TP8 --> GPU2_8
        TP8 --> GPU3_8
        TP8 --> GPU4_8
        TP8 --> GPU5_8
        TP8 --> GPU6_8
        TP8 --> GPU7_8
        TP8 --> GPU8_8
        
        EP --> GPU1_8
        EP --> GPU2_8
        EP --> GPU3_8
        EP --> GPU4_8
        EP --> GPU5_8
        EP --> GPU6_8
        EP --> GPU7_8
        EP --> GPU8_8
    end
```

**Sources**: [docs/vllm_deploy_guide.md:54-69]()

---

## Parser Configuration

vLLM includes built-in parsers for MiniMax-M2.5's specialized output formats, enabling automatic tool call extraction and reasoning trace parsing.

### Parser Flags

| Flag | Value | Purpose |
|------|-------|---------|
| `--tool-call-parser` | `minimax_m2` | Parses `<minimax:tool_call>` XML tags into structured tool calls |
| `--reasoning-parser` | `minimax_m2_append_think` | Extracts reasoning traces from model output |
| `--enable-auto-tool-choice` | (flag only) | Enables automatic tool selection in chat completions |

### Parser Integration Flow

```mermaid
graph TB
    UserRequest["Client Request<br/>(with tools defined)"]
    vLLMServer["vLLM Server<br/>--enable-auto-tool-choice"]
    ModelGen["Model Generation<br/>produces XML output"]
    
    subgraph "Automatic Parsing"
        ToolParser["minimax_m2 parser<br/>--tool-call-parser"]
        ReasoningParser["minimax_m2_append_think<br/>--reasoning-parser"]
    end
    
    ParsedOutput["Parsed Output<br/>(OpenAI-compatible format)"]
    ToolCalls["tool_calls array<br/>(if tools invoked)"]
    Content["content string<br/>(text response)"]
    
    UserRequest --> vLLMServer
    vLLMServer --> ModelGen
    
    ModelGen -->|"XML: &lt;minimax:tool_call&gt;"| ToolParser
    ModelGen -->|"reasoning traces"| ReasoningParser
    
    ToolParser --> ToolCalls
    ReasoningParser --> Content
    
    ToolCalls --> ParsedOutput
    Content --> ParsedOutput
    
    ParsedOutput --> UserRequest
```

**Sources**: [docs/vllm_deploy_guide.md:57-58](), [docs/vllm_deploy_guide.md:67-68]()

---

## Testing the Deployment

### Basic Health Check

After starting the vLLM server, test the OpenAI-compatible endpoint:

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

Expected response structure:
```json
{
  "id": "...",
  "object": "chat.completion",
  "created": ...,
  "model": "MiniMaxAI/MiniMax-M2.5",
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

**Sources**: [docs/vllm_deploy_guide.md:71-85]()

---

## Configuration Parameters Reference

### Core Startup Parameters

| Parameter | Required | Description |
|-----------|----------|-------------|
| Model identifier | Yes | `MiniMaxAI/MiniMax-M2.5` or other supported model |
| `--trust-remote-code` | Yes | Allows execution of model-specific code from HuggingFace |
| `--tensor-parallel-size` | Yes | Number of GPUs for tensor parallelism (4 or 8) |
| `--enable_expert_parallel` | No | Enable for 8-GPU MoE expert distribution |
| `--enable-auto-tool-choice` | Recommended | Automatic tool selection support |
| `--tool-call-parser` | Recommended | Parser type: `minimax_m2` |
| `--reasoning-parser` | Recommended | Parser type: `minimax_m2_append_think` |

### Environment Variables

| Variable | Purpose | Recommended Value |
|----------|---------|-------------------|
| `SAFETENSORS_FAST_GPU` | Accelerate weight loading | `1` |
| `HF_ENDPOINT` | HuggingFace mirror (China) | `https://hf-mirror.com` |

**Sources**: [docs/vllm_deploy_guide.md:54-69](), [docs/vllm_deploy_guide_cn.md:89-95]()

---

## Troubleshooting

### Version Compatibility Issues

**Error**: `MiniMax-M2 model is not currently supported`

**Cause**: Outdated vLLM version lacks MiniMax model support.

**Solution**: Upgrade vLLM to the latest version:
```bash
uv pip install --upgrade vllm
```

**Sources**: [docs/vllm_deploy_guide.md:89-92]()

### CUDA Memory Access Errors

**Error**: `torch.AcceleratorError: CUDA error: an illegal memory access was encountered`

**Cause**: CUDA graph compilation issues with default settings.

**Solution**: Add the `--compilation-config` flag with piecewise CUDA graph mode:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2.5 --trust-remote-code \
    --enable_expert_parallel --tensor-parallel-size 8 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think \
    --compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"
```

**Technical details**: The `PIECEWISE` mode breaks CUDA graphs into smaller segments, avoiding memory access violations in certain GPU configurations.

**Sources**: [docs/vllm_deploy_guide.md:93-103]()

### Garbled Output

**Error**: Model output contains corrupted or nonsensical text.

**Cause**: Known issue in vLLM versions before commit `cf3eacfe58fa9e745c2854782ada884a9f992cf7`.

**Solution**: Upgrade to vLLM nightly or ensure version is after the specified commit:
```bash
uv pip install git+https://github.com/vllm-project/vllm.git@main
```

**Sources**: [docs/vllm_deploy_guide.md:105-108]()

### Network Issues (China Region)

**Error**: Slow or failed HuggingFace model downloads.

**Solution**: Configure HuggingFace mirror:
```bash
export HF_ENDPOINT=https://hf-mirror.com
```

Apply before starting vLLM server.

**Sources**: [docs/vllm_deploy_guide_cn.md:89-95]()

---

## Advanced Configuration

### CUDA Graph Optimization Modes

vLLM supports multiple CUDA graph modes via `--compilation-config`:

| Mode | Description | Use Case |
|------|-------------|----------|
| `FULL` | Single monolithic CUDA graph (default) | Maximum performance on compatible hardware |
| `PIECEWISE` | Segmented CUDA graphs | Compatibility with memory-sensitive GPUs |
| `DISABLED` | No CUDA graph compilation | Debugging or unsupported GPUs |

Configuration syntax:
```bash
--compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"
```

**Sources**: [docs/vllm_deploy_guide.md:94-103]()

### Model Download and Caching

vLLM automatically downloads models from HuggingFace on first run. Downloaded weights are cached in:
- Default: `~/.cache/huggingface/hub/`
- Override with: `HF_HOME` environment variable

For air-gapped deployments, pre-download models:
```bash
huggingface-cli download MiniMaxAI/MiniMax-M2.5
```

**Sources**: [docs/vllm_deploy_guide.md:49]()

---

## Performance Considerations

### Memory Allocation Strategy

vLLM dynamically allocates GPU memory for KV cache based on available VRAM after loading model weights:

```
Available KV Cache = Total GPU Memory - Model Weights (220GB) - Overhead
```

For 4× 96GB GPUs:
```
(4 × 96GB) - 220GB ≈ 164GB available
164GB / 240GB per 1M tokens ≈ 683K tokens total capacity
```

Actual capacity may be lower due to memory fragmentation and vLLM overhead.

**Sources**: [docs/vllm_deploy_guide.md:27-35]()

### Throughput vs Latency Trade-offs

| Configuration | Throughput | First Token Latency | Best For |
|--------------|------------|---------------------|----------|
| 4-GPU (TP=4) | Moderate | Lower | Single-user, low-latency |
| 8-GPU (TP=8, EP enabled) | High | Moderate | Multi-user, high concurrency |

Expert parallelism (`--enable_expert_parallel`) increases aggregate throughput by distributing MoE computation but adds communication overhead.

**Sources**: [docs/vllm_deploy_guide.md:30-35]()

---

## Integration with Tool Calling

vLLM's automatic parser support integrates seamlessly with MiniMax-M2.5's tool calling capabilities. When configured with `--tool-call-parser minimax_m2`, vLLM:

1. Accepts tool definitions in OpenAI format via API
2. Converts tools to internal XML format for the model
3. Parses model's `<minimax:tool_call>` output automatically
4. Returns structured `tool_calls` array to client

For complete tool calling workflows and examples, see [Automatic Tool Call Parsing](#7.2) and [Tool Calling](#7).

**Sources**: [docs/vllm_deploy_guide.md:57-58]()

---

## Support and Additional Resources

For deployment issues:
- Email: [model@minimax.io](mailto:model@minimax.io)
- GitHub Issues: [MiniMax-AI Organization](https://github.com/MiniMax-AI)
- Official vLLM documentation: [https://docs.vllm.ai/](https://docs.vllm.ai/)

For general deployment troubleshooting across all engines, see [Deployment Troubleshooting](#6.6).

**Sources**: [docs/vllm_deploy_guide.md:109-117]()

---

# Page: Transformers Deployment

# Transformers Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformers_deploy_guide.md](docs/transformers_deploy_guide.md)
- [docs/transformers_deploy_guide_cn.md](docs/transformers_deploy_guide_cn.md)

</details>



## Purpose and Scope

This document provides a complete guide to deploying MiniMax-M2.5 models using the Hugging Face Transformers library for direct inference. This deployment method offers the most control over model loading and generation parameters but requires manual implementation of tool call parsing, unlike SGLang and vLLM which provide built-in parser support.

For choosing between deployment methods, see [Choosing a Deployment Method](#6.1). For SGLang or vLLM deployments with automatic parser support, see [SGLang Deployment](#6.2) and [vLLM Deployment](#6.3). For tool calling implementation details, see [Tool Calling](#7).

---

## Deployment Architecture Overview

Transformers deployment provides direct access to the model through the Hugging Face ecosystem, bypassing inference server abstractions. This approach is suitable for research, experimentation, and scenarios requiring fine-grained control over model behavior.

```mermaid
graph TB
    subgraph "Application Layer"
        UserCode["User Application Code"]
    end
    
    subgraph "Transformers Library Components"
        AutoModel["AutoModelForCausalLM<br/>from_pretrained()"]
        AutoTok["AutoTokenizer<br/>from_pretrained()"]
        GenConfig["GenerationConfig<br/>model.generation_config"]
        ChatTemplate["apply_chat_template()"]
        Generate["model.generate()"]
        Decode["tokenizer.batch_decode()"]
    end
    
    subgraph "Model Artifacts"
        HFHub["HuggingFace Hub<br/>MiniMaxAI/MiniMax-M2.5"]
        Weights["Model Weights<br/>220 GB"]
        TokenizerFiles["Tokenizer Files<br/>vocab, special tokens"]
        ConfigFiles["Config Files<br/>generation_config.json"]
    end
    
    subgraph "Manual Processing Layer"
        ParseTools["parse_tool_calls()<br/>Manual XML parsing"]
        ExtractName["extract_name()"]
        ConvertParam["convert_param_value()"]
    end
    
    subgraph "Execution"
        DeviceMap["device_map='auto'<br/>Multi-GPU allocation"]
        CUDAExec["CUDA Execution<br/>GPU compute"]
    end
    
    UserCode --> AutoModel
    UserCode --> AutoTok
    
    AutoModel --> HFHub
    AutoTok --> HFHub
    
    HFHub --> Weights
    HFHub --> TokenizerFiles
    HFHub --> ConfigFiles
    
    Weights --> DeviceMap
    DeviceMap --> CUDAExec
    
    AutoTok --> ChatTemplate
    ChatTemplate --> Generate
    AutoModel --> Generate
    GenConfig --> Generate
    
    Generate --> Decode
    Decode --> ParseTools
    
    ParseTools --> ExtractName
    ParseTools --> ConvertParam
    
    style AutoModel fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ParseTools fill:#f9f9f9,stroke:#333,stroke-width:2px
    style HFHub fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Deployment Flow**: The application imports Transformers classes directly, loads the model from HuggingFace Hub with automatic device mapping, applies chat templates via the tokenizer, generates responses using the model's generation configuration, and manually parses tool calls from decoded output. Unlike SGLang/vLLM, there is no inference server layer.

**Sources**: [docs/transformers_deploy_guide.md:1-93]()

---

## System Requirements

### Software Requirements

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux |
| Python Version | 3.9 - 3.12 |
| Transformers Version | 4.57.1 |
| Additional Dependencies | torch, accelerate |

### Hardware Requirements

| Resource | Specification |
|----------|---------------|
| GPU Compute Capability | 7.0 or higher |
| GPU Memory (Weights) | 220 GB total |
| GPU Configuration | Multi-GPU with automatic device mapping |

The model uses `device_map="auto"` [docs/transformers_deploy_guide.md:49]() to automatically distribute model layers across available GPUs based on memory capacity. For detailed memory calculations and hardware configurations, see [Hardware Requirements and Configuration](#6.5).

**Sources**: [docs/transformers_deploy_guide.md:15-28]()

---

## Environment Setup

### Virtual Environment Creation

It is strongly recommended to use a fresh Python virtual environment to avoid dependency conflicts. Supported environment managers include venv, conda, and uv.

```bash
# Using uv (recommended)
uv pip install transformers==4.57.1 torch accelerate --torch-backend=auto
```

The `--torch-backend=auto` flag automatically selects the appropriate PyTorch backend based on available hardware.

### HuggingFace Configuration

For users experiencing network connectivity issues to HuggingFace Hub:

```bash
export HF_ENDPOINT=https://hf-mirror.com
```

This environment variable redirects HuggingFace Hub requests to a mirror endpoint, which is particularly useful for users in regions with restricted access to the main hub.

**Sources**: [docs/transformers_deploy_guide.md:30-37](), [docs/transformers_deploy_guide.md:71-77]()

---

## Model and Tokenizer Loading

### Loading Process

```mermaid
graph LR
    subgraph "Initialization"
        ModelPath["MODEL_PATH<br/>'MiniMaxAI/MiniMax-M2.5'"]
    end
    
    subgraph "Model Loading"
        FromPretrained["AutoModelForCausalLM<br/>.from_pretrained()"]
        DeviceMapParam["device_map='auto'"]
        TrustRemote["trust_remote_code=True"]
        ModelObj["model object<br/>distributed across GPUs"]
    end
    
    subgraph "Tokenizer Loading"
        TokFromPretrained["AutoTokenizer<br/>.from_pretrained()"]
        TokObj["tokenizer object"]
    end
    
    subgraph "Configuration Access"
        GenConfigAccess["model.generation_config"]
        Parsers["Built-in parsers:<br/>minimax-m2<br/>minimax-append-think"]
    end
    
    ModelPath --> FromPretrained
    DeviceMapParam --> FromPretrained
    TrustRemote --> FromPretrained
    FromPretrained --> ModelObj
    
    ModelPath --> TokFromPretrained
    TokFromPretrained --> TokObj
    
    ModelObj --> GenConfigAccess
    GenConfigAccess --> Parsers
    
    style FromPretrained fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TrustRemote fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Code Implementation

[docs/transformers_deploy_guide.md:41-52]() demonstrates the loading process:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig
import torch

MODEL_PATH = "MiniMaxAI/MiniMax-M2.5"

model = AutoModelForCausalLM.from_pretrained(
    MODEL_PATH,
    device_map="auto",
    trust_remote_code=True,
)
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
```

### Critical Parameters

| Parameter | Purpose |
|-----------|---------|
| `device_map="auto"` | Automatically distributes model layers across available GPUs based on memory capacity |
| `trust_remote_code=True` | Required to execute custom modeling code from the model repository |

The `trust_remote_code=True` parameter is mandatory. Omitting it results in the error: "MiniMax-M2 model is not currently supported" [docs/transformers_deploy_guide.md:79-81]().

### Applicable Models

This deployment process applies to all MiniMax model variants:
- `MiniMaxAI/MiniMax-M2.5`
- `MiniMaxAI/MiniMax-M2.1`
- `MiniMaxAI/MiniMax-M2`

Only the `MODEL_PATH` string needs to be changed [docs/transformers_deploy_guide.md:5-13]().

**Sources**: [docs/transformers_deploy_guide.md:41-67](), [docs/transformers_deploy_guide.md:5-13]()

---

## Generation Process

### Message Format and Chat Template Application

The tokenizer's `apply_chat_template()` method converts conversational messages into model input tokens:

```mermaid
graph LR
    subgraph "Input Format"
        Messages["messages list<br/>role + content objects"]
        UserMsg["role: 'user'"]
        AssistantMsg["role: 'assistant'"]
        ContentObj["content: list of dicts<br/>type: 'text'"]
    end
    
    subgraph "Template Application"
        ApplyChatTemplate["tokenizer.apply_chat_template()"]
        ReturnTensors["return_tensors='pt'"]
        AddGenPrompt["add_generation_prompt=True"]
    end
    
    subgraph "Model Inputs"
        ModelInputs["model_inputs<br/>PyTorch tensor"]
        ToCUDA[".to('cuda')"]
        CUDAInputs["GPU-resident tensors"]
    end
    
    Messages --> ApplyChatTemplate
    UserMsg --> Messages
    AssistantMsg --> Messages
    ContentObj --> Messages
    
    ApplyChatTemplate --> ReturnTensors
    ReturnTensors --> AddGenPrompt
    AddGenPrompt --> ModelInputs
    
    ModelInputs --> ToCUDA
    ToCUDA --> CUDAInputs
    
    style ApplyChatTemplate fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Example message structure from [docs/transformers_deploy_guide.md:54-58]():

```python
messages = [
    {"role": "user", "content": [{"type": "text", "text": "What is your favourite condiment?"}]},
    {"role": "assistant", "content": [{"type": "text", "text": "Well, I'm quite partial to..."}]},
    {"role": "user", "content": [{"type": "text", "text": "Do you have mayonnaise recipes?"}]}
]

model_inputs = tokenizer.apply_chat_template(
    messages, 
    return_tensors="pt", 
    add_generation_prompt=True
).to("cuda")
```

### Generation and Decoding

```mermaid
graph TB
    subgraph "Generation Parameters"
        ModelInputs["model_inputs<br/>tokenized conversation"]
        MaxNewTokens["max_new_tokens=100"]
        GenConfig["generation_config=<br/>model.generation_config"]
    end
    
    subgraph "Generation Execution"
        GenerateMethod["model.generate()"]
        GeneratedIds["generated_ids<br/>output token IDs"]
    end
    
    subgraph "Decoding"
        BatchDecode["tokenizer.batch_decode()"]
        RawResponse["response string<br/>includes special tokens"]
    end
    
    subgraph "Parsing Decision"
        HasToolCalls{"Contains<br/><minimax:tool_call>?"}
        ManualParse["Manual parsing required<br/>parse_tool_calls()"]
        DirectUse["Direct text response"]
    end
    
    ModelInputs --> GenerateMethod
    MaxNewTokens --> GenerateMethod
    GenConfig --> GenerateMethod
    
    GenerateMethod --> GeneratedIds
    GeneratedIds --> BatchDecode
    BatchDecode --> RawResponse
    
    RawResponse --> HasToolCalls
    HasToolCalls -->|Yes| ManualParse
    HasToolCalls -->|No| DirectUse
    
    style GenerateMethod fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ManualParse fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Code from [docs/transformers_deploy_guide.md:60-66]():

```python
generated_ids = model.generate(
    model_inputs, 
    max_new_tokens=100, 
    generation_config=model.generation_config
)

response = tokenizer.batch_decode(generated_ids)[0]
```

### Generation Configuration

The `model.generation_config` object contains parser specifications and generation parameters. This configuration is loaded automatically from the model repository and includes definitions for:
- `minimax-m2` parser for tool calling
- `minimax-append-think` parser for reasoning tokens

Unlike SGLang and vLLM deployments, these parsers are **not automatically applied** in Transformers. The user must manually extract and parse tool calls from the decoded string output.

**Sources**: [docs/transformers_deploy_guide.md:54-66]()

---

## Manual Tool Call Parsing Requirement

### Comparison with Other Deployment Methods

```mermaid
graph TB
    subgraph "Transformers Deployment"
        TransGen["model.generate()"]
        TransDecode["tokenizer.batch_decode()"]
        RawString["Raw string output<br/>with XML tags"]
        ManualParser["parse_tool_calls()<br/>User implements"]
        ParsedTools["Parsed tool calls"]
    end
    
    subgraph "SGLang/vLLM Deployment"
        SGLGen["generate() API call"]
        AutoParser["Automatic parser<br/>Built-in support"]
        DirectToolCalls["tool_calls object<br/>Already parsed"]
    end
    
    subgraph "Shared Components"
        ToolDef["Tool definitions<br/>JSON Schema"]
        FuncExec["Function execution"]
        FinalResponse["Final response"]
    end
    
    TransGen --> TransDecode
    TransDecode --> RawString
    RawString --> ManualParser
    ManualParser --> ParsedTools
    
    SGLGen --> AutoParser
    AutoParser --> DirectToolCalls
    
    ParsedTools --> FuncExec
    DirectToolCalls --> FuncExec
    
    ToolDef --> TransGen
    ToolDef --> SGLGen
    
    FuncExec --> FinalResponse
    
    style ManualParser fill:#f9f9f9,stroke:#333,stroke-width:2px
    style AutoParser fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Distinction**: Transformers requires manual implementation of the parsing logic that SGLang and vLLM provide automatically. The model still generates tool calls in the same XML format (`<minimax:tool_call>` tags), but the user must extract and parse them from the decoded string.

### Manual Parsing Implementation

For Transformers deployments, implement tool call parsing using the patterns described in [Manual Tool Call Parsing](#7.3):

1. **Detect tool call tags**: Search for `<minimax:tool_call>` in the decoded response string
2. **Extract XML content**: Parse the XML structure containing tool name and arguments
3. **Type conversion**: Convert string parameter values to appropriate Python types
4. **Function mapping**: Map parsed tool calls to executable functions

Example parsing pattern:

```python
def parse_tool_calls(response_text):
    """Extract tool calls from model output"""
    # Search for <minimax:tool_call> tags in response_text
    # Parse XML content
    # Convert parameter types
    # Return structured tool call objects
    pass
```

### When Automatic Parsing is Available

For deployments requiring automatic tool call parsing without manual implementation:
- Use SGLang deployment: see [SGLang Deployment](#6.2)
- Use vLLM deployment: see [vLLM Deployment](#6.3)
- Use cloud API: see [API Platform](#5)

Both SGLang and vLLM integrate the `minimax-m2` parser directly into their generation pipelines, providing parsed tool calls as structured objects without additional processing.

**Sources**: [docs/transformers_deploy_guide.md:1-93](), high-level architecture diagrams

---

## Common Issues and Troubleshooting

### HuggingFace Network Connectivity

**Symptom**: Connection timeout or failure when downloading model from HuggingFace Hub

**Solution**: Configure HuggingFace endpoint mirror before running deployment code:

```bash
export HF_ENDPOINT=https://hf-mirror.com
```

This redirects all HuggingFace Hub requests to a mirror service, bypassing connectivity restrictions [docs/transformers_deploy_guide.md:71-77]().

### Trust Remote Code Error

**Symptom**: Error message "MiniMax-M2 model is not currently supported"

**Root Cause**: The `trust_remote_code` parameter was not set or set to `False`

**Solution**: Ensure `trust_remote_code=True` in the `from_pretrained()` call:

```python
model = AutoModelForCausalLM.from_pretrained(
    MODEL_PATH,
    device_map="auto",
    trust_remote_code=True,  # Required
)
```

The MiniMax models include custom modeling code in their HuggingFace repositories. The `trust_remote_code=True` parameter grants permission to execute this code [docs/transformers_deploy_guide.md:79-81]().

### CUDA Out of Memory

**Symptom**: RuntimeError indicating insufficient GPU memory

**Causes**:
1. Insufficient total GPU memory (need 220 GB minimum)
2. Other processes consuming GPU memory
3. Incorrect device mapping

**Solutions**:
1. Verify GPU memory availability: `nvidia-smi`
2. Clear GPU cache: `torch.cuda.empty_cache()`
3. Ensure proper multi-GPU configuration for model distribution
4. See [Hardware Requirements and Configuration](#6.5) for detailed memory planning

### Version Compatibility

**Symptom**: Import errors or unexpected behavior

**Solution**: Verify exact version requirements:

```bash
pip show transformers  # Should show 4.57.1
python --version       # Should show 3.9-3.12
```

Install specific version if needed:

```bash
uv pip install transformers==4.57.1
```

### Additional Support

For issues not covered in this troubleshooting section:
- Email technical support: model@minimax.io
- Submit GitHub issue: https://github.com/MiniMax-AI
- See [Deployment Troubleshooting](#6.6) for comprehensive troubleshooting across all deployment methods

**Sources**: [docs/transformers_deploy_guide.md:69-93]()

---

## Summary

Transformers deployment provides direct access to MiniMax-M2.5 models through the Hugging Face ecosystem. This method offers maximum control and transparency but requires manual implementation of tool call parsing. The deployment process involves:

1. Setting up a Python 3.9-3.12 environment with Transformers 4.57.1
2. Loading the model with `AutoModelForCausalLM.from_pretrained()` and `trust_remote_code=True`
3. Applying chat templates via `tokenizer.apply_chat_template()`
4. Generating responses with `model.generate()` using the model's generation configuration
5. Manually parsing tool calls from decoded output when needed

For production deployments requiring automatic tool call parsing, SGLang and vLLM are recommended alternatives. For experimental work and scenarios requiring fine-grained control, Transformers provides the most direct access to model behavior.

**Sources**: [docs/transformers_deploy_guide.md:1-93]()

---

# Page: Hardware Requirements and Configuration

# Hardware Requirements and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sglang_deploy_guide.md](docs/sglang_deploy_guide.md)
- [docs/transformers_deploy_guide.md](docs/transformers_deploy_guide.md)
- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)

</details>



This page details the hardware requirements for deploying MiniMax-M2.5 locally, including GPU compute capabilities, memory calculations for model weights and KV cache, and configuration strategies for different deployment scales. For information on choosing between deployment methods (SGLang, vLLM, Transformers, KTransformers), see [Choosing a Deployment Method](#6.1). For specific deployment instructions for each engine, see [SGLang Deployment](#6.2), [vLLM Deployment](#6.3), or [Transformers Deployment](#6.4).

## GPU Compute Capability Requirements

MiniMax-M2.5 requires GPUs with compute capability 7.0 or higher. This corresponds to NVIDIA GPU architectures starting from Volta (V100) and includes:

| GPU Architecture | Compute Capability | Example GPUs |
|------------------|-------------------|--------------|
| Volta | 7.0, 7.2 | V100 |
| Turing | 7.5 | T4, RTX 2080 Ti |
| Ampere | 8.0, 8.6 | A100, A10, RTX 3090 |
| Hopper | 9.0 | H100, H200 |

The compute capability requirement is consistent across all deployment engines (SGLang, vLLM, Transformers). Older GPUs with compute capability below 7.0 (e.g., Pascal series) are not supported.

**Sources:** [docs/sglang_deploy_guide.md:23-25](), [docs/vllm_deploy_guide.md:24-26](), [docs/transformers_deploy_guide.md:23-27]()

## Memory Requirements Breakdown

### Model Weights

The MiniMax-M2.5 model requires **220 GB** of GPU memory to load the model weights. This is a fixed cost that applies regardless of which inference engine is used. The weights must be distributed across multiple GPUs using tensor parallelism or expert parallelism techniques.

**Sources:** [docs/sglang_deploy_guide.md:27](), [docs/vllm_deploy_guide.md:27](), [docs/transformers_deploy_guide.md:27]()

### KV Cache Memory

In addition to model weights, the deployment must allocate memory for Key-Value (KV) cache, which stores intermediate attention states during inference. The KV cache memory requirement scales linearly with the number of context tokens being processed.

**Memory Formula:** 240 GB per 1 million context tokens

This means:
- 1K tokens = 0.24 GB
- 10K tokens = 2.4 GB
- 100K tokens = 24 GB
- 196K tokens (max single sequence) = 47.04 GB
- 1M tokens (aggregate) = 240 GB

```mermaid
graph LR
    subgraph "Memory Components"
        Weights["Model Weights<br/>220 GB (fixed)"]
        KVCache["KV Cache<br/>240 GB per 1M tokens<br/>(variable)"]
        System["System Overhead<br/>~5-15% reserved"]
    end
    
    subgraph "Total GPU Memory"
        TotalMem["Available GPU Memory"]
    end
    
    Weights --> TotalMem
    KVCache --> TotalMem
    System --> TotalMem
```

**Diagram: Memory allocation components for MiniMax-M2.5 deployment**

**Sources:** [docs/sglang_deploy_guide.md:27](), [docs/vllm_deploy_guide.md:27]()

## Recommended Hardware Configurations

### 4-GPU Configuration (96GB per GPU)

**Hardware Specification:**
- 4x GPUs with 96GB memory each (e.g., NVIDIA H100 96GB)
- Total available memory: 384GB
- Memory after weights (220GB): 164GB
- Usable KV cache memory (with overhead): ~140GB

**Capacity:**
- Total aggregate KV Cache capacity: **400K tokens**
- Maximum single sequence length: 196K tokens
- Recommended for: Small-scale deployments, development, testing

**Deployment command example:**
```bash
--tp-size 4
--mem-fraction-static 0.85
```

The `--mem-fraction-static 0.85` parameter reserves 15% of GPU memory for system overhead and fragmentation.

**Sources:** [docs/sglang_deploy_guide.md:31-32](), [docs/sglang_deploy_guide.md:52-63](), [docs/vllm_deploy_guide.md:31-32](), [docs/vllm_deploy_guide.md:51-59]()

### 8-GPU Configuration (144GB per GPU)

**Hardware Specification:**
- 8x GPUs with 144GB memory each (e.g., NVIDIA H200 144GB)
- Total available memory: 1,152GB
- Memory after weights (220GB): 932GB
- Usable KV cache memory (with overhead): ~800GB

**Capacity:**
- Total aggregate KV Cache capacity: **up to 3M tokens**
- Maximum single sequence length: 196K tokens (unchanged)
- Recommended for: Production deployments, high-throughput serving, multi-user scenarios

**Deployment command example:**
```bash
--tp-size 8
--ep-size 8
--mem-fraction-static 0.85
```

For 8-GPU configurations, both tensor parallelism (`--tp-size 8`) and expert parallelism (`--ep-size 8`) are used to distribute the model efficiently.

**Sources:** [docs/sglang_deploy_guide.md:33-34](), [docs/sglang_deploy_guide.md:65-78](), [docs/vllm_deploy_guide.md:33-34](), [docs/vllm_deploy_guide.md:61-69]()

## Single Sequence vs Aggregate Limits

A critical distinction in understanding capacity:

**Maximum Single Sequence Length: 196K tokens**

This is the maximum context length that any individual request can contain. This limit is architectural and applies regardless of available GPU memory. No single conversation or document processing task can exceed 196K tokens.

**Aggregate KV Cache Capacity: 400K to 3M tokens**

This represents the total number of tokens that can be held in KV cache across all concurrent requests. With sufficient GPU memory, the system can serve multiple requests simultaneously whose combined context length reaches the aggregate limit.

```mermaid
graph TB
    subgraph "Single Request Limits"
        Req1["Request 1<br/>Max: 196K tokens"]
        Req2["Request 2<br/>Max: 196K tokens"]
        Req3["Request 3<br/>Max: 196K tokens"]
    end
    
    subgraph "4-GPU Configuration (400K aggregate)"
        Config4["400K Total Tokens<br/>Can handle:<br/>2x 196K requests OR<br/>4x 100K requests"]
    end
    
    subgraph "8-GPU Configuration (3M aggregate)"
        Config8["3M Total Tokens<br/>Can handle:<br/>15x 196K requests OR<br/>30x 100K requests"]
    end
    
    Req1 --> Config4
    Req2 --> Config4
    
    Req1 --> Config8
    Req2 --> Config8
    Req3 --> Config8
```

**Diagram: Single sequence limit remains constant while aggregate capacity scales with GPU memory**

### Example Scenarios

**4-GPU Configuration (400K aggregate):**
- Scenario A: 2 concurrent requests of 196K tokens each = 392K tokens (fits)
- Scenario B: 4 concurrent requests of 100K tokens each = 400K tokens (fits)
- Scenario C: 3 concurrent requests of 196K tokens each = 588K tokens (exceeds capacity)

**8-GPU Configuration (3M aggregate):**
- Scenario A: 15 concurrent requests of 196K tokens each = 2.94M tokens (fits)
- Scenario B: 30 concurrent requests of 100K tokens each = 3M tokens (fits)
- Scenario C: Multiple smaller requests totaling up to 3M tokens

**Sources:** [docs/sglang_deploy_guide.md:35](), [docs/vllm_deploy_guide.md:35]()

## Memory Allocation Strategies

### Memory Fraction Configuration

The `--mem-fraction-static` parameter (SGLang) controls how much GPU memory is allocated for KV cache. The recommended value is `0.85`, which:

- Allocates 85% of available memory (after model weights) for KV cache
- Reserves 15% for system overhead, CUDA operations, and fragmentation
- Provides headroom for memory spikes during batch processing

```mermaid
graph LR
    TotalGPU["Total GPU Memory<br/>(e.g., 96GB per GPU)"]
    
    TotalGPU --> Weights["Model Weights<br/>55GB per GPU<br/>(220GB / 4 GPUs)"]
    TotalGPU --> Available["Available Memory<br/>41GB per GPU"]
    
    Available --> KVAlloc["KV Cache Allocation<br/>85% = 34.85GB"]
    Available --> Reserved["System Reserved<br/>15% = 6.15GB"]
```

**Diagram: Memory allocation breakdown for 4-GPU configuration (96GB per GPU)**

**Sources:** [docs/sglang_deploy_guide.md:62](), [docs/sglang_deploy_guide.md:77]()

### Parallelism Strategies

**Tensor Parallelism (`--tp-size`)**
- Splits model layers across multiple GPUs
- All GPUs participate in every forward pass
- Used in both 4-GPU and 8-GPU configurations
- Example: `--tp-size 4` for 4-GPU setup

**Expert Parallelism (`--ep-size`)**
- Distributes MoE (Mixture of Experts) experts across GPUs
- Reduces per-GPU memory footprint for expert weights
- Recommended for 8-GPU configurations
- Example: `--ep-size 8` for 8-GPU setup with MoE models

```mermaid
graph TB
    subgraph "4-GPU Configuration"
        TP4["--tp-size 4<br/>Tensor parallelism only"]
        GPU1_4["GPU 0: Layers 0-N/4"]
        GPU2_4["GPU 1: Layers N/4-N/2"]
        GPU3_4["GPU 2: Layers N/2-3N/4"]
        GPU4_4["GPU 3: Layers 3N/4-N"]
        
        TP4 --> GPU1_4
        TP4 --> GPU2_4
        TP4 --> GPU3_4
        TP4 --> GPU4_4
    end
    
    subgraph "8-GPU Configuration"
        TPEP["--tp-size 8<br/>--ep-size 8<br/>Tensor + Expert parallelism"]
        GPU1_8["GPU 0: Layers + Experts subset"]
        GPU2_8["GPU 1: Layers + Experts subset"]
        GPU3_8["GPU 2: Layers + Experts subset"]
        GPU8_8["GPU 7: Layers + Experts subset"]
        
        TPEP --> GPU1_8
        TPEP --> GPU2_8
        TPEP --> GPU3_8
        TPEP --> GPU8_8
    end
```

**Diagram: Parallelism strategy differences between 4-GPU and 8-GPU configurations**

**Sources:** [docs/sglang_deploy_guide.md:56](), [docs/sglang_deploy_guide.md:70-71](), [docs/vllm_deploy_guide.md:56](), [docs/vllm_deploy_guide.md:66]()

## Capacity Planning Guidelines

### Estimating Required Configuration

Use the following formula to estimate required GPU memory:

```
Total Memory Needed = Model Weights + (Target Aggregate Tokens × 0.00024 GB/token) + System Overhead

System Overhead ≈ 15% of (Total Memory - Model Weights)
```

**Example calculation for 1M aggregate tokens:**
```
Model Weights = 220 GB
KV Cache = 1M × 0.00024 = 240 GB
Subtotal = 460 GB
System Overhead = (460 - 220) × 0.15 = 36 GB
Total Required = 496 GB

Minimum GPUs needed:
- With 96GB GPUs: 496 / 96 = 5.17 → Need 6 GPUs
- With 144GB GPUs: 496 / 144 = 3.44 → Need 4 GPUs
```

### Configuration Selection Matrix

| Use Case | Concurrent Users | Avg Context Length | Recommended Config | Aggregate Capacity |
|----------|------------------|-------------------|-------------------|-------------------|
| Development/Testing | 1-2 | 50K-100K | 4x 96GB | 400K |
| Small Production | 3-5 | 50K-100K | 4x 96GB or 4x 144GB | 400K-600K |
| Medium Production | 5-15 | 100K-150K | 8x 96GB | 1.5M |
| Large Production | 15-30 | 100K-196K | 8x 144GB | 3M |
| High-Throughput API | 30+ | 20K-50K | 8x 144GB | 3M |

### Optimization Considerations

**For High Throughput (many small requests):**
- Use 8-GPU configuration for maximum aggregate capacity
- Configure higher batch sizes in the inference engine
- Monitor GPU utilization to ensure efficient batching

**For Long Context (few large requests):**
- Ensure at least 2x the maximum single request size in aggregate capacity
- Use 4-GPU configuration if budget-constrained and serving <3 concurrent long-context requests
- Consider 8-GPU for production deployments with >3 concurrent long-context requests

**For Mixed Workloads:**
- Calculate weighted average context length
- Add 30% headroom for traffic spikes
- Use 8-GPU configuration for flexibility

**Sources:** [docs/sglang_deploy_guide.md:29-35](), [docs/vllm_deploy_guide.md:29-35]()

## Operating System and Software Requirements

### Operating System
- **Linux** is the only supported operating system for local deployment
- Windows and macOS are not supported for production deployments

### Python Version
- Python **3.9 - 3.12** (inclusive)
- Newer versions (3.13+) may not be compatible with current inference engines
- Virtual environment usage (venv, conda, uv) is strongly recommended

**Sources:** [docs/sglang_deploy_guide.md:19-21](), [docs/vllm_deploy_guide.md:19-21](), [docs/transformers_deploy_guide.md:17-21]()

## Memory Configuration Parameters Reference

| Parameter | Engine | Purpose | Recommended Value |
|-----------|--------|---------|------------------|
| `--mem-fraction-static` | SGLang | Static memory allocation fraction | 0.85 |
| `--tp-size` | SGLang, vLLM | Tensor parallelism degree | 4 or 8 |
| `--ep-size` | SGLang | Expert parallelism degree | 8 (for 8-GPU) |
| `--enable_expert_parallel` | vLLM | Enable expert parallelism | flag (for 8-GPU) |
| `--compilation-config` | vLLM | CUDA graph mode | `{"cudagraph_mode": "PIECEWISE"}` (if needed) |

**Sources:** [docs/sglang_deploy_guide.md:52-78](), [docs/vllm_deploy_guide.md:51-103]()

---

# Page: Deployment Troubleshooting

# Deployment Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sglang_deploy_guide.md](docs/sglang_deploy_guide.md)
- [docs/sglang_deploy_guide_cn.md](docs/sglang_deploy_guide_cn.md)
- [docs/transformers_deploy_guide.md](docs/transformers_deploy_guide.md)
- [docs/transformers_deploy_guide_cn.md](docs/transformers_deploy_guide_cn.md)
- [docs/vllm_deploy_guide.md](docs/vllm_deploy_guide.md)
- [docs/vllm_deploy_guide_cn.md](docs/vllm_deploy_guide_cn.md)

</details>



This page documents common deployment issues encountered when deploying MiniMax-M2.5 models locally using SGLang, vLLM, Transformers, or KTransformers engines. For deployment setup instructions, see [SGLang Deployment](#6.2), [vLLM Deployment](#6.3), and [Transformers Deployment](#6.4). For hardware configuration guidance, see [Hardware Requirements and Configuration](#6.5).

## Issue Categories and Resolution Paths

The following diagram maps common error symptoms to their root causes and resolution steps:

```mermaid
graph TB
    Start["Deployment Issue"]
    
    Start --> Category{Error Category?}
    
    Category -->|Download fails| Network["Network/Download Issues"]
    Category -->|Model not supported| Version["Version Compatibility"]
    Category -->|Trust error| Config["Configuration Errors"]
    Category -->|Memory error| CUDA["CUDA/Memory Issues"]
    Category -->|Bad output| Output["Output Corruption"]
    
    Network --> NetCheck{Symptom?}
    NetCheck -->|Timeout/Connection| HFMirror["Set HF_ENDPOINT"]
    NetCheck -->|Slow download| SafeTensors["Enable SAFETENSORS_FAST_GPU"]
    
    Version --> VerCheck{Which Engine?}
    VerCheck -->|SGLang| SGLVer["Upgrade to >= v0.5.4.post1"]
    VerCheck -->|vLLM| vLLMVer["Upgrade to latest stable"]
    VerCheck -->|Transformers| TransVer["Check transformers==4.57.1"]
    
    Config --> ConfigCheck{Error Message?}
    ConfigCheck -->|trust_remote_code| TrustFix["Add --trust-remote-code flag"]
    ConfigCheck -->|Parser not found| ParserFix["Verify parser name format"]
    
    CUDA --> CUDACheck{Error Type?}
    CUDACheck -->|illegal memory access| Cudagraph["Add PIECEWISE cudagraph_mode"]
    CUDACheck -->|OOM| MemConfig["Adjust mem-fraction-static"]
    
    Output --> OutputCheck{Which Engine?}
    OutputCheck -->|vLLM| OutputFix["Upgrade to post-cf3eacfe"]
    OutputCheck -->|Others| ConfigReview["Review generation_config"]
    
    style Start fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Network fill:#fff9e6,stroke:#333,stroke-width:1px
    style Version fill:#e6f3ff,stroke:#333,stroke-width:1px
    style Config fill:#ffe6f0,stroke:#333,stroke-width:1px
    style CUDA fill:#ffe6e6,stroke:#333,stroke-width:1px
    style Output fill:#e6ffe6,stroke:#333,stroke-width:1px
```

**Sources:** [docs/sglang_deploy_guide.md:96-100](), [docs/vllm_deploy_guide.md:87-107](), [docs/transformers_deploy_guide.md:69-81]()

## Network and Download Issues

### HuggingFace Connectivity Problems

Model downloads from HuggingFace Hub may fail due to network connectivity issues, particularly in regions with restricted access to huggingface.co.

**Symptom:** Connection timeout or slow download when fetching model weights from `MiniMaxAI/MiniMax-M2.5`.

**Resolution:** Configure the HuggingFace endpoint to use a mirror:

```bash
export HF_ENDPOINT=https://hf-mirror.com
```

This environment variable must be set before running any deployment command. The setting applies to all engines (SGLang, vLLM, Transformers).

**Sources:** [docs/sglang_deploy_guide_cn.md:98-104](), [docs/vllm_deploy_guide_cn.md:89-95](), [docs/transformers_deploy_guide.md:71-77](), [docs/transformers_deploy_guide_cn.md:71-77]()

### Slow Model Loading

When loading 220GB model weights, download and GPU transfer speeds significantly impact startup time.

**Resolution:** Enable fast GPU transfer for SafeTensors format:

```bash
export SAFETENSORS_FAST_GPU=1
```

This optimization is particularly effective for vLLM deployments. Include it in the deployment command:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve MiniMaxAI/MiniMax-M2.5 \
    --trust-remote-code \
    --tensor-parallel-size 4
```

**Sources:** [docs/vllm_deploy_guide.md:54-59](), [docs/vllm_deploy_guide_cn.md:54-59]()

## Version Compatibility Issues

The following table summarizes version requirements across deployment engines:

| Engine | Minimum Version | Error Message | Resolution |
|--------|----------------|---------------|------------|
| SGLang | v0.5.4.post1 | "MiniMax-M2 model is not currently supported" | Upgrade: `uv pip install --upgrade sglang` |
| vLLM | Latest stable | "MiniMax-M2 model is not currently supported" | Upgrade: `uv pip install --upgrade vllm` |
| Transformers | 4.57.1 | Various import errors | Install exact version: `uv pip install transformers==4.57.1` |

**Sources:** [docs/sglang_deploy_guide.md:98-100](), [docs/vllm_deploy_guide.md:89-91](), [docs/transformers_deploy_guide.md:21]()

### SGLang Version Requirements

**Error Message:**
```
MiniMax-M2 model is not currently supported
```

**Cause:** SGLang versions prior to v0.5.4.post1 do not include the `minimax-m2` parser implementation required for tool calling support.

**Resolution:**
```bash
uv pip install --upgrade sglang
# Verify version
python -c "import sglang; print(sglang.__version__)"
```

Ensure the version is >= v0.5.4.post1 before launching the server.

**Sources:** [docs/sglang_deploy_guide.md:98-100](), [docs/sglang_deploy_guide_cn.md:106-108]()

### vLLM Version Requirements

**Error Message:**
```
MiniMax-M2 model is not currently supported
```

**Cause:** Outdated vLLM version lacks support for the MiniMax model architecture and specialized parsers.

**Resolution:**
```bash
uv pip install --upgrade vllm --torch-backend=auto
```

For output corruption issues, ensure the version is after commit `cf3eacfe58fa9e745c2854782ada884a9f992cf7`.

**Sources:** [docs/vllm_deploy_guide.md:89-91](), [docs/vllm_deploy_guide_cn.md:97-99]()

## Configuration Errors

### trust_remote_code Not Enabled

**Error Message:**
```
ValueError: The repository contains custom code which must be executed to correctly load the model...
```

**Cause:** The MiniMax-M2.5 model uses custom modeling code in the repository that requires explicit trust authorization.

**Resolution:** Add `--trust-remote-code` flag to all deployment commands:

**SGLang:**
```bash
python -m sglang.launch_server \
    --model-path MiniMaxAI/MiniMax-M2.5 \
    --trust-remote-code \
    # ... other parameters
```

**vLLM:**
```bash
vllm serve MiniMaxAI/MiniMax-M2.5 \
    --trust-remote-code \
    # ... other parameters
```

**Transformers:**
```python
model = AutoModelForCausalLM.from_pretrained(
    MODEL_PATH,
    trust_remote_code=True,
    # ... other parameters
)
```

**Sources:** [docs/sglang_deploy_guide.md:60](), [docs/vllm_deploy_guide.md:55](), [docs/transformers_deploy_guide.md:50](), [docs/transformers_deploy_guide_cn.md:79-81]()

### Parser Configuration Errors

**Symptom:** Tool calling does not work correctly even though the model is loaded successfully.

**Cause:** Incorrect parser names or missing parser flags for tool calling and reasoning modes.

**Correct Parser Names:**

| Parser Type | SGLang Format | vLLM Format |
|------------|---------------|-------------|
| Tool Calling | `minimax-m2` | `minimax_m2` |
| Reasoning | `minimax-append-think` | `minimax_m2_append_think` |

**SGLang Configuration:**
```bash
--tool-call-parser minimax-m2 \
--reasoning-parser minimax-append-think
```

**vLLM Configuration:**
```bash
--tool-call-parser minimax_m2 \
--reasoning-parser minimax_m2_append_think \
--enable-auto-tool-choice
```

**Sources:** [docs/sglang_deploy_guide.md:57-58](), [docs/vllm_deploy_guide.md:57-58]()

## CUDA and Memory Issues

### CUDA Illegal Memory Access Error

**Error Message:**
```
torch.AcceleratorError: CUDA error: an illegal memory access was encountered
```

**Cause:** CUDA graph compilation mode incompatibility with the MiniMax model architecture, specifically affecting vLLM deployments with expert parallelism enabled.

**Resolution:** Configure piecewise CUDA graph mode:

```bash
SAFETENSORS_FAST_GPU=1 vllm serve \
    MiniMaxAI/MiniMax-M2.5 --trust-remote-code \
    --enable_expert_parallel --tensor-parallel-size 8 \
    --enable-auto-tool-choice --tool-call-parser minimax_m2 \
    --reasoning-parser minimax_m2_append_think \
    --compilation-config "{\"cudagraph_mode\": \"PIECEWISE\"}"
```

The `--compilation-config` parameter must use escaped quotes when passed as a command-line argument.

**Sources:** [docs/vllm_deploy_guide.md:93-103](), [docs/vllm_deploy_guide_cn.md:101-111]()

### Out of Memory (OOM) Errors

**Symptom:** CUDA OOM error during model loading or inference, even with sufficient total GPU memory.

**Cause:** Insufficient memory allocation for KV cache or model weights exceeding available GPU memory.

**Resolution Strategies:**

1. **Adjust Memory Fraction (SGLang):**
```bash
--mem-fraction-static 0.85
```

Lower values (e.g., 0.75) reserve more memory for system operations. The default 0.85 allocates 85% of GPU memory to the model and KV cache.

2. **Verify GPU Configuration:**
- 4-GPU setup requires at least 96GB per GPU (384GB total)
- 8-GPU setup requires at least 144GB per GPU (1152GB total)
- Model weights alone require 220GB

3. **Check Tensor/Expert Parallelism:**
- 4-GPU: `--tp-size 4` (tensor parallelism only)
- 8-GPU: `--tp-size 8 --ep-size 8` (both tensor and expert parallelism)

**Sources:** [docs/sglang_deploy_guide.md:23-35](), [docs/sglang_deploy_guide.md:62](), [docs/vllm_deploy_guide.md:23-35]()

## Output Corruption

### vLLM Garbled Output

**Symptom:** Model generates corrupted, garbled, or nonsensical text output despite successful initialization.

**Cause:** Bug in vLLM versions prior to commit `cf3eacfe58fa9e745c2854782ada884a9f992cf7` affecting MiniMax model text generation.

**Resolution:** Upgrade to nightly vLLM version:

```bash
uv pip install --upgrade vllm --torch-backend=auto
# Or install from specific commit
uv pip install git+https://github.com/vllm-project/vllm.git@cf3eacfe58fa9e745c2854782ada884a9f992cf7
```

Verify the fix by checking commit hash:
```bash
python -c "import vllm; print(vllm.__version__)"
```

**Sources:** [docs/vllm_deploy_guide.md:105-107](), [docs/vllm_deploy_guide_cn.md:113-115]()

## Engine-Specific Troubleshooting Flow

The following diagram shows the decision flow for diagnosing engine-specific issues:

```mermaid
graph TB
    Issue["Deployment Issue Detected"]
    
    Issue --> EngineCheck{Which Engine?}
    
    EngineCheck -->|SGLang| SGLIssues["SGLang Issues"]
    EngineCheck -->|vLLM| vLLMIssues["vLLM Issues"]
    EngineCheck -->|Transformers| TransIssues["Transformers Issues"]
    
    SGLIssues --> SGLCheck{Error Type?}
    SGLCheck -->|Not supported| SGLUpgrade["Check sglang.__version__<br/>Upgrade if < v0.5.4.post1"]
    SGLCheck -->|OOM| SGLMem["Adjust --mem-fraction-static<br/>Default: 0.85"]
    SGLCheck -->|Parser error| SGLParser["Verify parser names:<br/>minimax-m2, minimax-append-think"]
    
    vLLMIssues --> vLLMCheck{Error Type?}
    vLLMCheck -->|Not supported| vLLMUpgrade["Upgrade vLLM to latest"]
    vLLMCheck -->|CUDA error| vLLMCuda["Add --compilation-config<br/>cudagraph_mode: PIECEWISE"]
    vLLMCheck -->|Garbled output| vLLMOutput["Upgrade to post-cf3eacfe<br/>Check commit hash"]
    vLLMCheck -->|Parser error| vLLMParser["Verify parser names:<br/>minimax_m2, minimax_m2_append_think<br/>Add --enable-auto-tool-choice"]
    
    TransIssues --> TransCheck{Error Type?}
    TransCheck -->|Not supported| TransTrust["Add trust_remote_code=True<br/>in from_pretrained call"]
    TransCheck -->|Wrong version| TransVer["Install transformers==4.57.1"]
    TransCheck -->|Network| TransNet["Set HF_ENDPOINT mirror"]
    
    SGLUpgrade --> Verify["Test with curl command"]
    SGLMem --> Verify
    SGLParser --> Verify
    
    vLLMUpgrade --> Verify
    vLLMCuda --> Verify
    vLLMOutput --> Verify
    vLLMParser --> Verify
    
    TransTrust --> Verify
    TransVer --> Verify
    TransNet --> Verify
    
    Verify --> Success{Works?}
    Success -->|Yes| Done["Deployment Successful"]
    Success -->|No| Support["Contact Support:<br/>model@minimax.io<br/>GitHub Issues"]
    
    style Issue fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Done fill:#e6ffe6,stroke:#333,stroke-width:2px
    style Support fill:#ffe6e6,stroke:#333,stroke-width:2px
```

**Sources:** [docs/sglang_deploy_guide.md:80-94](), [docs/vllm_deploy_guide.md:71-103](), [docs/transformers_deploy_guide.md:39-66]()

## Verification Commands

After resolving any issue, verify the deployment using the appropriate test command:

### SGLang Verification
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

### vLLM Verification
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

### Transformers Verification
Run the Python script provided in [docs/transformers_deploy_guide.md:41-67]() and verify output is coherent and not garbled.

**Sources:** [docs/sglang_deploy_guide.md:80-94](), [docs/vllm_deploy_guide.md:71-85](), [docs/transformers_deploy_guide.md:41-67]()

## Parameter Reference Table

Common deployment parameters and their troubleshooting relevance:

| Parameter | Engine | Purpose | Troubleshooting Use |
|-----------|--------|---------|---------------------|
| `--trust-remote-code` | All | Enable custom model code | Fix "custom code" errors |
| `--mem-fraction-static` | SGLang | GPU memory allocation | Adjust for OOM errors |
| `--compilation-config` | vLLM | CUDA graph mode | Fix illegal memory access |
| `--tp-size` | SGLang, vLLM | Tensor parallelism | Must match GPU count |
| `--ep-size` | SGLang, vLLM | Expert parallelism | 8-GPU deployments only |
| `--tool-call-parser` | SGLang, vLLM | Tool calling parser | Fix tool calling issues |
| `--reasoning-parser` | SGLang, vLLM | Reasoning mode parser | Enable reasoning capabilities |
| `trust_remote_code=True` | Transformers | Enable custom code | Required in from_pretrained() |
| `HF_ENDPOINT` | All | HuggingFace mirror | Fix download issues |
| `SAFETENSORS_FAST_GPU` | vLLM | Fast GPU loading | Speed up initialization |

**Sources:** [docs/sglang_deploy_guide.md:54-78](), [docs/vllm_deploy_guide.md:54-69](), [docs/transformers_deploy_guide.md:46-52]()

## Getting Support

If issues persist after following this troubleshooting guide:

1. **Email Support:** Contact model@minimax.io with:
   - Engine version (`sglang.__version__`, `vllm.__version__`, or `transformers.__version__`)
   - Complete error message and stack trace
   - Deployment command used
   - GPU configuration (count, memory, compute capability)

2. **GitHub Issues:** Submit detailed issue reports at https://github.com/MiniMax-AI

3. **WeChat Support Group:** For Chinese users, join the official enterprise WeChat group for community support

**Sources:** [docs/sglang_deploy_guide.md:102-110](), [docs/vllm_deploy_guide.md:109-117](), [docs/transformers_deploy_guide.md:83-91]()

---

# Page: Tool Calling

# Tool Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool_calling_guide.md](docs/tool_calling_guide.md)
- [docs/tool_calling_guide_cn.md](docs/tool_calling_guide_cn.md)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the tool calling system in MiniMax-M2.5, which enables the model to invoke external functions and integrate their results into multi-turn conversations. Tool calling allows the model to identify when external tools are needed, generate structured tool call parameters, and incorporate execution results to produce final responses.

This page covers:
- Tool calling architecture and cross-platform availability
- Tool definition using JSON Schema format
- Internal format transformation and model output structure
- Automatic vs. manual parsing approaches
- Execution patterns and multi-turn workflows

For detailed specifications:
- Tool definition schema details: see [Tool Definition Format](#7.1)
- Using built-in parsers with SGLang/vLLM: see [Automatic Tool Call Parsing](#7.2)
- Manual parsing implementation: see [Manual Tool Call Parsing](#7.3)
- Execution and result formatting: see [Tool Execution and Results](#7.4)

For deployment configuration:
- SGLang setup with parser configuration: see [SGLang Deployment](#6.2)
- vLLM setup with parser configuration: see [vLLM Deployment](#6.3)
- Transformers direct usage: see [Transformers Deployment](#6.4)

## Tool Calling System Overview

MiniMax-M2.5 inherits tool calling capabilities from MiniMax-M2, supporting the same XML-based tool invocation syntax. The tool calling system operates consistently across all deployment options—cloud API, local SGLang, local vLLM, and Transformers—though parsing implementation differs by platform.

The system uses a specialized parser (`minimax-m2`) built into the model architecture, with model outputs using `<minimax:tool_call>` XML tags to structure function invocations. This design enables the model to generate tool calls that can be automatically parsed by compatible inference engines (SGLang, vLLM, cloud API) or manually parsed when using other frameworks.

**Sources:** [docs/tool_calling_guide.md:1-10](), [docs/tool_calling_guide_cn.md:1-10]()

## Complete Tool Calling Architecture

```mermaid
graph TB
    subgraph UserDefinition["User Space: Tool Definition"]
        JSONSchema["JSON Schema Definition<br/>name, description, parameters"]
        Properties["Parameter Properties<br/>type, enum, required"]
    end
    
    subgraph Tokenizer["Tokenizer Layer"]
        ApplyChatTemplate["tokenizer.apply_chat_template()<br/>tools parameter"]
        InternalXML["Internal XML Format<br/>&lt;tools&gt;&lt;tool&gt;...&lt;/tool&gt;&lt;/tools&gt;"]
    end
    
    subgraph ModelLayer["Model Processing"]
        M25Model["MiniMax-M2.5 Model<br/>minimax-m2 parser"]
        GenerateOutput["Generate XML Output<br/>&lt;minimax:tool_call&gt;"]
    end
    
    subgraph ParsingLayer["Parsing Layer"]
        AutomaticPath["Automatic Parsing Path"]
        ManualPath["Manual Parsing Path"]
        
        SGLangParser["SGLang Built-in Parser<br/>tool_calls field"]
        vLLMParser["vLLM Built-in Parser<br/>tool_calls field"]
        CloudParser["Cloud API Parser<br/>tool_calls field"]
        
        ParseToolCalls["parse_tool_calls()<br/>regex extraction"]
        ExtractName["extract_name()<br/>helper function"]
        ConvertParamValue["convert_param_value()<br/>type conversion"]
    end
    
    subgraph ExecutionLayer["Execution Layer"]
        FunctionMapping["Function Name Mapping<br/>tool_functions dict"]
        ExecuteCall["execute_function_call()<br/>invoke actual function"]
        FormatResult["Format as Tool Message<br/>role: tool"]
    end
    
    subgraph ReturnFlow["Model Continuation"]
        AppendToMessages["Append to messages list<br/>conversation history"]
        FinalResponse["Model generates final response<br/>with tool context"]
    end
    
    JSONSchema --> Properties
    Properties --> ApplyChatTemplate
    ApplyChatTemplate --> InternalXML
    InternalXML --> M25Model
    M25Model --> GenerateOutput
    
    GenerateOutput --> AutomaticPath
    GenerateOutput --> ManualPath
    
    AutomaticPath --> SGLangParser
    AutomaticPath --> vLLMParser
    AutomaticPath --> CloudParser
    
    ManualPath --> ParseToolCalls
    ParseToolCalls --> ExtractName
    ParseToolCalls --> ConvertParamValue
    
    SGLangParser --> FunctionMapping
    vLLMParser --> FunctionMapping
    CloudParser --> FunctionMapping
    ExtractName --> FunctionMapping
    ConvertParamValue --> FunctionMapping
    
    FunctionMapping --> ExecuteCall
    ExecuteCall --> FormatResult
    FormatResult --> AppendToMessages
    AppendToMessages --> FinalResponse
    
    style GenerateOutput fill:#f9f9f9
    style ParseToolCalls fill:#f9f9f9
    style AutomaticPath fill:#e8f5e9
    style ManualPath fill:#fff3e0
```

This architecture illustrates the complete flow from tool definition to final response generation. Tools defined in JSON Schema format are transformed by the tokenizer into an internal XML format. The model processes this format and generates structured tool call outputs. The parsing layer branches into automatic (for SGLang/vLLM/Cloud) or manual (for Transformers) paths, both converging at function execution. Results are formatted and returned to the model for final response generation.

**Sources:** [docs/tool_calling_guide.md:11-63](), [docs/tool_calling_guide.md:134-166](), [docs/tool_calling_guide.md:176-233]()

## Tool Definition Format

Tools are defined using JSON Schema format with three required components: `name`, `description`, and `parameters`. The parameters object follows JSON Schema conventions with `properties`, `required`, and `type` fields.

### Basic Structure

```json
{
  "name": "get_weather",
  "description": "Get the current weather in a given location",
  "parameters": {
    "type": "object",
    "properties": {
      "location": {"type": "string", "description": "City and state"},
      "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}
    },
    "required": ["location", "unit"]
  }
}
```

When using the OpenAI SDK format, tools are wrapped in a `function` object:

```json
{
  "type": "function",
  "function": {
    "name": "get_weather",
    "description": "...",
    "parameters": {...}
  }
}
```

The tokenizer's `apply_chat_template()` function accepts tools via the `tools` parameter and transforms them into the model's internal format. For comprehensive tool definition specifications including parameter types, nested objects, and arrays, see [Tool Definition Format](#7.1).

**Sources:** [docs/tool_calling_guide.md:26-40](), [docs/tool_calling_guide.md:136-175]()

## Internal Format Transformation

The tokenizer transforms JSON Schema tool definitions into an XML-based internal format that is concatenated to the input prompt. This transformation occurs when calling `tokenizer.apply_chat_template()` with the `tools` parameter.

```mermaid
graph LR
    subgraph Input["Input Format"]
        ToolsArray["tools = [<br/>{name, description, parameters}<br/>]"]
    end
    
    subgraph Transformation["apply_chat_template()"]
        ChatTemplate["chat_template.jinja<br/>template processing"]
    end
    
    subgraph Output["Internal Format"]
        SystemMarker["]~!b[]~b]system"]
        ToolsSection["# Tools<br/>&lt;tools&gt;<br/>&lt;tool&gt;{JSON}&lt;/tool&gt;<br/>&lt;/tools&gt;"]
        InstructionSection["XML format instructions<br/>&lt;minimax:tool_call&gt; example"]
        UserMarker["]~b]user"]
    end
    
    ToolsArray --> ChatTemplate
    ChatTemplate --> SystemMarker
    SystemMarker --> ToolsSection
    ToolsSection --> InstructionSection
    InstructionSection --> UserMarker
```

### Internal Format Structure

The internal format includes special markers and XML tags:

| Component | Format | Purpose |
|-----------|--------|---------|
| System marker | `]~!b[]~b]system` | Start of system message |
| Message end | `[e~[` | End of message segment |
| User marker | `]~b]user` | Start of user message |
| AI marker | `]~b]ai` | Start of assistant message |
| Tool marker | `]~b]tool` | Start of tool result message |
| Tool definitions | `<tools><tool>{JSON}</tool></tools>` | Wrapped JSON Schema |
| Tool call format | `<minimax:tool_call><invoke>...</invoke></minimax:tool_call>` | Expected output format |

The system message includes instructions explaining how to format tool calls using XML tags with `<invoke name="...">` and `<parameter name="...">` structures. See [docs/tool_calling_guide.md:176-217]() for the complete internal format example.

**Sources:** [docs/tool_calling_guide.md:103-111](), [docs/tool_calling_guide.md:176-217](), [docs/tool_calling_guide.md:480]()

## Model Output Format

MiniMax-M2.5 generates tool calls using structured XML tags with the `<minimax:tool_call>` wrapper. Each tool invocation uses an `<invoke name="function_name">` tag containing `<parameter name="param_name">value</parameter>` elements.

### Single Tool Call Example

```xml
<minimax:tool_call>
<invoke name="get_weather">
<parameter name="location">San Francisco</parameter>
<parameter name="unit">celsius</parameter>
</invoke>
</minimax:tool_call>
```

### Multiple Tool Calls Example

The model can generate multiple tool invocations within a single `<minimax:tool_call>` block:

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

Parameter values are encoded as strings. Complex types (arrays, objects) are JSON-serialized within the parameter value. The parser must deserialize these values based on the parameter type definition from the tool schema.

**Sources:** [docs/tool_calling_guide.md:218-236](), [docs/tool_calling_guide.md:414-422]()

## Parsing Approaches

The tool calling system supports two parsing approaches depending on the deployment method. Inference engines with built-in parser support (SGLang, vLLM, Cloud API) automatically parse model outputs into structured `tool_calls` objects. Other frameworks (Transformers, TGI) require manual parsing using regex-based extraction functions.

```mermaid
graph TB
    subgraph ModelOutput["Model Output"]
        RawXML["Raw XML Output<br/>&lt;minimax:tool_call&gt;...&lt;/minimax:tool_call&gt;"]
    end
    
    subgraph DeploymentChoice["Deployment Method"]
        IsAutomatic{"Built-in<br/>Parser?"}
    end
    
    subgraph AutomaticParsing["Automatic Parsing"]
        SGLangEngine["SGLang Engine<br/>deployment"]
        vLLMEngine["vLLM Engine<br/>deployment"]
        CloudAPIEngine["Cloud API<br/>platform.minimax.io"]
        
        OpenAISDK["OpenAI SDK<br/>client.chat.completions.create()"]
        ToolCallsField["response.choices[0].message.tool_calls"]
        StructuredOutput["Structured Output<br/>{name, arguments}"]
    end
    
    subgraph ManualParsing["Manual Parsing"]
        TransformersEngine["Transformers<br/>deployment"]
        TGIEngine["TGI<br/>deployment"]
        
        ParseFunction["parse_tool_calls()<br/>function"]
        RegexExtraction["Regex Pattern Matching<br/>tool_call_regex, invoke_regex"]
        TypeConversion["convert_param_value()<br/>type casting"]
        ManualOutput["Manual Output<br/>[{name, arguments}]"]
    end
    
    RawXML --> IsAutomatic
    
    IsAutomatic -->|Yes| SGLangEngine
    IsAutomatic -->|Yes| vLLMEngine
    IsAutomatic -->|Yes| CloudAPIEngine
    
    IsAutomatic -->|No| TransformersEngine
    IsAutomatic -->|No| TGIEngine
    
    SGLangEngine --> OpenAISDK
    vLLMEngine --> OpenAISDK
    CloudAPIEngine --> OpenAISDK
    OpenAISDK --> ToolCallsField
    ToolCallsField --> StructuredOutput
    
    TransformersEngine --> ParseFunction
    TGIEngine --> ParseFunction
    ParseFunction --> RegexExtraction
    RegexExtraction --> TypeConversion
    TypeConversion --> ManualOutput
    
    style StructuredOutput fill:#f9f9f9
    style ManualOutput fill:#f9f9f9
```

### Automatic Parsing (Recommended)

SGLang, vLLM, and the cloud API provide built-in parser support through the OpenAI SDK interface. When using these engines, the `response.choices[0].message.tool_calls` field automatically contains parsed tool call objects with `name` and `arguments` attributes. No manual parsing is required.

See [Automatic Tool Call Parsing](#7.2) for detailed usage with OpenAI SDK integration.

### Manual Parsing

When using Transformers or TGI, the raw model output must be manually parsed using the `parse_tool_calls()` function provided in [docs/tool_calling_guide.md:294-394](). This function uses regex patterns to extract tool invocations and parameters, then converts parameter values based on their defined types.

The manual parsing process involves:
1. Extracting all `<minimax:tool_call>` blocks using `tool_call_regex`
2. Finding `<invoke>` tags and extracting function names using `invoke_regex`
3. Parsing `<parameter>` tags and extracting values using `parameter_regex`
4. Converting parameter values with `convert_param_value()` based on type schema
5. Returning a list of `{name, arguments}` dictionaries

See [Manual Tool Call Parsing](#7.3) for complete implementation details.

**Sources:** [docs/tool_calling_guide.md:64-66](), [docs/tool_calling_guide.md:237-394]()

## Parsing Support by Deployment Method

| Deployment Method | Parser Support | Access Method | Documentation |
|-------------------|---------------|---------------|---------------|
| SGLang | Built-in automatic | OpenAI SDK `tool_calls` field | [SGLang Deployment](#6.2) |
| vLLM | Built-in automatic | OpenAI SDK `tool_calls` field | [vLLM Deployment](#6.3) |
| Cloud API | Built-in automatic | OpenAI SDK `tool_calls` field | [API Platform](#5) |
| Transformers | Manual required | `parse_tool_calls()` function | [Transformers Deployment](#6.4) |
| TGI | Manual required | `parse_tool_calls()` function | N/A |

**Recommendation:** Use SGLang or vLLM for local deployments to leverage automatic parser support and simplified integration via the OpenAI SDK interface.

**Sources:** [docs/tool_calling_guide.md:64-66]()

## Tool Execution and Multi-Turn Workflow

After parsing tool calls (automatically or manually), the application executes the corresponding functions and returns results to the model for final response generation. This multi-turn workflow enables the model to incorporate real-world data into its responses.

```mermaid
sequenceDiagram
    participant User
    participant Model as MiniMax-M2.5
    participant Parser as Parser Layer
    participant App as Application
    participant Tools as External Tools
    
    User->>Model: Initial query with tools defined
    Model->>Model: Generate tool call XML
    Model->>Parser: Raw output with &lt;minimax:tool_call&gt;
    Parser->>Parser: Extract name and arguments
    Parser->>App: Parsed tool calls list
    App->>App: Lookup function in tool_functions dict
    App->>Tools: Execute function with arguments
    Tools->>App: Return function result
    App->>App: Format as role:tool message
    App->>Model: Append tool result to messages
    Model->>Model: Generate final response with context
    Model->>User: Final answer incorporating tool results
```

### Execution Pattern

The execution pattern follows these steps:

1. **Parse Tool Calls**: Extract function name and arguments from model output
2. **Function Mapping**: Lookup function implementation in `tool_functions` dictionary
3. **Execute Function**: Invoke the actual function with parsed arguments
4. **Format Result**: Structure output as a message with `"role": "tool"`
5. **Return to Model**: Append formatted result to conversation history
6. **Final Response**: Model generates answer incorporating tool results

### Function Mapping Example

```python
def get_weather(location: str, unit: str):
    return f"Temperature in {location}: 25°{unit[0].upper()}"

tool_functions = {
    "get_weather": get_weather,
    "search_web": search_web_function
}

# Execute based on parsed tool call
function_name = tool_call['name']
arguments = tool_call['arguments']
result = tool_functions[function_name](**arguments)
```

### Result Formatting

Tool execution results must be formatted with `"role": "tool"` and structured content:

```python
tool_result = {
    "role": "tool",
    "content": [
        {
            "name": "get_weather",
            "type": "text",
            "text": json.dumps({
                "location": "San Francisco",
                "temperature": "25",
                "unit": "celsius",
                "weather": "Sunny"
            }, ensure_ascii=False)
        }
    ]
}
```

The formatted result is appended to the `messages` list and sent back to the model. The tokenizer's `apply_chat_template()` function processes the tool message using the `]~b]tool` marker, allowing the model to incorporate the tool results into its final response.

For detailed execution implementation including error handling and multiple tool result formatting, see [Tool Execution and Results](#7.4).

**Sources:** [docs/tool_calling_guide.md:22-55](), [docs/tool_calling_guide.md:434-481]()

## Complete Usage Example

The following example demonstrates the complete tool calling workflow using SGLang with automatic parsing:

```python
from openai import OpenAI
import json

# Initialize client (SGLang/vLLM/Cloud API)
client = OpenAI(base_url="http://localhost:8000/v1", api_key="dummy")

# Define tool function
def get_weather(location: str, unit: str):
    return f"Temperature in {location}: 25°{unit[0].upper()}, Sunny"

tool_functions = {"get_weather": get_weather}

# Define tool schema
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather in a given location",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {"type": "string", "description": "City and state"},
                "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}
            },
            "required": ["location", "unit"]
        }
    }
}]

# Initial request
response = client.chat.completions.create(
    model=client.models.list().data[0].id,
    messages=[{"role": "user", "content": "What's the weather in San Francisco? Use celsius."}],
    tools=tools,
    tool_choice="auto"
)

# Parse tool call (automatic with SGLang/vLLM)
tool_call = response.choices[0].message.tool_calls[0].function
print(f"Function: {tool_call.name}")
print(f"Arguments: {tool_call.arguments}")

# Execute tool
result = tool_functions[tool_call.name](**json.loads(tool_call.arguments))
print(f"Result: {result}")
```

For manual parsing with Transformers, replace the automatic parsing section with calls to `parse_tool_calls()` as documented in [Manual Tool Call Parsing](#7.3).

**Sources:** [docs/tool_calling_guide.md:11-63]()

## Cross-Platform Availability

Tool calling is available across all MiniMax-M2.5 deployment options:

- **Cloud API**: Access via `platform.minimax.io` with OpenAI SDK - see [API Platform](#5)
- **Agent Platform**: Integrated into autonomous workflows at `agent.minimax.io` - see [MiniMax Agent Platform](#4)
- **Local SGLang**: Deploy with built-in parser support - see [SGLang Deployment](#6.2)
- **Local vLLM**: Deploy with built-in parser support - see [vLLM Deployment](#6.3)
- **Local Transformers**: Deploy with manual parsing - see [Transformers Deployment](#6.4)

Each deployment method uses the same tool definition format (JSON Schema) and model output format (`<minimax:tool_call>` XML tags), ensuring consistent behavior across platforms.

**Sources:** [docs/tool_calling_guide.md:1-10](), [docs/tool_calling_guide.md:482-487]()

---

# Page: Tool Definition Format

# Tool Definition Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool_calling_guide.md](docs/tool_calling_guide.md)
- [docs/tool_calling_guide_cn.md](docs/tool_calling_guide_cn.md)

</details>



## Purpose and Scope

This page specifies the JSON Schema format for defining tools that MiniMax-M2.5 can call. It covers the structure of tool definitions, field requirements, parameter types, and validation rules. For information about how these definitions are parsed and executed, see [Automatic Tool Call Parsing](#7.2), [Manual Tool Call Parsing](#7.3), and [Tool Execution and Results](#7.4). For a broader overview of the tool calling system, see [Tool Calling](#7).

## Tool Definition Overview

MiniMax-M2.5 accepts tool definitions in JSON Schema format, following conventions compatible with the OpenAI function calling API. Each tool is defined as a JSON object containing metadata (`name`, `description`) and a schema for its parameters. The model uses these definitions to understand which tools are available and how to invoke them with properly structured arguments.

```mermaid
graph LR
    UserDef["User Tool Definition<br/>(JSON Schema)"]
    TokenizerProcess["tokenizer.apply_chat_template()<br/>tools parameter"]
    InternalXML["Internal XML Format<br/>&lt;tools&gt;&lt;tool&gt;...&lt;/tool&gt;&lt;/tools&gt;"]
    ModelGen["Model Generation<br/>&lt;minimax:tool_call&gt;"]
    
    UserDef -->|"passed to"| TokenizerProcess
    TokenizerProcess -->|"converts to"| InternalXML
    InternalXML -->|"appended to prompt"| ModelGen
    
    style TokenizerProcess fill:#f9f9f9
    style InternalXML fill:#f9f9f9
```

**Diagram: Tool Definition Processing Pipeline**

The tool definition workflow begins with user-provided JSON Schema definitions, which are transformed by the tokenizer's chat template into an internal XML representation that the model processes.

Sources: [docs/tool_calling_guide.md:26-40](), [docs/tool_calling_guide.md:176-217]()

## Tool Object Structure

Tools are defined as elements within a `tools` array. Each tool supports two formats for compatibility:

**Format 1: Direct format** (used with transformers, manual parsing):
```json
{
  "name": "tool_name",
  "description": "Tool description",
  "parameters": { /* parameter schema */ }
}
```

**Format 2: OpenAI format** (used with SGLang, vLLM, cloud API):
```json
{
  "type": "function",
  "function": {
    "name": "tool_name",
    "description": "Tool description",
    "parameters": { /* parameter schema */ }
  }
}
```

The parsing logic handles both formats interchangeably, as shown in [docs/tool_calling_guide.md:354-360]().

```mermaid
graph TB
    ToolArray["tools: [ ]"]
    
    subgraph Format1["Direct Format"]
        Dir_Name["name: string"]
        Dir_Desc["description: string"]
        Dir_Params["parameters: object"]
    end
    
    subgraph Format2["OpenAI Format"]
        OAI_Type["type: 'function'"]
        OAI_Func["function: object"]
        Func_Name["name: string"]
        Func_Desc["description: string"]
        Func_Params["parameters: object"]
    end
    
    ToolArray --> Format1
    ToolArray --> Format2
    
    OAI_Func --> Func_Name
    OAI_Func --> Func_Desc
    OAI_Func --> Func_Params
```

**Diagram: Tool Definition Format Variants**

Sources: [docs/tool_calling_guide.md:26-40](), [docs/tool_calling_guide.md:354-360]()

## Tool Object Fields

### name

| Property | Value |
|----------|-------|
| Type | `string` |
| Required | Yes |
| Format | Alphanumeric with underscores recommended |
| Purpose | Unique identifier for the function to be called |

The `name` field must uniquely identify the tool. This name is used by the model in `<invoke name="...">` tags and by your execution logic to route to the correct function implementation.

**Example:**
```json
{
  "name": "get_weather"
}
```

Sources: [docs/tool_calling_guide.md:169](), [docs/tool_calling_guide.md:29]()

### description

| Property | Value |
|----------|-------|
| Type | `string` |
| Required | Yes |
| Recommendations | Clear, concise explanation of tool purpose and use cases |
| Impact | Directly affects model's decision to invoke this tool |

The `description` field is critical for tool selection. The model analyzes this text to determine when and how to use the tool. Include information about:
- What the tool does
- When it should be used
- What kind of results it returns

**Example:**
```json
{
  "name": "get_weather",
  "description": "Get the current weather in a given location"
}
```

Sources: [docs/tool_calling_guide.md:30](), [docs/tool_calling_guide.md:170]()

### parameters

| Property | Value |
|----------|-------|
| Type | `object` |
| Required | Yes |
| Structure | JSON Schema object with `type`, `properties`, `required` |
| Root Type | Must be `"object"` |

The `parameters` field defines the schema for all arguments the tool accepts. It follows JSON Schema conventions and must have `type: "object"` at the root level, with actual parameter definitions nested under `properties`.

Sources: [docs/tool_calling_guide.md:31-38](), [docs/tool_calling_guide.md:171-174]()

## Parameters Object Structure

The `parameters` object defines the structure of arguments passed to the tool. It must contain:

| Field | Required | Description |
|-------|----------|-------------|
| `type` | Yes | Must be `"object"` |
| `properties` | Yes | Object mapping parameter names to their schemas |
| `required` | No | Array of parameter names that must be provided |

```mermaid
graph TB
    Parameters["parameters"]
    Type["type: 'object'"]
    Properties["properties: {}"]
    Required["required: [ ]"]
    
    Prop1["param_name_1"]
    Prop2["param_name_2"]
    
    Schema1["type<br/>description<br/>enum (optional)<br/>items (for arrays)"]
    Schema2["type<br/>description<br/>enum (optional)<br/>items (for arrays)"]
    
    Parameters --> Type
    Parameters --> Properties
    Parameters --> Required
    
    Properties --> Prop1
    Properties --> Prop2
    
    Prop1 --> Schema1
    Prop2 --> Schema2
    
    Required -.->|"references"| Prop1
```

**Diagram: Parameters Object Structure**

### properties

The `properties` field maps parameter names to their type definitions. Each property definition is an object containing:

| Field | Required | Description |
|-------|----------|-------------|
| `type` | Yes | Data type (string, integer, number, boolean, array, object) |
| `description` | Recommended | Explanation of the parameter's purpose and format |
| `enum` | No | For string types, restricts values to specific options |
| `items` | Required for arrays | Schema for array elements |

**Example:**
```json
{
  "properties": {
    "location": {
      "type": "string",
      "description": "City and state, e.g., 'San Francisco, CA'"
    },
    "unit": {
      "type": "string",
      "enum": ["celsius", "fahrenheit"]
    }
  }
}
```

Sources: [docs/tool_calling_guide.md:34-35](), [docs/tool_calling_guide.md:172]()

### required

The `required` field is an array of parameter names that must be provided when calling the tool. Parameters not listed in `required` are optional.

**Example:**
```json
{
  "properties": {
    "location": { "type": "string" },
    "unit": { "type": "string" },
    "detailed": { "type": "boolean" }
  },
  "required": ["location", "unit"]
}
```

In this example, `location` and `unit` must be provided, but `detailed` is optional.

Sources: [docs/tool_calling_guide.md:37](), [docs/tool_calling_guide.md:173]()

## Type System

MiniMax-M2.5 supports standard JSON Schema types. The type system affects both model generation and parameter parsing, with the `convert_param_value` function handling type conversion during manual parsing.

```mermaid
graph TB
    ParamValue["Raw Parameter Value<br/>(string from XML)"]
    
    TypeCheck{"Parameter Type?"}
    
    String["type: 'string'<br/>Returns as-is"]
    Integer["type: 'integer'<br/>Converts to int()"]
    Number["type: 'number'<br/>Converts to float()"]
    Boolean["type: 'boolean'<br/>Checks 'true' or '1'"]
    Array["type: 'array'<br/>JSON parses"]
    Object["type: 'object'<br/>JSON parses"]
    
    Result["Typed Value"]
    
    ParamValue --> TypeCheck
    TypeCheck --> String
    TypeCheck --> Integer
    TypeCheck --> Number
    TypeCheck --> Boolean
    TypeCheck --> Array
    TypeCheck --> Object
    
    String --> Result
    Integer --> Result
    Number --> Result
    Boolean --> Result
    Array --> Result
    Object --> Result
```

**Diagram: Type Conversion in convert_param_value Function**

### string

String parameters accept any text value. Use `description` to specify format requirements.

**Definition:**
```json
{
  "location": {
    "type": "string",
    "description": "City and state, e.g., 'San Francisco, CA'"
  }
}
```

**Model Output:**
```xml
<parameter name="location">San Francisco, CA</parameter>
```

**Parsed Value:** `"San Francisco, CA"` (string)

Sources: [docs/tool_calling_guide.md:266-267]()

### integer

Integer parameters are converted to Python `int` type during parsing.

**Definition:**
```json
{
  "count": {
    "type": "integer",
    "description": "Number of results to return"
  }
}
```

**Model Output:**
```xml
<parameter name="count">5</parameter>
```

**Parsed Value:** `5` (int)

Sources: [docs/tool_calling_guide.md:268-272]()

### number

Number parameters accept floating-point values, converted to Python `float`.

**Definition:**
```json
{
  "temperature": {
    "type": "number",
    "description": "Temperature threshold in degrees"
  }
}
```

**Model Output:**
```xml
<parameter name="temperature">23.5</parameter>
```

**Parsed Value:** `23.5` (float)

Sources: [docs/tool_calling_guide.md:273-278]()

### boolean

Boolean parameters accept true/false values. During parsing, strings `"true"` and `"1"` are considered true.

**Definition:**
```json
{
  "detailed": {
    "type": "boolean",
    "description": "Whether to include detailed information"
  }
}
```

**Model Output:**
```xml
<parameter name="detailed">true</parameter>
```

**Parsed Value:** `True` (bool)

Sources: [docs/tool_calling_guide.md:279-280]()

### array

Array parameters require an `items` field specifying the schema for array elements.

**Definition:**
```json
{
  "query_list": {
    "type": "array",
    "items": { "type": "string" },
    "description": "Keywords for search, list should contain 1 element."
  }
}
```

**Model Output:**
```xml
<parameter name="query_list">["OpenAI", "latest", "release"]</parameter>
```

**Parsed Value:** `["OpenAI", "latest", "release"]` (list)

The array value is JSON-parsed during conversion, as shown in [docs/tool_calling_guide.md:281-285]().

Sources: [docs/tool_calling_guide.md:149-153]()

### object

Object parameters allow nested structures and are JSON-parsed.

**Definition:**
```json
{
  "config": {
    "type": "object",
    "description": "Configuration options"
  }
}
```

**Model Output:**
```xml
<parameter name="config">{"timeout": 30, "retry": true}</parameter>
```

**Parsed Value:** `{"timeout": 30, "retry": true}` (dict)

Sources: [docs/tool_calling_guide.md:281-285]()

### enum

The `enum` constraint restricts string parameters to specific allowed values.

**Definition:**
```json
{
  "unit": {
    "type": "string",
    "enum": ["celsius", "fahrenheit"]
  }
}
```

This instructs the model that only `"celsius"` or `"fahrenheit"` are valid values for this parameter.

Sources: [docs/tool_calling_guide.md:35]()

## Complete Examples

### Simple Tool: Weather Query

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

Sources: [docs/tool_calling_guide.md:26-40]()

### Complex Tool: Web Search

```json
{
  "name": "search_web",
  "description": "Search function.",
  "parameters": {
    "type": "object",
    "properties": {
      "query_list": {
        "type": "array",
        "items": { "type": "string" },
        "description": "Keywords for search, list should contain 1 element."
      },
      "query_tag": {
        "type": "array",
        "items": { "type": "string" },
        "description": "Category of query"
      }
    },
    "required": ["query_list", "query_tag"]
  }
}
```

Sources: [docs/tool_calling_guide.md:141-166]()

### Tool with Optional Parameters

```json
{
  "name": "get_current_weather",
  "description": "Get the latest weather for a location",
  "parameters": {
    "type": "object",
    "properties": {
      "location": {
        "type": "string",
        "description": "A certain city, such as Beijing, Shanghai"
      },
      "include_forecast": {
        "type": "boolean",
        "description": "Whether to include 5-day forecast"
      },
      "detail_level": {
        "type": "integer",
        "description": "Level of detail from 1 (basic) to 5 (comprehensive)"
      }
    },
    "required": ["location"]
  }
}
```

In this example, only `location` is required; `include_forecast` and `detail_level` are optional.

Sources: [docs/tool_calling_guide.md:75-92]()

## Integration with Inference Engines

The tool definition format is processed differently depending on the deployment method:

| Deployment Method | Format Handling | Reference |
|-------------------|----------------|-----------|
| SGLang | OpenAI format, automatic parsing | [SGLang Deployment](#6.2) |
| vLLM | OpenAI format, automatic parsing | [vLLM Deployment](#6.3) |
| Cloud API | OpenAI format, automatic parsing | [API Platform](#5) |
| Transformers | Direct format, requires `tools` parameter in `apply_chat_template` | [Transformers Deployment](#6.4) |

When using transformers directly, pass tool definitions to the tokenizer:

```python
tools = [
    {
        "name": "get_weather",
        "description": "Get weather information",
        "parameters": { /* schema */ }
    }
]

text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True,
    tools=tools  # Tool definitions passed here
)
```

Sources: [docs/tool_calling_guide.md:103-111]()

## Validation and Best Practices

### Field Requirements

All tool definitions must include:
- `name` (string, non-empty)
- `description` (string, descriptive)
- `parameters` object with `type: "object"`
- `properties` object within parameters

### Description Quality

The quality of `description` fields directly impacts tool selection accuracy. Effective descriptions:
- Clearly state the tool's purpose
- Specify when the tool should be used
- Describe the expected return value format
- Include examples of typical usage

### Parameter Design

- Use descriptive parameter names
- Provide detailed `description` fields for each parameter
- Use `enum` to constrain string values when applicable
- Mark parameters as `required` only if they are truly mandatory
- Use appropriate types (`integer` vs `number`, `array` vs `string`)

Sources: [docs/tool_calling_guide.md:168-175]()

---

# Page: Automatic Tool Call Parsing

# Automatic Tool Call Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool_calling_guide.md](docs/tool_calling_guide.md)
- [docs/tool_calling_guide_cn.md](docs/tool_calling_guide_cn.md)

</details>



## Purpose and Scope

This page documents the automatic tool call parsing mechanism available when deploying MiniMax-M2.5 with SGLang or vLLM inference engines. Automatic parsing eliminates the need for manual XML parsing by providing built-in support that transforms the model's native XML output into OpenAI-compatible API responses.

For information about:
- Defining tools in JSON Schema format, see [Tool Definition Format](#7.1)
- Manual parsing approaches for Transformers/TGI deployments, see [Manual Tool Call Parsing](#7.3)
- Executing parsed tool calls and handling results, see [Tool Execution and Results](#7.4)
- Deployment configuration for SGLang, see [SGLang Deployment](#6.2)
- Deployment configuration for vLLM, see [vLLM Deployment](#6.3)

**Sources:** [docs/tool_calling_guide.md:1-66]()

## Overview

Automatic tool call parsing is the **recommended approach** for tool calling with MiniMax-M2.5. The SGLang and vLLM inference engines provide built-in parsers that:

1. Accept standard OpenAI SDK tool definitions
2. Transform tool definitions into the model's internal XML format
3. Parse the model's XML output (`<minimax:tool_call>` tags) automatically
4. Return structured `tool_calls` objects in OpenAI-compatible format

This approach requires no manual XML parsing code and provides seamless integration with existing OpenAI SDK workflows.

**Sources:** [docs/tool_calling_guide.md:64-66]()

## Deployment Requirements

Automatic parsing is only available with specific inference engines:

| Inference Engine | Automatic Parsing Support | Configuration Required |
|------------------|---------------------------|------------------------|
| SGLang | ✓ Yes (recommended) | Built-in `minimax-m2` parser |
| vLLM | ✓ Yes (recommended) | Built-in `minimax-m2` parser |
| Transformers | ✗ No | Manual parsing required (see [7.3](#7.3)) |
| KTransformers | ✗ No | Manual parsing required (see [7.3](#7.3)) |

For deployment instructions:
- SGLang setup with parser configuration: [SGLang Deployment](#6.2)
- vLLM setup with parser configuration: [vLLM Deployment](#6.3)

**Sources:** [docs/tool_calling_guide.md:64-67]()

## Automatic Parsing Architecture

The following diagram illustrates how automatic parsing transforms tool calls from request to response:

```mermaid
flowchart TB
    subgraph "Client Layer"
        SDK["OpenAI SDK Client"]
        ToolDef["Tool Definition<br/>(JSON Schema)"]
    end
    
    subgraph "Inference Engine (SGLang/vLLM)"
        API["OpenAI-Compatible API<br/>/v1/chat/completions"]
        Transform["Built-in Transformer<br/>JSON → XML format"]
        Parser["Built-in Parser<br/>minimax-m2"]
    end
    
    subgraph "Model Processing"
        ModelInput["Model Input<br/>with &lt;tools&gt; XML tags"]
        M25["MiniMax-M2.5 Generation"]
        XMLOutput["Raw XML Output<br/>&lt;minimax:tool_call&gt;"]
    end
    
    subgraph "Response Layer"
        Structured["Structured Response<br/>message.tool_calls[]"]
        ToolCall["ToolCall Object<br/>{name, arguments}"]
    end
    
    SDK --> ToolDef
    ToolDef --> API
    SDK --> API
    
    API --> Transform
    Transform --> ModelInput
    
    ModelInput --> M25
    M25 --> XMLOutput
    
    XMLOutput --> Parser
    Parser --> Structured
    Structured --> ToolCall
    ToolCall --> SDK
    
    style Parser fill:#f9f,stroke:#333,stroke-width:2px
    style Transform fill:#f9f,stroke:#333,stroke-width:2px
```

**Automatic Parsing Flow**

The automatic parsing system handles two critical transformations transparently:

1. **Request Transformation** (`Transform` component): Converts JSON Schema tool definitions into the model's internal XML format with `<tools>` and `<tool>` tags
2. **Response Parsing** (`Parser` component): Extracts `<minimax:tool_call>` blocks from model output and converts them to OpenAI-compatible `tool_calls` objects

**Sources:** [docs/tool_calling_guide.md:176-217](), [docs/tool_calling_guide.md:218-235]()

## OpenAI SDK Integration Pattern

The basic integration pattern uses the standard OpenAI Python SDK with a modified `base_url` pointing to the local inference engine:

```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1", api_key="dummy")
```

### Tool Definition Structure

Tools are defined using the OpenAI SDK format with nested function objects:

```python
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather in a given location",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {"type": "string", "description": "City and state"},
                "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}
            },
            "required": ["location", "unit"]
        }
    }
}]
```

### Request Format

The `chat.completions.create()` method accepts `tools` and `tool_choice` parameters:

```python
response = client.chat.completions.create(
    model=client.models.list().data[0].id,
    messages=[{"role": "user", "content": "What's the weather in San Francisco?"}],
    tools=tools,
    tool_choice="auto"
)
```

**Parameters:**
- `tools`: List of tool definitions (see [Tool Definition Format](#7.1))
- `tool_choice`: Controls tool invocation behavior (`"auto"`, `"none"`, or specific tool)
- `messages`: Standard chat messages array

**Sources:** [docs/tool_calling_guide.md:15-47]()

## Response Structure

When the model generates tool calls, the response contains structured `tool_calls` objects accessible via the OpenAI SDK's response format:

```mermaid
graph TB
    Response["ChatCompletion Response"]
    Choices["response.choices[0]"]
    Message["choice.message"]
    ToolCalls["message.tool_calls[]"]
    ToolCall["tool_calls[0]"]
    Function["tool_call.function"]
    
    Response --> Choices
    Choices --> Message
    Message --> ToolCalls
    ToolCalls --> ToolCall
    ToolCall --> Function
    
    Function --> Name["function.name<br/>(str)"]
    Function --> Args["function.arguments<br/>(JSON str)"]
```

**Response Object Structure**

### Accessing Tool Calls

```python
# Access first tool call
tool_call = response.choices[0].message.tool_calls[0].function

# Extract function details
function_name = tool_call.name          # e.g., "get_weather"
function_args = tool_call.arguments     # JSON string: '{"location": "San Francisco, CA", "unit": "celsius"}'
```

### Tool Call Object Fields

| Field | Type | Description |
|-------|------|-------------|
| `tool_calls[i].id` | string | Unique identifier for the tool call |
| `tool_calls[i].type` | string | Always `"function"` |
| `tool_calls[i].function.name` | string | Function name matching tool definition |
| `tool_calls[i].function.arguments` | string | JSON-encoded argument dictionary |

**Sources:** [docs/tool_calling_guide.md:51-54]()

## Complete Workflow Example

The following diagram shows the complete end-to-end workflow for automatic tool call parsing:

```mermaid
sequenceDiagram
    participant Client as "Python Client"
    participant SDK as "OpenAI SDK"
    participant Engine as "SGLang/vLLM API"
    participant Parser as "Built-in Parser"
    participant Model as "MiniMax-M2.5"
    
    Client->>SDK: Define tools (JSON Schema)
    Client->>SDK: client.chat.completions.create(tools=tools)
    
    SDK->>Engine: POST /v1/chat/completions
    Note over SDK,Engine: Tools in OpenAI format
    
    Engine->>Engine: Transform JSON → XML format
    Note over Engine: Adds &lt;tools&gt; tags
    
    Engine->>Model: Generate with XML tool definitions
    Model->>Model: Process and generate response
    Model->>Engine: Output with &lt;minimax:tool_call&gt; tags
    
    Engine->>Parser: Parse XML output
    Parser->>Parser: Extract tool calls
    Parser->>Parser: Convert to OpenAI format
    
    Parser->>SDK: Return structured response
    Note over Parser,SDK: message.tool_calls[] populated
    
    SDK->>Client: ChatCompletion object
    Client->>Client: Access tool_calls[0].function
    Client->>Client: Parse arguments JSON
    Client->>Client: Execute tool locally
```

**Complete Example Code**

The reference implementation demonstrates the full workflow:

[docs/tool_calling_guide.md:15-62]()

Key steps:
1. **Initialize client** with local inference endpoint
2. **Define tools** using OpenAI SDK format
3. **Create mapping** from function names to implementations
4. **Send request** with `tools` parameter
5. **Access parsed response** via `tool_calls` API
6. **Execute function** with parsed arguments

**Sources:** [docs/tool_calling_guide.md:11-62]()

## Internal Format Transformation

The automatic parsing system handles format transformation in both directions without user intervention:

### Request-Time Transformation (JSON → XML)

The inference engine's built-in transformer converts:

**Input (JSON Schema):**
```json
{
  "name": "search_web",
  "parameters": {
    "type": "object",
    "properties": {
      "query_list": {"type": "array", "items": {"type": "string"}}
    }
  }
}
```

**Output (Internal XML):**
```xml
<tools>
<tool>{"name": "search_web", "parameters": {...}}</tool>
</tools>
```

### Response-Time Parsing (XML → JSON)

The built-in parser converts:

**Model Output (XML):**
```xml
<minimax:tool_call>
<invoke name="get_weather">
<parameter name="location">San Francisco</parameter>
<parameter name="unit">celsius</parameter>
</invoke>
</minimax:tool_call>
```

**Parsed Response (OpenAI Format):**
```json
{
  "tool_calls": [{
    "function": {
      "name": "get_weather",
      "arguments": "{\"location\": \"San Francisco\", \"unit\": \"celsius\"}"
    }
  }]
}
```

**Sources:** [docs/tool_calling_guide.md:176-235]()

## Advantages Over Manual Parsing

Automatic parsing provides several benefits compared to manual XML parsing:

| Aspect | Automatic Parsing (SGLang/vLLM) | Manual Parsing (Transformers) |
|--------|----------------------------------|-------------------------------|
| **Implementation** | Zero parsing code required | Custom `parse_tool_calls()` function needed |
| **API Compatibility** | Direct OpenAI SDK integration | Raw text output requires post-processing |
| **Type Conversion** | Automatic based on schema | Manual conversion logic required |
| **Error Handling** | Built-in parser error handling | Custom error handling needed |
| **Maintenance** | Engine updates handle changes | Must track model output format changes |
| **Multi-call Support** | Automatic array handling | Manual iteration over XML blocks |
| **Development Speed** | Immediate integration | Additional development time |

### Code Complexity Comparison

**Automatic Parsing:**
```python
# Single API call, structured response
response = client.chat.completions.create(tools=tools, messages=messages)
tool_call = response.choices[0].message.tool_calls[0].function
```

**Manual Parsing (requires):**
- XML regex parsing: [docs/tool_calling_guide.md:249-393]()
- Type conversion logic: [docs/tool_calling_guide.md:259-291]()
- Parameter extraction: [docs/tool_calling_guide.md:362-383]()

The manual approach requires approximately 150 lines of parsing code compared to zero lines with automatic parsing.

**Sources:** [docs/tool_calling_guide.md:64-133](), [docs/tool_calling_guide.md:237-393]()

## Multi-Turn Conversation Handling

After receiving and executing tool calls, results must be returned to the model for final response generation. The automatic parsing system maintains compatibility with the OpenAI SDK's multi-turn conversation format:

```python
# After executing tool call
result = execute_tool(tool_call.name, json.loads(tool_call.arguments))

# Append tool result to conversation
messages.append({
    "role": "tool",
    "content": result,
    "tool_call_id": tool_call.id
})

# Continue conversation
final_response = client.chat.completions.create(
    model=model_id,
    messages=messages
)
```

The inference engine's built-in transformer handles the conversion of `role: "tool"` messages into the model's expected format with `]~b]tool` markers.

**Sources:** [docs/tool_calling_guide.md:478-480](), [docs/tool_calling_guide.md:209-213]()

## Configuration Requirements

No additional parser configuration is required beyond deploying with SGLang or vLLM. The `minimax-m2` parser is automatically enabled when these engines detect MiniMax-M2.5 model identifiers.

### Verification

To verify automatic parsing is enabled:

```python
# Check model list
models = client.models.list()
print(models.data[0].id)  # Should include "MiniMax-M2.5"

# Test tool call
response = client.chat.completions.create(
    model=models.data[0].id,
    messages=[{"role": "user", "content": "Test message"}],
    tools=[{...}]
)

# Verify tool_calls attribute exists
assert hasattr(response.choices[0].message, 'tool_calls')
```

**Sources:** [docs/tool_calling_guide.md:42-47]()

---

# Page: Manual Tool Call Parsing

# Manual Tool Call Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool_calling_guide.md](docs/tool_calling_guide.md)
- [docs/tool_calling_guide_cn.md](docs/tool_calling_guide_cn.md)

</details>



## Purpose and Scope

This document describes the manual parsing approach for extracting tool calls from MiniMax-M2.5 model outputs when using inference engines that do not provide built-in parser support. Manual parsing is required when deploying with Hugging Face Transformers, TGI, or other frameworks that lack native `minimax-m2` parser integration.

For automatic parsing using SGLang or vLLM with built-in parser support, see [Automatic Tool Call Parsing](#7.2). For tool definition formats, see [Tool Definition Format](#7.1). For executing parsed tool calls, see [Tool Execution and Results](#7.4).

**Sources:** [docs/tool_calling_guide.md:64-66]()

## When Manual Parsing is Required

Manual parsing is necessary in the following deployment scenarios:

| Deployment Method | Parser Support | Parsing Approach Required |
|-------------------|----------------|---------------------------|
| SGLang | Built-in `minimax-m2` parser | Automatic (see [7.2](#7.2)) |
| vLLM | Built-in `minimax-m2` parser | Automatic (see [7.2](#7.2)) |
| Cloud API (platform.minimax.io) | Built-in parser | Automatic (see [7.2](#7.2)) |
| Transformers | None | **Manual (this page)** |
| TGI | None | **Manual (this page)** |
| KTransformers | None | **Manual (this page)** |

Manual parsing requires directly accessing the model's raw text output and implementing XML tag extraction logic. The provided parsing functions handle the XML structure that MiniMax-M2.5 outputs when generating tool calls.

**Sources:** [docs/tool_calling_guide.md:64-66]()

```mermaid
graph TB
    Deploy["Deployment Decision"]
    
    Deploy --> CheckEngine{"Inference Engine?"}
    
    CheckEngine -->|SGLang| AutoSGLang["Automatic Parsing<br/>Built-in minimax-m2 parser"]
    CheckEngine -->|vLLM| AutoVLLM["Automatic Parsing<br/>Built-in minimax-m2 parser"]
    CheckEngine -->|Cloud API| AutoCloud["Automatic Parsing<br/>Built-in parser"]
    CheckEngine -->|Transformers/TGI/Other| ManualParse["Manual Parsing Required"]
    
    ManualParse --> UseParseFunc["Use parse_tool_calls function"]
    
    AutoSGLang --> OpenAISDK["OpenAI SDK<br/>tool_calls attribute"]
    AutoVLLM --> OpenAISDK
    AutoCloud --> OpenAISDK
    
    UseParseFunc --> ExtractXML["Extract XML tags<br/>from raw output"]
    ExtractXML --> ConvertTypes["Convert parameter types<br/>using convert_param_value"]
    ConvertTypes --> StructuredOutput["Structured tool call list"]
    
    OpenAISDK --> StructuredOutput
    
    style ManualParse fill:#fff4e1,stroke:#333,stroke-width:2px
    style UseParseFunc fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Diagram: Deployment Path Decision Tree for Tool Call Parsing**

**Sources:** [docs/tool_calling_guide.md:64-66]()

## Model Output Format

MiniMax-M2.5 generates tool calls using structured XML tags in the following format:

```xml
<minimax:tool_call>
<invoke name="function_name">
<parameter name="param_name_1">param_value_1</parameter>
<parameter name="param_name_2">param_value_2</parameter>
</invoke>
</minimax:tool_call>
```

### XML Structure Components

| Component | Description | Example |
|-----------|-------------|---------|
| `<minimax:tool_call>` | Root wrapper for all tool calls in a response | Wraps entire tool call block |
| `<invoke name="...">` | Individual function invocation, with function name in the `name` attribute | `<invoke name="get_weather">` |
| `<parameter name="...">` | Parameter key-value pair, with parameter name in the `name` attribute | `<parameter name="location">San Francisco</parameter>` |

### Multi-Tool Call Example

The model can invoke multiple tools in a single response:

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

**Sources:** [docs/tool_calling_guide.md:218-233]()

```mermaid
graph TB
    RawOutput["Raw Model Output<br/>(text string)"]
    
    RawOutput --> ToolCallBlock["&lt;minimax:tool_call&gt; Block"]
    
    ToolCallBlock --> Invoke1["&lt;invoke name='function_1'&gt;"]
    ToolCallBlock --> Invoke2["&lt;invoke name='function_2'&gt;"]
    ToolCallBlock --> InvokeN["&lt;invoke name='function_N'&gt;"]
    
    Invoke1 --> Param1A["&lt;parameter name='arg1'&gt;value1&lt;/parameter&gt;"]
    Invoke1 --> Param1B["&lt;parameter name='arg2'&gt;value2&lt;/parameter&gt;"]
    
    Invoke2 --> Param2A["&lt;parameter name='arg1'&gt;value3&lt;/parameter&gt;"]
    Invoke2 --> Param2B["&lt;parameter name='arg2'&gt;value4&lt;/parameter&gt;"]
    
    InvokeN --> ParamNA["&lt;parameter name='argX'&gt;valueX&lt;/parameter&gt;"]
    
    style ToolCallBlock fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Invoke1 fill:#fff4e1,stroke:#333,stroke-width:2px
    style Invoke2 fill:#fff4e1,stroke:#333,stroke-width:2px
    style InvokeN fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Diagram: XML Structure Hierarchy in Model Output**

**Sources:** [docs/tool_calling_guide.md:218-233]()

## Core Parsing Functions

The manual parsing system consists of three functions located in the tool calling guide documentation:

### parse_tool_calls Function

The primary parsing function extracts all tool calls from raw model output.

**Function Signature:**
```python
def parse_tool_calls(model_output: str, tools: Optional[List[Dict]] = None) -> List[Dict]
```

**Parameters:**
- `model_output`: Complete raw text output from the model
- `tools`: Optional tool definition list for parameter type information, supporting two formats:
  - Direct format: `[{"name": "...", "parameters": {...}}]`
  - OpenAI format: `[{"type": "function", "function": {"name": "...", "parameters": {...}}}]`

**Returns:**
- List of dictionaries, each containing:
  - `name`: Function name (string)
  - `arguments`: Dictionary of parameter name-value pairs

**Implementation Details:**

The function uses three compiled regex patterns:

1. **tool_call_regex**: `r"<minimax:tool_call>(.*?)</minimax:tool_call>"` - Extracts entire tool call blocks
2. **invoke_regex**: `r"<invoke name=(.*?)</invoke>"` - Extracts individual function invocations
3. **parameter_regex**: `r"<parameter name=(.*?)</parameter>"` - Extracts parameter key-value pairs

**Sources:** [docs/tool_calling_guide.md:294-393]()

```mermaid
graph LR
    RawOutput["Raw Model Output<br/>(string)"]
    
    RawOutput --> QuickCheck{"Contains<br/>&lt;minimax:tool_call&gt;?"}
    
    QuickCheck -->|No| EmptyList["Return []"]
    QuickCheck -->|Yes| ToolCallRegex["tool_call_regex<br/>Extract blocks"]
    
    ToolCallRegex --> InvokeRegex["invoke_regex<br/>Extract invocations"]
    
    InvokeRegex --> ExtractName["extract_name<br/>Parse function name"]
    InvokeRegex --> LookupTool["Lookup tool definition<br/>from tools list"]
    
    LookupTool --> ParamConfig["Get param_config<br/>properties dict"]
    
    InvokeRegex --> ParamRegex["parameter_regex<br/>Extract parameters"]
    
    ParamRegex --> ExtractParamName["extract_name<br/>Parse param name"]
    ParamRegex --> GetParamValue["Get param value<br/>string"]
    
    ParamConfig --> GetParamType["Lookup param type<br/>from properties"]
    
    GetParamValue --> ConvertValue["convert_param_value<br/>Type conversion"]
    GetParamType --> ConvertValue
    
    ExtractName --> BuildResult["Build result dict<br/>{name, arguments}"]
    ExtractParamName --> BuildParamDict["Build param dict"]
    ConvertValue --> BuildParamDict
    
    BuildParamDict --> BuildResult
    BuildResult --> ResultList["List of tool calls"]
    
    style RawOutput fill:#e1f5ff,stroke:#333,stroke-width:2px
    style ConvertValue fill:#ffe1e1,stroke:#333,stroke-width:2px
    style ResultList fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Diagram: parse_tool_calls Processing Pipeline**

**Sources:** [docs/tool_calling_guide.md:294-393]()

### extract_name Helper Function

Extracts clean names from quoted or unquoted attribute values.

**Function Signature:**
```python
def extract_name(name_str: str) -> str
```

**Logic:**
1. Strip whitespace from input string
2. If surrounded by double quotes (`"`), remove them
3. If surrounded by single quotes (`'`), remove them
4. Otherwise, return as-is

**Example:**
```python
extract_name('"get_weather"')  # Returns: 'get_weather'
extract_name("'get_weather'")  # Returns: 'get_weather'
extract_name('get_weather')    # Returns: 'get_weather'
```

**Sources:** [docs/tool_calling_guide.md:249-256]()

### convert_param_value Helper Function

Converts parameter string values to appropriate Python types based on JSON Schema type definitions.

**Function Signature:**
```python
def convert_param_value(value: str, param_type: str) -> Any
```

**Type Conversion Rules:**

| JSON Schema Type | Python Type | Conversion Logic |
|------------------|-------------|------------------|
| `"string"`, `"str"`, `"text"` | `str` | Return as-is |
| `"integer"`, `"int"` | `int` | Parse with `int()`, fallback to string |
| `"number"`, `"float"` | `float` or `int` | Parse with `float()`, convert to `int` if whole number |
| `"boolean"`, `"bool"` | `bool` | Check if value is `"true"` or `"1"` (case-insensitive) |
| `"object"`, `"array"` | `dict` or `list` | Parse with `json.loads()` |
| Special value: `"null"` | `None` | Return `None` regardless of type |

**Fallback Behavior:**
- If type conversion fails, attempts JSON parsing
- If JSON parsing fails, returns original string value

**Sources:** [docs/tool_calling_guide.md:259-291]()

```mermaid
graph TB
    InputValue["Parameter Value<br/>(string)"]
    InputType["Parameter Type<br/>(from schema)"]
    
    InputValue --> CheckNull{"Value == 'null'?"}
    CheckNull -->|Yes| ReturnNone["Return None"]
    CheckNull -->|No| TypeSwitch{"param_type?"}
    
    InputType --> TypeSwitch
    
    TypeSwitch -->|string/str/text| ReturnString["Return as string"]
    TypeSwitch -->|integer/int| TryInt["Try int() conversion"]
    TypeSwitch -->|number/float| TryFloat["Try float() conversion"]
    TypeSwitch -->|boolean/bool| CheckBool["Check if 'true' or '1'"]
    TypeSwitch -->|object/array| TryJSON["Try json.loads()"]
    TypeSwitch -->|Unknown type| TryJSONFallback["Try json.loads()<br/>fallback to string"]
    
    TryInt -->|Success| ReturnInt["Return int"]
    TryInt -->|Fail| ReturnOriginal["Return original string"]
    
    TryFloat -->|Success| FloatCheck{"Is whole number?"}
    TryFloat -->|Fail| ReturnOriginal
    FloatCheck -->|Yes| ReturnIntFromFloat["Return as int"]
    FloatCheck -->|No| ReturnFloat["Return as float"]
    
    CheckBool --> ReturnBool["Return bool"]
    
    TryJSON -->|Success| ReturnParsed["Return parsed object/array"]
    TryJSON -->|Fail| ReturnOriginal
    
    TryJSONFallback -->|Success| ReturnParsed
    TryJSONFallback -->|Fail| ReturnOriginal
    
    style InputValue fill:#e1f5ff,stroke:#333,stroke-width:2px
    style TypeSwitch fill:#fff4e1,stroke:#333,stroke-width:2px
    style ReturnParsed fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Diagram: convert_param_value Type Conversion Logic**

**Sources:** [docs/tool_calling_guide.md:259-291]()

## Usage Pattern with Transformers

The typical workflow for manual parsing with the Transformers library:

**Step 1: Load Model and Tokenizer**

```python
from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained(model_id)
```

**Step 2: Prepare Request with Tool Definitions**

```python
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What's the weather like in Shanghai today?"},
]

tools = [{
    "name": "get_current_weather",
    "description": "Get the latest weather for a location",
    "parameters": {
        "type": "object", 
        "properties": {
            "location": {
                "type": "string", 
                "description": "A certain city, such as Beijing, Shanghai"
            }
        }, 
        "required": ["location"],
    }
}]

text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True,
    tools=tools
)
```

**Step 3: Send Request and Get Raw Output**

```python
import requests

payload = {
    "model": "MiniMaxAI/MiniMax-M2.5",
    "prompt": text,
    "max_tokens": 4096
}

response = requests.post(
    "http://localhost:8000/v1/completions",
    headers={"Content-Type": "application/json"},
    json=payload,
    stream=False,
)

raw_output = response.json()["choices"][0]["text"]
```

**Step 4: Parse Tool Calls**

```python
tool_calls = parse_tool_calls(raw_output, tools)

for call in tool_calls:
    function_name = call['name']
    arguments = call['arguments']
    # Execute function with arguments
```

**Sources:** [docs/tool_calling_guide.md:72-133]()

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Tokenizer as "AutoTokenizer"
    participant InferenceAPI as "Inference Endpoint<br/>(localhost:8000)"
    participant ParseFunc as "parse_tool_calls"
    
    App->>Tokenizer: apply_chat_template(messages, tools)
    Tokenizer-->>App: Formatted prompt with tool definitions
    
    App->>InferenceAPI: POST /v1/completions<br/>{prompt, max_tokens}
    InferenceAPI-->>App: Raw text output with XML tags
    
    App->>ParseFunc: parse_tool_calls(raw_output, tools)
    ParseFunc->>ParseFunc: Extract XML tags via regex
    ParseFunc->>ParseFunc: convert_param_value for each param
    ParseFunc-->>App: List[{name, arguments}]
    
    App->>App: Execute tool functions
```

**Diagram: End-to-End Manual Parsing Workflow with Transformers**

**Sources:** [docs/tool_calling_guide.md:72-133]()

## Parameter Type Conversion Examples

The `convert_param_value` function handles various parameter types from the model's string output:

### String Parameters

```python
# Input from XML: <parameter name="location">San Francisco</parameter>
# Schema type: "string"
convert_param_value("San Francisco", "string")  # Returns: "San Francisco"
```

### Integer Parameters

```python
# Input from XML: <parameter name="count">42</parameter>
# Schema type: "integer"
convert_param_value("42", "integer")  # Returns: 42 (int)
```

### Number Parameters

```python
# Input from XML: <parameter name="temperature">98.6</parameter>
# Schema type: "number"
convert_param_value("98.6", "number")  # Returns: 98.6 (float)

# Whole numbers become integers
convert_param_value("100.0", "number")  # Returns: 100 (int)
```

### Boolean Parameters

```python
# Input from XML: <parameter name="is_active">true</parameter>
# Schema type: "boolean"
convert_param_value("true", "boolean")   # Returns: True
convert_param_value("false", "boolean")  # Returns: False
convert_param_value("1", "boolean")      # Returns: True
convert_param_value("0", "boolean")      # Returns: False
```

### Array Parameters

```python
# Input from XML: <parameter name="tags">["tech", "news"]</parameter>
# Schema type: "array"
convert_param_value('["tech", "news"]', "array")  
# Returns: ["tech", "news"] (list)
```

### Object Parameters

```python
# Input from XML: <parameter name="metadata">{"key": "value"}</parameter>
# Schema type: "object"
convert_param_value('{"key": "value"}', "object")  
# Returns: {"key": "value"} (dict)
```

### Null Values

```python
# Input from XML: <parameter name="optional_param">null</parameter>
# Any schema type
convert_param_value("null", "string")   # Returns: None
convert_param_value("null", "integer")  # Returns: None
```

**Sources:** [docs/tool_calling_guide.md:259-291]()

## Error Handling

The `parse_tool_calls` function implements defensive error handling:

### Quick Check for Tool Calls

```python
if "<minimax:tool_call>" not in model_output:
    return []
```

Early exit if no tool call marker is present in the output, avoiding unnecessary regex processing.

**Sources:** [docs/tool_calling_guide.md:328-330]()

### Exception Handling

```python
try:
    # Parse XML structure
    # Extract function names
    # Convert parameter types
except Exception as e:
    print(f"Failed to parse tool calls: {e}")
    return []
```

All parsing errors are caught and logged, returning an empty list rather than raising exceptions. This allows the application to continue execution even if tool call parsing fails.

**Sources:** [docs/tool_calling_guide.md:389-391]()

### Type Conversion Fallbacks

The `convert_param_value` function uses multiple fallback layers:

1. **Primary conversion**: Attempt type-specific parsing (int, float, bool)
2. **JSON fallback**: If primary fails, try `json.loads()`
3. **String fallback**: If all parsing fails, return original string

This ensures that parameter extraction never fails completely, even if type information is incorrect or missing.

**Sources:** [docs/tool_calling_guide.md:268-291]()

## Integration with Chat Template

After parsing tool calls and executing functions, results must be formatted correctly for multi-turn conversations. The tool result message format is:

```python
{
    "role": "tool",
    "content": [
        {
            "name": function_name,
            "type": "text",
            "text": json.dumps(result_data, ensure_ascii=False)
        }
    ]
}
```

This message is appended to the conversation history and passed back to the tokenizer's `apply_chat_template` method for the next model generation turn. The chat template handles the internal format transformation described in [docs/tool_calling_guide.md:176-217]().

**Sources:** [docs/tool_calling_guide.md:478-480]()

## Complete Example

Here is a complete example demonstrating the full manual parsing workflow:

```python
# Step 1: Define tools
tools = [
    {
        "name": "get_weather",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {"type": "string"},
                "unit": {"type": "string"}
            },
            "required": ["location", "unit"]
        }
    }
]

# Step 2: Simulate model output with XML tags
model_output = """Let me help you query the weather.
<minimax:tool_call>
<invoke name="get_weather">
<parameter name="location">San Francisco</parameter>
<parameter name="unit">celsius</parameter>
</invoke>
</minimax:tool_call>"""

# Step 3: Parse tool calls using the parse_tool_calls function
tool_calls = parse_tool_calls(model_output, tools)

# Step 4: Process results
for call in tool_calls:
    print(f"Function called: {call['name']}")
    print(f"Arguments: {call['arguments']}")
    # Output:
    # Function called: get_weather
    # Arguments: {'location': 'San Francisco', 'unit': 'celsius'}
```

**Sources:** [docs/tool_calling_guide.md:398-432]()

---

# Page: Tool Execution and Results

# Tool Execution and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool_calling_guide.md](docs/tool_calling_guide.md)
- [docs/tool_calling_guide_cn.md](docs/tool_calling_guide_cn.md)

</details>



This page documents the execution of parsed tool calls and the formatting of results to return to the MiniMax-M2.5 model. After tool calls have been parsed (see [Automatic Tool Call Parsing](#7.2) or [Manual Tool Call Parsing](#7.3)), they must be executed and their results returned to the model in a specific format. This enables the model to generate a final response based on the tool execution outcomes.

For information about defining tools, see [Tool Definition Format](#7.1). For information about parsing tool calls from model output, see [Automatic Tool Call Parsing](#7.2) and [Manual Tool Call Parsing](#7.3).

## Execution Pipeline Overview

The tool execution pipeline consists of three primary phases: function mapping, execution, and result formatting. The parsed tool call (containing a function name and arguments dictionary) is mapped to an actual function implementation, executed with the provided arguments, and the result is formatted as a "tool" role message.

```mermaid
flowchart LR
    ParsedCall["Parsed Tool Call<br/>{name, arguments}"]
    FunctionMap["Function Mapping<br/>name → implementation"]
    Execute["Function Execution<br/>execute_function_call()"]
    FormatResult["Result Formatting<br/>role: tool"]
    ReturnToModel["Return to Model<br/>messages array"]
    
    ParsedCall --> FunctionMap
    FunctionMap --> Execute
    Execute --> FormatResult
    FormatResult --> ReturnToModel
    
    ReturnToModel -.->|"model generates<br/>final response"| ModelContinue["Model Continuation"]
```

**Sources:** [docs/tool_calling_guide.md:434-476]()

## Function Mapping

Function mapping translates the parsed tool call's `name` field to an actual executable function. This is typically implemented as a dictionary lookup pattern where function names (strings) map to callable implementations.

### Mapping Structure

The mapping pattern uses a dictionary where keys are tool names (matching the `name` field in tool definitions) and values are function references:

```python
tool_functions = {
    "get_weather": get_weather,
    "search_web": search_web,
    "calculate": calculate_function
}
```

This pattern allows the execution handler to dynamically dispatch to the correct function based on the parsed tool call name.

**Sources:** [docs/tool_calling_guide.md:24]()

### Execution Handler Pattern

The `execute_function_call` function serves as the execution handler. It receives the parsed function name and arguments dictionary, then dispatches to the appropriate implementation. The handler pattern includes:

1. Function name identification
2. Argument extraction from the arguments dictionary
3. Function invocation with extracted arguments
4. Result formatting

```mermaid
graph TB
    Handler["execute_function_call()<br/>(function_name, arguments)"]
    
    subgraph "Dispatch Logic"
        CheckName["Check function_name"]
        GetWeather["if 'get_weather'"]
        SearchWeb["if 'search_web'"]
        OtherFuncs["elif other functions"]
    end
    
    subgraph "Argument Extraction"
        ExtractArgs["arguments.get('param')"]
        DefaultValues["provide defaults"]
    end
    
    subgraph "Execution"
        InvokeFunc["Execute function logic"]
        BuildResult["Build result dictionary"]
    end
    
    Handler --> CheckName
    CheckName --> GetWeather
    CheckName --> SearchWeb
    CheckName --> OtherFuncs
    
    GetWeather --> ExtractArgs
    SearchWeb --> ExtractArgs
    OtherFuncs --> ExtractArgs
    
    ExtractArgs --> DefaultValues
    DefaultValues --> InvokeFunc
    InvokeFunc --> BuildResult
    
    BuildResult --> ResultDict["Return result dict<br/>{role, content}"]
```

**Sources:** [docs/tool_calling_guide.md:439-476]()

## Executing Tool Calls

The execution implementation extracts arguments from the parsed arguments dictionary and invokes the corresponding function logic. The implementation pattern shown in [docs/tool_calling_guide.md:439-476]() demonstrates two example tools:

### Weather Query Example

For the `get_weather` tool:
- Extracts `location` parameter with default "Unknown location"
- Extracts `unit` parameter with default "celsius"
- Executes weather query logic (in production, this would call a weather API)
- Returns formatted result

### Search Example

For the `search_web` tool:
- Extracts `query_list` parameter (array)
- Extracts `query_tag` parameter (array)
- Executes search logic (in production, this would call a search API)
- Returns formatted result

The execution handler returns `None` if the function name is not recognized.

**Sources:** [docs/tool_calling_guide.md:439-476]()

## Result Formatting

Tool execution results must be formatted as a specific message structure with `role: "tool"`. This format enables the model to distinguish tool results from user or assistant messages in the conversation history.

### Result Message Structure

The result format follows this structure:

```json
{
  "role": "tool",
  "content": [
    {
      "name": "function_name",
      "type": "text",
      "text": "result_data"
    }
  ]
}
```

| Field | Type | Description |
|-------|------|-------------|
| `role` | string | Must be `"tool"` to identify this as a tool result message |
| `content` | array | Array containing result objects |
| `content[].name` | string | The name of the tool that was executed |
| `content[].type` | string | Content type, typically `"text"` |
| `content[].text` | string | The actual result data, often JSON-serialized |

```mermaid
graph TB
    ToolResult["Tool Execution Result"]
    
    subgraph "Message Structure"
        RoleField["role: 'tool'"]
        ContentArray["content: []"]
        
        subgraph "Content Object"
            NameField["name: function_name"]
            TypeField["type: 'text'"]
            TextField["text: result_data"]
        end
    end
    
    ToolResult --> RoleField
    ToolResult --> ContentArray
    ContentArray --> NameField
    ContentArray --> TypeField
    ContentArray --> TextField
    
    TextField -.->|"often JSON.dumps()"| JSONSerialized["JSON-serialized data"]
```

**Sources:** [docs/tool_calling_guide.md:445-459](), [docs/tool_calling_guide.md:464-473]()

### Weather Query Result Example

For the `get_weather` tool, the result is formatted as:

```python
{
    "role": "tool", 
    "content": [
        {
            "name": "get_weather",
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

The `text` field contains a JSON-serialized representation of the structured result data.

**Sources:** [docs/tool_calling_guide.md:445-459]()

### Search Result Example

For the `search_web` tool, the result is formatted as:

```python
{
    "role": "tool",
    "content": [
        {
            "name": "search_web",
            "type": "text",
            "text": f"Search keywords: {query_list}, Category: {query_tag}\nSearch results: Relevant information found"
        }
    ]
}
```

The `text` field can contain either JSON-serialized data or formatted text strings, depending on the tool's requirements.

**Sources:** [docs/tool_calling_guide.md:464-473]()

## Returning Results to the Model

After execution and formatting, tool results must be appended to the conversation message history. This enables the model to access the tool execution results in subsequent interactions and generate a final response based on the tool outputs.

### Message History Integration

The tool result message (with `role: "tool"`) is added to the messages array that is passed back to the model. The typical conversation flow is:

1. User message with initial query
2. Assistant message containing tool calls (parsed from model output)
3. Tool result message(s) with execution results
4. Model continuation to generate final response

```mermaid
sequenceDiagram
    participant User
    participant System as "System/Application"
    participant Model as "MiniMax-M2.5"
    participant Tool as "Tool Function"
    
    User->>System: "Initial query"
    System->>Model: messages with user query + tools
    Model->>System: Response with tool calls
    Note over System: Parse tool calls<br/>(automatic or manual)
    System->>Tool: execute_function_call(name, args)
    Tool->>System: Return result
    Note over System: Format as role: tool message
    System->>Model: messages + tool result
    Model->>System: Final response using tool data
    System->>User: Final response
```

**Sources:** [docs/tool_calling_guide.md:478-480]()

### Chat Template Format

The concatenation format for tool result messages follows the chat template structure defined in the model's tokenizer configuration. The tool result messages use the `]~b]tool` marker in the internal format. See the model's `chat_template.jinja` file for the complete concatenation format specification.

**Sources:** [docs/tool_calling_guide.md:480]()

## Multi-Turn Tool Calling Workflow

Tool calling often involves multiple turns where the model may request multiple tool executions, receive results, and potentially request additional tools before generating the final response.

### Complete Workflow Example

The following diagram illustrates the complete multi-turn workflow from initial request through tool execution to final response:

```mermaid
graph TB
    UserQuery["User Query<br/>'Weather in SF?'"]
    
    subgraph "Turn 1: Initial Request"
        SendToModel1["Send to Model<br/>messages + tools"]
        ModelOutput1["Model Output<br/>with tool_call tags"]
        Parse1["parse_tool_calls()"]
        ParsedCalls["Parsed Calls<br/>[{name, arguments}]"]
    end
    
    subgraph "Turn 2: Execution"
        FunctionMap["Function Mapping<br/>tool_functions dict"]
        ExecuteCall["execute_function_call()"]
        FormatResult["Format Result<br/>role: tool"]
        AppendHistory["Append to messages[]"]
    end
    
    subgraph "Turn 3: Final Response"
        SendToModel2["Send to Model<br/>messages + tool result"]
        ModelOutput2["Model Output<br/>final response text"]
        ReturnToUser["Return to User"]
    end
    
    UserQuery --> SendToModel1
    SendToModel1 --> ModelOutput1
    ModelOutput1 --> Parse1
    Parse1 --> ParsedCalls
    
    ParsedCalls --> FunctionMap
    FunctionMap --> ExecuteCall
    ExecuteCall --> FormatResult
    FormatResult --> AppendHistory
    
    AppendHistory --> SendToModel2
    SendToModel2 --> ModelOutput2
    ModelOutput2 --> ReturnToUser
```

**Sources:** [docs/tool_calling_guide.md:15-62]()

### Example Implementation Flow

The complete implementation flow from the OpenAI SDK example in [docs/tool_calling_guide.md:15-55]() demonstrates:

1. **Initial Request**: Send user query with tool definitions to model
2. **Parse Response**: Extract `tool_calls` from response (automatic parsing with vLLM/SGLang)
3. **Execute**: Call `get_weather(**json.loads(tool_call.arguments))`
4. **Format Result**: Create tool role message
5. **Return to Model**: Append tool result to messages and send back to model
6. **Final Response**: Model generates response using tool data

The OpenAI SDK handles the automatic message history management when using built-in parsers (vLLM/SGLang). When using manual parsing (Transformers/TGI), the application must explicitly manage the message history array.

**Sources:** [docs/tool_calling_guide.md:15-62](), [docs/tool_calling_guide.md:64-133]()

### Iteration Patterns

Multi-tool scenarios may require iteration:

- **Sequential Tools**: Model requests Tool A, receives result, then requests Tool B based on Tool A's result
- **Parallel Tools**: Model requests multiple tools in a single output (multiple `<invoke>` blocks within one `<minimax:tool_call>`)
- **Iterative Refinement**: Model requests tool, evaluates result, requests same tool with refined parameters

The execution handler processes all tool calls in the parsed list, formats all results, and returns them together to the model for the next turn.

**Sources:** [docs/tool_calling_guide.md:222-233]()

## Error Handling

The execution handler should implement error handling for:

- **Unknown Function Names**: Return `None` or error message when function name is not in the mapping
- **Missing Arguments**: Use `.get()` with defaults to handle missing required parameters
- **Execution Failures**: Catch exceptions during tool execution and format as error result messages
- **Type Conversion Errors**: Handle cases where argument types don't match expected types

The error result should still follow the `role: "tool"` format so the model can process the error information and potentially retry or inform the user.

**Sources:** [docs/tool_calling_guide.md:439-476]()

---

# Page: Training Architecture

# Training Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the training architecture that produced MiniMax-M2.5, focusing on the Forge RL framework, training environment design, reinforcement learning algorithms, and optimization techniques. The training system is designed specifically for agent-native reinforcement learning, enabling the model to learn from hundreds of thousands of real-world environments across diverse programming languages and task types.

This page covers the conceptual architecture and design principles of the training system. For information about the trained model's deployment, see [Local Deployment](#6). For benchmarks demonstrating the results of this training approach, see [Performance and Benchmarks](#9).

**Sources:** [README.md:1-250]()

---

## Training Pipeline Overview

The MiniMax-M2.5 training pipeline employs a reinforcement learning approach operating at unprecedented scale. The system processes over 200,000 real-world training environments spanning 10+ programming languages and multiple domains including coding, search, tool use, and office work.

```mermaid
graph TB
    subgraph "Training Data Sources"
        Envs["200k+ Real-World Environments<br/>10+ programming languages"]
        Coding["Full Development Lifecycle<br/>0-to-1, 1-to-10, 10-to-90, 90-to-100"]
        Platforms["Multi-Platform Coverage<br/>Web, Android, iOS, Windows"]
        Office["Professional Workflows<br/>Word, PowerPoint, Excel"]
    end
    
    subgraph "Forge RL Framework"
        Intermediary["Intermediary Layer<br/>Decouples engine from agent"]
        Agents["Arbitrary Agent Integration<br/>Multiple scaffolds & tools"]
        Scheduler["Asynchronous Scheduler<br/>Throughput optimization"]
    end
    
    subgraph "Training Components"
        CISPO["CISPO Algorithm<br/>MoE stability during training"]
        ProcessReward["Process Reward Mechanism<br/>Long-context credit assignment"]
        TimeEval["Task Completion Time<br/>Intelligence-speed trade-off"]
    end
    
    subgraph "Optimization Layer"
        TreeMerge["Tree-Structured Merging<br/>40x training speedup"]
        AsyncOpt["Async Scheduling<br/>Throughput vs off-policy balance"]
    end
    
    subgraph "Model Outputs"
        M25["MiniMax-M2.5<br/>220GB, 50 TPS"]
        M25L["MiniMax-M2.5-Lightning<br/>100 TPS"]
    end
    
    Envs --> Intermediary
    Coding --> Intermediary
    Platforms --> Intermediary
    Office --> Intermediary
    
    Intermediary --> Agents
    Agents --> Scheduler
    
    Scheduler --> CISPO
    Scheduler --> ProcessReward
    Scheduler --> TimeEval
    
    CISPO --> TreeMerge
    ProcessReward --> TreeMerge
    TimeEval --> TreeMerge
    
    TreeMerge --> AsyncOpt
    AsyncOpt --> M25
    AsyncOpt --> M25L
```

**Training Architecture Overview**

The pipeline begins with diverse training environments and flows through the Forge framework's intermediary layer, which decouples the training engine from specific agent implementations. Training components (CISPO, process rewards, time evaluation) operate within this framework, and optimization techniques (tree merging, async scheduling) accelerate the training process by approximately 40x.

**Sources:** [README.md:79-80](), [README.md:145-161]()

---

## Forge RL Framework Architecture

Forge is an agent-native reinforcement learning framework designed specifically for training models to operate effectively across diverse agent scaffolds and tool environments. The framework's defining characteristic is its intermediary layer architecture, which enables complete decoupling between the training-inference engine and agent implementations.

```mermaid
graph TB
    subgraph "Agent Scaffold Layer"
        Scaffold1["Agent Scaffold A<br/>e.g., Claude Code"]
        Scaffold2["Agent Scaffold B<br/>e.g., Droid"]
        Scaffold3["Agent Scaffold C<br/>e.g., OpenCode"]
        ScaffoldN["Agent Scaffold N<br/>Custom implementations"]
    end
    
    subgraph "Intermediary Layer"
        Interface["Standardized Interface<br/>Arbitrary agent integration"]
        Adapter["Agent Adapters<br/>Scaffold-specific bindings"]
        Coordinator["Task Coordinator<br/>Environment management"]
    end
    
    subgraph "Training Engine"
        Inference["Training-Inference Engine<br/>Model generation"]
        Sampling["Sample Collection<br/>Trajectory gathering"]
        RLAlgo["RL Algorithm Core<br/>CISPO implementation"]
    end
    
    subgraph "Tool & Environment Layer"
        Tools["Tool Sets<br/>Search, code execution, office"]
        Envs["Environment Instances<br/>200k+ real-world tasks"]
        Validation["Validation Systems<br/>Task completion checks"]
    end
    
    Scaffold1 --> Adapter
    Scaffold2 --> Adapter
    Scaffold3 --> Adapter
    ScaffoldN --> Adapter
    
    Adapter --> Interface
    Interface --> Coordinator
    
    Coordinator <--> Inference
    Inference --> Sampling
    Sampling --> RLAlgo
    RLAlgo --> Inference
    
    Coordinator --> Tools
    Coordinator --> Envs
    Tools --> Validation
    Envs --> Validation
    Validation --> Sampling
```

**Forge Framework: Intermediary Layer Architecture**

The intermediary layer serves as an abstraction that allows the training engine to interact with any agent implementation through a standardized interface. This design enables model generalization across different scaffolding approaches while optimizing training throughput through asynchronous scheduling.

### Key Design Principles

| Component | Purpose | Benefit |
|-----------|---------|---------|
| Intermediary Layer | Decouples engine from agent | Enables arbitrary agent integration |
| Agent Adapters | Scaffold-specific bindings | Supports diverse evaluation harnesses |
| Asynchronous Scheduler | Non-blocking sample collection | Balances throughput vs off-policyness |
| Standardized Interface | Uniform agent communication | Optimizes cross-scaffold generalization |

The framework allows training with one agent implementation while ensuring the model generalizes to other scaffolds. For example, M2.5 was trained using internal infrastructure but achieves strong performance on Droid (79.7% on SWE-Bench Verified) and OpenCode (76.1%) scaffolds without scaffold-specific fine-tuning.

**Sources:** [README.md:147-149](), [README.md:91-93]()

---

## Training Environment Architecture

The training environments span multiple dimensions of complexity, covering the full software development lifecycle and diverse professional workflows. This architectural breadth enables the model to learn general problem-solving strategies rather than task-specific heuristics.

```mermaid
graph LR
    subgraph "Programming Languages"
        direction TB
        Python["Python"]
        Java["Java"]
        JavaScript["JavaScript"]
        TypeScript["TypeScript"]
        Go["Go"]
        Rust["Rust"]
        CPP["C/C++"]
        Others["Kotlin, PHP<br/>Lua, Dart, Ruby"]
    end
    
    subgraph "Development Lifecycle Stages"
        direction TB
        Stage1["0-to-1<br/>System Design & Setup"]
        Stage2["1-to-10<br/>Core Development"]
        Stage3["10-to-90<br/>Feature Iteration"]
        Stage4["90-to-100<br/>Testing & Review"]
    end
    
    subgraph "Platform Coverage"
        direction TB
        Web["Web<br/>Frontend & Backend"]
        Android["Android<br/>Mobile apps"]
        iOS["iOS<br/>Mobile apps"]
        Windows["Windows<br/>Desktop apps"]
    end
    
    subgraph "Technical Layers"
        direction TB
        ServerAPI["Server APIs"]
        BusinessLogic["Business Logic"]
        Database["Database Systems"]
        UI["User Interface"]
    end
    
    subgraph "200k+ Environments"
        RealWorld["Real-World Tasks<br/>Company operations"]
    end
    
    Python --> RealWorld
    Java --> RealWorld
    JavaScript --> RealWorld
    TypeScript --> RealWorld
    Go --> RealWorld
    Rust --> RealWorld
    CPP --> RealWorld
    Others --> RealWorld
    
    Stage1 --> RealWorld
    Stage2 --> RealWorld
    Stage3 --> RealWorld
    Stage4 --> RealWorld
    
    Web --> RealWorld
    Android --> RealWorld
    iOS --> RealWorld
    Windows --> RealWorld
    
    ServerAPI --> RealWorld
    BusinessLogic --> RealWorld
    Database --> RealWorld
    UI --> RealWorld
```

**Training Environment Diversity Matrix**

The 200,000+ environments are not simple bug-fixing tasks but represent complete, real-world projects that require multi-step planning, system design, and execution across multiple technical layers.

### Environment Coverage Details

**Programming Languages (10+):**
- Core languages: Python, Java, JavaScript, TypeScript
- Systems languages: Go, C, C++, Rust
- Additional languages: Kotlin, PHP, Lua, Dart, Ruby

**Development Lifecycle Coverage:**
1. **0-to-1 (System Design):** Architecture planning, environment setup, initial scaffolding
2. **1-to-10 (Core Development):** Implementing core functionality, establishing patterns
3. **10-to-90 (Feature Iteration):** Adding features, refactoring, performance optimization
4. **90-to-100 (Quality Assurance):** Code review, testing, system validation

**Platform and Layer Coverage:**
- **Platforms:** Web (frontend/backend), Android, iOS, Windows
- **Technical Layers:** Server APIs, business logic, databases, user interfaces

These environments extend beyond webpage demos to include full-stack, production-grade systems that reflect actual software engineering workflows.

**Sources:** [README.md:79-80](), [README.md:145]()

---

## CISPO Algorithm for MoE Stability

The MiniMax-M2.5 model employs a Mixture-of-Experts (MoE) architecture, which presents unique stability challenges during reinforcement learning training. The CISPO (Constrained Policy Optimization for Sparse Models) algorithm was specifically designed to maintain training stability for MoE models during large-scale RL.

```mermaid
graph TB
    subgraph "Policy Update Phase"
        CurrentPolicy["Current Policy π_old<br/>MoE model state"]
        Samples["Collected Samples<br/>Environment trajectories"]
        Advantages["Advantage Estimation<br/>Q-values & baselines"]
    end
    
    subgraph "CISPO Constraints"
        ExpertLoad["Expert Load Balancing<br/>Prevents expert collapse"]
        KLDivergence["KL Divergence Constraint<br/>Limits policy deviation"]
        SparsityReg["Sparsity Regularization<br/>Maintains expert specialization"]
    end
    
    subgraph "Optimization Step"
        Objective["Policy Objective<br/>Maximize expected return"]
        ConstrainedOpt["Constrained Optimization<br/>Subject to CISPO constraints"]
        UpdatedPolicy["Updated Policy π_new<br/>Improved model state"]
    end
    
    subgraph "Stability Monitoring"
        ExpertUtil["Expert Utilization<br/>Usage distribution metrics"]
        GradNorms["Gradient Norms<br/>Training stability indicators"]
        PerformanceTrack["Performance Tracking<br/>Task completion metrics"]
    end
    
    CurrentPolicy --> Samples
    Samples --> Advantages
    
    Advantages --> Objective
    
    Objective --> ConstrainedOpt
    ExpertLoad --> ConstrainedOpt
    KLDivergence --> ConstrainedOpt
    SparsityReg --> ConstrainedOpt
    
    ConstrainedOpt --> UpdatedPolicy
    
    UpdatedPolicy --> ExpertUtil
    UpdatedPolicy --> GradNorms
    UpdatedPolicy --> PerformanceTrack
    
    ExpertUtil -.->|"Feedback"| ExpertLoad
    GradNorms -.->|"Feedback"| KLDivergence
    PerformanceTrack -.->|"Feedback"| Objective
```

**CISPO Algorithm Flow for MoE Training Stability**

### Algorithm Characteristics

The CISPO algorithm addresses three primary challenges in MoE reinforcement learning:

1. **Expert Collapse Prevention:** Without careful constraint design, certain experts may become underutilized during RL training, reducing model capacity. CISPO maintains balanced expert utilization through load balancing constraints.

2. **Policy Stability:** Large policy updates can destabilize MoE models more severely than dense models. CISPO employs KL divergence constraints to limit per-update policy changes.

3. **Expert Specialization:** The algorithm preserves the sparsity properties that make MoE architectures efficient, preventing all experts from converging to similar behaviors.

### Training Stability Metrics

| Metric | Purpose | Constraint Type |
|--------|---------|-----------------|
| Expert Load Balance | Ensures uniform expert utilization | Hard constraint |
| KL Divergence | Limits policy deviation from previous iteration | Soft constraint |
| Sparsity Coefficient | Maintains expert specialization patterns | Regularization term |
| Gradient Norm | Monitors training stability | Monitoring only |

The CISPO algorithm has been in use since early 2024 and has proven effective for training large MoE models across multiple model generations (M2, M2.1, M2.5).

**Sources:** [README.md:156-157]()

---

## Process Reward Mechanism

Long-context agent trajectories present a significant credit assignment challenge in reinforcement learning. When an agent performs dozens or hundreds of steps to complete a task, determining which intermediate steps contributed to success (or failure) is non-trivial. The process reward mechanism addresses this challenge through fine-grained quality monitoring.

```mermaid
graph TB
    subgraph "Agent Trajectory"
        Step1["Step 1<br/>Initial action"]
        Step2["Step 2<br/>Intermediate action"]
        StepN["Step N<br/>Final action"]
        Outcome["Task Outcome<br/>Success/Failure"]
    end
    
    subgraph "Process Reward Evaluation"
        Monitor["Generation Quality Monitor<br/>Per-step evaluation"]
        Context["Context Utilization<br/>Relevance scoring"]
        Progress["Progress Assessment<br/>Goal advancement"]
    end
    
    subgraph "Reward Signal Computation"
        StepReward1["r_1<br/>Step 1 reward"]
        StepReward2["r_2<br/>Step 2 reward"]
        StepRewardN["r_N<br/>Step N reward"]
        OutcomeReward["r_final<br/>Task completion"]
    end
    
    subgraph "Credit Assignment"
        Advantages["Advantage Calculation<br/>GAE with process rewards"]
        PolicyGrad["Policy Gradient<br/>Step-specific updates"]
        ValueUpdate["Value Function Update<br/>Temporal difference learning"]
    end
    
    Step1 --> Monitor
    Step2 --> Monitor
    StepN --> Monitor
    
    Monitor --> Context
    Context --> Progress
    
    Progress --> StepReward1
    Progress --> StepReward2
    Progress --> StepRewardN
    Outcome --> OutcomeReward
    
    Step1 --> StepReward1
    Step2 --> StepReward2
    StepN --> StepRewardN
    
    StepReward1 --> Advantages
    StepReward2 --> Advantages
    StepRewardN --> Advantages
    OutcomeReward --> Advantages
    
    Advantages --> PolicyGrad
    Advantages --> ValueUpdate
```

**Process Reward Mechanism for Long-Context Credit Assignment**

### Reward Components

The process reward system evaluates multiple aspects of generation quality at each step:

**Generation Quality Metrics:**
- **Syntactic Correctness:** Valid code/command syntax
- **Semantic Appropriateness:** Actions aligned with task goals
- **Context Utilization:** Effective use of available information
- **Progress Indicators:** Movement toward task completion

**Temporal Structure:**
```
Total Reward = Σ(process_rewards_t) + outcome_reward
```

Where:
- `process_rewards_t` are computed at each timestep t based on generation quality
- `outcome_reward` is the final task completion signal (success/failure)

### Credit Assignment Benefits

| Challenge | Traditional RL | Process Reward Approach |
|-----------|----------------|-------------------------|
| Long trajectories | Sparse reward only at end | Dense feedback throughout |
| Failure diagnosis | Unknown which step failed | Per-step quality signals |
| Sample efficiency | Requires many completions | Learns from partial trajectories |
| Policy optimization | Coarse gradient signal | Fine-grained policy updates |

The process reward mechanism enables the model to learn from both successful and failed trajectories, extracting value from intermediate steps even when the final outcome is negative. This significantly improves sample efficiency in long-horizon agent tasks.

**Sources:** [README.md:157]()

---

## Task Completion Time Optimization

Beyond pure capability metrics, the training system explicitly optimizes for task completion time, balancing model intelligence with response speed. This optimization aligns the model's behavior with real-world user experience constraints.

```mermaid
graph TB
    subgraph "Task Execution Trajectory"
        Start["Task Start"]
        Decision1["Decision Point 1<br/>Action selection"]
        Decision2["Decision Point 2<br/>Action selection"]
        DecisionN["Decision Point N<br/>Action selection"]
        Complete["Task Completion"]
    end
    
    subgraph "Time Evaluation Metrics"
        TotalTokens["Total Token Usage<br/>Σ(input + output tokens)"]
        NumRounds["Number of Rounds<br/>Tool calls & iterations"]
        WallClock["Wall Clock Time<br/>End-to-end duration"]
    end
    
    subgraph "Efficiency Signals"
        TokenEff["Token Efficiency Score<br/>Tokens per success"]
        RoundEff["Round Efficiency Score<br/>Rounds per success"]
        TimeReward["Time Penalty<br/>Excessive duration"]
    end
    
    subgraph "Training Objectives"
        Intelligence["Capability Objective<br/>Task success rate"]
        Speed["Speed Objective<br/>Minimize completion time"]
        Combined["Combined Objective<br/>Intelligence × Speed"]
    end
    
    Start --> Decision1
    Decision1 --> Decision2
    Decision2 --> DecisionN
    DecisionN --> Complete
    
    Complete --> TotalTokens
    Complete --> NumRounds
    Complete --> WallClock
    
    TotalTokens --> TokenEff
    NumRounds --> RoundEff
    WallClock --> TimeReward
    
    TokenEff --> Speed
    RoundEff --> Speed
    TimeReward --> Speed
    
    Speed --> Combined
    Intelligence --> Combined
```

**Task Completion Time Optimization Framework**

### Performance Metrics

The training system tracks three complementary time metrics:

1. **Token Usage:** Total input and output tokens consumed during task execution
2. **Interaction Rounds:** Number of tool calls or agent iterations required
3. **Wall Clock Time:** Actual elapsed time from start to completion

### Optimization Trade-offs

The model learns to balance multiple competing objectives:

| Objective | Measurement | Training Incentive |
|-----------|-------------|-------------------|
| Task Success | Binary completion | Primary reward signal |
| Token Efficiency | Tokens per task | Minimize unnecessary generation |
| Round Efficiency | Iterations per task | Direct action selection |
| Response Speed | Inference time | Concise reasoning paths |

### Real-World Performance Impact

The time optimization in training translates to measurable user-facing improvements:

**SWE-Bench Verified Results:**
- **M2.5 Token Usage:** 3.52M tokens per task (average)
- **M2.1 Token Usage:** 3.72M tokens per task (average)
- **Token Reduction:** 5.4% fewer tokens
- **M2.5 Runtime:** 22.8 minutes per task (average)
- **M2.1 Runtime:** 31.3 minutes per task (average)
- **Speed Improvement:** 37% faster task completion

**Multi-Task Search Efficiency:**
- Across BrowseComp, Wide Search, and RISE benchmarks
- M2.5 uses approximately 20% fewer rounds than M2.1
- Achieves better results with more direct reasoning paths

This optimization ensures the model not only solves problems correctly but does so with efficient decomposition and minimal unnecessary exploration.

**Sources:** [README.md:157](), [README.md:109](), [README.md:127-128]()

---

## Tree-Structured Merging Optimization

The tree-structured merging strategy is a key training optimization that achieves approximately 40x speedup in RL training. This technique addresses the computational bottleneck of processing large numbers of similar agent trajectories.

```mermaid
graph TB
    subgraph "Naive Sequential Processing"
        Traj1["Trajectory 1<br/>Full sequence"]
        Traj2["Trajectory 2<br/>Full sequence"]
        Traj3["Trajectory 3<br/>Full sequence"]
        Sequential["Sequential Processing<br/>O(N × L) complexity"]
    end
    
    subgraph "Tree-Structured Approach"
        CommonPrefix["Common Prefix<br/>Shared trajectory start"]
        Branch1["Branch 1<br/>Divergence point 1"]
        Branch2["Branch 2<br/>Divergence point 2"]
        Branch3["Branch 3<br/>Divergence point 3"]
    end
    
    subgraph "Merging Strategy"
        Identify["Identify Common Prefixes<br/>Trajectory alignment"]
        TreeStruct["Build Tree Structure<br/>Prefix → branches"]
        BatchProcess["Batch Processing<br/>Process common paths once"]
    end
    
    subgraph "Speedup Analysis"
        BeforeOpt["Before: O(N × L)<br/>N trajectories, L length"]
        AfterOpt["After: O(T × B)<br/>T tree nodes, B branches"]
        Speedup["Achieved: ~40x speedup<br/>Production training"]
    end
    
    Traj1 --> Sequential
    Traj2 --> Sequential
    Traj3 --> Sequential
    
    Traj1 -.->|"Extract common"| CommonPrefix
    Traj2 -.->|"Extract common"| CommonPrefix
    Traj3 -.->|"Extract common"| CommonPrefix
    
    CommonPrefix --> Branch1
    CommonPrefix --> Branch2
    CommonPrefix --> Branch3
    
    CommonPrefix --> Identify
    Identify --> TreeStruct
    TreeStruct --> BatchProcess
    
    Sequential --> BeforeOpt
    BatchProcess --> AfterOpt
    AfterOpt --> Speedup
```

**Tree-Structured Merging Strategy for RL Training Acceleration**

### Optimization Mechanism

Many agent trajectories share common prefixes, especially in the early stages of task execution. Instead of processing each trajectory independently, the tree-structured approach:

1. **Identifies Common Prefixes:** Analyzes trajectory sets to find shared subsequences
2. **Builds Tree Structure:** Organizes trajectories into a tree where common paths are shared nodes
3. **Batch Processes Shared Paths:** Computes gradients for common prefixes only once
4. **Branches at Divergence:** Processes unique trajectory segments independently

### Complexity Reduction

**Traditional Approach:**
- Process N trajectories of average length L
- Computational complexity: O(N × L)
- Each trajectory processed independently

**Tree-Structured Approach:**
- Build tree with T nodes covering N trajectories
- Process each unique path segment once
- Computational complexity: O(T × B), where B is average branching factor
- Typically T × B << N × L

### Implementation Considerations

| Aspect | Design Choice | Rationale |
|--------|---------------|-----------|
| Prefix Detection | Dynamic programming alignment | Efficient common substring finding |
| Tree Construction | Online incremental building | Supports streaming trajectories |
| Memory Management | Shared tensor storage | Reduces memory overhead |
| Gradient Propagation | Tree-based backpropagation | Maintains gradient correctness |

The 40x speedup is achieved in production training environments where many agent attempts explore similar initial strategies before diverging based on environment feedback or tool outputs.

**Sources:** [README.md:149]()

---

## Asynchronous Scheduling Architecture

The Forge framework employs sophisticated asynchronous scheduling to maximize training throughput while managing the trade-off between system efficiency and sample off-policyness.

```mermaid
graph TB
    subgraph "Training Engine Pool"
        Engine1["Inference Engine 1<br/>GPU cluster A"]
        Engine2["Inference Engine 2<br/>GPU cluster B"]
        EngineN["Inference Engine N<br/>GPU cluster N"]
    end
    
    subgraph "Async Scheduler"
        Queue["Task Queue<br/>Environment instances"]
        Dispatcher["Dispatcher<br/>Load balancing"]
        ResultCollector["Result Collector<br/>Trajectory aggregation"]
    end
    
    subgraph "Environment Pool"
        Env1["Environment 1<br/>Task A"]
        Env2["Environment 2<br/>Task B"]
        EnvM["Environment M<br/>Task M"]
    end
    
    subgraph "Policy Synchronization"
        PolicyVersion["Policy Version<br/>Current model θ_t"]
        SyncCheck["Sync Check<br/>Off-policy detection"]
        VersionControl["Version Control<br/>Policy updates"]
    end
    
    subgraph "Optimization Control"
        Throughput["Throughput Target<br/>Samples per second"]
        OffPolicyBound["Off-Policy Bound<br/>Max version gap"]
        Rebalance["Dynamic Rebalancing<br/>Scheduler adjustment"]
    end
    
    Env1 --> Queue
    Env2 --> Queue
    EnvM --> Queue
    
    Queue --> Dispatcher
    
    Dispatcher --> Engine1
    Dispatcher --> Engine2
    Dispatcher --> EngineN
    
    Engine1 --> ResultCollector
    Engine2 --> ResultCollector
    EngineN --> ResultCollector
    
    PolicyVersion --> Engine1
    PolicyVersion --> Engine2
    PolicyVersion --> EngineN
    
    ResultCollector --> SyncCheck
    SyncCheck --> VersionControl
    VersionControl --> PolicyVersion
    
    ResultCollector --> Throughput
    SyncCheck --> OffPolicyBound
    
    Throughput --> Rebalance
    OffPolicyBound --> Rebalance
    Rebalance --> Dispatcher
```

**Asynchronous Scheduling Architecture for Throughput Optimization**

### Scheduling Strategy

The asynchronous scheduler balances two competing objectives:

1. **Maximize Throughput:** Process as many environment samples as possible per unit time
2. **Minimize Off-Policyness:** Ensure collected samples remain relevant to current policy

### Off-Policy Management

**Policy Version Tracking:**
- Each sample is tagged with the policy version (θ_t) used to generate it
- Policy updates occur asynchronously with sample collection
- Scheduler monitors the version gap between collecting engines and current policy

**Off-Policy Bounds:**
```
max_version_gap = current_policy_version - sample_policy_version
```

When `max_version_gap` exceeds a threshold, the scheduler either:
- Discards outdated samples
- Applies importance sampling corrections
- Pauses sample collection to sync policies

### Dynamic Load Balancing

| Component | Function | Optimization Target |
|-----------|----------|-------------------|
| Task Queue | Environment buffering | Smooth workload distribution |
| Dispatcher | Engine assignment | Minimize idle time |
| Result Collector | Trajectory aggregation | Efficient batch formation |
| Sync Check | Version monitoring | Off-policy detection |
| Rebalancer | Dynamic adjustment | Throughput-quality trade-off |

The scheduler dynamically adjusts the rate of policy updates and sample collection to maintain optimal training efficiency. Faster environment rollouts increase throughput but may introduce off-policyness; slower rollouts ensure fresh samples but reduce training speed.

**Sources:** [README.md:149]()

---

## Training Scale and Results

The RL scaling approach implemented through the Forge framework delivers measurable improvements in model capability, as evidenced by performance progression across model generations.

### Capability Progression

**SWE-Bench Verified Performance:**
| Model | Release Date | Score | Improvement |
|-------|-------------|-------|-------------|
| M2 | Late October 2024 | ~70% | Baseline |
| M2.1 | December 2024 | ~75% | +5 percentage points |
| M2.5 | February 2025 | 80.2% | +5.2 percentage points |

The 3.5-month development cycle from M2 to M2.5 demonstrates rapid capability scaling through RL training across the expanding environment set.

### Training Environment Growth

The training system continuously expands its environment coverage:
- **Current Scale:** 200,000+ real-world environments
- **Language Coverage:** 10+ programming languages
- **Domain Coverage:** Coding, search, tool use, office work
- **Lifecycle Coverage:** Full development cycle (0-to-1 through 90-to-100)

**Company Integration:**
- 30% of overall company tasks autonomously completed by M2.5
- Functions covered: R&D, product, sales, HR, finance
- 80% of newly committed code generated by M2.5 in coding scenarios

### Efficiency Metrics

**Training Optimizations Impact:**
- **Tree-Structured Merging:** 40x training speedup
- **Asynchronous Scheduling:** Maximized sample throughput
- **CISPO Algorithm:** Stable large-scale MoE training
- **Process Rewards:** Improved sample efficiency in long-horizon tasks

**Model Output Efficiency:**
- Token efficiency: 3.52M tokens per SWE-Bench task (M2.5) vs 3.72M (M2.1)
- Round efficiency: ~20% fewer rounds in search tasks
- Time efficiency: 37% faster task completion

The training architecture has proven capable of rapid iteration and consistent capability improvements, positioning the system for continued scaling.

**Sources:** [README.md:137-141](), [README.md:177-178](), [README.md:127-128](), [README.md:109]()

---

## Summary

The MiniMax-M2.5 training architecture represents a comprehensive system for agent-native reinforcement learning at scale. Key architectural components include:

1. **Forge RL Framework:** Intermediary layer architecture that decouples training engines from agent implementations, enabling generalization across diverse scaffolds and tools.

2. **Training Environment Diversity:** 200,000+ real-world environments spanning 10+ programming languages, multiple platforms, and complete development lifecycles.

3. **CISPO Algorithm:** Specialized reinforcement learning algorithm ensuring MoE model stability during large-scale training.

4. **Process Reward Mechanism:** Fine-grained quality monitoring for effective credit assignment in long-context agent trajectories.

5. **Task Completion Time Optimization:** Explicit training objective balancing model intelligence with response speed.

6. **Tree-Structured Merging:** Optimization technique achieving 40x training speedup by efficiently processing similar trajectories.

7. **Asynchronous Scheduling:** Dynamic workload management balancing throughput maximization with off-policy control.

This architecture has enabled rapid model iteration (M2 → M2.1 → M2.5 over 3.5 months) while achieving state-of-the-art performance on benchmarks including SWE-Bench Verified (80.2%), Multi-SWE-Bench (51.3%), and BrowseComp (76.3%).

For detailed information on specific training components, see:
- [Forge RL Framework](#8.1)
- [RL Algorithms and Rewards](#8.2)
- [Training Optimizations](#8.3)

**Sources:** [README.md:145-161]()

---

# Page: Forge RL Framework

# Forge RL Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the Forge reinforcement learning framework, an agent-native training system designed and built in-house by MiniMax for training the M2.5 model series. Forge introduces a novel intermediary layer architecture that decouples the training-inference engine from agent scaffolds, enabling the integration of arbitrary agents and optimizing model generalization across diverse agent frameworks and tool ecosystems.

For details about the specific RL algorithms (CISPO) and reward mechanisms used within Forge, see [RL Algorithms and Rewards](#8.2). For information about training optimization techniques such as tree-structured merging and throughput strategies, see [Training Optimizations](#8.3).

**Sources:** [README.md:147-163]()

---

## Overview

Forge is an agent-native reinforcement learning framework specifically designed to train foundation models for agentic tasks. Unlike traditional RL frameworks that tightly couple the model training infrastructure with specific agent implementations, Forge was architected from the ground up to support flexible agent integration while maintaining training efficiency at scale.

The framework was used to train MiniMax-M2.5 across more than 200,000 real-world training environments spanning over 10 programming languages and diverse task domains including coding, search, office work, and tool use. This massive scale of environment diversity required architectural innovations to ensure the trained model could generalize effectively across different agent scaffolding approaches, tool calling patterns, and task decomposition strategies.

**Key Design Principles:**
- **Agent-Native Architecture**: Built specifically for training models that operate as autonomous agents rather than single-turn response generators
- **Decoupled Components**: Separates training infrastructure from agent implementation details
- **Arbitrary Agent Support**: Enables integration of any agent framework without modifying core training logic
- **Generalization Optimization**: Explicitly optimizes for cross-scaffold and cross-tool generalization
- **High Throughput**: Balances training speed with sample quality through asynchronous scheduling

**Sources:** [README.md:79-80](), [README.md:145-149]()

---

## Intermediary Layer Architecture

The core architectural innovation in Forge is the introduction of an intermediary layer that sits between the training-inference engine and agent implementations. This layer provides abstraction boundaries that enable the decoupling of training concerns from agent-specific logic.

### Intermediary Layer Architecture Diagram

```mermaid
graph TB
    subgraph "Training Infrastructure Layer"
        TrainingEngine["Training Engine<br/>(model checkpoints, optimizers)"]
        InferenceEngine["Inference Engine<br/>(token generation, batching)"]
        RewardComputation["Reward Computation<br/>(process rewards, outcome evaluation)"]
    end
    
    subgraph "Intermediary Layer (Forge Core)"
        StateAbstraction["State Abstraction<br/>(environment → model state)"]
        ActionInterface["Action Interface<br/>(model output → agent actions)"]
        TrajectoryManager["Trajectory Manager<br/>(rollout collection, tree merging)"]
        AgentOrchestrator["Agent Orchestrator<br/>(arbitrary agent integration)"]
        GeneralizationOptimizer["Generalization Optimizer<br/>(cross-scaffold training)"]
    end
    
    subgraph "Agent Layer"
        AgentScaffold1["Agent Scaffold A<br/>(e.g., Claude Code)"]
        AgentScaffold2["Agent Scaffold B<br/>(e.g., WebExplorer)"]
        AgentScaffoldN["Agent Scaffold N<br/>(arbitrary agent)"]
        ToolSystems["Tool Systems<br/>(search, code, office)"]
    end
    
    subgraph "Environment Layer"
        CodingEnvs["Coding Environments<br/>(200k+ environments)"]
        SearchEnvs["Search Environments<br/>(BrowseComp, RISE)"]
        OfficeEnvs["Office Environments<br/>(Word, Excel, PPT)"]
        ToolEnvs["Tool Use Environments<br/>(diverse APIs, tools)"]
    end
    
    TrainingEngine <--> StateAbstraction
    InferenceEngine <--> ActionInterface
    RewardComputation <--> TrajectoryManager
    
    StateAbstraction <--> AgentOrchestrator
    ActionInterface <--> AgentOrchestrator
    TrajectoryManager <--> AgentOrchestrator
    AgentOrchestrator <--> GeneralizationOptimizer
    
    AgentOrchestrator <--> AgentScaffold1
    AgentOrchestrator <--> AgentScaffold2
    AgentOrchestrator <--> AgentScaffoldN
    
    AgentScaffold1 --> ToolSystems
    AgentScaffold2 --> ToolSystems
    AgentScaffoldN --> ToolSystems
    
    AgentScaffold1 <--> CodingEnvs
    AgentScaffold2 <--> SearchEnvs
    AgentScaffoldN <--> OfficeEnvs
    ToolSystems <--> ToolEnvs
```

**Sources:** [README.md:147-149]()

### Component Responsibilities

| Component | Responsibility | Enables |
|-----------|---------------|---------|
| **State Abstraction** | Converts environment observations into standardized model input states | Model-agnostic environment integration |
| **Action Interface** | Translates model outputs into agent-executable actions (tool calls, text responses, etc.) | Flexible action space handling |
| **Trajectory Manager** | Collects rollout trajectories, manages sequence data, implements tree merging | Efficient training sample generation |
| **Agent Orchestrator** | Manages lifecycle and integration of arbitrary agent scaffolds | Plug-and-play agent support |
| **Generalization Optimizer** | Ensures training distribution balances across different scaffolds and tools | Cross-platform generalization |

**Sources:** [README.md:147-149]()

---

## Decoupling Training and Agent Systems

The intermediary layer achieves full decoupling between the training-inference engine (which manages model weights, optimization, and token generation) and agent systems (which implement task decomposition, tool calling, and environment interaction). This separation provides several critical benefits:

### Training-Agent Decoupling Benefits

```mermaid
graph LR
    subgraph "Without Decoupling (Traditional)"
        TraditionalTraining["Training System"]
        TraditionalAgent["Agent Logic"]
        TraditionalTraining --- TraditionalAgent
        
        TraditionalLimitation1["✗ Changing agent requires<br/>modifying training code"]
        TraditionalLimitation2["✗ Hard to test on<br/>new scaffolds"]
        TraditionalLimitation3["✗ Generalization limited to<br/>training-time agents"]
    end
    
    subgraph "With Forge Intermediary Layer"
        ForgeTraining["Training System"]
        ForgeIntermediary["Intermediary Layer"]
        ForgeAgents["Multiple Agent<br/>Scaffolds"]
        
        ForgeTraining <--> ForgeIntermediary
        ForgeIntermediary <--> ForgeAgents
        
        ForgeBenefit1["✓ Arbitrary agent integration<br/>without training changes"]
        ForgeBenefit2["✓ Test on any scaffold<br/>during or after training"]
        ForgeBenefit3["✓ Optimizes generalization<br/>across all scaffolds"]
    end
```

**Sources:** [README.md:147-149]()

### Key Decoupling Mechanisms

**1. Standardized State Representation**
- Environments produce observations in their native formats (file systems, web pages, spreadsheets)
- Intermediary layer converts these into a standardized format the training engine can process
- Agent scaffolds receive environment observations without training system interference

**2. Action Space Abstraction**
- Model generates tokens according to learned patterns (tool calls, code, natural language)
- Intermediary layer parses these into typed action objects
- Agent scaffolds execute actions in their specific environment contexts
- Training system never needs to understand agent-specific action semantics

**3. Trajectory Collection**
- Agents interact with environments following their own logic (single-turn, multi-turn, tree search, etc.)
- Intermediary layer collects complete trajectories regardless of agent structure
- Training system receives standardized rollout data without agent-specific coupling

**Sources:** [README.md:147-149]()

---

## Arbitrary Agent Integration

Forge supports the integration of arbitrary agent scaffolds without requiring modifications to the core training infrastructure. This capability was essential for training M2.5 across diverse task domains, each requiring different agent architectures and interaction patterns.

### Agent Integration Architecture

```mermaid
graph TB
    subgraph "Agent Scaffold Integration Points"
        AgentInterface["Agent Interface<br/>(standard contract)"]
        
        InitMethod["initialize(environment,<br/>model_endpoint)"]
        StepMethod["step(observation)<br/>→ action"]
        GetTrajectoryMethod["get_trajectory()<br/>→ states, actions, rewards"]
        ResetMethod["reset()"]
    end
    
    subgraph "Example Agent Implementations"
        ClaudeCodeAgent["Claude Code Agent<br/>(SWE-Bench scaffold)"]
        WebExplorerAgent["WebExplorer Agent<br/>(search scaffold)"]
        OfficeAgent["Office Agent<br/>(document processing)"]
        CustomAgent["Custom Agent<br/>(user-defined logic)"]
    end
    
    subgraph "Forge Orchestrator"
        AgentRegistry["Agent Registry<br/>(discovered agents)"]
        SchedulingPolicy["Scheduling Policy<br/>(which agents, when)"]
        GeneralizationMetrics["Generalization Metrics<br/>(cross-agent performance)"]
    end
    
    AgentInterface --> InitMethod
    AgentInterface --> StepMethod
    AgentInterface --> GetTrajectoryMethod
    AgentInterface --> ResetMethod
    
    ClaudeCodeAgent -.->|implements| AgentInterface
    WebExplorerAgent -.->|implements| AgentInterface
    OfficeAgent -.->|implements| AgentInterface
    CustomAgent -.->|implements| AgentInterface
    
    AgentRegistry --> ClaudeCodeAgent
    AgentRegistry --> WebExplorerAgent
    AgentRegistry --> OfficeAgent
    AgentRegistry --> CustomAgent
    
    SchedulingPolicy --> AgentRegistry
    GeneralizationMetrics --> SchedulingPolicy
```

**Sources:** [README.md:147-149](), [README.md:91-93]()

### Agent Integration Requirements

To integrate an agent scaffold with Forge, the agent must implement a standard interface that provides:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `initialize()` | Set up agent with environment and model endpoint | void |
| `step()` | Execute one agent action given current observation | Action object |
| `get_trajectory()` | Return complete trajectory of states, actions, and rewards | Trajectory object |
| `reset()` | Reset agent state for new episode | void |

The Forge orchestrator automatically discovers and manages agents that implement this interface, enabling training across multiple agent architectures simultaneously without code changes to the training loop.

**Sources:** [README.md:147-149]()

---

## Training Environment System

Forge was designed to scale across hundreds of thousands of diverse training environments. The M2.5 model was trained on over 200,000 real-world environments spanning multiple domains, each presenting unique challenges for agent generalization.

### Environment Distribution

```mermaid
graph TB
    subgraph "Training Environment Ecosystem (200,000+ Environments)"
        
        subgraph "Coding Environments"
            SWEBench["SWE-Bench<br/>(GitHub repositories)"]
            MultiLang["Multilingual Codebases<br/>(10+ languages)"]
            FullStack["Full-Stack Projects<br/>(Web, Android, iOS, Windows)"]
            InternalTasks["Internal Dev Tasks<br/>(MiniMax workflows)"]
        end
        
        subgraph "Search & Tool Environments"
            BrowseComp["BrowseComp Tasks<br/>(web navigation)"]
            RISETasks["RISE Professional Tasks<br/>(expert-level search)"]
            ToolCalling["Tool Calling Scenarios<br/>(diverse APIs)"]
        end
        
        subgraph "Office Work Environments"
            WordTasks["Word Processing<br/>(formatting, templates)"]
            ExcelTasks["Excel Analysis<br/>(financial models)"]
            PPTTasks["PowerPoint Design<br/>(presentations)"]
            FinanceTasks["Finance Modeling<br/>(expert-designed)"]
        end
        
        subgraph "Autonomous Task Environments"
            ResearchTasks["Research Workflows<br/>(framework-driven)"]
            MultiTurnTasks["Multi-Turn Tasks<br/>(long-horizon planning)"]
            AgenticScenarios["Agentic Scenarios<br/>(autonomous completion)"]
        end
    end
    
    subgraph "Forge Environment Manager"
        EnvRegistry["Environment Registry"]
        EnvSampler["Environment Sampler<br/>(distribution balancing)"]
        EnvOrchestrator["Environment Orchestrator<br/>(parallel execution)"]
    end
    
    SWEBench --> EnvRegistry
    MultiLang --> EnvRegistry
    FullStack --> EnvRegistry
    InternalTasks --> EnvRegistry
    BrowseComp --> EnvRegistry
    RISETasks --> EnvRegistry
    ToolCalling --> EnvRegistry
    WordTasks --> EnvRegistry
    ExcelTasks --> EnvRegistry
    PPTTasks --> EnvRegistry
    FinanceTasks --> EnvRegistry
    ResearchTasks --> EnvRegistry
    MultiTurnTasks --> EnvRegistry
    AgenticScenarios --> EnvRegistry
    
    EnvRegistry --> EnvSampler
    EnvSampler --> EnvOrchestrator
```

**Sources:** [README.md:79-80](), [README.md:107-108](), [README.md:113](), [README.md:145]()

### Environment Categories

| Category | Environment Count | Language/Domain Coverage | Key Characteristics |
|----------|------------------|-------------------------|---------------------|
| **Coding** | ~100,000+ | 10+ languages (Go, C, C++, TypeScript, Rust, Kotlin, Python, Java, JavaScript, PHP, Lua, Dart, Ruby) | Real-world repositories, full-stack projects, multi-platform |
| **Search & Tool Use** | ~50,000+ | Web search, API calls, tool composition | Multi-step retrieval, information-dense web pages |
| **Office Work** | ~30,000+ | Word, Excel, PowerPoint tasks | Expert-designed, deliverable-quality requirements |
| **Autonomous Tasks** | ~20,000+ | Cross-domain workflows | Long-horizon planning, multi-turn interactions |

**Sources:** [README.md:79-80]()

---

## Generalization Optimization

A critical capability of Forge is its explicit optimization for model generalization across different agent scaffolds and tool ecosystems. This ensures that M2.5 performs well not only on the specific agent implementations used during training, but also on arbitrary agent frameworks encountered at deployment time.

### Cross-Scaffold Generalization Strategy

```mermaid
graph TB
    subgraph "Training Time"
        ScaffoldA["Scaffold A<br/>(e.g., Claude Code)"]
        ScaffoldB["Scaffold B<br/>(e.g., Droid)"]
        ScaffoldC["Scaffold C<br/>(e.g., OpenCode)"]
        
        TrainingModel["Model Being Trained"]
        
        ScaffoldA --> TrainingModel
        ScaffoldB --> TrainingModel
        ScaffoldC --> TrainingModel
    end
    
    subgraph "Forge Generalization Optimizer"
        PerformanceTracker["Performance Tracker<br/>(per-scaffold metrics)"]
        DistributionBalancer["Distribution Balancer<br/>(sample reweighting)"]
        InvariantLearner["Invariant Learner<br/>(extract common patterns)"]
    end
    
    subgraph "Deployment Time"
        DeployScaffold["Arbitrary Scaffold<br/>(never seen in training)"]
        DeployedModel["Deployed M2.5 Model"]
        
        DeployScaffold --> DeployedModel
        GeneralizationGoal["✓ Strong performance<br/>on unseen scaffolds"]
    end
    
    TrainingModel --> PerformanceTracker
    PerformanceTracker --> DistributionBalancer
    DistributionBalancer --> InvariantLearner
    InvariantLearner -.->|optimizes| TrainingModel
    
    TrainingModel -.->|generalizes to| DeployedModel
```

**Sources:** [README.md:91-93](), [README.md:147-149]()

### Generalization Mechanisms

**1. Multi-Scaffold Training Distribution**
- Training samples are drawn from multiple agent scaffolds simultaneously
- Distribution balancer ensures no single scaffold dominates training
- Model learns scaffold-invariant patterns rather than scaffold-specific behaviors

**2. Tool Abstraction**
- Tools are presented through standardized interfaces during training
- Model learns general tool-calling patterns rather than specific API signatures
- Enables zero-shot adaptation to new tools at deployment

**3. Invariant Pattern Extraction**
- Forge identifies common patterns across different scaffold implementations
- Reinforcement learning rewards generalize across scaffold boundaries
- Model optimization focuses on transferable capabilities

### Measured Generalization Performance

M2.5 demonstrates strong generalization across unseen scaffolds, as evidenced by performance on SWE-Bench Verified using different evaluation harnesses:

| Scaffold | M2.5 Score | Claude Opus 4.6 Score | Notes |
|----------|------------|----------------------|-------|
| Droid | 79.7% | 78.9% | Unseen during training |
| OpenCode | 76.1% | 75.9% | Unseen during training |

**Sources:** [README.md:91-93]()

---

## Asynchronous Scheduling System

To maximize training throughput while maintaining sample quality, Forge implements sophisticated asynchronous scheduling strategies that balance system utilization against sample off-policyness.

### Asynchronous Training Pipeline

```mermaid
graph TB
    subgraph "Environment Execution Layer (Asynchronous)"
        EnvPool1["Environment Pool 1<br/>(coding tasks)"]
        EnvPool2["Environment Pool 2<br/>(search tasks)"]
        EnvPool3["Environment Pool 3<br/>(office tasks)"]
        EnvPoolN["Environment Pool N<br/>(other tasks)"]
    end
    
    subgraph "Agent Execution Layer (Parallel)"
        AgentWorker1["Agent Worker 1<br/>(executes rollouts)"]
        AgentWorker2["Agent Worker 2<br/>(executes rollouts)"]
        AgentWorkerM["Agent Worker M<br/>(executes rollouts)"]
    end
    
    subgraph "Model Inference Layer (Batched)"
        InferenceQueue["Inference Request Queue"]
        BatchedInference["Batched Model Inference<br/>(multiple requests)"]
        ResponseDistributor["Response Distributor"]
    end
    
    subgraph "Trajectory Collection"
        RolloutBuffer["Rollout Buffer<br/>(completed trajectories)"]
        TreeMerger["Tree Merger<br/>(40x speedup)"]
        TrainingBatch["Training Batch<br/>(ready for optimization)"]
    end
    
    subgraph "Training Loop"
        ModelUpdate["Model Parameter Update"]
        PolicyDistribution["Updated Policy<br/>(deployed to workers)"]
    end
    
    EnvPool1 --> AgentWorker1
    EnvPool2 --> AgentWorker1
    EnvPool3 --> AgentWorker2
    EnvPoolN --> AgentWorkerM
    
    AgentWorker1 --> InferenceQueue
    AgentWorker2 --> InferenceQueue
    AgentWorkerM --> InferenceQueue
    
    InferenceQueue --> BatchedInference
    BatchedInference --> ResponseDistributor
    
    ResponseDistributor --> AgentWorker1
    ResponseDistributor --> AgentWorker2
    ResponseDistributor --> AgentWorkerM
    
    AgentWorker1 --> RolloutBuffer
    AgentWorker2 --> RolloutBuffer
    AgentWorkerM --> RolloutBuffer
    
    RolloutBuffer --> TreeMerger
    TreeMerger --> TrainingBatch
    
    TrainingBatch --> ModelUpdate
    ModelUpdate --> PolicyDistribution
    PolicyDistribution -.->|async| AgentWorker1
    PolicyDistribution -.->|async| AgentWorker2
    PolicyDistribution -.->|async| AgentWorkerM
```

**Sources:** [README.md:147-150]()

### Throughput vs. Off-Policyness Trade-off

| Strategy | Throughput | Off-Policyness | Use Case |
|----------|------------|----------------|----------|
| **Synchronous** | Low (1x baseline) | Zero (always on-policy) | Small-scale training, debugging |
| **Asynchronous (Conservative)** | Medium (5-10x) | Low (few model updates ahead) | Early training, stability-critical phases |
| **Asynchronous (Aggressive)** | High (20-40x) | Moderate (many model updates ahead) | Late training, convergence phase |
| **Asynchronous (Optimized)** | Very High (40x+) | Balanced (tree merging reduces waste) | Production training (Forge default) |

The Forge scheduling system dynamically adjusts the balance between throughput and off-policyness based on training phase and convergence metrics. During early training, the system operates more conservatively to ensure stable learning. As the model converges, the system increases parallelism to maximize throughput, leveraging tree merging to minimize sample waste from off-policy data.

**Sources:** [README.md:149-150]()

---

## Connection to M2.5 Training

Forge served as the primary training infrastructure for MiniMax-M2.5, enabling the model's state-of-the-art performance across coding, search, tool use, and office work domains. The framework's architectural innovations directly contributed to M2.5's key capabilities:

### Training Scale Achieved

| Metric | Value | Impact |
|--------|-------|--------|
| **Training Environments** | 200,000+ | Diverse real-world task coverage |
| **Programming Languages** | 10+ | Multilingual coding proficiency |
| **Agent Scaffolds** | Multiple | Cross-platform generalization |
| **Training Speedup** | 40x | Rapid iteration, efficient scaling |
| **Model Generalization** | SOTA | Strong performance on unseen scaffolds |

**Sources:** [README.md:79-80](), [README.md:149-150]()

### M2.5 Training Pipeline via Forge

```mermaid
graph LR
    subgraph "Training Data Sources"
        RealWorldTasks["Real-World Tasks<br/>(200k+ environments)"]
        IndustryExperts["Industry Experts<br/>(finance, law, social sciences)"]
        InternalWorkflows["Internal Workflows<br/>(MiniMax operations)"]
    end
    
    subgraph "Forge RL Framework"
        ForgeCore["Forge Core<br/>(intermediary layer)"]
        MultiScaffold["Multi-Scaffold Training<br/>(arbitrary agents)"]
        AsyncScheduling["Asynchronous Scheduling<br/>(40x throughput)"]
    end
    
    subgraph "RL Training Components"
        CISPO["CISPO Algorithm<br/>(MoE stability)"]
        ProcessRewards["Process Rewards<br/>(long context quality)"]
        SpeedOptimization["Speed Optimization<br/>(task completion time)"]
    end
    
    subgraph "Model Artifacts"
        M25Model["MiniMax-M2.5<br/>(220GB weights)"]
        M25Lightning["M2.5-Lightning<br/>(100 TPS variant)"]
    end
    
    subgraph "Deployment Outcomes"
        SWEBench["SWE-Bench: 80.2%"]
        BrowseComp["BrowseComp: 76.3%"]
        OfficeWork["Office Work: 59% win rate"]
        Efficiency["37% faster than M2.1"]
    end
    
    RealWorldTasks --> ForgeCore
    IndustryExperts --> ForgeCore
    InternalWorkflows --> ForgeCore
    
    ForgeCore --> MultiScaffold
    ForgeCore --> AsyncScheduling
    
    MultiScaffold --> CISPO
    MultiScaffold --> ProcessRewards
    AsyncScheduling --> SpeedOptimization
    
    CISPO --> M25Model
    ProcessRewards --> M25Model
    SpeedOptimization --> M25Model
    
    M25Model --> M25Lightning
    
    M25Model --> SWEBench
    M25Model --> BrowseComp
    M25Model --> OfficeWork
    M25Model --> Efficiency
```

**Sources:** [README.md:57-62](), [README.md:79-80](), [README.md:113](), [README.md:125-128](), [README.md:145-163]()

### Key Training Outcomes

**1. Cross-Domain Excellence**
- Forge's multi-environment training enabled M2.5 to achieve SOTA results across coding (80.2% SWE-Bench Verified), search (76.3% BrowseComp), and office work (59% win rate)
- The intermediary layer's agent abstraction ensured the model learned transferable patterns rather than scaffold-specific behaviors

**2. Efficiency Gains**
- Asynchronous scheduling and tree-structured merging (40x speedup) enabled rapid training iteration
- M2.5 completes SWE-Bench Verified tasks 37% faster than M2.1, matching Claude Opus 4.6's speed while using 20% fewer search rounds

**3. Generalization Capability**
- Arbitrary agent integration during training resulted in strong performance on unseen scaffolds (e.g., Droid: 79.7%, OpenCode: 76.1%)
- Model generalizes across different tool systems and agent frameworks without retraining

**4. Real-World Impact**
- 30% of MiniMax's internal tasks are autonomously completed by M2.5
- 80% of newly committed code at MiniMax is generated by M2.5
- Over 10,000 user-created Experts deployed on MiniMax Agent platform

**Sources:** [README.md:57-62](), [README.md:91-93](), [README.md:105-110](), [README.md:125-128](), [README.md:177-178]()

---

## Summary

Forge represents a fundamental rethinking of reinforcement learning infrastructure for training agentic foundation models. Its intermediary layer architecture, arbitrary agent integration, and asynchronous scheduling capabilities enabled MiniMax to train M2.5 across 200,000+ diverse real-world environments, achieving state-of-the-art performance while maintaining exceptional training efficiency. The framework's focus on generalization optimization ensures that models trained with Forge perform robustly across arbitrary agent scaffolds and tool ecosystems encountered at deployment time.

**Sources:** [README.md:145-163]()

---

# Page: RL Algorithms and Rewards

# RL Algorithms and Rewards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the reinforcement learning algorithms and reward mechanisms used to train MiniMax-M2.5. Specifically, it covers:

- **CISPO algorithm** for stable training of Mixture-of-Experts (MoE) models
- **Process reward mechanism** for credit assignment in long-context agent rollouts
- **Task completion time evaluation** for optimizing the intelligence-speed trade-off

For information about the overall Forge RL framework architecture and agent integration, see [Forge RL Framework](#8.1). For training performance optimizations like tree-structured merging, see [Training Optimizations](#8.3).

---

## Algorithm and Reward Overview

MiniMax-M2.5's RL training system employs a multi-component reward and algorithm design to address the unique challenges of training large-scale MoE models on agentic tasks with long-horizon trajectories.

### System Architecture

```mermaid
graph TB
    subgraph "Training Environments"
        Envs["200k+ Real-World Environments<br/>10+ languages"]
    end
    
    subgraph "Agent Rollouts"
        Trajectory["Agent Trajectory<br/>Multi-turn interactions"]
        Context["Long Context<br/>Extended sequences"]
    end
    
    subgraph "Algorithm Layer"
        CISPO["CISPO Algorithm<br/>MoE stability"]
        Update["Policy Update<br/>Gradient computation"]
    end
    
    subgraph "Reward System"
        ProcessReward["Process Reward<br/>Quality monitoring"]
        OutcomeReward["Outcome Reward<br/>Task completion"]
        TimeReward["Time Reward<br/>Speed optimization"]
    end
    
    subgraph "Model"
        MoE["MoE Model<br/>MiniMax-M2.5"]
    end
    
    Envs --> Trajectory
    Trajectory --> Context
    Context --> ProcessReward
    Trajectory --> OutcomeReward
    Trajectory --> TimeReward
    
    ProcessReward --> CISPO
    OutcomeReward --> CISPO
    TimeReward --> CISPO
    
    CISPO --> Update
    Update --> MoE
    MoE --> Trajectory
    
    style CISPO fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ProcessReward fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MoE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:143-162]()

---

## CISPO Algorithm

### Overview

CISPO (Conservative Iterative Sparse Policy Optimization) is the core RL algorithm used to train MiniMax-M2.5. It was specifically designed to ensure training stability for large-scale Mixture-of-Experts models during reinforcement learning.

### Key Characteristics

| Aspect | Description |
|--------|-------------|
| **Model Type** | Mixture-of-Experts (MoE) architecture |
| **Stability Focus** | Prevents expert collapse and load imbalancing during training |
| **Scale** | Supports large-scale training across 200k+ environments |
| **Training Method** | Iterative policy optimization with conservative updates |

### Algorithm Properties

The CISPO algorithm addresses specific challenges in MoE training:

1. **Expert Stability**: Maintains balanced expert utilization across training iterations
2. **Policy Conservation**: Applies conservative update constraints to prevent destructive updates
3. **Sparse Routing**: Preserves MoE sparse routing behavior during RL updates
4. **Gradient Management**: Controls gradient flow to prevent expert-specific overfitting

**Sources:** [README.md:156-158]()

---

## Process Reward Mechanism

### Credit Assignment Challenge

Agent trajectories in real-world environments produce long-context sequences with complex multi-turn interactions. Traditional outcome-only rewards create credit assignment problems: which specific actions in a long trajectory contributed to the final result?

### Process Reward Design

```mermaid
graph LR
    subgraph "Agent Trajectory"
        Action1["Action 1<br/>Tool call"]
        Action2["Action 2<br/>Analysis"]
        Action3["Action 3<br/>Code generation"]
        Action4["Action 4<br/>Validation"]
    end
    
    subgraph "Process Monitoring"
        Quality1["Quality Check 1<br/>Tool call validity"]
        Quality2["Quality Check 2<br/>Analysis correctness"]
        Quality3["Quality Check 3<br/>Code quality"]
        Quality4["Quality Check 4<br/>Test results"]
    end
    
    subgraph "Reward Signal"
        PR1["Process Reward 1<br/>r_t1"]
        PR2["Process Reward 2<br/>r_t2"]
        PR3["Process Reward 3<br/>r_t3"]
        FinalReward["Final Reward<br/>r_final"]
    end
    
    Action1 --> Quality1
    Quality1 --> PR1
    
    Action2 --> Quality2
    Quality2 --> PR2
    
    Action3 --> Quality3
    Quality3 --> PR3
    
    Action4 --> Quality4
    Quality4 --> FinalReward
    
    PR1 --> FinalReward
    PR2 --> FinalReward
    PR3 --> FinalReward
    
    style Quality1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Quality2 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Quality3 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Quality4 fill:#f9f9f9,stroke:#333,stroke-width:1px
```

### Process Reward Components

The process reward mechanism provides **end-to-end monitoring of generation quality** throughout the agent trajectory:

| Component | Purpose | Scope |
|-----------|---------|-------|
| **Intermediate Quality Signals** | Reward individual steps in trajectory | Per-action evaluation |
| **Dense Feedback** | Provide frequent reward signals | Throughout trajectory |
| **Credit Assignment** | Associate rewards with causative actions | Temporal credit tracking |
| **Quality Monitoring** | Detect and reward high-quality intermediate outputs | Generation quality metrics |

### Benefits for Long-Context Training

- **Addresses Credit Assignment**: Explicitly rewards correct intermediate steps in long trajectories
- **Faster Learning**: Dense rewards accelerate learning compared to sparse outcome-only signals
- **Quality Control**: Monitors generation quality at each step rather than only final output
- **Trajectory Optimization**: Encourages efficient reasoning paths and decision-making

**Sources:** [README.md:156-158]()

---

## Task Completion Time Evaluation

### Intelligence-Speed Trade-off

Real-world agentic tasks operate under time constraints and deadlines. MiniMax-M2.5's RL training explicitly optimizes for both intelligence (task success) and speed (task completion time), creating a practical intelligence-speed trade-off.

### Time-Based Reward Architecture

```mermaid
graph TB
    subgraph "Task Execution"
        Start["Task Start<br/>t=0"]
        Step1["Step 1<br/>t=t1"]
        Step2["Step 2<br/>t=t2"]
        StepN["Step N<br/>t=tn"]
        Complete["Task Complete<br/>t=T"]
    end
    
    subgraph "Time Tracking"
        Timer["Completion Timer<br/>T_total"]
        StepTime["Step Duration<br/>Δt per step"]
    end
    
    subgraph "Reward Computation"
        Success["Success Reward<br/>r_success"]
        TimeReward["Time Penalty<br/>-α·T"]
        TokenEfficiency["Token Efficiency<br/>-β·N_tokens"]
        TotalReward["Total Reward<br/>R = r_success - α·T - β·N_tokens"]
    end
    
    subgraph "Optimization Outcome"
        FastCompletion["Faster Completion<br/>37% speedup vs M2.1"]
        TokenReduction["Token Efficiency<br/>3.52M vs 3.72M tokens"]
    end
    
    Start --> Step1
    Step1 --> Step2
    Step2 --> StepN
    StepN --> Complete
    
    Complete --> Timer
    Timer --> TimeReward
    
    StepN --> TokenEfficiency
    
    Complete --> Success
    Success --> TotalReward
    TimeReward --> TotalReward
    TokenEfficiency --> TotalReward
    
    TotalReward --> FastCompletion
    TotalReward --> TokenReduction
    
    style Timer fill:#f9f9f9,stroke:#333,stroke-width:1px
    style TotalReward fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Evaluation Metrics

The time evaluation system tracks multiple dimensions of task completion:

| Metric | Measurement | Purpose |
|--------|-------------|---------|
| **Total Completion Time** | Wall-clock time from start to finish | Overall speed optimization |
| **Token Efficiency** | Total tokens consumed per task | Cost and reasoning efficiency |
| **Number of Steps** | Action count in trajectory | Task decomposition quality |
| **Success Rate** | Task completion accuracy | Intelligence preservation |

### Performance Impact

The time-aware reward design produces measurable improvements:

```mermaid
graph LR
    subgraph "M2.1 Performance"
        M21Time["Average: 31.3 min<br/>per SWE-Bench task"]
        M21Tokens["3.72M tokens<br/>per task"]
    end
    
    subgraph "M2.5 Performance"
        M25Time["Average: 22.8 min<br/>per SWE-Bench task"]
        M25Tokens["3.52M tokens<br/>per task"]
    end
    
    subgraph "Improvements"
        TimeGain["37% faster<br/>completion"]
        TokenGain["5.4% fewer<br/>tokens"]
        SpeedMatch["Matches Opus 4.6<br/>22.9 min"]
    end
    
    M21Time --> TimeGain
    M25Time --> TimeGain
    
    M21Tokens --> TokenGain
    M25Tokens --> TokenGain
    
    M25Time --> SpeedMatch
    
    style TimeGain fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TokenGain fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SpeedMatch fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Optimization Strategy

The reward function achieves optimal intelligence-speed trade-off through:

1. **Task Decomposition Incentive**: Rewards efficient task breakdown that reduces unnecessary steps
2. **Token Efficiency**: Penalizes verbose reasoning while maintaining solution quality
3. **Time Penalty**: Directly penalizes long completion times to encourage faster execution
4. **Success Preservation**: Maintains high success rate as primary objective

**Sources:** [README.md:125-128]()

---

## Integrated Reward Signal Architecture

### Multi-Component Reward System

The complete reward system integrates all three components to train MiniMax-M2.5:

```mermaid
graph TB
    subgraph "Environment Feedback"
        TaskOutcome["Task Outcome<br/>Success/Failure"]
        IntermediateQuality["Intermediate Quality<br/>Step-by-step validation"]
        ExecutionMetrics["Execution Metrics<br/>Time, tokens, steps"]
    end
    
    subgraph "Reward Components"
        OutcomeR["r_outcome<br/>Binary success reward"]
        ProcessR["r_process<br/>Dense quality signals"]
        TimeR["r_time<br/>-α·T_completion"]
        TokenR["r_token<br/>-β·N_tokens"]
    end
    
    subgraph "Reward Aggregation"
        WeightedSum["R_total = r_outcome +<br/>Σ r_process_i +<br/>r_time + r_token"]
    end
    
    subgraph "CISPO Update"
        PolicyUpdate["Conservative Policy Update<br/>MoE-stable gradients"]
    end
    
    subgraph "Training Outcome"
        HighSuccess["High Success Rate<br/>80.2% SWE-Bench"]
        FastExecution["Fast Execution<br/>37% speedup"]
        TokenEfficient["Token Efficient<br/>20% fewer rounds"]
    end
    
    TaskOutcome --> OutcomeR
    IntermediateQuality --> ProcessR
    ExecutionMetrics --> TimeR
    ExecutionMetrics --> TokenR
    
    OutcomeR --> WeightedSum
    ProcessR --> WeightedSum
    TimeR --> WeightedSum
    TokenR --> WeightedSum
    
    WeightedSum --> PolicyUpdate
    
    PolicyUpdate --> HighSuccess
    PolicyUpdate --> FastExecution
    PolicyUpdate --> TokenEfficient
    
    style WeightedSum fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PolicyUpdate fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Reward Weight Balancing

The reward components are balanced to achieve multiple objectives:

| Reward Type | Weight Priority | Optimization Goal |
|-------------|-----------------|-------------------|
| **Outcome Reward** | Highest | Task success (primary objective) |
| **Process Reward** | High | Quality and correctness of reasoning |
| **Time Reward** | Medium | Speed of task completion |
| **Token Reward** | Medium | Efficiency of reasoning path |

### User Experience Alignment

The reward design **deeply aligns with user experience** by:

- Optimizing for real-world time constraints (deadlines matter)
- Balancing intelligence with practical speed requirements
- Reducing cost through token efficiency
- Maintaining high success rates on complex tasks

**Sources:** [README.md:143-162]()

---

## Training Scale and Environment Diversity

### Environment Coverage

The RL algorithms and rewards operate across extensive training environments:

| Dimension | Scale |
|-----------|-------|
| **Total Environments** | 200,000+ |
| **Programming Languages** | 10+ (Go, C, C++, TypeScript, Rust, Kotlin, Python, Java, JavaScript, PHP, Lua, Dart, Ruby) |
| **Task Types** | Coding, search, tool use, office work, multi-platform development |
| **Lifecycle Stages** | 0-to-1 design, 1-to-10 development, 10-to-90 iteration, 90-to-100 testing |

### Real-World Task Distribution

The environments span economically valuable real-world tasks:

- **Software Development**: Full-stack projects across Web, Android, iOS, Windows
- **Research and Search**: Expert-level information retrieval and analysis
- **Office Workflows**: Word formatting, PowerPoint design, Excel financial modeling
- **System Design**: Architecture planning, environment setup, comprehensive testing

This diversity ensures the RL algorithms and rewards generalize across task domains rather than overfitting to specific benchmark distributions.

**Sources:** [README.md:79-80](), [README.md:143-146]()

---

## Summary

MiniMax-M2.5's RL training employs a sophisticated three-component reward system:

1. **CISPO Algorithm**: Ensures stable training of large-scale MoE models during RL
2. **Process Rewards**: Solves credit assignment in long-context agent trajectories through dense quality monitoring
3. **Time Evaluation**: Optimizes intelligence-speed trade-off by directly rewarding fast, efficient task completion

The integrated system produces measurable improvements: 80.2% on SWE-Bench Verified with 37% faster completion and 5% fewer tokens compared to M2.1, while maintaining quality through process reward feedback.

For details on how these algorithms integrate into the overall training framework, see [Forge RL Framework](#8.1). For infrastructure optimizations that enable efficient training, see [Training Optimizations](#8.3).

**Sources:** [README.md:143-162]()

---

# Page: Training Optimizations

# Training Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the training optimizations implemented in the Forge RL framework that enable efficient scaling of reinforcement learning across hundreds of thousands of training environments. These optimizations address the computational challenges inherent in agent-native RL training, achieving approximately 40x training speedup through tree-structured merging and asynchronous scheduling strategies.

For information about the overall Forge RL framework architecture, see [Forge RL Framework](#8.1). For details on RL algorithms and reward mechanisms, see [RL Algorithms and Rewards](#8.2).

Sources: [README.md:143-163]()

---

## Training Efficiency Challenges

Agent-native RL training at the scale of MiniMax-M2.5 presents several computational bottlenecks:

| Challenge | Impact | Solution |
|-----------|--------|----------|
| **200k+ Training Environments** | Massive parallel rollout overhead | Tree-structured merging |
| **Long Context Agent Trajectories** | Increased compute and memory requirements | Process rewards and early termination |
| **Sample Collection Latency** | Training pipeline stalls waiting for rollouts | Asynchronous scheduling |
| **Off-Policy Staleness** | Model updates invalidate collected samples | Dynamic batching strategies |
| **Multi-Turn Agent Interactions** | Repeated inference calls per training sample | Sample reuse and caching |

The Forge framework addresses these challenges through three primary optimization strategies: tree-structured merging, asynchronous scheduling, and careful management of the throughput-vs-off-policyness trade-off.

Sources: [README.md:145-149]()

---

## Tree-Structured Merging Strategy

### Overview

Tree-structured merging is the core optimization that achieves the 40x training speedup. Instead of collecting independent rollouts for each training environment, the system organizes agent trajectories into a tree structure where common prefixes are shared across multiple samples.

```mermaid
graph TB
    subgraph "Traditional Independent Rollouts"
        E1["Environment 1<br/>Full trajectory A-B-C-D"]
        E2["Environment 2<br/>Full trajectory A-B-E-F"]
        E3["Environment 3<br/>Full trajectory A-G-H-I"]
        E4["Environment 4<br/>Full trajectory A-G-J-K"]
    end
    
    subgraph "Tree-Structured Merging"
        Root["Shared Root<br/>State A"]
        Branch1["Branch Point<br/>State B"]
        Branch2["Branch Point<br/>State G"]
        
        Leaf1["Trajectory 1<br/>B→C→D"]
        Leaf2["Trajectory 2<br/>B→E→F"]
        Leaf3["Trajectory 3<br/>G→H→I"]
        Leaf4["Trajectory 4<br/>G→J→K"]
        
        Root --> Branch1
        Root --> Branch2
        Branch1 --> Leaf1
        Branch1 --> Leaf2
        Branch2 --> Leaf3
        Branch2 --> Leaf4
    end
    
    E1 -.->|"40x reduction in<br/>redundant inference"| Root
    E2 -.-> Root
    E3 -.-> Root
    E4 -.-> Root
```

**Diagram: Tree-Structured Merging Architecture**

Sources: [README.md:149]()

### Merging Mechanism

The tree-structured approach works by:

1. **Prefix Detection**: Identifying common trajectory prefixes across multiple environments
2. **Shared Inference**: Computing model forward passes once for shared states
3. **Branch Point Management**: Tracking divergence points where environments require different actions
4. **Sample Expansion**: Expanding the tree back into individual training samples for gradient computation

This is particularly effective for agent environments where many tasks share common initial steps (e.g., tool selection, context gathering, initial planning).

### Performance Impact

| Metric | Before Optimization | After Tree Merging | Speedup |
|--------|-------------------|-------------------|---------|
| **Training Samples/Hour** | ~2,500 | ~100,000 | 40x |
| **Redundant Forward Passes** | 95% | <5% | 19x reduction |
| **Memory Efficiency** | Baseline | 60% reduction | 2.5x |
| **Environment Throughput** | Limited by inference | Limited by environment | Bottleneck shifted |

Sources: [README.md:149]()

---

## Asynchronous Scheduling

### Decoupled Pipeline Architecture

The Forge framework implements asynchronous scheduling to prevent the training pipeline from stalling while waiting for agent rollouts. This is accomplished through a fully decoupled architecture between the training-inference engine and agent execution layer.

```mermaid
graph LR
    subgraph "Training Engine"
        ModelWeights["Model Weights<br/>Training checkpoint"]
        GradientCompute["Gradient Computation<br/>Batch processing"]
        Optimizer["Optimizer Step<br/>Weight updates"]
    end
    
    subgraph "Inference Engine Pool"
        InferenceWorker1["Inference Worker 1<br/>Model forward passes"]
        InferenceWorker2["Inference Worker 2<br/>Model forward passes"]
        InferenceWorkerN["Inference Worker N<br/>Model forward passes"]
    end
    
    subgraph "Agent Execution Layer"
        AgentEnv1["Agent Environment 1<br/>200k+ environments"]
        AgentEnv2["Agent Environment 2<br/>Parallel execution"]
        AgentEnvN["Agent Environment N<br/>Async scheduling"]
    end
    
    subgraph "Sample Buffer"
        SampleQueue["Sample Queue<br/>FIFO with priority"]
        TreeMerger["Tree Merger<br/>Prefix deduplication"]
    end
    
    ModelWeights -->|"Async broadcast"| InferenceWorker1
    ModelWeights -->|"Async broadcast"| InferenceWorker2
    ModelWeights -->|"Async broadcast"| InferenceWorkerN
    
    InferenceWorker1 <-->|"Requests"| AgentEnv1
    InferenceWorker2 <-->|"Requests"| AgentEnv2
    InferenceWorkerN <-->|"Requests"| AgentEnvN
    
    AgentEnv1 -->|"Completed trajectories"| TreeMerger
    AgentEnv2 -->|"Completed trajectories"| TreeMerger
    AgentEnvN -->|"Completed trajectories"| TreeMerger
    
    TreeMerger --> SampleQueue
    SampleQueue -->|"Training batches"| GradientCompute
    GradientCompute --> Optimizer
    Optimizer --> ModelWeights
```

**Diagram: Asynchronous Scheduling Pipeline**

Sources: [README.md:147-149]()

### Key Components

The asynchronous architecture consists of:

- **Inference Worker Pool**: Multiple workers serving inference requests in parallel, each potentially running a slightly stale version of the model
- **Sample Queue**: FIFO buffer with priority scoring to balance freshness vs throughput
- **Agent Environment Executors**: 200k+ parallel environment instances that make inference requests and execute actions
- **Weight Broadcasting**: Asynchronous mechanism to update inference workers with latest model weights

### Scheduling Strategies

| Strategy | Throughput | Sample Freshness | Use Case |
|----------|-----------|-----------------|----------|
| **Synchronous Batching** | Low | Perfect | Small-scale training |
| **Fully Async** | Very High | Poor (high staleness) | Pure throughput optimization |
| **Priority Queuing** | High | Good | Balanced approach (used by Forge) |
| **Hybrid Refresh** | Medium-High | Excellent | When compute budget allows |

Forge implements **Priority Queuing** with periodic weight synchronization to optimize the throughput-vs-freshness trade-off.

Sources: [README.md:149]()

---

## Throughput vs Off-Policyness Trade-offs

### The Off-Policyness Problem

In asynchronous RL training, samples are collected using model weights that differ from the current training checkpoint. This "off-policyness" can degrade learning stability and sample efficiency.

```mermaid
graph TB
    subgraph "Timeline"
        T0["Training Step 0<br/>Model v0"]
        T1["Training Step 1<br/>Model v1"]
        T2["Training Step 2<br/>Model v2"]
        T3["Training Step 3<br/>Model v3"]
    end
    
    subgraph "Sample Collection"
        S0["Samples collected<br/>with v0"]
        S1["Samples collected<br/>with v1"]
        S2["Samples collected<br/>with v2"]
    end
    
    subgraph "Training Batch Composition"
        B1["Batch 1<br/>Uses S0 (fresh)"]
        B2["Batch 2<br/>Uses S0+S1 (mixed)"]
        B3["Batch 3<br/>Uses S1+S2 (mixed)"]
    end
    
    T0 -.->|"Triggers"| S0
    T1 -.->|"Triggers"| S1
    T2 -.->|"Triggers"| S2
    
    S0 --> B1
    S0 --> B2
    S1 --> B2
    S1 --> B3
    S2 --> B3
    
    T1 --> B1
    T2 --> B2
    T3 --> B3
    
    B2 -.->|"Off-policy staleness"| Staleness["Staleness Issue<br/>v0 samples used<br/>with v2 model"]
```

**Diagram: Off-Policy Staleness in Asynchronous Training**

Sources: [README.md:149]()

### Balancing Strategy

Forge balances throughput and off-policyness through several mechanisms:

| Mechanism | Description | Impact |
|-----------|-------------|--------|
| **Sample Age Limits** | Discard samples older than N training steps | Reduces staleness, decreases throughput |
| **Importance Weighting** | Weight samples by age and policy divergence | Maintains throughput while correcting bias |
| **Dynamic Batch Sizing** | Larger batches when fresh samples available | Maximizes throughput opportunistically |
| **Periodic Synchronization** | Force inference workers to update every M steps | Bounded staleness guarantees |
| **Environment Prioritization** | Prioritize fast-completing environments | Increases sample freshness rate |

The optimal balance depends on:
- Model capacity and learning rate
- Environment complexity and episode length
- Available compute resources
- Target convergence speed

Sources: [README.md:149]()

---

## Combined System Architecture

The following diagram shows how tree-structured merging and asynchronous scheduling work together in the complete training pipeline:

```mermaid
graph TB
    subgraph "Training Loop"
        TrainingModel["Training Model<br/>Current checkpoint"]
        GradUpdate["Gradient Updates<br/>PPO/CISPO algorithm"]
    end
    
    subgraph "Async Inference Layer"
        InfModel1["Inference Copy 1<br/>Slightly stale weights"]
        InfModel2["Inference Copy 2<br/>Slightly stale weights"]
        InfModelN["Inference Copy N<br/>Slightly stale weights"]
    end
    
    subgraph "Tree Construction"
        TreeBuilder["Tree Builder<br/>Prefix identification"]
        SharedCompute["Shared Computation<br/>Forward passes"]
        BranchTracker["Branch Tracker<br/>Divergence points"]
    end
    
    subgraph "Environment Execution"
        Env1["Env Cluster 1<br/>~67k environments"]
        Env2["Env Cluster 2<br/>~67k environments"]
        Env3["Env Cluster 3<br/>~67k environments"]
    end
    
    subgraph "Sample Processing"
        MergedSamples["Merged Samples<br/>40x compression"]
        ExpandedSamples["Expanded Samples<br/>Individual trajectories"]
        RewardCompute["Reward Computation<br/>Process + outcome"]
        QualityFilter["Quality Filter<br/>Age + divergence"]
    end
    
    TrainingModel -->|"Async broadcast"| InfModel1
    TrainingModel -->|"Async broadcast"| InfModel2
    TrainingModel -->|"Async broadcast"| InfModelN
    
    InfModel1 --> Env1
    InfModel2 --> Env2
    InfModelN --> Env3
    
    Env1 -->|"Trajectory prefixes"| TreeBuilder
    Env2 -->|"Trajectory prefixes"| TreeBuilder
    Env3 -->|"Trajectory prefixes"| TreeBuilder
    
    TreeBuilder --> SharedCompute
    SharedCompute --> BranchTracker
    BranchTracker --> MergedSamples
    
    MergedSamples --> ExpandedSamples
    ExpandedSamples --> RewardCompute
    RewardCompute --> QualityFilter
    
    QualityFilter --> GradUpdate
    GradUpdate --> TrainingModel
```

**Diagram: Complete Training Optimization Pipeline**

Sources: [README.md:147-149]()

---

## Performance Metrics and Impact

### Training Speedup Breakdown

The following table shows how different optimizations contribute to the overall 40x speedup:

| Optimization Component | Individual Speedup | Cumulative Speedup |
|------------------------|-------------------|-------------------|
| **Baseline** (synchronous, independent rollouts) | 1x | 1x |
| **+ Tree-structured merging** | ~35x | 35x |
| **+ Asynchronous scheduling** | ~1.2x | 42x |
| **- Off-policy correction overhead** | 0.95x | **~40x final** |

### Resource Utilization

| Resource | Before Optimization | After Optimization | Improvement |
|----------|-------------------|-------------------|-------------|
| **GPU Utilization** | 45-60% | 85-95% | 1.7x |
| **Training Samples/Day** | ~60M | ~2.4B | 40x |
| **Environment Diversity** | Limited by compute | 200k+ environments | Bottleneck removed |
| **Time to Convergence** | Baseline | ~3x faster | 3x |

### Model Quality Impact

Despite the aggressive optimizations, model quality is preserved through:

- **CISPO Algorithm**: Ensures MoE stability during large-scale training (see [RL Algorithms and Rewards](#8.2))
- **Process Rewards**: Maintains generation quality monitoring throughout long contexts
- **Sample Quality Filtering**: Removes excessively stale or low-quality samples
- **Regular Synchronization**: Bounds maximum off-policy divergence

The combination of these optimizations enabled the rapid iteration from M2 to M2.1 to M2.5 over just 3.5 months, with SWE-Bench Verified scores improving faster than peer models in the Claude, GPT, and Gemini families.

Sources: [README.md:136-149]()

---

## Scaling Implications

### Infrastructure Requirements

The optimized training pipeline requires:

```mermaid
graph LR
    subgraph "Compute Resources"
        TrainingGPUs["Training GPUs<br/>Model updates"]
        InferenceGPUs["Inference GPUs<br/>Rollout generation"]
        CPUCluster["CPU Cluster<br/>Environment execution"]
    end
    
    subgraph "Storage Systems"
        SampleStore["Sample Storage<br/>Trajectory buffer"]
        CheckpointStore["Checkpoint Storage<br/>Model versions"]
        EnvStore["Environment Storage<br/>200k+ environments"]
    end
    
    subgraph "Network Infrastructure"
        HighBandwidth["High-Bandwidth Network<br/>Sample transfer"]
        LowLatency["Low-Latency Network<br/>Inference requests"]
    end
    
    TrainingGPUs <--> SampleStore
    InferenceGPUs <--> CPUCluster
    CPUCluster <--> EnvStore
    
    TrainingGPUs <--> CheckpointStore
    InferenceGPUs <--> CheckpointStore
    
    TrainingGPUs <--> HighBandwidth
    InferenceGPUs <--> LowLatency
    CPUCluster <--> LowLatency
```

**Diagram: Infrastructure Requirements for Optimized Training**

Sources: [README.md:145-149]()

### Future Scaling Directions

The current optimizations enable:

- **Continued Environment Scaling**: Adding more training environments without proportional compute increases
- **Faster Iteration Cycles**: Reduced time from training start to model deployment
- **Multi-Model Training**: Training multiple model variants in parallel with shared infrastructure
- **Continuous Learning**: Always-on training pipelines that incorporate new environments

The Forge framework's asynchronous architecture and tree-structured merging provide a foundation for continued RL scaling as mentioned in the README's promise of more comprehensive RL scaling details in future technical blog posts.

Sources: [README.md:163]()

---

# Page: Performance and Benchmarks

# Performance and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/bench_12.png](figures/bench_12.png)

</details>



## Purpose and Scope

This page documents the comprehensive performance metrics and benchmark results for MiniMax-M2.5 and M2.5-Lightning models. It covers quantitative performance across coding tasks, search and tool use, agent-based office work, and efficiency characteristics including token consumption and execution time.

For detailed breakdowns of specific benchmark categories, see:
- Coding benchmarks (SWE-Bench variants, VIBE-Pro): [Coding Benchmarks](#9.1)
- Search and tool use (BrowseComp, RISE): [Search and Tool Use Benchmarks](#9.2)
- Office work and agent evaluation (GDPval-MM): [Agent and Office Work Benchmarks](#9.3)
- Token efficiency and cost analysis: [Efficiency and Cost Analysis](#9.4)

For information about the training methodology that produced these results, see [Training Architecture](#8).

## Performance Overview

MiniMax-M2.5 achieves state-of-the-art performance across economically valuable tasks, with particular strength in coding, agentic tool use, and office work scenarios. The model demonstrates significant improvements in both capability and efficiency compared to previous generations.

### Key Performance Metrics

| Category | Benchmark | Score | Comparison |
|----------|-----------|-------|------------|
| **Coding** | SWE-Bench Verified | 80.2% | SOTA |
| | Multi-SWE-Bench | 51.3% | SOTA multilingual |
| | VIBE-Pro | On par with Opus 4.5 | Internal benchmark |
| **Search & Tools** | BrowseComp (with context mgmt) | 76.3% | Industry-leading |
| | RISE | Expert-level | Internal real-world tasks |
| **Office Work** | GDPval-MM | 59.0% win rate | vs mainstream models |
| **Efficiency** | Token consumption (SWE-Bench) | 3.52M avg | 5.4% reduction vs M2.1 |
| | Execution time (SWE-Bench) | 22.8 min avg | 37% faster than M2.1 |
| | Speed comparison | Matches Opus 4.6 | 22.9 min |

**Sources:** [README.md:57-63](), [README.md:127-128]()

## Model Variants and Serving Characteristics

M2.5 is available in two variants with identical capabilities but different throughput characteristics:

| Model | Throughput | Input Price | Output Price | Use Case |
|-------|------------|-------------|--------------|----------|
| **M2.5-Lightning** | 100 TPS | $0.3/M tokens | $2.4/M tokens | Speed-critical applications |
| **M2.5** | 50 TPS | $0.15/M tokens | $1.2/M tokens | Cost-optimized deployments |

Both variants support caching. At 100 TPS, continuous operation costs $1/hour. At 50 TPS, the cost drops to $0.3/hour, enabling four M2.5 instances to run continuously for a full year at $10,000.

**Sources:** [README.md:129-133]()

## Benchmark Evaluation Architecture

The following diagram illustrates how different benchmark categories map to model capabilities and evaluation infrastructure:

```mermaid
graph TB
    subgraph "Model Capabilities"
        M25["MiniMax-M2.5<br/>220GB model"]
        M25L["M2.5-Lightning<br/>100 TPS variant"]
    end
    
    subgraph "Coding Evaluation Suite"
        SWEBench["SWE-Bench Verified<br/>80.2%"]
        MultiSWE["Multi-SWE-Bench<br/>51.3%<br/>10+ languages"]
        VIBEPro["VIBE-Pro<br/>Internal benchmark"]
        TerminalBench["Terminal Bench 2"]
    end
    
    subgraph "Search & Tool Evaluation"
        BrowseComp["BrowseComp<br/>76.3%<br/>w/ context mgmt"]
        WideSearch["Wide Search"]
        RISE["RISE<br/>Expert-level tasks"]
    end
    
    subgraph "Office Work Evaluation"
        GDPval["GDPval-MM<br/>59.0% win rate"]
        MEWC["MEWC<br/>Excel competitions"]
        FinanceModel["Finance Modeling<br/>Expert-designed rubrics"]
    end
    
    subgraph "Academic Benchmarks"
        AIME["AIME25: 86.3%"]
        GPQA["GPQA-D: 85.2%"]
        SciCode["SciCode: 44.4%"]
        IFBench["IFBench: 70.0%"]
    end
    
    subgraph "Evaluation Infrastructure"
        ClaudeCode["Claude Code scaffolding"]
        WebExplorer["WebExplorer framework"]
        Playwright["Playwright browser tools"]
        Docker["Dockerized environments"]
    end
    
    M25 --> SWEBench
    M25 --> MultiSWE
    M25 --> VIBEPro
    M25 --> TerminalBench
    
    M25 --> BrowseComp
    M25 --> WideSearch
    M25 --> RISE
    
    M25 --> GDPval
    M25 --> MEWC
    M25 --> FinanceModel
    
    M25 --> AIME
    M25 --> GPQA
    M25 --> SciCode
    M25 --> IFBench
    
    M25L --> SWEBench
    M25L --> BrowseComp
    
    ClaudeCode -.->|executes| SWEBench
    ClaudeCode -.->|executes| MultiSWE
    ClaudeCode -.->|executes| VIBEPro
    ClaudeCode -.->|modified Dockerfiles| TerminalBench
    
    WebExplorer -.->|agent framework| BrowseComp
    WebExplorer -.->|agent framework| WideSearch
    WebExplorer -.->|+ Playwright| RISE
    
    Docker -.->|containerized<br/>deployment| VIBEPro
    Docker -.->|8-core 16GB<br/>sandbox| TerminalBench
    
    style M25 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SWEBench fill:#f9f9f9,stroke:#333,stroke-width:1px
    style BrowseComp fill:#f9f9f9,stroke:#333,stroke-width:1px
    style GDPval fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Sources:** [README.md:240-249]()

## Performance Evolution and Improvement Rate

M2.5 represents the third major release in 3.5 months (late October to early February), demonstrating rapid capability advancement. The improvement rate in SWE-Bench Verified significantly exceeds peer model families.

### SWE-Bench Verified Progress

| Model | Score | Release Timeframe |
|-------|-------|-------------------|
| M2.0 | ~60% | Late October |
| M2.1 | ~70% | December |
| M2.5 | 80.2% | February |

The M2-series progression outpaces Claude, GPT, and Gemini model families on this benchmark, as illustrated in [README.md:140]() (bench_10.png figure).

**Sources:** [README.md:136-141]()

## Cross-Harness Generalization

M2.5 demonstrates strong generalization across different coding agent harnesses, a key indicator of robustness:

| Harness | M2.5 Score | Claude Opus 4.6 Score |
|---------|------------|----------------------|
| Droid | 79.7% | 78.9% |
| OpenCode | 76.1% | 75.9% |
| Claude Code (default) | 80.2% | - |

This cross-harness consistency indicates the model performs well regardless of scaffolding environment, reducing dependency on specific agent frameworks.

**Sources:** [README.md:91-93]()

## Evaluation Pipeline and Methodology

The following diagram shows the technical pipeline for benchmark evaluation, connecting infrastructure components to specific benchmarks:

```mermaid
graph LR
    subgraph "Test Data Sources"
        SWEData["SWE-Bench dataset<br/>Verified & Multilingual"]
        VIBEData["VIBE-Pro requirements<br/>+ visual verification"]
        BrowseData["BrowseComp tasks"]
        RISEData["RISE expert questions"]
        GDPData["GDPval-MM test set"]
    end
    
    subgraph "Evaluation Framework"
        ClaudeCodeScaffold["Claude Code 2.0.64<br/>Python scaffolding"]
        WebExpAgent["WebExplorer agent<br/>Liu et al. 2025"]
        PlaywrightTools["Playwright tools<br/>browser automation"]
        LLMJudge["LLM-as-a-judge<br/>pairwise comparison"]
    end
    
    subgraph "Runtime Environment"
        DockerEnv["Docker containers<br/>8-core 16GB"]
        ContextMgmt["Context management<br/>30% threshold"]
        TimeoutMech["Timeout handling<br/>7200s + retries"]
    end
    
    subgraph "Output Processing"
        AutoVerify["Automated verification<br/>interaction + visual"]
        ExcelCompare["Cell-by-cell comparison"]
        TrajectoryEval["Trajectory evaluation<br/>+ token cost"]
    end
    
    subgraph "Results"
        ScoreAvg["Average over 3-4 runs"]
        TokenCost["Token cost calculation<br/>vendor API pricing"]
        WinRate["Win/tie/loss rates"]
    end
    
    SWEData --> ClaudeCodeScaffold
    VIBEData --> ClaudeCodeScaffold
    BrowseData --> WebExpAgent
    RISEData --> WebExpAgent
    GDPData --> LLMJudge
    
    ClaudeCodeScaffold --> DockerEnv
    WebExpAgent --> ContextMgmt
    WebExpAgent --> PlaywrightTools
    
    DockerEnv --> TimeoutMech
    
    ClaudeCodeScaffold --> AutoVerify
    VIBEData --> AutoVerify
    GDPData --> TrajectoryEval
    
    AutoVerify --> ScoreAvg
    ExcelCompare --> ScoreAvg
    TrajectoryEval --> WinRate
    TrajectoryEval --> TokenCost
    
    style ClaudeCodeScaffold fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WebExpAgent fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LLMJudge fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:239-249]()

## Additional Academic Benchmarks

In addition to domain-specific evaluations, M2.5 was tested on standard academic benchmarks using methods from the Artificial Analysis Intelligence Index leaderboard:

| Benchmark | M2.5 | M2.1 | Sonnet 4.5 | Opus 4.5 | Opus 4.6 | Gemini 3 Pro | GPT-5.2 |
|-----------|------|------|------------|----------|----------|--------------|---------|
| **AIME25** | 86.3 | 83.0 | 88.0 | 91.0 | 95.6 | 96.0 | 98.0 |
| **GPQA-D** | 85.2 | 83.0 | 83.0 | 87.0 | 90.0 | 91.0 | 90.0 |
| **HLE w/o tools** | 19.4 | 22.2 | 17.3 | 28.4 | 30.7 | 37.2 | 31.4 |
| **SciCode** | 44.4 | 41.0 | 45.0 | 50.0 | 52.0 | 56.0 | 52.0 |
| **IFBench** | 70.0 | 70.0 | 57.0 | 58.0 | 53.0 | 70.0 | 75.0 |
| **AA-LCR** | 69.5 | 62.0 | 66.0 | 74.0 | 71.0 | 71.0 | 73.0 |

These benchmarks evaluate mathematical reasoning (AIME25), scientific knowledge (GPQA-D, SciCode), instruction following (IFBench), and long-context reasoning (AA-LCR).

**Sources:** [README.md:230-237](), [README.md:249]()

## Detailed Evaluation Methodologies

### SWE-Bench Evaluation Protocol

The SWE-Bench suite (Verified, Multilingual, Pro, Multi-SWE-Bench) uses the following standardized approach:

1. **Infrastructure**: Internal evaluation infrastructure using Claude Code as scaffolding
2. **Prompt Override**: Default system prompt is overridden (see [README.md:211-215]() for recommended prompt)
3. **Averaging**: Results averaged over 4 runs for statistical reliability
4. **Cross-validation**: SWE-Bench Verified additionally tested on Droid and OpenCode scaffoldings with default prompts

**Sources:** [README.md:240]()

### Terminal Bench 2 Configuration

Terminal Bench 2 evaluation uses modified specifications:

- **Scaffolding**: Claude Code 2.0.64
- **Docker Modifications**: Modified Dockerfiles to ensure problem correctness
- **Resources**: 8-core CPU, 16 GB memory (expanded from defaults)
- **Timeout**: 7,200 seconds uniformly applied
- **Toolset**: Basic tools (ps, curl, git) equipped per problem
- **Retry Logic**: Detection mechanism for empty scaffolding responses with retries; no timeout retries
- **Averaging**: Results averaged over 4 runs

**Sources:** [README.md:241]()

### VIBE-Pro Evaluation Pipeline

VIBE-Pro (internal benchmark) evaluates full-stack development capabilities:

- **Scaffolding**: Claude Code for automated verification
- **Verification Scope**: Interaction logic and visual effects of programs
- **Deployment**: Containerized deployment with dynamic interaction environment
- **Requirements**: Unified requirements set across all tests
- **Averaging**: Results averaged over 3 runs

**Sources:** [README.md:242]()

### Search Benchmark Framework

BrowseComp, Wide Search, and RISE use WebExplorer-based evaluation:

- **Agent Framework**: WebExplorer (Liu et al., 2025)
- **Context Management**: BrowseComp discards all history when token usage exceeds 30% of maximum context
- **RISE Extensions**: Playwright-based browser tool suite added to WebExplorer framework for complex web interactions
- **Task Scope**: RISE contains real questions from human experts evaluating multi-step information retrieval

**Sources:** [README.md:243-245]()

### Office Work Evaluation (GDPval-MM)

GDPval-MM framework assesses office task performance:

- **Base Dataset**: Built on open-source GDPval test set
- **Evaluation Method**: LLM-as-a-judge with pairwise win/tie/loss judgments
- **Scope**: Complete trajectory evaluation (not just final output)
- **Metrics**: Deliverable quality, trajectory professionalism, token cost per task
- **Cost Calculation**: Based on vendor official API pricing without caching
- **Excel Benchmarks**: 
  - MEWC: 179 problems from Excel esports competitions (2021-2026), cell-by-cell output comparison
  - Finance Modeling: Expert-designed rubrics, averaged over 3 runs

**Sources:** [README.md:246-248]()

## Performance Characteristics Across Deployment Options

M2.5's benchmark performance remains consistent across deployment methods:

| Deployment Type | Performance Impact | Notes |
|-----------------|-------------------|-------|
| **MiniMax API** | Full performance | Served at 100 TPS (Lightning) or 50 TPS (standard) |
| **SGLang Local** | Full performance | Built-in parser support, recommended |
| **vLLM Local** | Full performance | Built-in parser support, recommended |
| **Transformers Local** | Full performance | Manual tool call parsing required |
| **KTransformers** | Full performance | Alternative local deployment option |

All deployment options support the same generation parameters (`temperature=1.0`, `top_p=0.95`, `top_k=40`) that were used during benchmark evaluation.

For deployment-specific setup, see [Local Deployment](#6) and its subsections.

**Sources:** [README.md:189-215]()

## Efficiency Gains from RL Training

The Forge RL framework (see [Training Architecture](#8)) optimizes not just for accuracy but also for token efficiency and task decomposition:

### Token Efficiency Improvements

- **M2.5 average**: 3.52M tokens per SWE-Bench Verified task
- **M2.1 average**: 3.72M tokens per SWE-Bench Verified task
- **Reduction**: 5.4% fewer tokens for equivalent or better results

### Round Reduction in Agentic Tasks

Across BrowseComp, Wide Search, and RISE benchmarks, M2.5 achieves better results with approximately 20% fewer search rounds compared to M2.1, indicating more efficient reasoning paths.

**Sources:** [README.md:109-110](), [README.md:127]()

## Architectural Reasoning Improvements

M2.5 exhibits emergent "spec-writing tendency" during coding tasks:

1. **Planning Phase**: Before writing code, M2.5 decomposes and plans features, structure, and UI design
2. **Architectural Thinking**: Approaches problems from the perspective of an experienced software architect
3. **Lifecycle Coverage**: Reliable performance across entire development lifecycle:
   - 0-to-1: System design and environment setup
   - 1-to-10: System development
   - 10-to-90: Feature iteration
   - 90-to-100: Code review and system testing

4. **Platform Span**: Covers Web, Android, iOS, Windows including server-side APIs, business logic, databases (not just frontend demos)

**Sources:** [README.md:77-79]()

## Training Data and Environment Coverage

M2.5's benchmark performance is supported by extensive training coverage:

- **Languages**: 10+ programming languages including Go, C, C++, TypeScript, Rust, Kotlin, Python, Java, JavaScript, PHP, Lua, Dart, Ruby
- **Environments**: 200,000+ real-world training environments
- **Tasks**: Beyond bug-fixing, covering full development lifecycle
- **RL Scaling**: Hundreds of thousands of training environments derived from MiniMax's internal workflows

**Sources:** [README.md:79](), [README.md:145]()

## Benchmark Figures Reference

The README includes 12 benchmark figures visualizing performance:

| Figure | Content | Lines |
|--------|---------|-------|
| bench_1/bench_2 | Coding benchmark comparison | 70-74 |
| bench_3/bench_4 | VIBE-Pro results | 83-88 |
| bench_5/bench_6 | Search and tool calling performance | 97-102 |
| bench_7/bench_8 | Office work and GDPval-MM results | 115-120 |
| bench_10 | Improvement rate vs peer models | 140 |
| bench_11/bench_12 | Overall performance summary (README header) | 50-54 |

These figures provide visual comparison with Claude Sonnet 4.5, Claude Opus 4.5/4.6, Gemini 3 Pro, and GPT-5.2 models.

**Sources:** [README.md:50-54](), [README.md:70-140]()

## Production Deployment Validation

M2.5's performance has been validated in production use at MiniMax:

- **Company-wide adoption**: 30% of overall tasks autonomously completed by M2.5
- **Departments**: R&D, product, sales, HR, finance
- **Coding penetration**: 80% of newly committed code generated by M2.5
- **User-created Experts**: 10,000+ custom Experts built on MiniMax Agent platform

This production usage provides real-world validation of benchmark performance across diverse task types.

**Sources:** [README.md:177-178]()

---

For detailed analysis of specific benchmark categories, see the following subsections:
- [Coding Benchmarks](#9.1) - SWE-Bench variants, VIBE-Pro, Terminal Bench
- [Search and Tool Use Benchmarks](#9.2) - BrowseComp, RISE, Wide Search
- [Agent and Office Work Benchmarks](#9.3) - GDPval-MM, MEWC, Finance Modeling
- [Efficiency and Cost Analysis](#9.4) - Token consumption, execution time, pricing comparison

---

# Page: Coding Benchmarks

# Coding Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/bench_12.png](figures/bench_12.png)

</details>



## Purpose and Scope

This document provides a detailed breakdown of MiniMax-M2.5's performance on coding benchmarks, including SWE-Bench Verified, Multi-SWE-Bench, VIBE-Pro, and Terminal Bench 2. It covers evaluation methodologies, multi-scaffolding generalization, and comparisons with other frontier models.

For broader information about M2.5's capabilities beyond coding, see [Model Capabilities](#3). For overall performance metrics including search and office work, see [Performance and Benchmarks](#9). For efficiency and cost analysis related to coding tasks, see [Efficiency and Cost Analysis](#9.4).

---

## SWE-Bench Verified Performance

MiniMax-M2.5 achieves **80.2% on SWE-Bench Verified**, representing state-of-the-art performance in automated software engineering tasks. This benchmark evaluates the model's ability to resolve real-world GitHub issues from popular Python repositories.

### Multi-Scaffolding Generalization

A key strength of M2.5 is its ability to generalize across different coding agent harnesses, demonstrating robustness beyond training distribution:

| Scaffolding | MiniMax-M2.5 | Claude Opus 4.6 |
|-------------|--------------|-----------------|
| **Claude Code** (default) | 80.2% | - |
| **Droid** | 79.7% | 78.9% |
| **OpenCode** | 76.1% | 75.9% |

The model maintains strong performance across all three scaffolding environments, with M2.5 outperforming Claude Opus 4.6 on both Droid and OpenCode harnesses.

### Evaluation Methodology

SWE-Bench Verified evaluations follow this protocol:

- **Infrastructure**: Internal testing infrastructure
- **Scaffolding**: Claude Code as primary harness
- **System Prompt**: Default prompt overridden
- **Runs**: Results averaged over 4 runs
- **Additional Testing**: Droid and OpenCode scaffoldings with default prompts

Sources: [README.md:91-93](), [README.md:240]()

---

## Multi-SWE-Bench and Multilingual Testing

MiniMax-M2.5 achieves **51.3% on Multi-SWE-Bench**, demonstrating strong multilingual coding capabilities. The model was trained on over **10 languages** across more than **200,000 real-world environments**.

### Supported Languages

The training corpus includes:
- Python
- JavaScript / TypeScript
- Java
- C / C++
- Rust
- Go
- Kotlin
- PHP
- Lua
- Dart
- Ruby

### Full Development Lifecycle Coverage

M2.5 delivers reliable performance across the entire development lifecycle:

1. **0-to-1**: System design and environment setup
2. **1-to-10**: System development
3. **10-to-90**: Feature iteration
4. **90-to-100**: Code review and system testing

The model handles full-stack projects spanning multiple platforms:
- Web applications
- Android development
- iOS development
- Windows applications
- Server-side APIs
- Business logic
- Database integration

Sources: [README.md:59](), [README.md:79]()

---

## VIBE-Pro Internal Benchmark

VIBE-Pro is an upgraded version of the VIBE benchmark, designed to evaluate complex and challenging coding tasks with significantly increased task complexity, domain coverage, and evaluation accuracy.

### Benchmark Design

- **Purpose**: Evaluate end-to-end system development capabilities
- **Scaffolding**: Claude Code for automatic verification
- **Verification**: Interaction logic and visual effects testing
- **Infrastructure**: Unified pipeline with requirements set, containerized deployment, and dynamic interaction environment
- **Runs**: Results averaged over 3 runs

### Performance Comparison

| Model | VIBE-Pro Score |
|-------|----------------|
| MiniMax-M2.5 | On par with Opus 4.5 |
| Claude Opus 4.5 | Baseline comparison |

The VIBE-Pro benchmark goes beyond simple bug-fixing to test comprehensive system design, implementation, and integration capabilities.

Sources: [README.md:81-89](), [README.md:242]()

---

## Terminal Bench 2 Performance

Terminal Bench 2 evaluates the model's ability to work with command-line interfaces, system administration tasks, and terminal-based workflows.

### Evaluation Configuration

| Parameter | Value |
|-----------|-------|
| **Scaffolding** | Claude Code 2.0.64 |
| **CPU Cores** | 8 cores |
| **Memory** | 16 GB |
| **Timeout** | 7,200 seconds |
| **Tools** | ps, curl, git, etc. |
| **Runs** | Averaged over 4 runs |

### Evaluation Improvements

The testing infrastructure includes several enhancements:

- Modified Dockerfiles to ensure problem correctness
- Uniform sandbox specifications across all problems
- Basic toolset provisioning for each problem
- Detection mechanism for empty scaffolding responses
- Retry logic for abnormal interruption scenarios (excluding timeouts)

Sources: [README.md:241]()

---

## Spec-Writing and Architectural Thinking

A significant emergent capability of M2.5 is its **spec-writing tendency**: before writing any code, the model actively decomposes and plans features, structure, and UI design from the perspective of an experienced software architect.

This architectural thinking approach enables:

- Better project planning and decomposition
- More maintainable code structure
- Clearer separation of concerns
- Systematic feature implementation

Sources: [README.md:77-78]()

---

## Benchmark Testing Architecture

The following diagram illustrates the multi-scaffolding testing infrastructure used for SWE-Bench evaluations:

```mermaid
graph TB
    subgraph "Model Under Test"
        M25["MiniMax-M2.5<br/>80.2% SWE-Bench Verified"]
    end
    
    subgraph "Testing Infrastructure"
        Internal["Internal Testing<br/>Infrastructure"]
    end
    
    subgraph "Scaffolding Harnesses"
        ClaudeCode["Claude Code<br/>Default scaffolding<br/>80.2% score"]
        Droid["Droid Harness<br/>79.7% score"]
        OpenCode["OpenCode Harness<br/>76.1% score"]
    end
    
    subgraph "Evaluation Benchmarks"
        SWEVerified["SWE-Bench Verified<br/>Real GitHub issues"]
        MultiSWE["Multi-SWE-Bench<br/>Multilingual: 51.3%"]
        VIBEPro["VIBE-Pro<br/>Full-stack projects"]
        TerminalBench["Terminal Bench 2<br/>CLI tasks"]
    end
    
    subgraph "Configuration"
        SystemPrompt["System Prompt<br/>Overridden for consistency"]
        Runs["4-Run Average<br/>3-Run for VIBE-Pro"]
    end
    
    M25 --> Internal
    
    Internal --> ClaudeCode
    Internal --> Droid
    Internal --> OpenCode
    
    ClaudeCode --> SWEVerified
    ClaudeCode --> MultiSWE
    ClaudeCode --> VIBEPro
    ClaudeCode --> TerminalBench
    
    Droid --> SWEVerified
    OpenCode --> SWEVerified
    
    SystemPrompt --> ClaudeCode
    SystemPrompt --> Droid
    SystemPrompt --> OpenCode
    
    Runs --> SWEVerified
    Runs --> MultiSWE
    Runs --> TerminalBench
```

Sources: [README.md:240-242]()

---

## Training Environment Scope

The following diagram shows the comprehensive training environment that enables M2.5's coding capabilities:

```mermaid
graph TB
    subgraph "Training Data"
        Environments["200,000+ Real-World<br/>Environments"]
    end
    
    subgraph "Language Coverage"
        Python["Python"]
        JavaScript["JavaScript/<br/>TypeScript"]
        Java["Java"]
        Systems["C/C++/<br/>Rust/Go"]
        Mobile["Kotlin/<br/>Dart"]
        Other["PHP/Lua/<br/>Ruby"]
    end
    
    subgraph "Platform Coverage"
        Web["Web Applications<br/>Frontend + Backend"]
        Android["Android"]
        iOS["iOS"]
        Windows["Windows"]
        Server["Server APIs<br/>Business Logic<br/>Databases"]
    end
    
    subgraph "Development Lifecycle"
        Stage0["0-to-1<br/>System Design<br/>Environment Setup"]
        Stage1["1-to-10<br/>System Development"]
        Stage10["10-to-90<br/>Feature Iteration"]
        Stage90["90-to-100<br/>Code Review<br/>System Testing"]
    end
    
    Environments --> Python
    Environments --> JavaScript
    Environments --> Java
    Environments --> Systems
    Environments --> Mobile
    Environments --> Other
    
    Python --> Web
    JavaScript --> Web
    Java --> Server
    Systems --> Server
    Mobile --> Android
    Mobile --> iOS
    
    Web --> Stage0
    Android --> Stage0
    iOS --> Stage0
    Windows --> Stage0
    Server --> Stage0
    
    Stage0 --> Stage1
    Stage1 --> Stage10
    Stage10 --> Stage90
```

Sources: [README.md:79]()

---

## Comparative Performance Summary

### SWE-Bench Family

| Benchmark | MiniMax-M2.5 | MiniMax-M2.1 | Claude Opus 4.6 | Claude Sonnet 4.5 | Gemini 3 Pro | GPT-5.2 |
|-----------|--------------|--------------|-----------------|-------------------|--------------|---------|
| **SWE-Bench Verified** | 80.2% | - | - | - | - | - |
| **Multi-SWE-Bench** | 51.3% | - | - | - | - | - |
| **Droid Harness** | 79.7% | - | 78.9% | - | - | - |
| **OpenCode Harness** | 76.1% | - | 75.9% | - | - | - |

### Additional Coding-Related Benchmarks

| Benchmark | MiniMax-M2.5 | MiniMax-M2.1 | Claude Opus 4.6 | Gemini 3 Pro | GPT-5.2 |
|-----------|--------------|--------------|-----------------|--------------|---------|
| **SciCode** | 44.4 | 41.0 | 52.0 | 56.0 | 52.0 |
| **IFBench** | 70.0 | 70.0 | 53.0 | 70.0 | 75.0 |

Sources: [README.md:230-237]()

---

## Evaluation Pipeline Details

The following diagram illustrates the end-to-end evaluation pipeline for coding benchmarks:

```mermaid
flowchart LR
    subgraph "Input"
        Benchmark["Benchmark Dataset<br/>SWE-Bench/VIBE-Pro/etc"]
        Problem["Problem Instance<br/>GitHub issue or task"]
    end
    
    subgraph "Scaffolding Layer"
        ClaudeCode2["Claude Code Scaffolding<br/>Version 2.0.64"]
        SystemPrompt2["System Prompt Override<br/>Consistency across models"]
        Tools["Toolset Provision<br/>ps, curl, git, etc."]
    end
    
    subgraph "Model Execution"
        M25Exec["M2.5 Model<br/>4 or 3 run iterations"]
        SpecWrite["Spec-Writing Phase<br/>Architecture planning"]
        CodeGen["Code Generation<br/>Implementation"]
    end
    
    subgraph "Verification"
        Container["Containerized<br/>Deployment<br/>8-core CPU, 16GB RAM"]
        InteractionTest["Interaction Logic<br/>Verification"]
        VisualTest["Visual Effects<br/>Testing"]
        UnitTest["Unit Test<br/>Execution"]
    end
    
    subgraph "Scoring"
        Compare["Output Comparison<br/>Expected vs Actual"]
        Average["Multi-Run Average<br/>Final Score"]
    end
    
    Benchmark --> Problem
    Problem --> ClaudeCode2
    
    SystemPrompt2 --> ClaudeCode2
    Tools --> ClaudeCode2
    
    ClaudeCode2 --> M25Exec
    
    M25Exec --> SpecWrite
    SpecWrite --> CodeGen
    
    CodeGen --> Container
    
    Container --> InteractionTest
    Container --> VisualTest
    Container --> UnitTest
    
    InteractionTest --> Compare
    VisualTest --> Compare
    UnitTest --> Compare
    
    Compare --> Average
```

Sources: [README.md:240-242]()

---

## Key Performance Insights

### Generalization Strength

M2.5 demonstrates strong **out-of-distribution generalization**, maintaining high performance across unfamiliar scaffolding environments. This indicates the model has learned robust coding capabilities rather than overfitting to specific evaluation harnesses.

### Multilingual Excellence

Performance on Multi-SWE-Bench (51.3%) is particularly pronounced, reflecting training on diverse languages and real-world codebases across multiple programming ecosystems.

### Architectural Thinking

The emergent **spec-writing capability** distinguishes M2.5 from previous generations, enabling better project planning and more maintainable code structure before implementation begins.

### Full-Stack Capability

Unlike models focused solely on frontend demos or single-language tasks, M2.5 covers the complete development lifecycle across web, mobile, desktop, and server-side platforms.

Sources: [README.md:67](), [README.md:77-79]()

---

## Evaluation Methodology Reference

For complete evaluation methodology details, including:

- SWE-Bench Verified testing protocol
- Multi-SWE-Bench evaluation approach
- VIBE-Pro unified pipeline specifications
- Terminal Bench 2 configuration parameters

See the evaluation methods appendix in [README.md:239-249]().

All coding benchmarks use consistent evaluation infrastructure with multiple runs for statistical reliability. SWE-Bench and Terminal Bench 2 average over 4 runs, while VIBE-Pro averages over 3 runs.

Sources: [README.md:239-249]()

---

# Page: Search and Tool Use Benchmarks

# Search and Tool Use Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the performance benchmarks for MiniMax-M2.5's search and tool use capabilities. It covers three primary evaluation frameworks: BrowseComp (public benchmark), Wide Search (public benchmark), and RISE (internal benchmark). These benchmarks measure the model's ability to navigate web environments, retrieve information across multiple steps, and make efficient tool-calling decisions.

For coding-specific performance metrics, see [Coding Benchmarks](#9.1). For office work and agent task evaluation, see [Agent and Office Work Benchmarks](#9.3). For general tool calling implementation and usage patterns, see [Tool Calling](#7).

**Sources:** [README.md:95-109](), [README.md:243-245]()

---

## Overview of Search and Tool Use Performance

MiniMax-M2.5 demonstrates state-of-the-art performance in search and tool calling tasks, achieving **76.3% on BrowseComp** (with context management) and excelling on internal real-world professional search tasks. Compared to M2.1, the model completes these tasks using approximately **20% fewer search rounds** while maintaining or improving accuracy, indicating more efficient reasoning paths.

### Key Performance Indicators

| Metric | M2.5 Performance | Improvement over M2.1 |
|--------|------------------|----------------------|
| **BrowseComp** | 76.3% (with context mgmt) | Industry-leading |
| **Search Rounds** | Baseline | ~20% reduction |
| **Token Efficiency** | Higher efficiency | ~20% improvement |
| **Scaffolding Generalization** | More stable | Better cross-scaffold performance |

**Sources:** [README.md:59](), [README.md:105-109]()

---

## BrowseComp Benchmark

### Benchmark Description

BrowseComp evaluates a model's ability to browse and comprehend web content to answer complex questions. The evaluation requires multi-step navigation through web pages, information extraction, and reasoning across retrieved content.

### Evaluation Framework

```mermaid
graph TB
    subgraph "BrowseComp Evaluation Pipeline"
        Task["BrowseComp Task"]
        WebExplorer["WebExplorer Agent Framework<br/>(Liu et al., 2025)"]
        
        Task --> WebExplorer
    end
    
    subgraph "M2.5 Processing"
        Model["MiniMax-M2.5 Model"]
        ToolCalling["Tool Calling System<br/>minimax:tool_call parser"]
        ContextMgmt["Context Management<br/>30% threshold detection"]
        
        WebExplorer --> Model
        Model --> ToolCalling
        ToolCalling --> ContextMgmt
    end
    
    subgraph "Context Management Strategy"
        TokenUsage["Token Usage Monitoring"]
        ThresholdCheck{"Usage > 30%<br/>of max context?"}
        HistoryDiscard["Discard All History"]
        Continue["Continue with History"]
        
        ContextMgmt --> TokenUsage
        TokenUsage --> ThresholdCheck
        ThresholdCheck -->|Yes| HistoryDiscard
        ThresholdCheck -->|No| Continue
        HistoryDiscard --> Model
        Continue --> Model
    end
    
    subgraph "Output"
        Answer["Final Answer"]
        ToolCalling --> Answer
    end
```

**Diagram: BrowseComp Evaluation Architecture with Context Management**

The BrowseComp benchmark uses the WebExplorer agent framework as its evaluation harness. M2.5 processes tasks through its tool calling system, with a critical context management strategy: when token usage exceeds 30% of the maximum context window, all conversation history is discarded to prevent context overflow while maintaining task performance.

**Sources:** [README.md:243]()

### Performance Results

MiniMax-M2.5 achieved **76.3%** on BrowseComp with context management enabled. This score represents industry-leading performance on web browsing and comprehension tasks.

The context management strategy (30% threshold) is a key factor in this performance, balancing:
- **Information retention**: Keeping sufficient history for coherent reasoning
- **Context window efficiency**: Preventing overflow in long browsing sessions
- **Task completion rate**: Maintaining performance under resource constraints

**Sources:** [README.md:59](), [README.md:243]()

---

## Wide Search Benchmark

### Benchmark Description

Wide Search evaluates a model's ability to perform broad information retrieval tasks across multiple web sources. Unlike BrowseComp, which focuses on deep comprehension of specific pages, Wide Search tests the model's capacity to aggregate information from diverse sources.

### Evaluation Framework

The Wide Search benchmark uses the same WebExplorer agent framework as BrowseComp but focuses on breadth rather than depth of search.

```mermaid
graph LR
    subgraph "Wide Search Evaluation"
        Query["Search Query"]
        WebExplorer2["WebExplorer Framework"]
        
        Query --> WebExplorer2
    end
    
    subgraph "Search Strategy"
        MultiSource["Multiple Source<br/>Retrieval"]
        Aggregation["Information<br/>Aggregation"]
        Synthesis["Cross-Source<br/>Synthesis"]
        
        WebExplorer2 --> MultiSource
        MultiSource --> Aggregation
        Aggregation --> Synthesis
    end
    
    subgraph "M2.5 Tool Use"
        SearchTool["Search Tool<br/>Invocation"]
        BrowseTool["Browse Tool<br/>Invocation"]
        ToolEfficiency["Reduced Round Count<br/>~20% fewer rounds"]
        
        Synthesis --> SearchTool
        SearchTool --> BrowseTool
        BrowseTool --> ToolEfficiency
    end
    
    subgraph "Result"
        SynthesizedAnswer["Synthesized Answer"]
        ToolEfficiency --> SynthesizedAnswer
    end
```

**Diagram: Wide Search Multi-Source Retrieval Architecture**

**Sources:** [README.md:105](), [README.md:244]()

### Performance Characteristics

M2.5 demonstrates industry-leading performance on Wide Search, with notable improvements in:

1. **Search round efficiency**: ~20% reduction compared to M2.1
2. **Token efficiency**: More concise reasoning paths
3. **Result quality**: Better information synthesis across sources

**Sources:** [README.md:105-109]()

---

## RISE: Realistic Interactive Search Evaluation

### Benchmark Description

RISE (Realistic Interactive Search Evaluation) is an internal benchmark designed to measure search capabilities on real-world professional tasks. Unlike public benchmarks that may use simplified scenarios, RISE contains actual questions from human experts and evaluates multi-step information retrieval combined with complex web interactions.

### Design Rationale

Professional search tasks differ significantly from simple query-response patterns:

- **Search engines are a small part**: Most expert work involves deep exploration of information-dense webpages
- **Multi-step reasoning**: Tasks require chaining multiple retrieval and reasoning steps
- **Complex interactions**: Beyond simple reading, tasks may require form filling, navigation, and data extraction

RISE addresses these requirements by focusing on realistic professional scenarios rather than simplified benchmarks.

**Sources:** [README.md:107-108](), [README.md:245]()

### Technical Architecture

```mermaid
graph TB
    subgraph "RISE Task Definition"
        ExpertQ["Real Questions from<br/>Human Experts"]
        ProfScenarios["Professional Task<br/>Scenarios"]
        
        ExpertQ --> ProfScenarios
    end
    
    subgraph "Evaluation Infrastructure"
        BaseFramework["WebExplorer Agent<br/>Framework Base"]
        PlaywrightTools["Playwright Browser<br/>Tool Suite"]
        
        ProfScenarios --> BaseFramework
        BaseFramework --> PlaywrightTools
    end
    
    subgraph "Tool Suite Capabilities"
        Navigate["Page Navigation"]
        FormInteraction["Form Filling"]
        DataExtract["Data Extraction"]
        ElementInteract["Element Interaction"]
        
        PlaywrightTools --> Navigate
        PlaywrightTools --> FormInteraction
        PlaywrightTools --> DataExtract
        PlaywrightTools --> ElementInteract
    end
    
    subgraph "M2.5 Processing"
        MultiStep["Multi-Step<br/>Retrieval"]
        ComplexReason["Complex Web<br/>Reasoning"]
        ToolChain["Tool Call<br/>Chaining"]
        
        Navigate --> MultiStep
        FormInteraction --> MultiStep
        DataExtract --> MultiStep
        ElementInteract --> MultiStep
        
        MultiStep --> ComplexReason
        ComplexReason --> ToolChain
    end
    
    subgraph "Evaluation Metrics"
        TaskCompletion["Task Completion<br/>Accuracy"]
        StepEfficiency["Step Efficiency"]
        ExpertLevel["Expert-Level<br/>Performance"]
        
        ToolChain --> TaskCompletion
        ToolChain --> StepEfficiency
        TaskCompletion --> ExpertLevel
    end
```

**Diagram: RISE Internal Benchmark Architecture with Playwright Integration**

**Sources:** [README.md:245]()

### Component Details

#### WebExplorer Agent Framework

RISE builds on the WebExplorer agent framework (Liu et al., 2025), which provides:
- Structured web navigation capabilities
- History management
- Tool invocation patterns

#### Playwright Browser Tool Suite

Added on top of WebExplorer, the Playwright-based tool suite enables:
- **Page Navigation**: Navigate to URLs, follow links, back/forward actions
- **Form Interaction**: Fill text fields, select dropdowns, submit forms
- **Data Extraction**: Extract text, tables, structured data from pages
- **Element Interaction**: Click buttons, scroll, handle dynamic content

**Sources:** [README.md:245]()

### Performance Results

M2.5 excels at expert-level search tasks in real-world settings. The model demonstrates:

- **Professional-grade search**: Comparable to human expert search patterns
- **Multi-step reasoning**: Successful completion of complex information retrieval chains
- **Efficient tool use**: Reduced rounds compared to M2.1 (~20% improvement)

**Sources:** [README.md:108](), [README.md:109]()

---

## Tool Use Efficiency Improvements

### Decision-Making and Search Rounds

M2.5 demonstrates significantly better decision-making in agentic tasks compared to previous versions. The model has learned to solve problems with:

- **More precise search rounds**: Fewer unnecessary tool calls
- **Better token efficiency**: More concise reasoning paths
- **Approximately 20% fewer rounds** compared to M2.1 across BrowseComp, Wide Search, and RISE

This improvement indicates that M2.5 is not just achieving correct answers, but reasoning towards results through more efficient paths.

```mermaid
graph LR
    subgraph "M2.1 Approach"
        M21Start["Task Start"]
        M21Round1["Search Round 1"]
        M21Round2["Search Round 2"]
        M21Round3["Search Round 3"]
        M21Round4["Search Round 4"]
        M21Round5["Search Round 5"]
        M21Result["Result"]
        
        M21Start --> M21Round1
        M21Round1 --> M21Round2
        M21Round2 --> M21Round3
        M21Round3 --> M21Round4
        M21Round4 --> M21Round5
        M21Round5 --> M21Result
    end
    
    subgraph "M2.5 Approach"
        M25Start["Task Start"]
        M25Round1["Search Round 1"]
        M25Round2["Search Round 2"]
        M25Round3["Search Round 3"]
        M25Round4["Search Round 4"]
        M25Result["Result"]
        
        M25Start --> M25Round1
        M25Round1 --> M25Round2
        M25Round2 --> M25Round3
        M25Round3 --> M25Round4
        M25Round4 --> M25Result
    end
    
    Comparison["~20% Reduction<br/>in Search Rounds"]
    M21Result -.-> Comparison
    M25Result -.-> Comparison
```

**Diagram: Search Round Efficiency Comparison (M2.1 vs M2.5)**

**Sources:** [README.md:109]()

### Token Efficiency

Beyond reducing search rounds, M2.5 achieves better token efficiency by:

1. **Optimal task decomposition**: Breaking down problems into efficient sub-tasks
2. **Concise reasoning**: Generating only necessary reasoning steps
3. **Precise tool selection**: Choosing the right tools on first attempt

This efficiency translates to:
- Lower operational costs
- Faster task completion
- Reduced context window pressure

**Sources:** [README.md:109]()

---

## Scaffolding Generalization

### Cross-Scaffold Performance Stability

One of M2.5's key improvements is enhanced generalization across unfamiliar scaffolding environments. The model demonstrates more stable performance when facing agent frameworks or tool configurations it hasn't explicitly seen during training.

```mermaid
graph TB
    subgraph "Training Scaffolds"
        TrainScaffold1["Scaffold A<br/>(Training)"]
        TrainScaffold2["Scaffold B<br/>(Training)"]
        TrainScaffold3["Scaffold C<br/>(Training)"]
    end
    
    subgraph "M2.5 Model"
        GeneralizedKnowledge["Generalized Tool<br/>Use Knowledge"]
        ScaffoldAgnostic["Scaffold-Agnostic<br/>Reasoning"]
        
        TrainScaffold1 --> GeneralizedKnowledge
        TrainScaffold2 --> GeneralizedKnowledge
        TrainScaffold3 --> GeneralizedKnowledge
        
        GeneralizedKnowledge --> ScaffoldAgnostic
    end
    
    subgraph "Evaluation Scaffolds"
        EvalScaffold1["WebExplorer<br/>(BrowseComp)"]
        EvalScaffold2["WebExplorer<br/>(Wide Search)"]
        EvalScaffold3["WebExplorer + Playwright<br/>(RISE)"]
        UnseenScaffold["Unfamiliar Scaffolds"]
        
        ScaffoldAgnostic --> EvalScaffold1
        ScaffoldAgnostic --> EvalScaffold2
        ScaffoldAgnostic --> EvalScaffold3
        ScaffoldAgnostic --> UnseenScaffold
    end
    
    subgraph "Performance"
        StablePerf["Stable Performance<br/>Across Scaffolds"]
        
        EvalScaffold1 --> StablePerf
        EvalScaffold2 --> StablePerf
        EvalScaffold3 --> StablePerf
        UnseenScaffold --> StablePerf
    end
```

**Diagram: Scaffolding Generalization Architecture**

This generalization capability is critical for real-world deployment, where:
- Users may implement custom tool frameworks
- Third-party integrations may use different patterns
- Agent architectures evolve over time

**Sources:** [README.md:105]()

### Implications for Deployment

The improved scaffolding generalization means M2.5 can:

1. **Adapt to custom environments**: Work with user-defined tool frameworks without retraining
2. **Handle API changes**: Remain functional when external tools update their interfaces
3. **Support diverse deployment patterns**: Function across SGLang, vLLM, Transformers, and custom harnesses

For deployment-specific tool calling configuration, see [Tool Calling](#7), [SGLang Deployment](#6.2), and [vLLM Deployment](#6.3).

**Sources:** [README.md:105]()

---

## Benchmark Evaluation Methodology

### BrowseComp Evaluation Method

**Framework**: WebExplorer agent framework (Liu et al., 2025)

**Context Management**: When token usage exceeds 30% of maximum context, all history is discarded

**Key Configuration**:
- Agent framework: WebExplorer
- Context threshold: 30% of max context
- History handling: Complete discard on threshold

**Sources:** [README.md:243]()

### Wide Search Evaluation Method

**Framework**: WebExplorer agent framework (Liu et al., 2025)

**Configuration**: Same as BrowseComp but optimized for multi-source retrieval patterns

**Sources:** [README.md:244]()

### RISE Evaluation Method

**Framework**: WebExplorer agent framework + Playwright browser tool suite

**Task Design**:
- Real questions from human experts
- Professional task scenarios
- Multi-step information retrieval requirements
- Complex web interaction patterns

**Tool Suite**: Playwright-based browser tools for navigation, form interaction, and data extraction

**Sources:** [README.md:245]()

---

## Comparative Performance Analysis

### M2.5 vs M2.1 Search Performance

| Metric | M2.1 | M2.5 | Improvement |
|--------|------|------|-------------|
| **BrowseComp** | Baseline | 76.3% | Industry-leading |
| **Search Rounds** | Baseline | Reduced | ~20% fewer |
| **Token Efficiency** | Baseline | Improved | ~20% better |
| **Scaffolding Stability** | Lower | Higher | More stable |

### Key Performance Drivers

The improvements in search and tool use stem from:

1. **Training on 200k+ environments**: Extensive RL training across diverse real-world scenarios
2. **Process reward mechanism**: Quality monitoring during long-context agent rollouts
3. **Task completion time optimization**: Balancing intelligence with response speed
4. **Forge RL framework**: Agent-native architecture supporting generalization across scaffolds

For more details on training architecture, see [Training Architecture](#8) and [Forge RL Framework](#8.1).

**Sources:** [README.md:109](), [README.md:145-161]()

---

## Integration with Tool Calling System

### Tool Calling in Search Tasks

Search and browsing tasks rely heavily on M2.5's tool calling capabilities. The model uses the `minimax:tool_call` parser to invoke browser tools, search APIs, and web interaction functions.

**Tool Call Flow in Search Tasks**:

```mermaid
graph TB
    subgraph "Search Task Initiation"
        UserQuery["User Search Query"]
        TaskAnalysis["M2.5 Task<br/>Analysis"]
        
        UserQuery --> TaskAnalysis
    end
    
    subgraph "Tool Selection"
        ToolDef["Available Tools<br/>(JSON Schema)"]
        InternalFormat["Internal XML Format<br/>Conversion"]
        
        TaskAnalysis --> ToolDef
        ToolDef --> InternalFormat
    end
    
    subgraph "Tool Invocation"
        ModelGen["M2.5 Generates<br/>minimax:tool_call tags"]
        Parser["Parser<br/>(automatic or manual)"]
        
        InternalFormat --> ModelGen
        ModelGen --> Parser
    end
    
    subgraph "Tool Execution"
        SearchAPI["search API"]
        BrowseAPI["browse API"]
        ExtractAPI["extract API"]
        
        Parser --> SearchAPI
        Parser --> BrowseAPI
        Parser --> ExtractAPI
    end
    
    subgraph "Result Processing"
        ToolResult["Tool Results<br/>(role: tool)"]
        ModelContinue["M2.5 Processes<br/>Results"]
        NextStep{"More steps<br/>needed?"}
        
        SearchAPI --> ToolResult
        BrowseAPI --> ToolResult
        ExtractAPI --> ToolResult
        
        ToolResult --> ModelContinue
        ModelContinue --> NextStep
        NextStep -->|Yes| TaskAnalysis
        NextStep -->|No| FinalAnswer["Final Answer"]
    end
```

**Diagram: Tool Calling Flow in Search Tasks**

**Sources:** [README.md:95]()

### Parser Support Across Deployment Options

Search and tool use benchmarks can be reproduced across different deployment configurations:

| Deployment Option | Parser Support | Configuration Required |
|-------------------|----------------|------------------------|
| **SGLang** | Automatic | Built-in `minimax-m2` parser |
| **vLLM** | Automatic | Built-in `minimax-m2` parser |
| **Cloud API** | Automatic | OpenAI SDK compatible |
| **Transformers** | Manual | Use `parse_tool_calls()` function |

For detailed tool calling implementation, see [Tool Calling](#7) and respective deployment guides.

**Sources:** [README.md:192-208]()

---

## Summary

MiniMax-M2.5 demonstrates state-of-the-art performance in search and tool use tasks:

- **BrowseComp**: 76.3% with context management
- **Wide Search**: Industry-leading performance
- **RISE**: Excels at expert-level real-world professional search tasks
- **Efficiency**: ~20% fewer search rounds, ~20% better token efficiency vs M2.1
- **Generalization**: More stable performance across unfamiliar scaffolding environments

These improvements stem from extensive RL training, the Forge agent-native framework, and process reward mechanisms that optimize for both accuracy and efficiency. The model's enhanced decision-making enables it to reason towards results through more efficient paths, reducing both time and cost for real-world agentic applications.

**Sources:** [README.md:95-109](), [README.md:243-245]()

---

# Page: Agent and Office Work Benchmarks

# Agent and Office Work Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the benchmarking frameworks used to evaluate MiniMax-M2.5's performance in office work and agent task scenarios. The primary focus is on the **GDPval-MM** (GDP validation for MiniMax) framework, which assesses both deliverable quality and trajectory professionalism through pairwise comparisons while monitoring token costs. Additionally, this page covers specialized office benchmarks including **MEWC** (Microsoft Excel World Championship) and **Finance Modeling** evaluations.

For information about the MiniMax Agent Platform's Office Skills and Expert creation capabilities, see [MiniMax Agent Platform](#4). For coding and search benchmark results, see [Coding Benchmarks](#9.1) and [Search and Tool Use Benchmarks](#9.2). For token efficiency and cost analysis details, see [Efficiency and Cost Analysis](#9.4).

---

## GDPval-MM Framework Overview

The **GDPval-MM** framework is an internal benchmark system designed to evaluate agent performance in real-world office work scenarios. Unlike traditional benchmarks that focus solely on task completion, GDPval-MM evaluates three critical dimensions:

1. **Deliverable Quality**: The quality of the final output produced by the agent
2. **Trajectory Professionalism**: The professionalism and efficiency of the agent's workflow
3. **Token Cost**: Total token consumption throughout the task completion process

The framework is based on the open-source GDPval test set but extends it with a custom agentic evaluation framework that employs LLM-as-a-judge methodology for pairwise comparisons.

### GDPval-MM Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        TestSet["GDPval Test Set<br/>(open-source base)"]
        TaskDef["Task Definitions<br/>(requirements, context)"]
        ExpertInput["Expert-Designed<br/>Requirements"]
    end
    
    subgraph "Agent Execution Layer"
        AgentA["Model A<br/>Agent Execution"]
        AgentB["Model B<br/>Agent Execution"]
        TrajectoryA["Trajectory A<br/>(tool calls, reasoning)"]
        TrajectoryB["Trajectory B<br/>(tool calls, reasoning)"]
        DeliverableA["Deliverable A<br/>(Word/PPT/Excel output)"]
        DeliverableB["Deliverable B<br/>(Word/PPT/Excel output)"]
    end
    
    subgraph "Evaluation Framework"
        LLMJudge["LLM-as-a-Judge<br/>Pairwise Comparison"]
        QualityEval["Deliverable Quality<br/>Assessment"]
        TrajectoryEval["Trajectory<br/>Professionalism"]
        CostCalc["Token Cost<br/>Calculation"]
    end
    
    subgraph "Output Metrics"
        WinRate["Win/Tie/Loss<br/>Statistics"]
        AvgCost["Average Token Cost<br/>per Task"]
        Productivity["Productivity<br/>Estimates"]
    end
    
    TestSet --> TaskDef
    ExpertInput --> TaskDef
    
    TaskDef --> AgentA
    TaskDef --> AgentB
    
    AgentA --> TrajectoryA
    AgentA --> DeliverableA
    AgentB --> TrajectoryB
    AgentB --> DeliverableB
    
    DeliverableA --> QualityEval
    DeliverableB --> QualityEval
    TrajectoryA --> TrajectoryEval
    TrajectoryB --> TrajectoryEval
    
    QualityEval --> LLMJudge
    TrajectoryEval --> LLMJudge
    
    TrajectoryA --> CostCalc
    TrajectoryB --> CostCalc
    
    LLMJudge --> WinRate
    CostCalc --> AvgCost
    WinRate --> Productivity
    AvgCost --> Productivity
```

**Sources:** [README.md:111-121](), [README.md:246-247]()

---

## Evaluation Methodology

### Pairwise Comparison Process

The GDPval-MM framework uses a pairwise comparison methodology where complete agent trajectories are compared head-to-head. This approach provides more nuanced evaluation than simple pass/fail metrics.

```mermaid
flowchart LR
    subgraph "Task Execution"
        Task["Office Task<br/>(Word/PPT/Excel)"]
        ModelA["Model A<br/>Complete Trajectory"]
        ModelB["Model B<br/>Complete Trajectory"]
    end
    
    subgraph "Trajectory Components"
        ToolCalls["Tool Calls<br/>Sequence"]
        Reasoning["Reasoning<br/>Steps"]
        Deliverable["Final<br/>Deliverable"]
    end
    
    subgraph "Judge Evaluation"
        Judge["LLM Judge<br/>Analysis"]
        QualityCriteria["Quality Criteria<br/>(format, content, accuracy)"]
        ProfCriteria["Professionalism Criteria<br/>(efficiency, logic)"]
        Decision["Win/Tie/Loss<br/>Decision"]
    end
    
    Task --> ModelA
    Task --> ModelB
    
    ModelA --> ToolCalls
    ModelA --> Reasoning
    ModelA --> Deliverable
    
    ModelB --> ToolCalls
    ModelB --> Reasoning
    ModelB --> Deliverable
    
    ToolCalls --> Judge
    Reasoning --> Judge
    Deliverable --> Judge
    
    QualityCriteria --> Judge
    ProfCriteria --> Judge
    
    Judge --> Decision
```

**Sources:** [README.md:246-247]()

### Token Cost Calculation

Token costs are calculated based on official vendor API pricing without caching. This metric is crucial for evaluating real-world productivity gains, as it directly impacts the economic viability of deploying agents at scale.

| Metric | Description | Measurement Method |
|--------|-------------|-------------------|
| **Input Tokens** | Tokens consumed in prompts, context, and intermediate steps | Per-vendor pricing ($/M tokens) |
| **Output Tokens** | Tokens generated in responses and deliverables | Per-vendor pricing ($/M tokens) |
| **Total Cost** | Combined input + output cost per task | Averaged across all test tasks |
| **Productivity Ratio** | Cost efficiency relative to task value | (Task completion rate) / (Total cost) |

**Sources:** [README.md:246-247]()

---

## Benchmark Components

### Office Work Domains

The GDPval-MM benchmark evaluates performance across three primary office application domains:

```mermaid
graph TB
    subgraph "Office Domains"
        Word["Word Skills<br/>(formatting, templates)"]
        PPT["PowerPoint Skills<br/>(design, editing)"]
        Excel["Excel Skills<br/>(calculations, analysis)"]
    end
    
    subgraph "Industry Expertise"
        Finance["Finance<br/>(modeling, analysis)"]
        Law["Law<br/>(document processing)"]
        SocialSci["Social Sciences<br/>(research, reports)"]
    end
    
    subgraph "Task Types"
        Research["Research Reports<br/>(framework + Word)"]
        FinModel["Financial Models<br/>(standards + Excel)"]
        Presentations["Presentations<br/>(data + design)"]
    end
    
    Word --> Research
    Excel --> FinModel
    PPT --> Presentations
    
    Finance --> FinModel
    Law --> Research
    SocialSci --> Research
    
    Research --> GDPvalMM["GDPval-MM<br/>Evaluation"]
    FinModel --> GDPvalMM
    Presentations --> GDPvalMM
```

**Sources:** [README.md:111-121](), [README.md:169-174]()

### Expert Collaboration

The benchmark was developed in collaboration with senior professionals who contributed domain expertise:

- **Design Requirements**: Industry experts defined realistic task requirements
- **Feedback Loops**: Iterative feedback on agent outputs improved quality standards
- **Standard Definition**: Professionals established evaluation criteria and rubrics
- **Data Construction**: Direct participation in creating training and evaluation data
- **Tacit Knowledge Transfer**: Industry-specific knowledge incorporated into model training

This collaborative approach ensures that the benchmark reflects actual workplace expectations rather than artificial test scenarios.

**Sources:** [README.md:111-121]()

---

## Additional Office Benchmarks

### MEWC (Microsoft Excel World Championship)

The **MEWC** benchmark comprises 179 problems from the main and regional divisions of Excel esports competitions spanning 2021-2026. This benchmark tests the model's ability to:

- Understand competition-grade Excel spreadsheets
- Use Excel tools to solve complex problems
- Compare output and answer cell values with precision

```mermaid
graph LR
    subgraph "MEWC Benchmark"
        ProblemSet["179 Problems<br/>(2021-2026)"]
        MainDiv["Main Division<br/>Problems"]
        RegionalDiv["Regional Division<br/>Problems"]
    end
    
    subgraph "Evaluation Process"
        Spreadsheet["Competition<br/>Spreadsheet"]
        ExcelTools["Excel Tools<br/>(formulas, functions)"]
        Execution["Problem<br/>Execution"]
        CellComparison["Cell-by-Cell<br/>Comparison"]
    end
    
    subgraph "Scoring"
        OutputCells["Output<br/>Cell Values"]
        AnswerCells["Answer<br/>Cell Values"]
        Score["Match<br/>Score"]
    end
    
    MainDiv --> ProblemSet
    RegionalDiv --> ProblemSet
    
    ProblemSet --> Spreadsheet
    Spreadsheet --> ExcelTools
    ExcelTools --> Execution
    
    Execution --> OutputCells
    AnswerCells --> CellComparison
    OutputCells --> CellComparison
    
    CellComparison --> Score
```

**Sources:** [README.md:247-248]()

### Finance Modeling Benchmark

The **Finance Modeling** benchmark focuses on end-to-end research and analysis tasks performed via Excel tools. Key characteristics:

| Aspect | Details |
|--------|---------|
| **Problem Source** | Industry experts (finance professionals) |
| **Task Type** | End-to-end financial modeling and analysis |
| **Tool Integration** | Excel-based computational tasks |
| **Scoring Method** | Expert-designed rubrics |
| **Evaluation Runs** | Averaged over 3 runs |

This benchmark evaluates:
- Financial model construction following industry standards
- Risk control logic implementation
- Calculation standard adherence
- Complex formula validation
- Model output correctness

**Sources:** [README.md:248-249](), [README.md:173-174]()

---

## Results and Performance

### GDPval-MM Performance

MiniMax-M2.5 achieved an **average win rate of 59.0%** when compared against other mainstream models in the GDPval-MM framework. This metric represents the percentage of pairwise comparisons where M2.5 was judged superior in either deliverable quality or trajectory professionalism.

```mermaid
graph TB
    subgraph "M2.5 Performance Metrics"
        WinRate["59.0% Win Rate<br/>(vs mainstream models)"]
        Quality["Deliverable Quality<br/>(formatting, content)"]
        Trajectory["Trajectory<br/>Professionalism"]
        Cost["Token Cost<br/>Efficiency"]
    end
    
    subgraph "Comparison Baseline"
        OtherModels["Mainstream Models<br/>(Claude, GPT, Gemini)"]
    end
    
    subgraph "Contributing Factors"
        Training["Expert Collaboration<br/>in Training"]
        OfficeSkills["Office Skills<br/>Integration"]
        DomainKnowledge["Industry Tacit<br/>Knowledge"]
    end
    
    Training --> Quality
    OfficeSkills --> Trajectory
    DomainKnowledge --> Quality
    
    Quality --> WinRate
    Trajectory --> WinRate
    Cost --> WinRate
    
    WinRate -->|pairwise comparison| OtherModels
```

**Sources:** [README.md:111-121]()

### Benchmark Comparison Table

| Benchmark | Focus Area | Result | Evaluation Method |
|-----------|-----------|--------|-------------------|
| **GDPval-MM** | Overall office work quality | 59.0% win rate | Pairwise LLM-as-a-judge comparisons |
| **MEWC** | Excel competition problems | (Internal results) | Cell-by-cell value matching |
| **Finance Modeling** | Financial analysis tasks | (Internal results) | Expert-designed rubrics, 3-run average |

**Sources:** [README.md:111-121](), [README.md:247-249]()

---

## Real-World Integration

### MiniMax Agent Deployment

M2.5's office work capabilities have been fully deployed in the MiniMax Agent platform. The integration demonstrates measurable real-world impact:

```mermaid
graph TB
    subgraph "MAX Mode Integration"
        FileDetection["Automatic File Type<br/>Detection"]
        WordLoad[".docx → Word Skills"]
        PPTLoad[".pptx → PPT Skills"]
        ExcelLoad[".xlsx → Excel Skills"]
    end
    
    subgraph "Expert Creation"
        SkillBase["Office Skills<br/>Base Layer"]
        DomainExpertise["Domain Expertise<br/>(finance, law, research)"]
        CustomExperts["10,000+ Custom<br/>Experts"]
    end
    
    subgraph "Task Examples"
        ResearchReport["Research Report<br/>(framework + Word)"]
        FinancialModel["Financial Model<br/>(standards + Excel)"]
        Presentation["Presentation<br/>(data + design)"]
    end
    
    FileDetection --> WordLoad
    FileDetection --> PPTLoad
    FileDetection --> ExcelLoad
    
    WordLoad --> SkillBase
    PPTLoad --> SkillBase
    ExcelLoad --> SkillBase
    
    SkillBase --> DomainExpertise
    DomainExpertise --> CustomExperts
    
    CustomExperts --> ResearchReport
    CustomExperts --> FinancialModel
    CustomExperts --> Presentation
```

**Sources:** [README.md:165-176]()

### Internal Company Usage

MiniMax reports that **30% of overall company tasks** are autonomously completed by M2.5, spanning:

| Function | Usage Pattern | Details |
|----------|---------------|---------|
| **R&D** | Code generation | 80% of newly committed code |
| **Product** | Documentation, specifications | Autonomous task completion |
| **Sales** | Reports, proposals | Office Skills integration |
| **HR** | Document processing | Template-based workflows |
| **Finance** | Financial modeling | Excel Skills with domain standards |

The penetration rate continues to rise as the model's capabilities improve and more domain-specific Experts are created.

**Sources:** [README.md:177-178]()

---

## Evaluation Framework Details

### Expert-Designed Standards

The benchmark incorporates industry-specific evaluation criteria:

1. **Research Reports**: Framework adherence, data organization, analytical logic, proper formatting
2. **Financial Models**: Risk control logic, calculation standards, model validation, compliance
3. **Presentations**: Design quality, data visualization, narrative flow, professional polish

These standards were defined by senior professionals in their respective fields, ensuring that the evaluation reflects actual workplace requirements.

**Sources:** [README.md:111-121](), [README.md:169-174]()

### LLM-as-a-Judge Implementation

The pairwise comparison process uses an LLM judge to evaluate complete trajectories:

```mermaid
flowchart TB
    subgraph "Input to Judge"
        TaskReq["Task Requirements"]
        TrajA["Trajectory A<br/>(full sequence)"]
        TrajB["Trajectory B<br/>(full sequence)"]
        EvalCriteria["Evaluation Criteria<br/>(expert-defined)"]
    end
    
    subgraph "Judge Analysis"
        DeliverableComp["Compare<br/>Deliverables"]
        TrajectoryComp["Compare<br/>Trajectories"]
        EfficiencyComp["Compare<br/>Efficiency"]
    end
    
    subgraph "Decision Output"
        Winner["Winner Selection<br/>(A/B/Tie)"]
        Justification["Detailed<br/>Justification"]
        Metrics["Quality<br/>Metrics"]
    end
    
    TaskReq --> DeliverableComp
    TrajA --> DeliverableComp
    TrajB --> DeliverableComp
    
    TrajA --> TrajectoryComp
    TrajB --> TrajectoryComp
    
    TrajA --> EfficiencyComp
    TrajB --> EfficiencyComp
    
    EvalCriteria --> DeliverableComp
    EvalCriteria --> TrajectoryComp
    EvalCriteria --> EfficiencyComp
    
    DeliverableComp --> Winner
    TrajectoryComp --> Winner
    EfficiencyComp --> Winner
    
    Winner --> Justification
    Winner --> Metrics
```

**Sources:** [README.md:246-247]()

---

## Summary

The GDPval-MM framework and associated office benchmarks provide comprehensive evaluation of agent performance in real-world workspace scenarios. By combining deliverable quality assessment, trajectory professionalism evaluation, and token cost monitoring, these benchmarks measure not just task completion but practical economic value. MiniMax-M2.5's 59.0% win rate demonstrates significant capability in producing professional-grade office outputs while maintaining competitive token efficiency. The integration of expert knowledge throughout the training and evaluation process ensures that the model's capabilities align with actual workplace requirements across finance, law, social sciences, and other professional domains.

**Sources:** [README.md:111-121](), [README.md:165-178](), [README.md:246-249]()

---

# Page: Efficiency and Cost Analysis

# Efficiency and Cost Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the efficiency characteristics and cost structure of MiniMax-M2.5 and M2.5-Lightning models. It covers token consumption metrics, inference throughput rates, runtime performance, and detailed pricing information for both cloud API and continuous operation scenarios.

For benchmark performance metrics on specific tasks, see [Coding Benchmarks](#9.1), [Search and Tool Use Benchmarks](#9.2), and [Agent and Office Work Benchmarks](#9.3). For API platform pricing and access patterns, see [API Platform](#5). For local deployment performance tuning, see [Hardware Requirements and Configuration](#6.5).

---

## Token Efficiency Improvements

M2.5 demonstrates significant improvements in token efficiency compared to previous generations, consuming fewer tokens while achieving better task completion rates.

### SWE-Bench Verified Token Consumption

When executing tasks on the SWE-Bench Verified benchmark, M2.5 shows measurable token efficiency gains:

| Metric | M2.5 | M2.1 | Improvement |
|--------|------|------|-------------|
| Average tokens per task | 3.52M | 3.72M | 5.4% reduction |
| Average runtime | 22.8 min | 31.3 min | 37% faster |
| Equivalent runtime | Claude Opus 4.6: 22.9 min | - | At parity |

The token efficiency improvement stems from three factors:
1. **Optimal task decomposition** - RL training incentivizes efficient problem-solving paths
2. **Parallel tool calling** - Capability to execute multiple tool calls simultaneously
3. **Efficient reasoning** - Model trained to reason towards results via shorter paths

**Token Efficiency Flow**

```mermaid
graph TB
    Task["Task Input"]
    
    subgraph "M2.5 Processing"
        Decomp["Task Decomposition<br/>Optimal planning"]
        Reason["Efficient Reasoning<br/>Shorter paths"]
        Parallel["Parallel Tool Calling<br/>Simultaneous execution"]
    end
    
    subgraph "Token Consumption"
        Avg["3.52M tokens average<br/>SWE-Bench Verified"]
        Reduced["5.4% reduction vs M2.1<br/>3.72M → 3.52M"]
    end
    
    subgraph "Time Savings"
        Runtime["22.8 min average<br/>37% faster than M2.1"]
        Parity["On par with Opus 4.6<br/>22.9 min"]
    end
    
    Task --> Decomp
    Decomp --> Reason
    Reason --> Parallel
    
    Parallel --> Avg
    Avg --> Reduced
    
    Reduced --> Runtime
    Runtime --> Parity
```

**Sources:** [README.md:123-128]()

### Search Task Efficiency

Across multiple agentic tasks including BrowseComp, Wide Search, and RISE benchmarks, M2.5 demonstrates improved decision-making efficiency:

- **20% fewer search rounds** compared to M2.1
- Better results achieved with more precise search strategies
- Improved token efficiency through reduced trial-and-error

This indicates the model is not only achieving correct results but reasoning towards them via more efficient paths.

**Sources:** [README.md:109-110]()

---

## Inference Throughput Rates

M2.5 is available in two variants with different throughput characteristics, both offering identical capabilities:

### Model Variants

| Model | Throughput | Use Case |
|-------|------------|----------|
| **M2.5-Lightning** | 100 tokens/second | High-speed applications, real-time interactions |
| **M2.5** | 50 tokens/second | Cost-sensitive applications, batch processing |

The 100 TPS throughput of M2.5-Lightning is **nearly 2x faster** than other frontier models in the market.

**Throughput Architecture**

```mermaid
graph LR
    subgraph "M2.5-Lightning"
        Lightning["100 TPS native serving<br/>2x frontier model speed"]
    end
    
    subgraph "M2.5"
        Standard["50 TPS native serving<br/>50% cost of Lightning"]
    end
    
    subgraph "Deployment Engines"
        SGLang["SGLang<br/>High performance"]
        vLLM["vLLM<br/>High throughput"]
        Transformers["Transformers<br/>Direct inference"]
    end
    
    subgraph "Performance Factors"
        TaskDecomp["Task Decomposition<br/>Optimal planning"]
        TokenEff["Token Efficiency<br/>5.4% improvement"]
        InferSpeed["Inference Speed<br/>100 TPS / 50 TPS"]
    end
    
    Lightning --> SGLang
    Lightning --> vLLM
    Lightning --> Transformers
    
    Standard --> SGLang
    Standard --> vLLM
    Standard --> Transformers
    
    TaskDecomp --> Lightning
    TokenEff --> Lightning
    InferSpeed --> Lightning
    
    TaskDecomp --> Standard
    TokenEff --> Standard
    InferSpeed --> Standard
```

**Sources:** [README.md:125-126](), [README.md:131-132]()

### Performance Impact Factors

Task completion time depends on three components:

1. **Task decomposition effectiveness** - How efficiently the model breaks down complex tasks
2. **Token efficiency** - Number of tokens required to complete the task
3. **Inference speed** - Raw throughput in tokens per second

M2.5's RL training setup explicitly incentivizes efficient reasoning and optimal task breakdown, resulting in faster real-world task completion beyond just raw inference speed.

**Sources:** [README.md:125-126]()

---

## Cost Model

### Cloud API Pricing

The pricing structure for cloud API access through the MiniMax API Platform:

**M2.5-Lightning Pricing:**
- Input tokens: **$0.30 per million tokens**
- Output tokens: **$2.40 per million tokens**
- Throughput: 100 tokens/second
- Caching: Supported

**M2.5 Pricing:**
- Input tokens: **$0.15 per million tokens** (50% of Lightning)
- Output tokens: **$1.20 per million tokens** (50% of Lightning)
- Throughput: 50 tokens/second
- Caching: Supported

**Pricing Comparison Matrix**

```mermaid
graph TB
    subgraph "M2.5-Lightning"
        L_Input["Input: $0.30/M tokens"]
        L_Output["Output: $2.40/M tokens"]
        L_TPS["100 TPS"]
    end
    
    subgraph "M2.5"
        S_Input["Input: $0.15/M tokens"]
        S_Output["Output: $1.20/M tokens"]
        S_TPS["50 TPS"]
    end
    
    subgraph "Frontier Model Comparison"
        Opus["Claude Opus 4.6<br/>10x M2.5 output cost"]
        Gemini["Gemini 3 Pro<br/>10-20x M2.5 cost"]
        GPT["GPT-5<br/>10-20x M2.5 cost"]
    end
    
    subgraph "Features"
        Cache["Caching supported<br/>Both variants"]
        API["API Platform access<br/>platform.minimax.io"]
    end
    
    L_Input --> Cache
    L_Output --> Cache
    S_Input --> Cache
    S_Output --> Cache
    
    Cache --> API
    
    L_Output -.->|"1/10 cost"| Opus
    S_Output -.->|"1/10-1/20 cost"| Opus
```

**Sources:** [README.md:131-132]()

### Cost Per Task Analysis

Using SWE-Bench Verified as a representative complex task:

| Model | Avg Tokens | Cost per Task | Runtime |
|-------|------------|---------------|---------|
| M2.5 | 3.52M | ~$4.22* | 22.8 min |
| Claude Opus 4.6 | - | ~$42.20* | 22.9 min |

*Approximate calculation based on output token pricing

M2.5 achieves **10% the cost** of Claude Opus 4.6 while maintaining equivalent runtime performance.

**Sources:** [README.md:127-128]()

---

## Continuous Operation Costs

For long-running agentic applications, the cost of continuous operation is a critical factor.

### Hourly Operation Costs

Based on sustained output token generation:

**M2.5-Lightning (100 TPS):**
- 100 tokens/second × 3,600 seconds = 360,000 tokens/hour
- Cost: $2.40/M × 0.36M = **$0.86 per hour**
- Rounded marketing figure: **$1.00 per hour**

**M2.5 (50 TPS):**
- 50 tokens/second × 3,600 seconds = 180,000 tokens/hour
- Cost: $1.20/M × 0.18M = **$0.22 per hour**
- Rounded marketing figure: **$0.30 per hour**

### Annual Operation Costs

For continuous 24/7 operation:

**Single M2.5 Instance (50 TPS):**
- $0.30/hour × 24 hours × 365 days = **$2,628 per year**

**Four M2.5 Instances:**
- 4 × $2,628 = **$10,512 per year**
- Marketing figure: **$10,000 per year**

This enables running four continuous agentic workflows simultaneously for the cost of a single developer's salary in many markets.

**Continuous Operation Cost Model**

```mermaid
graph TB
    subgraph "M2.5-Lightning: 100 TPS"
        L_Hourly["$1.00 per hour<br/>360K tokens"]
        L_Daily["$24 per day"]
        L_Yearly["$8,760 per year"]
    end
    
    subgraph "M2.5: 50 TPS"
        S_Hourly["$0.30 per hour<br/>180K tokens"]
        S_Daily["$7.20 per day"]
        S_Yearly["$2,628 per year"]
    end
    
    subgraph "Multi-Instance Economics"
        Four["4× M2.5 instances<br/>$10,000/year total"]
        UseCase["Enables continuous<br/>multi-agent workflows"]
    end
    
    subgraph "Cost Implications"
        Cheap["Intelligence too<br/>cheap to meter"]
        Scale["Economic agent<br/>scalability"]
    end
    
    L_Hourly --> L_Daily --> L_Yearly
    S_Hourly --> S_Daily --> S_Yearly
    
    S_Yearly --> Four
    Four --> UseCase
    
    UseCase --> Cheap
    UseCase --> Scale
```

**Sources:** [README.md:129-134]()

---

## Cost Comparison with Frontier Models

### Output Token Pricing Comparison

Based on output token costs (the primary driver of agentic task costs):

| Model | Output Cost | Ratio to M2.5 |
|-------|-------------|---------------|
| M2.5 | $1.20/M tokens | 1x (baseline) |
| M2.5-Lightning | $2.40/M tokens | 2x |
| Claude Opus 4.6 | ~$12-24/M tokens* | 10-20x |
| Gemini 3 Pro | ~$12-24/M tokens* | 10-20x |
| GPT-5 | ~$12-24/M tokens* | 10-20x |

*Approximate based on public pricing data

M2.5 provides **1/10 to 1/20** the cost of frontier models on an output token basis.

### Performance-Cost Trade-off

**M2.5 vs Claude Opus 4.6 on SWE-Bench Verified:**

```mermaid
graph LR
    subgraph "Performance Metrics"
        M25_Perf["M2.5<br/>80.2% accuracy"]
        Opus_Perf["Opus 4.6<br/>Similar accuracy"]
    end
    
    subgraph "Speed Metrics"
        M25_Speed["M2.5<br/>22.8 min average"]
        Opus_Speed["Opus 4.6<br/>22.9 min average"]
    end
    
    subgraph "Cost Metrics"
        M25_Cost["M2.5<br/>$4.22 per task"]
        Opus_Cost["Opus 4.6<br/>$42.20 per task"]
    end
    
    subgraph "Value Proposition"
        Parity["Equal performance<br/>Equal speed"]
        Savings["90% cost reduction"]
    end
    
    M25_Perf --> Parity
    Opus_Perf --> Parity
    M25_Speed --> Parity
    Opus_Speed --> Parity
    
    M25_Cost --> Savings
    Opus_Cost --> Savings
```

**Sources:** [README.md:127-128](), [README.md:131-132]()

---

## Choosing Between M2.5 and M2.5-Lightning

### Decision Matrix

| Factor | Choose M2.5 | Choose M2.5-Lightning |
|--------|-------------|----------------------|
| **Budget constraints** | Primary concern | Secondary concern |
| **Response latency** | Acceptable at 50 TPS | Critical requirement |
| **Batch processing** | Large batches offline | Real-time processing |
| **User interaction** | Asynchronous workflows | Real-time chat/UI |
| **Cost per task** | Minimize cost | Minimize time |
| **Concurrent users** | Single-threaded tasks | Multi-user systems |

### Cost-Speed Trade-off

**Selection Decision Tree**

```mermaid
graph TB
    Start["Choose Model Variant"]
    
    Latency{"Is sub-second<br/>response critical?"}
    Budget{"Is budget<br/>the primary<br/>constraint?"}
    Volume{"High request<br/>volume?"}
    
    Lightning["M2.5-Lightning<br/>100 TPS<br/>$2.40/M output"]
    Standard["M2.5<br/>50 TPS<br/>$1.20/M output"]
    
    LightningUse["Use Cases:<br/>- Real-time chat<br/>- Interactive UI<br/>- Multi-user systems<br/>- Low-latency APIs"]
    
    StandardUse["Use Cases:<br/>- Batch processing<br/>- Async workflows<br/>- Cost-sensitive apps<br/>- Background tasks"]
    
    Start --> Latency
    
    Latency -->|"Yes"| Lightning
    Latency -->|"No"| Budget
    
    Budget -->|"Yes"| Standard
    Budget -->|"No"| Volume
    
    Volume -->|"High"| Lightning
    Volume -->|"Low"| Standard
    
    Lightning --> LightningUse
    Standard --> StandardUse
```

**Sources:** [README.md:131-134]()

---

## Economic Impact

### Intelligence Cost Reduction

M2.5 achieves the goal of "intelligence too cheap to meter" through:

1. **10-20x cost reduction** vs frontier models
2. **$10,000/year** for four continuous agents
3. **Token efficiency** reducing actual usage by 5.4%

This enables new categories of applications previously economically infeasible:

- **Continuous monitoring agents** - Running 24/7 without cost concerns
- **Multi-agent systems** - Deploying multiple specialized agents
- **Exploratory workflows** - Allowing agents to explore solution spaces without token anxiety
- **Production-scale automation** - Automating entire departments with agent workforces

### Real-World Deployment Economics

MiniMax's internal usage demonstrates practical impact:

- **30% of overall tasks** autonomously completed by M2.5
- **80% of newly committed code** generated by M2.5
- Spans R&D, product, sales, HR, and finance functions

This represents a practical demonstration that agentic AI is economically viable at M2.5's cost point.

**Sources:** [README.md:177-178](), [README.md:63](), [README.md:133-134]()

---

## Summary of Key Metrics

| Metric | M2.5 | M2.5-Lightning | Comparison |
|--------|------|----------------|------------|
| **Throughput** | 50 TPS | 100 TPS | 2x difference |
| **Input cost** | $0.15/M | $0.30/M | 2x difference |
| **Output cost** | $1.20/M | $2.40/M | 2x difference |
| **Hourly continuous** | $0.30 | $1.00 | 3.3x difference |
| **Token efficiency** | 3.52M (SWE-Bench) | Same capability | 5.4% better than M2.1 |
| **Runtime speed** | 22.8 min (SWE-Bench) | Same capability | 37% faster than M2.1 |
| **vs Opus 4.6** | 10% cost, equal speed | 20% cost, equal speed | At performance parity |

Both variants offer **identical capabilities** - the only difference is throughput and proportional pricing.

**Sources:** [README.md:123-134]()

---

# Page: License and Terms

# License and Terms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms for the MiniMax-M2.5 model and associated software. The repository uses a **modified MIT License** that includes a specific commercial use requirement. This page explains the standard MIT permissions, the commercial branding modification, and how these terms apply to different deployment scenarios.

For information about deployment options and usage patterns, see [Getting Started](#2). For support channels and contact information, see [Support and Contact](#11).

---

## License Overview

The MiniMax-M2.5 repository is licensed under the MIT License with a single modification related to commercial use. This hybrid approach provides:

- **Permissive baseline**: Standard MIT License freedoms for use, modification, and distribution
- **Commercial requirement**: Mandatory branding display when used in commercial products or services

**Primary License File**: [LICENSE:1-27]()

```mermaid
graph TB
    subgraph "License Structure"
        BaseLicense["MIT License (2025 MiniMax AI)"]
        StandardTerms["Standard MIT Permissions<br/>Lines 5-21"]
        Modification["Commercial Use Modification<br/>Lines 23-26"]
    end
    
    subgraph "Applies To"
        Software["Software: Deployment code<br/>guides, examples"]
        ModelWeights["Model Weights: M2.5, M2.5-Lightning<br/>via HuggingFace Hub"]
        Documentation["Documentation: Markdown guides<br/>deployment instructions"]
    end
    
    subgraph "License Requirements"
        CopyrightNotice["Copyright Notice<br/>Line 3, 12-13"]
        PermissionNotice["Permission Notice<br/>Lines 12-13"]
        BrandingReq["Branding Requirement<br/>Lines 24-26"]
    end
    
    BaseLicense --> StandardTerms
    BaseLicense --> Modification
    
    StandardTerms --> Software
    StandardTerms --> ModelWeights
    StandardTerms --> Documentation
    
    Modification --> Software
    Modification --> ModelWeights
    
    Software --> CopyrightNotice
    Software --> PermissionNotice
    
    ModelWeights --> BrandingReq
    Software --> BrandingReq
```

**License File Structure**

Sources: [LICENSE:1-27]()

---

## Standard MIT License Permissions

The base license grants standard MIT License freedoms, as defined in [LICENSE:5-21]().

### Granted Rights

The following rights are granted without restriction:

| Right | Description | License Reference |
|-------|-------------|-------------------|
| **Use** | Run and execute the software for any purpose | [LICENSE:7-8]() |
| **Copy** | Create copies of the software | [LICENSE:7]() |
| **Modify** | Make changes and create derivative works | [LICENSE:7]() |
| **Merge** | Combine with other software | [LICENSE:7]() |
| **Publish** | Make available to the public | [LICENSE:7]() |
| **Distribute** | Share copies with others | [LICENSE:7]() |
| **Sublicense** | Grant licenses to third parties | [LICENSE:7-8]() |
| **Sell** | Offer for commercial sale | [LICENSE:8]() |

### Standard Conditions

The license requires:

1. **Copyright Notice Inclusion**: [LICENSE:12-13]() requires that "the above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software."

2. **As-Is Warranty Disclaimer**: [LICENSE:15-21]() provides the software "AS IS" without warranties of any kind, including but not limited to:
   - MERCHANTABILITY
   - FITNESS FOR A PARTICULAR PURPOSE
   - NONINFRINGEMENT

3. **Liability Limitation**: [LICENSE:17-21]() limits liability for claims, damages, or other liability arising from the software.

Sources: [LICENSE:5-21]()

---

## Commercial Use Modification

The repository includes a **single modification** to the standard MIT License, detailed in [LICENSE:23-26](). This modification adds a branding requirement for commercial use.

### Branding Requirement

```mermaid
graph LR
    subgraph "Condition Evaluation"
        UsageCheck{"Software or<br/>derivative used for<br/>commercial product/service?"}
    end
    
    subgraph "Commercial Use Detected"
        CommercialYes["YES: Used in<br/>commercial product"]
        BrandingRequired["MUST display 'MiniMax M2.5'<br/>prominently on user interface"]
    end
    
    subgraph "Non-Commercial Use"
        CommercialNo["NO: Personal, research,<br/>or internal use"]
        NoBranding["No branding requirement"]
    end
    
    UsageCheck -->|"commercial"| CommercialYes
    UsageCheck -->|"non-commercial"| CommercialNo
    
    CommercialYes --> BrandingRequired
    CommercialNo --> NoBranding
```

**Commercial Use Branding Decision Flow**

### Exact Text of Modification

[LICENSE:23-26]() states:

> "Our only modification is that, if the Software (or any derivative works thereof) is used for any of your commercial products or services, you shall prominently display "MiniMax M2.5" on the user interface of such product or service."

### Key Terms

| Term | Definition | Implication |
|------|------------|-------------|
| **Software** | The code, scripts, and deployment tools in this repository | Covers all repository contents |
| **Derivative works thereof** | Modified versions or works derived from the software | Extends to customizations and integrations |
| **Commercial products or services** | Any offering where users pay or where revenue is generated | Includes SaaS, APIs, embedded applications |
| **Prominently display** | Visible and clear presentation to users | Cannot be hidden in settings or obscured |
| **User interface** | The interface where end users interact with your product | UI/UX, not just documentation or backend |

Sources: [LICENSE:23-26]()

---

## Application Across Deployment Scenarios

The commercial branding requirement applies differently depending on how MiniMax-M2.5 is deployed. This section maps license requirements to the deployment options documented in [Local Deployment](#6) and [API Platform](#5).

```mermaid
graph TB
    subgraph "Deployment Scenarios"
        CloudAPI["MiniMax API Platform<br/>platform.minimax.io"]
        AgentPlatform["MiniMax Agent Platform<br/>agent.minimax.io"]
        LocalDeploy["Local Deployment<br/>Self-hosted inference"]
    end
    
    subgraph "Usage Context"
        Internal["Internal Use<br/>Research, development"]
        NonCommercial["Non-Commercial<br/>Academic, personal projects"]
        Commercial["Commercial Use<br/>Revenue-generating products"]
    end
    
    subgraph "Branding Requirements"
        NoBrandingInternal["No branding required"]
        NoBrandingNonComm["No branding required"]
        BrandingReqComm["MUST display 'MiniMax M2.5'<br/>on product UI"]
    end
    
    LocalDeploy --> Internal
    LocalDeploy --> NonCommercial
    LocalDeploy --> Commercial
    
    Internal --> NoBrandingInternal
    NonCommercial --> NoBrandingNonComm
    Commercial --> BrandingReqComm
    
    CloudAPI -.->|"Already branded<br/>MiniMax handles compliance"| CloudAPI
    AgentPlatform -.->|"Already branded<br/>MiniMax handles compliance"| AgentPlatform
```

**Branding Requirements by Deployment Type**

### Scenario Breakdown

#### 1. MiniMax API Platform (platform.minimax.io)

**License Status**: Branding handled by MiniMax
- Users access M2.5 via API endpoints documented in [API Platform](#5)
- MiniMax manages branding compliance in its service interface
- Downstream applications using the API **must** display "MiniMax M2.5" branding if they are commercial products

**Example**: A company building a commercial chatbot that calls the MiniMax API must display "MiniMax M2.5" branding in the chatbot's user interface.

#### 2. MiniMax Agent Platform (agent.minimax.io)

**License Status**: Branding handled by MiniMax
- Users interact directly with the Agent platform described in [MiniMax Agent Platform](#4)
- Platform already displays "MiniMax M2.5" branding
- No additional compliance required from end users

#### 3. Local Deployment (Self-Hosted)

**License Status**: User responsible for branding compliance

Local deployments using the methods described in [Local Deployment](#6) have different requirements based on usage:

| Usage Type | Branding Required | Details |
|------------|-------------------|---------|
| **Internal corporate use** | No | Internal tools for employees only |
| **Research and academic** | No | Non-commercial research purposes |
| **Personal projects** | No | Non-revenue generating personal use |
| **Commercial products** | **Yes** | Must display "MiniMax M2.5" prominently |
| **Commercial services** | **Yes** | Must display "MiniMax M2.5" prominently |

**Deployment Methods Covered**:
- SGLang deployment (see [SGLang Deployment](#6.2))
- vLLM deployment (see [vLLM Deployment](#6.3))
- Transformers deployment (see [Transformers Deployment](#6.4))
- KTransformers deployment

Sources: [LICENSE:23-26]()

---

## Compliance Requirements

### For Commercial Use

If your product or service is commercial (revenue-generating, customer-facing, or provided as a paid service), you must:

1. **Display "MiniMax M2.5" branding** prominently on the user interface
2. **Ensure visibility** - users should see the branding without searching for it
3. **Maintain attribution** - do not obscure or minimize the display

### Acceptable Branding Placements

```mermaid
graph TB
    subgraph "UI Components"
        Header["Application Header<br/>'Powered by MiniMax M2.5'"]
        Footer["Application Footer<br/>'Built with MiniMax M2.5'"]
        AboutPage["About/Credits Page<br/>'Uses MiniMax M2.5 model'"]
        ChatInterface["Chat Interface<br/>'MiniMax M2.5' badge"]
        LoadingScreen["Loading Screen<br/>'Loading MiniMax M2.5...'"]
    end
    
    subgraph "Visibility Assessment"
        Prominent["Prominent Display<br/>✓ Compliant"]
        Hidden["Hidden in Settings<br/>✗ Non-compliant"]
    end
    
    Header --> Prominent
    Footer --> Prominent
    ChatInterface --> Prominent
    LoadingScreen --> Prominent
    
    AboutPage -.->|"May not be sufficient<br/>if rarely accessed"| Hidden
```

**Acceptable Branding Locations**

### Non-Compliant Examples

The following do **not** satisfy the branding requirement:
- Branding only in documentation or README files
- Branding only in backend logs or API responses
- Branding hidden behind multiple menu clicks
- Branding in fine print or obscured text
- Branding only in developer-facing interfaces (not end-user interfaces)

### Copyright Notice Requirements

All copies or substantial portions of the software must include:

1. **Copyright notice** from [LICENSE:3](): "Copyright 2025 MiniMax AI."
2. **License text** from [LICENSE:5-21](): The full MIT License permission grant
3. **Modification text** from [LICENSE:23-26](): The commercial branding requirement

Sources: [LICENSE:12-13](), [LICENSE:23-26]()

---

## License File in Code Context

The license applies to all components of the repository, as shown in the following diagram:

```mermaid
graph TB
    subgraph "Repository Structure"
        LicenseFile["LICENSE<br/>Root directory"]
        
        subgraph "Deployment Code"
            SGLangGuide["sglang_deploy_guide.md<br/>sglang_deploy_guide_cn.md"]
            vLLMGuide["vllm_deploy_guide.md<br/>vllm_deploy_guide_cn.md"]
            TransGuide["transformers_deploy_guide.md<br/>transformers_deploy_guide_cn.md"]
        end
        
        subgraph "Tool Calling"
            ToolGuideEN["tool_calling_guide.md"]
            ToolGuideCN["tool_calling_guide_cn.md"]
        end
        
        subgraph "Documentation"
            README["README.md"]
            Images["figures/ directory<br/>bench_*.png, rl_*.png"]
        end
        
        subgraph "External Assets"
            ModelWeights["Model Weights<br/>HuggingFace Hub"]
        end
    end
    
    LicenseFile -->|"governs"| SGLangGuide
    LicenseFile -->|"governs"| vLLMGuide
    LicenseFile -->|"governs"| TransGuide
    LicenseFile -->|"governs"| ToolGuideEN
    LicenseFile -->|"governs"| ToolGuideCN
    LicenseFile -->|"governs"| README
    LicenseFile -->|"governs"| Images
    LicenseFile -.->|"applies to derivatives"| ModelWeights
```

**License Coverage Across Repository Components**

### File References

The license applies to:

- **Deployment guides**: All markdown files in the repository root providing deployment instructions
- **Tool calling documentation**: Both English and Chinese versions of tool calling guides
- **README and documentation**: Primary documentation in [README.md]() and supporting materials
- **Visual assets**: Benchmark figures and training diagrams in the `figures/` directory
- **Model weights**: Weights distributed via HuggingFace Hub are subject to the same license

Sources: [LICENSE:1-27]()

---

## Frequently Asked Questions

### Q: Do I need to display branding for internal corporate use?

**A**: No. If the software is used only internally by your organization (e.g., an internal research tool, employee-facing chatbot, or development environment), the branding requirement does not apply. The modification in [LICENSE:23-26]() specifically states "your commercial products or services," which refers to customer-facing or revenue-generating offerings.

### Q: Does research use require branding?

**A**: No. Academic research, personal projects, and non-commercial use do not trigger the branding requirement. Only commercial products or services require the "MiniMax M2.5" display.

### Q: What counts as "prominent display"?

**A**: Prominent display means the branding is visible to users without requiring them to navigate through menus or settings. Acceptable locations include application headers, footers, chat interfaces, or loading screens. The branding should be clearly legible and not obscured.

### Q: Can I modify the software and still comply?

**A**: Yes. The MIT License grants full rights to modify the software [LICENSE:7](). However, if your modified version ("derivative work") is used for commercial products or services, it must still display "MiniMax M2.5" branding [LICENSE:24]().

### Q: Does using the MiniMax API require branding?

**A**: If you build a commercial product that calls the MiniMax API (see [API Platform](#5)), your product's user interface must display "MiniMax M2.5" branding. MiniMax handles branding on its own platform, but downstream commercial applications must comply.

### Q: What if I deploy locally using SGLang or vLLM?

**A**: Local deployments documented in [SGLang Deployment](#6.2) and [vLLM Deployment](#6.3) follow the same rules: non-commercial use requires no branding; commercial use requires "MiniMax M2.5" display on your product's user interface.

### Q: Where should I include the copyright notice?

**A**: The copyright notice from [LICENSE:3]() and full license text from [LICENSE:5-26]() should be included in:
- Source code distributions (typically as a LICENSE file)
- Documentation for your derivative work
- Any substantial portions of the software you redistribute

### Q: Can I charge for products built with MiniMax-M2.5?

**A**: Yes. The MIT License grants the right to sell [LICENSE:8](). The only requirement for commercial use is displaying "MiniMax M2.5" branding on your product's user interface [LICENSE:24-26]().

---

## License Compliance Summary

```mermaid
graph TB
    subgraph "Compliance Checklist"
        UseCase{"What is your<br/>use case?"}
    end
    
    subgraph "Non-Commercial Path"
        NonComm["Personal, research,<br/>or internal use"]
        NCReq1["✓ Include copyright notice<br/>in code/docs"]
        NCReq2["✓ Include full license text"]
        NCReq3["✓ No branding required"]
    end
    
    subgraph "Commercial Path"
        Comm["Commercial product<br/>or service"]
        CReq1["✓ Include copyright notice<br/>in code/docs"]
        CReq2["✓ Include full license text"]
        CReq3["✓ Display 'MiniMax M2.5'<br/>prominently in UI"]
        CReq4["✓ Ensure branding visible<br/>to all users"]
    end
    
    UseCase -->|"non-commercial"| NonComm
    UseCase -->|"commercial"| Comm
    
    NonComm --> NCReq1
    NCReq1 --> NCReq2
    NCReq2 --> NCReq3
    
    Comm --> CReq1
    CReq1 --> CReq2
    CReq2 --> CReq3
    CReq3 --> CReq4
```

**License Compliance Decision Tree**

### Quick Reference Table

| Requirement | Non-Commercial | Commercial |
|-------------|---------------|------------|
| Include copyright notice | ✓ Required | ✓ Required |
| Include license text | ✓ Required | ✓ Required |
| Display "MiniMax M2.5" branding | ✗ Not required | ✓ **Required** |
| Branding location | N/A | User interface (prominent) |
| Can modify code | ✓ Yes | ✓ Yes |
| Can distribute | ✓ Yes | ✓ Yes |
| Can charge for product | ✓ Yes | ✓ Yes |

Sources: [LICENSE:1-27]()

---

## Support for License Questions

For questions or clarifications about license terms, contact MiniMax AI through the channels documented in [Support and Contact](#11):

- **Email**: model@minimax.io
- **GitHub Issues**: For public discussions about license interpretation
- **License File**: [LICENSE:1-27]() in repository root

When contacting support about licensing, include:
1. Description of your use case (commercial vs. non-commercial)
2. Deployment method (API, Agent platform, or local)
3. Specific compliance questions or concerns

Sources: [LICENSE:1-27]()

---

# Page: Support and Contact

# Support and Contact

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides information about support channels, contact methods, recommended inference configuration, and additional resources for MiniMax-M2.5 users. This includes direct contact options (email, GitHub issues), community platforms (Discord, WeChat), essential configuration parameters for inference, and links to platform services and documentation.

For deployment-specific troubleshooting, see [Deployment Troubleshooting](#6.6). For API platform access, see [API Platform](#5). For local deployment guides, see [Local Deployment](#6).

---

## Contact Channels

MiniMax provides multiple support channels depending on the type of inquiry or issue.

### Direct Support

The primary contact method for technical questions, bug reports, and model-related inquiries is:

**Email**: `model@minimax.io`

This email address is referenced in [README.md:223]() as the official contact point for model support.

### GitHub Issues

For bug reports, feature requests, and technical discussions related to the repository, users should open issues on the GitHub repository:

**Repository**: https://github.com/MiniMax-AI/MiniMax-M2.5

GitHub issues are appropriate for:
- Deployment problems with specific error traces
- Documentation corrections or clarifications
- Feature requests for deployment tooling
- Reproducible bugs in inference engines

### Community Platforms

MiniMax maintains active community channels for user discussions, questions, and updates:

| Platform | Purpose | Link Reference |
|----------|---------|----------------|
| Discord | International community discussions | [README.md:15-17]() |
| WeChat | Chinese community discussions | [README.md:11-14]() |

These community platforms are listed in [README.md:11-18]() and provide peer support, announcements, and general discussions.

**Sources**: [README.md:11-18](), [README.md:223]()

---

## Support Channel Decision Tree

```mermaid
graph TD
    User["User Needs Support"]
    
    User --> Type{"Issue Type?"}
    
    Type -->|"Bug Report<br/>Feature Request"| GitHubPath["GitHub Issues<br/>github.com/MiniMax-AI/MiniMax-M2.5"]
    Type -->|"Technical Question<br/>Model Inquiry"| EmailPath["Email Support<br/>model@minimax.io"]
    Type -->|"Community Discussion<br/>General Questions"| CommunityPath{"Language?"}
    Type -->|"Deployment Error"| DeploymentPath["Check Deployment<br/>Troubleshooting Guide"]
    
    CommunityPath -->|"English"| Discord["Discord Community<br/>discord.com/invite/hvvt8hAye6"]
    CommunityPath -->|"Chinese"| WeChat["WeChat Community<br/>platform.minimaxi.com/docs/faq/contact-us"]
    
    DeploymentPath --> EngineCheck{"Which Engine?"}
    
    EngineCheck -->|"SGLang"| SGLangGuide["docs/sglang_deploy_guide.md"]
    EngineCheck -->|"vLLM"| vLLMGuide["docs/vllm_deploy_guide.md"]
    EngineCheck -->|"Transformers"| TransGuide["docs/transformers_deploy_guide.md"]
    EngineCheck -->|"KTransformers"| KTransGuide["External Guide<br/>github.com/kvcache-ai/ktransformers"]
    
    SGLangGuide --> StillStuck{"Still Stuck?"}
    vLLMGuide --> StillStuck
    TransGuide --> StillStuck
    KTransGuide --> StillStuck
    
    StillStuck -->|"Yes"| EmailPath
    
    GitHubPath -.->|"No Response"| EmailPath
```

**Sources**: [README.md:11-18](), [README.md:195-208](), [README.md:223]()

---

## Recommended Configuration

### Inference Parameters

The recommended inference parameters for optimal MiniMax-M2.5 performance are specified in [README.md:211]():

| Parameter | Recommended Value | Purpose |
|-----------|-------------------|---------|
| `temperature` | `1.0` | Controls randomness in token sampling |
| `top_p` | `0.95` | Nucleus sampling threshold |
| `top_k` | `40` | Top-k sampling limit |

These parameters apply across all deployment methods (SGLang, vLLM, Transformers, KTransformers) and should be used unless you have specific requirements for different sampling behavior.

### System Prompt

The default system prompt specified in [README.md:213-215]() is:

```
You are a helpful assistant. Your name is MiniMax-M2.5 and is built by MiniMax.
```

This prompt is used by default in the API platform and should be set explicitly when using local deployment methods. Each inference engine has different methods for setting the system prompt:

- **SGLang**: Passed via `--chat-template` or in API request
- **vLLM**: Passed via OpenAI-compatible API in the `messages` array
- **Transformers**: Set in the `apply_chat_template()` method

For deployment-specific system prompt configuration, see:
- SGLang: [SGLang Deployment](#6.2)
- vLLM: [vLLM Deployment](#6.3)
- Transformers: [Transformers Deployment](#6.4)

**Sources**: [README.md:211-215]()

---

## Configuration Flow from Documentation to Inference

```mermaid
graph LR
    subgraph "README.md"
        InferenceParams["Inference Parameters<br/>temperature: 1.0<br/>top_p: 0.95<br/>top_k: 40<br/>(lines 210-211)"]
        SystemPrompt["System Prompt<br/>'You are a helpful assistant...'<br/>(lines 213-215)"]
    end
    
    subgraph "Deployment Guides"
        SGLangDoc["sglang_deploy_guide.md<br/>SGLang configuration"]
        vLLMDoc["vllm_deploy_guide.md<br/>vLLM configuration"]
        TransDoc["transformers_deploy_guide.md<br/>Transformers configuration"]
    end
    
    subgraph "Inference Engines"
        SGLangEngine["SGLang Server<br/>--chat-template flag"]
        vLLMEngine["vLLM Server<br/>OpenAI API compatible"]
        TransEngine["Transformers<br/>apply_chat_template()"]
    end
    
    subgraph "Runtime Configuration"
        APIRequest["API Request<br/>temperature, top_p, top_k<br/>messages with system role"]
    end
    
    InferenceParams --> SGLangDoc
    InferenceParams --> vLLMDoc
    InferenceParams --> TransDoc
    SystemPrompt --> SGLangDoc
    SystemPrompt --> vLLMDoc
    SystemPrompt --> TransDoc
    
    SGLangDoc --> SGLangEngine
    vLLMDoc --> vLLMEngine
    TransDoc --> TransEngine
    
    SGLangEngine --> APIRequest
    vLLMEngine --> APIRequest
    TransEngine --> APIRequest
```

**Sources**: [README.md:210-215](), [README.md:195-208]()

---

## Additional Resources

### Platform Services

MiniMax provides multiple platform options for accessing M2.5 models:

| Platform | URL | Purpose | Reference |
|----------|-----|---------|-----------|
| **MiniMax Agent** | https://agent.minimax.io/ | Web-based agentic interface with Office Skills and Experts | [README.md:181]() |
| **API Platform** | https://platform.minimax.io/ | Programmatic API access for developers | [README.md:183]() |
| **Coding Plan** | https://platform.minimax.io/subscribe/coding-plan | Specialized pricing for coding workloads | [README.md:185]() |

For detailed information about each platform:
- Agent Platform capabilities: [MiniMax Agent Platform](#4)
- API usage and pricing: [API Platform](#5)

### Model Distribution

The MiniMax-M2.5 model weights are distributed through multiple platforms:

| Platform | URL | Reference |
|----------|-----|-----------|
| **HuggingFace** | https://huggingface.co/MiniMaxAI/MiniMax-M2.5 | Primary model download location | [README.md:189]() |
| **ModelScope** | https://www.modelscope.cn/organization/MiniMax | Chinese model hosting platform | [README.md:42]() |

### Documentation Guides

The repository provides comprehensive deployment guides in both English and Chinese:

#### Local Deployment Guides

| Engine | English Guide | Chinese Guide | Reference |
|--------|---------------|---------------|-----------|
| **SGLang** (Recommended) | [docs/sglang_deploy_guide.md]() | [docs/sglang_deploy_guide_cn.md]() | [README.md:195]() |
| **vLLM** (Recommended) | [docs/vllm_deploy_guide.md]() | [docs/vllm_deploy_guide_cn.md]() | [README.md:199]() |
| **Transformers** | [docs/transformers_deploy_guide.md]() | [docs/transformers_deploy_guide_cn.md]() | [README.md:203]() |
| **KTransformers** | External guide on GitHub | - | [README.md:207]() |

SGLang and vLLM are recommended because they include built-in parser support for tool calling. See [Choosing a Deployment Method](#6.1) for comparison.

#### Feature Guides

| Guide | English Version | Chinese Version | Purpose |
|-------|----------------|-----------------|---------|
| **Tool Calling** | [docs/tool_calling_guide.md]() | [docs/tool_calling_guide_cn.md]() | Complete tool calling implementation guide | [README.md:219]()

For tool calling implementation details, see [Tool Calling](#7).

### Related Projects

| Project | Repository | Purpose |
|---------|-----------|---------|
| **MiniMax MCP** | https://github.com/MiniMax-AI/MiniMax-MCP | Model Context Protocol integration |
| **Previous Generation** | https://github.com/MiniMax-AI/MiniMax-M2.1 | MiniMax-M2.1 repository |

**Sources**: [README.md:21-46](), [README.md:181-219]()

---

## Complete Resource Map

```mermaid
graph TB
    subgraph "Contact Points"
        Email["model@minimax.io<br/>Technical support"]
        GitHub["GitHub Issues<br/>Bug reports"]
        Discord["Discord<br/>English community"]
        WeChat["WeChat<br/>Chinese community"]
    end
    
    subgraph "Platform Services"
        AgentPlatform["agent.minimax.io<br/>Web interface"]
        APIPlatform["platform.minimax.io<br/>API access"]
        CodingPlan["platform.minimax.io/subscribe/coding-plan<br/>Coding workloads"]
    end
    
    subgraph "Model Downloads"
        HuggingFace["huggingface.co/MiniMaxAI/MiniMax-M2.5<br/>Primary distribution"]
        ModelScope["modelscope.cn/organization/MiniMax<br/>Chinese mirror"]
    end
    
    subgraph "Documentation Files"
        READMEFile["README.md<br/>lines 210-215: parameters<br/>lines 213-215: system prompt"]
        
        SGLangEN["docs/sglang_deploy_guide.md"]
        SGLangCN["docs/sglang_deploy_guide_cn.md"]
        
        vLLMEN["docs/vllm_deploy_guide.md"]
        vLLMCN["docs/vllm_deploy_guide_cn.md"]
        
        TransEN["docs/transformers_deploy_guide.md"]
        TransCN["docs/transformers_deploy_guide_cn.md"]
        
        ToolEN["docs/tool_calling_guide.md"]
        ToolCN["docs/tool_calling_guide_cn.md"]
    end
    
    subgraph "External Resources"
        KTransGuide["github.com/kvcache-ai/ktransformers<br/>KTransformers guide"]
        MCPRepo["github.com/MiniMax-AI/MiniMax-MCP<br/>MCP integration"]
        M21Repo["github.com/MiniMax-AI/MiniMax-M2.1<br/>Previous version"]
    end
    
    READMEFile --> SGLangEN
    READMEFile --> SGLangCN
    READMEFile --> vLLMEN
    READMEFile --> vLLMCN
    READMEFile --> TransEN
    READMEFile --> TransCN
    READMEFile --> ToolEN
    READMEFile --> ToolCN
    
    READMEFile -.->|"links to"| Email
    READMEFile -.->|"links to"| Discord
    READMEFile -.->|"links to"| WeChat
    
    READMEFile -.->|"links to"| AgentPlatform
    READMEFile -.->|"links to"| APIPlatform
    READMEFile -.->|"links to"| CodingPlan
    
    READMEFile -.->|"links to"| HuggingFace
    READMEFile -.->|"links to"| ModelScope
    
    SGLangEN -.->|"references"| ToolEN
    vLLMEN -.->|"references"| ToolEN
    TransEN -.->|"references"| ToolEN
    
    SGLangCN -.->|"references"| ToolCN
    vLLMCN -.->|"references"| ToolCN
    TransCN -.->|"references"| ToolCN
```

**Sources**: [README.md:11-46](), [README.md:181-219]()

---

## License Information

MiniMax-M2.5 is released under a **Modified MIT License**. The license file is located at [LICENSE]() and referenced in [README.md:44-46]().

**Key Requirement**: Commercial users must display "MiniMax M2.5" branding in their applications. For complete license terms, see [License and Terms](#10).

**Sources**: [README.md:44-46]()

---

## Quick Reference Table

| Need | Action | Resource |
|------|--------|----------|
| Report a bug | Open GitHub issue | https://github.com/MiniMax-AI/MiniMax-M2.5/issues |
| Technical question | Send email | model@minimax.io |
| Community discussion (EN) | Join Discord | discord.com/invite/hvvt8hAye6 |
| Community discussion (CN) | Join WeChat | platform.minimaxi.com/docs/faq/contact-us |
| Deploy locally | Choose guide | See [Local Deployment](#6) |
| Use cloud API | Access platform | https://platform.minimax.io/ |
| Use web interface | Access agent | https://agent.minimax.io/ |
| Download model | HuggingFace | https://huggingface.co/MiniMaxAI/MiniMax-M2.5 |
| Configure inference | Use parameters | `temperature=1.0, top_p=0.95, top_k=40` |
| Set system prompt | Use default | "You are a helpful assistant. Your name is MiniMax-M2.5 and is built by MiniMax." |
| Implement tool calling | Read guide | [docs/tool_calling_guide.md]() |

**Sources**: [README.md:11-223]()