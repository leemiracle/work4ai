<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2.5 · page 2 Getting Started · fetched 2026-12-14 -->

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

