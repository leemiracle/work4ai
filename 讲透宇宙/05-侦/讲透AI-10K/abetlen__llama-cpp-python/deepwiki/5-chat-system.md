<!-- source: DeepWiki mcp.deepwiki.com · repo abetlen/llama-cpp-python · page 5 Chat System · fetched 2026-11-19 -->

# Chat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/llama_chat_format.py](llama_cpp/llama_chat_format.py)

</details>



## Purpose and Scope

The Chat System provides a flexible architecture for formatting conversation messages and generating chat completions with various model-specific formats. This system handles:

- **Message formatting**: Converting OpenAI-style chat messages into model-specific prompt formats using templates or dedicated logic [llama_cpp/llama_chat_format.py:166-191]().
- **Chat completion handlers**: End-to-end processing of chat requests with sampling parameters and streaming support [llama_cpp/llama_chat_format.py:61-109]().
- **Multimodal support**: Integration of vision models for processing images alongside text through specialized multimodal handlers [llama_cpp/llama_chat_format.py:2659-2709]().
- **Function calling**: Structured output generation for tool use and function calls, often leveraging grammar-constrained generation [llama_cpp/llama_chat_format.py:1401-1430]().

For text generation details, see [High-Level API (Llama Class)](#4). For grammar-based structured output, see [Grammar-Based Generation](#6.1). For server-side chat endpoint implementation, see [API Endpoints](#7.2).

Sources: [llama_cpp/llama_chat_format.py:61-191](), [llama_cpp/llama_chat_format.py:1401-1430](), [llama_cpp/llama_chat_format.py:2659-2709]()

## Architecture Overview

The chat system uses a two-layer architecture separating formatting logic from completion logic. It bridges the gap between structured conversation messages and the raw prompt strings required by the underlying model.

### System Mapping: Logic to Code Entities

```mermaid
graph TB
    subgraph "Handler Layer (Code Entity Space)"
        Handler["LlamaChatCompletionHandler"]
        Registry["LlamaChatCompletionHandlerRegistry"]
        HandlerFn["chat_formatter_to_chat_completion_handler"]
    end
    
    subgraph "Formatter Layer (Natural Language Space to Prompt)"
        Formatter["ChatFormatter"]
        Jinja2["Jinja2ChatFormatter"]
        Response["ChatFormatterResponse"]
    end
    
    subgraph "Specialized Implementations"
        Llava["Llava15ChatHandler"]
        FuncV3["functionary_v3_chat_handler"]
        ChatML["format_chatml"]
        Llama3["format_llama3"]
    end
    
    Registry -->|"stores"| Handler
    HandlerFn -->|"returns"| Handler
    Formatter -->|"called by"| HandlerFn
    Jinja2 -.->|"implements"| Formatter
    ChatML -.->|"implements"| Formatter
    
    Llava -.->|"implements"| Handler
    FuncV3 -.->|"implements"| Handler
    
    Formatter -->|"produces"| Response
```

Sources: [llama_cpp/llama_chat_format.py:61-110](), [llama_cpp/llama_chat_format.py:116-153](), [llama_cpp/llama_chat_format.py:180-192](), [llama_cpp/llama_chat_format.py:2659-2665]()

### Key Components

| Component | Type | Purpose | Location |
|-----------|------|---------|----------|
| `LlamaChatCompletionHandler` | Protocol | Defines interface for complete chat processing (messages in, completion out) | [llama_cpp/llama_chat_format.py:61-109]() |
| `ChatFormatter` | Protocol | Defines interface for converting messages to raw prompt strings | [llama_cpp/llama_chat_format.py:180-191]() |
| `LlamaChatCompletionHandlerRegistry` | Singleton | Central registry for all chat handlers, accessed via `get_chat_completion_handler` | [llama_cpp/llama_chat_format.py:116-146]() |
| `Jinja2ChatFormatter` | Class | Uses Jinja2 templates (often from GGUF metadata) for message formatting | [llama_cpp/llama_chat_format.py:194-266]() |
| `ChatFormatterResponse` | Dataclass | Stores the resulting raw `prompt` and `stop` tokens from a formatter | [llama_cpp/llama_chat_format.py:166-177]() |

Sources: [llama_cpp/llama_chat_format.py:61-266]()

## Chat Formats and Handlers

The system separates the logic of how a message is turned into a string (`ChatFormatter`) from how that string is processed by the model (`LlamaChatCompletionHandler`). 

- **Chat Handlers**: These are high-level functions registered in the `LlamaChatCompletionHandlerRegistry`. They handle the entire lifecycle of a request, including calling the model's completion method [llama_cpp/llama_chat_format.py:116-146]().
- **Chat Formatters**: These convert a list of `ChatCompletionRequestMessage` into a `ChatFormatterResponse` containing the raw prompt and stop tokens [llama_cpp/llama_chat_format.py:166-191]().
- **Jinja2 Support**: The `Jinja2ChatFormatter` allows using standard chat templates (like those from HuggingFace) directly. It handles template variables like `bos_token`, `eos_token`, and `add_generation_prompt` [llama_cpp/llama_chat_format.py:194-266]().

For details, see [Chat Formats and Handlers](#5.1).

Sources: [llama_cpp/llama_chat_format.py:61-266](), [llama_cpp/llama_chat_format.py:794-810]()

## Multimodal Models

The system provides specialized handlers for vision-language models (VLM). These handlers process `image_url` content types within chat messages and manage the interaction between vision encoders and the language model.

### Multimodal Processing Workflow

```mermaid
graph LR
    subgraph "Input Processing"
        Msg["ChatCompletionRequestMessage"]
        Img["ImageDataOrURL"]
    end

    subgraph "Multimodal Handlers"
        Handler["Llava15ChatHandler"]
        Clip["clip_model_load"]
    end

    subgraph "Execution"
        Embed["llava_image_embed_make_with_bytes"]
        Eval["llama_cpp_llama_decode"]
    end

    Msg --> Handler
    Img --> Handler
    Handler --> Clip
    Handler --> Embed
    Embed --> Eval
```

- **Llava Integration**: The `Llava15ChatHandler` uses the `clip_model_load` and image embedding functions to process visual data before interleaving it with text tokens [llama_cpp/llama_chat_format.py:2659-3028]().
- **Supported Models**: Specialized handlers exist for `Llava`, `Moondream`, `NanoLlava`, `MiniCPM`, and `Qwen2-VL` [llama_cpp/llama_chat_format.py:3172-3520]().

For details, see [Multimodal Models](#5.2).

Sources: [llama_cpp/llama_chat_format.py:2659-3520](), [llama_cpp/llama_chat_format.py:3031-3041]()

## Function Calling

Function calling allows models to generate structured JSON matching a specific tool schema. This is often implemented via specialized handlers that modify the prompt or apply grammars.

- **Schema Conversion**: Tools defined in OpenAI format are converted into internal representations for the model [llama_cpp/llama_chat_format.py:1482-1514]().
- **Grammar-Constrained Handlers**: Handlers like `chatml_function_calling` use `LlamaGrammar` to ensure the model's output strictly follows the JSON schema of the requested tools [llama_cpp/llama_chat_format.py:3522-3962]().
- **Native Tool Support**: Support for models with native function calling capabilities, such as `functionary` (v1, v2, and v3) [llama_cpp/llama_chat_format.py:1759-2657]().

For details, see [Function Calling](#5.3).

Sources: [llama_cpp/llama_chat_format.py:1401-2657](), [llama_cpp/llama_chat_format.py:3522-3962]()

---

