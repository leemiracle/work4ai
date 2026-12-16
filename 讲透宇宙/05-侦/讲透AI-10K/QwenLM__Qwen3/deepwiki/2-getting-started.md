<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3 · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/training/verl.po](docs/locales/zh_CN/LC_MESSAGES/training/verl.po)
- [docs/source/getting_started/quickstart.md](docs/source/getting_started/quickstart.md)

</details>



This document provides essential quick start guides and basic usage examples to help you begin using Qwen3 models. It covers the three main model variants, local usage with Transformers, API serving setup, and key concepts like thinking modes and function calling.

For more detailed demo applications and function calling examples, see [Demo Applications and Basic Usage](#2.1). For production deployment scenarios, see [Deployment and Serving](#5).

## Model Variants Overview

Qwen3 comes in three distinct variants, each optimized for different use cases:

### Qwen3 Model Architecture

```mermaid
graph TB
    subgraph "Qwen3 Model Family"
        QWEN3_BASE[Qwen3-8B<br/>Base Model] --> HYBRID[Qwen3 Hybrid Mode<br/>enable_thinking parameter]
        QWEN3_235B[Qwen3-235B-A22B] --> INSTRUCT_2507[Qwen3-235B-A22B-Instruct-2507<br/>Non-thinking Only]
        QWEN3_235B --> THINKING_2507[Qwen3-235B-A22B-Thinking-2507<br/>Thinking Only]
    end
    
    subgraph "Thinking Modes"
        NO_THINK[Non-thinking Mode<br/>Direct responses]
        THINK_MODE[Thinking Mode<br/>Reasoning with think blocks]
        ADAPTIVE[Adaptive Mode<br/>Switches based on complexity]
    end
    
    subgraph "Usage Patterns"
        DIRECT[AutoModelForCausalLM.from_pretrained]
        API_SERVE[vLLM/SGLang API Server]
        TRANSFORMERS[Transformers Pipeline]
    end
    
    INSTRUCT_2507 --> NO_THINK
    THINKING_2507 --> THINK_MODE
    HYBRID --> ADAPTIVE
    HYBRID --> NO_THINK
    HYBRID --> THINK_MODE
    
    NO_THINK --> DIRECT
    THINK_MODE --> DIRECT
    ADAPTIVE --> DIRECT
    
    NO_THINK --> API_SERVE
    THINK_MODE --> API_SERVE
    ADAPTIVE --> API_SERVE
```

**Sources:** [docs/source/getting_started/quickstart.md:17-228]()

| Model Variant | Thinking Support | Use Case | Key Features |
|---------------|-----------------|----------|-------------|
| Qwen3-Instruct-2507 | Non-thinking only | Fast inference, production APIs | No `` blocks, optimized responses |
| Qwen3-Thinking-2507 | Thinking only | Complex reasoning tasks | Always generates reasoning blocks |
| Qwen3 (Hybrid) | Both modes | Flexible applications | Switches between modes via `enable_thinking` |

## Quick Start with Transformers

### Installation Requirements

- `transformers>=4.51.0`
- Python 3.10 or higher
- PyTorch 2.6 or higher

### Basic Model Loading Pattern

```mermaid
flowchart LR
    START["User Input"] --> TOKENIZER["AutoTokenizer.from_pretrained()"]
    TOKENIZER --> TEMPLATE["apply_chat_template()"]
    TEMPLATE --> MODEL["AutoModelForCausalLM.from_pretrained()"]
    MODEL --> GENERATE["model.generate()"]
    GENERATE --> DECODE["tokenizer.decode()"]
    DECODE --> PARSE["Parse thinking content"]
    PARSE --> OUTPUT["Final response"]
    
    subgraph "Model Variants"
        INSTRUCT["Qwen3-Instruct-2507"]
        THINKING["Qwen3-Thinking-2507"] 
        HYBRID["Qwen3-8B"]
    end
    
    MODEL --> INSTRUCT
    MODEL --> THINKING
    MODEL --> HYBRID
```

**Sources:** [docs/source/getting_started/quickstart.md:27-62, 89-133, 151-198]()

### Thinking Content Parsing

All Qwen3 models that support thinking mode use a consistent token-based parsing approach:

```mermaid
graph TD
    TOKENS["Generated Token IDs"] --> SEARCH["Search for token 151668<br/>(closing </think> tag)"]
    SEARCH --> FOUND{Token Found?}
    FOUND -->|Yes| SPLIT["Split at </think> position"]
    FOUND -->|No| NO_THINK["No thinking content"]
    SPLIT --> THINK_PART["Thinking content<br/>(before </think>)"]
    SPLIT --> RESPONSE_PART["Response content<br/>(after </think>)"]
    THINK_PART --> DECODE_THINK["tokenizer.decode(thinking_ids)"]
    RESPONSE_PART --> DECODE_RESP["tokenizer.decode(response_ids)"]
```

**Sources:** [docs/source/getting_started/quickstart.md:121-133, 186-198]()

## API Serving Setup

### Server Configuration

Qwen3 models can be served via OpenAI-compatible APIs using either SGLang or vLLM:

```mermaid
graph TB
    subgraph "Serving Frameworks"
        SGLANG["SGLang Server<br/>sglang.launch_server"]
        VLLM["vLLM Server<br/>vllm serve"]
    end
    
    subgraph "Model-Specific Parameters"
        INSTRUCT_PARAMS["Qwen3-Instruct-2507<br/>No special reasoning params"]
        THINKING_PARAMS["Qwen3-Thinking-2507<br/>--reasoning-parser deepseek_r1"]
        HYBRID_PARAMS["Qwen3 Hybrid<br/>--reasoning-parser qwen3"]
    end
    
    subgraph "API Endpoints"
        CHAT_API["/v1/chat/completions<br/>OpenAI Compatible"]
    end
    
    SGLANG --> INSTRUCT_PARAMS
    SGLANG --> THINKING_PARAMS  
    SGLANG --> HYBRID_PARAMS
    VLLM --> INSTRUCT_PARAMS
    VLLM --> THINKING_PARAMS
    VLLM --> HYBRID_PARAMS
    
    INSTRUCT_PARAMS --> CHAT_API
    THINKING_PARAMS --> CHAT_API
    HYBRID_PARAMS --> CHAT_API
```

**Sources:** [docs/source/getting_started/quickstart.md:258-324]()

### API Parameter Configuration

| Parameter | Qwen3-Instruct-2507 | Qwen3-Thinking-2507 | Qwen3 Hybrid |
|-----------|-------------------|---------------------|-------------|
| `temperature` | 0.7 | 0.6 | 0.6 (thinking), 0.7 (non-thinking) |
| `top_p` | 0.8 | 0.95 | 0.95 (thinking), 0.8 (non-thinking) |
| `top_k` | 20 | 20 | 20 |
| `max_tokens` | 16384 | 32768 | 32768 (thinking), 8192 (non-thinking) |

**Sources:** [docs/source/getting_started/quickstart.md:350-566]()

## Key Concepts

### Thinking Budget Control

Qwen3 supports thinking budget control to limit reasoning token usage:

```mermaid
flowchart TD
    INPUT["User prompt"] --> FIRST_GEN["First generation<br/>(up to budget limit)"]
    FIRST_GEN --> CHECK_END{Generation<br/>ended?}
    CHECK_END -->|Yes| PARSE["Parse final output"]
    CHECK_END -->|No| CHECK_THINK{Thinking<br/>finished?}
    CHECK_THINK -->|Yes| SECOND_GEN["Continue generation"]
    CHECK_THINK -->|No| EARLY_STOP["Add early stopping prompt<br/>'limited time by user'"]
    EARLY_STOP --> SECOND_GEN
    SECOND_GEN --> PARSE
    PARSE --> OUTPUT["Final response"]
```

**Sources:** [docs/source/getting_started/quickstart.md:574-677]()

The thinking budget implementation uses token ID `151668` (the `</think>` closing tag) and `151645` (the `<|im_end|>` token) for parsing logic.

### Mode Switching Mechanisms

Qwen3 hybrid models support two switching approaches:

| Switch Type | Implementation | Code Location |
|-------------|----------------|---------------|
| Hard Switch | `enable_thinking=False` in `apply_chat_template()` | [docs/source/getting_started/quickstart.md:175, 211]() |
| Soft Switch | `/think` or `/no_think` in user messages | [docs/source/getting_started/quickstart.md:217-219]() |
| API Switch | `chat_template_kwargs: {"enable_thinking": false}` | [docs/source/getting_started/quickstart.md:529, 561]() |

## Model Hub Locations

Qwen3 models are available from multiple sources:

- **Hugging Face**: [Qwen3 collection](https://huggingface.co/collections/Qwen/qwen3-67dd247413f0e2e4f653967f)
- **ModelScope**: [Qwen3 collection](https://www.modelscope.cn/collections/Qwen3-9743180bdc6b48)

For ModelScope usage, simply replace the import statement: `from modelscope import AutoModelForCausalLM, AutoTokenizer`

**Sources:** [docs/source/getting_started/quickstart.md:6-7, 234-244]()

## Next Steps

After completing this quick start:

- Explore [Demo Applications and Basic Usage](#2.1) for concrete examples and function calling
- Review [Model Architecture and Core Concepts](#3) for deeper understanding of tokenization and chat templates  
- Check [Deployment and Serving](#5) for production deployment scenarios
- See [Framework Integration and Applications](#7) for building applications with Qwen3

**Sources:** [docs/source/getting_started/quickstart.md:678-682]()

---

