<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM3 · page 1 ChatGLM3 Overview · fetched 2026-11-19 -->

# ChatGLM3 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PROMPT.md](PROMPT.md)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [openai_api_demo/api_server.py](openai_api_demo/api_server.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the ChatGLM3 conversational AI system, covering its core architecture, capabilities, and deployment patterns. ChatGLM3 is an open-source dialogue model that supports multi-turn conversations, tool integration, and code interpretation through a unified conversation format.

For detailed installation instructions, see [Installation and Quick Start](#1.1). For specific API implementation details, see [OpenAI-Compatible API Server](#3.1). For fine-tuning workflows, see [Fine-tuning Methods](#4.1).

## What is ChatGLM3

ChatGLM3 is a generation of pre-trained dialogue models jointly developed by Zhipu AI and Tsinghua University's KEG laboratory. The system centers around the ChatGLM3-6B model, a 6-billion parameter conversational language model that maintains the dialogue fluency and low deployment threshold of previous generations while introducing advanced capabilities for tool usage and complex task execution.

The core innovation of ChatGLM3 lies in its unified conversation format that prevents input injection attacks while enabling seamless integration of multiple interaction modes within a single model architecture.

Sources: [README.md:39-65](), [README_en.md:43-78]()

## Core Capabilities and Interaction Modes

ChatGLM3 supports three primary interaction modes through its structured conversation format:

| Mode | Description | Special Tokens | Key Features |
|------|-------------|----------------|--------------|
| **Chat** | Standard multi-turn dialogue | `<|user|>`, `<|assistant|>`, `<|system|>` | Natural conversation, instruction following |
| **Tool** | External function calling | `<|assistant|>`, `<|observation|>` | API integration, real-time data access |
| **Code Interpreter** | Python code execution | `<|assistant|>interpreter`, `<|observation|>` | Jupyter-style code execution, data analysis |

### Conversation Format Architecture

```mermaid
graph TB
    subgraph "Conversation Structure"
        SYSTEM["<|system|>\nSystem Instructions"]
        USER["<|user|>\nUser Input"]
        ASSISTANT["<|assistant|>\nModel Response"]
        OBSERVATION["<|observation|>\nExternal Results"]
    end
    
    subgraph "Special Token Processing"
        TOKENIZER["AutoTokenizer\nfrom_pretrained()"]
        SPECIAL_TOKENS["Special Token\nInjection Prevention"]
    end
    
    subgraph "Response Generation"
        CHAT_METHOD["model.chat()"]
        STREAM_METHOD["model.stream_chat()"]
        GENERATE_METHOD["model.generate()"]
    end
    
    SYSTEM --> USER
    USER --> ASSISTANT
    ASSISTANT --> OBSERVATION
    OBSERVATION --> USER
    
    TOKENIZER --> SPECIAL_TOKENS
    SPECIAL_TOKENS --> CHAT_METHOD
    SPECIAL_TOKENS --> STREAM_METHOD
    SPECIAL_TOKENS --> GENERATE_METHOD
```

Sources: [PROMPT.md:1-44](), [README.md:47-49]()

## Model Variants and Specifications

ChatGLM3 provides multiple model variants optimized for different sequence lengths and use cases:

| Model | Sequence Length | Primary Use Case | HuggingFace ID |
|-------|----------------|------------------|----------------|
| **ChatGLM3-6B** | 8K | Standard dialogue | `THUDM/chatglm3-6b` |
| **ChatGLM3-6B-Base** | 8K | Foundation model for fine-tuning | `THUDM/chatglm3-6b-base` |
| **ChatGLM3-6B-32K** | 32K | Long document processing | `THUDM/chatglm3-6b-32k` |
| **ChatGLM3-6B-128K** | 128K | Extended context understanding | `THUDM/chatglm3-6b-128k` |

### Model Loading Patterns

The system supports multiple model loading approaches through the `transformers` library:

```mermaid
graph LR
    subgraph "Model Loading Methods"
        AUTOMODEL["AutoModel.from_pretrained()"]
        AUTOPEFT["AutoPeftModelForCausalLM"]
        QUANTIZED["quantize(4).cuda()"]
        LOCAL["from_pretrained(local_path)"]
    end
    
    subgraph "Deployment Targets"
        GPU_FP16["GPU FP16\n~13GB VRAM"]
        GPU_QUANTIZED["GPU 4-bit\n~7GB VRAM"]
        CPU_FLOAT32["CPU Float32\n~32GB RAM"]
        MPS_BACKEND["MPS Backend\nApple Silicon"]
    end
    
    AUTOMODEL --> GPU_FP16
    QUANTIZED --> GPU_QUANTIZED
    LOCAL --> CPU_FLOAT32
    LOCAL --> MPS_BACKEND
```

Sources: [README.md:164-187](), [README.md:307-342]()

## System Architecture Overview

ChatGLM3's architecture consists of several interconnected subsystems that work together to provide comprehensive conversational AI capabilities:

### Core System Components

```mermaid
graph TB
    subgraph "Model Layer"
        GLM3_MODEL["ChatGLM3-6B\nAutoModel.from_pretrained()"]
        TOKENIZER_COMP["AutoTokenizer\nfrom_pretrained()"]
        BGE_MODEL["BGE Embedding Model\nSentenceTransformer()"]
    end
    
    subgraph "API Layer - api_server.py"
        FASTAPI_APP["FastAPI()\napp instance"]
        CHAT_ENDPOINT["/v1/chat/completions\ncreate_chat_completion()"]
        MODELS_ENDPOINT["/v1/models\nlist_models()"]
        EMBED_ENDPOINT["/v1/embeddings\nget_embeddings()"]
        HEALTH_ENDPOINT["/health\nhealth()"]
    end
    
    subgraph "Processing Functions - utils.py"
        PROCESS_RESPONSE["process_response()"]
        GENERATE_CHATGLM3["generate_chatglm3()"]
        GENERATE_STREAM["generate_stream_chatglm3()"]
    end
    
    subgraph "Demo Applications"
        WEB_GRADIO["web_demo_gradio.py\nGradio Interface"]
        WEB_STREAMLIT["web_demo_streamlit.py\nStreamlit Interface"]
        CLI_DEMO["cli_demo.py\nCommand Line Interface"]
        COMPOSITE_DEMO["composite_demo/\nMulti-mode Interface"]
    end
    
    GLM3_MODEL --> CHAT_ENDPOINT
    TOKENIZER_COMP --> CHAT_ENDPOINT
    BGE_MODEL --> EMBED_ENDPOINT
    
    CHAT_ENDPOINT --> PROCESS_RESPONSE
    CHAT_ENDPOINT --> GENERATE_CHATGLM3
    CHAT_ENDPOINT --> GENERATE_STREAM
    
    GLM3_MODEL --> WEB_GRADIO
    GLM3_MODEL --> WEB_STREAMLIT
    GLM3_MODEL --> CLI_DEMO
    GLM3_MODEL --> COMPOSITE_DEMO
```

Sources: [openai_api_demo/api_server.py:1-536](), [README.md:148-259]()

### Request Processing Pipeline

```mermaid
graph TB
    subgraph "Client Request Processing"
        HTTP_REQUEST["HTTP Request\nChatCompletionRequest"]
        REQUEST_VALIDATION["Request Validation\nmessages, model, parameters"]
        GEN_PARAMS["Generation Parameters\ntemperature, top_p, max_tokens"]
    end
    
    subgraph "Model Interaction"
        CHAT_METHOD["model.chat(tokenizer, query, history)"]
        STREAM_CHAT["model.stream_chat(tokenizer, query, history)"]
        TOOL_PROCESSING["Tool Call Processing\nprocess_response(use_tool=True)"]
    end
    
    subgraph "Response Generation"
        CHAT_RESPONSE["ChatCompletionResponse"]
        STREAM_RESPONSE["EventSourceResponse\nSSE Stream"]
        FUNCTION_CALL["FunctionCallResponse\nTool Integration"]
    end
    
    HTTP_REQUEST --> REQUEST_VALIDATION
    REQUEST_VALIDATION --> GEN_PARAMS
    GEN_PARAMS --> CHAT_METHOD
    GEN_PARAMS --> STREAM_CHAT
    
    CHAT_METHOD --> TOOL_PROCESSING
    STREAM_CHAT --> TOOL_PROCESSING
    
    TOOL_PROCESSING --> CHAT_RESPONSE
    TOOL_PROCESSING --> STREAM_RESPONSE
    TOOL_PROCESSING --> FUNCTION_CALL
```

Sources: [openai_api_demo/api_server.py:225-341](), [openai_api_demo/api_server.py:343-407]()

## Key Deployment Patterns

ChatGLM3 supports multiple deployment scenarios optimized for different resource constraints and performance requirements:

### Resource Requirements by Deployment Mode

| Deployment Mode | Memory/VRAM | Configuration | Performance |
|----------------|-------------|---------------|-------------|
| **GPU FP16** | ~13GB VRAM | `device='cuda'` | Optimal inference speed |
| **GPU 4-bit Quantized** | ~7GB VRAM | `.quantize(4).cuda()` | Good speed, reduced quality |
| **CPU Deployment** | ~32GB RAM | `.float()` | Slower inference |
| **Multi-GPU** | Distributed | `device_map="auto"` | Parallel processing |

### API Server Deployment

The OpenAI-compatible API server provides a standardized interface for integrating ChatGLM3 into existing applications:

- **Endpoint**: `/v1/chat/completions` supports both streaming and non-streaming responses
- **Models**: Accessible via `/v1/models` endpoint returning `chatglm3-6b` model card
- **Embeddings**: BGE model integration via `/v1/embeddings` endpoint
- **Health Check**: System status monitoring via `/health` endpoint

The server automatically handles conversation format conversion, tool call processing, and response streaming through the `EventSourceResponse` mechanism.

Sources: [openai_api_demo/api_server.py:69-536](), [README.md:250-302](), [README.md:304-385]()

---

