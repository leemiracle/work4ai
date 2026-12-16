<!-- source: DeepWiki mcp.deepwiki.com · repo GaiZhenbiao/ChuanhuChatGPT · page 4 Model System · fetched 2026-11-19 -->

# Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/models/base_model.py](modules/models/base_model.py)
- [modules/models/models.py](modules/models/models.py)

</details>



The Model System provides a unified abstraction layer for integrating multiple Large Language Model (LLM) providers and types within Chuanhu Chat. It implements a factory pattern with a common interface that supports streaming responses, conversation management, multimodal inputs, and advanced features like RAG and agent capabilities.

For information about specific model client implementations, see [Model Client Implementations](#4.3). For details about configuration and API key management, see [Configuration and State Management](#6).

## System Architecture

The Model System is built around a three-layer architecture: an abstract base interface, a factory system for model instantiation, and concrete client implementations for different LLM providers.

```mermaid
graph TB
    subgraph "Factory Layer"
        get_model["get_model()"]
        ModelType["ModelType.get_type()"]
    end
    
    subgraph "Abstract Interface"
        BaseLLMModel["BaseLLMModel"]
        stream_methods["get_answer_stream_iter()"]
        batch_methods["get_answer_at_once()"]
        history_mgmt["History Management"]
        file_handling["File Handling"]
    end
    
    subgraph "OpenAI Family"
        OpenAIVision["OpenAIVisionClient"]
        OpenAIInstruct["OpenAI_Instruct_Client"]
        Azure["Azure_OpenAI_Client"]
        DALLE3["OpenAI_DALLE3_Client"]
    end
    
    subgraph "Local Models"
        ChatGLM["ChatGLM_Client"]
        LLaMA["LLaMA_Client"]
        GoogleGemma["GoogleGemmaClient"]
        Ollama["OllamaClient"]
    end
    
    subgraph "Cloud Providers"
        Claude["Claude_Client"]
        Groq["Groq_Client"]
        GoogleGemini["GoogleGeminiClient"]
        DeepSeek["DeepSeek via OpenAI"]
    end
    
    subgraph "Specialized Clients"
        Agent["ChuanhuAgent_Client"]
        Midjourney["Midjourney_Client"]
        Spark["Spark_Client"]
    end
    
    get_model --> ModelType
    ModelType --> BaseLLMModel
    
    BaseLLMModel --> stream_methods
    BaseLLMModel --> batch_methods
    BaseLLMModel --> history_mgmt
    BaseLLMModel --> file_handling
    
    BaseLLMModel --> OpenAIVision
    BaseLLMModel --> OpenAIInstruct
    BaseLLMModel --> Azure
    BaseLLMModel --> DALLE3
    BaseLLMModel --> ChatGLM
    BaseLLMModel --> LLaMA
    BaseLLMModel --> GoogleGemma
    BaseLLMModel --> Ollama
    BaseLLMModel --> Claude
    BaseLLMModel --> Groq
    BaseLLMModel --> GoogleGemini
    BaseLLMModel --> Agent
    BaseLLMModel --> Midjourney
    BaseLLMModel --> Spark
```

**Sources:** [modules/models/base_model.py:263-1254](), [modules/models/models.py:17-171]()

## Base Model Interface

The `BaseLLMModel` class defines the common interface that all model implementations must follow. It provides core functionality for conversation management, response generation, and system configuration.

### Core Interface Methods

| Method | Purpose | Implementation Required |
|--------|---------|----------------------|
| `get_answer_stream_iter()` | Streaming response generation | Yes (can fall back to batch) |
| `get_answer_at_once()` | Batch response generation | Yes (can fall back to stream) |
| `predict()` | Main prediction orchestration | No (provided by base) |
| `billing_info()` | Usage/billing information | Optional |
| `count_token()` | Token counting | Optional (defaults to length) |

The base class provides a comprehensive `predict()` method that orchestrates the entire prediction workflow, including input preparation, RAG processing, web search integration, and response streaming.

```mermaid
sequenceDiagram
    participant UI as "Gradio UI"
    participant Base as "BaseLLMModel"
    participant Impl as "Concrete Implementation"
    participant RAG as "RAG System"
    participant Search as "Web Search"
    
    UI->>Base: predict(inputs, chatbot, options)
    Base->>Base: prepare_inputs()
    
    alt RAG Enabled
        Base->>RAG: construct_index(), get_relevant_documents()
        RAG-->>Base: reference_results
    else Web Search Enabled  
        Base->>Search: DDGS().text()
        Search-->>Base: search_results
    end
    
    Base->>Base: construct conversation history
    Base->>Impl: get_answer_stream_iter() OR get_answer_at_once()
    
    loop Streaming Response
        Impl-->>Base: token/partial_response
        Base->>Base: update chatbot, count tokens
        Base-->>UI: yield chatbot, status
    end
    
    Base->>Base: auto_save()
```

**Sources:** [modules/models/base_model.py:324-348](), [modules/models/base_model.py:595-738]()

## Model Factory System

The `get_model()` function serves as the central factory for creating model instances. It resolves the model type, handles configuration, and returns fully initialized model clients.

### Model Type Resolution Process

```mermaid
flowchart TD
    start["get_model(model_name, ...)"] --> check_metadata["Check MODEL_METADATA[model_name]['model_type']"]
    
    check_metadata --> has_metadata{"Metadata exists?"}
    has_metadata -->|Yes| use_metadata["Use metadata model_type"]
    has_metadata -->|No| infer_type["Infer from model name"]
    
    infer_type --> check_gpt{"'gpt' in name?"}
    check_gpt -->|Yes| check_multimodal{"multimodal == True?"}
    check_multimodal -->|Yes| vision["ModelType.OpenAIVision"]
    check_multimodal -->|No| check_instruct{"'instruct' in name?"}
    check_instruct -->|Yes| instruct["ModelType.OpenAIInstruct"]
    check_instruct -->|No| openai["ModelType.OpenAI"]
    
    check_gpt -->|No| check_others["Check other patterns"]
    check_others --> chatglm{"'chatglm'?"}
    check_others --> groq{"'groq'?"}
    check_others --> claude{"'claude'?"}
    check_others --> llama{"'llama'/'alpaca'?"}
    check_others --> default["ModelType.LLaMA (default)"]
    
    use_metadata --> create_instance["Create model instance"]
    vision --> create_instance
    instruct --> create_instance
    openai --> create_instance
    chatglm --> create_instance
    groq --> create_instance
    claude --> create_instance
    llama --> create_instance
    default --> create_instance
    
    create_instance --> return_model["Return initialized model"]
```

**Sources:** [modules/models/base_model.py:165-232](), [modules/models/models.py:17-171]()

### Factory Implementation

The factory handles several responsibilities:

1. **Model Type Resolution**: Uses `ModelType.get_type()` to determine the appropriate client class
2. **Configuration Management**: Merges model metadata with user-provided configuration
3. **Environment Variable Handling**: Retrieves API keys from environment variables
4. **LoRA Model Support**: For local models that support LoRA fine-tuning
5. **State Preservation**: Transfers conversation history from previous model instances

**Sources:** [modules/models/models.py:27-156]()

## Conversation Management

The model system maintains conversation state through several mechanisms:

### History Storage Format

Conversations are stored in OpenAI's message format:
```json
[
  {"role": "user", "content": "User message"},
  {"role": "assistant", "content": "Assistant response"}
]
```

### Token Management

The system tracks token usage at multiple levels:

| Component | Purpose | Storage |
|-----------|---------|---------|
| `all_token_counts` | Per-exchange token counts | List of integers |
| `token_upper_limit` | Model's maximum context | Single integer |
| `count_token()` | Per-message token counting | Method override |

When token limits are approached, the system automatically truncates older conversation history while preserving recent context.

**Sources:** [modules/models/base_model.py:292-298](), [modules/models/base_model.py:720-734]()

## Streaming vs Batch Processing

The model system supports both streaming and batch response modes:

### Streaming Implementation

```mermaid
graph LR
    subgraph "Streaming Flow"
        stream_iter["get_answer_stream_iter()"] --> yield_token["yield token"]
        yield_token --> update_ui["Update UI"]
        update_ui --> stream_iter
    end
    
    subgraph "Batch Flow"  
        batch_once["get_answer_at_once()"] --> complete_response["Complete response"]
        complete_response --> update_ui_once["Update UI once"]
    end
    
    stream_iter -.-> batch_once
    batch_once -.-> stream_iter
```

Models can implement either method and fall back to the other. The base class provides default implementations that delegate between the two approaches.

**Sources:** [modules/models/base_model.py:324-347](), [modules/models/base_model.py:359-414]()

## Multimodal and File Handling

The model system provides comprehensive file upload and multimodal support:

### File Processing Pipeline

1. **File Type Detection**: Separates images from other documents
2. **Image Handling**: For multimodal models, adds images to conversation history
3. **Document Processing**: For non-image files, constructs vector indexes for RAG
4. **Context Integration**: Incorporates file content into prompts

### RAG Integration

When files are uploaded, the system:
1. Constructs a vector index using `construct_index()`
2. Retrieves relevant documents using similarity search
3. Injects context into the prompt template
4. Maintains source references for citations

**Sources:** [modules/models/base_model.py:415-444](), [modules/models/base_model.py:480-593]()

## Configuration and Persistence

The model system handles configuration at multiple levels:

### Model Configuration Hierarchy

1. **Default Metadata**: Base settings from `MODEL_METADATA`
2. **User Configuration**: Runtime overrides passed to `get_model()`
3. **Environment Variables**: API keys and system settings
4. **Conversation State**: Per-conversation parameter adjustments

### State Persistence

The system automatically saves conversation state including:
- Message history in JSON format
- Model parameters (temperature, top_p, etc.)
- Token counts and metadata
- File attachments and indexes

**Sources:** [modules/models/base_model.py:270-279](), [modules/models/base_model.py:984-987](), [modules/models/base_model.py:1023-1131]()

---

