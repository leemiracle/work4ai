<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M1 · page 1 Overview · fetched 2026-12-14 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to MiniMax-M1, the world's first open-weight, large-scale hybrid-attention reasoning model. It covers the model's core capabilities, architecture highlights, performance characteristics, and available deployment options. For detailed technical specifications of the model architecture, see [Model Architecture](#2). For complete deployment instructions, see [Deployment](#3). For advanced capabilities like function calling, see [Advanced Features](#4).

MiniMax-M1 is designed for complex reasoning tasks that require processing long inputs and extensive thinking, making it particularly suitable for mathematics, software engineering, and agentic applications requiring long-context understanding.

## Model Architecture Overview

MiniMax-M1 is built on a sophisticated hybrid architecture that combines multiple advanced techniques for efficient reasoning and long-context processing.

### Core Architecture Components

```mermaid
graph TB
    subgraph "MiniMax-M1 Core Architecture"
        BASE["MiniMax-Text-01 Base<br/>456B total parameters<br/>45.9B active per token"]
        
        subgraph "Hybrid Components"
            MOE["Mixture-of-Experts<br/>32 experts<br/>2 active per token"]
            LIGHTNING["Lightning Attention<br/>Efficient test-time compute<br/>25% FLOPs vs competitors"]
            CONTEXT["Long Context Support<br/>1M token native support<br/>8x context vs DeepSeek R1"]
        end
        
        subgraph "Training Framework"
            RL["Large-scale RL Training<br/>Multi-domain problems"]
            CISPO["CISPO Algorithm<br/>Clips importance sampling<br/>weights vs token updates"]
        end
    end
    
    BASE --> MOE
    BASE --> LIGHTNING
    LIGHTNING --> CONTEXT
    RL --> CISPO
    CISPO --> BASE
    
    style BASE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MOE fill:#f0f8ff,stroke:#333,stroke-width:1px
    style LIGHTNING fill:#f0f8ff,stroke:#333,stroke-width:1px
    style CONTEXT fill:#f0f8ff,stroke:#333,stroke-width:1px
```

**Sources:** [README.md:47-69]()

The model leverages a hybrid Mixture-of-Experts architecture combined with lightning attention mechanism, enabling efficient scaling of test-time compute while maintaining high performance on complex reasoning tasks.

## Model Variants and Capabilities

MiniMax-M1 is available in two primary variants, each optimized for different thinking budget requirements:

### Available Model Variants

```mermaid
graph LR
    subgraph "MiniMax-M1 Variants"
        M1_40K["MiniMax-M1-40k<br/>40K thinking budget<br/>HuggingFace: MiniMaxAI/MiniMax-M1-40k"]
        M1_80K["MiniMax-M1-80k<br/>80K thinking budget<br/>HuggingFace: MiniMaxAI/MiniMax-M1-80k"]
    end
    
    subgraph "Core Capabilities"
        MATH["Mathematical Reasoning<br/>AIME 2024: 86.0% (80k)<br/>MATH-500: 96.8% (80k)"]
        CODING["Software Engineering<br/>SWE-bench: 56.0% (80k)<br/>LiveCodeBench: 65.0% (80k)"]
        LONGCTX["Long Context Understanding<br/>OpenAI-MRCR 1M: 56.2% (80k)<br/>Native 1M token support"]
        AGENT["Agentic Tool Use<br/>TAU-bench airline: 62.0% (80k)<br/>TAU-bench retail: 63.5% (80k)"]
    end
    
    M1_40K --> MATH
    M1_40K --> CODING
    M1_40K --> LONGCTX
    M1_40K --> AGENT
    
    M1_80K --> MATH
    M1_80K --> CODING
    M1_80K --> LONGCTX
    M1_80K --> AGENT
```

**Sources:** [README.md:64-66](), [README.md:83-103]()

Both variants share the same underlying architecture but differ in their thinking budget allocation, with the 80K variant providing extended reasoning capabilities for more complex tasks.

## Performance Characteristics

MiniMax-M1 demonstrates competitive performance across multiple benchmark categories, particularly excelling in tasks requiring complex reasoning and long-context understanding.

### Benchmark Performance Summary

| Category | Best Performing Tasks | MiniMax-M1-80K Score |
|----------|----------------------|---------------------|
| **Mathematics** | MATH-500 | 96.8% |
| | AIME 2024 | 86.0% |
| **Software Engineering** | SWE-bench Verified | 56.0% |
| **Long Context** | OpenAI-MRCR (128k) | 73.4% |
| | OpenAI-MRCR (1M) | 56.2% |
| **Agentic Tool Use** | TAU-bench (retail) | 63.5% |
| **General Coding** | LiveCodeBench | 65.0% |

**Sources:** [README.md:83-103]()

The model's hybrid architecture enables efficient processing with significantly reduced computational requirements compared to competitors, consuming only 25% of the FLOPs of DeepSeek R1 at 100K token generation length.

## Deployment Options

MiniMax-M1 supports multiple deployment frameworks, each optimized for different use cases and environments.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Model Distribution"
        HF_40K["HuggingFace<br/>MiniMaxAI/MiniMax-M1-40k"]
        HF_80K["HuggingFace<br/>MiniMaxAI/MiniMax-M1-80k"]
        MODELSCOPE["ModelScope<br/>MiniMax organization"]
    end
    
    subgraph "Deployment Frameworks"
        VLLM["vLLM Deployment<br/>Production optimized<br/>Outstanding throughput<br/>Efficient memory management"]
        TRANSFORMERS["Transformers Deployment<br/>Development friendly<br/>Direct integration<br/>Research use cases"]
    end
    
    subgraph "Configuration Files"
        CONFIG_JSON["config.json<br/>Model parameters"]
        CONFIG_PY["configuration_minimax_m1.py<br/>Python configuration classes"]
        TOKENIZER_CONFIG["tokenizer configs<br/>Chat templates & vocab"]
    end
    
    HF_40K --> VLLM
    HF_80K --> VLLM
    HF_40K --> TRANSFORMERS
    HF_80K --> TRANSFORMERS
    
    CONFIG_JSON --> VLLM
    CONFIG_JSON --> TRANSFORMERS
    CONFIG_PY --> CONFIG_JSON
    TOKENIZER_CONFIG --> VLLM
    TOKENIZER_CONFIG --> TRANSFORMERS
```

**Sources:** [README.md:135-147]()

For production deployment, vLLM is recommended due to its optimized performance characteristics. For development and research use cases, direct Transformers integration provides more flexibility. See [vLLM Deployment](#3.1) and [Transformers Deployment](#3.2) for detailed implementation guides.

## Available Interfaces

MiniMax-M1 is accessible through multiple interfaces designed for different user types and integration scenarios.

### Interface Ecosystem

```mermaid
graph LR
    subgraph "Direct Model Access"
        VLLM_SERVER["vLLM Server<br/>High-performance serving<br/>Batch processing"]
        TRANSFORMERS_API["Transformers API<br/>Python integration<br/>Research workflows"]
    end
    
    subgraph "Web Interfaces"
        CHAT_INTERFACE["MiniMax Chat<br/>chat.minimax.io<br/>Online search capabilities"]
        API_PLATFORM["Online API<br/>minimax.io/platform<br/>Developer integration"]
    end
    
    subgraph "Advanced Capabilities"
        FUNCTION_CALLING["Function Calling<br/>External tool integration<br/>Structured outputs"]
        MCP_SERVER["MiniMax MCP Server<br/>Video generation<br/>Image generation<br/>Speech synthesis"]
    end
    
    VLLM_SERVER --> FUNCTION_CALLING
    TRANSFORMERS_API --> FUNCTION_CALLING
    API_PLATFORM --> FUNCTION_CALLING
    CHAT_INTERFACE --> FUNCTION_CALLING
    
    API_PLATFORM --> MCP_SERVER
```

**Sources:** [README.md:149-156]()

The function calling capability enables integration with external tools and services, while the MCP server provides multimedia generation capabilities including video, image, and speech synthesis. See [Function Calling](#4.1) for detailed implementation guidance.

## Key Technical Specifications

### Model Parameters and Architecture

| Specification | Value |
|---------------|-------|
| **Total Parameters** | 456 billion |
| **Active Parameters per Token** | 45.9 billion |
| **MoE Configuration** | 32 experts, 2 active |
| **Context Length** | 1 million tokens (native) |
| **Architecture Base** | MiniMax-Text-01 |
| **Attention Mechanism** | Hybrid lightning attention |
| **License** | Apache 2.0 |

### Training Specifications

| Component | Details |
|-----------|---------|
| **Training Method** | Large-scale reinforcement learning |
| **RL Algorithm** | CISPO (clips importance sampling weights) |
| **Training Domains** | Mathematics, software engineering, reasoning |
| **Evaluation Temperature** | 1.0 |
| **Evaluation Top-p** | 0.95 |

**Sources:** [README.md:47-69](), [README.md:106]()

The model's hybrid architecture and efficient attention mechanism make it particularly suitable for applications requiring extensive reasoning capabilities and long-context understanding, while maintaining computational efficiency through the lightning attention design.

---

