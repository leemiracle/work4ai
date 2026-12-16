<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · page 9 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides technical guidance for developers who want to contribute to or extend the LightMem framework. It covers the project's internal organization, extension mechanisms through factory patterns, logging infrastructure, and contribution guidelines.

For usage documentation, see [Getting Started](#2). For API reference, see [API Reference](#5). For configuration details, see [Configuration Guide](#4).

---

## Purpose and Scope

This guide is intended for developers who need to:
- Understand the internal architecture and module organization
- Add new backends for memory managers, retrievers, or embedders
- Debug issues using the logging system
- Contribute code, documentation, or tests to the project

It assumes familiarity with Python development, object-oriented design patterns, and the basic concepts of LightMem covered in [Core Concepts](#3).

---

## Project Organization

### Directory Structure

LightMem follows a modular architecture with clear separation between core functionality, interfaces, experiments, and examples.

```
LightMem/
├── src/lightmem/              # Core package
│   ├── __init__.py            # Package exports
│   ├── configs/               # Configuration classes
│   │   ├── __init__.py
│   │   └── memory_configs.py  # BaseMemoryConfigs and related configs
│   ├── factory/               # Factory pattern implementations
│   │   ├── __init__.py
│   │   ├── memory_manager/    # LLM backend factories
│   │   │   ├── openai.py      # OpenAIMemoryManager
│   │   │   ├── deepseek.py    # DeepSeekMemoryManager
│   │   │   ├── ollama.py      # OllamaMemoryManager
│   │   │   ├── vllm.py        # VLLMMemoryManager
│   │   │   ├── vllm_offline.py # VLLMOfflineMemoryManager
│   │   │   └── transformers.py # TransformersMemoryManager
│   │   ├── pre_compressor/    # Pre-compression backends
│   │   │   ├── llmlingua2.py  # LLMLingua2PreCompressor
│   │   │   └── entropy_compress.py # EntropyPreCompressor
│   │   ├── embedder/          # Embedding backends
│   │   │   ├── text_embedder.py
│   │   │   └── mm_embedder.py
│   │   └── retriever/         # Retrieval backends
│   │       ├── embedding_retriever.py
│   │       └── context_retriever.py
│   ├── memory/                # Core memory management logic
│   │   ├── lightmem.py        # LightMemory main class
│   │   ├── memory_manager.py  # Base MemoryManager
│   │   ├── message_normalizer.py
│   │   ├── topic_segmenter.py
│   │   └── buffer_managers.py # SenMemBufferManager, ShortMemBufferManager
│   └── memory_toolkits/       # Utility functions
│       ├── logging_utils.py   # Logging configuration
│       ├── memory_entry.py    # MemoryEntry dataclass
│       └── utils.py           # Helper functions
├── mcp/                       # MCP server integration
│   └── server.py              # FastMCP server implementation
├── experiments/               # Evaluation scripts
│   ├── locomo/                # LoCoMo dataset experiments
│   ├── longmemeval/           # LongMemEval experiments
│   ├── run_lightmem_qwen.py
│   ├── run_lightmem_gpt.py
│   └── run_lightmem_transformers.py
├── examples/                  # Configuration examples
│   └── example.json           # Sample configuration
├── datasets/                  # Benchmark datasets
├── tutorial-notebooks/        # Jupyter tutorial notebooks
└── tests/                     # Unit and integration tests (if present)
```

**Sources:** [README.md:136-147]()

### Module Dependency Map

The following diagram shows how core modules depend on each other. Factory modules are decoupled from the core logic, allowing new backends to be added without modifying existing code.

```mermaid
graph TB
    subgraph "Application Layer"
        LightMemory["LightMemory<br/>memory/lightmem.py"]
        MCPServer["MCP Server<br/>mcp/server.py"]
    end
    
    subgraph "Configuration Layer"
        BaseMemoryConfigs["BaseMemoryConfigs<br/>configs/memory_configs.py"]
        PreCompressorConfig["PreCompressorConfig"]
        MemoryManagerConfig["MemoryManagerConfig"]
        TextEmbedderConfig["TextEmbedderConfig"]
        RetrieverConfig["RetrieverConfig"]
    end
    
    subgraph "Core Processing Layer"
        MessageNormalizer["MessageNormalizer<br/>memory/message_normalizer.py"]
        PreCompressor["PreCompressor<br/>Base Class"]
        TopicSegmenter["TopicSegmenter<br/>memory/topic_segmenter.py"]
        SenMemBuffer["SenMemBufferManager<br/>memory/buffer_managers.py"]
        ShortMemBuffer["ShortMemBufferManager<br/>memory/buffer_managers.py"]
    end
    
    subgraph "Factory Layer"
        PreCompFactory["PreCompressorFactory<br/>factory/pre_compressor/"]
        MemMgrFactory["MemoryManagerFactory<br/>factory/memory_manager/"]
        EmbedFactory["TextEmbedderFactory<br/>factory/embedder/"]
        RetFactory["RetrieverFactory<br/>factory/retriever/"]
    end
    
    subgraph "Backend Implementations"
        LLMLingua2["llmlingua2.py"]
        OpenAIManager["openai.py"]
        OllamaManager["ollama.py"]
        HFEmbedder["text_embedder.py"]
        QdrantRet["embedding_retriever.py"]
        BM25Ret["context_retriever.py"]
    end
    
    subgraph "Storage Layer"
        HistoryDB["history.db<br/>SQLite"]
        QdrantVectorDB["Qdrant<br/>Vector Store"]
        KVCache["kv_cache.db<br/>SQLite"]
    end
    
    subgraph "Utilities"
        LoggingUtils["logging_utils.py<br/>memory_toolkits/"]
        MemoryEntry["MemoryEntry<br/>memory_toolkits/memory_entry.py"]
    end
    
    MCPServer --> LightMemory
    LightMemory --> BaseMemoryConfigs
    BaseMemoryConfigs --> PreCompressorConfig
    BaseMemoryConfigs --> MemoryManagerConfig
    BaseMemoryConfigs --> TextEmbedderConfig
    BaseMemoryConfigs --> RetrieverConfig
    
    LightMemory --> MessageNormalizer
    LightMemory --> PreCompFactory
    LightMemory --> TopicSegmenter
    LightMemory --> SenMemBuffer
    LightMemory --> ShortMemBuffer
    LightMemory --> MemMgrFactory
    LightMemory --> EmbedFactory
    LightMemory --> RetFactory
    
    PreCompFactory --> LLMLingua2
    MemMgrFactory --> OpenAIManager
    MemMgrFactory --> OllamaManager
    EmbedFactory --> HFEmbedder
    RetFactory --> QdrantRet
    RetFactory --> BM25Ret
    
    LightMemory --> HistoryDB
    RetFactory --> QdrantVectorDB
    LightMemory --> KVCache
    
    LightMemory --> LoggingUtils
    LightMemory --> MemoryEntry
```

**Sources:** [README.md:136-147]()

### Design Patterns

LightMem employs several key design patterns:

| Pattern | Implementation | Purpose |
|---------|----------------|---------|
| **Factory Pattern** | `PreCompressorFactory`, `MemoryManagerFactory`, `TextEmbedderFactory`, `RetrieverFactory` | Dynamic backend selection based on configuration without tight coupling |
| **Singleton (Lazy)** | MCP server's `LightMemory` instance initialization | Share single memory instance across all MCP tool calls |
| **Strategy Pattern** | `retrieve_strategy` (`embedding`, `context`, `hybrid`) | Runtime selection of retrieval algorithms |
| **Template Method** | Base classes for `MemoryManager`, `PreCompressor`, etc. | Define extension interface while allowing backend-specific implementation |
| **Buffer Pattern** | `SenMemBufferManager`, `ShortMemBufferManager` | Accumulate messages before triggering expensive extraction operations |
| **Dataclass Pattern** | `MemoryEntry`, config classes | Immutable, type-safe data structures with automatic serialization |

**Sources:** [README.md:149-161]()

---

## Extending LightMem

### Extension Architecture

LightMem's factory pattern enables developers to add new backends without modifying core logic. Each component type has a factory that maps configuration strings to implementation classes.

```mermaid
graph LR
    subgraph "Extension Process"
        UserConfig["User Configuration<br/>config.json"]
        ConfigClass["Config Class<br/>e.g., MemoryManagerConfig"]
        Factory["Factory Class<br/>e.g., MemoryManagerFactory"]
        Registry["Backend Registry<br/>_REGISTRY dict"]
        ImplClass["Implementation Class<br/>e.g., OllamaMemoryManager"]
        Instance["Instance<br/>Ready to Use"]
    end
    
    UserConfig -->|"loads"| ConfigClass
    ConfigClass -->|"model_name field"| Factory
    Factory -->|"lookup in"| Registry
    Registry -->|"instantiate"| ImplClass
    ImplClass -->|"returns"| Instance
```

The registry pattern allows registration at import time:

```python
# In factory module __init__.py
_REGISTRY = {}

def register(name):
    def decorator(cls):
        _REGISTRY[name] = cls
        return cls
    return decorator
```

Each backend implementation:
1. Inherits from the appropriate base class
2. Implements required abstract methods
3. Registers itself with a unique name
4. Provides a factory method or constructor accepting configuration

**Sources:** [README.md:149-161]()

### Factory Implementation Pattern

All factories follow a consistent structure. Here's the typical pattern:

```mermaid
classDiagram
    class BaseClass {
        <<abstract>>
        +process(input)
        +validate()
    }
    
    class Factory {
        +_REGISTRY dict
        +register(name) decorator
        +create(config) BaseClass
    }
    
    class BackendA {
        +process(input)
        +validate()
    }
    
    class BackendB {
        +process(input)
        +validate()
    }
    
    class ConfigClass {
        +model_name str
        +configs dict
    }
    
    BaseClass <|-- BackendA
    BaseClass <|-- BackendB
    Factory --> BaseClass : creates
    Factory --> BackendA : registers
    Factory --> BackendB : registers
    ConfigClass --> Factory : used by
```

**Sources:** Based on architecture diagrams and [README.md:149-161]()

---

## Adding New Memory Managers

Memory managers are LLM backends responsible for extracting structured memories from conversation messages. They must implement the `MemoryManager` base class interface.

### Step 1: Create Implementation File

Create a new file in `src/lightmem/factory/memory_manager/` with your backend name, e.g., `custom_llm.py`.

### Step 2: Implement MemoryManager Interface

Your class must inherit from the base `MemoryManager` class and implement required methods:

```python
# Reference the base class structure
# src/lightmem/memory/memory_manager.py contains the base class
```

Key methods to implement:

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `extract_metadata()` | Extract keywords, entities, topics from messages | `messages: List[Dict]` | `Dict` with metadata fields |
| `extract_summary()` | Generate text summary of conversation segment | `messages: List[Dict]` | `str` summary |
| `update_memories()` | Merge/update existing memories based on new info | `existing: List[MemoryEntry]`, `new: List[MemoryEntry]` | `List[MemoryEntry]` |
| `_call_llm()` | Internal method to invoke the LLM API | `prompt: str`, `**kwargs` | `str` response |

**Sources:** Based on factory pattern in [README.md:149-161]()

### Step 3: Register the Backend

Use the registration decorator pattern (or manual registration):

```python
# Example structure based on existing backends
from lightmem.memory.memory_manager import MemoryManager

class CustomLLMMemoryManager(MemoryManager):
    def __init__(self, config: dict):
        super().__init__(config)
        # Initialize your LLM client
        self.client = initialize_custom_llm(config)
    
    def extract_metadata(self, messages):
        # Implementation
        pass
    
    def extract_summary(self, messages):
        # Implementation
        pass
    
    def update_memories(self, existing, new):
        # Implementation
        pass
```

### Step 4: Add to Factory Registry

In `src/lightmem/factory/memory_manager/__init__.py`, import and register your backend:

```python
# Add to imports
from .custom_llm import CustomLLMMemoryManager

# Add to registry (if using manual registration)
_REGISTRY['custom_llm'] = CustomLLMMemoryManager
```

### Step 5: Configuration

Users can now specify your backend in configuration:

```json
{
  "memory_manager": {
    "model_name": "custom_llm",
    "configs": {
      "api_key": "...",
      "endpoint": "...",
      "model": "custom-model-v1"
    }
  }
}
```

### Example: Existing Backends Reference

Study existing implementations for patterns:

- **OpenAI Backend:** [src/lightmem/factory/memory_manager/openai.py]() - Uses OpenAI API with retry logic
- **Ollama Backend:** [src/lightmem/factory/memory_manager/ollama.py]() - Local model via Ollama API
- **vLLM Offline:** [src/lightmem/factory/memory_manager/vllm_offline.py]() - Direct vLLM library integration
- **Transformers:** [src/lightmem/factory/memory_manager/transformers.py]() - HuggingFace Transformers auto-loading

**Sources:** [README.md:50-51](), [README.md:149-161]()

---

## Adding New Retrievers

Retrievers handle querying the stored memories. LightMem supports two types: embedding-based (vector search) and context-based (keyword search).

### Retriever Types

| Type | Use Case | Base Location | Example Implementation |
|------|----------|---------------|------------------------|
| **Embedding Retriever** | Semantic similarity search | `factory/retriever/embedding_retriever.py` | Qdrant vector database |
| **Context Retriever** | Keyword/BM25 search | `factory/retriever/context_retriever.py` | BM25 algorithm |

### Step 1: Choose Retriever Type

Decide whether your retriever is embedding-based or context-based:

- **Embedding retriever:** Requires vector similarity calculation (cosine, dot product, etc.)
- **Context retriever:** Operates on text/tokens directly (TF-IDF, BM25, etc.)

### Step 2: Implement Base Class Methods

For an **embedding retriever**:

Key methods to implement:

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `insert()` | Add memory with vector embedding | `id: str`, `vector: List[float]`, `metadata: Dict` | `None` |
| `search()` | Find similar vectors | `query_vector: List[float]`, `limit: int`, `filters: Dict` | `List[Dict]` with scores |
| `delete()` | Remove memory by ID | `id: str` | `None` |
| `update()` | Update existing memory | `id: str`, `vector: List[float]`, `metadata: Dict` | `None` |

For a **context retriever**:

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `index()` | Add document to search index | `id: str`, `text: str`, `metadata: Dict` | `None` |
| `search()` | Search by keywords | `query: str`, `limit: int`, `filters: Dict` | `List[Dict]` with scores |
| `delete()` | Remove document by ID | `id: str` | `None` |

### Step 3: Handle Connection and Persistence

Your retriever must manage:
- Connection initialization (to database, index file, etc.)
- State persistence across sessions
- Cleanup/closing of resources

Example structure:

```python
class CustomRetriever:
    def __init__(self, config: dict):
        self.config = config
        self.collection_name = config.get('collection_name')
        self.client = self._initialize_client(config)
    
    def _initialize_client(self, config):
        # Setup connection to your storage backend
        pass
    
    def insert(self, id, vector, metadata):
        # Add to index
        pass
    
    def search(self, query_vector, limit=10, filters=None):
        # Query and return results
        pass
```

### Step 4: Register and Configure

Add to the appropriate factory in `src/lightmem/factory/retriever/` and update configuration schema.

Configuration example:

```json
{
  "index_strategy": "embedding",
  "embedding_retriever": {
    "model_name": "custom_vector_db",
    "configs": {
      "collection_name": "my_memories",
      "connection_string": "...",
      "embedding_model_dims": 384
    }
  }
}
```

### BM25 Context Retriever Implementation Reference

The BM25 implementation provides a good reference for context retrievers. It uses the `rank-bm25` library and maintains an in-memory index with disk persistence.

Key features to note:
- Tokenization strategy (important for retrieval quality)
- Parameter tuning (`k1`, `b` parameters for BM25)
- Index serialization for persistence
- Metadata filtering support

**Sources:** [README.md:149-161](), configuration details from [README.md:470-481]()

---

## Adding New Embedders

Embedders convert text (or multimodal content) into vector representations for semantic search.

### Embedder Architecture

```mermaid
graph TB
    subgraph "Text Embedder Flow"
        TextInput["Text Input"]
        TextEmbed["TextEmbedder<br/>factory/embedder/text_embedder.py"]
        HFBackend["HuggingFace Backend"]
        OpenAIBackend["OpenAI Backend"]
        Vector["Vector Output<br/>List[float]"]
    end
    
    subgraph "Multimodal Embedder Flow"
        MMInput["Image/Audio/Video Input"]
        MMEmbed["MMEmbedder<br/>factory/embedder/mm_embedder.py"]
        CLIPBackend["CLIP Backend"]
        MMVector["Vector Output<br/>List[float]"]
    end
    
    TextInput --> TextEmbed
    TextEmbed --> HFBackend
    TextEmbed --> OpenAIBackend
    HFBackend --> Vector
    OpenAIBackend --> Vector
    
    MMInput --> MMEmbed
    MMEmbed --> CLIPBackend
    CLIPBackend --> MMVector
```

### Step 1: Determine Embedder Type

- **Text embedder:** For text-only content (most common)
- **Multimodal embedder:** For images, audio, video, or mixed modalities

### Step 2: Implement Embedder Interface

Key methods:

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `embed()` | Convert input to vector | `text: str` or `content: Any` | `List[float]` |
| `embed_batch()` | Batch processing for efficiency | `texts: List[str]` | `List[List[float]]` |
| `get_embedding_dim()` | Return vector dimensionality | `None` | `int` |

### Step 3: Handle Model Loading and Resources

Considerations:
- Model loading (from disk, API, etc.)
- Device placement (CPU/GPU/MPS)
- Memory management for large models
- Batch size optimization
- Caching for repeated embeddings

Example structure:

```python
class CustomEmbedder:
    def __init__(self, config: dict):
        self.model_path = config.get('model')
        self.device = config.get('device', 'cpu')
        self.batch_size = config.get('batch_size', 32)
        self.model = self._load_model()
    
    def _load_model(self):
        # Load embedding model
        pass
    
    def embed(self, text: str) -> List[float]:
        # Single text embedding
        pass
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        # Batch processing
        pass
    
    def get_embedding_dim(self) -> int:
        return self.embedding_dim
```

### Step 4: Normalize Output Vectors

Ensure consistent vector properties:
- **Dimensionality:** Match configured `embedding_dims`
- **Normalization:** Consider L2 normalization for cosine similarity
- **Data type:** Return as Python list of floats
- **Determinism:** Same input should produce same output

### Step 5: Configuration Integration

Configuration example:

```json
{
  "text_embedder": {
    "model_name": "custom_embedder",
    "configs": {
      "model": "/path/to/model",
      "embedding_dims": 768,
      "device": "cuda",
      "batch_size": 64,
      "normalize": true
    }
  }
}
```

### Existing Embedder References

- **HuggingFace Embedder:** Uses SentenceTransformers library with automatic model loading
- **OpenAI Embedder:** API-based with retry logic and rate limiting

**Sources:** [README.md:158-160](), [README.md:217-222]()

---

## Logging and Debugging

### Logging System Architecture

LightMem uses Python's standard `logging` module with a custom configuration system that supports per-module log levels, multiple output handlers, and structured logging.

```mermaid
graph TB
    subgraph "Logging Configuration"
        LogConfig["logging config<br/>in BaseMemoryConfigs"]
        InitLogging["init_logging()<br/>logging_utils.py"]
        ApplyConfig["apply_logging_config()<br/>logging_utils.py"]
    end
    
    subgraph "Logger Hierarchy"
        RootLogger["Root Logger<br/>lightmem"]
        MemoryLogger["lightmem.memory"]
        FactoryLogger["lightmem.factory"]
        UtilsLogger["lightmem.memory_toolkits"]
    end
    
    subgraph "Handlers"
        ConsoleHandler["StreamHandler<br/>Console Output"]
        FileHandler["FileHandler<br/>log_dir/lightmem.log"]
        TimedRotatingHandler["TimedRotatingFileHandler<br/>Daily rotation"]
    end
    
    subgraph "Log Levels"
        DEBUG["DEBUG<br/>Detailed diagnostics"]
        INFO["INFO<br/>General information"]
        WARNING["WARNING<br/>Potential issues"]
        ERROR["ERROR<br/>Failures"]
    end
    
    LogConfig --> InitLogging
    InitLogging --> ApplyConfig
    ApplyConfig --> RootLogger
    RootLogger --> MemoryLogger
    RootLogger --> FactoryLogger
    RootLogger --> UtilsLogger
    
    RootLogger --> ConsoleHandler
    RootLogger --> FileHandler
    FileHandler --> TimedRotatingHandler
    
    ConsoleHandler --> DEBUG
    FileHandler --> INFO
```

**Sources:** [src/lightmem/memory_toolkits/logging_utils.py]()

### Configuring Logging

The logging system is configured through `BaseMemoryConfigs`:

| Field | Type | Purpose |
|-------|------|---------|
| `level` | `str` | Global log level: `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `console_enabled` | `bool` | Enable/disable console output |
| `file_enabled` | `bool` | Enable/disable file logging |
| `log_dir` | `str` | Directory for log files |
| `format` | `str` | Log message format string |
| `loggers` | `Dict` | Per-module log level overrides |

Example configuration:

```json
{
  "logging": {
    "level": "DEBUG",
    "console_enabled": true,
    "file_enabled": true,
    "log_dir": "./logs/20250110_143022",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "loggers": {
      "lightmem.memory": "DEBUG",
      "lightmem.factory.memory_manager": "INFO",
      "lightmem.factory.retriever": "WARNING"
    }
  }
}
```

**Sources:** [README.md:233-237](), [README.md:483]()

### Using Loggers in Code

#### Getting a Logger

```python
from lightmem.memory_toolkits.logging_utils import get_logger

logger = get_logger(__name__)
```

This creates a logger with the module's name in the hierarchy (e.g., `lightmem.memory.lightmem`).

#### Logging Best Practices

| Level | Use Case | Example |
|-------|----------|---------|
| `DEBUG` | Detailed state, variable values, flow control | `logger.debug(f"Processing {len(messages)} messages")` |
| `INFO` | High-level operations, milestones | `logger.info(f"Extracted {len(memories)} memories")` |
| `WARNING` | Recoverable issues, deprecations | `logger.warning("No timestamp found, using current time")` |
| `ERROR` | Failures, exceptions | `logger.error(f"Failed to connect to Qdrant: {e}")` |

#### Structured Logging Pattern

Include relevant context in log messages:

```python
logger.debug(
    f"Buffer state: sen_tokens={sen_tokens}, "
    f"short_tokens={short_tokens}, "
    f"threshold={threshold}"
)

logger.info(
    f"Memory extraction triggered: "
    f"force_extract={force_extract}, "
    f"buffer_size={buffer_size}"
)
```

**Sources:** [src/lightmem/memory_toolkits/logging_utils.py]()

### Debugging Common Issues

#### Issue: Memories Not Being Extracted

Debug checklist:
1. Check buffer token counts: `logger.debug()` in `SenMemBufferManager` and `ShortMemBufferManager`
2. Verify `extract_threshold` is appropriate for your content
3. Ensure `force_extract=True` is used when testing
4. Check memory manager logs for LLM API errors

Relevant log locations:
- Buffer management: `lightmem.memory.buffer_managers`
- Memory extraction: `lightmem.memory.memory_manager`
- LLM calls: `lightmem.factory.memory_manager.*`

#### Issue: Retrieval Returns No Results

Debug checklist:
1. Verify embeddings are being generated: Check `lightmem.factory.embedder` logs
2. Confirm memories are indexed: Check `lightmem.factory.retriever` logs
3. Test with different `retrieve_strategy` values
4. Check vector database connection and collection name

#### Issue: Performance Problems

Enable detailed timing logs:
```python
import time
logger = get_logger(__name__)

start = time.time()
result = expensive_operation()
logger.debug(f"Operation took {time.time() - start:.2f}s")
```

Monitor:
- Pre-compression time (if enabled)
- Topic segmentation time
- LLM API latency
- Embedding generation time
- Vector search time

**Sources:** Based on architecture from diagrams and [README.md:233-237]()

### Log File Organization

When `file_enabled=True`, logs are written to:
```
<log_dir>/
├── lightmem.log              # Main log file
├── lightmem.log.2025-01-10   # Rotated log (if using rotation)
└── lightmem.log.2025-01-09   # Older rotated log
```

**Sources:** [README.md:173-237]()

---

## Contributing Guidelines

### Code Style

LightMem follows Python best practices:

- **PEP 8:** Standard Python style guide
- **Type hints:** Use type annotations for function signatures
- **Docstrings:** Use Google-style docstrings for classes and methods
- **Naming conventions:**
  - Classes: `PascalCase` (e.g., `LightMemory`, `MemoryManager`)
  - Functions/methods: `snake_case` (e.g., `add_memory`, `extract_metadata`)
  - Constants: `UPPER_SNAKE_CASE` (e.g., `DEFAULT_TIMEOUT`)
  - Private methods: `_leading_underscore` (e.g., `_call_llm`)

### Code Organization Principles

| Principle | Implementation |
|-----------|----------------|
| **Separation of Concerns** | Configuration, factory, core logic, and utilities are in separate modules |
| **Dependency Injection** | Components receive dependencies through constructors/factory methods |
| **Interface Segregation** | Small, focused base classes/interfaces for each component type |
| **Open/Closed Principle** | New backends extend without modifying existing code |

### Testing

Before submitting changes:

1. **Unit tests:** Test individual components in isolation
2. **Integration tests:** Test component interactions
3. **End-to-end tests:** Test complete workflows
4. **Example scripts:** Verify examples still work

Test file structure:
```
tests/
├── unit/
│   ├── test_memory_manager.py
│   ├── test_embedder.py
│   └── test_retriever.py
├── integration/
│   ├── test_lightmem.py
│   └── test_mcp_server.py
└── fixtures/
    └── sample_data.json
```

### Pull Request Process

1. **Fork and branch:** Create a feature branch from `main`
2. **Commit messages:** Use clear, descriptive commit messages
   - Format: `[component] Brief description`
   - Example: `[factory] Add Claude memory manager backend`
3. **Documentation:** Update relevant wiki pages and inline comments
4. **Examples:** Add configuration examples if introducing new features
5. **Changelog:** Update with your changes
6. **PR description:** Explain what, why, and how

### Adding New Features Checklist

- [ ] Implementation follows existing patterns (factory, base classes)
- [ ] Type hints added to all public methods
- [ ] Docstrings added with parameter and return value descriptions
- [ ] Logging added at appropriate levels
- [ ] Configuration schema updated if needed
- [ ] Example configuration added to `examples/`
- [ ] Tests written and passing
- [ ] Documentation updated (relevant wiki pages)
- [ ] No breaking changes to existing APIs (or documented)

### Documentation Standards

When documenting:

- **Be precise:** Use exact class/method/parameter names
- **Be concise:** Technical audience doesn't need filler
- **Include examples:** Show configuration and usage
- **Link to code:** Reference file paths and line numbers
- **Update diagrams:** Keep mermaid diagrams current

### Communication

- **Issues:** Report bugs or request features via GitHub Issues
- **Discussions:** Use GitHub Discussions for questions
- **Pull Requests:** Submit code via PRs with clear descriptions

**Sources:** [README.md:547]()

---

## Development Tools and Workflows

### Local Development Setup

```bash
# Clone repository
git clone https://github.com/zjunlp/LightMem.git
cd LightMem

# Create virtual environment
conda create -n lightmem-dev python=3.11 -y
conda activate lightmem-dev

# Install in development mode
pip install -e ".[dev]"  # Includes development dependencies

# Install optional dependencies for full functionality
pip install -e ".[mcp,llms]"
```

### Running Experiments Locally

Test your changes against benchmarks:

```bash
# Run with GPT backend
python experiments/run_lightmem_gpt.py

# Run with local model
python experiments/run_lightmem_transformers.py

# Run LoCoMo experiments
cd experiments/locomo
python search_locomo.py
```

**Sources:** [README.md:98-126]()

### MCP Server Development

Test MCP integration:

```bash
# Run MCP server locally
fastmcp run mcp/server.py:mcp --transport http --port 8000

# Test with MCP Inspector
npx @modelcontextprotocol/inspector python mcp/server.py
```

The MCP server provides a good example of using LightMem as a service. Study [mcp/server.py]() for patterns on:
- Lazy initialization
- Configuration loading
- Error handling for external interfaces
- Tool registration and documentation

**Sources:** [README.md:280-309]()

### Debugging with Notebooks

Tutorial notebooks in `tutorial-notebooks/` provide interactive development environments:

- `LightMem_Example_code.ipynb` - Code assistant scenario
- `LightMem_Example_travel.ipynb` - Travel planning scenario
- `LightMem_Example_longmemeval.ipynb` - Evaluation workflow

Use these as starting points for testing new features interactively.

**Sources:** [README.md:56-68]()

---

## Extension Points Summary

Quick reference for where to add new components:

| Component Type | Base Class Location | Factory Location | Registration Pattern |
|----------------|---------------------|------------------|----------------------|
| **Memory Manager** | `memory/memory_manager.py` | `factory/memory_manager/` | Add file, import in `__init__.py` |
| **Pre-Compressor** | `memory/pre_compressor.py` | `factory/pre_compressor/` | Add file, import in `__init__.py` |
| **Topic Segmenter** | `memory/topic_segmenter.py` | `factory/topic_segmenter/` | Add file, import in `__init__.py` |
| **Text Embedder** | `factory/embedder/text_embedder.py` | `factory/embedder/` | Add to same file or new file |
| **MM Embedder** | `factory/embedder/mm_embedder.py` | `factory/embedder/` | Add to same file or new file |
| **Embedding Retriever** | `factory/retriever/embedding_retriever.py` | `factory/retriever/` | Add to same file or new file |
| **Context Retriever** | `factory/retriever/context_retriever.py` | `factory/retriever/` | Add to same file or new file |

**Sources:** [README.md:136-161]()

---

## Additional Resources

- **Core Concepts:** See [System Architecture](#3.1) and [Memory Processing Pipeline](#3.2) for architectural understanding
- **API Reference:** See [LightMemory Class](#5.1) for method signatures and behaviors
- **Configuration:** See [Configuration Guide](#4) for all available options
- **Examples:** See [Examples and Use Cases](#8) for practical implementations

The codebase is actively developed. Check the [News section in README](#news) for recent changes and additions.

**Sources:** [README.md:43-52]()

---

