<!-- source: DeepWiki mcp.deepwiki.com · repo abetlen/llama-cpp-python · page 6 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/_logger.py](llama_cpp/_logger.py)
- [llama_cpp/llama_cache.py](llama_cpp/llama_cache.py)
- [llama_cpp/llama_grammar.py](llama_cpp/llama_grammar.py)
- [llama_cpp/llama_tokenizer.py](llama_cpp/llama_tokenizer.py)
- [tests/test_llama_grammar.py](tests/test_llama_grammar.py)

</details>



This page covers advanced capabilities in `llama-cpp-python` for specialized use cases. These features enable constrained text generation, custom tokenization strategies, and performance optimization through speculative decoding.

For basic model loading and text generation, see [Getting Started](#3). For chat-specific features like function calling, see [Function Calling](#5.3).

---

## Grammar-Based Generation

Grammar-based generation enables constrained output by forcing the model to generate text that conforms to a formal grammar specification. This is essential for structured output like JSON, XML, or domain-specific languages.

### LlamaGrammar Class

The `LlamaGrammar` class represents a formal grammar specification in GBNF (GGML BNF) format. It can be constructed from a grammar string, loaded from a file, or automatically generated from a JSON schema.

**Construction Methods:**

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `from_string(grammar: str)` | Create grammar from GBNF string | [llama_cpp/llama_grammar.py:25-26]() |
| `from_file(file: Union[str, Path])` | Load grammar from file | [llama_cpp/llama_grammar.py:29-43]() |
| `from_json_schema(json_schema: str)` | Generate from JSON schema | [llama_cpp/llama_grammar.py:46-47]() |

Sources: [llama_cpp/llama_grammar.py:19-48]()

### GBNF Format

GBNF (GGML Backus-Naur Form) is a variant of BNF used by `llama.cpp` for grammar specification. Rules define production patterns that the model must follow during generation.

**Built-in Grammars:**

The library includes pre-defined grammars for common use cases:

- `JSON_GBNF`: Standard JSON objects [llama_cpp/llama_grammar.py:200-226]()
- `JSON_ARR_GBNF`: JSON arrays with constrained whitespace [llama_cpp/llama_grammar.py:162-197]()
- `ARITHMETIC_GBNF`: Mathematical expressions [llama_cpp/llama_grammar.py:52-59]()
- `C_GBNF`: C programming language subset [llama_cpp/llama_grammar.py:61-104]()
- `LIST_GBNF`: Markdown-style lists [llama_cpp/llama_grammar.py:228-233]()

Sources: [llama_cpp/llama_grammar.py:52-234]()

### Grammar System Architecture

```mermaid
graph TB
    subgraph "Grammar_Sources"
        A["GBNF_String"]
        B["GBNF_File"]
        C["JSON_Schema"]
    end
    
    subgraph "LlamaGrammar_Class_[llama_cpp/llama_grammar.py]"
        D["from_string()"]
        E["from_file()"]
        F["from_json_schema()"]
        G["_grammar_string"]
    end
    
    subgraph "Conversion_Logic"
        H["json_schema_to_gbnf()"]
    end
    
    subgraph "Generation_Integration"
        J["Llama.create_completion(grammar=...)"]
        K["Llama.create_chat_completion(grammar=...)"]
    end
    
    A --> D
    B --> E
    C --> F
    
    F --> H
    H --> G
    D --> G
    E --> G
    
    G --> J
    G --> K
```

Sources: [llama_cpp/llama_grammar.py:19-48](), [llama_cpp/llama.py:1225-1225](), [llama_cpp/llama.py:1396-1396]()

For more details on implementation and JSON schema conversion, see [Grammar-Based Generation](#6.1).

---

## Custom Tokenization

Tokenization converts text to token IDs and vice versa. `llama-cpp-python` supports custom tokenizers through an abstract base class, enabling integration with HuggingFace tokenizers or custom implementations.

### Tokenizer Architecture

```mermaid
graph TB
    subgraph "Abstract_Interface"
        A["BaseLlamaTokenizer_[llama_cpp/llama_tokenizer.py]"]
        B["tokenize()"]
        C["detokenize()"]
    end
    
    subgraph "Implementations"
        D["LlamaTokenizer_[llama_cpp/llama_tokenizer.py]"]
        E["LlamaHFTokenizer_[llama_cpp/llama_tokenizer.py]"]
    end
    
    subgraph "Internal_Dependencies"
        F["llama_cpp.Llama._model"]
        G["transformers.AutoTokenizer"]
    end
    
    A --> B
    A --> C
    
    D -- "wraps" --> F
    E -- "wraps" --> G
    
    D -. "implements" .-> A
    E -. "implements" .-> A
```

Sources: [llama_cpp/llama_tokenizer.py:14-120]()

### LlamaTokenizer (Default)

The default tokenizer uses `llama.cpp`'s native tokenization by wrapping the internal model object.

**Key Methods:**
- `tokenize(text, add_bos, special)`: Calls internal model tokenization [llama_cpp/llama_tokenizer.py:49-52]()
- `detokenize(tokens, prev_tokens, special)`: Calls internal model detokenization [llama_cpp/llama_tokenizer.py:54-60]()

### LlamaHFTokenizer (HuggingFace)

`LlamaHFTokenizer` wraps HuggingFace `transformers` tokenizers. This is useful when the GGUF model's internal vocabulary needs to be supplemented or replaced by a specific HF tokenizer configuration.

- **Initialization**: `from_pretrained(pretrained_model_name_or_path)` [llama_cpp/llama_tokenizer.py:109-120]()
- **Requirement**: Requires the `transformers` library [llama_cpp/llama_tokenizer.py:111-116]()

For more details on implementation and custom usage, see [Custom Tokenization](#6.2).

---

## Speculative Decoding

Speculative decoding accelerates text generation by using a smaller, faster "draft" model to predict multiple tokens ahead. The main model then validates these predictions in parallel.

### LlamaDraftModel and Prompt Lookup

The library supports speculative decoding via the `draft_model` parameter in the `Llama` class [llama_cpp/llama.py:111]().

**Prompt Lookup Decoding:**
This technique finds candidate tokens by looking for n-gram matches within the existing prompt or history.

- **Draft Model Integration**: The `Llama` class accepts an optional `LlamaDraftModel` during initialization [llama_cpp/llama.py:111]().

For more details on setting up draft models and performance tuning, see [Speculative Decoding](#6.3).

---

## State and Cache Management

Managing the internal state and caching mechanisms is critical for high-performance specialized deployments.

- **LlamaRAMCache**: Stores model state in memory using an `OrderedDict` to manage capacity [llama_cpp/llama_cache.py:49-57]().
- **LlamaDiskCache**: Uses `diskcache` to persist model states to disk, allowing for large-scale prefix caching [llama_cpp/llama_cache.py:104-111]().
- **Prefix Matching**: Both cache types use `_find_longest_prefix_key` to optimize prompt reuse by finding the longest shared token sequence [llama_cpp/llama_cache.py:63-77](), [llama_cpp/llama_cache.py:117-128]().

Sources: [llama_cpp/llama_cache.py:17-155]()

---

