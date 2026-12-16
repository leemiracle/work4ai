<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [mkdocs.yml](mkdocs.yml)
- [outlines/backends/outlines_core.py](outlines/backends/outlines_core.py)
- [outlines/generator.py](outlines/generator.py)
- [outlines/models/base.py](outlines/models/base.py)
- [outlines/models/tokenizer.py](outlines/models/tokenizer.py)
- [outlines/models/transformers.py](outlines/models/transformers.py)
- [outlines/processors/__init__.py](outlines/processors/__init__.py)
- [outlines/processors/base_logits_processor.py](outlines/processors/base_logits_processor.py)
- [outlines/processors/tensor_adapters/__init__.py](outlines/processors/tensor_adapters/__init__.py)
- [outlines/types/__init__.py](outlines/types/__init__.py)
- [outlines/types/dsl.py](outlines/types/dsl.py)
- [outlines/types/json_schema_utils.py](outlines/types/json_schema_utils.py)
- [tests/backends/test_backends.py](tests/backends/test_backends.py)
- [tests/backends/test_outlines_core.py](tests/backends/test_outlines_core.py)
- [tests/models/test_tokenizer.py](tests/models/test_tokenizer.py)
- [tests/models/test_transformers.py](tests/models/test_transformers.py)
- [tests/processors/test_base_processor.py](tests/processors/test_base_processor.py)
- [tests/processors/test_tensor_adapters.py](tests/processors/test_tensor_adapters.py)
- [tests/test_generator.py](tests/test_generator.py)
- [tests/types/test_dsl.py](tests/types/test_dsl.py)
- [tests/types/test_json_schema_utils.py](tests/types/test_json_schema_utils.py)

</details>



This glossary defines the core technical terms, implementation details, and domain concepts used throughout the Outlines codebase. It serves as a reference for onboarding engineers to understand the internal mechanics of structured generation.

## Core Concepts

### Steerable Model
A **Steerable Model** is a local Large Language Model (LLM) where Outlines has direct access to the next-token probability distribution (logits) during the sampling process [outlines/models/base.py:12-25](). By intercepting these logits, Outlines can apply a mask to zero out tokens that would violate the requested structure.
*   **Implementations**: `Transformers` [outlines/models/transformers.py:198-214](), `LlamaCpp` [outlines/models/llamacpp.py:151-170](), and `MLXLM` [outlines/models/mlxlm.py:101-118]().

### Black Box Model
A **Black Box Model** refers to models accessed via an API (like OpenAI or Anthropic) where the internal logits are not directly accessible [outlines/models/base.py:102-115](). For these models, Outlines relies on the provider's native structured output capabilities (e.g., JSON mode or Tool Calling) or server-side guided decoding.

### Structured Generation Backend
The logic responsible for determining which tokens are valid at any given point in the generation sequence. Outlines supports multiple backends:
*   **Outlines Core**: The default backend using Finite State Machines (FSMs) and an `Index` to map valid strings to token IDs [outlines/backends/outlines_core.py:176-192]().
*   **XGrammar**: A high-performance grammar-based backend.
*   **LLGuidance**: A backend focused on guidance for various schema types.

---

## Technical Components

### Generator
The `Generator` is the primary entry point for users [outlines/generator.py:22-45](). It encapsulates a model and a structured generation backend to produce valid outputs.
*   **SteerableGenerator**: Uses a `LogitsProcessor` to mask tokens on local models [outlines/generator.py:112-135]().
*   **BlackBoxGenerator**: Passes constraints to API providers [outlines/generator.py:285-300]().

### Logits Processor
A class that implements the `OutlinesLogitsProcessor` interface to modify the probability distribution of the next token [outlines/processors/base_logits_processor.py:14-23]().
*   **Function**: It takes `input_ids` and current `logits`, then returns "biased" logits where invalid tokens have been assigned a value of $-\infty$ [outlines/processors/base_logits_processor.py:58-83]().
*   **Implementation**: `OutlinesCoreLogitsProcessor` uses an `Index` and a `Guide` to track the current state of the FSM [outlines/backends/outlines_core.py:19-36]().

### Term (DSL)
A `Term` is the base class for the Outlines Regular Expression Domain Specific Language (DSL) [outlines/types/dsl.py:82-102](). Terms represent structured constraints that can be converted into regex patterns.
*   **Types**: `Regex`, `String`, `Choice`, `CFG`, and `JsonSchema` [outlines/types/dsl.py:211-250]().
*   **Combinators**: Terms can be combined using operators like `+` (Sequence) and `|` (Alternatives) [outlines/types/dsl.py:104-126]().

### Tensor Adapter
Because Outlines supports multiple local backends (PyTorch, NumPy, MLX), it uses `TensorAdapterImplementation` to perform tensor operations (like `unsqueeze`, `concatenate`, or `to_device`) in a library-agnostic way [outlines/processors/tensor_adapters/__init__.py:10-25]().

---

## Data Flow Diagrams

### From Python Type to Token Masking
The following diagram illustrates how a Python type (like a Pydantic model) is transformed into the low-level masks applied during inference.

**Natural Language to Code Entity Space: The Steering Pipeline**
```mermaid
graph TD
    subgraph "Python Space"
        A["Pydantic Model / Type"] --> B["python_types_to_terms()"]
        B --> C["Term (JsonSchema)"]
    end

    subgraph "Constraint Space"
        C --> D["to_regex()"]
        D --> E["outlines_core.Index"]
        E --> F["outlines_core.Guide"]
    end

    subgraph "Inference Space"
        F --> G["OutlinesCoreLogitsProcessor"]
        H["Model Logits"] --> G
        G --> I["apply_token_bitmask_inplace()"]
        I --> J["Masked Logits"]
    end
```
**Sources**: [outlines/types/dsl.py:10-13](), [outlines/backends/outlines_core.py:19-36](), [outlines/backends/outlines_core.py:104-122]()

---

### Model Integration Architecture
This diagram shows how different model types are unified under the `Model` and `ModelTypeAdapter` interfaces.

**Model Abstraction Hierarchy**
```mermaid
graph DT
    subgraph "Base Interfaces"
        BASE_M["Model (Base Class)"]
        BASE_A["ModelTypeAdapter"]
    end

    subgraph "Transformers Implementation"
        T_MOD["Transformers (Model)"] -- "uses" --> T_TOK["TransformerTokenizer"]
        T_MOD -- "uses" --> T_ADP["TransformersTypeAdapter"]
    end

    subgraph "LlamaCpp Implementation"
        L_MOD["LlamaCpp (Model)"] -- "uses" --> L_TOK["LlamaCppTokenizer"]
        L_MOD -- "uses" --> L_ADP["LlamaCppTypeAdapter"]
    end

    BASE_M <|-- T_MOD
    BASE_M <|-- L_MOD
    BASE_A <|-- T_ADP
    BASE_A <|-- L_ADP
```
**Sources**: [outlines/models/base.py:12-40](), [outlines/models/transformers.py:133-138](), [outlines/models/transformers.py:198-214](), [outlines/models/llamacpp.py:151-170]()

---

## Key Terms Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **FSM** | Finite State Machine used to validate if a sequence of tokens matches a regex. | [outlines/backends/outlines_core.py:5-6]() |
| **Vocabulary** | A mapping between tokens and their string representations, cleaned for the backend. | [outlines/backends/outlines_core.py:206-215]() |
| **Index** | A pre-compiled data structure that maps FSM states to allowed token IDs. | [outlines/backends/outlines_core.py:88-89]() |
| **Guide** | An object that tracks the current state of an FSM during a single generation. | [outlines/backends/outlines_core.py:79-82]() |
| **Tokenization** | The process of converting text to token IDs via a `Tokenizer` protocol. | [outlines/models/tokenizer.py:15-30]() |
| **Application** | A high-level wrapper combining a prompt template and an output type. | [outlines/generator.py:48-60]() |

**Sources**: [outlines/backends/outlines_core.py:5-100](), [outlines/models/tokenizer.py:15-30](), [outlines/generator.py:22-60]()