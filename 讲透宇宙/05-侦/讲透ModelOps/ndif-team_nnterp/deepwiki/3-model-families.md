<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnterp · page 3 Model Families · fetched 2026-11-28 -->

# Model Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/transformers-compat.md](docs/developing/transformers-compat.md)
- [docs/developing/vision-design.md](docs/developing/vision-design.md)
- [docs/reference/families.md](docs/reference/families.md)
- [docs/usage/vision.md](docs/usage/vision.md)
- [encyclopedia/entries/phi3.py](encyclopedia/entries/phi3.py)
- [nnterp/families/__init__.py](nnterp/families/__init__.py)
- [nnterp/families/kimi_k2.py](nnterp/families/kimi_k2.py)
- [nnterp/families/kimi_k25.py](nnterp/families/kimi_k25.py)
- [nnterp/families/vllm/kimi_k25.py](nnterp/families/vllm/kimi_k25.py)
- [nnterp/standardized_vllm.py](nnterp/standardized_vllm.py)
- [tests/families/test_gemma.py](tests/families/test_gemma.py)
- [tests/families/test_kimi_k2.py](tests/families/test_kimi_k2.py)
- [tests/families/test_phi3.py](tests/families/test_phi3.py)

</details>



Model families in `nnterp` provide the crucial mapping between a native Hugging Face Transformers model architecture and `nnterp`'s standardized vocabulary and component system. Each family is a Python module that defines how a specific `model_type` (e.g., `llama`, `gpt2`, `gemma`) should be interpreted and exposed through the `StandardizedTransformer` interface. This page offers a high-level overview of the family system, its registry, the wide array of supported families, and how to extend or add new ones.

## Family Registry and Resolution

The family registry is managed by the `nnterp.families` package [nnterp/families/__init__.py](). It maps a model's `config.model_type` to a specific family module. When a `StandardizedTransformer` or `StandardizedVLLM` is initialized, it consults this registry to determine which family module to use for standardization [nnterp/standardized_vllm.py:81-83]().

The core functions for interacting with the registry are:
- `families.lookup(model_type, engine=None)`: Retrieves the family module for a given `model_type` and optional `engine` (e.g., `"vllm"`) [nnterp/families/__init__.py:89-131]().
- `families.resolve(config, engine=None)`: Determines the appropriate family for a given model `config`. This is particularly important for multimodal models, where the wrapper's `model_type` or its `text_config.model_type` might dictate the family [nnterp/families/__init__.py:68-80]().
- `families.register(family, *model_types, engine=None)`: Allows users to register custom family modules or override existing ones without modifying the `nnterp` codebase [nnterp/families/__init__.py:133-140]().

Each family module defines:
- `RENAME`: A dictionary mapping native module names to `nnterp`'s standard names (e.g., `"model.layers"` to `"layers"`) [nnterp/families/__init__.py:6-10]().
- `ENVOYS`: A dictionary mapping native module types to `nnterp`'s standard component classes (e.g., `transformers.models.llama.modeling_llama.LlamaDecoderLayer` to `nnterp.families.llama.Layer`) [nnterp/families/__init__.py:15-17]().
- Custom `Layer`, `Attention`, `Mlp`, etc., subclasses that override specific behaviors or value sourcing for that architecture [nnterp/families/__init__.py:11-14]().

If a `model_type` is not explicitly covered by a family module, `nnterp` falls back to a `default` family for Transformers models, which attempts a best-effort standardization with warnings [nnterp/families/__init__.py:124-131](). For other engines like vLLM, an `UnsupportedFamily` error is raised if no specific family is found [nnterp/families/__init__.py:117-123]().

For details on how families are looked up, resolved, and registered, see [Family Registry and Resolution](#3.1).

### Family Resolution Flow
```mermaid
graph TD
    A["StandardizedTransformer(repo_id, ...)"] --> B{Has 'family' arg?};
    B -- Yes --> C["Use provided 'family' module"];
    B -- No --> D["Read config from repo_id"];
    D --> E["Call families.resolve(config, engine=None)"];
    E --> F{Is config a multimodal wrapper?};
    F -- Yes, and wrapper has own family --> G["Lookup wrapper.model_type family"];
    F -- No, or wrapper uses text_config --> H["Lookup config.text_config.model_type family"];
    G --> I{Family found in REGISTRY or as module?};
    H --> I;
    I -- Yes --> J["Return specific family module"];
    I -- No --> K["Fallback to 'default' family (with warning)"];
    J --> L["Initialize StandardizedTransformer with family's RENAME/ENVOYS"];
    K --> L;
```
Sources: [nnterp/families/__init__.py:68-80](), [nnterp/families/__init__.py:89-131]()

## Family Implementations Catalog

`nnterp` ships with over 160 family modules, covering a vast array of transformer architectures. These modules are located under `nnterp/families/` and are named after their respective `model_type` (e.g., `nnterp/families/llama.py` for `llama` models) [docs/reference/families.md:13]().

The catalog includes:
- **Llama Lineages**: Comprehensive support for Llama, Mistral, Qwen, Gemma, Phi, and their derivatives.
- **GPT-NeoX/GPT-2 Era Models**: Families for older but still relevant architectures like GPT-2, GPT-NeoX, GPT-J, and Bloom.
- **Advanced Architectures**: Support for models like DeepSeek, Kimi, and various MoE (Mixture-of-Experts) and hybrid models.
- **Vision-Language Models**: Families for multimodal models (e.g., Llava, Qwen-VL, PaliGemma) that standardize both the text and vision components [docs/usage/vision.md:13-18](), [docs/developing/vision-design.md:22-25]().
- **Recurrent and State-Space Models**: Families for Mamba, Mamba-2, and other state-space models, standardizing their unique internal values [docs/reference/families.md:6]().

Each family module precisely defines the `RENAME` and `ENVOYS` necessary to map the native model's structure to `nnterp`'s standard `StandardizedTransformer` interface. This includes mapping layer names, attention mechanisms, MLP blocks, and specific internal values like queries, keys, values, and attention probabilities [docs/reference/families.md:25](), [docs/reference/families.md:30]().

For a detailed tour of the shipped families, their specific mappings, and common reuse patterns, see [Family Implementations Catalog](#3.2).

### Example: Kimi K2 Family Structure
```mermaid
graph TD
    A["Kimi K2 Model (model_type: 'kimi_k2')"] --> B["nnterp.families.kimi_k2"];
    B --> C["RENAME (from deepseek_v3)"];
    B --> D["ENVOYS (from deepseek_v3)"];
    B --> E["Layer (from deepseek_v3)"];
    B --> F["Attention (from deepseek_v3)"];
    B --> G["Mlp (from deepseek_v3)"];
    B --> H["Moe (from deepseek_v3)"];

    subgraph DeepSeek-V3 Components
        C -- "Maps native names to standard" --> I["StandardizedTransformer.layers[i].self_attn"];
        D -- "Maps native types to standard components" --> J["StandardizedTransformer.layers[i].mlp"];
        E -- "DeepSeekV3DecoderLayer" --> J;
        F -- "DeepseekV3Attention" --> I;
        G -- "DeepseekV3MLP" --> J;
        H -- "DeepseekV3MoE" --> J;
    end
```
Sources: [nnterp/families/kimi_k2.py:15](), [tests/families/test_kimi_k2.py:58-62]()

## Adding and Extending a Family

`nnterp` is designed to be extensible, allowing users to add support for new model architectures or customize existing family definitions. This involves creating a new family module or overriding parts of an existing one.

Key steps for adding or extending a family include:
1.  **Creating a Family Module**: A new Python file under `nnterp/families/` (or a custom module) named after the `model_type` (e.g., `my_new_model.py`).
2.  **Defining `RENAME` and `ENVOYS`**: These dictionaries are crucial for mapping the native model's structure to `nnterp`'s standard vocabulary and component types.
3.  **Subclassing Components**: If a model's internal operations (e.g., how attention scores are computed, or how an MLP processes its input) differ from the standard `nnterp` components, custom `Layer`, `Attention`, `Mlp`, or other component subclasses can be defined within the family module. These subclasses override specific `EProperty` definitions to correctly source values from the native model's forward pass.
4.  **Finding Source Operations**: Using `nnsight`'s `source` attribute on modules is essential for identifying the exact operations within a native model's forward pass that correspond to `nnterp`'s standard values (e.g., `attention_scores`, `mlp_output`) [docs/developing/transformers-compat.md:53-65]().
5.  **Transformers Compatibility**: Awareness of how different `transformers` versions might rename internal operations is important for robust family implementations [docs/developing/transformers-compat.md:71-78]().

For detailed instructions on how to write a new family module, override values, register custom families, and handle `transformers` compatibility concerns, see [Adding and Extending a Family](#3.3).

Sources: [nnterp/families/__init__.py:6-17](), [docs/developing/transformers-compat.md:53-65]()

---

