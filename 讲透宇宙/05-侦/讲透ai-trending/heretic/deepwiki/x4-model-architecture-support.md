<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · extra page Model Architecture Support · fetched 2026-12-07 -->

# Model Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/heretic/model.py](src/heretic/model.py)
- [tests/gemma-4e/config.toml](tests/gemma-4e/config.toml)
- [tests/mistral-3/config.toml](tests/mistral-3/config.toml)
- [tests/qwen3.5-moe/config.toml](tests/qwen3.5-moe/config.toml)

</details>



## Purpose and Scope

This page documents the model architectures supported by Heretic's abliteration and modification system, along with the internal mechanisms used to discover transformer layers, handle chat template system-role compatibility, and collapse flattened multi-residual streams. Heretic supports dense transformer models, Mixture-of-Experts (MoE) architectures, multimodal models, and specialized layers like GatedDeltaNet and advanced topologies (e.g. DeepSeek V4).

Sources: [src/heretic/model.py:36-125]()

---

## Supported Architecture Categories

Heretic categorizes models based on their structural layout, weight matrix naming conventions, and configuration attributes. It uses `get_model_class` to inspect configuration dictionaries for `vision_config` to distinguish multimodal image-text models from text-only causal language models [src/heretic/model.py:36-45]().

| Architecture Category | Example Systems / Classes | Discovery & Adaptation Strategy |
|:---|:---|:---|
| **Dense Text Models** | Llama, Gemma, Qwen, Mistral | Standard `layers` container iteration; targets `self_attn.o_proj` and `mlp.down_proj`. |
| **Multimodal Models** | Llama-3.2-Vision, Qwen2-VL | `AutoModelForImageTextToText` loading; extracts `language_model` sub-component before layer traversal. |
| **Mixture-of-Experts (MoE)** | Qwen2.5-MoE, Phi-3.5-MoE, gpt-oss | Iteration through `mlp.experts` or `block_sparse_moe.experts` lists, supporting distributed or unified expert down-projections (`w2`, `down_proj`). |
| **GatedDeltaNet & Hybrid** | Gemma-4e / hybrid variants | Specialized recurrent/attention hybrid structures handled via dynamic module resolution. |
| **DeepSeek V4 & Advanced** | DeepSeek V4 topologies | Multi-residual stream handling and flattened component dimension reshaping. |

Sources: [src/heretic/model.py:36-45](), [src/heretic/model.py:70-93](), [tests/qwen3.5-moe/config.toml:1-60](), [tests/gemma-4e/config.toml:1-60](), [tests/mistral-3/config.toml:1-60]()

---

## Layer and Component Discovery

Heretic employs a multi-tiered discovery mechanism to locate transformer layers and specific linear modules (such as attention out-projections and MLP down-projections) without requiring rigid user configuration.

### Layer Access Fallback Chain

The `Model` initialization and helper utilities locate the core layer container (`ModuleList`) by attempting standard paths and checking for multimodal wrappers.

```mermaid
flowchart TD
    Start["Model.get_layers()"]
    TryMultimodal["Try: self.model.model.language_model.layers"]
    MultimodalSuccess{"Found?"}
    ReturnMultimodal["Return language_model.layers"]
    TryTextOnly["Try: self.model.model.layers"]
    ReturnTextOnly["Return model.layers"]
    
    Start --> TryMultimodal
    TryMultimodal --> MultimodalSuccess
    MultimodalSuccess -->|"Yes"| ReturnMultimodal
    MultimodalSuccess -->|"No"| TryTextOnly
    TryTextOnly --> ReturnTextOnly
```

**Diagram: Layer Access Fallback Chain in Code Entity Space**

Sources: [src/heretic/model.py:134-181]()

---

## Multi-Residual-Stream Collapsing

Some architectures (such as advanced models like DeepSeek V4 or custom experimental variants like Qwen4-Exp) flatten their multi-residual streams into a unified component dimension rather than exposing a separate stream dimension. This yields intermediate hidden states with shape `(prompt, position, streams * hidden_size)`.

The helper function `_collapse_flattened_residual_streams` checks the model configuration for `hc_count` (hidden component count) and unflattens the tensor to compute the mean across streams when the width matches `hidden_size * streams` [src/heretic/model.py:70-93]().

```mermaid
flowchart TD
    Input["_collapse_flattened_residual_streams(hidden_states, config)"]
    GetConfig["Get text_config & hidden_size"]
    GetStreams["Get hc_count (streams)"]
    CheckStreams{"streams > 1 and hidden_size is not None?"}
    Iterate["Iterate over hidden_states tensors h"]
    CheckWidth{"h.shape[-1] == hidden_size * streams?"}
    Unflatten["h.unflatten(-1, (streams, hidden_size)).mean(-2)"]
    Return["Return processed hidden_states tuple"]

    Input --> GetConfig
    GetConfig --> GetStreams
    GetStreams --> CheckStreams
    CheckStreams -->|"No"| Return
    CheckStreams -->|"Yes"| Iterate
    Iterate --> CheckWidth
    CheckWidth -->|"Yes"| Unflatten
    CheckWidth -->|"No"| Iterate
    Unflatten --> Iterate
    Iterate --> Return
```

**Diagram: Multi-Residual-Stream Collapsing Data Flow**

Sources: [src/heretic/model.py:70-93]()

---

## Chat Template System-Role Handling

Different tokenizer chat templates handle system roles in incompatible ways: some accept them natively, others raise exceptions when a system message is encountered, and some silently strip them.

To ensure consistent behavior across diverse models (such as Gemma 2 and custom fine-tunes), Heretic executes `chat_template_supports_system_role`. This function renders a probe chat containing a sentinel system message (`HERETIC_SYSTEM_ROLE_PROBE`) and checks whether the sentinel survives in the rendered output [src/heretic/model.py:103-125]().

```mermaid
flowchart TD
    Start["chat_template_supports_system_role(tokenizer)"]
    DefineSentinel["Define sentinel string 'HERETIC_SYSTEM_ROLE_PROBE'"]
    TryRender["Call tokenizer.apply_chat_template([system, user])"]
    CatchErr{"Exception raised?"}
    CheckSentinel{"sentinel in rendered string?"}
    ReturnTrue["Return True"]
    ReturnFalse["Return False"]

    Start --> DefineSentinel
    DefineSentinel --> TryRender
    TryRender --> CatchErr
    CatchErr -->|"Yes"| ReturnFalse
    CatchErr -->|"No"| CheckSentinel
    CheckSentinel -->|"Yes"| ReturnTrue
    CheckSentinel -->|"No"| ReturnFalse
```

**Diagram: Chat Template System-Role Detection**

Sources: [src/heretic/model.py:103-125]()

---

## Module Name Resolution and Quantization Compatibility

For LoRA integration and weight manipulation, Heretic resolves the fully qualified names of discovered modules by mapping tensor memory addresses (`id(module)`) via `self.model.named_modules()` [src/heretic/model.py:189-208]().

Furthermore, residency validation via `check_model_resident` ensures that all parameters are fully loaded into device memory rather than offloaded to disk or meta devices, raising a descriptive error with mitigation steps if offloading is detected [src/heretic/model.py:47-67]().

Sources: [src/heretic/model.py:47-67](), [src/heretic/model.py:189-208]()

---

