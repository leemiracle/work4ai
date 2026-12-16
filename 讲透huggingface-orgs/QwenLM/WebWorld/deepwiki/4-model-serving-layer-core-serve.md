<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/WebWorld · page 4 Model Serving Layer (core/serve) · fetched 2026-11-18 -->

# Model Serving Layer (core/serve)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/serve/__init__.py](core/serve/__init__.py)
- [core/serve/unified_api.py](core/serve/unified_api.py)

</details>



The **Model Serving Layer** provides a unified abstraction for interacting with various Large Language Model (LLM) providers. By decoupling the core logic of the WebWorld system from specific SDKs and API protocols, this layer ensures that the evaluation pipeline and interactive demo can switch between local inference, cloud providers, and standard OpenAI-compatible endpoints with minimal configuration changes.

### Purpose and Architecture

The primary goal of `core/serve/` is to normalize the request/response format across different backends. Whether the system is calling a local vLLM instance or a remote API like DashScope, the rest of the codebase interacts only with the unified interface.

The following diagram illustrates how the Model Serving Layer bridges the gap between the high-level system components and the low-level provider implementations.

**Model Serving Layer Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space (Callers)"
        [Pipeline]
        [TaskRunner]
        [LLMClient]
    end

    subgraph "Code Entity Space (core/serve)"
        [unified_call] --> [dashscope_call]
        [unified_call] --> [dlc_call]
        [unified_call] --> [oai_call]
        [unified_call] --> [huggingface_call]
        
        [unified_call] -- "Clean Output" --> [remove_reason_tags]
    end

    subgraph "Provider SDKs"
        [dashscope_call] --> "Alibaba DashScope"
        [dlc_call] --> "Local vLLM/DLC"
        [oai_call] --> "OpenAI API"
        [huggingface_call] --> "Transformers/HF"
    end

    [Pipeline] --> [unified_call]
    [TaskRunner] --> [unified_call]
    [LLMClient] --> [unified_call]
```
Sources: [core/serve/unified_api.py:49-81](), [core/serve/unified_api.py:13-17]()

---

### Unified API Interface

The entry point for all model interactions is the `unified_call` function defined in `core/serve/unified_api.py`. This function handles backend dispatching based on the configuration provided in `model_config.yaml`. 

Key features include:
*   **Backend Dispatching**: Routes requests to the correct driver (e.g., `oai`, `dlc`, `dashscope`) [core/serve/unified_api.py:70-81]().
*   **Response Post-processing**: Automatically strips `<reason>...</reason>` tags from model outputs using `remove_reason_tags` to ensure the downstream parsers receive only the final answer or state transition [core/serve/unified_api.py:36-47]().
*   **CLI Utility**: The module can be executed directly as a script for testing connectivity to specific backends [core/serve/unified_api.py:89-114]().

For details, see [Unified API Interface](#4.1).

---

### Backend Drivers

The system supports four primary backend drivers, each encapsulated in its own module. These drivers handle the specific authentication, retry logic, and payload formatting required by the respective service.

| Backend Key | Module | Description |
| :--- | :--- | :--- |
| `oai` / `openai` | `oai.py` | Official OpenAI API client with standard retry logic. |
| `dlc` | `dlc.py` | Local or remote vLLM/DLC endpoints using `MODEL_TO_API_BASE` routing. |
| `dashscope` | `dashscope.py` | Alibaba Cloud DashScope API for Qwen-series models. |
| `huggingface` | `huggingface.py` | Local inference using the HuggingFace `transformers` library. |

**Backend Dispatch Logic**
```mermaid
graph LR
    subgraph "unified_api.py"
        direction TB
        UC["unified_call(backend, model, prompt, ...)"]
    end

    subgraph "Drivers"
        DS["dashscope.py"]
        DLC["dlc.py"]
        OAI["oai.py"]
        HF["huggingface.py"]
    end

    UC -- "backend == 'dashscope'" --> DS
    UC -- "backend == 'dlc'" --> DLC
    UC -- "backend == 'oai'" --> OAI
    UC -- "backend == 'huggingface'" --> HF
```
Sources: [core/serve/unified_api.py:70-81](), [core/serve/unified_api.py:14-17]()

For details on individual implementation and adding new backends, see [Backend Drivers](#4.2).

---

