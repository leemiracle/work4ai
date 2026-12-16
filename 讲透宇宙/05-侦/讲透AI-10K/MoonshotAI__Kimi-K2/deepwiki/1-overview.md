<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/Kimi-K2 · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Kimi K2 system, a state-of-the-art mixture-of-experts (MoE) language model designed for agentic intelligence applications. Kimi K2 consists of two model variants optimized for different use cases: research and fine-tuning (`Kimi-K2-Base`) and production deployment (`Kimi-K2-Instruct`).

The system encompasses the complete infrastructure for deploying, accessing, and integrating large-scale MoE models with advanced tool calling capabilities. For detailed deployment configurations, see [Deployment Guide](#4). For implementation details of agentic capabilities, see [Tool Calling](#5).

**Sources:** [README.md:28-40]()

## System Architecture

Kimi K2 implements a sophisticated MoE architecture with 1 trillion total parameters and 32 billion activated parameters per token. The system is built around a core model architecture that supports both research and production workloads.

### Core Model Architecture

```mermaid
graph TB
    subgraph "Kimi K2 Core Architecture"
        BaseModel["Kimi-K2-Base<br/>Foundation Model<br/>1T Parameters"]
        InstructModel["Kimi-K2-Instruct<br/>Post-trained Model<br/>Agentic Capabilities"]
        
        BaseModel --> InstructModel
    end
    
    subgraph "MoE Architecture Details"
        MoELayers["60 MoE Layers<br/>384 Experts Total<br/>8 Selected per Token"]
        DenseLayer["1 Dense Layer<br/>Layer 61"]
        AttentionMech["MLA Attention<br/>64 Heads<br/>7168 Hidden Dim"]
        VocabSize["160K Vocabulary<br/>128K Context Length"]
        
        MoELayers --> DenseLayer
        AttentionMech --> MoELayers
        VocabSize --> AttentionMech
    end
    
    subgraph "Training Infrastructure"
        TrainingData["15.5T Tokens<br/>Training Dataset"]
        MuonOptimizer["Muon Optimizer<br/>MuonClip Techniques"]
        
        TrainingData --> MuonOptimizer
        MuonOptimizer --> BaseModel
    end
    
    style BaseModel fill:#e8f5e8
    style InstructModel fill:#e1f5fe
    style MoELayers fill:#f3e5f5
```

**Sources:** [README.md:47-69](), [README.md:28-36]()

### Model Variants and Use Cases

The system provides two distinct model variants optimized for different deployment scenarios:

| Model Variant | Purpose | Target Users | Capabilities |
|---------------|---------|--------------|--------------|
| `Kimi-K2-Base` | Foundation model for research and custom fine-tuning | Researchers, AI developers | Full control for fine-tuning, custom solutions |
| `Kimi-K2-Instruct` | Production-ready model with agentic capabilities | Application developers, end users | Drop-in chat, tool calling, reasoning |

The `Kimi-K2-Instruct` model specifically includes post-training optimizations for tool calling and agentic workflows, making it suitable for production applications requiring autonomous problem-solving capabilities.

**Sources:** [README.md:37-39]()

## Deployment and Access Architecture

Kimi K2 supports multiple deployment strategies and access methods to accommodate different infrastructure requirements and use cases.

### Deployment Infrastructure

```mermaid
graph TD
    subgraph "Model Distribution"
        HuggingFace["huggingface.co/moonshotai<br/>block-fp8 Format"]
        CloudAPI["platform.moonshot.ai<br/>Cloud API Service"]
    end
    
    subgraph "Inference Engines"
        vLLM["vLLM<br/>Tensor Parallelism ≤ 16"]
        SGLang["SGLang<br/>Prefill-Decode Disaggregation"]
        KTransformers["KTransformers<br/>CPU/AMX Optimization"]
        TensorRT["TensorRT-LLM<br/>Multi-node MPI"]
    end
    
    subgraph "API Compatibility"
        OpenAIAPI["OpenAI Compatible<br/>chat.completions.create"]
        AnthropicAPI["Anthropic Compatible<br/>Temperature Mapping"]
        DirectHTTP["Direct HTTP<br/>/completions endpoint"]
    end
    
    subgraph "Documentation Resources"
        DeployGuide["docs/deploy_guidance.md<br/>Engine-specific Instructions"]
        ToolGuide["docs/tool_call_guidance.md<br/>Implementation Patterns"]
    end
    
    HuggingFace --> vLLM
    HuggingFace --> SGLang
    HuggingFace --> KTransformers
    HuggingFace --> TensorRT
    
    CloudAPI --> OpenAIAPI
    CloudAPI --> AnthropicAPI
    vLLM --> OpenAIAPI
    SGLang --> OpenAIAPI
    
    DeployGuide --> vLLM
    DeployGuide --> SGLang
    DeployGuide --> TensorRT
    ToolGuide --> OpenAIAPI
    ToolGuide --> AnthropicAPI
```

**Sources:** [README.md:651-666](), [README.md:652-655]()

### Access Methods

The system provides multiple access methods to support different integration requirements:

- **Cloud API**: Direct access via `platform.moonshot.ai` with OpenAI and Anthropic-compatible endpoints
- **Local Deployment**: Self-hosted inference using supported engines with model checkpoints in `block-fp8` format
- **API Compatibility**: OpenAI-compatible `chat.completions.create` interface and Anthropic-compatible temperature mapping

The Anthropic-compatible API implements temperature mapping using the formula `real_temperature = request_temperature * 0.6` for better compatibility with existing applications.

**Sources:** [README.md:652-655](), [README.md:677-690]()

## Core Capabilities

### Agentic Intelligence and Tool Calling

Kimi K2's primary strength lies in its agentic capabilities, specifically designed for autonomous problem-solving and tool integration.

```mermaid
graph LR
    subgraph "Tool Calling Pipeline"
        UserQuery["User Query<br/>Natural Language"]
        ToolParser["Tool Call Parser<br/>kimi_k2 format"]
        ToolMap["tool_map Dictionary<br/>Python Callables"]
        ToolExecution["Tool Execution<br/>External Systems"]
        ResponseGen["Response Generation<br/>Contextual Results"]
    end
    
    subgraph "Tool Schema Definition"
        ToolSchema["tools Array<br/>OpenAI Function Format"]
        FunctionDef["function Definition<br/>name, description, parameters"]
        ParameterSchema["parameters Schema<br/>JSON Schema Format"]
    end
    
    subgraph "Implementation Patterns"
        SyncPattern["Synchronous Calls<br/>tool_call_with_client"]
        StreamPattern["Streaming Calls<br/>Chunk Aggregation"]
        ManualPattern["Manual Parsing<br/>Delimiter-based"]
    end
    
    UserQuery --> ToolParser
    ToolParser --> ToolMap
    ToolMap --> ToolExecution
    ToolExecution --> ResponseGen
    
    ToolSchema --> FunctionDef
    FunctionDef --> ParameterSchema
    ParameterSchema --> ToolParser
    
    ToolParser --> SyncPattern
    ToolParser --> StreamPattern
    ToolParser --> ManualPattern
```

**Sources:** [README.md:699-772](), [README.md:705-732]()

### Performance Characteristics

The system demonstrates state-of-the-art performance across multiple benchmarks:

- **Coding Tasks**: 53.7% on LiveCodeBench v6, 65.8% on SWE-bench Verified (single attempt)
- **Tool Use**: 70.6% on Tau2 retail, 76.5% on AceBench
- **Math & STEM**: 69.6% on AIME 2024, 97.4% on MATH-500
- **General Tasks**: 89.5% on MMLU, 89.8% on IFEval

**Sources:** [README.md:73-491]()

## Integration Ecosystem

The Kimi K2 ecosystem supports a comprehensive integration framework for building agentic applications:

### Tool Implementation Framework

```python
# Tool schema definition from README.md:711-727
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Retrieve current weather information. Call this when the user asks about the weather.",
        "parameters": {
            "type": "object",
            "required": ["city"],
            "properties": {
                "city": {
                    "type": "string",
                    "description": "Name of the city"
                }
            }
        }
    }
}]
```

### Client Integration

The system supports seamless integration through standardized client interfaces:

- **OpenAI Client**: Standard `client.chat.completions.create()` interface
- **Temperature Settings**: Recommended temperature of `0.6` for `Kimi-K2-Instruct`
- **Streaming Support**: Real-time response streaming with chunk aggregation
- **Tool Choice**: Automatic tool selection with `tool_choice="auto"`

**Sources:** [README.md:677-690](), [README.md:734-767]()

## System Requirements and Licensing

Kimi K2 operates under a Modified MIT License with specific requirements for commercial usage and branding obligations. The system requires appropriate hardware infrastructure for local deployment, with recommendations varying by inference engine and parallelism strategy.

For detailed hardware requirements and multi-node configurations, see [Deployment Guide](#4). For licensing terms and commercial usage requirements, see [Legal and Licensing](#6).

**Sources:** [README.md:775-777](), [README.md:21]()

---

