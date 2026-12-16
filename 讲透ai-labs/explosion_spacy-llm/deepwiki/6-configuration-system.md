<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-llm · page 6 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.cfg](setup.cfg)
- [spacy_llm/compat.py](spacy_llm/compat.py)
- [spacy_llm/models/langchain/model.py](spacy_llm/models/langchain/model.py)
- [spacy_llm/tests/models/test_langchain.py](spacy_llm/tests/models/test_langchain.py)
- [usage_examples/README.md](usage_examples/README.md)

</details>



## Purpose and Scope

This document covers the declarative configuration system that enables spacy-llm to integrate with spaCy's pipeline architecture. The configuration system allows users to define LLM pipelines using `.cfg` files rather than imperative Python code, leveraging spaCy's built-in configuration framework and the registry pattern.

For information about individual tasks and models, see [Tasks](#4) and [Models](#5). For details about the registry system implementation, see [Registry System](#3.4).

## Configuration Architecture

The spacy-llm configuration system is built on top of spaCy's configuration framework, which uses the `confection` library for type-safe configuration parsing and dependency injection.

### Configuration Flow

```mermaid
graph TD
    A["config.cfg"] --> B["confection.Config"]
    B --> C["spaCy Registry System"]
    C --> D["Entry Points Resolution"]
    D --> E["spacy_factories"]
    D --> F["spacy_misc"]
    
    E --> G["make_llm factory"]
    F --> H["fewshot_reader"]
    F --> I["file_reader"]
    
    C --> J["@llm_tasks Registry"]
    C --> K["@llm_models Registry"]
    C --> L["@llm_queries Registry"]
    
    J --> M["Task Instance"]
    K --> N["Model Instance"]
    L --> O["Query Function"]
    
    G --> P["LLMWrapper Component"]
    M --> P
    N --> P
    O --> P
```

**Configuration Resolution Process**: This diagram shows how spacy-llm's configuration system resolves configuration files into runtime components through spaCy's registry system and entry points.

*Sources: [setup.cfg:37-42](), [spacy_llm/models/langchain/model.py:173-184]()*

### Component Registration Architecture

```mermaid
graph TB
    subgraph "Entry Points System"
        A["setup.cfg entry_points"]
        B["spacy_factories"]
        C["spacy_misc"]
    end
    
    subgraph "Registry Decorators"
        D["@registry.llm_tasks"]
        E["@registry.llm_models"]
        F["@registry.llm_queries"]
    end
    
    subgraph "Factory Functions"
        G["make_llm"]
        H["fewshot_reader"]
        I["file_reader"]
    end
    
    subgraph "Component Instances"
        J["LLMWrapper"]
        K["Task Classes"]
        L["Model Classes"]
        M["Query Functions"]
    end
    
    A --> B
    A --> C
    B --> G
    C --> H
    C --> I
    
    D --> K
    E --> L
    F --> M
    
    G --> J
    K --> J
    L --> J
    M --> J
```

**Registry and Factory System**: This diagram illustrates how spacy-llm components are registered and instantiated through spaCy's factory system and custom registries.

*Sources: [setup.cfg:37-42](), [spacy_llm/models/langchain/model.py:153-171]()*

## Configuration File Structure

### Basic Configuration Syntax

spacy-llm configurations follow spaCy's INI-style format with registry references:

```ini
[nlp]
lang = "en"
pipeline = ["llm"]

[components]

[components.llm]
factory = "llm"

[components.llm.task]
@llm_tasks = "spacy.TextCat.v1"
labels = "POSITIVE,NEGATIVE"

[components.llm.model]
@llm_models = "spacy.GPT-3-5.v1"
config = {"temperature": 0.3}
```

### Registry Reference Resolution

The configuration system uses registry references (prefixed with `@`) to resolve components:

| Registry Type | Purpose | Example |
|---------------|---------|---------|
| `@llm_tasks` | Task implementations | `spacy.TextCat.v1` |
| `@llm_models` | Model providers | `spacy.GPT-3-5.v1` |
| `@llm_queries` | Query functions | `spacy.CallLangChain.v1` |
| `@llm_misc` | Utility functions | `spacy.FewShotReader.v1` |

*Sources: [usage_examples/README.md:88-93](), [spacy_llm/models/langchain/model.py:173-184]()*

## Configuration Sources and Loading

### Entry Points Configuration

The package defines entry points in `setup.cfg` that register core factories:

```ini
[options.entry_points]
spacy_factories =
    llm = spacy_llm.pipeline.llm:make_llm
spacy_misc =
    spacy.FewShotReader.v1 = spacy_llm.registry:fewshot_reader
    spacy.FileReader.v1 = spacy_llm.registry:file_reader
```

### Dependency Management

The configuration system handles optional dependencies through conditional imports:

| Dependency | Configuration Impact | Registry Effect |
|------------|---------------------|-----------------|
| `langchain` | Enables LangChain models | Registers `langchain.*` models |
| `transformers` | Enables HuggingFace models | Registers local model support |
| `torch` | Enables GPU acceleration | Affects model initialization |

*Sources: [setup.cfg:37-42](), [spacy_llm/compat.py:20-53]()*

## Component Configuration Patterns

### Task Configuration

```mermaid
graph LR
    A["@llm_tasks reference"] --> B["Registry Lookup"]
    B --> C["Task Factory Function"]
    C --> D["Task Instance"]
    
    E["Configuration Parameters"] --> C
    F["labels"] --> E
    G["examples"] --> E
    H["template"] --> E
```

**Task Configuration Resolution**: Shows how task configurations are resolved from registry references to instantiated task objects.

### Model Configuration

```mermaid
graph LR
    A["@llm_models reference"] --> B["Registry Lookup"]
    B --> C["Model Factory Function"]
    C --> D["Model Instance"]
    
    E["Configuration Parameters"] --> C
    F["name"] --> E
    G["config"] --> E
    H["context_length"] --> E
```

**Model Configuration Resolution**: Shows how model configurations are resolved from registry references to instantiated model objects.

*Sources: [spacy_llm/models/langchain/model.py:116-143](), [usage_examples/README.md:106-110]()*

## Advanced Configuration Features

### Dynamic Model Registration

The LangChain integration demonstrates dynamic model registration:

```python
@staticmethod
def register_models() -> None:
    """Registers APIs supported by langchain (one API is registered as one model)."""
    if not has_langchain or any([
        (handle.startswith("langchain"))
        for handle in registry.llm_models.get_all()
    ]):
        return
    
    for class_id, cls in LangChain.get_type_to_cls_dict().items():
        registry.llm_models.register(
            f"langchain.{cls.__name__}.v1",
            func=LangChain._langchain_model_maker(class_id=class_id),
        )
```

### Configuration Variable References

The configuration system supports variable references for reusing values:

```ini
[components.llm.task]
@llm_tasks = "spacy.TextCat.v1"
labels = "POSITIVE,NEGATIVE"

[components.llm.model]
@llm_models = "RandomClassification.v1"
labels = ${components.llm.task.labels}  # Reference to task labels
```

*Sources: [spacy_llm/models/langchain/model.py:153-171](), [usage_examples/README.md:154-164]()*

## Configuration Validation and Type Safety

### Pydantic Integration

The system uses Pydantic for configuration validation:

```python
from confection import SimpleFrozenDict
from ...compat import ExtraError, ValidationError

class LangChain:
    def __init__(
        self,
        name: str,
        api: str,
        config: Dict[Any, Any],
        query: Callable[...],
        context_length: Optional[int],
    ):
        self._langchain_model = LangChain._init_langchain_model(name, api, config)
```

### Error Handling

The configuration system provides detailed error messages for invalid configurations:

- Registry reference resolution errors
- Type validation errors
- Missing dependency errors
- Invalid parameter errors

*Sources: [spacy_llm/models/langchain/model.py:25-38](), [spacy_llm/compat.py:55-66]()*

## Testing Configuration

### Test Configuration Patterns

```python
PIPE_CFG = {
    "model": {
        "@llm_models": "langchain.OpenAIChat.v1",
        "name": "gpt-3.5-turbo",
        "config": {"temperature": 0.3},
    },
    "task": {"@llm_tasks": "spacy.NoOp.v1"},
}
```

### Pytest Configuration

The system includes pytest configuration for testing:

```ini
[tool:pytest]
markers = 
    external: interacts with a (potentially cost-incurring) third-party API
    gpu: requires a GPU to run
filterwarnings =
    ignore:pkg_resources:DeprecationWarning
```

*Sources: [spacy_llm/tests/models/test_langchain.py:11-18](), [setup.cfg:64-70]()*

---

