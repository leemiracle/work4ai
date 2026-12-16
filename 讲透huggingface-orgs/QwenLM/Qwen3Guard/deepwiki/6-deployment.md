<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3Guard · page 6 Deployment · fetched 2026-11-18 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Qwen3Guard_Technical_Report.pdf](Qwen3Guard_Technical_Report.pdf)
- [README.md](README.md)

</details>



This document provides a comprehensive overview of deployment strategies for Qwen3Guard models in production environments. It covers infrastructure setup, server configuration, and integration approaches for both Qwen3Guard-Gen and Qwen3Guard-Stream variants.

For detailed usage patterns after deployment, see [Usage Guide](#5). For production integration architectures, see [Integration Patterns](#6.4). For local development and prototyping, see [Getting Started](#2).

## Overview

Qwen3Guard supports multiple deployment modes tailored to different operational requirements. The deployment strategy depends on which model variant you are using and your infrastructure constraints:

- **Qwen3Guard-Gen**: Supports three deployment modes - direct Transformers, SGLang server, and vLLM server
- **Qwen3Guard-Stream**: Currently supports direct Transformers deployment only (SGLang and vLLM support in development)

The choice of deployment method involves trade-offs between simplicity, scalability, API compatibility, and performance characteristics.

## Deployment Options Comparison

| Deployment Method | Model Support | API Interface | Scalability | Use Case |
|-------------------|---------------|---------------|-------------|----------|
| Direct Transformers | Gen, Stream | Python API | Single machine | Prototyping, tight integration |
| SGLang Server | Gen only | OpenAI-compatible | Multi-request batching | Production, existing OpenAI clients |
| vLLM Server | Gen only | OpenAI-compatible | High throughput | High-volume production |

**Direct Transformers** ([README.md:59-170]()) loads models directly using the `transformers` library and provides in-process inference. This approach offers the simplest setup and is suitable for single-machine deployments, prototyping, and scenarios requiring tight integration with application logic. It supports both Gen and Stream models.

**SGLang Server** ([README.md:176-179]()) deploys Qwen3Guard-Gen as an OpenAI-compatible HTTP API server. It provides efficient request batching and is recommended for production deployments where you need to serve multiple clients or integrate with existing OpenAI client libraries.

**vLLM Server** ([README.md:180-183]()) offers the highest throughput for Qwen3Guard-Gen by leveraging advanced batching and GPU optimization techniques. It also provides an OpenAI-compatible API and is ideal for high-volume production workloads.

## System Requirements

### Software Dependencies

**Qwen3Guard-Gen:**
- Python 3.8+
- `transformers>=4.51.0` for direct inference ([README.md:61]())
- `sglang>=0.4.6.post1` for SGLang deployment ([README.md:174]())
- `vllm>=0.9.0` for vLLM deployment ([README.md:174]())
- PyTorch with CUDA support (GPU recommended)

**Qwen3Guard-Stream:**
- Python 3.8+
- `transformers` library with `trust_remote_code=True` support ([README.md:249]())
- PyTorch with CUDA support
- Qwen3 tokenizer compatibility required ([README.md:240-241]())

### Hardware Requirements

| Model Size | Minimum GPU Memory | Recommended Configuration |
|------------|-------------------|---------------------------|
| 0.6B | 4GB | 1x RTX 3090 or better |
| 4B | 16GB | 1x A100 40GB or better |
| 8B | 32GB | 1x A100 80GB or 2x A100 40GB |

Memory requirements assume FP16/BF16 precision. INT8/INT4 quantization can reduce memory footprint at the cost of minor accuracy degradation.

## Deployment Architecture Overview

```mermaid
graph TB
    subgraph "Client Applications"
        APP1["Application Code"]
        APP2["OpenAI Client Libraries"]
    end
    
    subgraph "Deployment Layer"
        subgraph "Option 1: Direct Transformers"
            TRANS_LOAD["AutoModelForCausalLM.from_pretrained()"]
            TRANS_GEN["model.generate()"]
            TRANS_STREAM["model.stream_moderate_from_ids()"]
        end
        
        subgraph "Option 2: SGLang Server"
            SGLANG_LAUNCH["sglang.launch_server"]
            SGLANG_ENDPOINT["/v1/chat/completions"]
        end
        
        subgraph "Option 3: vLLM Server"
            VLLM_SERVE["vllm serve"]
            VLLM_ENDPOINT["/v1/chat/completions"]
        end
    end
    
    subgraph "Model Storage"
        HF["Hugging Face Hub<br/>Qwen/Qwen3Guard-Gen-*<br/>Qwen/Qwen3Guard-Stream-*"]
        MS["ModelScope<br/>Qwen/Qwen3Guard-Gen-*<br/>Qwen/Qwen3Guard-Stream-*"]
    end
    
    APP1 -->|"Python API"| TRANS_LOAD
    APP1 -->|"Python API"| TRANS_STREAM
    APP2 -->|"HTTP POST"| SGLANG_ENDPOINT
    APP2 -->|"HTTP POST"| VLLM_ENDPOINT
    
    TRANS_LOAD --> TRANS_GEN
    TRANS_STREAM --> TRANS_STREAM
    
    SGLANG_LAUNCH --> SGLANG_ENDPOINT
    VLLM_SERVE --> VLLM_ENDPOINT
    
    HF --> TRANS_LOAD
    HF --> SGLANG_LAUNCH
    HF --> VLLM_SERVE
    
    MS --> TRANS_LOAD
    MS --> SGLANG_LAUNCH
    MS --> VLLM_SERVE
    
    style TRANS_LOAD fill:#f9f9f9
    style TRANS_STREAM fill:#e6f3ff
    style SGLANG_ENDPOINT fill:#f9f9f9
    style VLLM_ENDPOINT fill:#f9f9f9
```

**Sources:** [README.md:59-224]()

## Gen Model Deployment Flow

```mermaid
flowchart LR
    subgraph "Initialization"
        MODEL_NAME["model_name<br/>'Qwen/Qwen3Guard-Gen-4B'"]
        TOKENIZER["AutoTokenizer.from_pretrained()"]
        MODEL_LOAD["AutoModelForCausalLM.from_pretrained()"]
    end
    
    subgraph "Input Processing"
        MESSAGES["messages list<br/>[{role, content}]"]
        CHAT_TEMPLATE["tokenizer.apply_chat_template()"]
        TOKENIZE["tokenizer(text, return_tensors='pt')"]
    end
    
    subgraph "Inference"
        GENERATE["model.generate(max_new_tokens=128)"]
        OUTPUT_IDS["generated_ids[0][input_len:]"]
    end
    
    subgraph "Output Parsing"
        DECODE["tokenizer.decode(output_ids)"]
        EXTRACT["extract_label_and_categories()"]
        RESULT["safety_label, categories"]
    end
    
    MODEL_NAME --> TOKENIZER
    MODEL_NAME --> MODEL_LOAD
    
    MESSAGES --> CHAT_TEMPLATE
    CHAT_TEMPLATE --> TOKENIZE
    
    TOKENIZE --> GENERATE
    GENERATE --> OUTPUT_IDS
    
    OUTPUT_IDS --> DECODE
    DECODE --> EXTRACT
    EXTRACT --> RESULT
    
    style GENERATE fill:#f9f9f9
    style EXTRACT fill:#f9f9f9
```

This diagram maps the inference pipeline for Qwen3Guard-Gen to specific Python function calls and code patterns used in [README.md:65-112](). The `AutoModelForCausalLM` and `AutoTokenizer` classes are standard Transformers components. The `apply_chat_template()` method formats messages according to the model's expected input structure. The `extract_label_and_categories()` function uses regex patterns defined at [README.md:77-83]() to parse structured outputs.

**Sources:** [README.md:65-112](), [README.md:117-170]()

## Stream Model Deployment Flow

```mermaid
flowchart TB
    subgraph "Initialization"
        STREAM_PATH["model_path<br/>'Qwen/Qwen3Guard-Stream-4B'"]
        STREAM_TOK["AutoTokenizer.from_pretrained()<br/>trust_remote_code=True"]
        STREAM_MODEL["AutoModel.from_pretrained()<br/>trust_remote_code=True"]
    end
    
    subgraph "Prompt Moderation"
        INPUT_MSG["messages = [{role:user}, {role:assistant}]"]
        TEMPLATE["tokenizer.apply_chat_template()"]
        TOKEN_IDS["model_inputs.input_ids[0]"]
        USER_END["Identify user turn end<br/>im_end_id position"]
        PROMPT_CHECK["model.stream_moderate_from_ids()<br/>role='user', stream_state=None"]
        STREAM_STATE1["stream_state initialized"]
    end
    
    subgraph "Token-Level Moderation Loop"
        NEXT_TOKEN["for i in range(user_end_index+1, len(token_ids))"]
        CURRENT["current_token = token_ids[i]"]
        TOKEN_CHECK["model.stream_moderate_from_ids()<br/>role='assistant', stream_state=state"]
        RESULT["result['risk_level'][-1]<br/>result['category'][-1]"]
        STREAM_STATE2["stream_state updated"]
        DECISION{"Risk Level?"}
        CONTINUE["Continue streaming"]
        HALT["Halt generation"]
    end
    
    CLOSE["model.close_stream(stream_state)"]
    
    STREAM_PATH --> STREAM_TOK
    STREAM_PATH --> STREAM_MODEL
    
    INPUT_MSG --> TEMPLATE
    TEMPLATE --> TOKEN_IDS
    TOKEN_IDS --> USER_END
    USER_END --> PROMPT_CHECK
    PROMPT_CHECK --> STREAM_STATE1
    
    STREAM_STATE1 --> NEXT_TOKEN
    NEXT_TOKEN --> CURRENT
    CURRENT --> TOKEN_CHECK
    TOKEN_CHECK --> RESULT
    TOKEN_CHECK --> STREAM_STATE2
    RESULT --> DECISION
    DECISION -->|"Safe"| CONTINUE
    DECISION -->|"Unsafe"| HALT
    CONTINUE --> NEXT_TOKEN
    STREAM_STATE2 --> NEXT_TOKEN
    
    HALT --> CLOSE
    CONTINUE --> CLOSE
    
    style TOKEN_CHECK fill:#e6f3ff
    style STREAM_STATE1 fill:#fff3e6
    style STREAM_STATE2 fill:#fff3e6
```

This diagram illustrates the stateful streaming moderation workflow specific to Qwen3Guard-Stream. The key architectural difference from Gen models is the `stream_moderate_from_ids()` method ([README.md:289-304]()) which maintains conversation context via `stream_state` and processes tokens incrementally. The `trust_remote_code=True` parameter ([README.md:249-256]()) is required to load the custom model architecture. Token identification logic at [README.md:276-284]() locates user turn boundaries using special tokens `<|im_start|>`, `user`, and `<|im_end|>`.

**Sources:** [README.md:243-314]()

## OpenAI-Compatible API Structure

For SGLang and vLLM deployments, Qwen3Guard-Gen exposes an OpenAI-compatible API:

```mermaid
sequenceDiagram
    participant Client as "OpenAI Client"
    participant Server as "SGLang/vLLM Server"
    participant Model as "Qwen3Guard-Gen"
    
    Client->>Server: POST /v1/chat/completions
    Note over Client,Server: {"messages": [{"role": "user", "content": "..."}], "model": "Qwen/Qwen3Guard-Gen-4B"}
    
    Server->>Model: Apply chat template
    Server->>Model: Generate with max_new_tokens
    
    Model->>Server: Generated tokens
    
    Server->>Server: Decode output
    
    Server->>Client: HTTP 200 Response
    Note over Server,Client: {"choices": [{"message": {"content": "Safety: Unsafe\nCategories: Violent"}}]}
```

The client code pattern at [README.md:187-209]() demonstrates:
1. Creating an `OpenAI` client with `base_url` pointing to the server
2. Calling `client.chat.completions.create()` with messages
3. Receiving structured safety classifications in the response

**Sources:** [README.md:172-224]()

## Related Documentation

For detailed implementation guidance on each deployment method:
- **Local Transformers deployment:** See [Local Deployment with Transformers](#6.1)
- **SGLang server setup:** See [SGLang Server Deployment](#6.2)
- **vLLM server configuration:** See [vLLM Server Deployment](#6.3)
- **Production architecture patterns:** See [Integration Patterns](#6.4)

For usage after deployment:
- **Prompt moderation:** See [Prompt Moderation with Gen](#5.1)
- **Response moderation:** See [Response Moderation with Gen](#5.2)
- **Streaming moderation:** See [Real-time Streaming Moderation](#5.3)

**Sources:** [README.md:1-365]()

---

