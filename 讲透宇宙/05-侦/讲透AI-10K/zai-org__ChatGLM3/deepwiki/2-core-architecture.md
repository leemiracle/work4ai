<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM3 · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [basic_demo/cli_demo.py](basic_demo/cli_demo.py)
- [composite_demo/client.py](composite_demo/client.py)
- [openai_api_demo/api_server.py](openai_api_demo/api_server.py)

</details>



This document explains the fundamental architecture of ChatGLM3, focusing on the core model and tokenizer components that serve as the foundation for all other system functionality. It covers model loading patterns, tokenization mechanisms, and the primary interaction methods that enable chat, tool usage, and code interpretation capabilities.

For information about specific API implementations, see [API Server and Client Systems](#3). For details about fine-tuning workflows, see [Fine-tuning and Model Customization](#4). For user-facing applications, see [Demo Applications and User Interfaces](#5).

## Foundation Components

The ChatGLM3 architecture is built around two primary components that form the core of all system interactions: the language model and the tokenizer. These components are consistently initialized across all applications in the codebase.

```mermaid
graph TB
    subgraph "Model Variants"
        BASE["ChatGLM3-6B-Base<br/>Pre-trained foundation"]
        CHAT["ChatGLM3-6B<br/>Instruction-tuned"]
        LONG32["ChatGLM3-6B-32K<br/>Extended context"]
        LONG128["ChatGLM3-6B-128K<br/>Long context"]
    end
    
    subgraph "Loading Methods"
        STANDARD["AutoModel.from_pretrained()"]
        QUANTIZED["model.quantize(4)"]
        PEFT_LOAD["AutoPeftModelForCausalLM"]
        CPU_LOAD["model.float()"]
    end
    
    subgraph "Tokenizer System"
        TOKENIZER["AutoTokenizer.from_pretrained()"]
        BUILD_INPUT["tokenizer.build_chat_input()"]
        SPECIAL_TOKENS["Special tokens:<br/><|system|>, <|user|>, <|assistant|>"]
    end
    
    BASE --> STANDARD
    CHAT --> STANDARD
    LONG32 --> STANDARD
    LONG128 --> STANDARD
    
    STANDARD --> QUANTIZED
    STANDARD --> CPU_LOAD
    STANDARD --> PEFT_LOAD
    
    TOKENIZER --> BUILD_INPUT
    TOKENIZER --> SPECIAL_TOKENS
    
    BUILD_INPUT --> STANDARD
```

**Sources:** [basic_demo/cli_demo.py:8-9](), [openai_api_demo/api_server.py:531-532](), [composite_demo/client.py:128](), [README.md:66-73]()

## Model Loading Architecture

The model loading system supports multiple configurations and deployment scenarios through a consistent initialization pattern. All applications in the codebase follow the same fundamental approach while allowing for deployment-specific customizations.

### Standard Loading Pattern

```mermaid
graph LR
    ENV_VARS["Environment Variables<br/>MODEL_PATH<br/>TOKENIZER_PATH"] --> PATHS["Path Resolution"]
    PATHS --> TOKEN_INIT["AutoTokenizer.from_pretrained()"]
    PATHS --> MODEL_INIT["AutoModel.from_pretrained()"]
    
    TOKEN_INIT --> TRUST["trust_remote_code=True"]
    MODEL_INIT --> TRUST
    MODEL_INIT --> DEVICE["device_map='auto'"]
    MODEL_INIT --> EVAL["model.eval()"]
    
    EVAL --> READY["Ready for Inference"]
```

The core loading pattern is implemented identically across applications:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `MODEL_PATH` | Environment variable or default `'THUDM/chatglm3-6b'` | Specifies model location |
| `TOKENIZER_PATH` | Environment variable or MODEL_PATH | Tokenizer location |
| `trust_remote_code=True` | Required parameter | Enables custom model code |
| `device_map="auto"` | Automatic device placement | Handles multi-GPU scenarios |
| `.eval()` | Evaluation mode | Disables training behaviors |

**Sources:** [basic_demo/cli_demo.py:5-9](), [openai_api_demo/api_server.py:54-55,531-532](), [composite_demo/client.py:18-21,151]()

### Specialized Loading Configurations

```mermaid
graph TB
    subgraph "Quantization Loading"
        QUANT_LOAD["AutoModel.from_pretrained()"]
        QUANT_LOAD --> QUANTIZE["model.quantize(4)"]
        QUANTIZE --> CUDA["model.cuda()"]
    end
    
    subgraph "P-Tuning Loading"
        PT_CHECK["PT_PATH checkpoint"]
        PT_CHECK --> CONFIG["AutoConfig with pre_seq_len"]
        CONFIG --> PT_MODEL["AutoModel with config"]
        PT_MODEL --> PREFIX_LOAD["Load prefix_encoder weights"]
    end
    
    subgraph "CPU Loading"
        CPU_MODEL["AutoModel.from_pretrained()"]
        CPU_MODEL --> FLOAT["model.float()"]
    end
    
    subgraph "Multi-GPU Loading"
        MULTI_MODEL["AutoModel.from_pretrained()"]
        MULTI_MODEL --> ACCELERATE["device_map='auto'"]
        ACCELERATE --> AUTO_SPLIT["Automatic model sharding"]
    end
```

**Sources:** [composite_demo/client.py:130-153](), [README.md:310-311,320-321,341-342]()

## Tokenizer System Architecture

The tokenizer system handles conversation formatting and special token management, providing the interface between natural language inputs and model tokens.

```mermaid
graph TB
    subgraph "Tokenizer Initialization"
        TOKEN_PATH["TOKENIZER_PATH"]
        TOKEN_PATH --> AUTO_TOK["AutoTokenizer.from_pretrained()"]
        AUTO_TOK --> TRUST_TOK["trust_remote_code=True"]
    end
    
    subgraph "Core Methods"
        BUILD_CHAT["build_chat_input()"]
        DECODE["decode()"]
        GET_CMD["get_command()"]
        EOS_ID["eos_token_id"]
    end
    
    subgraph "Special Tokens"
        SYSTEM["<|system|>"]
        USER["<|user|>"] 
        ASSISTANT["<|assistant|>"]
        OBSERVATION["<|observation|>"]
        TOOL_CALL["Tool call formatting"]
    end
    
    TRUST_TOK --> BUILD_CHAT
    TRUST_TOK --> DECODE
    TRUST_TOK --> GET_CMD
    TRUST_TOK --> EOS_ID
    
    BUILD_CHAT --> SYSTEM
    BUILD_CHAT --> USER
    BUILD_CHAT --> ASSISTANT
    GET_CMD --> USER
    GET_CMD --> OBSERVATION
```

### Conversation Input Processing

The `build_chat_input()` method transforms conversation history into model inputs:

```mermaid
graph LR
    QUERY["User Query"] --> BUILD["build_chat_input()"]
    HISTORY["Conversation History"] --> BUILD
    ROLE["Role Assignment"] --> BUILD
    
    BUILD --> INPUT_IDS["input_ids"]
    BUILD --> ATTENTION["attention_mask"]
    BUILD --> POSITION["position_ids"]
    
    INPUT_IDS --> DEVICE["to(device)"]
    ATTENTION --> DEVICE
    POSITION --> DEVICE
```

**Sources:** [composite_demo/client.py:84,86](), [composite_demo/client.py:70-71]()

## Core Interaction Patterns

ChatGLM3 provides four primary interaction methods that serve different use cases across the system architecture.

### Interaction Method Overview

```mermaid
graph TB
    subgraph "High-Level Methods"
        CHAT["model.chat()"]
        STREAM_CHAT["model.stream_chat()"]
    end
    
    subgraph "Low-Level Methods"
        GENERATE["model.generate()"]
        STREAM_GEN["model.stream_generate()"]
    end
    
    subgraph "Parameters"
        TEMP["temperature"]
        TOP_P["top_p"]
        MAX_TOKENS["max_new_tokens"]
        REP_PEN["repetition_penalty"]
    end
    
    CHAT --> GENERATE
    STREAM_CHAT --> STREAM_GEN
    
    TEMP --> CHAT
    TEMP --> STREAM_CHAT
    TOP_P --> CHAT
    TOP_P --> STREAM_CHAT
    MAX_TOKENS --> CHAT
    MAX_TOKENS --> STREAM_CHAT
    REP_PEN --> CHAT
    REP_PEN --> STREAM_CHAT
```

### Stream Chat Implementation

The streaming interface provides real-time token generation with conversation state management:

```mermaid
graph TB
    QUERY["User Query"] --> BUILD_INPUT["tokenizer.build_chat_input()"]
    HISTORY["History State"] --> BUILD_INPUT
    BUILD_INPUT --> INPUTS["Model Inputs"]
    
    INPUTS --> STREAM_GEN["model.stream_generate()"]
    PAST_KV["past_key_values"] --> STREAM_GEN
    
    STREAM_GEN --> DECODE_LOOP["Token Decode Loop"]
    DECODE_LOOP --> RESPONSE["Incremental Response"]
    DECODE_LOOP --> NEW_HISTORY["Updated History"]
    DECODE_LOOP --> NEW_KV["Updated past_key_values"]
    
    EOS_CHECK{"EOS Token?"} --> DECODE_LOOP
    EOS_CHECK -->|Yes| COMPLETE["Generation Complete"]
    EOS_CHECK -->|No| CONTINUE["Continue Generation"]
    CONTINUE --> DECODE_LOOP
```

**Sources:** [basic_demo/cli_demo.py:43-46](), [composite_demo/client.py:110-112,115-116]()

### Generation Parameter Control

| Parameter | Purpose | Default Range | Usage Context |
|-----------|---------|---------------|---------------|
| `temperature` | Controls randomness | 0.01-1.0 | All generation methods |
| `top_p` | Nucleus sampling threshold | 0.1-1.0 | All generation methods |
| `max_new_tokens` | Maximum tokens to generate | 256-8192 | Token limit control |
| `repetition_penalty` | Reduces repetition | 1.0-1.2 | Quality improvement |
| `do_sample` | Enable sampling | True/False | Deterministic vs random |

**Sources:** [composite_demo/client.py:72-81](), [basic_demo/cli_demo.py:43-44]()

## System Integration Architecture

The core model and tokenizer components are integrated consistently across all system applications, forming a shared foundation that enables different interaction modes.

### Application Integration Pattern

```mermaid
graph TB
    subgraph "Core Components"
        MODEL_CORE["AutoModel + AutoTokenizer"]
    end
    
    subgraph "Application Layer"
        CLI["CLI Demo<br/>cli_demo.py"]
        API["API Server<br/>api_server.py"]
        COMPOSITE["Composite Demo<br/>client.py"]
        WEB["Web Demos<br/>gradio/streamlit"]
    end
    
    subgraph "Interaction Methods"
        CHAT_METHOD["chat()"]
        STREAM_METHOD["stream_chat()"]
        GEN_METHOD["generate()"]
    end
    
    MODEL_CORE --> CLI
    MODEL_CORE --> API
    MODEL_CORE --> COMPOSITE
    MODEL_CORE --> WEB
    
    CLI --> STREAM_METHOD
    API --> CHAT_METHOD
    API --> STREAM_METHOD
    COMPOSITE --> STREAM_METHOD
    WEB --> CHAT_METHOD
    WEB --> STREAM_METHOD
```

### Initialization Consistency

All applications follow a consistent initialization pattern that ensures compatibility and shared behavior:

| Application | Model Loading | Tokenizer Loading | Device Placement |
|-------------|---------------|-------------------|------------------|
| `cli_demo.py` | `AutoModel.from_pretrained()` | `AutoTokenizer.from_pretrained()` | `device_map="auto"` |
| `api_server.py` | `AutoModel.from_pretrained()` | `AutoTokenizer.from_pretrained()` | `device_map="auto"` |
| `client.py` | `AutoModel.from_pretrained()` | `AutoTokenizer.from_pretrained()` | `device_map="auto"` |

This consistency enables:
- Uniform model behavior across applications
- Shared configuration management via environment variables
- Compatible conversation state handling
- Consistent special token processing

**Sources:** [basic_demo/cli_demo.py:8-9](), [openai_api_demo/api_server.py:531-532](), [composite_demo/client.py:128,151]()

---

