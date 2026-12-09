<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnterp · page 8 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/recurrent-mixer-internals.md](docs/developing/recurrent-mixer-internals.md)
- [docs/reference/api-quick-reference.md](docs/reference/api-quick-reference.md)
- [docs/reference/glossary.md](docs/reference/glossary.md)
- [docs/usage/availability.md](docs/usage/availability.md)
- [docs/usage/delta-net.md](docs/usage/delta-net.md)
- [docs/usage/selective-scan.md](docs/usage/selective-scan.md)
- [docs/usage/state-space.md](docs/usage/state-space.md)
- [nnterp/components/recurrent.py](nnterp/components/recurrent.py)
- [nnterp/components/state_space.py](nnterp/components/state_space.py)
- [nnterp/components/tokens.py](nnterp/components/tokens.py)
- [nnterp/order.py](nnterp/order.py)
- [nnterp/standardized.py](nnterp/standardized.py)
- [site/docs/guide/names.md](site/docs/guide/names.md)
- [site/docs/guide/values/availability.md](site/docs/guide/values/availability.md)
- [site/docs/guide/values/layouts.md](site/docs/guide/values/layouts.md)
- [site/docs/reference/glossary.md](site/docs/reference/glossary.md)
- [tests/test_base.py](tests/test_base.py)
- [tests/test_order.py](tests/test_order.py)

</details>



## Purpose and Scope

This page provides precise technical definitions for the core domain-specific terms, classes, descriptors, and architectural concepts used throughout the `nnterp` codebase. Each definition details its operational role, underlying implementation mechanisms, and links to relevant code entities and usage guides.

---

## 1. Core Structural and Registry Terms

### Envoy
An `Envoy` is an `nnsight` proxy object wrapping a specific PyTorch module within the model tree, enabling attribute-based navigation (`model.layers[3].self_attn`), activation interception via `.input` and `.output`, and structural modifications [docs/reference/glossary.md:33-34](). In `nnterp`, domain-specific envoy classes (`Layer`, `Attention`, `Mlp`, `LinearAttention`, `StateSpace`) extend `nnsight`'s base envoy to host standard values [docs/reference/api-quick-reference.md:49-51]().

```mermaid
graph TD
    Root["StandardizedTransformer"] -->|embed_tokens| EnvoyEmb["Envoy (Embedding)"]
    Root -->|layers| Layer["Layer (Envoy Subclass)"]
    Layer -->|self_attn| Attention["Attention (Envoy Subclass)"]
    Layer -->|mlp| Mlp["Mlp (Envoy Subclass)"]
    Root -->|norm| EnvoyNorm["Envoy (LayerNorm)"]
    Root -->|lm_head| EnvoyHead["Envoy (Linear)"]
```
*Diagram 1: Bridging model-level terminology to `Envoy` subclasses in the `nnterp` hierarchy.*

Sources: `nnterp/standardized.py:74-91`, `docs/reference/api-quick-reference.md:46-56`

### Family
A family is a Python module located under `nnterp/families/` (e.g., `gpt2.py`, `llama.py`) that maps a specific native transformer architecture (identified by `config.model_type`) to the `nnterp` standard vocabulary [docs/reference/glossary.md:39-40](). It defines the module alias mapping (`RENAME`), custom subclasses of `Layer`, `Attention`, and `Mlp`, and optional configuration override methods [nnterp/standardized.py:30-52]().

Sources: `nnterp/standardized.py:30-52`, `docs/reference/glossary.md:39-40`

### RENAME and ENVOYS
* `RENAME`: A dictionary mapping native module paths (or single component names) to standard names using `nnsight`'s aliasing mechanism [site/docs/guide/names.md:42-43](). This enables uniform attribute access across disparate model implementations [site/docs/guide/names.md:3-3]().
* `ENVOYS`: A dictionary mapping native PyTorch module classes (or path specifiers) to `nnterp` envoy subclasses (e.g., mapping `LlamaAttention` to `Attention`) [docs/reference/api-quick-reference.md:71-73]().

Sources: `docs/reference/api-quick-reference.md:71-73`, `site/docs/guide/names.md:42-43`

---

## 2. Descriptors and Value Mechanics

### EProperty
`EProperty` is a descriptor subclass extending `nnsight`'s eproperty system [docs/reference/glossary.md:35-36](). It binds a standard value to an internal module path (`"output"`, `"../ln_2.output"`, or traced source operations like `"source.attention_interface_1.output"`) and encapsulates availability checks [docs/reference/glossary.md:35-36](). `DerivedEProperty` represents read-only computed values (e.g., `next_token_probs`, recurrent states) [docs/reference/glossary.md:23-24]().

```mermaid
graph TD
    UserAccess["model.layers[0].self_attn.attention_probabilities"] --> Descriptor["EProperty Descriptor"]
    Descriptor --> CheckAvail{"support() / reason()"}
    CheckAvail -->|Unavailable| RaiseExc["Raise nnterp.Unavailable"]
    CheckAvail -->|Available| ResolvePath["Resolve nnsight Source / Output Path"]
    ResolvePath --> TargetTensor["Intercept & Return Tensor"]
```
*Diagram 2: Data flow and execution path from user attribute access to `EProperty` resolution.*

Sources: `nnterp/standardized.py:30-55`, `tests/test_base.py:60-95`

### Availability
Availability defines whether a specific checkpoint or configuration supports a given standard value [site/docs/guide/values/availability.md:3-3](). Evaluated via `model.support()`, it returns `None` if the value is present or a string reason if absent [site/docs/guide/values/availability.md:3-3](). Attempting to read or write an unavailable value raises `nnterp.Unavailable` prior to execution [docs/usage/availability.md:107-110]().

Sources: `nnterp/order.py:13-15`, `docs/usage/availability.md:107-110`, `site/docs/guide/values/availability.md:3-3`

### Source Op
A source operation represents an intermediate computation step extracted from within a traced function call (such as transformers' attention forward pass) via `<call>.source` [docs/reference/glossary.md:27-27](). `EProperty` paths use source operators (e.g., `source.nn_functional_softmax_0`) to access internal tensors like attention scores or pre-softmax matrices [tests/test_base.py:68-82]().

Sources: `tests/test_base.py:68-82`, `docs/reference/glossary.md:27-27`

### Premix / Head Outputs
* **Premix (`attention_premix`)**: The tensor holding every attention head's output side-by-side prior to the output projection matrix multiplication, formatted as `[batch, seq, num_heads, head_dim]` [site/docs/guide/names.md:83-83]().
* **Head Outputs (`attention_head_outputs`)**: The per-head transformed representations immediately preceding aggregation [site/docs/guide/names.md:86-86]().

Sources: `site/docs/guide/names.md:83-86`, `site/docs/guide/values/layouts.md:43-43`

---

## 3. Structural and Execution Concepts

### Residual Stream
The shared vector space flowing sequentially through transformer decoder blocks [docs/reference/glossary.md:13-13](). Standardized via the contribution identity:
$$\text{layer\_input} + \text{attention\_output} + \text{mlp\_output} == \text{layer\_output}$$
This holds across sequential, parallel, and sandwich architectures because families explicitly anchor these values to the corresponding additive tensors [docs/reference/glossary.md:51-53]().

Sources: `docs/reference/api-quick-reference.md:34-34`, `docs/reference/glossary.md:51-53`

### Prefill and Decode Phases
* **Prefill**: The initial forward pass processing the entire prompt tokens simultaneously, during which chunked kernels (e.g., chunked Gated DeltaNet or Mamba chunk scans) are executed [nnterp/components/recurrent.py:3-13]().
* **Decode**: Subsequent incremental forward passes (`model.generate`) processing single tokens against cached recurrent states or KV-caches [nnterp/components/recurrent.py:3-13]().

Sources: `nnterp/components/recurrent.py:3-13`, `docs/reference/glossary.md:19-20`

### Quirk
A architectural anomaly or non-standard implementation detail inherent to a specific model family (such as custom upcasting flags, unique attention masking logic, or non-standard norm placements) documented in family registries and encyclopedia entries [site/docs/reference/glossary.md:31-31]().

Sources: `site/docs/reference/glossary.md:31-31`