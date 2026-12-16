<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · extra page Adding New Embedders · fetched 2026-11-19 -->

# Adding New Embedders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lightmem/configs/text_embedder/base.py](src/lightmem/configs/text_embedder/base.py)
- [src/lightmem/factory/memory_buffer/short_term_memory.py](src/lightmem/factory/memory_buffer/short_term_memory.py)
- [src/lightmem/factory/text_embedder/factory.py](src/lightmem/factory/text_embedder/factory.py)
- [src/lightmem/factory/text_embedder/huggingface.py](src/lightmem/factory/text_embedder/huggingface.py)
- [src/lightmem/factory/text_embedder/openai.py](src/lightmem/factory/text_embedder/openai.py)

</details>



This document provides a step-by-step guide for implementing custom text embedder backends in LightMem. Text embedders convert text into vector representations for semantic similarity search and are a core component of the retrieval system.

For information about configuring existing embedders, see [Embedding and Indexing Configuration](#4.5). For details on the overall factory pattern architecture, see [Factory Pattern and Component Selection](#3.5).

---

## Embedder Architecture Overview

LightMem uses a factory pattern to dynamically instantiate text embedders based on configuration. The system currently supports two built-in embedders: HuggingFace (local models via SentenceTransformers) and OpenAI (API-based embeddings).

**Embedder Factory Pattern Architecture**

```mermaid
graph TB
    Config["TextEmbedderConfig<br/>{model_name, configs}"]
    Factory["TextEmbedderFactory"]
    Mapping["_MODEL_MAPPING<br/>Dict[str, str]"]
    
    subgraph "Built-in Embedders"
        HF["TextEmbedderHuggingface<br/>local or API"]
        OAI["TextEmbedderOpenAI<br/>API-based"]
    end
    
    subgraph "Custom Embedder (To Be Added)"
        Custom["YourCustomEmbedder<br/>your implementation"]
    end
    
    Config --> Factory
    Factory --> Mapping
    Mapping -.->|"huggingface"| HF
    Mapping -.->|"openai"| OAI
    Mapping -.->|"your_model"| Custom
    
    Factory -->|"instantiates"| HF
    Factory -->|"instantiates"| OAI
    Factory -->|"instantiates"| Custom
    
    HF --> Methods["embed(text)<br/>get_stats()"]
    OAI --> Methods
    Custom --> Methods
```

**Sources:** [src/lightmem/factory/text_embedder/factory.py:1-57](), [src/lightmem/configs/text_embedder/base.py:1-32]()

---

## Required Interface

All text embedder implementations must provide the following interface:

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(config: Optional[BaseTextEmbedderConfig] = None)` | Initialize the embedder with configuration |
| `from_config` | `@classmethod from_config(cls, config)` | Class method to create instance from config |
| `embed` | `(text: Union[str, List[str]]) -> Union[List[float], List[List[float]]]` | Generate embeddings for text input |
| `get_stats` | `() -> Dict[str, int]` | Return usage statistics (calls, tokens) |

**Key Requirements:**

- The `embed()` method must handle both single strings and lists of strings
- Return type should be a list of floats for single input, or list of lists for batch input
- Track `total_calls` and `total_tokens` for statistics reporting
- Store configuration in `self.config` for reference

**Sources:** [src/lightmem/factory/text_embedder/huggingface.py:7-62](), [src/lightmem/factory/text_embedder/openai.py:8-53]()

---

## Implementation Steps

**Step-by-Step Implementation Flow**

```mermaid
flowchart TD
    Start["Identify new embedder<br/>requirements"] --> CreateFile["Create new file<br/>src/lightmem/factory/text_embedder/your_embedder.py"]
    
    CreateFile --> ImplClass["Implement embedder class<br/>YourCustomEmbedder"]
    
    ImplClass --> ImplInit["Implement __init__<br/>store config, initialize model"]
    ImplInit --> ImplFromConfig["Implement from_config<br/>classmethod"]
    ImplFromConfig --> ImplEmbed["Implement embed()<br/>handle str and List[str]"]
    ImplEmbed --> ImplStats["Implement get_stats()<br/>return total_calls, total_tokens"]
    
    ImplStats --> UpdateFactory["Update TextEmbedderFactory<br/>_MODEL_MAPPING"]
    UpdateFactory --> AddMapping["Add entry:<br/>your_model: module.path.YourCustomEmbedder"]
    
    AddMapping --> UpdateConfig["Update TextEmbedderConfig<br/>_model_list"]
    UpdateConfig --> AddModel["Add 'your_model' to list"]
    
    AddModel --> OptionalConfig{Need custom<br/>config fields?}
    OptionalConfig -->|Yes| CreateConfig["Create custom config class<br/>extend BaseTextEmbedderConfig"]
    OptionalConfig -->|No| Test
    CreateConfig --> Test["Test integration<br/>from_config() workflow"]
    
    Test --> Done["New embedder ready"]
    
    style Start fill:#e1f5ff
    style Done fill:#e1ffe1
```

**Sources:** [src/lightmem/factory/text_embedder/factory.py:5-57](), [src/lightmem/configs/text_embedder/base.py:5-32]()

---

## Step 1: Create the Embedder Class

Create a new file in `src/lightmem/factory/text_embedder/` for your embedder implementation.

**File Structure:**

```
src/lightmem/factory/text_embedder/
├── factory.py              # Factory class (modify this)
├── huggingface.py         # Existing HuggingFace embedder
├── openai.py              # Existing OpenAI embedder
└── your_embedder.py       # Your new embedder (create this)
```

**Class Template:**

Your embedder class should follow this structure (do not copy code, refer to existing implementations as templates):

- Import necessary dependencies for your embedding backend
- Define class `YourCustomEmbedder` 
- Initialize with `config: Optional[BaseTextEmbedderConfig]` parameter
- Store config in `self.config`
- Initialize counters: `self.total_calls = 0` and `self.total_tokens = 0`
- Load or initialize your embedding model

**Sources:** [src/lightmem/factory/text_embedder/huggingface.py:7-19](), [src/lightmem/factory/text_embedder/openai.py:8-21]()

---

## Step 2: Implement Required Methods

### 2.1 The `from_config()` Classmethod

This classmethod provides an alternative constructor that can include validation logic:

**Reference Implementation Pattern:**

See [src/lightmem/factory/text_embedder/huggingface.py:21-24]() for the basic pattern:
- Accept `config` parameter
- Optionally call `validate_config(config)` for validation
- Return `cls(config)` to create instance

**Sources:** [src/lightmem/factory/text_embedder/huggingface.py:21-35](), [src/lightmem/factory/text_embedder/openai.py:23-25]()

### 2.2 The `embed()` Method

This is the core method that generates embeddings:

**Input/Output Specification:**

| Input Type | Output Type | Behavior |
|------------|-------------|----------|
| `str` | `List[float]` | Single embedding vector |
| `List[str]` | `List[List[float]]` | Batch of embedding vectors |

**Implementation Requirements:**

1. Increment `self.total_calls` on each call
2. Track `self.total_tokens` if applicable (for API-based embedders)
3. Handle text preprocessing (e.g., newline replacement)
4. Support batch processing for efficiency when input is a list
5. Return consistent embedding dimensions across all inputs

**Reference Implementations:**

- HuggingFace local: [src/lightmem/factory/text_embedder/huggingface.py:37-56]()
- OpenAI API: [src/lightmem/factory/text_embedder/openai.py:27-47]()

**Sources:** [src/lightmem/factory/text_embedder/huggingface.py:37-56](), [src/lightmem/factory/text_embedder/openai.py:27-47]()

### 2.3 The `get_stats()` Method

Return usage statistics as a dictionary:

**Expected Return Format:**

```python
{
    "total_calls": int,    # Number of embed() invocations
    "total_tokens": int,   # Total tokens processed (if applicable)
}
```

**Sources:** [src/lightmem/factory/text_embedder/huggingface.py:58-62](), [src/lightmem/factory/text_embedder/openai.py:49-53]()

---

## Step 3: Register in Factory

Update the `TextEmbedderFactory` to register your new embedder.

**Modify `_MODEL_MAPPING` Dictionary:**

In [src/lightmem/factory/text_embedder/factory.py:6-9](), add an entry mapping your model name to the full class path:

```python
_MODEL_MAPPING: Dict[str, str] = {
    "huggingface": "lightmem.factory.text_embedder.huggingface.TextEmbedderHuggingface",
    "openai": "lightmem.factory.text_embedder.openai.TextEmbedderOpenAI",
    "your_model": "lightmem.factory.text_embedder.your_embedder.YourCustomEmbedder",  # Add this
}
```

**Class Path Format:** `"module.path.ClassName"`

The factory uses dynamic imports [src/lightmem/factory/text_embedder/factory.py:36-43]() to load your class at runtime.

**Sources:** [src/lightmem/factory/text_embedder/factory.py:5-57]()

---

## Step 4: Update Configuration

### 4.1 Add to Model List

Update the `_model_list` in `TextEmbedderConfig` to include your model name:

In [src/lightmem/configs/text_embedder/base.py:11](), add your model:

```python
_model_list: ClassVar[List[str]] = ["huggingface", "openai", "your_model"]
```

This enables validation to accept your model name in configuration.

**Sources:** [src/lightmem/configs/text_embedder/base.py:5-32]()

### 4.2 Custom Configuration (Optional)

If your embedder requires specific configuration fields beyond the base config, you can:

1. Create a custom config class extending `BaseTextEmbedderConfig`
2. Add your custom fields with proper type hints and defaults
3. Use `Union` types in the factory to support multiple config types

**Base Configuration Fields:**

The `BaseTextEmbedderConfig` class (referenced but not provided in files) typically includes:
- `model`: Model identifier string
- `embedding_dims`: Embedding dimension size
- `api_key`: API key for cloud services
- `model_kwargs`: Additional model parameters
- Service-specific URLs (e.g., `openai_base_url`, `huggingface_base_url`)

See [src/lightmem/factory/text_embedder/huggingface.py:8-19]() and [src/lightmem/factory/text_embedder/openai.py:9-19]() for examples of accessing config fields.

**Sources:** [src/lightmem/factory/text_embedder/huggingface.py:8-19](), [src/lightmem/factory/text_embedder/openai.py:9-19]()

---

## Example Configuration Usage

Once registered, users can configure your embedder in their JSON configuration:

```json
{
  "text_embedder": {
    "model_name": "your_model",
    "configs": {
      "model": "your-specific-model-id",
      "embedding_dims": 768,
      "custom_param": "value"
    }
  }
}
```

**Configuration Loading Flow:**

```mermaid
flowchart LR
    JSON["JSON Config File<br/>example.json"] --> Parse["Parse to<br/>TextEmbedderConfig"]
    Parse --> Validate["Validate model_name<br/>in _model_list"]
    Validate --> LoadConfigs["Load configs dict<br/>to BaseTextEmbedderConfig"]
    LoadConfigs --> Factory["TextEmbedderFactory<br/>.from_config()"]
    Factory --> Lookup["Lookup class path<br/>in _MODEL_MAPPING"]
    Lookup --> Import["Dynamic import<br/>import_module()"]
    Import --> Instantiate["Instantiate<br/>YourCustomEmbedder(config)"]
    Instantiate --> Ready["Embedder Ready"]
```

**Sources:** [src/lightmem/factory/text_embedder/factory.py:11-56](), [src/lightmem/configs/text_embedder/base.py:18-32]()

---

## Testing Your Embedder

**Testing Checklist:**

1. **Unit Tests:**
   - Test `embed()` with single string input
   - Test `embed()` with list of strings (batch processing)
   - Test `get_stats()` returns correct counts
   - Test error handling for invalid inputs

2. **Integration Tests:**
   - Create a minimal configuration file
   - Test loading via `TextEmbedderFactory.from_config()`
   - Verify embeddings have correct dimensions
   - Test integration with LightMemory's retrieval system

3. **Performance Tests:**
   - Measure embedding generation time
   - Test batch processing efficiency
   - Verify memory usage is reasonable

**Test Configuration Example:**

```json
{
  "text_embedder": {
    "model_name": "your_model",
    "configs": {
      "model": "test-model",
      "embedding_dims": 384
    }
  }
}
```

**Sources:** [src/lightmem/factory/text_embedder/factory.py:12-56]()

---

## Common Implementation Patterns

### Pattern 1: API-Based Embedder

For cloud API services (similar to OpenAI implementation):

- Use HTTP client libraries (e.g., `openai`, `httpx`)
- Handle API authentication and base URLs from config
- Track token usage from API responses
- Implement retry logic for transient failures
- Batch requests when API supports it

**Reference:** [src/lightmem/factory/text_embedder/openai.py:8-53]()

### Pattern 2: Local Model Embedder

For locally-run models (similar to HuggingFace implementation):

- Load model during initialization
- Use model-specific tokenization and encoding
- Consider caching for repeated embeddings
- Handle both direct model usage and API endpoints
- Convert outputs to list format if needed

**Reference:** [src/lightmem/factory/text_embedder/huggingface.py:7-62]()

### Pattern 3: Hybrid Approach

Support both local and API modes based on config:

- Check config for API endpoint URL
- Switch between local model and API client
- Maintain consistent interface regardless of mode
- Example: HuggingFace embedder checks `huggingface_base_url` [src/lightmem/factory/text_embedder/huggingface.py:12-19]()

**Sources:** [src/lightmem/factory/text_embedder/openai.py:8-53](), [src/lightmem/factory/text_embedder/huggingface.py:7-62]()

---

## Factory Pattern Details

**Dynamic Import Mechanism:**

The factory uses Python's `importlib` to dynamically load your class at runtime:

1. **Class Path Parsing** [src/lightmem/factory/text_embedder/factory.py:34-38]():
   - Split `"module.path.ClassName"` into module and class name
   - Use `rsplit('.', 1)` to separate at the last dot

2. **Module Import** [src/lightmem/factory/text_embedder/factory.py:38]():
   - Call `import_module(module_path)` to load module

3. **Class Retrieval** [src/lightmem/factory/text_embedder/factory.py:39]():
   - Use `getattr(module, class_name)` to get class object

4. **Instantiation** [src/lightmem/factory/text_embedder/factory.py:40-43]():
   - Call class constructor with or without config

**Error Handling:**

The factory provides clear error messages for:
- Unsupported model names [src/lightmem/factory/text_embedder/factory.py:28-32]()
- Import failures [src/lightmem/factory/text_embedder/factory.py:45-48]()
- Missing classes [src/lightmem/factory/text_embedder/factory.py:49-52]()
- Instantiation errors [src/lightmem/factory/text_embedder/factory.py:53-56]()

**Sources:** [src/lightmem/factory/text_embedder/factory.py:11-57]()

---

## Best Practices

1. **Dimension Consistency:**
   - Store `embedding_dims` in config and validate all outputs match this dimension
   - See [src/lightmem/factory/text_embedder/huggingface.py:18]() for auto-detection from model

2. **Batch Processing:**
   - Implement efficient batch processing when `text` is a list
   - Single API call for multiple texts is more efficient than multiple calls
   - Example: [src/lightmem/factory/text_embedder/openai.py:34-41]()

3. **Text Preprocessing:**
   - Handle newlines and special characters consistently
   - Example: [src/lightmem/factory/text_embedder/openai.py:28-29]() replaces newlines with spaces

4. **Statistics Tracking:**
   - Always increment counters for monitoring and debugging
   - Track meaningful metrics (calls, tokens, errors)

5. **Configuration Validation:**
   - Validate required config fields in `from_config()` or `validate_config()`
   - Provide clear error messages for missing configuration
   - Example: [src/lightmem/factory/text_embedder/huggingface.py:26-35]()

6. **Documentation:**
   - Document expected configuration fields
   - Provide usage examples
   - List any external dependencies

**Sources:** [src/lightmem/factory/text_embedder/huggingface.py:7-62](), [src/lightmem/factory/text_embedder/openai.py:8-53]()

---

## Troubleshooting

| Issue | Likely Cause | Solution |
|-------|--------------|----------|
| `ValueError: Unsupported compressor model` | Model name not in `_MODEL_MAPPING` | Add entry to factory mapping |
| `ImportError: Could not import` | Wrong module path or missing file | Check file location and class path string |
| `AttributeError: class not found` | Class name typo or wrong name | Verify class name matches path |
| Model name not accepted in config | Not in `_model_list` | Add to `TextEmbedderConfig._model_list` |
| Dimension mismatch errors | Inconsistent embedding dimensions | Set and validate `embedding_dims` in config |

**Sources:** [src/lightmem/factory/text_embedder/factory.py:28-56](), [src/lightmem/configs/text_embedder/base.py:18-24]()

---

