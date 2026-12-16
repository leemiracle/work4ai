<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · extra page SGLang and TGI Integrations · fetched 2026-11-19 -->

# SGLang and TGI Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/sglang.md](docs/features/models/sglang.md)
- [docs/features/models/tgi.md](docs/features/models/tgi.md)
- [docs/features/models/vllm.md](docs/features/models/vllm.md)
- [outlines/models/sglang.py](outlines/models/sglang.py)
- [outlines/models/tgi.py](outlines/models/tgi.py)
- [tests/models/test_sglang.py](tests/models/test_sglang.py)
- [tests/models/test_sglang_type_adapter.py](tests/models/test_sglang_type_adapter.py)
- [tests/models/test_tgi.py](tests/models/test_tgi.py)
- [tests/models/test_tgi_model_adapter.py](tests/models/test_tgi_model_adapter.py)
- [tests/models/test_vllm_type_adapter.py](tests/models/test_vllm_type_adapter.py)

</details>



This page documents the integration between Outlines and two high-performance inference servers: **SGLang** and HuggingFace **Text Generation Inference (TGI)**. These integrations allow users to leverage the structured generation capabilities of Outlines while utilizing the throughput and optimization features of remote inference servers.

## Overview

The Outlines integration with SGLang and TGI follows a consistent pattern: a thin wrapper around the server's native client that translates Outlines' structured generation definitions into the specific format required by the server's backend. Both integrations support synchronous and asynchronous operations and utilize the `ModelTypeAdapter` pattern to handle input/output transformations [outlines/models/sglang.py:25-26](), [outlines/models/tgi.py:23-24]().

### Data Flow and Architecture

The following diagram illustrates how Outlines bridges the gap between Python types and the specific API payloads for SGLang and TGI.

**Structured Generation Request Flow**

```mermaid
graph TD
    User["User Code"] -- "calls model(prompt, output_type)" --> Wrapper["SGLang/TGI Model Wrapper"]
    Wrapper -- "delegates to" --> Adapter["TypeAdapter (SGLangTypeAdapter / TGITypeAdapter)"]
    
    subgraph "Transformation Logic"
        Adapter -- "python_types_to_terms()" --> Term["DSL Term (Regex, JsonSchema, CFG)"]
        Term -- "format_output_type()" --> Payload["Server-Specific JSON Payload"]
    end
    
    Payload -- "client.chat.completions.create() / client.text_generation()" --> Remote["Remote Inference Server"]
    Remote -- "Response" --> Wrapper
    Wrapper -- "str / list[str]" --> User
```
Sources: [outlines/models/sglang.py:106-137](), [outlines/models/tgi.py:109-140](), [outlines/models/sglang.py:47-80]()

---

## SGLang Integration

The SGLang integration is designed to communicate with an SGLang server using the OpenAI-compatible API [outlines/models/sglang.py:82-84]().

### Setup and Initialization
Users can initialize the model using the `from_sglang` factory function, which accepts either an `openai.OpenAI` or `openai.AsyncOpenAI` client [outlines/models/sglang.py:258-285]().

```python
import openai
import outlines

client = openai.OpenAI(base_url="http://localhost:30000/v1", api_key="EMPTY")
model = outlines.from_sglang(client, model_name="meta-llama/Llama-3-8B-Instruct")
```

### Implementation Details
The `SGLang` class wraps the OpenAI client and uses `SGLangTypeAdapter` to format structured generation parameters into the `extra_body` or `response_format` fields of the API request [outlines/models/sglang.py:199-218]().

| Feature | Implementation Detail |
| :--- | :--- |
| **JSON Schema** | Uses `OpenAITypeAdapter.format_json_output_type` to generate a standard JSON schema payload [outlines/models/sglang.py:74-77](). |
| **Regex** | Passed via `extra_body` using the key `regex` [outlines/models/sglang.py:79](). |
| **Grammar (CFG)** | **Warning:** SGLang expects **EBNF** syntax instead of the Lark syntax used by other Outlines backends [outlines/models/sglang.py:66-72](). Passed via `extra_body` using the key `ebnf` [outlines/models/sglang.py:73](). |
| **Vision** | Supported by passing a list containing text and `outlines.inputs.Image` instances [docs/features/models/sglang.md:69-100](). |

**SGLang Entity Mapping**

```mermaid
classDiagram
    class Model {
        <<interface>>
        +generate()
        +generate_stream()
    }
    class SGLang {
        +client: OpenAI
        +type_adapter: SGLangTypeAdapter
        +_build_client_args()
    }
    class SGLangTypeAdapter {
        +format_input(model_input)
        +format_output_type(output_type)
    }
    Model <|-- SGLang
    SGLang *-- SGLangTypeAdapter
    SGLangTypeAdapter ..> OpenAITypeAdapter : uses for input formatting
```
Sources: [outlines/models/sglang.py:25-82](), [outlines/models/sglang.py:45]()

---

## TGI Integration

The TGI integration communicates with HuggingFace's `Text Generation Inference` server using the `huggingface_hub.InferenceClient` [outlines/models/tgi.py:88-91]().

### Setup and Initialization
The `from_tgi` function is used to create a `TGI` or `AsyncTGI` instance [outlines/models/tgi.py:269-296]().

```python
from huggingface_hub import InferenceClient
import outlines

client = InferenceClient("http://localhost:8080")
model = outlines.from_tgi(client)
```

### Implementation Details
The `TGITypeAdapter` handles the conversion of Outlines terms into TGI's `grammar` parameter [outlines/models/tgi.py:50-85]().

*   **Input Constraints:** TGI integration currently only supports `str` inputs; complex types like `Chat` or `Image` are not yet implemented for this specific wrapper [outlines/models/tgi.py:41-48]().
*   **Structured Output:**
    *   **JSON:** Formats as `{"grammar": {"type": "json", "value": ...}}` [outlines/models/tgi.py:72-78]().
    *   **Regex:** Formats as `{"grammar": {"type": "regex", "value": ...}}` [outlines/models/tgi.py:79-85]().
    *   **CFG:** Not supported. Attempting to use a `CFG` term with TGI will raise a `NotImplementedError` [outlines/models/tgi.py:68-71]().

**TGI Entity Mapping**

```mermaid
graph LR
    subgraph "Outlines Code Space"
        TGI_Class["class TGI"]
        Adapter["class TGITypeAdapter"]
        Factory["from_tgi()"]
    end

    subgraph "External Dependency Space"
        HF_Client["huggingface_hub.InferenceClient"]
    end

    Factory -- "instantiates" --> TGI_Class
    TGI_Class -- "wraps" --> HF_Client
    TGI_Class -- "uses" --> Adapter
    Adapter -- "python_types_to_terms" --> DSL["outlines.types.dsl"]
```
Sources: [outlines/models/tgi.py:20-224](), [outlines/models/tgi.py:269]()

---

## Comparison of Server Support

While both integrations provide access to remote structured generation, their feature sets differ based on the underlying server capabilities:

| Feature | SGLang Integration | TGI Integration |
| :--- | :--- | :--- |
| **Base Client** | `openai.OpenAI` [outlines/models/sglang.py:92]() | `huggingface_hub.InferenceClient` [outlines/models/tgi.py:89]() |
| **Input Types** | `str`, `list`, `Chat`, `Image` [outlines/models/sglang.py:28]() | `str` only [outlines/models/tgi.py:41-48]() |
| **Regex Support** | Yes [outlines/models/sglang.py:79]() | Yes [outlines/models/tgi.py:80-85]() |
| **JSON Support** | Yes [outlines/models/sglang.py:74-77]() | Yes [outlines/models/tgi.py:72-78]() |
| **CFG Support** | Yes (EBNF format) [outlines/models/sglang.py:65-73]() | No [outlines/models/tgi.py:68-71]() |
| **Batching** | Not Supported [outlines/models/sglang.py:158-160]() | Not Supported [outlines/models/tgi.py:148]() |
| **Streaming** | Supported [outlines/models/sglang.py:162-197]() | Supported [outlines/models/tgi.py:150-184]() |

Sources: [outlines/models/sglang.py:1-256](), [outlines/models/tgi.py:1-267]()

---

