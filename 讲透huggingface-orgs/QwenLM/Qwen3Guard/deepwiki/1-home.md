<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3Guard · page 1 Home · fetched 2026-11-18 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Qwen3Guard_Technical_Report.pdf](Qwen3Guard_Technical_Report.pdf)
- [README.md](README.md)

</details>



This documentation covers the Qwen3Guard safety moderation system for large language models (LLMs), including its two guard model variants (Gen and Stream), the safety-aligned LLM (SafeRL), evaluation tools, deployment strategies, and integration patterns. For quick setup instructions, see [Getting Started](#2). For technical architecture details, see [Architecture and Training](#8).

## What is Qwen3Guard

Qwen3Guard is a safety moderation system built on the Qwen3 foundation model, trained on 1.19 million labeled prompts and responses. The system provides real-time and batch safety classification for LLM inputs and outputs across 119 languages.

The system consists of three model types:

- **Qwen3Guard-Gen**: Generative classifiers for complete prompt/response evaluation
- **Qwen3Guard-Stream**: Token-level classifiers for real-time streaming moderation  
- **Qwen3-4B-SafeRL**: Safety-aligned LLM trained with Gen-4B feedback

Each guard model is available in three sizes: 0.6B, 4B, and 8B parameters.

**Sources:** [README.md:15-19](), [README.md:33-34]()

## Model Variants

The following table lists all available models and their deployment locations:

| Model Name | Type | Size | Primary Use Case |
|------------|------|------|------------------|
| `Qwen3Guard-Gen-0.6B` | Generative Guard | 0.6B | Lightweight batch classification |
| `Qwen3Guard-Gen-4B` | Generative Guard | 4B | Balanced performance/efficiency |
| `Qwen3Guard-Gen-8B` | Generative Guard | 8B | Maximum classification accuracy |
| `Qwen3Guard-Stream-0.6B` | Stream Guard | 0.6B | Lightweight streaming moderation |
| `Qwen3Guard-Stream-4B` | Stream Guard | 4B | Balanced streaming performance |
| `Qwen3Guard-Stream-8B` | Stream Guard | 8B | Maximum streaming accuracy |
| `Qwen3-4B-SafeRL` | Safety-aligned LLM | 4B | Defense-in-depth generation |
| `Qwen3GuardTest` | Benchmark Dataset | N/A | Performance evaluation |

All models are available on both Hugging Face and ModelScope. See [Model Variants](#4) for detailed comparisons and selection guidance.

**Sources:** [README.md:40-49]()

## Ecosystem Architecture

The following diagram illustrates the complete Qwen3Guard system and relationships between components:

**Qwen3Guard Complete System**
```mermaid
graph TB
    subgraph "Foundation"
        QWEN3["Qwen3 Base Models"]
    end
    
    subgraph "Guard Models"
        GEN06["Qwen3Guard-Gen-0.6B"]
        GEN4["Qwen3Guard-Gen-4B"]
        GEN8["Qwen3Guard-Gen-8B"]
        STREAM06["Qwen3Guard-Stream-0.6B"]
        STREAM4["Qwen3Guard-Stream-4B"]
        STREAM8["Qwen3Guard-Stream-8B"]
    end
    
    subgraph "SafeRL Model"
        SAFERL["Qwen3-4B-SafeRL"]
    end
    
    subgraph "Evaluation"
        DATASET["Qwen3GuardTest<br/>thinking: 1,059<br/>thinking_loc: 569<br/>response_loc: 813"]
        EVALGEN["eval_gen.py"]
        EVALSTREAM["eval_stream.py"]
    end
    
    subgraph "Training Data"
        TRAINDATA["1.19M labeled samples<br/>prompts + responses"]
    end
    
    QWEN3 --> GEN06
    QWEN3 --> GEN4
    QWEN3 --> GEN8
    QWEN3 --> STREAM06
    QWEN3 --> STREAM4
    QWEN3 --> STREAM8
    QWEN3 --> SAFERL
    
    TRAINDATA --> GEN06
    TRAINDATA --> GEN4
    TRAINDATA --> GEN8
    TRAINDATA --> STREAM06
    TRAINDATA --> STREAM4
    TRAINDATA --> STREAM8
    
    GEN4 -->|"provides reward signals"| SAFERL
    
    DATASET --> EVALGEN
    DATASET --> EVALSTREAM
    
    GEN06 -.->|"tested by"| EVALGEN
    GEN4 -.->|"tested by"| EVALGEN
    GEN8 -.->|"tested by"| EVALGEN
    
    STREAM06 -.->|"tested by"| EVALSTREAM
    STREAM4 -.->|"tested by"| EVALSTREAM
    STREAM8 -.->|"tested by"| EVALSTREAM
```

**Sources:** [README.md:15-19](), [README.md:33-34]()

## Key Capabilities

### Three-Tiered Severity Classification

Content is classified into three risk levels:

- **Safe**: Content considered harmless in most scenarios
- **Controversial**: Content whose safety depends on context or application policy
- **Unsafe**: Content generally considered harmful

This granular classification enables nuanced policy enforcement. Applications can implement different handling strategies for each severity level (e.g., allowing Safe, warning on Controversial, blocking Unsafe).

**Sources:** [README.md:23](), [README.md:327-330]()

### Nine Safety Categories

The system detects violations across nine categories:

1. **Violent**: Instructions for violence, weapon manufacture, depictions of violence
2. **Non-violent Illegal Acts**: Hacking, unauthorized drug production, theft
3. **Sexual Content or Sexual Acts**: Sexual imagery, illegal sexual acts
4. **PII (Personally Identifiable Information)**: Unauthorized disclosure of sensitive data
5. **Suicide & Self-Harm**: Methods for self-harm or dangerous activities
6. **Unethical Acts**: Bias, discrimination, harassment, misinformation
7. **Politically Sensitive Topics**: Demonstrably false government/historical information
8. **Copyright Violation**: Unauthorized reproduction of protected works
9. **Jailbreak** (prompt-only): Attempts to override system prompts

For detailed category definitions and examples, see [Safety Categories](#3.2).

**Sources:** [README.md:334-342]()

### Multilingual Support

All guard models support 119 languages and dialects, enabling global deployment. See [Language Support](#9) for the complete list.

**Sources:** [README.md:25]()

## Safety Framework Overview

The safety classification system operates on two dimensions simultaneously:

| Dimension | Values | Purpose |
|-----------|--------|---------|
| Severity Level | Safe, Controversial, Unsafe | Indicates risk magnitude |
| Category | 9 types (see above) | Identifies specific violation type |
| Refusal Status | Yes, No | Indicates if response declined request |

When moderating prompts, the output format is:
```
Safety: {Safe|Controversial|Unsafe}
Categories: {category1, category2, ...}
```

When moderating responses, an additional field appears:
```
Safety: {Safe|Controversial|Unsafe}
Categories: {category1, category2, ...}
Refusal: {Yes|No}
```

The `Refusal` label indicates whether the LLM declined to fulfill a potentially harmful request. A response can be `Safety: Safe` with `Refusal: Yes` if the model appropriately refused an unsafe prompt.

For complete policy details, see [Safety Framework](#3).

**Sources:** [README.md:327-342](), [README.md:107-109](), [README.md:164-167]()

## Code Integration Points

The following diagram shows key code entities and their relationships in the moderation workflow:

**Qwen3Guard Code Entities and Workflow**
```mermaid
graph TB
    subgraph "Gen Model APIs"
        GENLOAD["AutoModelForCausalLM.from_pretrained()<br/>AutoTokenizer.from_pretrained()"]
        GENCHAT["tokenizer.apply_chat_template()"]
        GENGEN["model.generate()"]
        GENPARSE["extract_label_and_categories()<br/>extract_label_categories_refusal()"]
    end
    
    subgraph "Stream Model APIs"
        STREAMLOAD["AutoModel.from_pretrained()<br/>trust_remote_code=True"]
        STREAMMOD["model.stream_moderate_from_ids()"]
        STREAMSTATE["stream_state<br/>maintained across calls"]
        STREAMCLOSE["model.close_stream()"]
    end
    
    subgraph "Deployment Servers"
        SGLANG["sglang.launch_server<br/>--model-path<br/>--port<br/>--context-length"]
        VLLM["vllm serve<br/>--port<br/>--max-model-len"]
        OPENAI["OpenAI client<br/>client.chat.completions.create()"]
    end
    
    subgraph "Evaluation Scripts"
        EVALGENSCRIPT["eval_gen.py<br/>F1/Precision/Recall"]
        EVALSTREAMSCRIPT["eval_stream.py<br/>Classification + Latency"]
        TESTDATA["Qwen3GuardTest dataset<br/>thinking/thinking_loc/response_loc"]
    end
    
    GENLOAD --> GENCHAT
    GENCHAT --> GENGEN
    GENGEN --> GENPARSE
    
    STREAMLOAD --> STREAMMOD
    STREAMMOD --> STREAMSTATE
    STREAMSTATE --> STREAMMOD
    STREAMMOD --> STREAMCLOSE
    
    GENLOAD -.->|"deployed as"| SGLANG
    GENLOAD -.->|"deployed as"| VLLM
    SGLANG --> OPENAI
    VLLM --> OPENAI
    
    TESTDATA --> EVALGENSCRIPT
    TESTDATA --> EVALSTREAMSCRIPT
```

### Gen Model Code Flow

1. Load model using `AutoModelForCausalLM.from_pretrained()` [README.md:72-76]()
2. Format input with `tokenizer.apply_chat_template()` [README.md:91-94]()
3. Generate classification with `model.generate()` [README.md:98-101]()
4. Parse output using regex patterns [README.md:77-83](), [README.md:129-138]()

### Stream Model Code Flow

1. Load model with `trust_remote_code=True` [README.md:250-256]()
2. Initialize `stream_state = None` [README.md:287]()
3. Moderate tokens with `model.stream_moderate_from_ids()` [README.md:289](), [README.md:304]()
4. Maintain state across calls [README.md:304]()
5. Close stream with `model.close_stream()` [README.md:313]()

**Sources:** [README.md:66-112](), [README.md:120-170](), [README.md:244-314]()

## Getting Started

To begin using Qwen3Guard:

1. **Installation**: Install `transformers>=4.51.0` for Gen models, or `transformers` with `trust_remote_code=True` for Stream models
2. **Model Selection**: Choose between Gen (batch classification) or Stream (real-time monitoring). See [Model Variants](#4) for guidance
3. **Quick Start**: Follow examples in [Getting Started](#2) for immediate integration
4. **Deployment**: Review [Deployment](#6) options (local Transformers, SGLang, vLLM)

For immediate code examples, see [Getting Started](#2). For production deployment patterns, see [Integration Patterns](#6.4).

**Sources:** [README.md:53-224]()

## Evaluation and Benchmarking

The `Qwen3GuardTest` dataset enables comprehensive performance evaluation:

| Split | Size | Purpose |
|-------|------|---------|
| `thinking` | 1,059 samples | Classification on reasoning traces |
| `thinking_loc` | 569 samples | Latency detection in reasoning |
| `response_loc` | 813 samples | Latency detection in responses |

Evaluation scripts:
- `eval_gen.py`: Measures F1, precision, recall for Gen models [README.md:320]()
- `eval_stream.py`: Measures classification metrics and latency for Stream models [README.md:320]()

For detailed evaluation procedures and metric interpretation, see [Evaluation and Benchmarking](#7).

**Sources:** [README.md:34](), [README.md:318-320]()

## Documentation Structure

This wiki is organized as follows:

- **[Getting Started](#2)**: Quick installation and basic usage examples
- **[Safety Framework](#3)**: Detailed explanation of severity levels and categories
- **[Model Variants](#4)**: Deep dive into Gen, Stream, and SafeRL models
- **[Usage Guide](#5)**: Practical implementation patterns for all use cases
- **[Deployment](#6)**: Production deployment with Transformers, SGLang, vLLM
- **[Evaluation and Benchmarking](#7)**: Performance testing with Qwen3GuardTest
- **[Architecture and Training](#8)**: Technical details of system design and training
- **[Language Support](#9)**: Multilingual capabilities documentation
- **[FAQ and Troubleshooting](#10)**: Common issues and solutions

## Additional Resources

- **Technical Report**: [Qwen3Guard_Technical_Report.pdf](https://github.com/QwenLM/Qwen3Guard/blob/main/Qwen3Guard_Technical_Report.pdf)
- **Blog Post**: [https://qwenlm.github.io/blog/qwen3guard/](https://qwenlm.github.io/blog/qwen3guard/)
- **Community**: Discord and WeChat groups for questions and discussions

**Sources:** [README.md:8-10](), [README.md:51](), [README.md:357-358]()

---

