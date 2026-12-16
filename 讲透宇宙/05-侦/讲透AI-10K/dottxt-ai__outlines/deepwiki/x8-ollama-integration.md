<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · extra page Ollama Integration · fetched 2026-11-19 -->

# Ollama Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/anthropic.md](docs/features/models/anthropic.md)
- [docs/features/models/dottxt.md](docs/features/models/dottxt.md)
- [docs/features/models/gemini.md](docs/features/models/gemini.md)
- [docs/features/models/ollama.md](docs/features/models/ollama.md)
- [docs/features/models/openai.md](docs/features/models/openai.md)
- [docs/features/models/openai_compatible.md](docs/features/models/openai_compatible.md)
- [outlines/models/ollama.py](outlines/models/ollama.py)
- [tests/models/test_ollama.py](tests/models/test_ollama.py)
- [tests/models/test_ollama_type_adapter.py](tests/models/test_ollama_type_adapter.py)

</details>



The Ollama integration allows Outlines to interact with locally served models through the Ollama API. It provides a unified interface for synchronous and asynchronous text generation, vision-language processing, and structured output via JSON schema.

### Overview and Initialization

Outlines integrates with Ollama by wrapping the official `ollama.Client` and `ollama.AsyncClient` [outlines/models/ollama.py:148-153](). The primary entry point for creating these models is the `from_ollama` factory function, which dispatches to either the `Ollama` or `AsyncOllama` class based on the client type provided [outlines/models/ollama.py:338-369]().

| Feature | Support Status |
| :--- | :--- |
| **Sync Client** | Supported via `Ollama` class [outlines/models/ollama.py:147]() |
| **Async Client** | Supported via `AsyncOllama` class [outlines/models/ollama.py:241]() |
| **Vision** | Supported via `outlines.inputs.Image` [outlines/models/ollama.py:89-100]() |
| **Streaming** | Supported (Sync and Async) [outlines/models/ollama.py:215, 309]() |
| **Structured Output** | JSON Schema only [outlines/models/ollama.py:137-138]() |
| **Batching** | Not supported by underlying library [outlines/models/ollama.py:211-213]() |

**Model Initialization Flow**
The following diagram illustrates how the `from_ollama` function bridges the user-provided Ollama client to the Outlines model hierarchy.

Title: Ollama Model Initialization
```mermaid
graph TD
    User["User Code"] -- "calls from_ollama(client, model_name)" --> Factory["outlines.models.ollama.from_ollama"]
    Factory -- "isinstance(client, ollama.Client)" --> SyncClass["class Ollama"]
    Factory -- "isinstance(client, ollama.AsyncClient)" --> AsyncClass["class AsyncOllama"]
    SyncClass -- "instantiates" --> Adapter["class OllamaTypeAdapter"]
    AsyncClass -- "instantiates" --> Adapter
```
Sources: [outlines/models/ollama.py:147-168](), [outlines/models/ollama.py:241-262](), [outlines/models/ollama.py:338-369]()

---

### Data Flow and Type Adaptation

The `OllamaTypeAdapter` handles the translation between Outlines-specific types (like `Chat` or `Image`) and the dictionary format expected by the Ollama API's `messages` parameter [outlines/models/ollama.py:25-47]().

#### Input Formatting
The adapter uses `@singledispatchmethod` to handle different input types:
- **`str`**: Converted to a single user message [outlines/models/ollama.py:49-57]().
- **`list`**: Used for multimodal inputs (text prompt + `Image` objects) [outlines/models/ollama.py:59-67]().
- **`Chat`**: Iterates through chat messages and maps roles and content [outlines/models/ollama.py:69-78]().

#### Structured Output Handling
Ollama's structured generation is restricted to JSON Schema. The `format_output_type` method converts Python types (Pydantic models, TypedDicts, Dataclasses) into JSON schemas using `JsonSchema.convert_to` [outlines/models/ollama.py:109-138](). 

!!! Warning "Constraint Limitations"
    Regex-based (`Regex`) and Grammar-based (`CFG`) structured outputs are explicitly unsupported for the Ollama backend and will raise a `TypeError` [outlines/models/ollama.py:127-136]().

**Data Flow: From Prompt to API Call**
This diagram shows how the `Ollama.generate` method utilizes the `OllamaTypeAdapter` to prepare the payload for the `ollama.Client.chat` call.

Title: Ollama Generation Data Flow
```mermaid
graph LR
    Input["Chat / str / list"] --> Generate["Ollama.generate()"]
    Generate --> AdapterIn["OllamaTypeAdapter.format_input()"]
    OutputType["Pydantic/TypedDict"] --> AdapterOut["OllamaTypeAdapter.format_output_type()"]
    
    AdapterIn --> MsgList["messages: list[dict]"]
    AdapterOut --> SchemaDict["format: dict (JSON Schema)"]
    
    MsgList --> ClientCall["ollama.Client.chat()"]
    SchemaDict --> ClientCall
    ClientCall --> Response["Response.message.content"]
```
Sources: [outlines/models/ollama.py:28-144](), [outlines/models/ollama.py:169-203]()

---

### Implementation Details

#### Synchronous Generation
The `Ollama.generate` method is the core execution point for synchronous requests. It injects the `model_name` into the keyword arguments if not already present and calls the underlying client's `chat` method [outlines/models/ollama.py:169-203]().

#### Asynchronous Generation
The `AsyncOllama` class implements the `AsyncModel` interface. It provides an `awaitable` `generate` method and an `async` generator for `generate_stream` [outlines/models/ollama.py:241-335]().

#### Vision Support
Vision is implemented by detecting `outlines.inputs.Image` objects within the input content. The adapter extracts the base64 string representation (via `image.image_str`) and places it into the `images` field of the Ollama message dictionary [outlines/models/ollama.py:89-100]().

**Key Functions and Classes**

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `Ollama` | Main synchronous model class | [outlines/models/ollama.py:147]() |
| `AsyncOllama` | Main asynchronous model class | [outlines/models/ollama.py:241]() |
| `OllamaTypeAdapter` | Handles conversion of inputs and JSON schemas | [outlines/models/ollama.py:25]() |
| `from_ollama` | Factory function for model instantiation | [outlines/models/ollama.py:338]() |
| `format_input` | Dispatches input formatting based on type | [outlines/models/ollama.py:28]() |
| `_create_message` | Internal helper to build Ollama message dicts | [outlines/models/ollama.py:80]() |

Sources: [outlines/models/ollama.py:25-369](), [tests/models/test_ollama.py:54-72]()

---

### Usage Examples

#### JSON Structured Generation
```python
from pydantic import BaseModel
import ollama
import outlines

class User(BaseModel):
    name: str
    id: int

model = outlines.from_ollama(ollama.Client(), "llama3")
# The adapter converts User to a JSON Schema for Ollama's 'format' parameter
result = model("Create a user", User)
```
Sources: [docs/features/models/ollama.md:233-251](), [tests/models/test_ollama_type_adapter.py:138-145]()

#### Vision Input
```python
from outlines.inputs import Image
import outlines
import ollama

model = outlines.from_ollama(ollama.Client(), "llava")
# list input triggers format_list_model_input in the adapter
response = model(["Describe this image", Image(my_pil_image)])
```
Sources: [docs/features/models/ollama.md:70-100](), [outlines/models/ollama.py:59-67]()

---

