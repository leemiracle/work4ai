<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwenlm.github.io · page 2 Core Model Families · fetched 2026-11-18 -->

# Core Model Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/blog/qwen1.5/index.md](content/blog/qwen1.5/index.md)
- [content/blog/qwen1.5/index.zh.md](content/blog/qwen1.5/index.zh.md)
- [content/blog/qwen2.5-coder/index.md](content/blog/qwen2.5-coder/index.md)
- [content/blog/qwen2.5-coder/index.zh.md](content/blog/qwen2.5-coder/index.zh.md)
- [content/blog/qwen2.5-llm/cases/1_1.json](content/blog/qwen2.5-llm/cases/1_1.json)
- [content/blog/qwen2.5-llm/cases/1_2.json](content/blog/qwen2.5-llm/cases/1_2.json)
- [content/blog/qwen2.5-llm/cases/1_3.json](content/blog/qwen2.5-llm/cases/1_3.json)
- [content/blog/qwen2.5-llm/index.md](content/blog/qwen2.5-llm/index.md)
- [content/blog/qwen2.5-llm/index.zh.md](content/blog/qwen2.5-llm/index.zh.md)
- [content/blog/qwen2.5-math/index.md](content/blog/qwen2.5-math/index.md)
- [content/blog/qwen2.5-math/index.zh.md](content/blog/qwen2.5-math/index.zh.md)
- [content/blog/qwen2.5/index.md](content/blog/qwen2.5/index.md)
- [content/blog/qwen2.5/index.zh.md](content/blog/qwen2.5/index.zh.md)

</details>



This document provides a comprehensive overview of the main Qwen model series and their evolution, covering technical specifications, capabilities, and architectural relationships between different model families. It focuses on the three primary generations: Qwen1.5, Qwen2.5, and Qwen3, along with their specialized variants.

For information about specialized domain models (vision, audio, code, math), see [Specialized Model Variants](#3). For technical implementation details and training methodologies, see [Technical Architecture](#4). For deployment and integration guidance, see [Deployment and Integration](#5).

## Model Family Evolution

The Qwen model families represent a progressive evolution in large language model capabilities, with each generation introducing significant architectural and performance improvements.

```mermaid
graph TB
    subgraph "Qwen1.5 Series"
        Qwen15Base["Qwen1.5-Base<br/>0.5B - 110B"]
        Qwen15Chat["Qwen1.5-Chat<br/>Instruction Tuned"]
        Qwen15MoE["Qwen1.5-MoE<br/>A2.7B"]
    end
    
    subgraph "Qwen2.5 Family"
        Qwen25Base["Qwen2.5-Base<br/>0.5B - 72B"]
        Qwen25Chat["Qwen2.5-Instruct<br/>Chat Models"]
        Qwen25Coder["Qwen2.5-Coder<br/>1.5B, 7B, 32B"]
        Qwen25Math["Qwen2.5-Math<br/>1.5B, 7B, 72B"]
    end
    
    subgraph "Qwen3 Generation"
        Qwen3Base["Qwen3-Base<br/>Next Generation"]
        Qwen3Thinking["Qwen3-Thinking<br/>Hybrid Reasoning"]
        Qwen3Advanced["Advanced Variants<br/>Future Models"]
    end
    
    subgraph "API Services"
        QwenPlus["qwen-plus-latest<br/>Flagship Model"]
        QwenTurbo["qwen-turbo-latest<br/>Balanced Performance"]
    end
    
    Qwen15Base --> Qwen25Base
    Qwen15Chat --> Qwen25Chat
    Qwen15MoE --> Qwen25Base
    
    Qwen25Base --> Qwen3Base
    Qwen25Chat --> Qwen3Thinking
    Qwen25Coder --> Qwen3Advanced
    Qwen25Math --> Qwen3Advanced
    
    Qwen25Chat --> QwenPlus
    Qwen25Chat --> QwenTurbo
    
    style Qwen3Base fill:#e1f5fe
    style Qwen3Thinking fill:#f3e5f5
    style QwenPlus fill:#fff3e0
```

**Sources:** [content/blog/qwen1.5/index.md:47-51](), [content/blog/qwen2.5/index.md:60-65](), [content/blog/qwen2.5-llm/index.md:49-54]()

## Qwen1.5 Series Architecture

The Qwen1.5 series marked the transition to native HuggingFace integration and established the foundation for subsequent model families. It introduced standardized model configurations and deployment patterns that became core to the Qwen ecosystem.

```mermaid
graph LR
    subgraph "Model Sizes"
        Q15_05B["Qwen1.5-0.5B<br/>0.49B params"]
        Q15_18B["Qwen1.5-1.8B<br/>1.54B params"]
        Q15_4B["Qwen1.5-4B<br/>3.09B params"]
        Q15_7B["Qwen1.5-7B<br/>7.61B params"]
        Q15_14B["Qwen1.5-14B<br/>14.7B params"]
        Q15_32B["Qwen1.5-32B<br/>32.5B params"]
        Q15_72B["Qwen1.5-72B<br/>72.7B params"]
        Q15_110B["Qwen1.5-110B<br/>110B params"]
        Q15_MoE["Qwen1.5-MoE<br/>A2.7B activated"]
    end
    
    subgraph "Integration Points"
        AutoModel["AutoModelForCausalLM<br/>from_pretrained()"]
        Tokenizer["AutoTokenizer<br/>apply_chat_template()"]
        ConfigJSON["config.json<br/>max_position_embedding"]
        ChatTemplate["tokenizer_config.json<br/>chat_template"]
    end
    
    subgraph "Quantization Formats"
        GPTQ["GPTQ<br/>Int4/Int8"]
        AWQ["AWQ<br/>AutoAWQ"]
        GGUF["GGUF<br/>llama.cpp"]
    end
    
    Q15_7B --> AutoModel
    Q15_72B --> AutoModel
    AutoModel --> Tokenizer
    Tokenizer --> ChatTemplate
    AutoModel --> ConfigJSON
    
    Q15_7B --> GPTQ
    Q15_14B --> AWQ
    Q15_32B --> GGUF
```

**Technical Specifications:**

| Model | Parameters | Context Length | Architecture | License |
|-------|------------|----------------|--------------|---------|
| Qwen1.5-0.5B | 0.49B | 32K | Dense Transformer | Apache 2.0 |
| Qwen1.5-7B | 7.61B | 32K | Dense Transformer | Apache 2.0 |
| Qwen1.5-72B | 72.7B | 32K | Dense Transformer | Apache 2.0 |
| Qwen1.5-MoE | 14.3B total, 2.7B active | 32K | Mixture of Experts | Apache 2.0 |

**Key Features:**
- Native `transformers>=4.37.0` support without `trust_remote_code`
- Unified 32K token context length across all sizes
- Multiple quantization formats for deployment optimization
- Standardized chat template system via `tokenizer.apply_chat_template()`

**Sources:** [content/blog/qwen1.5/index.md:51-57](), [content/blog/qwen1.5/index.md:658-705]()

## Qwen2.5 Family Architecture

The Qwen2.5 family represents a significant advancement with expanded model sizes, enhanced capabilities, and specialized domain variants. It introduces new model scales and architectural improvements while maintaining backward compatibility.

```mermaid
graph TB
    subgraph "Core Language Models"
        Q25_05B["Qwen2.5-0.5B<br/>0.49B params<br/>32K context"]
        Q25_15B["Qwen2.5-1.5B<br/>1.54B params<br/>32K context"]
        Q25_3B["Qwen2.5-3B<br/>3.09B params<br/>32K context"]
        Q25_7B["Qwen2.5-7B<br/>7.61B params<br/>128K context"]
        Q25_14B["Qwen2.5-14B<br/>14.7B params<br/>128K context"]
        Q25_32B["Qwen2.5-32B<br/>32.5B params<br/>128K context"]
        Q25_72B["Qwen2.5-72B<br/>72.7B params<br/>128K context"]
    end
    
    subgraph "Specialized Variants"
        CoderBase["Qwen2.5-Coder-Base<br/>1.5B, 7B, 32B"]
        CoderInstruct["Qwen2.5-Coder-Instruct<br/>5.5T code tokens"]
        MathBase["Qwen2.5-Math-Base<br/>1.5B, 7B, 72B"]
        MathInstruct["Qwen2.5-Math-Instruct<br/>CoT + TIR support"]
        MathRM["Qwen2.5-Math-RM-72B<br/>Reward Model"]
    end
    
    subgraph "API Models"
        QwenPlusAPI["qwen-plus-latest<br/>Flagship Performance"]
        QwenTurboAPI["qwen-turbo-latest<br/>Balanced Speed/Quality"]
    end
    
    Q25_72B --> CoderBase
    Q25_72B --> MathBase
    CoderBase --> CoderInstruct
    MathBase --> MathInstruct
    MathBase --> MathRM
    
    Q25_72B --> QwenPlusAPI
    Q25_32B --> QwenTurboAPI
    
    style CoderInstruct fill:#e8f5e8
    style MathInstruct fill:#fff0f0
    style QwenPlusAPI fill:#f0f8ff
```

**Enhanced Capabilities Matrix:**

| Feature | Qwen1.5 | Qwen2.5 | Improvement |
|---------|---------|---------|-------------|
| Training Data | 7T tokens | 18T tokens | 2.6x increase |
| Context Length | 32K | 32K-128K | Variable by size |
| MMLU Score (72B) | 77.5 | 86.1 | +8.6 points |
| Math Score (72B) | 34.1 | 83.1 | +49 points |
| Code Score (72B) | 41.5 | 86.6 | +45.1 points |
| JSON Generation | Basic | Structured | Enhanced reliability |
| Long Text | 1K tokens | 8K tokens | 8x generation length |

**Architectural Improvements:**
- Variable context lengths optimized per model size
- Enhanced structured data understanding
- Improved multilingual support (29+ languages)
- Better system prompt resilience
- Advanced role-play capabilities

**Sources:** [content/blog/qwen2.5-llm/index.md:69-82](), [content/blog/qwen2.5-llm/index.md:51-67](), [content/blog/qwen2.5-coder/index.md:48-57]()

## Model Access and Distribution

The Qwen model families are distributed through multiple channels, each optimized for different use cases and deployment scenarios.

```mermaid
graph LR
    subgraph "Code Repositories"
        GitHubQwen["QwenLM/Qwen1.5<br/>github.com"]
        GitHubQwen25["QwenLM/Qwen2.5<br/>github.com"]
        GitHubCoder["QwenLM/Qwen2.5-Coder<br/>github.com"]
    end
    
    subgraph "Model Hubs"
        HuggingFace["Qwen/*<br/>huggingface.co"]
        ModelScope["qwen/*<br/>modelscope.cn"]
    end
    
    subgraph "API Services"
        DashScope["DashScope<br/>dashscope.aliyuncs.com"]
        ModelStudio["Model Studio<br/>Alibaba Cloud"]
        TogetherAI["together.ai<br/>Global Access"]
    end
    
    subgraph "Deployment Frameworks"
        vLLM["vLLM>=0.3.0<br/>openai.api_server"]
        SGLang["SGLang>=0.1.11<br/>sglang.launch_server"]
        Ollama["ollama run qwen<br/>Local Deployment"]
        LlamaCpp["llama.cpp<br/>main -m qwen*.gguf"]
    end
    
    GitHubQwen --> HuggingFace
    GitHubQwen25 --> ModelScope
    HuggingFace --> vLLM
    ModelScope --> SGLang
    
    DashScope --> ModelStudio
    HuggingFace --> TogetherAI
    
    vLLM --> Ollama
    SGLang --> LlamaCpp
    
    style DashScope fill:#e8f5e8
    style vLLM fill:#fff0f0
    style Ollama fill:#f0f8ff
```

**API Model Specifications:**

| Model | Endpoint | Context | Input Price | Output Price | Use Case |
|-------|----------|---------|-------------|--------------|----------|
| qwen-plus-latest | dashscope.aliyuncs.com | 128K | ¥0.0008/1K | ¥0.002/1K | Complex reasoning |
| qwen-turbo-latest | dashscope.aliyuncs.com | 128K | ¥0.0003/1K | ¥0.0006/1K | Real-time applications |
| qwen-vl-max-latest | dashscope.aliyuncs.com | 128K | ¥0.02/1K | ¥0.02/1K | Multimodal tasks |

**Integration Code Patterns:**

```python
# Native HuggingFace Integration (Qwen1.5+)
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen2.5-7B-Instruct", 
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-7B-Instruct")

# Chat Template Usage
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Tell me about large language models."}
]
text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
```

**Sources:** [content/blog/qwen1.5/index.md:53-56](), [content/blog/qwen2.5/index.md:99-135](), [content/blog/qwen1.5/index.md:707-743]()

## Performance Benchmarks and Capabilities

The evolution from Qwen1.5 to Qwen2.5 demonstrates substantial improvements across multiple domains, with specialized variants achieving state-of-the-art performance in their respective areas.

**Benchmark Progression:**

| Benchmark | Qwen1.5-72B | Qwen2.5-72B | Improvement |
|-----------|-------------|-------------|-------------|
| MMLU | 77.5 | 86.1 | +8.6 |
| BBH | 65.5 | 86.3 | +20.8 |
| MATH | 34.1 | 83.1 | +49.0 |
| HumanEval | 41.5 | 86.6 | +45.1 |
| MBPP | 53.4 | 88.2 | +34.8 |
| Arena-Hard | 48.1 | 81.2 | +33.1 |

**Specialized Model Performance:**

```mermaid
graph TB
    subgraph "Code Generation (Qwen2.5-Coder)"
        HumanEval["HumanEval: 86.6<br/>7B Instruct"]
        MBPP["MBPP: 88.2<br/>7B Instruct"]
        MultiPL["MultiPL-E: 75.1<br/>40+ languages"]
        LiveCode["LiveCodeBench: 55.5<br/>Real-world tasks"]
    end
    
    subgraph "Mathematical Reasoning (Qwen2.5-Math)"
        MathBench["MATH: 87.8<br/>72B TIR mode"]
        GSM8K["GSM8K: 95.8<br/>72B Instruct"]
        AIME["AIME 2024: 20/30<br/>72B TIR RM@256"]
        CollegeMath["CollegeMath: 83.1<br/>72B performance"]
    end
    
    subgraph "Multilingual Capabilities"
        Multi29["29+ Languages<br/>Native support"]
        ChineseEval["Chinese benchmarks<br/>CMMLU, C-Eval"]
        Translation["Translation tasks<br/>Flores-101"]
        MultiModal["Cross-modal understanding<br/>Text + structured data"]
    end
    
    HumanEval --> MultiPL
    MBPP --> LiveCode
    MathBench --> GSM8K
    AIME --> CollegeMath
    Multi29 --> ChineseEval
    Translation --> MultiModal
```

**Sources:** [content/blog/qwen2.5-llm/index.md:285-305](), [content/blog/qwen2.5-coder/index.md:70-93](), [content/blog/qwen2.5-math/index.md:99-116]()

---

