<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnterp · page 2 Core Library (nnterp) · fetched 2026-11-28 -->

# Core Library (nnterp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [docs/developing/index.md](docs/developing/index.md)
- [docs/developing/releasing.md](docs/developing/releasing.md)
- [docs/reference/api-quick-reference.md](docs/reference/api-quick-reference.md)
- [docs/usage/availability.md](docs/usage/availability.md)
- [docs/usage/index.md](docs/usage/index.md)
- [docs/usage/vocabulary.md](docs/usage/vocabulary.md)
- [nnterp/__init__.py](nnterp/__init__.py)
- [nnterp/components/state_space.py](nnterp/components/state_space.py)
- [nnterp/order.py](nnterp/order.py)
- [nnterp/standardized.py](nnterp/standardized.py)
- [site/gen_reference.py](site/gen_reference.py)
- [tests/test_order.py](tests/test_order.py)

</details>



The `nnterp` package provides a standardized interface for transformer models, building upon `nnsight`. It introduces a consistent vocabulary for model components and values, regardless of the underlying architecture. This page offers a high-level overview of the core `nnterp` library, including its standardized base, model wrappers, component system, family resolution, and helper utilities. Detailed explanations for each of these topics are provided in their respective child pages.

The primary goal of `nnterp` is to enable researchers to write interpretability code once and apply it across a wide range of transformer models, abstracting away architectural differences. This is achieved through a system of renames, envoys, and a rich component hierarchy that exposes standard values and methods.

## Standardized Base (`Standardized`)

The `Standardized` class [nnterp/standardized.py:74-84]() serves as the common base for all standardized models, regardless of the execution engine (e.g., `TransformersModel` or `VLLM`). It defines core properties and capabilities that every `nnterp` model shares. These include methods for manipulating the model's forward pass and accessing common model information.

Key features of `Standardized` include:
*   **Family Resolution**: It determines the specific family module (`nnterp.families.*`) that defines the model's architecture-specific mappings.
*   **Standardized Properties**: It exposes model configuration details (e.g., `num_layers`, `num_heads`) through a consistent interface, often allowing families to override default implementations [nnterp/standardized.py:30-55]().
*   **Standardized Capabilities**: It provides common methods for model manipulation, such as `skip_layers()` and `steer()`, which are implemented generically but can also be overridden by families [nnterp/standardized.py:57-72]().

For a deeper dive into the `Standardized` class and its methods, see [StandardizedTransformer](#2.1).

Sources: [nnterp/standardized.py]()

## Model Wrappers (`StandardizedTransformer`, `StandardizedVLLM`)

`nnterp` provides specialized wrappers for different execution environments.

*   **`StandardizedTransformer`**: This is the primary model wrapper for Hugging Face `transformers` models [nnterp/__init__.py:3-16](). It extends `nnsight.modeling.transformers.TransformersModel` and applies the `nnterp` standardization layer, including renames and envoys, to the underlying Hugging Face model. This allows for consistent access to model components and values across diverse architectures.
*   **`StandardizedVLLM`**: For models running on the vLLM engine, `nnterp` offers `StandardizedVLLM` [nnterp/__init__.py:27-28](). This wrapper provides a similar standardized interface but is tailored to the specifics of the vLLM runtime, including handling prefill and decode phases.

Both wrappers inherit from `Standardized`, ensuring a common set of functionalities.

For more details on `StandardizedTransformer`, refer to [StandardizedTransformer](#2.1). For information on `StandardizedVLLM`, see [vLLM Support](#4).

Sources: [nnterp/__init__.py](), [nnterp/standardized.py]()

## Component System

The `nnterp` component system defines a hierarchy of envoys that represent standard parts of a transformer model (e.g., `Layer`, `Attention`, `Mlp`). These components host "standard values" – specific activations or intermediate computations – that are consistently named and accessible across different model families.

### Component Hierarchy
```mermaid
graph TD
    A["Standard Envoy (nnterp.components.Standard)"] --> B["Layer (nnterp.components.Layer)"]
    A --> C["Vision (nnterp.components.Vision)"]
    B --> D["Attention (nnterp.components.Attention)"]
    B --> E["Mlp (nnterp.components.Mlp)"]
    B --> F["RecurrentMixer (nnterp.components.RecurrentMixer)"]
    F --> G["LinearAttention (nnterp.components.LinearAttention)"]
    F --> H["StateSpace (nnterp.components.StateSpace)"]
    H --> I["SelectiveScan (nnterp.components.SelectiveScan)"]
    C --> J["VisionLayer"]
    C --> K["VisionAttention"]
    C --> L["VisionMlp"]
    C --> M["ImageScatter"]
    C --> N["Projector"]
```
Title: "nnterp Component Hierarchy"
Sources: [nnterp/__init__.py:38-41](), [nnterp/components/state_space.py]()

Each component type (e.g., `Attention`) defines a set of `EProperty` descriptors that map standard value names (e.g., `attention_output`, `attention_probabilities`) to their actual locations within the underlying model's computational graph. This abstraction allows users to access these values without needing to know the native module names or specific implementation details of each model.

For an in-depth look at the component system, including `EProperty` descriptors and specific component types, see [Component System](#2.2).

Sources: [nnterp/__init__.py](), [nnterp/components/state_space.py]()

## Family Resolution

The `nnterp` library uses a "family" system to map the native module names and architectural quirks of specific transformer models to its standardized vocabulary. Each model family (e.g., Llama, GPT-2, Falcon) has a corresponding module under `nnterp.families` that defines:

*   **`RENAME` mappings**: These are `nnsight` aliases that translate native module paths to standard `nnterp` names (e.g., `model.transformer.h[i]` to `model.layers[i]`) [docs/usage/vocabulary.md:40-48]().
*   **`ENVOYS` mappings**: These specify which `nnterp.components` class should wrap a given native module type (e.g., `transformers.models.llama.modeling_llama.LlamaAttention` to `nnterp.components.Attention`).
*   **Family-specific overrides**: Families can provide custom implementations for `StandardizedProperty` or `StandardizedCapability` methods, such as `project_on_vocab` or specific size calculations [nnterp/standardized.py:30-72]().

When a `StandardizedTransformer` is initialized, it automatically detects the model's `model_type` from its configuration and attempts to resolve the appropriate family module. If no specific family is found, it falls back to a best-effort `default` family [docs/api-quick-reference.md:75-77]().

For comprehensive details on family resolution and available families, see [Model Families](#3).

Sources: [nnterp/standardized.py](), [docs/api-quick-reference.md](), [docs/usage/vocabulary.md]()

## Helper Utilities

The `nnterp` library includes several helper utilities to streamline common interpretability tasks. These are typically found in `nnterp/nnsight_utils.py` and `nnterp/prompt_utils.py`.

These utilities assist with:
*   **Activation Collection**: Simplifying the process of saving and retrieving activations during a trace.
*   **Batching and Sessions**: Managing multiple prompts and model runs efficiently.
*   **Next-Token Probabilities**: Conveniently extracting and analyzing next-token predictions.
*   **`Prompt` and `run_prompts`**: Higher-level abstractions for defining and executing interpretability experiments.

For a detailed description of these helper utilities, refer to [Helper Utilities](#2.3).

Sources: [docs/api-quick-reference.md]()

## Forward Order and Availability

`nnterp` provides mechanisms to understand the forward pass order of values and their availability on a given model.

*   **`model.order()` and `model.rank()`**: These methods allow users to query the relative order in which standard values are computed during the model's forward pass [tests/test_order.py:1-2](). This is crucial for correctly sequencing interventions and understanding causal relationships. The order is determined by a probe run that identifies when each value's location is reached [nnterp/order.py:25-49]().
*   **`model.support()`**: This method reports which standard values are available for a given model and, if not, provides a reason for their unavailability [docs/usage/availability.md:13-18](). This allows users to check compatibility before attempting to access values, preventing runtime errors.

For more information on how availability is determined and reported, see [Availability and Forward Order](#2.1.1).

Sources: [nnterp/order.py](), [tests/test_order.py](), [docs/usage/availability.md]()

---

