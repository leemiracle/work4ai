<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnterp · page 4 vLLM Support · fetched 2026-11-28 -->

# vLLM Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/transformers-compat.md](docs/developing/transformers-compat.md)
- [docs/usage/vllm.md](docs/usage/vllm.md)
- [nnterp/families/__init__.py](nnterp/families/__init__.py)
- [nnterp/families/kimi_k2.py](nnterp/families/kimi_k2.py)
- [nnterp/families/kimi_k25.py](nnterp/families/kimi_k25.py)
- [nnterp/families/vllm/__init__.py](nnterp/families/vllm/__init__.py)
- [nnterp/families/vllm/kimi_k25.py](nnterp/families/vllm/kimi_k25.py)
- [nnterp/standardized_vllm.py](nnterp/standardized_vllm.py)
- [tests/families/test_kimi_k2.py](tests/families/test_kimi_k2.py)

</details>



## Purpose and Scope

This page provides a high-level overview of vLLM support in `nnterp`, enabling transformer interpretability workflows on continuous-batching, tensor-parallel inference engines via nnsight's `VLLM` wrapper `[nnterp/standardized_vllm.py:1-17]().` Through `StandardizedVLLM`, models such as Llama, Mistral, Qwen, DeepSeek, and others run under the standard `nnterp` vocabulary (`model.layers[i].self_attn`, `mlp`, `norm`, `lm_head`) while leveraging vLLM's optimized execution kernels and serving primitives `[docs/usage/vllm.md:13-17]()`.

As a parent page, this document outlines the core interface design and family adaptation layers. For granular implementation specifics, see the child pages:
- [StandardizedVLLM Interface](#4.1)
- [vLLM Families and Components](#4.2)

```mermaid
graph TD
    UserQuery["User Generation Request"] --> StandardizedVLLM["StandardizedVLLM (nnterp/standardized_vllm.py)"]
    StandardizedVLLM --> EngineResolver["families.resolve(config, engine='vllm') (nnterp/families/__init__.py)"]
    EngineResolver --> VLLMFamily["vLLM Family Module (nnterp/families/vllm/)"]
    VLLMFamily --> NativeVLLMModel["vllm.model_executor.models"]
```
*Sources: `nnterp/standardized_vllm.py`, `nnterp/families/__init__.py`, `nnterp/families/vllm/__init__.py`*

---

## 4.1 StandardizedVLLM Interface

`StandardizedVLLM` inherits from `Standardized` and nnsight's `VLLM`, applying engine-specific adjustments to maintain consistency with `StandardizedTransformer` `[nnterp/standardized_vllm.py:17-25]()`. Because vLLM serves requests sequentially or in continuous batches, activations are normalized to a batch axis of `1` (`[1, tokens, hidden_size]`), distinguishing between the prefill phase (full prompt tokens) and decode steps (`tracer.iter` yielding single-token updates) `[nnterp/standardized_vllm.py:33-35]`, `[docs/usage/vllm.md:89-114]()`.

Values returned by vLLM layers are private copies to prevent in-place memory corruption across fused kernel iterations `[nnterp/standardized_vllm.py:39]`, `[docs/usage/vllm.md:116-122]()`. Certain values—such as attention scores during decode steps or explicit `attention_mask` tensors—are unavailable or recomputed within kernel interiors `[nnterp/standardized_vllm.py:41-44]()`. `project_on_vocab` executes through the engine's active module bindings within a valid trace context `[nnterp/standardized_vllm.py:45-46]()`.

For details, see [StandardizedVLLM Interface](#4.1).

```mermaid
graph TD
    TraceBlock["model.trace() Context"] --> PrefillPhase["Prefill Step: Batch=1, Tokens=N"]
    TraceBlock --> DecodePhase["Decode Iteration: Batch=1, Tokens=1"]
    PrefillPhase --> EPropertyLayer["EProperty Descriptors (layer_input, attention_output)"]
    DecodePhase --> EPropertyLayer
    EPropertyLayer --> PrivateCopy["Private Tensor Copies (nnterp/standardized_vllm.py)"]
```
*Sources: `nnterp/standardized_vllm.py`, `docs/usage/vllm.md`*

Sources: `nnterp/standardized_vllm.py`, `docs/usage/vllm.md`

---

## 4.2 vLLM Families and Components

Because vLLM does not execute standard HuggingFace transformers module classes directly, it uses separate architecture implementations under `vllm.model_executor.models` `[nnterp/families/vllm/__init__.py:1-8]()`. `nnterp` maps these alternative module hierarchies via engine-specific family definitions in `nnterp/families/vllm/` and adapter components in `nnterp/components/vllm/` `[docs/usage/vllm.md:3-6]()`.

Family modules declare `RENAME` mappings and custom `Layer`, `Attention`, and `Mlp` subclasses tailored to vLLM execution semantics—such as `FusedLayer`, which handles architectures where residual additions are fused directly into subsequent layer norms `[nnterp/families/vllm/__init__.py:11-19]()`. Checkpoints leveraging standard transformers code inside vLLM rely on the transformers backend adapter `[nnterp/families/vllm/__init__.py:16-18]()`.

For details, see [vLLM Families and Components](#4.2).

```mermaid
graph TD
    FamilyRegistry["nnterp.families.lookup(model_type, engine='vllm')"] --> VLLMFamilyModule["nnterp.families.vllm.* (e.g. llama.py, deepseek_v3.py)"]
    VLLMFamilyModule --> VLLMComponentAdapters["nnterp.components.vllm.* (FusedLayer, Flat, Attention)"]
    VLLMComponentAdapters --> vLLMRuntime["vllm.model_executor.models tree"]
```
*Sources: `nnterp/families/__init__.py`, `nnterp/families/vllm/__init__.py`, `docs/usage/vllm.md`*

Sources: `nnterp/families/__init__.py`, `nnterp/families/vllm/__init__.py`, `nnterp/components/vllm/__init__.py`, `docs/usage/vllm.md`

---

