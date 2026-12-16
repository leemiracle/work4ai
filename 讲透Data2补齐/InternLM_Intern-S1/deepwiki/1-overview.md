<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Intern-S1 · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Intern-S1 repository, a scientific multimodal foundation model system that combines state-of-the-art language and vision capabilities. The repository contains two main model variants: Intern-S1 (235B MoE language model with 6B vision encoder) and Intern-S1-mini (8B language model with 0.3B vision encoder), along with deployment infrastructure, fine-tuning capabilities, and advanced features.

For detailed model architecture information, see [Model Architecture](#2). For deployment-specific guidance, see [Deployment Options](#4). For advanced capabilities like tool calling and thinking mode, see [Advanced Features](#5). For fine-tuning procedures, see [Fine-tuning Guide](#6).

## System Architecture

The Intern-S1 system follows a modular architecture that integrates multiple components for multimodal AI inference and deployment.

### Core Model Components

```mermaid
graph TB
    subgraph "Model Variants"
        IS1["internlm/Intern-S1<br/>235B MoE + 6B Vision"]
        IS1M["internlm/Intern-S1-mini<br/>8B LM + 0.3B Vision"]
        IS1FP8["internlm/Intern-S1-FP8<br/>Memory Optimized"]
        IS1GGUF["internlm/Intern-S1-GGUF<br/>CPU Inference"]
    end
    
    subgraph "Processing Pipeline"
        AP["AutoProcessor.from_pretrained()"]
        ACM["AutoModelForCausalLM.from_pretrained()"]
        ACT["processor.apply_chat_template()"]
        GEN["model.generate()"]
        DEC["processor.decode()"]
    end
    
    subgraph "Input Modalities"
        TXT["Text Input<br/>{'type': 'text'}"]
        IMG["Image Input<br/>{'type': 'image'}"]
        VID["Video Input<br/>{'type': 'video'}"]
        SCI["Scientific Data<br/>Dynamic Tokenizer"]
    end
    
    subgraph "Advanced Features"
        TC["Tool Calling<br/>tool_calls"]
        TM["Thinking Mode<br/>enable_thinking"]
        ET["Extra Body<br/>enable_thinking=False"]
    end
    
    IS1 --> AP
    IS1M --> AP
    IS1FP8 --> AP
    IS1GGUF --> AP
    
    AP --> ACM
    ACM --> ACT
    
    TXT --> ACT
    IMG --> ACT
    VID --> ACT
    SCI --> ACT
    
    ACT --> GEN
    GEN --> DEC
    
    TC --> GEN
    TM --> ACT
    ET --> GEN
```

Sources: [README.md:153-241](), [README_zh-CN.md:152-240]()

### Model Capabilities

Intern-S1 demonstrates exceptional performance across both general and scientific benchmarks, with particular strength in multimodal reasoning tasks.

| Capability Category | Key Features | Performance Highlights |
|-------------------|--------------|----------------------|
| **Language Reasoning** | MMLU-Pro, GPQA, IFEval | 83.5%, 77.3%, 86.7% |
| **Vision Understanding** | MMMU, MMStar, MathVision | 77.7%, 74.9%, 62.5% |
| **Scientific Tasks** | ChemBench, MatBench, Physics | 83.4%, 75.0%, 44.0% |
| **Mathematical Reasoning** | MathVista, AIME2025 | 81.5%, 86.0% |
| **Specialized Domains** | ProteinLMBench, MicroVQA | 63.1%, 63.9% |

The system supports dynamic tokenization for scientific data including molecular formulas, protein sequences, and seismic signals, enabling native understanding of specialized scientific notation.

Sources: [README.md:52-116](), [README_zh-CN.md:51-117]()

## Deployment Infrastructure

The repository provides comprehensive deployment options through multiple inference frameworks with varying hardware requirements.

### Deployment Ecosystem

```mermaid
graph LR
    subgraph "Model Repositories"
        HF["🤗HuggingFace<br/>internlm/*"]
        MS["ModelScope<br/>Shanghai_AI_Laboratory/*"]
    end
    
    subgraph "Inference Engines"
        LMD["lmdeploy serve api_server<br/>--reasoning-parser intern-s1<br/>--tool-call-parser intern-s1"]
        VLLM["vllm serve<br/>--tensor-parallel-size 8<br/>--trust-remote-code"]
        SGL["sglang.launch_server<br/>--model-path<br/>--tp 8"]
        OLL["ollama pull internlm/interns1<br/>ollama run internlm/interns1"]
    end
    
    subgraph "Hardware Configurations"
        A100["A100: 8 GPUs<br/>Full Model"]
        H800["H800: 4-8 GPUs<br/>FP8 Model"]
        H100["H100: 4-8 GPUs<br/>FP8 Model"]
        H200["H200: 2-4 GPUs<br/>FP8 Model"]
    end
    
    subgraph "API Interface"
        OPENAI["OpenAI Compatible API<br/>chat/completions<br/>localhost:11434/v1"]
        CLIENT["OpenAI Client<br/>client.chat.completions.create()"]
    end
    
    HF --> LMD
    HF --> VLLM
    HF --> SGL
    HF --> OLL
    MS --> LMD
    MS --> VLLM
    MS --> SGL
    
    A100 --> LMD
    H800 --> LMD
    H100 --> VLLM
    H200 --> VLLM
    
    LMD --> OPENAI
    VLLM --> OPENAI
    SGL --> OPENAI
    OLL --> OPENAI
    
    OPENAI --> CLIENT
```

Sources: [README.md:254-288](), [README_zh-CN.md:253-287]()

### Hardware Requirements

| Model Variant | A100 (GPUs) | H800 (GPUs) | H100 (GPUs) | H200 (GPUs) |
|---------------|-------------|-------------|-------------|-------------|
| `internlm/Intern-S1` | 8 | 8 | 8 | 4 |
| `internlm/Intern-S1-FP8` | - | 4 | 4 | 2 |
| `internlm/Intern-S1-mini` | 1 | 1 | 1 | 1 |
| `internlm/Intern-S1-mini-FP8` | - | 1 | 1 | 1 |

Sources: [README.md:247-252](), [README_zh-CN.md:246-251]()

## Advanced Features Overview

The system includes sophisticated capabilities for enhanced reasoning and external tool integration.

### Tool Calling Integration

The models support OpenAI-compatible tool calling through structured function definitions and execution pipelines. Key implementation details include:

- **Function Registration**: Tools defined with `type: 'function'` and parameter schemas
- **Execution Pipeline**: `tool_calls` responses with `function.arguments` and `tool_call_id`
- **Response Integration**: Tool results appended as `role: 'tool'` messages

### Thinking Mode Control

Intern-S1 features configurable thinking mode for enhanced reasoning:

- **Default Behavior**: Thinking mode enabled by default
- **Template Control**: `enable_thinking=False` in `apply_chat_template()`
- **Runtime Control**: `extra_body={"enable_thinking": False}` in API requests
- **Framework Variations**: Different syntax for `vllm` and `sglang` via `chat_template_kwargs`

Sources: [README.md:292-511](), [README_zh-CN.md:291-510]()

## Recommended Parameters

The system includes optimized sampling parameters for both model variants:

**Intern-S1**:
- `top_p = 1.0`
- `top_k = 50` 
- `min_p = 0.0`
- `temperature = 0.7`

**Intern-S1-mini**:
- `top_p = 1.0`
- `top_k = 50`
- `min_p = 0.0`
- `temperature = 0.8`

Sources: [README.md:123-143](), [README_zh-CN.md:122-142]()

## Repository Structure

The codebase follows Apache 2.0 licensing and includes comprehensive documentation in both English and Chinese. Key components include model checkpoints, deployment scripts, fine-tuning configurations, and evaluation frameworks using `OpenCompass` and `VLMEvalkit`.

For implementation details of specific components, refer to the specialized documentation pages covering model architecture ([Model Architecture](#2)), deployment procedures ([Deployment Options](#4)), advanced features ([Advanced Features](#5)), and fine-tuning workflows ([Fine-tuning Guide](#6)).

Sources: [README.md:1-536](), [README_zh-CN.md:1-535]()

---

