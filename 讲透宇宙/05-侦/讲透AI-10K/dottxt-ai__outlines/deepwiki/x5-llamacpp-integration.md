<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · extra page LlamaCpp Integration · fetched 2026-11-19 -->

# LlamaCpp Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/llamacpp.md](docs/features/models/llamacpp.md)
- [docs/guide/migration.md](docs/guide/migration.md)
- [outlines/models/llamacpp.py](outlines/models/llamacpp.py)
- [tests/models/test_llamacpp.py](tests/models/test_llamacpp.py)
- [tests/models/test_llamacpp_tokenizer.py](tests/models/test_llamacpp_tokenizer.py)
- [tests/models/test_transformers_tokenizer.py](tests/models/test_transformers_tokenizer.py)

</details>



## Purpose and Scope

The LlamaCpp integration provides support for running GGUF-format models locally using the `llama-cpp-python` library. This integration is a **steerable model** backend that provides direct access to model logits, enabling structured generation through constraint enforcement. It allows users to run quantized models on machines with limited compute resources while maintaining strict output formats.

**Sources:** [outlines/models/llamacpp.py:1-25](), [docs/features/models/llamacpp.md:5-7]()

---

## Architecture Overview

The LlamaCpp integration consists of three primary components that follow the standard model integration pattern in Outlines:

```mermaid
classDiagram
    class LlamaCpp {
        +Llama model
        +LlamaCppTokenizer tokenizer
        +LlamaCppTypeAdapter type_adapter
        +str tensor_library_name
        +generate(model_input, output_type) str
        +stream(model_input, output_type) Iterator
        +batch() NotImplementedError
    }
    
    class LlamaCppTokenizer {
        +tokenizer
        +Dict vocabulary
        +Set special_tokens
        +int eos_token_id
        +str eos_token
        +int pad_token_id
        +decode(token_ids) List[str]
        +encode(prompt, add_bos, special) Tuple
        +convert_token_to_string(token) str
    }
    
    class LlamaCppTypeAdapter {
        +bool has_chat_template
        +format_input(model_input)
        +format_str_input(str) str
        +format_chat_input(Chat) list
        +format_output_type(OutlinesLogitsProcessor) LogitsProcessorList
    }
    
    class Llama {
        <<llama_cpp>>
        +__call__()
        +create_chat_completion()
        +tokenizer()
    }
    
    LlamaCpp --> LlamaCppTokenizer : uses
    LlamaCpp --> LlamaCppTypeAdapter : uses
    LlamaCpp --> Llama : wraps
    
    LlamaCppTokenizer --> Llama : extracts vocabulary
```

**Sources:** [outlines/models/llamacpp.py:29-158](), [outlines/models/llamacpp.py:159-221](), [outlines/models/llamacpp.py:223-352]()

---

## Model Initialization

### Factory Function

The `from_llamacpp` function is the primary entry point for creating an Outlines-compatible model wrapper from a `llama_cpp.Llama` instance:

```python
from llama_cpp import Llama
import outlines

# Load GGUF model
llama_model = Llama.from_pretrained(
    repo_id="M4-ai/TinyMistral-248M-v2-Instruct-GGUF",
    filename="TinyMistral-248M-v2-Instruct.Q4_K_M.gguf"
)

# Wrap in Outlines
model = outlines.from_llamacpp(llama_model)
```

The factory function is defined at [outlines/models/llamacpp.py:353-370]() and allows toggling `chat_mode`. If `chat_mode` is `True` (default), string inputs are treated as user messages in a conversation.

### LlamaCpp Class

The `LlamaCpp` class [outlines/models/llamacpp.py:223-289]() is initialized with:

| Attribute | Type | Description |
|-----------|------|-------------|
| `model` | `llama_cpp.Llama` | The underlying llama-cpp-python model instance |
| `tokenizer` | `LlamaCppTokenizer` | Tokenizer extracted from the model |
| `type_adapter` | `LlamaCppTypeAdapter` | Adapter for input/output formatting |
| `tensor_library_name` | `str` | Always `"numpy"` for LlamaCpp |

**Sources:** [outlines/models/llamacpp.py:223-242](), [docs/features/models/llamacpp.md:16-34](), [tests/models/test_llamacpp.py:18-32]()

---

## LlamaCppTokenizer

### Vocabulary Extraction

The `LlamaCppTokenizer` [outlines/models/llamacpp.py:29-158]() extracts vocabulary information from the `Llama` model. It handles two different scenarios to ensure accuracy:

```mermaid
flowchart TD
    Init["LlamaCppTokenizer.__init__(model)"]
    CheckHF{"Has HF tokenizer<br/>attribute?"}
    UseHF["Use model.tokenizer_.hf_tokenizer<br/>- Get vocab via get_vocab()<br/>- Get EOS token directly"]
    UseLlama["Use llama_cpp C-API functions<br/>- llama_token_to_piece()<br/>- llama_model_get_vocab()<br/>- Iterate through n_vocab()"]
    BufferCheck{"Piece > 32 bytes?"}
    Retry["Retry with larger buffer"]
    BuildVocab["Build vocabulary dict<br/>Sort by token_id<br/>Set eos_token_id, pad_token_id"]
    
    Init --> CheckHF
    CheckHF -->|Yes| UseHF
    CheckHF -->|No| UseLlama
    UseLlama --> BufferCheck
    BufferCheck -->|Yes| Retry
    BufferCheck -->|No| BuildVocab
    Retry --> BuildVocab
    UseHF --> BuildVocab
```

The tokenizer checks for a HuggingFace tokenizer backend at [outlines/models/llamacpp.py:38-46]() before falling back to manual extraction via `llama_token_to_piece` at [outlines/models/llamacpp.py:47-80]().

### Key Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `encode` | `(prompt: str, add_bos: bool, special: bool) -> Tuple[List[int], List[int]]` | Tokenizes prompt; returns token IDs and a 1-filled attention mask [outlines/models/llamacpp.py:94-114]() |
| `decode` | `(token_ids: List[int]) -> List[str]` | Detokenizes token IDs to strings [outlines/models/llamacpp.py:90-92]() |
| `convert_token_to_string` | `(token: str) -> str` | Handles specific token formatting, including `SPIECE_UNDERLINE` [outlines/models/llamacpp.py:116-127]() |

**Sources:** [outlines/models/llamacpp.py:90-127](), [tests/models/test_llamacpp_tokenizer.py:80-97]()

---

## LlamaCppTypeAdapter

The `LlamaCppTypeAdapter` [outlines/models/llamacpp.py:159-221]() implements the adapter pattern to convert between Outlines types and the llama-cpp-python API.

### Input Formatting

The adapter uses `singledispatchmethod` to format inputs based on the `has_chat_template` status:

- **String Input**: If `has_chat_template` is True, it wraps the string in a user message list `[{"role": "user", "content": model_input}]`. Otherwise, it returns the raw string [outlines/models/llamacpp.py:197-201]().
- **Chat Input**: Validates that all messages are text-based (no vision support) and returns the list of messages [outlines/models/llamacpp.py:203-214]().

### Output Type Formatting

The `format_output_type` method [outlines/models/llamacpp.py:216-221]() converts an `OutlinesLogitsProcessor` into llama-cpp-python's `LogitsProcessorList`:

```python
def format_output_type(self, output_type: Optional[OutlinesLogitsProcessor] = None):
    from llama_cpp import LogitsProcessorList
    if output_type is not None:
        return LogitsProcessorList([output_type])
    return None
```

**Sources:** [outlines/models/llamacpp.py:159-221](), [tests/models/test_llamacpp.py:29-30]()

---

## Generation Flow

### Standard Generation

The `generate` method [outlines/models/llamacpp.py:244-288]() handles non-streaming text generation:

```mermaid
sequenceDiagram
    participant User
    participant LlamaCpp
    participant TypeAdapter
    participant Llama as "llama_cpp.Llama"
    
    User->>LlamaCpp: generate(model_input, output_type)
    LlamaCpp->>TypeAdapter: format_input(model_input)
    TypeAdapter-->>LlamaCpp: formatted_input (str or list)
    LlamaCpp->>TypeAdapter: format_output_type(output_type)
    TypeAdapter-->>LlamaCpp: LogitsProcessorList or None
    
    alt formatted_input is list
        LlamaCpp->>Llama: create_chat_completion(messages, logits_processor)
        Llama-->>LlamaCpp: completion dict
        LlamaCpp->>LlamaCpp: Extract choices[0]["message"]["content"]
    else formatted_input is str
        LlamaCpp->>Llama: __call__(prompt, logits_processor)
        Llama-->>LlamaCpp: completion dict
        LlamaCpp->>LlamaCpp: Extract choices[0]["text"]
    end
    
    LlamaCpp->>Llama: reset()
    LlamaCpp-->>User: generated text
```

### Streaming Generation

The `stream` method [outlines/models/llamacpp.py:298-352]() yields tokens incrementally. It passes `stream=True` to the underlying API and yields text chunks as they arrive. Crucially, it only calls `model.reset()` after the iteration is complete or interrupted [outlines/models/llamacpp.py:348-352]().

**Sources:** [outlines/models/llamacpp.py:244-288](), [outlines/models/llamacpp.py:298-352](), [tests/models/test_llamacpp.py:85-101]()

---

## Constraints and Limitations

### Supported Structured Generation

| Feature | Supported | Example Output Type |
|---------|-----------|---------------------|
| **Regex** | ✓ | `Regex(r"\d{3}")` |
| **JSON** | ✓ | `PydanticModel` |
| **Choices** | ✓ | `Enum` or `Literal` |
| **CFG** | ✓* | `CFG(ebnf_grammar)` |

*Note: Context-free grammars (CFG) are supported via the default backend, but using `backend="outlines_core"` with CFG will raise a `NotImplementedError` [tests/models/test_llamacpp.py:133-143]().

### Integration Constraints

1.  **No Batch Support**: The `batch` method raises `NotImplementedError` because the `llama-cpp-python` tokenizer does not support batch tokenization [outlines/models/llamacpp.py:290-296](), [outlines/models/llamacpp.py:101-103]().
2.  **No Multimodal Support**: Attempting to pass `Chat` messages with non-string content (e.g., images) raises a `ValueError` [outlines/models/llamacpp.py:204-209]().
3.  **Serialization**: The tokenizer cannot be unpickled because it requires a reference to a live C++ model object [outlines/models/llamacpp.py:155-156]().

**Sources:** [outlines/models/llamacpp.py:290-296](), [outlines/models/llamacpp.py:204-209](), [tests/models/test_llamacpp.py:231-235]()

---

