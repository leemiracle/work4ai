<!-- source: DeepWiki mcp.deepwiki.com · repo lm-sys/FastChat · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/model_support.md](docs/model_support.md)
- [fastchat/constants.py](fastchat/constants.py)
- [fastchat/conversation.py](fastchat/conversation.py)
- [fastchat/model/model_adapter.py](fastchat/model/model_adapter.py)
- [fastchat/model/model_registry.py](fastchat/model/model_registry.py)
- [fastchat/protocol/api_protocol.py](fastchat/protocol/api_protocol.py)
- [fastchat/protocol/openai_api_protocol.py](fastchat/protocol/openai_api_protocol.py)
- [fastchat/serve/controller.py](fastchat/serve/controller.py)
- [fastchat/serve/model_worker.py](fastchat/serve/model_worker.py)
- [fastchat/serve/monitor/copilot_arena.py](fastchat/serve/monitor/copilot_arena.py)
- [fastchat/serve/monitor/monitor.py](fastchat/serve/monitor/monitor.py)
- [fastchat/serve/openai_api_server.py](fastchat/serve/openai_api_server.py)
- [fastchat/serve/vllm_worker.py](fastchat/serve/vllm_worker.py)

</details>



This page defines codebase-specific terms, jargon, and architectural components of the FastChat repository. It serves as a technical reference for onboarding engineers to understand the mapping between conceptual system names and their underlying code implementations.

## Core System Concepts

### Model Adapter
A design pattern used to abstract the differences between various Large Language Models (LLMs). Since different models (e.g., Llama, ChatGLM, T5) require different loading logic and generation procedures, the `BaseModelAdapter` [fastchat/model/model_adapter.py:97-145]() provides a unified interface.
*   **Key Function**: `get_model_adapter(model_path)` [fastchat/model/model_adapter.py:158-172]() performs a lookup in the `model_adapters` registry [fastchat/model/model_adapter.py:149]() to find an adapter that matches the model's name or path.
*   **Registration**: New models are integrated by calling `register_model_adapter` [fastchat/model/model_adapter.py:152-154]().

### Conversation Template
A structured definition of how a chat history is transformed into a single prompt string for the model. It is implemented via the `Conversation` dataclass [fastchat/conversation.py:48-74]().
*   **Separator Styles**: Managed by the `SeparatorStyle` enum [fastchat/conversation.py:16-42](), defining how roles (USER/ASSISTANT) and messages are delimited (e.g., `LLAMA2`, `CHATML`, `ADD_COLON_SINGLE`).
*   **Prompt Construction**: The `get_prompt()` method [fastchat/conversation.py:76-176]() iterates through messages and applies the specific `sep_style` to format the final string.

### Model Registry
A metadata store for models, providing links, descriptions, and "simple names" for display in the UI or Leaderboard.
*   **Entity**: `ModelInfo` namedtuple [fastchat/model/model_registry.py:6]().
*   **Data Structure**: `model_info` is an `OrderedDict` [fastchat/model/model_registry.py:9]() populated via `register_model_info` [fastchat/model/model_registry.py:12-19]().

## Distributed Serving Terminology

### Controller
The central coordination node in a FastChat deployment. It manages worker registration and request dispatching.
*   **Implementation**: The `Controller` class [fastchat/serve/controller.py:64-222]() tracks `WorkerInfo` [fastchat/serve/controller.py:49-55]().
*   **Heartbeat**: A `heart_beat_thread` [fastchat/serve/controller.py:70-73]() periodically calls `remove_stale_workers_by_expiration` [fastchat/serve/controller.py:219-222]() based on `CONTROLLER_HEART_BEAT_EXPIRATION` [fastchat/constants.py:58-60]().

### Model Worker
A process that hosts a specific model and performs inference.
*   **Base Class**: `BaseModelWorker` provides common networking logic.
*   **Standard Worker**: `ModelWorker` [fastchat/serve/model_worker.py:38-103]() uses Hugging Face `transformers` for inference.
*   **Optimized Workers**: Specialized workers like `VLLMWorker` [fastchat/serve/vllm_worker.py:31-66]() wrap high-performance engines like vLLM.

### Dispatch Method
The algorithm used by the Controller to select a worker for a specific request.
*   **LOTTERY**: Random selection weighted by worker speed [fastchat/serve/controller.py:157-189]().
*   **SHORTEST_QUEUE**: Selects the worker with the lowest `queue_length / speed` ratio [fastchat/serve/controller.py:190-205]().

## System Data Flow Diagrams

### Inference Request Pipeline
This diagram bridges the "Natural Language Space" (User Input) to the "Code Entity Space" (Internal Logic).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["'Hello, how are you?'"]
    end

    subgraph "Code Entity Space: OpenAI API Server"
        API["openai_api_server.py"]
        Req["ChatCompletionRequest"]
    end

    subgraph "Code Entity Space: Model Worker"
        Conv["Conversation Object (conversation.py)"]
        Adapter["BaseModelAdapter (model_adapter.py)"]
        Gen["generate_stream_func"]
    end

    UserMsg -->|POST /v1/chat/completions| API
    API --> Req
    Req -->|get_conv_template| Conv
    Conv -->|get_prompt()| PromptStr["Formatted Prompt String"]
    PromptStr --> Gen
    Gen -->|load_model| Adapter
    Adapter -->|Inference| Output["Generated Text"]
```
**Sources:** [fastchat/serve/openai_api_server.py:37-42](), [fastchat/conversation.py:76-89](), [fastchat/model/model_adapter.py:220-221](), [fastchat/serve/model_worker.py:96-103]()

### Distributed Architecture Interaction
This diagram maps system components to their specific code identifiers and communication protocols.

```mermaid
sequenceDiagram
    participant W as ModelWorker (model_worker.py)
    participant C as Controller (controller.py)
    participant S as OpenAI Server (openai_api_server.py)

    Note over W: init_heart_beat()
    W->>C: register_worker (POST /register_worker)
    Note right of C: Store WorkerInfo in self.worker_info

    S->>C: get_worker_address (POST /get_worker_address)
    C-->>S: Worker Address (e.g., http://10.0.0.5:21002)

    S->>W: worker_generate_stream (POST /worker_generate_stream)
    W-->>S: JSON Stream (text, usage, finish_reason)
    
    loop Heartbeat
        W->>C: receive_heart_beat (POST /receive_heart_beat)
        Note right of C: Update last_heart_beat timestamp
    end
```
**Sources:** [fastchat/serve/controller.py:75-102](), [fastchat/serve/controller.py:156-205](), [fastchat/serve/model_worker.py:101-103](), [fastchat/serve/openai_api_server.py:98-100]()

## Key Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ELO** | A rating system used to calculate model rankings based on pairwise battles in Chatbot Arena. | [fastchat/serve/monitor/monitor.py:24]() |
| **FSDP** | Fully Sharded Data Parallel; used for memory-efficient training of large models. | [README.md:133-140]() |
| **AWQ / GPTQ** | Quantization methods (Activation-aware Weight Quantization / Generalized Post-Training Quantization) supported for model loading. | [fastchat/model/model_adapter.py:43-46]() |
| **Context Len** | The maximum number of tokens a model can process in a single window. | [fastchat/serve/model_worker.py:95]() |
| **Stop Str** | A specific string sequence that, when generated, signals the model to stop further token production. | [fastchat/conversation.py:70]() |
| **Worker Speed** | A heuristic value (usually tokens/sec) used by the Controller to weight the LOTTERY dispatching. | [fastchat/serve/controller.py:51]() |

**Sources:** [fastchat/serve/monitor/monitor.py:24-25](), [fastchat/model/model_adapter.py:43-46](), [fastchat/serve/model_worker.py:95-96](), [fastchat/serve/controller.py:49-55](), [fastchat/conversation.py:70-72]()