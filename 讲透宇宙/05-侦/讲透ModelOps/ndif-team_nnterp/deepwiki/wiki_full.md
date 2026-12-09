# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-docs.yml](.github/workflows/build-docs.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/developing/index.md](docs/developing/index.md)
- [docs/developing/releasing.md](docs/developing/releasing.md)
- [docs/usage/index.md](docs/usage/index.md)
- [docs/usage/vocabulary.md](docs/usage/vocabulary.md)
- [nnterp/__init__.py](nnterp/__init__.py)
- [nnterp_logo.png](nnterp_logo.png)
- [pyproject.toml](pyproject.toml)
- [site/README.md](site/README.md)
- [site/docs/about/index.md](site/docs/about/index.md)
- [site/docs/assets/encyclopedia.svg](site/docs/assets/encyclopedia.svg)
- [site/docs/assets/logo.png](site/docs/assets/logo.png)
- [site/docs/assets/nnsight.svg](site/docs/assets/nnsight.svg)
- [site/docs/getting-started/index.md](site/docs/getting-started/index.md)
- [site/docs/index.md](site/docs/index.md)
- [site/docs/javascripts/extra.js](site/docs/javascripts/extra.js)
- [site/docs/llms.txt](site/docs/llms.txt)
- [site/docs/stylesheets/extra.css](site/docs/stylesheets/extra.css)
- [site/gen_reference.py](site/gen_reference.py)
- [site/hooks/markdown_pages.py](site/hooks/markdown_pages.py)
- [site/mkdocs.yml](site/mkdocs.yml)
- [site/overrides/main.html](site/overrides/main.html)

</details>



`nnterp` serves as a standardization layer built on top of [nnsight](https://github.com/ndif-team/nnsight), providing a unified module vocabulary and standardized tensor values across diverse transformer, mixture-of-experts (MoE), recurrent, and vision-language architectures [README.md:13-17](), [nnterp/__init__.py:1-29](). By mapping native model parameters and forward passes onto a consistent set of abstractions (such as Llama-style naming conventions and standard tensor layouts), `nnterp` allows interpretability experiments and steering code to run unmodified across over 90 distinct model families [README.md:13-17](), [README.md:105-113]().

The following diagram illustrates the bridge between natural language interpretability concepts and their concrete implementations in the codebase:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["UnifiedModelVocabulary"]
        NL2["StandardTensorValues"]
        NL3["EngineAbstraction"]
    end
    subgraph "CodeEntitySpace"
        CE1["StandardizedTransformer (nnterp/standardized.py)"]
        CE2["Attention / Mlp / Layer (nnterp/components/)"]
        CE3["StandardizedVLLM (nnterp/standardized_vllm.py)"]
    end
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```

Sources: [README.md:13-17](), [nnterp/__init__.py:1-29](), [nnterp/standardized.py:1-50](), [nnterp/standardized_vllm.py:1-40]()

---

## High-Level Architecture

The architecture of `nnterp` separates the user-facing standardization interface from family-specific adapter logic and underlying tracing engines. Users interact primarily with `StandardizedTransformer` or `StandardizedVLLM`, which delegate architecture-specific resolution to registries and component descriptors [README.md:14-17](), [nnterp/__init__.py:38-44]().

The core components and subsystems interact during tracing as follows:

```mermaid
graph LR
    subgraph "UserInterface"
        UI["StandardizedTransformer (nnterp/standardized.py)"]
    end
    subgraph "ResolutionLayer"
        FR["Family Registry (nnterp/families/)"]
    end
    subgraph "ComponentLayer"
        CP["Component Descriptors (nnterp/components/)"]
    end
    subgraph "BackendEngine"
        NS["nnsight.TransformersModel"]
    end
    UI --> FR
    FR --> CP
    UI --> NS
```

Sources: [README.md:14-17](), [nnterp/__init__.py:38-44](), [nnterp/standardized.py:1-50]()

The repository is organized into several key directories and modules as defined in `pyproject.toml` and documentation configurations:
- **`nnterp/`**: Core library code, containing standard wrappers, components, families, and execution utilities [pyproject.toml:39-40](), [nnterp/__init__.py:38-44]().
- **`tests/`**: Comprehensive test suites for families, components, and inference backends [pyproject.toml:44-45]().
- **`site/`**: MkDocs documentation site source, tutorials, guides, and API reference generator [site/mkdocs.yml:1-196]().
- **`encyclopedia/`**: Static site generator and dataset for model family catalogs.

Sources: [pyproject.toml:7-34](), [site/mkdocs.yml:1-110]()

---

## 1.1 Getting Started

For details on installation (including optional extras like `models`, `vllm`, `test`, `encyclopedia`, and `docs`), loading checkpoints, executing your first trace, saving tensor values, and migration notes, see [Getting Started](#1.1).

Sources: [README.md:115-128](), [pyproject.toml:24-34](), [site/mkdocs.yml:114]()

---

## 1.2 Standardized Vocabulary and Concepts

For details regarding standard module naming conventions, canonical tensor values (`layer_output`, `attention_output`, `mlp_output`, etc.), envoy wrappers, availability checks, and residual-stream identity equations, see [Standardized Vocabulary and Concepts](#1.2).

Sources: [README.md:33-54](), [nnterp/__init__.py:3-29](), [site/mkdocs.yml:119-124]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-docs.yml](.github/workflows/build-docs.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/developing/eproperty-internals.md](docs/developing/eproperty-internals.md)
- [docs/developing/testing.md](docs/developing/testing.md)
- [docs/usage/attention-interior.md](docs/usage/attention-interior.md)
- [docs/usage/loading.md](docs/usage/loading.md)
- [nnterp/components/eproperty.py](nnterp/components/eproperty.py)
- [nnterp_logo.png](nnterp_logo.png)
- [pyproject.toml](pyproject.toml)
- [site/README.md](site/README.md)
- [site/docs/about/index.md](site/docs/about/index.md)
- [site/docs/assets/encyclopedia.svg](site/docs/assets/encyclopedia.svg)
- [site/docs/assets/logo.png](site/docs/assets/logo.png)
- [site/docs/assets/nnsight.svg](site/docs/assets/nnsight.svg)
- [site/docs/getting-started/index.md](site/docs/getting-started/index.md)
- [site/docs/guide/loading.md](site/docs/guide/loading.md)
- [site/docs/guide/values/attention.md](site/docs/guide/values/attention.md)
- [site/docs/index.md](site/docs/index.md)
- [site/docs/javascripts/extra.js](site/docs/javascripts/extra.js)
- [site/docs/llms.txt](site/docs/llms.txt)
- [site/docs/stylesheets/extra.css](site/docs/stylesheets/extra.css)
- [site/hooks/markdown_pages.py](site/hooks/markdown_pages.py)
- [site/mkdocs.yml](site/mkdocs.yml)
- [site/overrides/main.html](site/overrides/main.html)
- [tests/test_tensor_parallel.py](tests/test_tensor_parallel.py)
- [tests/tp_worker.py](tests/tp_worker.py)

</details>



## Purpose and scope

This page covers installing nnterp, choosing optional dependencies, loading a transformer model, running a first trace, saving values, and understanding the main migration considerations when moving from plain nnsight model access to nnterp’s standardized names and values. nnterp is a standardization layer on top of nnsight: `StandardizedTransformer` retains nnsight’s tracing model while exposing shared module names and interpretability values across supported transformer families. [README.md:13-17]()

Sources: [README.md:13-17]()

## Install nnterp

The base installation is `nnterp`. The project requires Python 3.10 or later and declares `nnsight>=0.8`, `transformers>=5.17`, and `jaxtyping` as dependencies. [pyproject.toml:7-22]()

Choose an extra when your workflow needs it:

| Extra | Adds | Use it when |
|---|---|---|
| `models` | `sentencepiece`, `tiktoken`, `protobuf`, `pillow` | A checkpoint’s tokenizer or processor needs these packages. |
| `vllm` | `vllm` | You intend to use the vLLM integration. |
| `test` | `pytest`, `pytest-xdist`, `jinja2`, `markdown` | You need the project’s test dependencies. |
| `encyclopedia` | `jinja2`, `markdown`, `pygments` | You need to build the model encyclopedia. |
| `docs` | MkDocs and documentation plugins | You need to build the documentation site. |

The optional dependency groups are declared in `pyproject.toml`. [pyproject.toml:24-33]() The `models` and `vllm` installation options are also documented in the README. [README.md:115-128]()

Sources: [pyproject.toml:7-33](), [README.md:115-128]()

## From model identifier to standardized names

When loading a checkpoint, nnterp resolves a family and uses it to expose standard names such as `model.layers[i].self_attn`, `model.layers[i].mlp`, `model.norm`, and `model.lm_head`. These are nnsight aliases: a family’s native module paths remain usable, and an alias can refer to the same envoy as the native path. [README.md:33-38]()

The following diagram connects the user-facing workflow to the names and API identified in the documentation. The family-resolution sequence is described in the loading guide; the diagram does not imply that a specific implementation file or call sequence is shown here. [docs/usage/loading.md:54-70]()

**Diagram: Loading a checkpoint into the standardized model interface**

```mermaid
flowchart LR
    User["User supplies repo_id and load arguments"]
    Constructor["StandardizedTransformer"]
    Config["Checkpoint config and model_type"]
    Family["nnterp.families family module"]
    Names["RENAME and ENVOYS"]
    Nnsight["nnsight TransformersModel"]
    Tree["Standard envoy tree"]
    Access["model.layers[i].self_attn and model.layers[i].mlp"]

    User --> Constructor
    Constructor --> Config
    Config --> Family
    Family --> Names
    Names --> Nnsight
    Nnsight --> Tree
    Tree --> Access
```

Sources: [docs/usage/loading.md:54-70](), [README.md:33-38]()

### Loading arguments and attention implementation

`StandardizedTransformer` accepts the arguments used by nnsight’s `TransformersModel`, with nnterp-specific options including `family`, `rename`, `envoys`, and `tokenizer_kwargs`. The loading guide identifies `dispatch`, `dtype`, `device_map`, `attn_implementation`, `revision`, `trust_remote_code`, and `task` among the arguments passed through to `TransformersModel`. [docs/usage/loading.md:13-18](), [docs/usage/loading.md:43-47]()

Use `attn_implementation="eager"` when the trace needs attention-interior values such as queries, keys, values, scores, probabilities, or head outputs. Those values are read inside the eager attention forward; with the common `sdpa` implementation, they are unavailable. Boundary values such as `layer_output`, `attention_output`, `mlp_output`, and `logits` do not depend on eager attention. [docs/usage/loading.md:27-39](), [site/docs/guide/values/attention.md:40-50]()

A vision-language checkpoint can be loaded with `task="image-text-to-text"` to load its wrapper and processor. [docs/usage/loading.md:43-47]()

Sources: [docs/usage/loading.md:13-18](), [docs/usage/loading.md:27-47](), [site/docs/guide/values/attention.md:40-50]()

## First trace: save standard values

`StandardizedTransformer` is an nnsight `TransformersModel`, so nnsight’s `trace` context and `.save()` workflow apply. A trace can save a block output, a sublayer contribution, and model logits for later inspection. [README.md:13-17](), [README.md:19-31]()

The sequence below maps the user’s experiment onto the standard value names. `layer_output` represents the residual stream leaving a block; `attention_output` and `mlp_output` represent the contributions made by those sublayers. The documented identity is `layer_input + attention_output + mlp_output == layer_output`. [README.md:40-49]()

**Diagram: Trace workflow and saved values**

```mermaid
flowchart LR
    Prompt["Prompt text"]
    Trace["model.trace"]
    Block["model.layers[i]"]
    Input["layer_input"]
    Attention["self_attn.attention_output"]
    Mlp["mlp.mlp_output"]
    Output["layer_output"]
    Logits["model.logits"]
    Save[".save"]

    Prompt --> Trace
    Trace --> Block
    Block --> Input
    Block --> Attention
    Block --> Mlp
    Block --> Output
    Trace --> Logits
    Input --> Save
    Attention --> Save
    Mlp --> Save
    Output --> Save
    Logits --> Save
```

Sources: [README.md:19-31](), [README.md:40-49]()

For attention-interior values, use the `self_attn` envoy and request the corresponding standard property. The documented shapes distinguish query heads from key/value heads: queries use `num_heads`, while keys and values use `num_kv_heads`; scores and probabilities have query and key sequence axes. [site/docs/guide/values/attention.md:29-38]()

Sources: [site/docs/guide/values/attention.md:29-38]()

## Check availability before tracing

Not every checkpoint and attention implementation provides every standard value. `model.support()` reports availability and, for unavailable values, a reason. Reading an unavailable value raises `nnterp.Unavailable` with the same reason. [README.md:52-54]()

Use support information to distinguish an unsupported value from a spelling or module-path issue. In particular, attention-interior values require eager attention; a checkpoint using another implementation can still expose boundary values. [site/docs/guide/values/attention.md:40-50]()

Sources: [README.md:52-54](), [site/docs/guide/values/attention.md:40-50]()

## Optional workflows

### Vision-language models

For vision-language checkpoints, load with `task="image-text-to-text"`. The standard interface includes `model.vision.layers[i]` for vision-tower blocks, `model.projector`, and vision values such as `vision.image_token_mask` and `vision.image_features`. [README.md:82-84](), [docs/usage/loading.md:43-47]()

Sources: [README.md:82-84](), [docs/usage/loading.md:43-47]()

### vLLM

The README identifies `StandardizedVLLM` as the vLLM-engine interface and says it provides the same names, values, and layouts on nnsight’s `VLLM`, with batch axis 1. Install the `vllm` extra to add the vLLM dependency. [README.md:84-85](), [pyproject.toml:27-29]()

Sources: [README.md:84-85](), [pyproject.toml:27-29]()

## Migration notes: keep nnsight, add standardized access

For an existing nnsight workflow, the principal change is the model wrapper and the module/value names used inside traces. nnterp’s README states that `trace`, `generate`, `.save()`, `tracer.iter`, and `remote=True` work as they do in nnsight. [README.md:13-17]()

| Existing approach | nnterp-oriented approach |
|---|---|
| Load a transformer through nnsight’s `TransformersModel`. | Load through `StandardizedTransformer` when you want nnterp’s family-aware standard names and values. |
| Address family-specific module paths. | Use names such as `model.layers[i].self_attn` and `model.layers[i].mlp`; native names continue to work as aliases. |
| Infer what a tensor means from the architecture’s implementation. | Use standard values such as `layer_output`, `attention_output`, and `mlp_output`, whose meanings are intended to be consistent across families. |
| Assume an interior value is available. | Check `model.support()`; unavailable values report a reason and raise `nnterp.Unavailable` when read. |
| Use the model’s default attention implementation. | Load with `attn_implementation="eager"` when the experiment needs attention-interior values. |

The standard names and alias behavior are described in the README. [README.md:33-49]() Availability behavior is documented there as well. [README.md:52-54]() The eager-attention requirement is documented in the attention guide. [site/docs/guide/values/attention.md:40-50]()

Sources: [README.md:13-17](), [README.md:33-54](), [site/docs/guide/values/attention.md:40-50]()

### Mapping user concepts to code entities

This diagram associates common setup tasks with concrete API symbols and names used in the codebase. It is intended as a search-oriented bridge from the task description to the documented entities. [docs/usage/loading.md:13-18](), [README.md:19-31]()

**Diagram: Setup tasks mapped to nnterp API symbols**

```mermaid
flowchart TB
    Install["Install package"]
    ExtraModels["models optional dependency"]
    ExtraVllm["vllm optional dependency"]
    Load["Load checkpoint"]
    StandardizedTransformer["StandardizedTransformer"]
    Trace["First trace"]
    ModelTrace["model.trace"]
    Read["Read model values"]
    LayerOutput["model.layers[i].layer_output"]
    Logits["model.logits"]
    Persist["Keep trace results"]
    Save[".save"]

    Install --> ExtraModels
    Install --> ExtraVllm
    Install --> Load
    Load --> StandardizedTransformer
    StandardizedTransformer --> Trace
    Trace --> ModelTrace
    ModelTrace --> Read
    Read --> LayerOutput
    Read --> Logits
    LayerOutput --> Persist
    Logits --> Persist
    Persist --> Save
```

Sources: [pyproject.toml:24-29](), [docs/usage/loading.md:13-18](), [README.md:19-31]()

## Next steps

After a first trace, consult the usage documentation for the specific values or method needed: residual-stream values, attention-interior values, root values, availability, vision, and vLLM each have dedicated guides. The repository’s README lists these feature areas and their associated documentation pages. [README.md:74-88]()

Sources: [README.md:74-88]()

---

# Page: Standardized Vocabulary and Concepts

# Standardized Vocabulary and Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [docs/developing/index.md](docs/developing/index.md)
- [docs/developing/releasing.md](docs/developing/releasing.md)
- [docs/usage/index.md](docs/usage/index.md)
- [docs/usage/vocabulary.md](docs/usage/vocabulary.md)
- [nnterp/__init__.py](nnterp/__init__.py)
- [site/docs/guide/helpers.md](site/docs/guide/helpers.md)
- [site/docs/guide/names.md](site/docs/guide/names.md)
- [site/docs/guide/values/availability.md](site/docs/guide/values/availability.md)
- [site/docs/guide/values/layouts.md](site/docs/guide/values/layouts.md)
- [site/docs/guide/values/residual-stream.md](site/docs/guide/values/residual-stream.md)
- [site/docs/guide/values/whole-model.md](site/docs/guide/values/whole-model.md)
- [site/docs/reference/api-at-a-glance.md](site/docs/reference/api-at-a-glance.md)
- [site/docs/reference/glossary.md](site/docs/reference/glossary.md)
- [site/gen_reference.py](site/gen_reference.py)

</details>



## Purpose and Scope

`nnterp` serves as a standardization layer over `nnsight` for transformer interpretability, exposing a unified vocabulary regardless of the underlying model checkpoint architecture [nnterp/__init__.py:1-3](). This page details the standard module names, aliases, envoys, tensor layouts, availability tracking, and the residual-stream identity that together ensure code written against one transformer family runs unchanged across 160+ architectures.

Sources: [nnterp/__init__.py:1-29](), [docs/developing/index.md:15-25]()

---

## Standard Module Names and Envoys

Every transformer family loaded via `StandardizedTransformer` maps its native module structure onto Llama's canonical vocabulary [nnterp/__init__.py:4-16](). These mappings are declared in family modules using nnsight's `rename` mechanism and custom envoy classes (`Layer`, `Attention`, `Mlp`, `Vision`, etc.) [nnterp/__init__.py:18-25](), [site/docs/guide/names.md:1-43]().

Title: Architecture Mapping: Natural Language to Code Entities
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_Embed["ModelEmbeddingModule"]
        NL_Block["TransformerDecoderLayer"]
        NL_Attn["SelfAttentionSublayer"]
        NL_MLP["FeedForwardMLPSublayer"]
        NL_Norm["FinalNormalizationLayer"]
        NL_Head["LanguageModelingHead"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CS_Transformer["StandardizedTransformer"]
        CS_Embed["model.embed_tokens"]
        CS_Layer["Layer"]
        CS_Attn["Attention"]
        CS_Mlp["Mlp"]
        CS_Norm["model.norm"]
        CS_Head["model.lm_head"]
        CS_Rename["RENAME Map"]
        CS_Envoys["ENVOYS Dict"]
    end

    NL_Embed --> CS_Embed
    NL_Block --> CS_Layer
    NL_Attn --> CS_Attn
    NL_MLP --> CS_Mlp
    NL_Norm --> CS_Norm
    NL_Head --> CS_Head
    CS_Transformer --> CS_Rename
    CS_Transformer --> CS_Envoys
```
Sources: [nnterp/__init__.py:1-29](), [site/docs/guide/names.md:1-43]()

---

## Standard Values and Tensor Layouts

Values exposed by envoys are managed via `EProperty` and `DerivedEProperty` descriptors [nnterp/__init__.py:38-41](). Each value has a strict axis layout annotated via `jaxtyping` classes exported from `nnterp.components` [site/docs/guide/values/layouts.md:1-47]().

| Layout Class | Canonical Axes | Represented Values |
| --- | --- | --- |
| `Residual` | `batch seq hidden_size` | `layer_input`, `layer_output`, `attention_output`, `mlp_output`, `token_embeddings` [site/docs/guide/values/layouts.md:35]() |
| `Logits` | `batch seq vocab_size` | `logits`, `lm_head_output` [site/docs/guide/values/layouts.md:36]() |
| `NextTokenProbs` | `batch vocab_size` | `next_token_probs` [site/docs/guide/values/layouts.md:37]() |
| `Queries` | `batch num_heads seq qk_head_dim` | `attention_queries` [site/docs/guide/values/layouts.md:39]() |
| `Pattern` | `batch num_heads query key` | `attention_scores`, `attention_probabilities` [site/docs/guide/values/layouts.md:42]() |
| `HeadOutputs` | `batch seq num_heads head_dim` | `attention_head_outputs`, `attention_premix` [site/docs/guide/values/layouts.md:43]() |
| `Neurons` | `batch seq intermediate_size` | `mlp_activation`, `mlp_neurons` [site/docs/guide/values/layouts.md:44]() |

Sources: [nnterp/__init__.py:38-52](), [site/docs/guide/values/layouts.md:1-98]()

---

## Residual-Stream Identity

The core relationship governing transformer blocks defines sublayer contributions relative to the residual stream [site/docs/guide/values/residual-stream.md:1-44](). 

Title: Residual Stream Dataflow and EProperty Mapping
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_InStream["ResidualStreamEnteringBlock"]
        NL_AttnContrib["AttentionSublayerContribution"]
        NL_MlpContrib["MLPSublayerContribution"]
        NL_OutStream["ResidualStreamLeavingBlock"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CS_LayerIn["Layer.layer_input"]
        CS_AttnOut["Attention.attention_output"]
        CS_MlpOut["Mlp.mlp_output"]
        CS_LayerOut["Layer.layer_output"]
        CS_Prop["EProperty Descriptor"]
        CS_Derived["DerivedEProperty"]
    end

    NL_InStream --> CS_LayerIn
    NL_AttnContrib --> CS_AttnOut
    NL_MlpContrib --> CS_MlpOut
    NL_OutStream --> CS_LayerOut
    CS_LayerOut --> CS_Prop
    CS_AttnOut --> CS_Prop
```

The mathematical identity verified across sequential blocks is:
$$\text{layer\_input} + \text{attention\_output} + \text{mlp\_output} == \text{layer\_output}$$

On parallel blocks (e.g., GPT-NeoX, Falcon), contributions sum in alternate groupings or require floating-point tolerances due to hardware execution order [site/docs/guide/values/residual-stream.md:23]() [site/docs/guide/values/residual-stream.md:57]().

Sources: [site/docs/guide/values/residual-stream.md:1-106]()

---

## Availability and the `Unavailable` Exception

Not all checkpoints support every standardized value (e.g., attention patterns under SDPA or missing feed-forward components in hybrid models) [site/docs/guide/values/availability.md:1-64](). The `model.support()` method evaluates configuration flags and module trees prior to execution, returning `None` for available descriptors or a string detailing the reason for unavailability [site/docs/guide/values/availability.md:3-33]().

```python
try:
    with model.trace("The Eiffel Tower is in"):
        pattern = model.layers[0].self_attn.attention_probabilities.save()
except nnterp.Unavailable as error:
    print(error)
```
Attempting to read or write an unavailable property raises `nnterp.Unavailable` immediately before trace execution [site/docs/guide/values/availability.md:65-68]().

Sources: [nnterp/__init__.py:38-52](), [site/docs/guide/values/availability.md:1-117]()

---

# Page: Core Library (nnterp)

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

# Page: StandardizedTransformer

# StandardizedTransformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [docs/developing/eproperty-internals.md](docs/developing/eproperty-internals.md)
- [docs/developing/testing.md](docs/developing/testing.md)
- [docs/reference/api-quick-reference.md](docs/reference/api-quick-reference.md)
- [docs/usage/attention-interior.md](docs/usage/attention-interior.md)
- [docs/usage/availability.md](docs/usage/availability.md)
- [docs/usage/loading.md](docs/usage/loading.md)
- [nnterp/components/eproperty.py](nnterp/components/eproperty.py)
- [nnterp/components/state_space.py](nnterp/components/state_space.py)
- [nnterp/order.py](nnterp/order.py)
- [nnterp/standardized.py](nnterp/standardized.py)
- [site/docs/guide/loading.md](site/docs/guide/loading.md)
- [site/docs/guide/values/attention.md](site/docs/guide/values/attention.md)
- [tests/test_order.py](tests/test_order.py)
- [tests/test_tensor_parallel.py](tests/test_tensor_parallel.py)
- [tests/tp_worker.py](tests/tp_worker.py)

</details>



## Purpose and scope

`StandardizedTransformer` is nnterp’s transformer wrapper over nnsight’s `TransformersModel`. It presents model families through a common envoy tree and standard values, while retaining the inherited nnsight model interface. This parent page introduces construction, family selection, naming, root values, key methods, and value ordering; see [Availability and Forward Order](#2.1.1) for details on availability, `Unavailable`, and forward-order tracking. [CLAUDE.md:7-13]()

Sources: [CLAUDE.md:7-13]()

## Construction and family resolution

Create a `StandardizedTransformer` from a Hub repository ID or an already-loaded module. Arguments understood by `TransformersModel` pass through; nnterp adds `family=`, `rename=`, `envoys=`, and `tokenizer_kwargs=`. By default, family selection uses the model configuration’s `model_type`; multimodal configs may resolve from their language model’s `text_config`. [docs/reference/api-quick-reference.md:60-77]() [docs/usage/loading.md:43-47]() [docs/usage/loading.md:54-70]()

Passing `family=` selects a family for that load instead of the usual lookup. When no family is found, the default family attempts a best-effort standardization; use `support()` to inspect what the resulting model can provide. [docs/reference/api-quick-reference.md:68-77]() [docs/usage/loading.md:72-89]()

Sources: [docs/reference/api-quick-reference.md:60-77](), [docs/usage/loading.md:43-47](), [docs/usage/loading.md:54-89]()

**Diagram: From model configuration to standardized family**

```mermaid
flowchart LR
    A["repo_id or loaded module"] --> B["TransformersModel configuration"]
    B --> C["config.model_type or text_config.model_type"]
    C --> D["nnterp.families resolution"]
    E["family= override"] --> D
    D --> F["model.family"]
    F --> G["RENAME"]
    F --> H["ENVOYS"]
    G --> I["standardized envoy tree"]
    H --> I
```

Sources: [docs/usage/loading.md:54-70](), [docs/reference/api-quick-reference.md:68-75]()

## Renames and envoys

A family supplies `RENAME` aliases and `ENVOYS` component classes to nnsight. The aliases expose familiar paths such as `model.layers[i].self_attn` across differing native module trees; the envoy classes host standardized values on those modules. Optional `rename=` and `envoys=` entries merge over the family configuration, with caller-provided keys taking precedence. [CLAUDE.md:7-10]() [docs/usage/loading.md:13-18]() [docs/reference/api-quick-reference.md:71-75]()

Sources: [CLAUDE.md:7-10](), [docs/usage/loading.md:13-18](), [docs/reference/api-quick-reference.md:71-75]()

**Diagram: Standard vocabulary mapped to model-tree entities**

```mermaid
flowchart LR
    A["model.layers[i].self_attn"] --> B["family RENAME"]
    C["native attention module"] --> B
    B --> A
    D["family ENVOYS"] --> E["Attention envoy"]
    A --> E
    E --> F["attention_output"]
    E --> G["attention_probabilities"]
    H["model.layers[i].mlp"] --> I["Mlp envoy"]
    I --> J["mlp_output"]
```

Sources: [CLAUDE.md:7-10](), [docs/reference/api-quick-reference.md:46-53](), [site/docs/guide/values/attention.md:3-18]()

## Root values and shared interface

The shared `Standardized` base defines root values, model sizes, support reporting, and methods over standardized values. Root values include model outputs and input-related values; examples include `logits`, `token_embeddings`, `next_token_probs`, `input_ids`, and `attention_mask`. Their layouts and availability are part of the public value contract. [nnterp/standardized.py:74-92]() [docs/reference/api-quick-reference.md:79-83]() [CLAUDE.md:52-53]()

`StandardizedProperty` provides read-only configuration-backed properties that a family may override, while `StandardizedCapability` allows a family to replace a shared method implementation. This keeps family-specific size and capability behavior alongside the family’s naming and envoy definitions. [nnterp/standardized.py:30-71]()

Sources: [nnterp/standardized.py:30-92](), [docs/reference/api-quick-reference.md:79-83](), [CLAUDE.md:52-53]()

**Diagram: Root values in code and usage space**

```mermaid
flowchart TB
    A["Standardized"] --> B["model.logits"]
    A --> C["model.token_embeddings"]
    A --> D["model.next_token_probs"]
    A --> E["model.input_ids"]
    A --> F["model.attention_mask"]
    A --> G["StandardizedProperty sizes"]
    H["model.trace"] --> B
    H --> C
```

Sources: [nnterp/standardized.py:74-92](), [docs/reference/api-quick-reference.md:79-83](), [CLAUDE.md:52-53]()

## Methods over standardized values

`steer()` adds a scaled vector to selected blocks’ `layer_output`, with optional token-position and batch selection. `skip_layers()` routes the residual stream around an inclusive block range, optionally using a supplied tensor. Both are methods on `Standardized`; detailed usage belongs with the methods guide. [nnterp/standardized.py:92-129]() [CLAUDE.md:63-65]()

`project_on_vocab()` maps hidden states into vocabulary space; family-specific implementations can replace the shared capability. `get_topk_closest_tokens()` uses that projection to report likely tokens for hidden states. [nnterp/standardized.py:57-71]() [nnterp/standardized.py:153-156]() [CLAUDE.md:63-65]()

Sources: [nnterp/standardized.py:57-71](), [nnterp/standardized.py:92-129](), [nnterp/standardized.py:153-156](), [CLAUDE.md:63-65]()

## `support()`, `order()`, and `rank()`

`support()` reports which standard values are available, including per-layer reasons when availability differs across blocks. An unavailable value raises `nnterp.Unavailable` when accessed. These APIs let callers check value support before tracing; the child page explains the reporting model and forward-order scan in detail. [docs/usage/availability.md:13-20]() [docs/usage/availability.md:39-51]() [docs/usage/availability.md:107-121]()

`order()` reports the forward positions of values, and `rank()` gives a sortable position for a named value (and, for block values, its layer). This supports arranging reads in execution order. For details, see [Availability and Forward Order](#2.1.1). [tests/test_order.py:1-1]() [tests/test_order.py:38-57]()

Sources: [docs/usage/availability.md:13-20](), [docs/usage/availability.md:39-51](), [docs/usage/availability.md:107-121](), [tests/test_order.py:1-1](), [tests/test_order.py:38-57]()

---

# Page: Availability and Forward Order

# Availability and Forward Order

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/api-quick-reference.md](docs/reference/api-quick-reference.md)
- [docs/usage/availability.md](docs/usage/availability.md)
- [nnterp/components/state_space.py](nnterp/components/state_space.py)
- [nnterp/order.py](nnterp/order.py)
- [nnterp/standardized.py](nnterp/standardized.py)
- [site/docs/guide/names.md](site/docs/guide/names.md)
- [site/docs/guide/values/availability.md](site/docs/guide/values/availability.md)
- [site/docs/guide/values/layouts.md](site/docs/guide/values/layouts.md)
- [site/docs/reference/glossary.md](site/docs/reference/glossary.md)
- [tests/test_order.py](tests/test_order.py)

</details>



This page details how `nnterp` determines and reports the availability of standard values within a model. It covers the `Unavailable` error, the `support()` method, and the `nnterp/order.py` module, which tracks the forward pass order of values.

## Value Availability

Not all standard values are present in every model checkpoint. For example, some models lack an MLP module, or certain attention interior values might be unavailable if the model uses `sdpa` (Scaled Dot-Product Attention) instead of `eager` attention. `nnterp` provides mechanisms to query value availability before execution and raises specific errors when unavailable values are accessed.

### `model.support()`

The `support()` method on a `StandardizedTransformer` instance provides a comprehensive report of which standard values are available for that specific model and why others are not [nnterp/standardized.py:509-510]().

- **Return Value**: `support()` returns a dictionary where keys are standard value names (e.g., `"logits"`, `"self_attn.attention_probabilities"`).
    - A `None` value indicates the value is available.
    - A string value provides the reason for unavailability.
    - For block-level values, if all blocks have the value, it's `None`. Otherwise, it's a dictionary `{layer_index: reason}` for blocks where the value is unavailable [docs/usage/availability.md:40-42]().

- **Forms of `support()`**:
    - `model.support()`: Reports availability for all root values and all block values across all layers [docs/usage/availability.md:40-42]().
    - `model.support(layer=i)`: Reports availability for values within a specific layer `i` [docs/usage/availability.md:43]().
    - `envoy.support()`: Reports availability for values directly hosted by a specific envoy (e.g., `model.layers[0].self_attn.support()`) [docs/usage/availability.md:44]().

- **Example**:
    ```python
    from nnterp import StandardizedTransformer

    model = StandardizedTransformer("facebook/opt-125m", dispatch=True)
    support = model.support()

    print(support["layer_output"]) # None
    print(support["self_attn.attention_probabilities"][0]) # "read inside the eager attention forward, but this model runs 'sdpa'; ..."
    print("mlp.mlp_output" in support) # False (OPT has no MLP)
    ```
    [docs/usage/availability.md:26-33]()

- **Reasons for Unavailability**: Common reasons include:
    - `read inside the eager attention forward, but this model runs 'sdpa'; load with attn_implementation='eager'`: For attention interior values when `attn_implementation` is not `"eager"` [docs/usage/availability.md:125-127]().
    - `no self_attn module on this block`: For values of a module that is absent on a specific block (common in hybrid architectures) [docs/usage/availability.md:90-91]().
    - `the state after each token is materialized only by the token-by-token kernel`: For recurrent mixer states when not configured for per-token state materialization [docs/usage/availability.md:94-97]().

Sources: [nnterp/standardized.py:509-510](), [docs/usage/availability.md:40-44](), [docs/usage/availability.md:26-33](), [docs/usage/availability.md:125-127](), [docs/usage/availability.md:90-91](), [docs/usage/availability.md:94-97]()

### `Unavailable` Error

Attempting to read or write an unavailable value will raise an `nnterp.Unavailable` exception [nnterp/components/eproperty.py:100-101](). This error is raised at the point of access, before the model's forward pass begins, and includes the same reason string reported by `support()` [docs/usage/availability.md:109-111]().

```python
import nnterp

model = nnterp.StandardizedTransformer("openai-community/gpt2", dispatch=True)
try:
    with model.trace("The Eiffel Tower is in"):
        pattern = model.layers[0].self_attn.attention_probabilities.save()
except nnterp.Unavailable as error:
    print(error)
# Unavailable: model.transformer.h.0.attn.attention_probabilities is not available:
#   read inside the eager attention forward, but this model runs 'sdpa'; load with attn_implementation='eager'
```
[docs/usage/availability.md:113-117]()

If a module itself does not exist on a block (e.g., `mlp` on OPT), accessing it will raise a standard `AttributeError`, not `Unavailable` [docs/usage/availability.md:119-121]().

Sources: [nnterp/components/eproperty.py:100-101](), [docs/usage/availability.md:109-111](), [docs/usage/availability.md:113-117](), [docs/usage/availability.md:119-121]()

## Forward Order Tracking (`nnterp/order.py`)

The `nnterp/order.py` module is responsible for determining the execution order of standard values during a model's forward pass. This information is crucial for understanding data flow and for sorting interventions or reads in a causally consistent manner.

### `model.order()` and `model.rank()`

`StandardizedTransformer` instances provide two methods to query the forward order:

-   `model.order(layer: int | None = None) -> dict[str, int]`: Returns a dictionary mapping standard value names to their rank (an integer representing their position in the forward pass).
    -   If `layer` is `None`, it returns the order of root-level values.
    -   If `layer` is an integer, it returns the order of values within that specific block [tests/test_order.py:40-44]().
    -   The ranks are relative to the scope (root or block), starting from 0.

-   `model.rank(name: str, layer: int | None = None) -> tuple[int, int]`: Returns a tuple `(layer_index, value_rank)` representing the global rank of a specific value.
    -   `layer_index` is `-1` for root values before any blocks, `model.num_layers` for root values after all blocks, and the actual layer index for block-specific values.
    -   `value_rank` is the rank within that specific scope [tests/test_order.py:45-49]().
    -   This global rank can be used to sort a list of reads to ensure they are processed in forward order [tests/test_order.py:54-57]().

### Implementation Details

The forward order is determined by a "probe run" using `nnterp.order.probe()` [nnterp/order.py:26-49]().

1.  **`nnterp.order.available(host, prefix)`**: Gathers all available standard values for a given host (e.g., `model`, `Layer`, `Attention`) [nnterp/order.py:13-15]().
2.  **`nnterp.order.block_values(block)`**: Extends `available` to include values from a block and its standard children (e.g., `self_attn`, `mlp`) [nnterp/order.py:18-22]().
3.  **`nnterp.order.compute(model)`**: This is the core function that orchestrates the probing [nnterp/order.py:53-88]().
    -   It identifies unique "shapes" of blocks (block class and the set of values it contains) to avoid redundant probing in hybrid models [nnterp/order.py:64-66]().
    -   It collects all available root values and one instance of each unique block shape as `targets` [nnterp/order.py:67-70]().
    -   It attempts to run `probe` using `model.scan` (which uses meta tensors and no weights for efficiency) [nnterp/order.py:71-72]().
    -   If `model.scan` fails (e.g., due to data-dependent branches in the forward pass), it falls back to `model.trace`, which loads weights [nnterp/order.py:73-74]().
    -   The `probe` function performs a special trace:
        -   It invokes the model with a dummy prompt.
        -   For each target value, it performs an empty `tracer.invoke()` and accesses the value (`getattr(host, prop.name)`). This action "parks" the read until the forward pass reaches that value's location.
        -   When the value is reached, its `location` (either its source operation or its derived property identifier) is recorded along with its `layer` and `name`.
        -   The list of recorded locations is returned in the order they were encountered during the forward pass [nnterp/order.py:39-49]().
    -   The `compute` function then processes these ordered locations to assign ranks, handling root values before blocks (`-1`), within blocks (`layer_index`), and root values after blocks (`num_layers`) [nnterp/order.py:76-86]().
4.  **`nnterp.order.cached(model)`**: Caches the computed order for a given model instance to avoid recomputing it [nnterp/order.py:91-94](). This also ensures that kernel routing (e.g., `route_kernels`) is applied before the order is measured.

### Diagram: Forward Order Computation Flow

```mermaid
graph TD
    A["StandardizedTransformer.order()/rank()"] --> B{Is order cached?};
    B -- Yes --> C["Return cached order"];
    B -- No --> D["nnterp.order.cached()"];

    D --> E["nnterp.order.compute(model)"];

    E --> F["Identify unique block shapes"];
    E --> G["Collect all available root values and one of each block shape as 'targets'"];

    G --> H{"Try nnterp.order.probe(model, targets, model.scan)"};
    H -- Success --> I["Process probe results"];
    H -- Failure (e.g., meta tensor issues) --> J{"Try nnterp.order.probe(model, targets, model.trace)"};
    J -- Success --> I;
    J -- Failure --> K["Raise error"];

    I --> L["Assign ranks: -1 (pre-blocks), layer_idx (in-block), num_layers (post-blocks)"];
    L --> M["Cache computed order"];
    M --> C;

    subgraph nnterp.order.probe()
        P1["tracer.invoke('dummy prompt')"]
        P2["For each target (layer, name, host, prop):"]
        P3["  tracer.invoke()"]
        P4["  Access value: getattr(host, prop.name)"]
        P5["  (Read parks until forward reaches value's location)"]
        P6["  Record (layer, name, location) when value is served"]
        P1 --> P2;
        P2 --> P3;
        P3 --> P4;
        P4 --> P5;
        P5 --> P6;
        P6 --> P7["Return ordered list of (layer, name, location)"];
    end

    H --> P1;
    J --> P1;
```
**Diagram: Forward Order Computation Flow**

Sources: [nnterp/order.py:26-49](), [nnterp/order.py:13-15](), [nnterp/order.py:18-22](), [nnterp/order.py:53-88](), [nnterp/order.py:64-66](), [nnterp/order.py:67-70](), [nnterp/order.py:71-72](), [nnterp/order.py:73-74](), [nnterp/order.py:39-49](), [nnterp/order.py:76-86](), [nnterp/order.py:91-94](), [tests/test_order.py:40-44](), [tests/test_order.py:45-49](), [tests/test_order.py:54-57]()

### Example: Llama Block Order

The `tests/test_order.py` file provides a concrete example of the expected forward order for a Llama block:

```python
LLAMA_BLOCK = {
    "layer_input": 0,
    "attention_norm_output": 1,
    "self_attn.attention_queries": 2,
    "self_attn.attention_keys": 2,
    "self_attn.attention_values": 2,
    "self_attn.attention_scores": 3,
    "self_attn.attention_probabilities": 4,
    "self_attn.attention_head_outputs": 5,
    "self_attn.attention_premix": 6,
    "self_attn.attention_output": 7,
    "layer_mid": 8,
    "mlp_norm_output": 9,
    "mlp_input": 10,
    "mlp.mlp_activation": 11,
    "mlp.mlp_neurons": 12,
    "mlp.mlp_output": 13,
    "layer_output": 14,
}
```
[tests/test_order.py:12-30]()

Notice that `attention_queries`, `attention_keys`, and `attention_values` share the same rank (2). This is because they are typically arguments to a single attention call and are considered to occur at the same "location" in the forward pass [nnterp/order.py:45-46]().

Sources: [tests/test_order.py:12-30](), [nnterp/order.py:45-46]()

---

# Page: Component System

# Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [docs/developing/index.md](docs/developing/index.md)
- [docs/developing/releasing.md](docs/developing/releasing.md)
- [docs/usage/index.md](docs/usage/index.md)
- [docs/usage/residual-stream.md](docs/usage/residual-stream.md)
- [docs/usage/root-values.md](docs/usage/root-values.md)
- [docs/usage/vocabulary.md](docs/usage/vocabulary.md)
- [nnterp/__init__.py](nnterp/__init__.py)
- [nnterp/components/__init__.py](nnterp/components/__init__.py)
- [nnterp/components/layer.py](nnterp/components/layer.py)
- [nnterp/components/standard.py](nnterp/components/standard.py)
- [nnterp/components/vision.py](nnterp/components/vision.py)
- [site/gen_reference.py](site/gen_reference.py)
- [tests/families/suite.py](tests/families/suite.py)
- [tests/families/vision_suite.py](tests/families/vision_suite.py)

</details>



The `nnterp/components` package establishes a unified standardization layer for transformer interpretability by wrapping native model modules in standard envoy classes [nnterp/__init__.py:18-25, nnterp/components/__init__.py:1-15]. These components map diverse architecture implementations into a consistent vocabulary consisting of decoder layers, attention modules, feed-forward networks, mixture-of-experts blocks, recurrent mixers, and vision towers [nnterp/components/__init__.py:1-16]. 

Every component acts as an nnsight `Envoy` [nnsight/intervention/envoy.py:15-15] that hosts standardized values through custom property descriptors (`EProperty` and `DerivedEProperty`) [nnterp/components/eproperty.py:1-50]. When a model executes under a trace, these components provide uniform access to internal activations, contribution identities, and sublayer states regardless of the underlying checkpoint family [nnterp/components/__init__.py:23-30].

---

## Envoy Hierarchy and Code Entities

The component system is anchored by the base class `Standard` [nnterp/components/standard.py:138-151] and specialized subclasses that correspond to architectural building blocks. The diagram below bridges natural language descriptions of model components to their concrete code entities within `nnterp/components`.

```mermaid
graph TD
    Root["StandardizedTransformer"] -->|Root Envoys| Base["Standard (nnterp/components/standard.py)"]
    Base -->|Decoder Block| Layer["Layer (nnterp/components/layer.py)"]
    Base -->|Attention Module| Attention["Attention (nnterp/components/attention.py)"]
    Base -->|Feed-Forward| Mlp["Mlp (nnterp/components/mlp.py)"]
    Base -->|Mixture of Experts| Moe["Moe (nnterp/components/moe.py)"]
    Base -->|Recurrent Mixer| Recurrent["RecurrentMixer (nnterp/components/recurrent.py)"]
    Recurrent -->|Gated DeltaNet| LinAttn["LinearAttention (nnterp/components/linear_attention.py)"]
    Recurrent -->|Mamba-1 SSM| Scan["SelectiveScan (nnterp/components/selective_scan.py)"]
    Recurrent -->|Mamba-2 SSD| StateSpace["StateSpace (nnterp/components/state_space.py)"]
    Base -->|Vision Tower| Vision["Vision (nnterp/components/vision.py)"]
    Vision -->|Patch Scatter| Scatter["ImageScatter (nnterp/components/vision.py)"]

    style Root fill:#fff,stroke:#333,stroke-width:2px
    style Layer fill:#fff,stroke:#333,stroke-width:2px
    style Attention fill:#fff,stroke:#333,stroke-width:2px
    style Mlp fill:#fff,stroke:#333,stroke-width:2px
    style Moe fill:#fff,stroke:#333,stroke-width:2px
    style Recurrent fill:#fff,stroke:#333,stroke-width:2px
    style Vision fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [nnterp/__init__.py:38-41](), [nnterp/components/__init__.py:1-87](), [nnterp/components/standard.py:138-151]()*

---

## Core Descriptors and Sub-Topics

The system relies on descriptor-based value binding to expose tensors cleanly. For detailed mechanics on specific sub-systems, refer to the respective child pages:

- **EProperty Descriptors**: Internal mechanics of `EProperty` and `DerivedEProperty`, including resolution paths (`.output`, `.source`, relative walks), postprocessing, assignment handling, and `Unavailable` exceptions. For details, see [EProperty Descriptors](#2.2.1) [nnterp/components/__init__.py:32-51].
- **Attention, MLP and MoE Components**: Internal structures defined in `attention.py`, `mlp.py`, and `moe.py`. Covers query/key/value tensors, attention scores, probability distributions, head outputs, and expert routing logits/weights. For details, see [Attention, MLP and MoE Components](#2.2.2) [nnterp/components/__init__.py:53-66].
- **Recurrent Mixers and State Space**: Standardization across Mamba-1, Mamba-2, and DeltaNet via `recurrent.py`, `linear_attention.py`, `selective_scan.py`, and `state_space.py`. Covers decay parameters, betas, and recurrent state vectors. For details, see [Recurrent Mixers and State Space](#2.2.3) [nnterp/components/__init__.py:67-83].
- **Vision Components**: Multimodal handling in `vision.py`, covering the vision tower (`VisionLayer`, `VisionAttention`, `VisionMlp`), feature projectors, `ImageScatter`, and text-image alignment through `image_token_mask` and `image_features`. For details, see [Vision Components](#2.2.4) [nnterp/components/__init__.py:84-87].

---

## Residual Stream and Sublayer Contributions

A central invariant enforced across all transformer and recurrent components is the residual stream identity [nnterp/components/__init__.py:23-30]. Sublayers calculate contributions that sum directly into the residual stream, irrespective of whether the native block uses sequential, parallel, or sandwich normalization layouts [nnterp/components/__init__.py:23-30].

```mermaid
graph LR
    Input["layers[i].input"] --> Block["Decoder Block (Layer)"]
    Block -->|Attention Sublayer| AttnOut["self_attn.attention_output"]
    Block -->|MLP Sublayer| MlpOut["mlp.mlp_output"]
    AttnOut --> Sum((" + "))
    MlpOut --> Sum
    Input --> Sum
    Sum --> Output["layers[i].layer_output"]

    style Input fill:#fff,stroke:#333,stroke-width:2px
    style Block fill:#fff,stroke:#333,stroke-width:2px
    style AttnOut fill:#fff,stroke:#333,stroke-width:2px
    style MlpOut fill:#fff,stroke:#333,stroke-width:2px
    style Sum fill:#fff,stroke:#333,stroke-width:2px
    style Output fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [nnterp/components/__init__.py:23-30](), [nnterp/components/layer.py:1-60]()*, [docs/usage/residual-stream.md:1-40]()

The boundary values and intermediate states exposed across components are summarized below:

| Component / Boundary | Standard Value Name | Code Entity / Descriptor | Role |
| :--- | :--- | :--- | :--- |
| **Layer** | `layer_output` | `Layer.layer_output` [nnterp/components/layer.py]() | Residual stream leaving the block |
| **Attention** | `attention_output` | `Attention.attention_output` [nnterp/components/attention.py]() | Attention sublayer contribution to stream |
| **MLP** | `mlp_output` | `Mlp.mlp_output` [nnterp/components/mlp.py]() | Feed-forward sublayer contribution to stream |
| **MoE** | `routed_output` | `Moe.routed_output` [nnterp/components/moe.py]() | Routed mixture expert contribution |
| **Vision** | `image_features` | `Vision.image_features` [nnterp/components/vision.py]() | Projected image patches for text embedding scatter |

*Sources: [nnterp/components/__init__.py:38-87](), [nnterp/components/layer.py:1-104]()*, [docs/usage/residual-stream.md:13-20]()

---

# Page: EProperty Descriptors

# EProperty Descriptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [GAPS.md](GAPS.md)
- [docs/developing/architecture.md](docs/developing/architecture.md)
- [docs/developing/contributing.md](docs/developing/contributing.md)
- [docs/developing/eproperty-internals.md](docs/developing/eproperty-internals.md)
- [docs/developing/testing.md](docs/developing/testing.md)
- [docs/extending/adding-a-family.md](docs/extending/adding-a-family.md)
- [docs/extending/custom-values.md](docs/extending/custom-values.md)
- [docs/extending/registering.md](docs/extending/registering.md)
- [docs/patterns/cross-family-sweep.md](docs/patterns/cross-family-sweep.md)
- [docs/usage/attention-interior.md](docs/usage/attention-interior.md)
- [docs/usage/layouts.md](docs/usage/layouts.md)
- [docs/usage/loading.md](docs/usage/loading.md)
- [nnterp/components/eproperty.py](nnterp/components/eproperty.py)
- [site/docs/guide/loading.md](site/docs/guide/loading.md)
- [site/docs/guide/values/attention.md](site/docs/guide/values/attention.md)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/test_tensor_parallel.py](tests/test_tensor_parallel.py)
- [tests/tp_worker.py](tests/tp_worker.py)

</details>



This page covers the technical internals of `EProperty` and `DerivedEProperty` descriptors in `nnterp`. It details how standard values are resolved, read via `.output` or `.source`, transformed, assigned, and how availability checks (`Unavailable`) are enforced before execution.

Sources: [nnterp/components/eproperty.py](), [docs/developing/eproperty-internals.md]()

---

## Core Architecture: `EProperty` and `DerivedEProperty`

An `EProperty` extends nnsight's native `eproperty` class (`[nnterp/components/eproperty.py]()`) by introducing two core capabilities:
1. **Compile-time and run-time availability checking** via `Unavailable` errors and check predicates (`[nnterp/components/eproperty.py]()`).
2. **Path-based key resolution**, allowing a single descriptor to target the host module, a relative sibling path, an absolute root path, or a dynamically drilled operation inside an eager forward pass (`[nnterp/components/eproperty.py]()`).

`DerivedEProperty` computes values dynamically by combining multiple served standard values during a trace.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    sub5 -- "Standard Value" --> sub6
    
    sub5_val1["\"Attention Probabilities\""] --> sub6_cls1["nnterp.components.attention.Attention.attention_probabilities"]
    sub5_val2["\"Layer Output\""] --> sub6_cls2["nnterp.components.layer.Layer.layer_output"]
    sub5_val3["\"Unavailable Reason\""] --> sub6_cls3["nnterp.components.eproperty.EProperty.reason"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `EProperty`.*

Sources: [nnterp/components/eproperty.py](), [docs/developing/eproperty-internals.md]()

---

## Resolution Paths and Data Flow

When a user reads or writes a standard value through an envoy attribute, `EProperty.__get__` and `EProperty.__set__` resolve the target location using key string patterns:

- **Host Output (`"output"`):** Targets the output of the current module (`[nnterp/components/eproperty.py]()`).
- **Relative Path (`"../norm.output"`):** Steps up or sideways across the envoy tree using native module names or aliases (`[nnterp/components/eproperty.py]()`).
- **Absolute Root Path (`"/projector.output"`):** Anchored at `envoy.root` and walked downward (`[nnterp/components/eproperty.py]()`).
- **Source Operation (`"source.<call>.source.<op>.output"`):** Drills into the runtime execution graph of a forward function, instrumenting it for the current run (`[nnterp/components/eproperty.py]()`, `[docs/developing/eproperty-internals.md]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace
    A["\"Read Standard Value\""] --> B["\"Check Availability\""]
    B --> C["\"Resolve Location Path\""]
    C --> D["\"Fetch via Mediator\""]
    end

    subgraph CodeEntitySpace
    A1["EProperty.__get__"] --> B1["EProperty._check"]
    B1 --> C1["Envoy.get / SourceEnvoy.source"]
    C1 --> D1["Mediator.value"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    classDef default stroke:#000,fill:none;
```
*Figure 2: Data flow bridge from access request to nnsight `Mediator` retrieval.*

Sources: [nnterp/components/eproperty.py](), [nnsight src/nnsight/intervention/eproperty.py]()

---

## Postprocessors, Transforms, and Assignment

Reading and writing via `EProperty` leverages nnsight's `WriteBack` mechanism (`[nnsight src/nnsight/intervention/eproperty.py]()`):
- **Preprocessing:** The stub function decorated by `EProperty` acts as a preprocess on the served value before it is returned to the user (`[docs/developing/eproperty-internals.md]()`).
- **Transforms:** When a view is reshaped or sliced, a `WriteBack` closure (`partial(transform, obj, view, raw)`) is bound to `mediator.transform` (`[docs/developing/eproperty-internals.md]()`).
- **Flush on Execution:** `Mediator.flush` applies queued swaps when the worker advances, ensuring in-place edits and reassignments correctly write back into the computation graph (`[docs/developing/eproperty-internals.md]()`).
- **Tensor-Parallel Reassembly:** For models sharded across devices, `EProperty.piece_axis` gathers values along split dimensions (such as heads or neurons) on read and splits edits back across ranks (`[nnterp/components/eproperty.py](), [tests/test_tensor_parallel.py]()`).

Sources: [nnterp/components/eproperty.py](), [nnsight src/nnsight/intervention/eproperty.py](), [tests/test_tensor_parallel.py]()

---

## Error Handling and Availability (`Unavailable`)

If a checkpoint lacks a particular value (e.g., reading attention interior probabilities on a model loaded with `sdpa` instead of `eager`), the descriptor raises `Unavailable` before execution (`[nnterp/components/eproperty.py]()`):

- `EProperty.reason(obj)` evaluates the `unavailable` predicate against the envoy instance (`[nnterp/components/eproperty.py]()`).
- If a reason string is returned, `_check(obj)` raises `Unavailable` immediately upon access (`[nnterp/components/eproperty.py]()`).
- `Standard.support()` aggregates these reason states across the entire model without raising exceptions (`[docs/usage/availability.md](), [nnterp/components/eproperty.py]()`).
- Target attribute lookups that fail due to missing underlying modules raise `RuntimeError` wrapped via `_check` to prevent naked `AttributeError` suppressions (`[nnterp/components/eproperty.py]()`).

Sources: [nnterp/components/eproperty.py](), [docs/usage/availability.md]()

---

# Page: Attention, MLP and MoE Components

# Attention, MLP and MoE Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/extending/overriding-values.md](docs/extending/overriding-values.md)
- [docs/usage/mixture-of-experts.md](docs/usage/mixture-of-experts.md)
- [nnterp/components/attention.py](nnterp/components/attention.py)
- [nnterp/components/moe.py](nnterp/components/moe.py)
- [nnterp/families/bloom.py](nnterp/families/bloom.py)
- [nnterp/families/dbrx.py](nnterp/families/dbrx.py)
- [nnterp/families/doge.py](nnterp/families/doge.py)
- [nnterp/families/granitemoe.py](nnterp/families/granitemoe.py)
- [nnterp/families/granitemoe_swa.py](nnterp/families/granitemoe_swa.py)
- [nnterp/families/granitemoehybrid.py](nnterp/families/granitemoehybrid.py)
- [nnterp/families/granitemoeshared.py](nnterp/families/granitemoeshared.py)
- [nnterp/families/minimax_m2.py](nnterp/families/minimax_m2.py)
- [nnterp/families/olmo_hybrid.py](nnterp/families/olmo_hybrid.py)
- [nnterp/families/qwen2_moe.py](nnterp/families/qwen2_moe.py)
- [nnterp/families/qwen3_moe.py](nnterp/families/qwen3_moe.py)
- [nnterp/families/zaya.py](nnterp/families/zaya.py)
- [tests/families/test_doge.py](tests/families/test_doge.py)
- [tests/families/test_mamba.py](tests/families/test_mamba.py)
- [tests/families/test_mamba2.py](tests/families/test_mamba2.py)
- [tests/families/test_minimax_m2.py](tests/families/test_minimax_m2.py)
- [tests/families/test_olmo3.py](tests/families/test_olmo3.py)

</details>



This page details the implementation of standard values within the `Attention`, `Mlp`, and `Moe` components. It covers how interior values like query, key, value (q/k/v) tensors, attention scores, probabilities, head outputs, and Mixture-of-Experts (MoE) routing values are exposed and managed by `nnterp`.

## Attention Component

The `Attention` component standardizes access to the internal workings of a transformer's attention mechanism. It provides `EProperty` descriptors for various tensors involved in the attention computation.

### Key Values and Their Locations

The `Attention` component exposes several key values:

*   `attention_input`: The input to the attention sublayer [nnterp/components/attention.py:39-41]().
*   `attention_queries`: The queries tensor, typically after projection and rotary embeddings [nnterp/components/attention.py:45-47]().
*   `attention_keys`: The keys tensor, typically after projection and rotary embeddings [nnterp/components/attention.py:51-53]().
*   `attention_values`: The values tensor, typically after projection [nnterp/components/attention.py:57-59]().
*   `attention_scores`: The raw attention scores (logits) before softmax [nnterp/components/attention.py:63-65]().
*   `attention_probabilities`: The attention probabilities after softmax [nnterp/components/attention.py:69-71]().
*   `attention_head_outputs`: The output of each attention head before concatenation [nnterp/components/attention.py:75-77]().
*   `attention_output`: The final output of the attention sublayer, added to the residual stream [nnterp/components/attention.py:81-83]().

These values are typically sourced from specific operations within the native attention module's forward pass. For example, `attention_queries` often points to the output of the query projection or a subsequent operation like rotary embedding [nnterp/components/attention.py:45-47]().

### Data Flow in Attention

The following diagram illustrates the typical data flow within an attention mechanism and how `nnterp` components map to these stages.

```mermaid
graph TD
    A[Input to Attention Sublayer] --> B{Query Projection}
    A --> C{Key Projection}
    A --> D{Value Projection}

    B --> B1[attention_queries]
    C --> C1[attention_keys]
    D --> D1[attention_values]

    B1 -- "Dot Product" --> E[attention_scores]
    C1 -- "Dot Product" --> E

    E -- "Softmax" --> F[attention_probabilities]

    F -- "Weighted Sum" --> G[attention_head_outputs]
    D1 -- "Weighted Sum" --> G

    G -- "Concatenate & Output Projection" --> H[attention_output]

    subgraph nnterp Attention Component
        B1
        C1
        D1
        E
        F
        G
        H
    end
```
Sources: [nnterp/components/attention.py:39-83]()

## MLP Component

The `Mlp` component standardizes access to the internal values of a transformer's Multi-Layer Perceptron (MLP) or feed-forward network.

### Key Values and Their Locations

The `Mlp` component exposes:

*   `mlp_input`: The input to the MLP sublayer [nnterp/components/mlp.py:30-32]().
*   `mlp_activation`: The output of the activation function within the MLP (e.g., GELU, ReLU) [nnterp/components/mlp.py:36-38]().
*   `mlp_neurons`: The input to the final down-projection layer of the MLP [nnterp/components/mlp.py:42-44]().
*   `mlp_output`: The final output of the MLP sublayer, added to the residual stream [nnterp/components/mlp.py:48-50]().

These values are typically sourced from specific modules or operations within the native MLP's forward pass, such as `act_fn.output` for `mlp_activation` and `down_proj.input` for `mlp_neurons` [nnterp/components/mlp.py:36-44]().

### Data Flow in MLP

```mermaid
graph TD
    A[Input to MLP Sublayer] --> B{Up Projection}
    B --> C{Activation Function}
    C --> D{Down Projection}
    D --> E[MLP Output]

    subgraph nnterp MLP Component
        A_mlp_input[mlp_input]
        C_mlp_activation[mlp_activation]
        D_mlp_neurons[mlp_neurons]
        E_mlp_output[mlp_output]
    end

    A --> A_mlp_input
    C --> C_mlp_activation
    D --> D_mlp_neurons
    E --> E_mlp_output
```
Sources: [nnterp/components/mlp.py:30-50]()

## Mixture-of-Experts (MoE) Component

The `Moe` component extends `Mlp` to provide detailed access to the routing and expert outputs within a Mixture-of-Experts layer. It standardizes the common pattern of MoE computation: router logits, expert selection, and weighted expert outputs.

### MoE Core Logic

Most MoE implementations follow a similar pattern [nnterp/components/moe.py:4-8]():
```python
logits, w, idx = router(x)          # w, idx: [tokens, top_k]; tokens = batch * seq
routed = experts(x, idx, w)         # [tokens, hidden_size]
out    = routed (+ shared(x))
```

`nnterp` reads each value where the model consumes it:
*   `router_logits`: Inside the router's forward, before scoring [nnterp/components/moe.py:10-12]().
*   `expert_weights`, `expert_indices`: As arguments to the experts module [nnterp/components/moe.py:12-13]().
*   `expert_outputs`: Inside `transformers`' grouped experts forward [nnterp/components/moe.py:13-14]().
*   `routed_output`: As the experts' module output [nnterp/components/moe.py:14-15]().

### Key MoE Values and Their Locations

The `Moe` component exposes the following values [nnterp/components/moe.py:106-117]():

*   `router_logits`: The router's logits before scoring, shape `[batch, seq, num_experts]` [nnterp/components/moe.py:106-109](). This is typically read from the `F_linear_0` operation within the router's forward pass [nnterp/components/moe.py:47]().
*   `expert_weights`: The weight each selected expert's output is scaled by, shape `[batch, seq, top_k]` [nnterp/components/moe.py:109-111](). This is read as the third argument to the `experts` module [nnterp/components/moe.py:180-182]().
*   `expert_indices`: The expert each routing slot sends the token to, shape `[batch, seq, top_k]` (int64) [nnterp/components/moe.py:111-112](). This is read as the second argument to the `experts` module [nnterp/components/moe.py:172-174]().
*   `expert_outputs`: Each slot's weighted expert output, shape `[batch, seq, top_k, hidden_size]` [nnterp/components/moe.py:112-114](). This is read from the `weighted_out_view_0` operation within `transformers`' `grouped_mm` or `batched_mm` experts forward [nnterp/components/moe.py:51-52](). It is unavailable if `experts_implementation="eager"` [nnterp/components/moe.py:80-83]().
*   `routed_output`: The sum of the routed experts, without the shared expert [nnterp/components/moe.py:115](). This is the output of the `experts` module [nnterp/components/moe.py:190-192]().
*   `shared_expert_output`: The shared expert's contribution, if the mixture has one [nnterp/components/moe.py:116-117](). This is the output of the `shared_experts` module [nnterp/components/moe.py:200-202]().

The `Moe` component also provides `num_experts` and `top_k` properties, read from the router or experts module [nnterp/components/moe.py:146-147](). The `SCORING` attribute indicates how the router turns logits into weights (e.g., `"softmax"`, `"topk_softmax"`, `"sigmoid"`) [nnterp/components/moe.py:137-140]().

### MoE Data Flow

```mermaid
graph TD
    A[Input to MoE Layer] --> B{Router}
    B -- "router_logits" --> C{Scoring & Top-K Selection}
    C -- "expert_weights" --> D{Experts Module}
    C -- "expert_indices" --> D
    A --> D

    D -- "expert_outputs (per slot)" --> E{Sum Weighted Outputs}
    E -- "routed_output" --> F[MoE Output]

    A --> G{Shared Expert (Optional)}
    G -- "shared_expert_output" --> F

    subgraph nnterp Moe Component
        B_router_logits[router_logits]
        C_expert_weights[expert_weights]
        C_expert_indices[expert_indices]
        D_expert_outputs[expert_outputs]
        E_routed_output[routed_output]
        G_shared_expert_output[shared_expert_output]
    end

    B --> B_router_logits
    C --> C_expert_weights
    C --> C_expert_indices
    D --> D_expert_outputs
    E --> E_routed_output
    G --> G_shared_expert_output
```
Sources: [nnterp/components/moe.py:4-202](), [docs/usage/mixture-of-experts.md:20-28]()

### MoE Availability and Family-Specifics

The availability of MoE values can depend on the specific model family and its configuration. For instance, `expert_outputs` are only available if the `experts_implementation` is `"grouped_mm"` or `"batched_mm"` [nnterp/components/moe.py:75-85]().

Some families might not implement a mixture of experts in a way that exposes these standard values, or might have specific quirks:
*   **Doge**'s `DogeCDMoE` uses product-key routing, which means there's no traditional router or experts module to read values from, making most MoE values unavailable [nnterp/families/doge.py:58-62](), [tests/families/test_doge.py:132-133]().
*   **GraniteMoE-Hybrid**'s `Mlp` component (which represents the shared expert) hosts the mixture values from `block_sparse_moe` if routed experts are present [nnterp/families/granitemoehybrid.py:116-122]().
*   **MiniMax-M2** uses a sigmoid router [nnterp/families/minimax_m2.py:44]().
*   **OLMo-3** and **Gemma-2** use post-attention and post-feedforward layernorms, meaning `attention_output` and `mlp_output` are sourced from these norms rather than the attention/MLP modules directly [docs/extending/overriding-values.md:36-55](), [tests/families/test_olmo3.py:48-50]().

The `no_mixture()` method on the `Moe` class allows families to specify why a particular module does not run a mixture of experts, which then makes the related values unavailable [nnterp/components/moe.py:142-144]().

Sources: [nnterp/components/moe.py:1-228](), [docs/usage/mixture-of-experts.md:1-236](), [docs/extending/overriding-values.md:1-481](), [nnterp/families/doge.py:1-75](), [nnterp/families/granitemoehybrid.py:1-180](), [nnterp/families/minimax_m2.py:1-48](), [tests/families/test_doge.py:1-146](), [tests/families/test_olmo3.py:1-50]()

---

# Page: Recurrent Mixers and State Space

# Recurrent Mixers and State Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/recurrent-mixer-internals.md](docs/developing/recurrent-mixer-internals.md)
- [docs/reference/glossary.md](docs/reference/glossary.md)
- [docs/usage/delta-net.md](docs/usage/delta-net.md)
- [docs/usage/selective-scan.md](docs/usage/selective-scan.md)
- [docs/usage/state-space.md](docs/usage/state-space.md)
- [nnterp/components/recurrent.py](nnterp/components/recurrent.py)
- [nnterp/components/tokens.py](nnterp/components/tokens.py)
- [site/docs/guide/architectures/delta-net.md](site/docs/guide/architectures/delta-net.md)
- [site/docs/guide/architectures/mamba-2.md](site/docs/guide/architectures/mamba-2.md)
- [site/docs/guide/architectures/mamba.md](site/docs/guide/architectures/mamba.md)
- [site/docs/guide/architectures/mixture-of-experts.md](site/docs/guide/architectures/mixture-of-experts.md)
- [tests/test_base.py](tests/test_base.py)

</details>



This page details the standardization of Recurrent Mixers and State Space Models within `nnterp`, focusing on Mamba, Mamba-2 (SSD), and DeltaNet architectures. It covers the implementation of `recurrent.py`, `linear_attention.py`, `selective_scan.py`, and `state_space.py`, explaining how `nnterp` standardizes concepts like decays, betas, and recurrent state across these diverse models. The page delves into the underlying mechanisms for kernel routing, handling of per-token state, and the specific values exposed for each mixer type.

## RecurrentMixer Base Class

The `RecurrentMixer` class [nnterp/components/recurrent.py:257-446]() serves as the foundational component for all recurrent mixers in `nnterp`. It abstracts the common mechanisms for interacting with recurrent state-space models, regardless of their specific architecture (e.g., DeltaNet, Mamba-1, Mamba-2). This includes handling kernel selection, managing `attention_output`, defining availability predicates, and providing machinery for per-token state and kernel routing.

A key challenge with recurrent mixers is that they often use different kernel functions for processing a full prompt versus a single token during generation (decode steps). Furthermore, these kernels can be module-global functions that `transformers` may rebind to optimized, compiled implementations (e.g., `mamba_ssm`) which lack Python source code for introspection. `RecurrentMixer` addresses this by providing a standardized way to route these kernels to their pure-torch equivalents when detailed introspection is required.

### Kernel Routing with `route_kernels`

The `route_kernels` function [nnterp/components/recurrent.py:95-130]() is crucial for enabling introspection into recurrent mixers. When optimized kernels (like those from `mamba_ssm`) are installed, they often lack Python source code, making it impossible for `nnsight` to trace their internal operations. `route_kernels` allows users to force the model to use `transformers`' pure-torch implementations of these kernels.

```python
import nnterp
from nnterp import StandardizedTransformer, route_kernels

# Route Mamba-2 kernels to their pure-torch implementations
route_kernels(nnterp.families.mamba2, "torch")
model = StandardizedTransformer("AntonV/mamba2-130m-hf", device="cpu")
mix = model.layers[0].linear_attn

with model.trace("The Eiffel Tower is in the city of"):
    # Now internal values like decays and betas can be accessed
    decays = mix.decays.save()
    betas = mix.betas.save()
```

Sources: [site/docs/guide/architectures/mamba-2.md:10-11](), [site/docs/guide/architectures/mamba-2.md:16-19]()

Calling `route_kernels(family, "torch")` binds the prompt's and decode step's kernel names in the family's modeling module to their pure-torch counterparts. This is a process-wide change, similar to installing a kernel, and must be called *before* the first trace of a layer that uses these kernels. `route_kernels(family, "default")` restores the original bindings.

For Gated DeltaNet models, a convenience function `route_delta_rule` [nnterp/components/recurrent.py:133-144]() is provided, mapping `"recurrent"` to `"torch"` and `"chunked"` to `"default"`.

### Per-Token State Management

Recurrent mixers maintain a hidden state that evolves with each token. Accessing this state at every token position is essential for interpretability. However, many optimized kernels (especially "chunked" kernels) only materialize the state at chunk boundaries, not after every token.

The `RecurrentMixer` class, in conjunction with `route_kernels`, enables access to the per-token state. When a family's kernels are routed to their pure-torch, token-by-token implementations, the `states` EProperty becomes available, providing the state after every token in a prompt.

- `state_input`: The state at the beginning of the current call (e.g., the cached state for a decode step). [site/docs/guide/architectures/mamba-2.md:44]()
- `state_output`: The state after the last token of the current call. [site/docs/guide/architectures/mamba-2.md:45]()
- `states`: The state after *every* token in the sequence for the current call. This typically requires routing to a token-by-token kernel. [site/docs/guide/architectures/mamba-2.md:100]()

The `_token_op` method [nnterp/components/recurrent.py:360-370]() helps track the occurrence of the state operation and the sequence length for the current call, which is crucial for correctly indexing into the `states` tensor.

#### Diagram: Recurrent Mixer Kernel Routing and State Access

```mermaid
graph TD
    subgraph "User Code"
        A[StandardizedTransformer("model")] --> B{route_kernels(family, "torch")}
        B --> C[model.trace("prompt")]
        C --> D[mix.states.save()]
    end

    subgraph "nnterp/components/recurrent.py"
        B --> E[route_kernels(family, "torch")]
        E --> F{_mixer(family)}
        F --> G[Identify modeling module and RecurrentMixer subclass]
        G --> H[Bind kernel names to pure-torch functions]
        H --> I[Update module.__dict__]
    end

    subgraph "Transformers Modeling Module"
        J[Original Kernel Bindings]
        I -- Overwrites --> J
        K[Pure-torch Kernel (e.g., torch_recurrent_gated_delta_rule)]
        L[Optimized Kernel (e.g., mamba_ssm)]
        J -- Dispatches to --> K
        J -- Dispatches to --> L
    end

    subgraph "Trace Execution"
        C --> M[Mixer forward pass]
        M --> N{Kernel call (now pure-torch)}
        N --> O[Internal operations materialize per-token state]
        O --> P[nnsight captures state via EProperty]
        P --> D
    end

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#f9f,stroke:#333,stroke-width:2px
    style P fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [nnterp/components/recurrent.py:95-130](), [nnterp/components/recurrent.py:65-92](), [nnterp/components/recurrent.py:360-370]()

### `TokenEProperty` for Flattened Tensors

Some models, particularly MoE and recurrent mixers, may flatten token-level tensors (e.g., `[batch, seq, ...]`) into `[batch * seq, ...]`. The `TokenEProperty` [nnterp/components/tokens.py:59-88]() handles this by automatically reshaping these tensors to the `[batch, seq, ...]` format for the user and splicing assignments back into the flattened representation. This ensures a consistent interface for token-level values.

Sources: [nnterp/components/tokens.py:59-88]()

## Gated DeltaNet (`LinearAttention`)

The `LinearAttention` class [nnterp/components/linear_attention.py:23-96]() represents the Gated DeltaNet mixer, found in models like Qwen3-Next, Qwen3.5, OLMo-Hybrid, and Kimi-Linear. This mixer projects queries, keys, and values similar to attention but mixes them through a recurrent state.

The core update rule for a Gated DeltaNet involves:
1. Decaying the state by a learned gate (`exp(decays)`).
2. Writing a key/value pair into the state, scaled by a strength (`betas`).
3. Reading the state with a query.

Unlike Mamba, `decays` and `betas` are separate kernel arguments and can be written independently.

### Key Values for `LinearAttention`

| Value | Description | Shape |
|---|---|---|
| `attention_output` | What the mixer adds to the residual stream. | `[batch, seq, hidden_size]` |
| `attention_queries` | What the delta rule receives (before kernel's l2-norm and scaling). | `[batch, seq, heads, key_dim]` |
| `attention_keys` | What the delta rule receives (before kernel's l2-norm). | `[batch, seq, heads, key_dim]` |
| `attention_values` | The values the delta rule receives. | `[batch, seq, heads, value_dim]` |
| `decays` | The log of how much of the state each token keeps (non-positive). | `[batch, seq, heads]` (or `[batch, seq, heads, key_dim]` for Kimi-Linear) |
| `betas` | How strongly each token's pair is written into the state. | `[batch, seq, heads]` |
| `state_input` | The state the call starts from. | `[batch, heads, key_dim, value_dim]` |
| `state_output` | The state after the call's last token. | `[batch, heads, key_dim, value_dim]` |
| `attention_head_outputs` | Each head's read of the state, before gated norm and output projection. | `[batch, seq, heads, value_dim]` |

Sources: [site/docs/usage/delta-net.md:75-85]()

`attention_queries`, `attention_keys`, and `attention_values` are views that PyTorch may refuse to edit in-place under autograd. It is recommended to assign new tensors or edit in-place under `torch.no_grad()`. `attention_head_outputs`, `decays`, and `betas` generally support in-place edits.

#### Diagram: Gated DeltaNet (`LinearAttention`) Data Flow

```mermaid
graph TD
    subgraph "Gated DeltaNet Mixer (LinearAttention)"
        A[Input Token Embeddings] --> B[Linear Projections]
        B --> C[attention_queries]
        B --> D[attention_keys]
        B --> E[attention_values]

        F[Previous State (state_input)] --> G{Delta Rule Kernel}
        C --> G
        D --> G
        E --> G
        H[decays] --> G
        I[betas] --> G

        G --> J[attention_head_outputs]
        G --> K[Next State (state_output)]

        J --> L[Gated Norm & Output Projection]
        L --> M[attention_output]
    end

    subgraph "nnterp Components"
        C -- EProperty --> "mix.attention_queries"
        D -- EProperty --> "mix.attention_keys"
        E -- EProperty --> "mix.attention_values"
        H -- EProperty --> "mix.decays"
        I -- EProperty --> "mix.betas"
        F -- EProperty --> "mix.state_input"
        K -- EProperty --> "mix.state_output"
        J -- EProperty --> "mix.attention_head_outputs"
        M -- EProperty --> "mix.attention_output"
    end
```
Sources: [nnterp/components/linear_attention.py:23-96](), [site/docs/usage/delta-net.md:75-85]()

## Mamba-2 State-Space Mixers (`StateSpace`)

The `StateSpace` class [nnterp/components/state_space.py:23-100]() standardizes the Mamba-2 (SSD) mixer, found in models like Mamba-2, Nemotron-H, Bamba, and Falcon-H1. SSD is a form of linear attention with a scalar decay per head.

The update rule for Mamba-2 is:
`h = exp(dt * A) * h + dt * x B^T`
`y = h C + D * x`

Here, `C` is `attention_queries`, `B` is `attention_keys`, `x` is `attention_values`, `dt` is `betas`, `A * dt` is `decays`, and `y` is `attention_head_outputs`. A key distinction from DeltaNet is that `betas` and `decays` are two views of a single underlying `dt` argument in the kernel; writing to one rewrites both.

### Key Values for `StateSpace`

| Value | SSD Variable | Description | Shape |
|---|---|---|---|
| `attention_output` | | What the mixer adds to the residual stream. | `[batch, seq, hidden_size]` |
| `attention_queries` | `C` | What reads the state. | `[batch, seq, groups, state_dim]` |
| `attention_keys` | `B` | Where each token writes into the state. | `[batch, seq, groups, state_dim]` |
| `attention_values` | `x` | What each token writes. | `[batch, seq, heads, head_dim]` |
| `betas` | `dt` | `softplus(dt + dt_bias)`, the write strength. | `[batch, seq, heads]` |
| `decays` | `A * dt` | The log of how much of the state each token keeps (non-positive). | `[batch, seq, heads]` |
| `state_input` | `h` in | The state the call starts from. | `[batch, heads, state_dim, head_dim]` |
| `state_output` | `h` out | The state after the call's last token. | `[batch, heads, state_dim, head_dim]` |
| `attention_head_outputs` | `y` | Each head's read of the state plus the `D` skip. | `[batch, seq, heads, head_dim]` |
| `states` | `h` per token | The state after every token (requires `chunk_per_token`). | `[batch, seq, heads, state_dim, head_dim]` |

Sources: [site/docs/usage/state-space.md:94-104]()

`state` and `set_state_after` are unavailable for Mamba-2 mixers because the underlying kernel does not expose per-token write access to the state in the same way as DeltaNet or Mamba-1.

### `chunk_per_token` for Mamba-2 `states`

For Mamba-2, the `states` value (per-token state) is only materialized if the kernel is forced to run in a token-by-token manner. This is achieved by calling `nnterp.chunk_per_token(model)` [site/docs/guide/architectures/mamba-2.md:92](), which sets the `chunk_size` of every mixer to 1. This can be slower for long prompts.

Sources: [site/docs/guide/architectures/mamba-2.md:92]()

## Mamba-1 Selective Scan (`SelectiveScan`)

The `SelectiveScan` class [nnterp/components/selective_scan.py:23-117]() handles the Mamba-1 mixer, found in Mamba, Falcon-Mamba, and Jamba models. This mixer maintains a state per channel of its inner width.

The update rule for Mamba-1 is:
`h_t = exp(dt_t * A) * h_{t-1} + dt_t * B_t * x_t`
`y_t = C_t . h_t + D * x_t`

Here, `dt` is `betas`, `B` is `attention_keys`, `x` is `attention_values`, `C` is `attention_queries`, and `dt * A` is `decays`. Unlike DeltaNet, `betas` and `decays` are derived and read-only. The pure-torch Mamba-1 scan is inherently a token loop, so `states` and `state_after` are available once kernels are routed.

### Key Values for `SelectiveScan`

| Value | Description | Shape |
|---|---|---|
| `attention_output` | What the mixer adds to the residual stream. | `[batch, seq, hidden_size]` |
| `attention_queries` | `C`, what each token reads the state with. | `[batch, seq, groups, state_dim]` |
| `attention_keys` | `B`, what each token writes into the state along. | `[batch, seq, groups, state_dim]` |
| `attention_values` | `x`, the input each channel writes. | `[batch, seq, channels]` |
| `betas` | `softplus(dt + dt_bias)`, the step size (derived, read-only). | `[batch, seq, channels]` |
| `decays` | `dt * A`, the log decay per channel and state dimension (derived, read-only). | `[batch, seq, channels, state_dim]` |
| `state_input` | A decode step's cached state. | `[batch, channels, state_dim]` |
| `attention_head_outputs` | `y = C . h + D * x`, before the gate and output projection. | `[batch, seq, channels]` |
| `state_output` | The state after the call's last token. | `[batch, channels, state_dim]` |
| `states` | The state after every token. | `[batch, seq, channels, state_dim]` |

Sources: [site/docs/usage/selective-scan.md:111-117](), [site/docs/guide/architectures/mamba.md:36-45]()

Similar to DeltaNet, `attention_queries` and `attention_keys` are views that may require assignment or `torch.no_grad()` for in-place edits.

#### Diagram: Recurrent Mixer Class Hierarchy

```mermaid
classDiagram
    class Envoy {
        +input
        +output
        +source
        +skip()
    }
    class RecurrentMixer {
        <<abstract>>
        +CHUNK_KERNEL
        +RECURRENT_KERNEL
        +STATE_OP
        +SEQ_OP
        +BRANCH
        +attention_output
        +state_input
        +state_output
        +states
        +state_after(t)
        +set_state_after(t, value)
        +route_kernels(family, kernel)
    }
    class LinearAttention {
        +attention_queries
        +attention_keys
        +attention_values
        +decays
        +betas
        +attention_head_outputs
    }
    class SelectiveScan {
        +attention_queries
        +attention_keys
        +attention_values
        +betas
        +decays
        +attention_head_outputs
    }
    class StateSpace {
        +attention_queries
        +attention_keys
        +attention_values
        +betas
        +decays
        +attention_head_outputs
    }

    Envoy <|-- RecurrentMixer
    RecurrentMixer <|-- LinearAttention
    RecurrentMixer <|-- SelectiveScan
    RecurrentMixer <|-- StateSpace
```
Sources: [nnterp/components/recurrent.py:257-446](), [nnterp/components/linear_attention.py:23-96](), [nnterp/components/selective_scan.py:23-117](), [nnterp/components/state_space.py:23-100]()

## Hybrid Architectures

Many modern models combine different types of blocks. For example, Qwen3-Next, Qwen3.5, OLMo-Hybrid, and Kimi-Linear interleave Gated DeltaNet blocks with traditional attention blocks. Falcon-H1 mixes Mamba-2 and attention side-by-side in every block. Jamba mixes Mamba-1 blocks with attention and MoE blocks.

`nnterp` handles these hybrid architectures by allowing `StandardizedTransformer` to resolve the correct component type (`LinearAttention`, `StateSpace`, `SelectiveScan`, `Attention`, `Mlp`, `Moe`) for each layer based on the model's configuration (`config.layer_types`) or by inspecting the module tree. The `support()` method will accurately report the availability of values for each specific block type.

Sources: [site/docs/guide/architectures/delta-net.md:61-64](), [site/docs/guide/architectures/mamba-2.md:71-85](), [site/docs/guide/architectures/mamba.md:65-70]()

---

# Page: Vision Components

# Vision Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/vision-design.md](docs/developing/vision-design.md)
- [docs/reference/families.md](docs/reference/families.md)
- [docs/usage/residual-stream.md](docs/usage/residual-stream.md)
- [docs/usage/root-values.md](docs/usage/root-values.md)
- [docs/usage/vision.md](docs/usage/vision.md)
- [encyclopedia/entries/phi3.py](encyclopedia/entries/phi3.py)
- [encyclopedia/vision/__init__.py](encyclopedia/vision/__init__.py)
- [encyclopedia/vision/clip.py](encyclopedia/vision/clip.py)
- [encyclopedia/vision/siglip.py](encyclopedia/vision/siglip.py)
- [nnterp/components/__init__.py](nnterp/components/__init__.py)
- [nnterp/components/layer.py](nnterp/components/layer.py)
- [nnterp/components/standard.py](nnterp/components/standard.py)
- [nnterp/components/vision.py](nnterp/components/vision.py)
- [tests/families/suite.py](tests/families/suite.py)
- [tests/families/test_gemma.py](tests/families/test_gemma.py)
- [tests/families/test_phi3.py](tests/families/test_phi3.py)
- [tests/families/vision_suite.py](tests/families/vision_suite.py)

</details>



## Purpose and Scope

The vision components module, located at `nnterp/components/vision.py` [nnterp/components/vision.py:1-30](), standardizes the multimodal extension of image-text-to-text checkpoints (such as LLaVA, Gemma 3, Qwen-VL, Mistral 3, and Llama 4). A multimodal checkpoint comprises a standard text language model, a vision tower, a multimodal projector, and an insertion mechanism (`ImageScatter`) that injects projected visual features into the text token embeddings at designated image tokens [docs/developing/vision-design.md:13-17](). 

This page details how nnterp intercepts and structures the vision tower, instantiates standardized blocks (`VisionLayer`, `VisionAttention`, `VisionMlp`), handles variable resolutions, and manages the spatial bridge between image patch representations and the text sequence stream (`image_token_mask` and `image_features`) [docs/developing/vision-design.md:1-42]().

Sources: [nnterp/components/vision.py:1-30](), [docs/developing/vision-design.md:1-42]()

---

## Core Vision Envoys and Layouts

Unlike the text token stream, the vision tower operates over image patches, crops, or tiles. nnterp defines strict `jaxtyping` shapes to preserve dimensions across disparate vision transformer architectures (SigLIP, CLIP, Pixtral, and Qwen ViT) [nnterp/components/vision.py:46-55]() and [docs/developing/vision-design.md:72-84]():

| Layout Type | Shape Expression | Description |
| --- | --- | --- |
| `Patches` | `Float[Tensor, "images patches vision_hidden_size"]` | The tower's stream: one row per image/crop, by patch tokens (with CLIP/SigLIP CLS token first), dimensioned to `vision_hidden_size` [nnterp/components/vision.py:46-49]() |
| `ImageTokenMask` | `Bool[Tensor, "batch seq"]` | A boolean mask tracking which positions within the text model's batch sequences hold an image token [nnterp/components/vision.py:50-51]() |
| `ImageFeatures` | `Float[Tensor, "image_tokens hidden_size"]` | Flattened tensor containing the projected features that are scattered into the text model's embedding stream at image token locations [nnterp/components/vision.py:52-54]() |

Sources: [nnterp/components/vision.py:40-55](), [docs/developing/vision-design.md:72-84]()

---

## Natural Language Space to Code Entity Space: Vision Architecture Bridge

This diagram maps high-level multimodal conceptual entities to their concrete classes and resolution paths within the `nnterp` codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        VT["Vision Tower Model"]
        VB["Vision Transformer Block"]
        PR["Multimodal Projector"]
        SC["Image Feature Scatterer"]
    end

    subgraph "Code Entity Space"
        CP["nnterp.components.vision.Vision"]
        VL["nnterp.components.vision.VisionLayer"]
        PJ["model.projector"]
        IS["nnterp.components.vision.ImageScatter"]
    end

    VT --> CP
    VB --> VL
    PR --> PJ
    SC --> IS

    CP -.->|"aliases via RENAME"| R1["model.vision"]
    VL -.->|"aliases via ENVOYS"| R2["vision.layers[i]"]
    IS -.->|"hosts scatter target"| R3["scatter_host()"]
```
Sources: [nnterp/components/vision.py:1-30](), [docs/developing/vision-design.md:10-42]()

---

## Vision Block System and Inheritance

The vision tower's interior blocks inherit from standard text components while adapting their tensor spaces to `Patches` [nnterp/components/vision.py:11-23]():

- **`Vision`**: The tower's root envoy, accessed via `model.vision`. It exposes tower-specific configuration dimensions (e.g., `vision_hidden_size`, `num_layers`) separately from the language model's root attributes [docs/developing/vision-design.md:28-30]().
- **`VisionLayer`**: Subclass of `Layer`, managing pre-norm attention and MLP structures for vision transformers [nnterp/components/vision.py:41-43]().
- **`VisionAttention`**: Subclass of `Attention`. Attention probabilities form a `Pattern` whose query and key axes represent image patches rather than causal text sequences [nnterp/components/vision.py:16-19]().
- **`VisionMlp`**: Subclass of `Mlp`, processing patch embeddings through the tower's intermediate dimensions.

Packed or 2-D image tensors (such as those in the Qwen ViT, which output `[patches, vision_hidden_size] without a leading image dimension`) are automatically promoted via `as_patches()` to maintain uniform tensor ranks across diverse backends [nnterp/components/vision.py:137-140]().

Sources: [nnterp/components/vision.py:11-44](), [docs/developing/vision-design.md:72-100]()

---

## Data Flow: From Image Input to Text Stream Insertion

The following diagram tracks the processing pipeline of visual inputs through the tower, projector, and scatter insertion point.

```mermaid
graph LR
    subgraph "Image Input Pipeline"
        IMG["PIL Image / Pixel Values"] --> TOWER["model.vision (Vision)"]
        TOWER --> BLKS["vision.layers[i] (VisionLayer)"]
        BLKS --> TOUT["tower_output"]
    end

    subgraph "Projection & Alignment"
        TOUT --> PROJ["model.projector"]
        PROJ --> FEATS["vision.image_features"]
    end

    subgraph "Text Embedding Stream"
        PROMPTS["Text Tokens + Image Placeholders"] --> MASK["vision.image_token_mask"]
        FEATS --> SCATTER["ImageScatter / ROOT_SCATTER"]
        MASK --> SCATTER
        SCATTER --> EMB["layers[0].input"]
    end
```
Sources: [nnterp/components/vision.py:1-30](), [docs/developing/vision-design.md:64-70]()

---

## Image Integration: Mask, Features, and Scatter

Where visual features intersect with the language model is governed by dedicated helper functions and properties within `nnterp/components/vision.py`:

- **`image_token_id(config)`**: Scans configuration attributes (`image_token_id`, `image_token_index`) to locate the reserved token ID assigned to image placeholders [nnterp/components/vision.py:57-63]().
- **`vision.image_token_mask`**: Evaluates input identifiers against the image token ID to return a boolean mask of shape `[batch, seq]` [nnterp/components/vision.py:50-51]() and [nnterp/components/vision.py:75-80]().
- **`vision.image_features`**: Read at the exact point of injection within the module designated by `ImageScatter` or `ROOT_SCATTER` [nnterp/components/vision.py:83-118](). It satisfies the invariant:
  $$\text{layers}[0].\text{input}[\text{vision}.\text{image\_token\_mask}] == \text{vision}.\text{image\_features}$$ [nnterp/components/vision.py:24-29]()
- **`variable_resolution(vision)`**: Raises an `Unavailable` exception on towers that accept dynamic resolutions (e.g., Qwen-VL series with `image_grid_thw`), providing instructions to read dimensions from processor outputs instead [nnterp/components/vision.py:66-73]().

Sources: [nnterp/components/vision.py:57-140](), [docs/usage/vision.md:10-49]()

---

## Tower Variants and Mapping Catalog

Different model families employ distinct native names for their vision modules. The family registry maps these variations into standard `nnterp` paths via `RENAME` configurations:

| Vision Architecture | Tower Root Path (`model.vision`) | Patch Embedding (`vision.patch_embed`) | Layers Path (`vision.layers`) | Projector Path (`model.projector`) |
| --- | --- | --- | --- | --- |
| **SigLIP** (Gemma 3, PaliGemma, Idefics 3) | `model.vision_tower` (or `vision_model`) [docs/usage/vision.md:74]() | `embeddings.patch_embedding` [docs/usage/vision.md:74]() | `encoder.layers` [docs/usage/vision.md:74]() | `model.multi_modal_projector` (or `connector`) [docs/usage/vision.md:74]() |
| **CLIP** (Llava 1.5, BakLLaVA) | `model.vision_tower` [docs/usage/vision.md:75]() | `embeddings.patch_embedding` [docs/usage/vision.md:75]() | `encoder.layers` [docs/usage/vision.md:75]() | `model.multi_modal_projector` [docs/usage/vision.md:75]() |
| **Pixtral** (Mistral 3) | `model.vision_tower` [docs/usage/vision.md:76]() | `patch_conv` [docs/usage/vision.md:76]() | `transformer.layers` [docs/usage/vision.md:76]() | `model.multi_modal_projector` [docs/usage/vision.md:76]() |
| **Qwen ViT** (Qwen2/2.5/3-VL) | `model.visual` [docs/usage/vision.md:77]() | `patch_embed` [docs/usage/vision.md:77]() | `blocks` [docs/usage/vision.md:77]() | `visual.merger` (Internal) [docs/usage/vision.md:77]() |

Sources: [docs/usage/vision.md:64-78](), [tests/families/vision_suite.py:66-102]()

---

# Page: Helper Utilities

# Helper Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [nnterp/nnsight_utils.py](nnterp/nnsight_utils.py)
- [nnterp/prompt_utils.py](nnterp/prompt_utils.py)
- [tests/test_nnsight_utils.py](tests/test_nnsight_utils.py)
- [tests/test_prompt_utils.py](tests/test_prompt_utils.py)

</details>



This page details the helper utilities provided in `nnterp/nnsight_utils.py` and `nnterp/prompt_utils.py`. These modules offer functionalities for collecting activations, managing batching and NNsight sessions, computing next-token probabilities, and working with structured `Prompt` objects for targeted analysis.

## Activation Collection

The `nnterp/nnsight_utils.py` module provides functions for collecting activations from a `StandardizedTransformer` model. The core idea is to retrieve specific activations (e.g., layer outputs) at particular token positions across multiple prompts and layers.

The default activation to collect is the `layer_output` [nnterp/nnsight_utils.py:22-25]() of a given layer, which represents the residual stream leaving that block. This can be customized via the `get_activations` callable argument.

### `get_token_activations`

The `get_token_activations` function [nnterp/nnsight_utils.py:36-77]() is the primary utility for retrieving activations. It allows specifying:
- `model`: The `StandardizedTransformer` instance.
- `prompts`: A single prompt string or a list of strings. If `None`, it expects an open `tracer` to be provided.
- `layers`: A list of layer indices to collect activations from. Defaults to all layers.
- `get_activations`: A callable `(model, layer) -> torch.Tensor` that defines which activation to retrieve. The default is `layer_output` [nnterp/nnsight_utils.py:22-25]().
- `remote`: A boolean indicating whether to run on NDIF.
- `idx`: The token position within each prompt to extract the activation from. Defaults to `-1` (the last token). Negative indices require left padding, positive indices require right padding [nnterp/nnsight_utils.py:27-32]().
- `tracer`: An optional `nnsight.intervention.tracer.Tracer` instance. If provided, activations are read from this existing trace instead of opening a new one.

The function returns a `torch.Tensor` of shape `[num_layers, num_prompts, hidden_size]` on the CPU [nnterp/nnsight_utils.py:59-60]().

```mermaid
graph TD
    A[Start] --> B{`tracer` provided?};
    B -- Yes --> C{Iterate `layers`};
    B -- No --> D{`model.trace(prompts, remote=remote)`};
    D --> C;
    C --> E{`get_activations(model, layer)[:, idx].cpu().save()`};
    E --> F{Collect activations in `acts` list};
    F --> G{`torch.stack(acts)`};
    G --> H[Return `[num_layers, num_prompts, hidden_size]` tensor];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram 2.3.1: `get_token_activations` Flow**
Sources: [nnterp/nnsight_utils.py:36-77]()

### Batched Activation Collection

For efficiency, especially with remote NNsight runs, activations can be collected in batches.

#### `collect_last_token_activations_session`

This function [nnterp/nnsight_utils.py:81-103]() collects activations for multiple prompts within a single `model.session`. This is particularly useful for remote NNsight execution, as it minimizes the number of requests. It iterates through batches of prompts using a `DataLoader` [nnterp/nnsight_utils.py:97](), tracing each batch and collecting activations.

#### `collect_token_activations_batched`

The `collect_token_activations_batched` function [nnterp/nnsight_utils.py:106-130]() orchestrates batched activation collection.
- If `use_session` is `True` and `remote` is `True`, it delegates to `collect_last_token_activations_session` [nnterp/nnsight_utils.py:124]().
- Otherwise, it iterates through batches of prompts and calls `get_token_activations` for each batch [nnterp/nnsight_utils.py:127-128]().
It can optionally display a progress bar using `tqdm` [nnterp/nnsight_utils.py:128]().

```mermaid
graph TD
    A[Start `collect_token_activations_batched`] --> B{`use_session` AND `remote`?};
    B -- Yes --> C[`collect_last_token_activations_session`];
    B -- No --> D{Initialize `acts` list};
    D --> E{Iterate `prompts` in `batch_size` chunks};
    E --> F[`get_token_activations(model, batch_prompts, ...)`];
    F --> G{Append result to `acts`};
    G -- All batches processed --> H{`torch.cat(acts, dim=1)`};
    C --> I[Return `[num_layers, num_prompts, hidden_size]` tensor];
    H --> I;
```
**Diagram 2.3.2: Batched Activation Collection Flow**
Sources: [nnterp/nnsight_utils.py:106-130](), [nnterp/nnsight_utils.py:81-103]()

Sources: [nnterp/nnsight_utils.py:1-137](), [tests/test_nnsight_utils.py:1-58]()

## Next-Token Probabilities

The `nnterp/nnsight_utils.py` module also provides a utility for computing next-token probabilities.

### `compute_next_token_probs`

This function [nnterp/nnsight_utils.py:133-137]() calculates the next-token distribution for a given prompt or list of prompts. It uses `model.trace` to run the model and then retrieves `model.next_token_probs`.

- `model`: The `StandardizedTransformer` instance.
- `prompt`: A single prompt string or a list of strings.
- `remote`: A boolean indicating whether to run on NDIF.

It returns a `torch.Tensor` of shape `[num_prompts, vocab_size]` on the CPU [nnterp/nnsight_utils.py:136]().

Sources: [nnterp/nnsight_utils.py:133-137](), [tests/test_nnsight_utils.py:56-58]()

## Prompt Utilities

The `nnterp/prompt_utils.py` module focuses on structuring prompts with target tokens and analyzing their probabilities.

### `get_first_tokens`

This utility function [nnterp/prompt_utils.py:25-69]() converts words into their corresponding first token IDs. It handles cases where tokenizers might add prefix spaces, potentially using a "hacky" implementation involving a "pear" character to ensure distinct tokenization of "word" and " word" [nnterp/prompt_utils.py:46-52]().

- `words`: A string or list of strings to tokenize.
- `model_or_tokenizer`: A `StandardizedTransformer` instance or a `PreTrainedTokenizerBase`. If a `StandardizedTransformer` is provided, its `add_prefix_false_tokenizer` is used [nnterp/prompt_utils.py:40]().
- `use_hacky_implementation`: Forces the use of the hacky tokenization method.

It returns a list of unique token IDs [nnterp/prompt_utils.py:69]().

```mermaid
graph TD
    A[Start `get_first_tokens`] --> B{Is `model_or_tokenizer` a `StandardizedTransformer`?};
    B -- Yes --> C[Use `model.add_prefix_false_tokenizer`];
    B -- No --> D[Use `model_or_tokenizer` directly];
    C --> E{Iterate `words`};
    D --> E;
    E --> F{`use_hacky_implementation` or tokenizer adds prefix space?};
    F -- Yes --> G[Apply "pear trick" tokenization];
    F -- No --> H[Tokenize `word` and `" word"`];
    G --> I{Collect token IDs};
    H --> I;
    I -- All words processed --> J[Return deduplicated list of token IDs];
```
**Diagram 2.3.3: `get_first_tokens` Logic**
Sources: [nnterp/prompt_utils.py:25-69](), [tests/test_prompt_utils.py:21-34]()

### `Prompt` Class

The `Prompt` dataclass [nnterp/prompt_utils.py:72-85]() encapsulates a prompt string along with named sets of target token IDs.

- `prompt`: The text of the prompt.
- `target_tokens`: A dictionary mapping target names (strings) to lists of token IDs.
- `target_strings`: An optional dictionary storing the original strings from which `target_tokens` were derived.

#### `Prompt.from_strings`

This class method [nnterp/prompt_utils.py:87-98]() constructs a `Prompt` object from a prompt string and target strings.
- `target_strings`: Can be a single string, a list of strings (both named `"target"`), or a dictionary mapping target names to strings/lists of strings.
It uses `get_first_tokens` to convert target strings into token IDs [nnterp/prompt_utils.py:96]().

#### `has_no_collisions`

Checks if any token ID belongs to more than one target, optionally ignoring specified targets [nnterp/prompt_utils.py:99-104]().

#### `get_target_probs`

Calculates the probability mass for each target from a given `probs` tensor (e.g., `[batch, layers, vocab_size]`) [nnterp/prompt_utils.py:106-111](). It sums the probabilities of all tokens belonging to a target.

#### `run`

Executes the prompt with a provided `get_probs` callable (e.g., `compute_next_token_probs`) and returns the target probabilities [nnterp/prompt_utils.py:113-115]().

Sources: [nnterp/prompt_utils.py:72-115](), [tests/test_prompt_utils.py:37-53]()

### `next_token_probs_unsqueeze`

This helper function [nnterp/prompt_utils.py:118-121]() wraps `compute_next_token_probs` from `nnsight_utils.py`, adding a layer axis of size one to the output, resulting in a shape of `[batch, 1, vocab_size]`. This makes it compatible with functions expecting a layer dimension.

Sources: [nnterp/prompt_utils.py:118-121](), [tests/test_prompt_utils.py:56-61]()

### `run_prompts`

The `run_prompts` function [nnterp/prompt_utils.py:124-151]() processes a list of `Prompt` objects in batches.

- `model`: The `StandardizedTransformer` instance.
- `prompts`: A list of `Prompt` objects. All prompts must define the same set of target names [nnterp/prompt_utils.py:142-145]().
- `batch_size`: Number of prompts to process in each batch.
- `get_probs_func`: A callable `(model, batch_prompts, remote=..., **func_kwargs) -> torch.Tensor` that returns probabilities of shape `[batch, layers, vocab_size]`. Defaults to `next_token_probs_unsqueeze` [nnterp/prompt_utils.py:146]().
- `func_kwargs`: Additional keyword arguments passed to `get_probs_func`.
- `remote`: Whether to run on NDIF.
- `tqdm`: An optional progress-bar factory.

It returns a dictionary where keys are target names and values are `torch.Tensor` of shape `[num_prompts, layers]`, representing the probability mass for each target across all prompts and layers [nnterp/prompt_utils.py:133]().

```mermaid
graph TD
    A[Start `run_prompts`] --> B{Validate `prompts` have same targets};
    B -- Invalid --> C[Raise ValueError];
    B -- Valid --> D{Set `get_probs_func` (default `next_token_probs_unsqueeze`)};
    D --> E{Extract `prompt.prompt` into `texts`};
    E --> F{Initialize `all_target_probs` dictionary};
    F --> G{Iterate `texts` in `batch_size` chunks (with `tqdm` if provided)};
    G --> H{Call `get_probs_func(model, batch_texts, remote, func_kwargs)`};
    H --> I{For each `Prompt` in batch, call `prompt.get_target_probs(batch_probs)`};
    I --> J{Aggregate target probabilities across batches};
    J -- All batches processed --> K[Return `all_target_probs` dictionary];
```
**Diagram 2.3.4: `run_prompts` Execution Flow**
Sources: [nnterp/prompt_utils.py:124-151](), [tests/test_prompt_utils.py:64-75]()

Sources: [nnterp/prompt_utils.py:1-151](), [tests/test_prompt_utils.py:1-75]()

---

# Page: Model Families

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

# Page: Family Registry and Resolution

# Family Registry and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GAPS.md](GAPS.md)
- [docs/developing/architecture.md](docs/developing/architecture.md)
- [docs/developing/contributing.md](docs/developing/contributing.md)
- [docs/developing/transformers-compat.md](docs/developing/transformers-compat.md)
- [docs/extending/adding-a-family.md](docs/extending/adding-a-family.md)
- [docs/extending/custom-values.md](docs/extending/custom-values.md)
- [docs/extending/registering.md](docs/extending/registering.md)
- [docs/patterns/cross-family-sweep.md](docs/patterns/cross-family-sweep.md)
- [docs/usage/layouts.md](docs/usage/layouts.md)
- [nnterp/families/__init__.py](nnterp/families/__init__.py)
- [nnterp/families/default.py](nnterp/families/default.py)
- [nnterp/families/kimi_k2.py](nnterp/families/kimi_k2.py)
- [nnterp/families/kimi_k25.py](nnterp/families/kimi_k25.py)
- [nnterp/families/vllm/kimi_k25.py](nnterp/families/vllm/kimi_k25.py)
- [nnterp/standardized_vllm.py](nnterp/standardized_vllm.py)
- [tests/families/test_default.py](tests/families/test_default.py)
- [tests/families/test_kimi_k2.py](tests/families/test_kimi_k2.py)
- [tests/test_registry.py](tests/test_registry.py)

</details>



## Purpose and Scope
This page details the family registry and resolution system in `nnterp`, which bridges native transformer checkpoints to standard vocabulary interfaces. It covers family lookup, dynamic import semantics, configuration-based resolution (including text configs for multimodal models), best-effort fallback handling via `nnterp/families/default.py`, and custom family registration (`register()` and runtime overrides).

Sources: `nnterp/families/__init__.py`, `nnterp/families/default.py`, `nnterp/standardized.py`

## Registry Layout and Core Functions
The registry maps a model's `model_type` (from its transformers or engine config) to a standardization toolkit module. The core functions and registry state are implemented in `nnterp/families/__init__.py`:
- `REGISTRY`: A `dict[str, ModuleType]` storing runtime-registered family modules or overrides, taking precedence over shipped modules [nnterp/families/__init__.py:43-45]().
- `covers(model_type: str, engine: str | None = None) -> bool`: Checks whether a family covers a given model type either via `REGISTRY` or by finding a matching module spec under `nnterp.families` [nnterp/families/__init__.py:57-65]().
- `lookup(model_type: str, engine: str | None = None) -> ModuleType`: Retrieves the toolkit for a given model type, importing modules lazily on first use [nnterp/families/__init__.py:89-106]().
- `resolve(config: Any, engine: str | None = None) -> ModuleType`: Handles multimodal configurations where the top-level config has a `text_config` attribute, falling back to the text model type or resolving specialized wrappers [nnterp/families/__init__.py:68-80]().
- `register(family: ModuleType, *model_types: str, engine: str | None = None) -> ModuleType`: Dynamically registers a custom family module or object into `REGISTRY` [nnterp/families/__init__.py:133-140]().
- `UnsupportedFamily`: A subclass of `ValueError` raised when no family can be resolved and default fallback is unavailable or disallowed [nnterp/families/__init__.py:48-50]().

Sources: `nnterp/families/__init__.py`

## Family Resolution Data Flow
When initializing a `StandardizedTransformer` or `StandardizedVLLM`, the model reads the configuration and resolves its family toolkit before constructing the envoy tree.

Title: "Family Resolution Flow from Config to Toolkit"
```mermaid
graph TD
    A["AutoConfig.from_pretrained"] --> B["StandardizedTransformer.__init__"]
    B --> C["families.resolve(config, engine)"]
    C --> D{"Config has text_config?"}
    D -->|Yes| E{"Family covers wrapper type?"}
    D -->|No| F["families.lookup(config.model_type)"]
    E -->|Yes| G["families.lookup(wrapper_type)"]
    E -->|No| H["families.lookup(text_config.model_type)"]
    F --> I{"Found in REGISTRY or Package?"}
    G --> I
    H --> I
    I -->|Yes| J["Return Family Module"]
    I -->|No| K{"Engine is None (Transformers)?"}
    K -->|Yes| L["Fallback to default.py + User Warning"]
    K -->|No| M["Raise UnsupportedFamily"]
    L --> J
```
Sources: `nnterp/families/__init__.py`, `nnterp/standardized.py`, `nnterp/standardized_vllm.py`

## Multimodal and Text Config Routing
Multimodal checkpoints often wrap a language model inside a vision-language or multimodal architecture (e.g., Llava, Gemma 3, Kimi K2.5). `families.resolve()` checks if `config` has a `text_config` attribute [nnterp/families/__init__.py:77-80](). If a specialized wrapper family exists for the top-level `model_type` (such as `kimi_k25`), `covers()` returns true, and `lookup()` uses the wrapper's family instead of the inner text model type [nnterp/families/__init__.py:78-79](). Otherwise, it resolves using `text_config.model_type` [nnterp/families/__init__.py:80]().

Sources: `nnterp/families/__init__.py`, `nnterp/families/vllm/kimi_k25.py`

## Best-Effort Fallback and `UnsupportedFamily`
When a model type has no dedicated family module and `engine` is `None` (transformers backend), `families.lookup()` falls back to `nnterp.families.default` while issuing a `UserWarning` [nnterp/families/__init__.py:124-130](). 

`default.py` provides broad regex/container mappings (`CONTAINERS`, `EMBEDDINGS`, `BLOCKS`, `NORMS`) in its `RENAME` dictionary [nnterp/families/default.py:43-83]() to support arbitrary transformer architectures. However, contributions (like `attention_output` and `mlp_output`), mixture routing, recurrent state spaces, and logit lens (`project_on_vocab`) are disabled or raise `Unavailable` because their computation depends on specific internal operations [nnterp/families/default.py:85-99]().

On non-transformers engines (like `vllm`), `default` is not used; failing to find a family raises `UnsupportedFamily` [nnterp/families/__init__.py:101-102]().

Sources: `nnterp/families/__init__.py`, `nnterp/families/default.py`, `tests/test_registry.py`

## Registration and Runtime Overrides
External or custom families can be introduced without modifying the library source code via `nnterp.families.register()` [nnterp/families/__init__.py:133-140]() or by passing `family=` directly during model instantiation (`StandardizedTransformer(..., family=my_family)` or `StandardizedVLLM(..., family=my_family)`) [nnterp/standardized.py]().

Title: "Runtime Family Registration and Override Architecture"
```mermaid
graph TD
    A["Custom Family Module or SimpleNamespace"] --> B["families.register(family, *model_types)"]
    B --> C["REGISTRY[key] = family"]
    D["StandardizedTransformer(repo, family=custom)"] --> E["Skip Config Lookup"]
    E --> F["Use custom.RENAME and custom.ENVOYS"]
    C --> G["families.lookup(model_type) checks REGISTRY first"]
    G --> H["Return custom family"]
```
Sources: `nnterp/families/__init__.py`, `nnterp/standardized.py`, `tests/test_registry.py`

## Natural Language to Code Entity Mapping
The following diagram bridges conceptual system operations to their concrete implementations within the registry package.

Title: "Natural Language to Code Entity Mapping for Family Resolution"
```mermaid
graph TD
    NLP1[""Multimodal Checkpoint Request"" ] --> Code1[""families.resolve(config, engine)""]
    NLP2[""Lazy Module Loader"" ] --> Code2[""families.lookup(model_type, engine)""]
    NLP3[""Process-Wide Custom Family Registration"" ] --> Code3[""families.register(family, *model_types)""]
    NLP4[""Best-Effort Unknown Architecture Fallback"" ] --> Code4[""nnterp.families.default""]
    NLP5[""Missing Family Exception"" ] --> Code5[""nnterp.families.UnsupportedFamily""]
```
Sources: `nnterp/families/__init__.py`, `nnterp/families/default.py`

---

# Page: Family Implementations Catalog

# Family Implementations Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/patterns/expert-ablation.md](docs/patterns/expert-ablation.md)
- [nnterp/families/codegen.py](nnterp/families/codegen.py)
- [nnterp/families/cohere2.py](nnterp/families/cohere2.py)
- [nnterp/families/deepseek_v2.py](nnterp/families/deepseek_v2.py)
- [nnterp/families/deepseek_v3.py](nnterp/families/deepseek_v3.py)
- [nnterp/families/deepseek_v4.py](nnterp/families/deepseek_v4.py)
- [nnterp/families/exaone4.py](nnterp/families/exaone4.py)
- [nnterp/families/falcon.py](nnterp/families/falcon.py)
- [nnterp/families/gemma.py](nnterp/families/gemma.py)
- [nnterp/families/gemma3_text.py](nnterp/families/gemma3_text.py)
- [nnterp/families/gemma4_text.py](nnterp/families/gemma4_text.py)
- [nnterp/families/gemma4_unified_text.py](nnterp/families/gemma4_unified_text.py)
- [nnterp/families/gpt_neox.py](nnterp/families/gpt_neox.py)
- [nnterp/families/gptj.py](nnterp/families/gptj.py)
- [nnterp/families/hyperclovax.py](nnterp/families/hyperclovax.py)
- [nnterp/families/kimi_linear.py](nnterp/families/kimi_linear.py)
- [nnterp/families/llama.py](nnterp/families/llama.py)
- [nnterp/families/llama4_text.py](nnterp/families/llama4_text.py)
- [nnterp/families/ministral3.py](nnterp/families/ministral3.py)
- [nnterp/families/mistral.py](nnterp/families/mistral.py)
- [nnterp/families/mpt.py](nnterp/families/mpt.py)
- [nnterp/families/nemotron_h.py](nnterp/families/nemotron_h.py)
- [nnterp/families/opt.py](nnterp/families/opt.py)
- [nnterp/families/phi.py](nnterp/families/phi.py)
- [nnterp/families/qwen2.py](nnterp/families/qwen2.py)
- [nnterp/families/qwen2_5_vl_text.py](nnterp/families/qwen2_5_vl_text.py)
- [nnterp/families/qwen2_vl_text.py](nnterp/families/qwen2_vl_text.py)
- [nnterp/families/qwen3.py](nnterp/families/qwen3.py)
- [nnterp/families/qwen3_5_moe_text.py](nnterp/families/qwen3_5_moe_text.py)
- [nnterp/families/qwen3_5_text.py](nnterp/families/qwen3_5_text.py)
- [nnterp/families/qwen3_vl_moe_text.py](nnterp/families/qwen3_vl_moe_text.py)
- [nnterp/families/qwen3_vl_text.py](nnterp/families/qwen3_vl_text.py)
- [nnterp/families/xglm.py](nnterp/families/xglm.py)
- [tests/families/qwen_vision_suite.py](tests/families/qwen_vision_suite.py)
- [tests/families/test_deepseek_v4.py](tests/families/test_deepseek_v4.py)
- [tests/families/test_falcon.py](tests/families/test_falcon.py)
- [tests/families/test_gemma3_text.py](tests/families/test_gemma3_text.py)
- [tests/families/test_gemma4_text.py](tests/families/test_gemma4_text.py)
- [tests/families/test_gemma4_unified_text.py](tests/families/test_gemma4_unified_text.py)
- [tests/families/test_hyperclovax.py](tests/families/test_hyperclovax.py)
- [tests/families/test_llama4_text.py](tests/families/test_llama4_text.py)
- [tests/families/test_nemotron_h.py](tests/families/test_nemotron_h.py)
- [tests/families/test_opt.py](tests/families/test_opt.py)

</details>



## Purpose and Scope

This wiki page provides a technical catalog of shipped model family implementations within `nnterp`. The family registry maps native Hugging Face architectures and custom model trees onto the standardized vocabulary (`Layer`, `Attention`, `Mlp`, `Moe`, `Vision`, etc.). It covers major lineages including Llama/Mistral, Gemma (3 and 4), Qwen (and hybrid DeltaNet architectures), Nemotron-H, classic GPT-NeoX, and multimodal integration patterns.

Sources: [nnterp/families/llama.py:1-43](), [nnterp/families/gemma4_text.py:1-87](), [nnterp/families/nemotron_h.py:1-50]()

---

## 1. Standard Lineages: Llama, Mistral, and Gemma

The core standardization layer is derived from the Llama architecture (`nnterp/families/llama.py`). In standard Llama models, native modules (`input_layernorm`, `self_attn`, `post_attention_layernorm`, `mlp`) require minimal renaming, primarily lifting containers out of nested scopes like `model.model.layers` [nnterp/families/llama.py:1-9]().

For Gemma lineages, structural variations introduce "sandwich" norms and complex auxiliary pathways:
* **Gemma-3 (`gemma3_text.py`)**: Implements sandwich normalization where every sublayer is wrapped by pre- and post-norms: `x + post_attention_layernorm(attn(input_layernorm(x)))` [nnterp/families/gemma3_text.py:1-21](). Contributions point to sibling norms rather than direct sublayer outputs.
* **Gemma-4 (`gemma4_text.py`)**: Extends Gemma-3 with per-layer embeddings (PLE), mixture-of-experts blocks (`enable_moe_block`), KV-sharing mechanisms (`num_kv_shared_layers`), and a per-block scaling factor (`layer_scalar`) [nnterp/families/gemma4_text.py:1-66]().
* **Gemma-4 Unified (`gemma4_unified_text.py`)**: An encoder-free variant embedding image patches directly via an embedder without deep transformer vision towers [nnterp/families/gemma4_unified_text.py:1-30]().

Diagram: Lineage Mapping from Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        LlamaModel["Llama Architecture"]
        Gemma3Model["Gemma-3 Sandwich Model"]
        Gemma4Model["Gemma-4 MoE + PLE Model"]
    end

    subgraph "Code Entity Space"
        LlamaFamily["nnterp/families/llama.py: Layer, Attention, Mlp"]
        Gemma3Family["nnterp/families/gemma3_text.py: Layer, Attention, Mlp"]
        Gemma4Family["nnterp/families/gemma4_text.py: Layer, Attention, Moe"]
    end

    LlamaModel --> LlamaFamily
    Gemma3Model --> Gemma3Family
    Gemma4Model --> Gemma4Family
```

Sources: [nnterp/families/llama.py:1-43](), [nnterp/families/gemma3_text.py:1-21](), [nnterp/families/gemma4_text.py:1-66](), [nnterp/families/gemma4_unified_text.py:1-30]()

---

## 2. Advanced Hybrid and MoE Families

Recent architectures break from homogeneous transformer layers by alternating attention with state-space models (SSMs), linear attention, or interleaved mixture-of-experts (MoE).

### Qwen3.5 and Gated DeltaNet Hybrids
Qwen3.5 (`qwen3_5_text.py`, `qwen3_5_moe_text.py`) utilizes a hybrid block structure where three out of four blocks deploy a gated DeltaNet linear mixer (`linear_attn`), while the fourth uses standard causal attention (`self_attn`) [nnterp/families/qwen3_5_text.py:1-16](). The registry dynamically binds `LinearAttention` or `Attention` based on `config.layer_types`.

### Nemotron-H
Nemotron-H (`nemotron_h.py`) uses `config.layers_block_type` to instantiate one of four distinct mixers per block: `NemotronHMamba2Mixer`, `NemotronHAttention`, `NemotronHMoE`, or `NemotronHMLP` [nnterp/families/nemotron_h.py:1-34](). Because native names are shared across distinct mixer semantics, `MIXER_NAMES` maps classes to standardized roles (`linear_attn`, `self_attn`, `mlp`).

Diagram: Nemotron-H Mixer Resolution Pipeline

```mermaid
graph TD
    subgraph "Configuration Space"
        BlockType["config.layers_block_type[i]"]
    end

    subgraph "Code Entity Resolution"
        MixerClass["NemotronHMamba2Mixer / NemotronHAttention / NemotronHMoE"]
        RegistryMap["nnterp/families/nemotron_h.py: MIXER_NAMES lookup"]
        StandardComponent["Standardized Component: linear_attn / self_attn / mlp"]
    end

    BlockType --> MixerClass
    MixerClass --> RegistryMap
    RegistryMap --> StandardComponent
```

Sources: [nnterp/families/qwen3_5_text.py:1-16](), [nnterp/families/qwen3_5_moe_text.py:1-15](), [nnterp/families/nemotron_h.py:1-50]()

---

## 3. GPT-NeoX / Classic Era Architectures

Classic architectures like GPT-NeoX (`gpt_neox.py`) feature alternative naming conventions and parallel residual topologies [nnterp/families/gpt_neox.py:1-7]().
* **Module Mapping**: `gpt_neox.embed_in` maps to `embed_tokens`, `gpt_neox.layers` to `layers`, and `gpt_neox.final_layer_norm` to `norm`.
* **Parallel Residuals**: When `use_parallel_residual` is active, the residual stream does not serialize sublayer outputs sequentially (`x + attn(...) + mlp(...)`), altering the availability of `layer_mid` EProperties [nnterp/families/gpt_neox.py:26-42]().

Sources: [nnterp/families/gpt_neox.py:1-24]()

---

## 4. Multimodal Towers and Reuse Patterns

Multimodal architectures bind vision encoders (CLIP, SigLIP, Qwen-ViT, RADIO) to text backbones through projection and scatter components (`ImageScatter`, `InputsMerger`) [nnterp/families/llama.py:15-28](), [nnterp/families/gemma4_text.py:67-86](), [nnterp/families/nemotron_h.py:35-50]().

* **CLIP and SigLIP Integration**: Wrapped via `Vision`, `VisionLayer`, and `VisionAttention` components. SigLIP variants require overriding `norm` properties because `post_layernorm` processes individual image patches rather than solely pooled representations [nnterp/families/llama.py:90-97]().
* **Window-Order and Packed Towers**: Qwen-VL and Qwen2.5-VL families (`qwen2_5_vl_text.py`, `qwen3_5_text.py`) handle window-permuted patch streams, aligning internal transformer representations with standard spatial masks during scatter operations [nnterp/families/qwen2_5_vl_text.py:1-15]().

Sources: [nnterp/families/llama.py:1-43](), [nnterp/families/gemma4_text.py:67-86](), [nnterp/families/qwen2_5_vl_text.py:1-15](), [nnterp/families/nemotron_h.py:35-50]()

---

# Page: Adding and Extending a Family

# Adding and Extending a Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GAPS.md](GAPS.md)
- [docs/developing/architecture.md](docs/developing/architecture.md)
- [docs/developing/contributing.md](docs/developing/contributing.md)
- [docs/extending/adding-a-family.md](docs/extending/adding-a-family.md)
- [docs/extending/custom-values.md](docs/extending/custom-values.md)
- [docs/extending/index.md](docs/extending/index.md)
- [docs/extending/registering.md](docs/extending/registering.md)
- [docs/patterns/cross-family-sweep.md](docs/patterns/cross-family-sweep.md)
- [docs/usage/layouts.md](docs/usage/layouts.md)
- [site/docs/developing/adding-a-family.md](site/docs/developing/adding-a-family.md)
- [site/docs/developing/custom-values.md](site/docs/developing/custom-values.md)
- [site/docs/developing/finding-source-ops.md](site/docs/developing/finding-source-ops.md)
- [site/docs/developing/overriding-values.md](site/docs/developing/overriding-values.md)
- [site/docs/developing/registering.md](site/docs/developing/registering.md)
- [tests/test_registry.py](tests/test_registry.py)

</details>



## Purpose and Scope

This page covers the implementation details, extension mechanisms, and structural contracts required to write a new family module for `nnterp`, override standard values, inspect native execution paths via source operations, handle transformers-compatibility edge cases, and register custom architectures either process-wide or for a single load.

---

## 1. Anatomy of a Family Module

A model family in `nnterp` is defined by a single module under `nnterp/families/<model_type>.py` [docs/developing/architecture.md:14-15](), named exactly after the checkpoint's `config.model_type` [docs/extending/adding-a-family.md:13-16](). When a user loads a checkpoint, `nnterp.families.lookup` lazy-loads this module [tests/test_registry.py:17-20]().

A family module defines three primary structures:
1. `RENAME`: A dictionary mapping native module paths or component names to `nnterp` standard vocabulary [docs/extending/adding-a-family.md:150-154]().
2. Component Subclasses: Subclasses of base components (`Layer`, `Attention`, `Mlp`, or `LinearAttention`) that adapt block-level forward behavior [docs/extending/adding-a-family.md:140-143]().
3. `ENVOYS`: A mapping from native transformers module classes (e.g., `LlamaDecoderLayer`) to the family's component subclasses for `nnsight` envoy wrapping [docs/extending/adding-a-family.md:81-83]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Model Checkpoint Type"] --> B["Family Module Lookup"]
        B --> C["Native Module Tree Rename"]
        C --> D["Envoy Component Wrapping"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E["config.model_type"] --> F["families.lookup(model_type)"]
        F --> G["StandardizedTransformer.__init__"]
        G --> H["TransformersModel(rename=family.RENAME, envoys=family.ENVOYS)"]
        H --> I["_resolve_envoy_class(module, path)"]
    end

    A -.-> E
    B -.-> F
    C -.-> H
    D -.-> I

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Bridging model architecture name resolution to `families.lookup` and `StandardizedTransformer` initialization.*

Sources: `docs/extending/adding-a-family.md`, `nnterp/families/llama.py`, `tests/test_registry.py`

---

## 2. Overriding Values and Navigating Source Operations

When an underlying transformer architecture computes values differently than the standard Llama-based reference implementation (e.g., Gemma-2's norm sandwich [docs/extending/overriding-values.md:7-8] or BLOOM's in-place residual addition [docs/extending/overriding-values.md:87-88]), the family's component subclass redefines the target value using an `EProperty` descriptor [docs/extending/overriding-values.md:3-4] or `DerivedEProperty` [docs/extending/custom-values.md:133-134].

### Path Syntax for `EProperty`
* `"output"`: The host module's standard `.output` location [docs/extending/overriding-values.md:75]().
* `"<child>.output"`: A child module's output, with aliases resolved [docs/extending/overriding-values.md:77]().
* `"../<native>.output"`: Steps up to the parent module using native naming [docs/extending/overriding-values.md:78]().
* `"source.<op>.output"` / `"source.<op>.input"`: Drills into an intermediate operation inside the module's forward method [docs/extending/overriding-values.md:80]().
* `"source.<call>.source.<op>.output"`: Drills recursively inside a callee function called during the forward pass [docs/extending/overriding-values.md:82]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Attribute Access Request"] --> B["Descriptor Resolution"]
        B --> C["Path Navigation from Host"]
        C --> D["Intermediate Operation Extraction"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E["EProperty.__get__"] --> F["_check(unavailable)"]
        F --> G["_resolve(path)"]
        G --> H["Mediator.value(location)"]
        H --> I["_pick(select)"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> I

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Execution flow of `EProperty` evaluation through `Mediator` and path resolution.*

Sources: `docs/extending/overriding-values.md`, `docs/extending/custom-values.md`, `docs/extending/finding-source-ops.md`

---

## 3. Finding Source Operations

To locate precise tensor positions within non-standard attention or MLP mechanisms, developers inspect intermediate operations via `nnsight` source instrumentation [docs/extending/finding-source-ops.md:1-4]():

```python
print(envoy.source)
```[docs/extending/finding-source-ops.md:3]()

Inside an active trace block, recursive source drilling allows access to local functions called by the forward pass (e.g., `eager_attention_forward`) [docs/extending/finding-source-ops.md:44-47](). Operations and bindings are assigned sequential counters matching their source code appearance order [docs/extending/finding-source-ops.md:42](). Every source-located `EProperty` must provide an `unavailable=` predicate (e.g., `needs_eager`, `interface_reason`) so that `support()` can report availability accurately before execution [docs/developing/contributing.md:117-120]().

Sources: `docs/extending/finding-source-ops.md`, `docs/developing/contributing.md`

---

## 4. Customizing Root Sizes and Vocab Projections

Configurations that store dimensions under non-standard keys (such as GPT-2 using `n_inner` instead of `intermediate_size` [docs/extending/adding-a-family.md:91-92]) require explicit handler functions defined directly inside the family module [docs/extending/adding-a-family.md:144-147]().

| Root Hook Function | Target Parameter | Purpose |
| --- | --- | --- |
| `def intermediate_size(model)` | `model.intermediate_size` | Resolves custom FFN intermediate dimensions |
| `def project_on_vocab(model, hidden)` | `model.project_on_vocab(hidden)` | Handles custom logit scaling, soft-capping, or unembedding transformations |

Sources: `docs/extending/adding-a-family.md`, `docs/extending/overriding-values.md`

---

## 5. Registration and Load-Time Seams

Families can be integrated into the library via two primary mechanisms:
1. **Process-Wide Registration**: `nnterp.families.register(family, *model_types)` binds a custom namespace or module into `families.REGISTRY` for subsequent loads [docs/extending/registering.md:13-18]().
2. **Single-Load Override**: Passing `family=` directly to `StandardizedTransformer(..., family=custom_family)` bypasses the registry lookup entirely for that instance [docs/extending/registering.md:106-110]().

When constructing a custom family dictionary or `SimpleNamespace`, providing `RENAME` and `ENVOYS` is sufficient for `support()` tree walks, whereas root sizes and projection helpers require corresponding callables [docs/extending/registering.md:72-88]().

Sources: `docs/extending/registering.md`, `tests/test_registry.py`

---

## 6. Transformers-Compatibility Concerns

When writing or extending families, several transformers-compatibility details must be managed:
* **Import Isolation**: Family modules must import their respective transformers modeling classes *only* inside the family module itself (at module scope) rather than core components, preventing premature loading during `import nnterp` [docs/developing/contributing.md:100-102]().
* **Tuple Returns**: Blocks that return multi-element tuples instead of bare tensors (e.g., Falcon, BLOOM, GPT-J) must set `returns_tuple = True` on their `Layer` subclass so that `skip_layers` and `layer_output` correctly extract the hidden states [site/docs/developing/adding-a-family.md:41]().
* **Attention Implementations**: Features relying on eager attention interior variables (such as query/key/value states or attention probabilities) require `attn_implementation="eager"`. If checkpoints run under `sdpa` or `flash_attention_2`, these values must declare their unavailability via standard predicates [docs/extending/custom-values.md:49-50]().

Sources: `docs/developing/contributing.md`, `site/docs/developing/adding-a-family.md`, `docs/extending/custom-values.md`

---

# Page: vLLM Support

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

# Page: StandardizedVLLM Interface

# StandardizedVLLM Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/transformers-compat.md](docs/developing/transformers-compat.md)
- [nnterp/families/__init__.py](nnterp/families/__init__.py)
- [nnterp/families/kimi_k2.py](nnterp/families/kimi_k2.py)
- [nnterp/families/kimi_k25.py](nnterp/families/kimi_k25.py)
- [nnterp/families/vllm/kimi_k25.py](nnterp/families/vllm/kimi_k25.py)
- [nnterp/standardized_vllm.py](nnterp/standardized_vllm.py)
- [site/docs/vllm/families.md](site/docs/vllm/families.md)
- [site/docs/vllm/index.md](site/docs/vllm/index.md)
- [site/docs/vllm/unavailable.md](site/docs/vllm/unavailable.md)
- [tests/families/test_kimi_k2.py](tests/families/test_kimi_k2.py)

</details>



## Purpose and Scope

`StandardizedVLLM` serves as the engine-specific counterpart to `StandardizedTransformer`, adapting nnsight's `VLLM` engine to the standard nnterp vocabulary (`model.layers[i].self_attn`, `.mlp`, `model.norm`, `model.lm_head`) [nnterp/standardized_vllm.py:1-25](). It provides identical value layouts, method interfaces, and envoy resolution rules over vLLM's continuous batching execution runtime [nnterp/standardized_vllm.py:17-30](). This page details engine-specific values, prefill versus decode tensor shapes, unavailable values, and vocabulary projection methods on the vLLM engine.

Sources: [nnterp/standardized_vllm.py:1-47]()

---

## Initialization and Family Resolution

When a `StandardizedVLLM` instance is constructed, it reads the HuggingFace checkpoint configuration, resolves the appropriate model family from the `nnterp.families.vllm` registry using `families.resolve()`, and merges engine-specific parallel envoys with the family definitions [nnterp/standardized_vllm.py:70-91]().

```mermaid
graph TD
    A["UserInstantiation"] --> B["StandardizedVLLM.__init__"]
    B --> C["FamiliesResolveFn"]
    C --> D["nnterp.families.resolve"]
    D --> E["VLLMModelTree"]
    B --> F["nnsight.modeling.vllm.envoys.parallel_envoys"]
    B --> G["FamilyRENAMEAndENVOYS"]
    F --> H["StandardizedVLLMSuperInit"]
    G --> H
    E --> H
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `StandardizedVLLM` resolution and construction.*

Sources: [nnterp/standardized_vllm.py:70-91](), [nnterp/families/__init__.py:68-81]()

---

## Prefill vs. Decode Shapes and Data Flow

Because vLLM processes requests in a continuous batching loop, the shape of activation tensors changes between the initial prefill phase and subsequent single-token decode steps [nnterp/standardized_vllm.py:33-35](). 

| Execution Phase | Tensor Scope | Typical Shape (`[Batch, Tokens, Hidden]`) | Description |
| :--- | :--- | :--- | :--- |
| **Prefill Step** (`tracer.iter` index 0) | `layer_output`, `token_embeddings` | `[1, prompt_tokens, hidden_size]` | Processes the entire prompt sequence simultaneously in a single forward pass. |
| **Decode Step** (`tracer.iter` index >0) | `layer_output`, `logits` | `[1, 1, hidden_size]` / `[1, 1, vocab_size]` | Processes exactly one new generated token per step, leveraging vLLM's KV cache. |

```mermaid
graph TD
    A["GenerationRequestPrompt"] --> B["StandardizedVLLMTraceIter"]
    B --> C["PrefillSequenceStep"]
    C --> D["LayerOutputShapePrefill"]
    B --> E["DecodeStepToken"]
    E --> F["LayerOutputShapeDecode"]
    D --> G["PrivateMemoryCopies"]
    F --> G
```
*Figure 2: Natural Language Space to Code Entity Space mapping for prefill and decode step execution under `tracer.iter`.*

Sources: [nnterp/standardized_vllm.py:33-35](), [site/docs/vllm/index.md:34-66]()

---

## Engine-Specific Values and Properties

`StandardizedVLLM` overrides several whole-model properties to conform to vLLM's internal output conventions [nnterp/standardized_vllm.py:98-146](). Unlike transformers, vLLM computes logits exclusively for the final active position via its combined logits processor [site/docs/vllm/unavailable.md:50-52]().

```python
@EProperty("logits", description="This step's logits, [1, 1, vocab_size]")
def logits(self, value: torch.Tensor) -> Logits:
    return value.unsqueeze(1)

@logits.postprocess
def logits(self, value: torch.Tensor) -> torch.Tensor:
    return value.squeeze(1)
```

Values are handled as private memory copies. Saved tensors retain their exact captured state without requiring manual `.clone()` calls, and in-place mutations or re-assignments correctly propagate back into the live engine execution buffers [site/docs/vllm/index.md:77-80]().

Sources: [nnterp/standardized_vllm.py:100-145](), [site/docs/vllm/index.md:77-90]()

---

## Unavailable Values and Architectural Limits

Due to kernel fusions and architectural optimizations in vLLM, certain internal states cannot be directly intercepted and will raise `Unavailable` (surfacing as a `RuntimeError` from the worker process) [site/docs/vllm/unavailable.md:1-22]().

```python
try:
    with model.trace("The Eiffel Tower is in", temperature=0.0, max_tokens=1):
        activation = mlp.mlp_activation.save()
except RuntimeError as error:
    print(str(error).splitlines()[0][:80])
```

Common unavailable values include:
* **`lm_head_output`**: vLLM bypasses standalone execution of `lm_head`, performing projection, softcapping, and scaling inside its fused logits processor kernel [nnterp/standardized_vllm.py:142-145](), [site/docs/vllm/unavailable.md:50-53]().
* **`attention_mask`**: vLLM processes requests as unpadded contiguous sequences without explicit attention mask tensors [site/docs/vllm/unavailable.md:15-16]().
* **Gated MLP Activations (`mlp_activation`)**: Fused activation kernels (such as `SiluAndMul`) compute `act(gate) * up` directly without instantiating isolated gate activations [site/docs/vllm/unavailable.md:23-26]().
* **Decode Attention Patterns**: Attention scores and probabilities on decode steps are recomputed or omitted because historical keys reside exclusively within vLLM's opaque paged KV cache kernel [site/docs/vllm/unavailable.md:63-80]().

Sources: [nnterp/standardized_vllm.py:142-145](), [site/docs/vllm/unavailable.md:1-121]()

---

## Vocabulary Projection (`project_on_vocab`)

Because `lm_head` is not executed as an explicit module during the forward pass, vocabulary projection must be explicitly invoked via the engine interface [site/docs/vllm/unavailable.md:50-53](). The `project_on_vocab` method executes the engine's projection head on hidden states within an active trace context [nnterp/standardized_vllm.py:45-46]().

```python
with model.trace("The Eiffel Tower is in", temperature=0.0, max_tokens=1):
    lens = model.project_on_vocab(model.layers[-1].layer_output[:, -1:]).save()
    logits = model.logits.save()
```

Sources: [nnterp/standardized_vllm.py:45-46](), [site/docs/vllm/unavailable.md:50-60]()

---

# Page: vLLM Families and Components

# vLLM Families and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnterp/components/vllm/attention.py](nnterp/components/vllm/attention.py)
- [nnterp/components/vllm/layer.py](nnterp/components/vllm/layer.py)
- [nnterp/components/vllm/mlp.py](nnterp/components/vllm/mlp.py)
- [nnterp/families/vllm/apertus.py](nnterp/families/vllm/apertus.py)
- [nnterp/families/vllm/arcee.py](nnterp/families/vllm/arcee.py)
- [nnterp/families/vllm/ernie4_5.py](nnterp/families/vllm/ernie4_5.py)
- [nnterp/families/vllm/glm.py](nnterp/families/vllm/glm.py)
- [nnterp/families/vllm/gpt_bigcode.py](nnterp/families/vllm/gpt_bigcode.py)
- [nnterp/families/vllm/gpt_oss.py](nnterp/families/vllm/gpt_oss.py)
- [nnterp/families/vllm/granite.py](nnterp/families/vllm/granite.py)
- [nnterp/families/vllm/granitemoe.py](nnterp/families/vllm/granitemoe.py)
- [nnterp/families/vllm/hunyuan_v1_dense.py](nnterp/families/vllm/hunyuan_v1_dense.py)
- [nnterp/families/vllm/hyperclovax.py](nnterp/families/vllm/hyperclovax.py)
- [nnterp/families/vllm/ministral3.py](nnterp/families/vllm/ministral3.py)
- [nnterp/families/vllm/nemotron.py](nnterp/families/vllm/nemotron.py)
- [nnterp/families/vllm/olmo.py](nnterp/families/vllm/olmo.py)
- [nnterp/families/vllm/olmo2.py](nnterp/families/vllm/olmo2.py)
- [nnterp/families/vllm/seed_oss.py](nnterp/families/vllm/seed_oss.py)
- [nnterp/families/vllm/smollm3.py](nnterp/families/vllm/smollm3.py)
- [nnterp/families/vllm/stablelm.py](nnterp/families/vllm/stablelm.py)
- [nnterp/families/vllm/starcoder2.py](nnterp/families/vllm/starcoder2.py)
- [tests/vllm_families/test_vllm_deepseek_v2.py](tests/vllm_families/test_vllm_deepseek_v2.py)
- [tests/vllm_families/test_vllm_ernie4_5.py](tests/vllm_families/test_vllm_ernie4_5.py)
- [tests/vllm_families/test_vllm_glm4_moe_lite.py](tests/vllm_families/test_vllm_glm4_moe_lite.py)
- [tests/vllm_families/test_vllm_gpt_bigcode.py](tests/vllm_families/test_vllm_gpt_bigcode.py)
- [tests/vllm_families/test_vllm_granite.py](tests/vllm_families/test_vllm_granite.py)
- [tests/vllm_families/test_vllm_hunyuan_v1_dense.py](tests/vllm_families/test_vllm_hunyuan_v1_dense.py)
- [tests/vllm_families/test_vllm_olmo.py](tests/vllm_families/test_vllm_olmo.py)
- [tests/vllm_families/test_vllm_olmo2.py](tests/vllm_families/test_vllm_olmo2.py)
- [tests/vllm_families/test_vllm_smollm3.py](tests/vllm_families/test_vllm_smollm3.py)
- [tests/vllm_families/test_vllm_starcoder2.py](tests/vllm_families/test_vllm_starcoder2.py)

</details>



## Purpose and Scope

The `nnterp/families/vllm/*` and `nnterp/components/vllm/*` modules provide specialized adapters, envoy subclasses, and component definitions designed to map vLLM's highly optimized, often fused model execution graphs onto the standard `nnterp` vocabulary and transformer envoy interface. Because vLLM uses custom execution runtimes, distinct model weight paths, and non-standard block signatures (such as returning tuples of hidden states, residuals, or key-value states, or running through vLLM's `TransformersForCausalLM` backend), direct standard transformers parsing fails [nnterp/families/vllm/olmo2.py:1-11](). This layer bridges the execution gap, enabling precise activation extraction, intervention, and state tracking under vLLM engines.

Sources: [nnterp/families/vllm/olmo2.py:1-11]()

---

## vLLM Component Infrastructure and Backends

vLLM architectures generally fall into two categories: native vLLM model implementations (optimized execution kernels under `vllm.model_executor.models`) and transformers-backed models running via `TransformersForCausalLM` adapters [nnterp/families/vllm/olmo2.py:1-5](). The vLLM component subsystem defines specialized envoy base classes and decorators (`Flat`, `FusedLayer`, and backend attention/mlp handlers) to handle these topologies.

- **`transformers_backend`**: Used when vLLM executes models via transformers model definitions (e.g., OLMo 2, StarCoder2, GPT-BigCode, OLMo 1, SmolLM3), mounting the engine's attention layer inside the transformer block structure [nnterp/families/vllm/olmo2.py:1-11](), [nnterp/families/vllm/starcoder2.py:1-10](), [nnterp/families/vllm/gpt_bigcode.py:1-13](), [nnterp/families/vllm/olmo.py:1-10](), [nnterp/families/vllm/smollm3.py:1-11]().
- **`Flat` & `FusedLayer`**: Utilities to deal with tensor slicing, unpacked tuples, and custom forward signatures where blocks receive or return tuples containing hidden states, residuals, and auxiliary states [nnterp/families/vllm/hunyuan_v1_dense.py:32-55](), [nnterp/families/vllm/gpt_oss.py:40-45]().

```mermaid
graph TD
    subgraph "Code Entity Space: vLLM Component Types"
        A[transformers_backend.Attention] -->|Wraps| B[EngineAttention]
        C[transformers_backend.Layer] -->|Maps| D[DecoderLayer]
        E[FusedLayer] -->|Handles Tuples| F[HunyuanDecoderLayer]
        G[Flat] -->|Computed Copy| H[GraniteDecoderLayer]
    end
```
Sources: [nnterp/families/vllm/olmo2.py:1-17](), [nnterp/families/vllm/hunyuan_v1_dense.py:32-55](), [nnterp/families/vllm/granite.py:37-63]()

---

## Catalog of vLLM Families

### Transformers-Backend Lineages

Several model architectures run on vLLM via the transformers backend, sharing the standard `[1, tokens, hidden_size]` stream layout while adapting normalization layers, sublayer outputs, and renaming mappings (`RENAME`) [nnterp/families/vllm/olmo2.py:1-23](), [nnterp/families/vllm/starcoder2.py:1-27](), [nnterp/families/vllm/gpt_bigcode.py:1-31](), [nnterp/families/vllm/olmo.py:1-20](), [nnterp/families/vllm/smollm3.py:1-21]().

- **OLMo 2 (`olmo2.py`)**: Uses post-norm blocks (`x + post_attention_layernorm(attn(x))`). Activations for `attention_norm_output` and `mlp_norm_output` are marked unavailable, while `layer_mid` tracks the stream after the attention add via `Flat` [nnterp/families/vllm/olmo2.py:7-36]().
- **StarCoder2 (`starcoder2.py`)**: Pre-norm block architecture with LayerNorms and an ungated MLP (`c_fc`/`c_proj`), renaming inner layers to match standard downstream names (`down_proj`, `act_fn`) [nnterp/families/vllm/starcoder2.py:1-27]().
- **GPT-BigCode (`gpt_bigcode.py`)**: Implements GPT-2 style module trees under `model` (`model.wte`, `model.h`, `model.ln_f`), handling multi-query attention configurations where keys and values are shared across query heads [nnterp/families/vllm/gpt_bigcode.py:1-31]().
- **OLMo 1 & SmolLM3 (`olmo.py`, `smollm3.py`)**: Uses non-parametric layer norms (OLMo 1) or rotary-skipping layers (`no_rope_layers` in SmolLM3) mapped cleanly to transformers backend envoys [nnterp/families/vllm/olmo.py:1-36](), [nnterp/families/vllm/smollm3.py:1-37]().

Sources: [nnterp/families/vllm/olmo2.py:1-36](), [nnterp/families/vllm/starcoder2.py:1-27](), [nnterp/families/vllm/gpt_bigcode.py:1-31](), [nnterp/families/vllm/olmo.py:1-36](), [nnterp/families/vllm/smollm3.py:1-37]()

### Native vLLM Families with Custom Topologies

Native vLLM models feature custom block signatures, scaling factors, or kernel-level routing.

- **Granite (`granite.py`)**: Multiplies sublayer outputs by a block-level scalar factor (`residual_multiplier`) and scales embeddings via `embedding_multiplier`. Computed copies use `Flat` with `factor=residual_multiplier` to handle read/write scaling [nnterp/families/vllm/granite.py:1-63]().
- **HyperCLOVA X (`hyperclovax.py`)**: Implements a sandwich block structure receiving `forward(positions, hidden_states, residual)`, ignoring handed residuals and applying conditional post-norm routing (`use_post_norm`) [nnterp/families/vllm/hyperclovax.py:1-53]().
- **Hunyuan Dense V1 (`hunyuan_v1_dense.py`)**: Uses fused blocks with a signature returning `(hidden_states, residual, kv_states)` for cross-layer attention sharing (`use_cla`), implementing custom `skip_with` and `_with_output` handlers [nnterp/families/vllm/hunyuan_v1_dense.py:1-55]().
- **GPT-OSS (`gpt_oss.py`)**: Manages MoE blocks (`MLPBlock`) and an attention mechanism featuring learned per-head **sinks** injected directly into the softmax computation, derived via `DerivedEProperty` [nnterp/families/vllm/gpt_oss.py:1-57]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Granite Residual Scaling"] -->|Mapped To| CE1["nnterp.families.vllm.granite.Flat(factor=residual_multiplier)"]
        NL2["HyperCLOVA X Sandwich Block"] -->|Mapped To| CE2["nnterp.families.vllm.hyperclovax.Layer"]
        NL3["Hunyuan Key-Value Sharing State"] -->|Mapped To| CE3["nnterp.families.vllm.hunyuan_v1_dense.Layer"]
        NL4["GPT-OSS Attention Sinks"] -->|Mapped To| CE4["nnterp.families.vllm.gpt_oss.Attention.probabilities"]
    end
```
Sources: [nnterp/families/vllm/granite.py:1-63](), [nnterp/families/vllm/hyperclovax.py:1-53](), [nnterp/families/vllm/hunyuan_v1_dense.py:1-55](), [nnterp/families/vllm/gpt_oss.py:1-57]()

---

## Data Flow and Execution Mapping

The following sequence illustrates how vLLM family adapters intercept and transform module outputs, navigating tuple-returning fused layers and property descriptors.

```mermaid
sequenceDiagram
    participant Engine as vLLM Execution Kernel
    participant FLayer as FusedLayer / Layer Envoy
    participant FlatProp as Flat / EProperty Descriptor
    participant Standard as Standard nnterp Vocabulary

    Engine->>FLayer: forward(hidden_states, positions, residual, ...)
    FLayer-->>FlatProp: Extracts raw tensor or tuple slice
    FlatProp-->>Standard: Resolves standard value (e.g. layer_output, attention_output)
    Standard-->>Engine: Returns standardized tensor representation
```
Sources: [nnterp/families/vllm/hunyuan_v1_dense.py:32-55](), [nnterp/families/vllm/gpt_oss.py:40-57]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [docs/developing/eproperty-internals.md](docs/developing/eproperty-internals.md)
- [docs/developing/testing.md](docs/developing/testing.md)
- [docs/usage/attention-interior.md](docs/usage/attention-interior.md)
- [docs/usage/loading.md](docs/usage/loading.md)
- [nnterp/components/eproperty.py](nnterp/components/eproperty.py)
- [site/docs/guide/loading.md](site/docs/guide/loading.md)
- [site/docs/guide/values/attention.md](site/docs/guide/values/attention.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/families/test_llama.py](tests/families/test_llama.py)
- [tests/families/test_ministral3.py](tests/families/test_ministral3.py)
- [tests/families/test_mistral.py](tests/families/test_mistral.py)
- [tests/families/test_qwen2.py](tests/families/test_qwen2.py)
- [tests/test_tensor_parallel.py](tests/test_tensor_parallel.py)
- [tests/tp_worker.py](tests/tp_worker.py)

</details>



The `nnterp` test suite is designed to ensure the correctness and consistency of the standardized interface across various transformer models. It employs a strategy of using tiny, pinned checkpoints, shared test suites for common assertions, and per-family test modules for specific model behaviors. This approach guarantees that every statement made about a standard value in the documentation is verifiable through executable tests.

## Test Suite Strategy

The testing strategy is built around three core principles:

1.  **Tiny Checkpoints**: Each family is tested against a small, pinned checkpoint from Hugging Face Hub. This ensures fast test execution and consistent results, as model weights and configurations remain fixed.
2.  **Shared Test Suites**: Common behaviors and contracts expected from all `StandardizedTransformer` models are defined in shared test suites. This reduces duplication and enforces a consistent API.
3.  **Per-Family Test Modules**: Each model family has its own test module that subclasses the shared suites and provides family-specific configurations and additional tests for unique quirks or features.

This structure allows for comprehensive coverage while maintaining manageability and efficiency.

## Running Tests

Tests can be run using `pytest` from the repository root. It's recommended to set `HF_HUB_OFFLINE=1` to prevent tests from hitting the Hugging Face Hub, as all checkpoints are cached locally after the first run.

```bash
cd nnterp
export HF_HUB_OFFLINE=1
pytest
pytest tests/families/test_gpt2.py -q
pytest tests/test_registry.py -q
pytest "tests/families/test_gpt2.py::TestGPT2::test_contribution_identity" -q -x
```
Sources: [docs/developing/testing.md:20-26]()

The `tests/conftest.py` file ensures that `nnsight` is imported before any `transformers` submodule in every test process, which is crucial to avoid segfaults on the development stack [tests/conftest.py:1-2]().

## Family Test Suites

The core of the family-specific testing resides in `tests/families/suite.py` and `tests/families/vision_suite.py`. These files define base classes, `FamilySuite` and `VisionSuite` respectively, which establish a contract for all family tests.

### `FamilySuite` Contract

`FamilySuite` defines a set of class attributes that each family's test class must set, such as `REPO` (the checkpoint ID), `FAMILY` (the expected family module), and `NATIVE` (a mapping of standard paths to native paths) [docs/developing/testing.md:60-79](). It also includes attributes for expected unavailable values (`EXPECTED_UNAVAILABLE`), specific model behaviors (e.g., `REFUSES_IN_PLACE_QKV`, `ATTENTION_SINK`), and load arguments (`LOAD_KWARGS`).

Each method in `FamilySuite` asserts a specific aspect of the `nnterp` contract, covering:
*   **Names**: Verifying that standard names alias native envoys correctly, and that every layer is renamed [docs/developing/testing.md:89-99]().
*   **Availability**: Checking that `model.support()` accurately reports value availability and reasons for unavailability [docs/developing/testing.md:101-106]().
*   **Boundary Values**: Asserting the correctness of `layer_output`, `attention_output`, `mlp_output`, and other key boundary values [docs/developing/testing.md:108-112]().

For a detailed breakdown of `FamilySuite` and its methods, see [Family Test Suites](#5.1).

### Per-Family Test Modules

Each family (e.g., Llama, GPT-2, Mistral) has a dedicated test file (e.g., `tests/families/test_llama.py`, `tests/families/test_gpt2.py`) that subclasses `FamilySuite` (or `VisionSuite` for vision models). These modules configure the class attributes and can add specific tests for unique family behaviors.

For example, `tests/families/test_llama.py` defines `TestLlama` and `TestLlavaVision` classes, each setting its `REPO`, `FAMILY`, and `NATIVE` attributes [tests/families/test_llama.py:14-17](). Vision-language models like Llava also have specific tests for their vision tower and projector components [tests/families/test_llama.py:37-55]().

## vLLM and Specialized Tests

Beyond the core family tests, `nnterp` includes specialized test suites for `vLLM` integration, tensor parallelism, and core library components.

### vLLM Tests

The `vLLM` integration has its own runner and suite to ensure that `StandardizedVLLM` behaves as expected, particularly concerning prefill and decode phases, and the availability of values in a vLLM context.

### Tensor-Parallel Tests

Tensor parallelism is tested to ensure that values split across multiple devices (e.g., attention heads, MLP neurons) are correctly gathered on read and split back on write. The `tests/test_tensor_parallel.py` module launches worker processes (`tests/tp_worker.py`) to compare results between single-process and tensor-parallel runs [tests/test_tensor_parallel.py:1-8](). This verifies that `EProperty.piece_axis` correctly handles distributed values [nnterp/components/eproperty.py:7-9]().

### Registry, Order, and Base Tests

Tests for the `nnterp` registry (`tests/test_registry.py`), forward order tracking (`nnterp/order.py`), and base `EProperty` functionality (`tests/test_base.py`) ensure the foundational elements of the library are robust. These tests cover aspects like family resolution, `EProperty` descriptor behavior, and the correct tracking of module execution order.

### Encyclopedia Build Test

A dedicated test verifies the integrity and functionality of the model encyclopedia build process, ensuring that entries are correctly generated and the static site is consistent.

For more details on `vLLM` and other specialized tests, see [vLLM and Specialized Tests](#5.2).

## Test Suite Overview

The following diagram illustrates the high-level structure of the `nnterp` test suite.

```mermaid
graph TD
    A["pytest (Test Runner)"] --> B["tests/conftest.py (Global Setup)"]
    B --> C["Family Test Suites"]
    B --> D["Specialized Tests"]

    C --> C1["tests/families/suite.py (FamilySuite)"]
    C --> C2["tests/families/vision_suite.py (VisionSuite)"]
    C --> C3["Per-Family Test Modules"]

    C3 --> C3a["tests/families/test_llama.py"]
    C3 --> C3b["tests/families/test_gpt2.py"]
    C3 --> C3c["... (other families)"]

    D --> D1["tests/vllm_families/ (vLLM Tests)"]
    D --> D2["tests/test_tensor_parallel.py (Tensor-Parallel)"]
    D --> D3["tests/test_registry.py (Registry)"]
    D --> D4["tests/test_base.py (EProperty/Base)"]
    D --> D5["tests/test_order.py (Forward Order)"]
    D --> D6["tests/test_encyclopedia_build.py (Encyclopedia)"]

    C1 -- "Subclasses" --> C3a
    C1 -- "Subclasses" --> C3b
    C2 -- "Subclasses" --> C3a
```
**Diagram: nnterp Test Suite Structure**
Sources: [docs/developing/testing.md:52-58](), [tests/families/test_llama.py:14-17](), [tests/test_tensor_parallel.py:1-8]()

This diagram shows how `pytest` orchestrates the tests, with `conftest.py` providing global setup. The main branches are "Family Test Suites" and "Specialized Tests". Family tests are built upon `FamilySuite` and `VisionSuite`, which are then subclassed by individual family test modules. Specialized tests cover specific functionalities like vLLM, tensor parallelism, and core library components.

---

# Page: Family Test Suites

# Family Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/residual-stream.md](docs/usage/residual-stream.md)
- [docs/usage/root-values.md](docs/usage/root-values.md)
- [nnterp/components/__init__.py](nnterp/components/__init__.py)
- [nnterp/components/layer.py](nnterp/components/layer.py)
- [nnterp/components/standard.py](nnterp/components/standard.py)
- [nnterp/components/vision.py](nnterp/components/vision.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/families/suite.py](tests/families/suite.py)
- [tests/families/test_cohere2.py](tests/families/test_cohere2.py)
- [tests/families/test_deepseek_v32.py](tests/families/test_deepseek_v32.py)
- [tests/families/test_exaone4.py](tests/families/test_exaone4.py)
- [tests/families/test_llama.py](tests/families/test_llama.py)
- [tests/families/test_ministral3.py](tests/families/test_ministral3.py)
- [tests/families/test_mistral.py](tests/families/test_mistral.py)
- [tests/families/test_olmoe.py](tests/families/test_olmoe.py)
- [tests/families/test_qwen2.py](tests/families/test_qwen2.py)
- [tests/families/test_qwen2_5_vl_text.py](tests/families/test_qwen2_5_vl_text.py)
- [tests/families/test_qwen2_vl_text.py](tests/families/test_qwen2_vl_text.py)
- [tests/families/test_qwen3_5_moe_text.py](tests/families/test_qwen3_5_moe_text.py)
- [tests/families/test_qwen3_5_text.py](tests/families/test_qwen3_5_text.py)
- [tests/families/test_qwen3_vl_moe_text.py](tests/families/test_qwen3_vl_moe_text.py)
- [tests/families/test_qwen3_vl_text.py](tests/families/test_qwen3_vl_text.py)
- [tests/families/vision_suite.py](tests/families/vision_suite.py)

</details>



## Purpose and Scope
This page details the testing infrastructure for model families in `nnterp`. It covers the core test contracts defined in `tests/families/suite.py` and `tests/families/vision_suite.py`, the global pytest environment configuration in `tests/conftest.py`, and how concrete family modules (such as `test_llama.py`, `test_qwen2.py`, and `test_cohere2.py`) instantiate these suites against tiny checkpoints to verify standardization correctness, alias resolution, value availability, and residual stream preservation.

---

## 1. Core Test Suite Architecture (`suite.py`)

The base test logic for every text model family is encapsulated by `FamilySuite` in `tests/families/suite.py` [tests/families/suite.py:1-8()]. Concrete family test modules subclass `FamilySuite`, defining class attributes such as `REPO`, `FAMILY`, and `NATIVE` mappings. 

`FamilySuite` enforces strict invariants across every standardized transformer:
* **Alias Resolution**: Verifies that standard attribute lookups (e.g., `model.embed_tokens`, `model.layers`, `model.norm`, `model.lm_head`) correctly resolve to the native module subtrees (`[tests/families/suite.py:63-78]()`).
* **Residual Identity**: Validates that sublayer contributions sum to the block output: `layer_input + attention_output + mlp_output == layer_output` within floating-point tolerances using `near()` (`[tests/families/suite.py:113-118]`).
* **Value Availability and Support**: Checks that unavailable values (like MoE or linear attention fields on dense models) raise `Unavailable` when read and correctly report their reason via `support()` [nnterp/components/__init__.py:17-21()].

### Key Helper Utilities in `suite.py`
* `mixer(layer)`: Returns the block's sequence mixer (`self_attn` or `linear_attn`) [tests/families/suite.py:45-48()].
* `contributions(layer)`: Collects all active sublayer contributions in forward order [tests/families/suite.py:51-55()].
* `expert_by_hand(...)`: Computes explicit Mixture of Experts token routing outside the model graph for parity checks [tests/families/suite.py:121-140()].

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["FamilySuite" --- B["tests/families/suite.py"]]
    C["TestLlama" --- D["tests/families/test_llama.py"]]
    E["TestQwen2" --- F["tests/families/test_qwen2.py"]]
    
    A -->|"subclassed by"| C
    A -->|"subclassed by"| E
    
    subnl["Natural Language Space"]
    NL1["End-to-End Family Verification"] -->|"implemented by"| A
    NL2["Model-Specific Regression Checks"] -->|"executed via"| C
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [tests/families/suite.py:1-141](), [tests/families/test_llama.py:1-19](), [tests/families/test_qwen2.py:1-15]()*

Sources: [tests/families/suite.py:1-141]()

---

## 2. Vision Test Suite Contracts (`vision_suite.py`)

Multimodal wrappers and vision towers are tested via `VisionSuite` and `WrapperSuite` located in `tests/families/vision_suite.py` [tests/families/vision_suite.py:1-15()]. 

`VisionSuite` validates multimodal structures:
* **Tower Mappings**: Ensures vision tower blocks (`VisionLayer`, `VisionAttention`, `VisionMlp`) conform to the `Patches` shape format (`[images, patches, vision_hidden_size]`) [nnterp/components/vision.py:46-49()].
* **Image Token Integration**: Checks that `vision.image_token_mask` and `vision.image_features` satisfy the embedding substitution invariant: `layers[0].input[image_token_mask] == image_features` [tests/families/vision_suite.py:1-9()].
* **Processor Alignment**: `align_processor()` standardizes mismatched attributes (such as `image_token_id`, crop sizes, and patch dimensions) across different `hf-tiny-v2` multimodal checkpoints [tests/families/vision_suite.py:112-120()].

```mermaid
graph TD
    subcode["Code Entity Space"]
    VS["VisionSuite" --- VS_FILE["tests/families/vision_suite.py"]]
    WS["WrapperSuite" --- VS_FILE]
    T_LLAVA["TestLlavaVision" --- T_LLAVA_FILE["tests/families/test_llama.py"]]
    
    VS -->|"subclassed by"| T_LLAVA
    WS -->|"subclassed by"| T_LLAVA
    
    subnl["Natural Language Space"]
    NL_VISION["Multimodal Vision Tower Checks"] -->|"enforced by"| VS
    NL_WRAPPER["Text Stack Wrapper Checks"] -->|"enforced by"| WS
    
    style VS fill:#fff,stroke:#000,stroke-width:1px
    style WS fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [tests/families/vision_suite.py:1-135](), [tests/families/test_llama.py:36-43()]*

Sources: [tests/families/vision_suite.py:1-135](), [tests/families/test_llama.py:36-121]()

---

## 3. Global Fixtures and Environment Configuration (`conftest.py`)

The test suite's global setup resides in `tests/conftest.py` [tests/conftest.py:1-15()]. It executes critical initialization steps before any test runs:
* **Import Ordering**: Imports `nnsight` prior to any `transformers` submodule to ensure proper intervention patching hook installation [tests/conftest.py:1]().
* **Memory Management**: Sets `JE_ARROW_MALLOC_CONF="background_thread:false"` to prevent deadlocks and segmentation faults caused by PyArrow's bundled jemalloc interacting with glibc on background worker threads [tests/conftest.py:5-8()].
* **Worker Thread Throttling**: Checks for `PYTEST_XDIST_WORKER` in `os.environ` and restricts PyTorch to single-threading (`torch.set_num_threads(1)`) to avoid CPU oversubscription when running parallel test execution across multiple xdist workers [tests/conftest.py:12-14()].

Sources: [tests/conftest.py:1-14]()

---

## 4. Per-Family Test Modules Catalog

Concrete family tests link the base suites to architecture-specific tiny checkpoints.

### Llama and Multimodal Wrappers (`test_llama.py`)
`TestLlama` runs `FamilySuite` using `hf-internal-testing/tiny-random-LlamaForCausalLM` [tests/families/test_llama.py:14-17()]. Specialized wrapper subclasses such as `TestLlavaWrapper` and `TestIdefics3Wrapper` test language stacks embedded within multimodal architectures (`model.language_model`, `model.text_model`), while vision test classes (`TestLlavaVision`, `TestVipLlavaVision`, `TestDeepseekVLVision`) validate visual patch extractions and projectors [tests/families/test_llama.py:20-131()].

### Qwen and Interleaved Variants (`test_qwen2.py`)
`TestQwen2` validates the Qwen2 architecture family [tests/families/test_qwen2.py:11-14()]. Multimodal variants like `TestLlavaInterleaveVision` and `TestLlavaOnevisionVision` execute conditional generation tests, utilizing `pytest.mark.skipif(not torch.cuda.is_available())` and xdist grouping when real-weight vision towers require GPU memory acceleration [tests/families/test_qwen2.py:25-61()].

### Cohere 2 and Hybrid Layers (`test_cohere2.py`)
`TestCohere2` exercises complex design patterns including parallel sublayer blocks and alternating attention types (`sliding_attention` versus `full_attention`) [tests/families/test_cohere2.py:12-39()]. `TestAyaVisionVision` and `TestCohere2VisionVision` test corresponding vision towers and pixel-shuffling connectors [tests/families/test_cohere2.py:52-79()].

Sources: [tests/families/test_llama.py:1-153](), [tests/families/test_qwen2.py:1-60](), [tests/families/test_cohere2.py:1-78]()

---

# Page: vLLM and Specialized Tests

# vLLM and Specialized Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GAPS.md](GAPS.md)
- [docs/developing/architecture.md](docs/developing/architecture.md)
- [docs/developing/contributing.md](docs/developing/contributing.md)
- [docs/extending/adding-a-family.md](docs/extending/adding-a-family.md)
- [docs/extending/custom-values.md](docs/extending/custom-values.md)
- [docs/extending/registering.md](docs/extending/registering.md)
- [docs/patterns/cross-family-sweep.md](docs/patterns/cross-family-sweep.md)
- [docs/reference/api-quick-reference.md](docs/reference/api-quick-reference.md)
- [docs/usage/availability.md](docs/usage/availability.md)
- [docs/usage/layouts.md](docs/usage/layouts.md)
- [nnterp/components/state_space.py](nnterp/components/state_space.py)
- [nnterp/components/vllm/__init__.py](nnterp/components/vllm/__init__.py)
- [nnterp/components/vllm/flat.py](nnterp/components/vllm/flat.py)
- [nnterp/components/vllm/transformers_backend.py](nnterp/components/vllm/transformers_backend.py)
- [nnterp/families/vllm/kimi_k2.py](nnterp/families/vllm/kimi_k2.py)
- [nnterp/families/vllm/phimoe.py](nnterp/families/vllm/phimoe.py)
- [nnterp/families/vllm/qwen2_5_vl_text.py](nnterp/families/vllm/qwen2_5_vl_text.py)
- [nnterp/families/vllm/qwen2_vl_text.py](nnterp/families/vllm/qwen2_vl_text.py)
- [nnterp/families/vllm/qwen3_vl_text.py](nnterp/families/vllm/qwen3_vl_text.py)
- [nnterp/order.py](nnterp/order.py)
- [nnterp/standardized.py](nnterp/standardized.py)
- [tests/test_order.py](tests/test_order.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/vllm_families/conftest.py](tests/vllm_families/conftest.py)
- [tests/vllm_families/run.sh](tests/vllm_families/run.sh)
- [tests/vllm_families/test_vllm_kimi_k2.py](tests/vllm_families/test_vllm_kimi_k2.py)
- [tests/vllm_families/test_vllm_phimoe.py](tests/vllm_families/test_vllm_phimoe.py)
- [tests/vllm_families/test_vllm_qwen2_5_vl_text.py](tests/vllm_families/test_vllm_qwen2_5_vl_text.py)
- [tests/vllm_families/test_vllm_qwen2_vl_text.py](tests/vllm_families/test_vllm_qwen2_vl_text.py)
- [tests/vllm_families/test_vllm_qwen3_vl_text.py](tests/vllm_families/test_vllm_qwen3_vl_text.py)
- [tests/vllm_families/vllm_suite.py](tests/vllm_families/vllm_suite.py)

</details>



## Purpose and Scope

This page covers the specialized testing infrastructure of `nnterp`, specifically focusing on vLLM family test suites, execution runners, tensor-parallel verifications, core registry and forward-order tests (`tests/test_registry.py`, `tests/test_order.py`), and encyclopedia build validation. These tests ensure that both standard transformer models and high-throughput vLLM engine wrappers maintain exact behavioral alignment, correct activation layouts, and robust family resolution across architectures.

Sources: [`nnterp/standardized.py:1-156](), [`nnterp/order.py:1-96](), [`tests/test_order.py:1-136](), [`tests/test_registry.py:1-153](), [`tests/vllm_families/test_vllm_kimi_k2.py:1-89]()

---

## vLLM Families Test Suite and Runner

The vLLM test infrastructure validates `StandardizedVLLM` models against the high-throughput vLLM inference engine. Located under `tests/vllm_families/`, the suite uses base classes like `VLLMFamilySuite` to execute parity checks, shape verifications, and value extraction tests.

The execution runner script `tests/vllm_families/run.sh` coordinates environment preparation and test suite invocation across specialized multimodal and decoder-only vLLM models (such as Kimi K2.5, PhiMoE, Qwen2/3-VL).

```mermaid
graph TD
    subcode["Test Execution Space"]
        runSH["tests/vllm_families/run.sh"] --> pytestExec["pytest tests/vllm_families/"]
        pytestExec --> vllmSuite["VLLMFamilySuite in tests/vllm_families/vllm_suite.py"]
        vllmSuite --> kimiTest["TestVLLMKimiK2 in test_vllm_kimi_k2.py"]
    end

    subcode2["Model & Checkpoint Adaptation"]
        kimiTest --> snapshot["snapshot_download()"]
        snapshot --> patchConfig["_checkpoint() patches config.json & safetensors"]
        patchConfig --> standardVLLM["StandardizedVLLM engine execution"]
    end

    runSH --> snapshot
    
    classDef default font-family:monospace;
```
*Diagram 1: vLLM Family Test Execution and Checkpoint Patching Flow*

Sources: [`tests/vllm_families/test_vllm_kimi_k2.py:1-89](), [`tests/vllm_families/vllm_suite.py:0-0](), [`tests/vllm_families/run.sh:0-0]()

---

## Tensor-Parallel and Engine Adaptations

Specialized tests verify tensor-parallel sharding and engine-specific workarounds. For instance, Multi-head Latent Attention (MLA) models running under vLLM require environment configurations like `VLLM_MLA_DISABLE=1` managed via class setup hooks (`setup_class` / `teardown_class`).

The configuration patching routine in `tests/vllm_families/test_vllm_kimi_k2.py` modifies model types, routing parameters (`topk_method="noaux_tc"`), and weight prefixes (`language_model.model.blocks` to `language_model.model.layers`) to align vLLM engine expectations with transformers checkpoints.

```mermaid
graph TD
    subcode["Test Configuration & Environment"]
        setupClass["TestVLLMKimiK2.setup_class()"] --> setEnv["os.environ['VLLM_MLA_DISABLE'] = '1'"]
        setEnv --> workerInit["vLLM Engine Worker Initialization"]
    end

    subcode2["Weight and Config Transformation"]
        checkpointFn["_checkpoint()"] --> loadSafetensors["safetensors.torch.load_file()"]
        loadSafetensors --> renameKeys["Remap language_model.model.blocks -> layers"]
        renameKeys --> saveSafetensors["safetensors.torch.save_file()"]
        saveSafetensors --> updateConfig["Update config.json with text_config parameters"]
    end

    classDef default font-family:monospace;
```
*Diagram 2: Tensor-Parallel and Checkpoint Adaptation Pipeline*

Sources: [`tests/vllm_families/test_vllm_kimi_k2.py:19-84]()

---

## Registry, Order, and Base Tests

The core module tests in `tests/test_registry.py` and `tests/test_order.py` ensure that family lookup, lazy imports, and forward-order measurement operate correctly without loading heavyweight modeling code prematurely.

### Registry Verification (`tests/test_registry.py`)
- Asserts that every family module maps directly to its `model_type` (`[tests/test_registry.py:16-22]`).
- Verifies lazy importing: `import nnterp` loads zero transformers modeling files until a family is explicitly resolved (`[tests/test_registry.py:24-38]`).
- Tests custom registration via `families.register()` and per-load overrides via `StandardizedVLLM(family=...)` (`[tests/test_registry.py:47-97]`).

### Forward Order Probing (`tests/test_order.py`)
- Uses `nnterp.order.compute()` and `nnterp.order.probe()` to scan execution order of standard values via meta-tensor inspection or trace fallback (`[nnterp/order.py:26-88]`).
- Validates block-level sequences (e.g., `LLAMA_BLOCK` mapping input to attention norms, queries/keys/values, scores, probabilities, head outputs, and MLP outputs) (`[tests/test_order.py:12-30]`).
- Tests hybrid architecture sorting where linear attention blocks and softmax attention blocks alternate (`[tests/test_order.py:75-90]`).

```mermaid
graph TD
    subcode["Order and Registry Code Entities"]
        testReg["tests/test_registry.py"] --> familiesLookup["nnterp.families.lookup()"]
        familiesLookup --> lazyLoad["Lazy Module Resolution"]
        
        testOrder["tests/test_order.py"] --> orderCompute["nnterp.order.compute()"]
        orderCompute --> probeRun["nnterp.order.probe(model, targets, run)"]
        probeRun --> metaScan["model.scan() (Meta Tensors)"]
        probeRun --> traceFallback["model.trace() (Data-dependent Fallback)"]
    end

    classDef default font-family:monospace;
```
*Diagram 3: Registry Lookup and Forward-Order Probing Architecture*

Sources: [`nnterp/order.py:13-96](), [`tests/test_order.py:1-136](), [`tests/test_registry.py:1-153]()

---

## Encyclopedia Build Test and Specialized Verification

Specialized verification suites test integration boundaries across the package, including:
- **Granite Data-Dependent Branching:** Tests models whose forward passes branch on data (`torch.equal`), forcing probe scans to fall back from meta-tensor scanning to live tracing (`[tests/test_order.py:110-115]`).
- **Routed Kernels State Addition:** Validates that routing recurrent kernels via `route_kernels()` correctly inserts `linear_attn.state` and `linear_attn.states` into the measured forward order (`[tests/test_order.py:117-128]`).
- **vLLM Engine Restrictions:** Asserts that calling `.order()` or `.rank()` directly on `StandardizedVLLM` raises `NotImplementedError` because order inspection requires eager transformer execution contexts (`[tests/test_order.py:130-136]`).

Sources: [`tests/test_order.py:110-136](), [`nnterp/standardized.py:74-84]()

---

# Page: Model Encyclopedia

# Model Encyclopedia

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [encyclopedia/README.md](encyclopedia/README.md)
- [encyclopedia/build.py](encyclopedia/build.py)
- [encyclopedia/entries/__init__.py](encyclopedia/entries/__init__.py)
- [encyclopedia/entries/gpt_neo.py](encyclopedia/entries/gpt_neo.py)
- [encyclopedia/entries/olmo_hybrid.py](encyclopedia/entries/olmo_hybrid.py)
- [encyclopedia/static/block.js](encyclopedia/static/block.js)
- [encyclopedia/static/encyclopedia.css](encyclopedia/static/encyclopedia.css)
- [encyclopedia/static/encyclopedia.js](encyclopedia/static/encyclopedia.js)
- [encyclopedia/templates/family.html.j2](encyclopedia/templates/family.html.j2)
- [encyclopedia/templates/index.html.j2](encyclopedia/templates/index.html.j2)
- [encyclopedia/templates/panes.html.j2](encyclopedia/templates/panes.html.j2)
- [tests/test_encyclopedia.py](tests/test_encyclopedia.py)

</details>



The **Model Encyclopedia** is a static site generator and documentation system residing in `encyclopedia/` that produces a searchable, high-detail web application detailing every transformer family supported by `nnterp`. It bridges static code analysis with human-curated interpretability insights, merging structural information extracted from `nnterp.StandardizedTransformer` with qualitative notes, block diagrams, and quirk classifications defined in hand-written entry modules.

Sources: [`encyclopedia/build.py:1-27`(), `encyclopedia/README.md:1-6`()]

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & Human Knowledge"]
        A[HubMetadata] -->|hub_cache.json| C[EncyclopediaGenerator]
        B[EntryModules] -->|encyclopedia/entries/*.py| C
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        D[StandardizedTransformer] -->|support() / config| C
        E[FamilyRegistry] -->|nnterp.families| C
        F[PaletteGenerator] -->|encyclopedia/palette.py| C
    end

    C -->|encyclopedia/build.py| G[StaticSite]
    G -->|Outputs HTML/JS| H[encyclopedia/site/index.html]

    style NaturalLanguageSpace fill:none,stroke:#3A2516,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#3A2516,stroke-width:1px
    style C fill:none,stroke:#3A2516,stroke-width:1px
    style G fill:none,stroke:#3A2516,stroke-width:1px
    style H fill:none,stroke:#3A2516,stroke-width:1px
```
Sources: [`encyclopedia/build.py:6-27`(), `encyclopedia/README.md:1-5`()]

## Core Architecture and Data Sources

An encyclopedia page merges two distinct data sources into a unified layout containing a hero section, an interactive block visualizer, an API support ledger, markdown notes, and source code references (`[encyclopedia/templates/family.html.j2:38-124]()`):

1. **Code-Derived Data**: The family module is dynamically imported via `nnterp.families`, instantiated on the `meta` device using configuration objects (without loading full model weights), and inspected via `support()` under eager and default loading configurations [encyclopedia/build.py:6-10()].
2. **Human-Curated Entries**: Hand-written Python modules located in `encyclopedia/entries/<model_type>.py` define titles, subtitles, block visualization layouts (`BLOCK`), quirk tags (`QUIRKS`), checkpoints (`CHECKPOINTS`), and interpretability markdown notes (`NOTES`) [encyclopedia/entries/__init__.py:1-26()].
3. **Hub Cache & Asset Pipelines**: Repository parameter counts, creation dates, and organization metadata are cached in `encyclopedia/hub_cache.json`, while color palettes are automatically generated per family via `encyclopedia/palette.py` to ensure distinct, accessible syntax highlighting and diagram roles [encyclopedia/build.py:23-26(), encyclopedia/README.md:28-32()].

Sources: [`encyclopedia/build.py:6-27`(), `encyclopedia/entries/__init__.py:1-28`()]

## Child Pages

For detailed technical specifications on building the static site or authoring individual model encyclopedia entries, refer to the following child pages:

- **Build Pipeline (#6.1)**: Covers `encyclopedia/build.py` execution flow, Jinja2 templates (`encyclopedia/templates/`), static asset bundling (`encyclopedia/static/`), hue-based palette generation (`encyclopedia/palette.py`), Hugging Face Hub caching (`encyclopedia/hub_cache.json`), and output generation under `encyclopedia/site/`.
- **Writing Encyclopedia Entries (#6.2)**: Details the entry module schema (`MODEL_TYPE`, `BLOCK`, `QUIRKS`, `CHECKPOINTS`, `WRAPPERS`), helper functions, and concrete examples across the codebase's model and vision-language wrapper entries.

Sources: [`encyclopedia/build.py:1-27`(), `encyclopedia/entries/__init__.py:1-28`()]

---

# Page: Build Pipeline

# Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [encyclopedia/README.md](encyclopedia/README.md)
- [encyclopedia/build.py](encyclopedia/build.py)
- [encyclopedia/entries/__init__.py](encyclopedia/entries/__init__.py)
- [encyclopedia/entries/gemma2.py](encyclopedia/entries/gemma2.py)
- [encyclopedia/entries/gpt_neo.py](encyclopedia/entries/gpt_neo.py)
- [encyclopedia/entries/olmo_hybrid.py](encyclopedia/entries/olmo_hybrid.py)
- [encyclopedia/palette.py](encyclopedia/palette.py)
- [encyclopedia/site/afmoe.html](encyclopedia/site/afmoe.html)
- [encyclopedia/site/apertus.html](encyclopedia/site/apertus.html)
- [encyclopedia/site/arcee.html](encyclopedia/site/arcee.html)
- [encyclopedia/site/bamba.html](encyclopedia/site/bamba.html)
- [encyclopedia/site/bitnet.html](encyclopedia/site/bitnet.html)
- [encyclopedia/site/cohere.html](encyclopedia/site/cohere.html)
- [encyclopedia/site/cohere2.html](encyclopedia/site/cohere2.html)
- [encyclopedia/site/dbrx.html](encyclopedia/site/dbrx.html)
- [encyclopedia/site/deepseek_v4.html](encyclopedia/site/deepseek_v4.html)
- [encyclopedia/site/doge.html](encyclopedia/site/doge.html)
- [encyclopedia/static/block.js](encyclopedia/static/block.js)
- [encyclopedia/static/encyclopedia.css](encyclopedia/static/encyclopedia.css)
- [encyclopedia/static/encyclopedia.js](encyclopedia/static/encyclopedia.js)
- [encyclopedia/static/favicon.svg](encyclopedia/static/favicon.svg)
- [encyclopedia/templates/base.html.j2](encyclopedia/templates/base.html.j2)
- [encyclopedia/templates/family.html.j2](encyclopedia/templates/family.html.j2)
- [encyclopedia/templates/index.html.j2](encyclopedia/templates/index.html.j2)
- [encyclopedia/templates/panes.html.j2](encyclopedia/templates/panes.html.j2)
- [tests/test_encyclopedia.py](tests/test_encyclopedia.py)

</details>



The build pipeline compiles the `nnterp` model encyclopedia from two distinct sources: static code definitions provided by family modules and human-authored annotations (`entries/<model_type>.py`). Orchestrated by `encyclopedia/build.py`, the pipeline instantiates model configurations on the `meta` device without loading weights, queries `support()` under eager and default loads, computes layouts, renders Jinja2 templates, and generates static HTML pages and JSON payloads into `encyclopedia/site/`.

---

## 1. Build Flow and Orchestration (`build.py`)

The build script `encyclopedia/build.py` processes either all known families or a targeted model type when invoked via Python `PYTHONPATH=. python encyclopedia/build.py` [encyclopedia/build.py:1-5](). Each family page merges two knowledge bases:
1. **Code-derived facts:** Standard values, layouts, aliases, and native paths obtained by importing the family module and inspecting a reference configuration loaded on the `meta` device [encyclopedia/build.py:6-10]().
2. **Human-authored metadata:** Titles, subtitles, block schemas, quirk tags, palettes, and interpretive notes defined in `encyclopedia/entries/<model_type>.py` [encyclopedia/build.py:10-13]().

Checkpoints listed in an entry's `CHECKPOINTS` array are validated, and their configurations are parsed [encyclopedia/README.md:18-22](). If a checkpoint is inaccessible (e.g., offline without cache), it is gracefully marked as unavailable on the generated page while allowing the rest of the build to proceed [encyclopedia/README.md:20-25]().

```mermaid
graph TD
    A["entries.load(model_type)"] -->|Loads entry spec| B["encyclopedia.build.build_page()"]
    B -->|Reads config via AutoConfig| C["AutoConfig.from_pretrained()"]
    C -->|Instantiates on meta device| D["StandardizedTransformer"]
    D -->|Inspects support() & modules| E["Extracts Values & Layouts"]
    F["encyclopedia.palette.generate()"] -->|Generates --c1..--c5| G["Jinja2 Environment"]
    E --> G
    H["entries/<model_type>.py (QUIRKS, NOTES)"] --> G
    G --> I["encyclopedia/site/<model_type>.html"]
    
    subclass1["encyclopedia/build.py"] style subclass1 fill:none,stroke:none
    subclass2["encyclopedia/entries/__init__.py"] style subclass2 fill:none,stroke:none
    subclass3["nnterp.StandardizedTransformer"] style subclass3 fill:none,stroke:none
    
    classDef default stroke:#333,fill:none;
```
*Sources: [encyclopedia/build.py:1-67](), [encyclopedia/entries/__init__.py:40-45]()*, [encyclopedia/README.md:18-27]()

---

## 2. Templates and Rendering Engine (`templates/`)

The encyclopedia uses Jinja2 templates located in `encyclopedia/templates/` to produce structured HTML [encyclopedia/build.py:48](). 
* `base.html.j2`: Provides the global skeleton, stylesheet links, fonts, and the page masthead.
* `family.html.j2`: Implements the canonical layout for individual family pages, incorporating the hero section, the interactive block visualization (`#block`), the API support ledgers (`#support`), the prose notes (`#notes`), and family source links (`#source`) [encyclopedia/templates/family.html.j2:1-127]().
* `panes.html.j2`: Contains Jinja2 macros (`hub`, `block_head`, `tower`, `values`, `chips`) that render per-checkpoint panels (`.pane` divs) [encyclopedia/templates/panes.html.j2:1-117](). Because a single family page supports multiple checkpoints with varying parameter counts, block schemas, or vision-language towers, the generator pre-renders distinct panes for each checkpoint variation. Client-side scripts toggle these panes dynamically based on the selected checkpoint hash (`#ckpt=<repo id>`) [encyclopedia/README.md:43-57]().
* `index.html.j2`: Generates the searchable main index page (`encyclopedia/site/index.html`) containing filterable family cards, organization avatars, quirk chips, and search bindings [encyclopedia/templates/index.html.j2:1-74]().

```mermaid
graph TD
    A["encyclopedia.build.build_page()"] -->|Passes context dict| B["Jinja2 Environment"]
    B -->|Extends base.html.j2| C["encyclopedia/templates/family.html.j2"]
    C -->|Calls macros| D["encyclopedia/templates/panes.html.j2"]
    D -->|Renders per-checkpoint HTML| E["Checkpoint Panes .pane"]
    C -->|Embeds JSON payload| F["<script id='checkpoints-json'>"]
    
    subclass1["encyclopedia/templates/family.html.j2"] style subclass1 fill:none,stroke:none
    subclass2["encyclopedia/templates/panes.html.j2"] style subclass2 fill:none,stroke:none
```
*Sources: [encyclopedia/templates/family.html.j2:1-128](), [encyclopedia/templates/panes.html.j2:1-117]()*, [encyclopedia/build.py:48]()

---

## 3. Static Assets, Palettes, and Hub Cache (`static/`, `palette.py`)

Static files and client-side logic reside in `encyclopedia/static/`, alongside color generation and Hugging Face Hub metadata caching.

### Palettes (`palette.py`)
Each family is assigned a consistent five-color palette [encyclopedia/build.py:23-26](). The function `encyclopedia.palette.generate()` computes distinct hues for attention, MLP, norms, the residual stream, and the family mark based on a base hue degree configured in the entry module (`PALETTE = {"hue": 156}`) [encyclopedia/palette.py](), [encyclopedia/entries/gemma2.py:132](). Contrast and readability are verified against the standard paper background (`#F1E6CB`) and ink text (`#3A2516`) [tests/test_encyclopedia.py:128-132]().

### Client-Side Interactivity (`block.js`)
The file `encyclopedia/static/block.js` reads the embedded JSON checkpoint payload (`#checkpoints-json`) and manages UI interactions [encyclopedia/static/block.js:13-20](). It handles:
* SVG decoder block rendering based on the selected block schema, scaling sublayer rows and Mixture-of-Experts (MoE) panel structures [encyclopedia/static/block.js:33-54]().
* Synchronization between the block slider (`#layer`), tick color variants, and the sidebar node cards (`#node-card`) [encyclopedia/static/block.js:1-12]().
* Checkpoint selector listbox navigation and URL hash updates (`#ckpt=...`) without page reloads [encyclopedia/static/block.js:7-12]().

### Hub Cache (`hub_cache.json`)
To support offline builds and tests, repository metadata (parameter counts, creation dates, organization names, and author avatars) is cached locally in `encyclopedia/hub_cache.json` and `encyclopedia/static/orgs/` [encyclopedia/README.md:28-32](). If `HF_HUB_OFFLINE` is unset, missing metadata is fetched dynamically and written back to the cache [encyclopedia/README.md:30-32]().

```mermaid
graph TD
    A["encyclopedia.palette.generate(hue)"] -->|Computes --c1..--c5 fills & deeps| B["encyclopedia/static/encyclopedia.css"]
    C["encyclopedia/hub_cache.json"] -->|Supplies parameter counts & avatars| D["encyclopedia/build.py"]
    E["#checkpoints-json payload"] -->|Parsed by client script| F["encyclopedia/static/block.js"]
    F -->|Renders SVG & manages state| G["Interactive Block Diagram #block-svg"]
    
    subclass1["encyclopedia/palette.py"] style subclass1 fill:none,stroke:none
    subclass2["encyclopedia/static/block.js"] style subclass2 fill:none,stroke:none
    subclass3["encyclopedia/static/encyclopedia.css"] style subclass3 fill:none,stroke:none
```
*Sources: [encyclopedia/palette.py](), [encyclopedia/static/block.js:1-55](), [encyclopedia/static/encyclopedia.css:1-50]*, [encyclopedia/README.md:28-32]()

---

## 4. Generated Site Output and Testing Integration (`site/`, `test_encyclopedia.py`)

The build output is written directly to `encyclopedia/site/`, where static files from `encyclopedia/static/` are mirrored beside the HTML documents [encyclopedia/build.py:11-13](). Each model entry compiles into a standalone HTML file named after its `MODEL_TYPE` (e.g., `encyclopedia/site/gemma2.html`, `encyclopedia/site/gpt_neo.html`) [encyclopedia/templates/index.html.j2:49]().

### Test Suite (`tests/test_encyclopedia.py`)
To ensure encyclopedia entries remain synchronized with `nnterp` code changes, the test suite `tests/test_encyclopedia.py` executes strict validation checks:
* **Entry Building:** Every entry in `encyclopedia/entries/` is loaded and built using its pinned tiny checkpoint [tests/test_encyclopedia.py:73-79]().
* **Schema Integrity:** The generated block schema sublayers, expression paths (`model.layers[i].{term}`), and MoE router/expert nodes are verified against actual model support structures [tests/test_encyclopedia.py:80-99]().
* **Boundary Validation:** Standard module boundaries (`attention_norm_output`, `layer_mid`, `mlp_input`, `final_norm_output`, etc.) are checked for valid ledger row linkage [tests/test_encyclopedia.py:111-115]().
* **Palette Compliance:** Generated color palettes are programmatically checked for accessibility across all family modules [tests/test_encyclopedia.py:128-133]().

```mermaid
graph TD
    A["tests/test_encyclopedia.py"] -->|Calls entries.names()| B["encyclopedia/entries/__init__.py"]
    B -->|Loads entry module| C["encyclopedia.build.build_page()"]
    C -->|Builds using tiny checkpoint| D["Pinned Tiny Checkpoint (meta device)"]
    D -->|Validates schema & nodes| E["Asserts Ledger & Boundary Contracts"]
    C -->|Generates HTML| F["encyclopedia/site/<model_type>.html"]
    
    subclass1["tests/test_encyclopedia.py"] style subclass1 fill:none,stroke:none
    subclass2["encyclopedia/build.py"] style subclass2 fill:none,stroke:none
    subclass3["encyclopedia/entries/__init__.py"] style subclass3 fill:none,stroke:none
```
*Sources: [tests/test_encyclopedia.py:1-139](), [encyclopedia/build.py:1-27]*, [encyclopedia/entries/__init__.py:37-45]()

---

# Page: Writing Encyclopedia Entries

# Writing Encyclopedia Entries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [encyclopedia/entries/afmoe.py](encyclopedia/entries/afmoe.py)
- [encyclopedia/entries/apertus.py](encyclopedia/entries/apertus.py)
- [encyclopedia/entries/bitnet.py](encyclopedia/entries/bitnet.py)
- [encyclopedia/entries/codegen.py](encyclopedia/entries/codegen.py)
- [encyclopedia/entries/deepseek_v32.py](encyclopedia/entries/deepseek_v32.py)
- [encyclopedia/entries/deepseek_v4.py](encyclopedia/entries/deepseek_v4.py)
- [encyclopedia/entries/doge.py](encyclopedia/entries/doge.py)
- [encyclopedia/entries/dots1.py](encyclopedia/entries/dots1.py)
- [encyclopedia/entries/gemma.py](encyclopedia/entries/gemma.py)
- [encyclopedia/entries/gemma3_text.py](encyclopedia/entries/gemma3_text.py)
- [encyclopedia/entries/gemma4_text.py](encyclopedia/entries/gemma4_text.py)
- [encyclopedia/entries/glm_moe_dsa.py](encyclopedia/entries/glm_moe_dsa.py)
- [encyclopedia/entries/gpt_neox.py](encyclopedia/entries/gpt_neox.py)
- [encyclopedia/entries/laguna.py](encyclopedia/entries/laguna.py)
- [encyclopedia/entries/llama.py](encyclopedia/entries/llama.py)
- [encyclopedia/entries/llama4_text.py](encyclopedia/entries/llama4_text.py)
- [encyclopedia/entries/mimo_v2_flash.py](encyclopedia/entries/mimo_v2_flash.py)
- [encyclopedia/entries/minimax_m2.py](encyclopedia/entries/minimax_m2.py)
- [encyclopedia/entries/ministral3.py](encyclopedia/entries/ministral3.py)
- [encyclopedia/entries/nemotron_h.py](encyclopedia/entries/nemotron_h.py)
- [encyclopedia/entries/opt.py](encyclopedia/entries/opt.py)
- [encyclopedia/entries/persimmon.py](encyclopedia/entries/persimmon.py)
- [encyclopedia/entries/qwen2.py](encyclopedia/entries/qwen2.py)
- [encyclopedia/entries/qwen2_5_vl_text.py](encyclopedia/entries/qwen2_5_vl_text.py)
- [encyclopedia/entries/qwen2_vl_text.py](encyclopedia/entries/qwen2_vl_text.py)
- [encyclopedia/entries/qwen3_5_moe_text.py](encyclopedia/entries/qwen3_5_moe_text.py)
- [encyclopedia/entries/qwen3_5_text.py](encyclopedia/entries/qwen3_5_text.py)
- [encyclopedia/entries/qwen3_next.py](encyclopedia/entries/qwen3_next.py)
- [encyclopedia/entries/qwen3_vl_moe_text.py](encyclopedia/entries/qwen3_vl_moe_text.py)
- [encyclopedia/entries/qwen3_vl_text.py](encyclopedia/entries/qwen3_vl_text.py)
- [encyclopedia/entries/solar_open.py](encyclopedia/entries/solar_open.py)
- [encyclopedia/entries/stablelm.py](encyclopedia/entries/stablelm.py)
- [encyclopedia/entries/vaultgemma.py](encyclopedia/entries/vaultgemma.py)
- [encyclopedia/entries/xglm.py](encyclopedia/entries/xglm.py)
- [encyclopedia/entries/zaya.py](encyclopedia/entries/zaya.py)
- [encyclopedia/vision/__init__.py](encyclopedia/vision/__init__.py)
- [encyclopedia/vision/clip.py](encyclopedia/vision/clip.py)
- [encyclopedia/vision/qwen_vit.py](encyclopedia/vision/qwen_vit.py)
- [encyclopedia/vision/siglip.py](encyclopedia/vision/siglip.py)

</details>



## Purpose and Scope

This page details the implementation schema, structural variables, and conventions for authoring static encyclopedia entries in the `nnterp` codebase (`encyclopedia/entries/`). Encyclopedia entries serve as both human-readable technical documentation and structured architectural metadata used by the static site generator (`encyclopedia/build.py`) and test suites to document model families, their block topologies, numerical identities, activation interiors, and multimodal vision wrappers.

---

## 1. Entry Module Schema & Anatomy

Every encyclopedia entry is a Python module located in `encyclopedia/entries/` named after its model type or architecture family (e.g., `opt.py`, `llama.py`, `bitnet.py`). The schema relies on standard module-level variables to declare metadata, checkpoints, color palettes, and quirks.

The core metadata fields include:
- `MODEL_TYPE`: String key matching the configuration model type or family registry key [encyclopedia/entries/opt.py:3-3]().
- `TITLE` and `SUBTITLE`: Display strings rendered on the generated encyclopedia site [encyclopedia/entries/opt.py:4-8]().
- `REFERENCE`: Public HuggingFace checkpoint used for metadata, sizes, and `support()` validation during static builds [encyclopedia/entries/opt.py:11-11]().
- `PINNED`: Tiny random test checkpoint used by the test suites to execute verification scripts and build previews [encyclopedia/entries/opt.py:12-13]().
- `CHECKPOINTS`: A list of full-scale public repository IDs belonging to the family [encyclopedia/entries/opt.py:14-17]().
- `PALETTE`: A dictionary defining the color hue (managed via `hues.py`) [encyclopedia/entries/opt.py:19-20]().
- `QUIRKS`: A list of architectural peculiarities (strings or conditional dictionaries with lambda filters) [encyclopedia/entries/opt.py:21-24]().

```python
# Example schema skeleton from encyclopedia/entries/opt.py
MODEL_TYPE = "opt"
TITLE = "OPT"
SUBTITLE = "A LayerNorm block with a learned position embedding..."
REFERENCE = "facebook/opt-125m"
PINNED = "hf-internal-testing/tiny-random-OPTForCausalLM"
CHECKPOINTS = ["facebook/opt-125m", "facebook/opt-350m"]
PALETTE = {"hue": 78}
QUIRKS = ["no-mlp", "position-embeddings", "layernorm", {"slug": "post-ln", "when": lambda config: not config.do_layer_norm_before}]
```

Sources: `encyclopedia/entries/opt.py:1-25`, `encyclopedia/entries/llama.py:1-31`

---

## 2. Block Topology and Sublayer Definitions (`BLOCK`)

The `BLOCK` variable defines the internal structure of a transformer decoder layer. It can be a single topology dictionary or a conditional list of `(condition_lambda, topology_dict)` tuples for architectures that change layouts across sizes (e.g., pre-norm vs post-norm, or sequential vs parallel).

### Sublayer Properties
- `topology`: Typically `"sequential"` or `"parallel"`.
- `sublayers`: A list of dictionaries representing computational blocks (`self_attn`, `mlp`, `moe`, `linear_attn`).
- `host`: The native module attribute name inside the block (e.g., `self_attn`, `fc2`, `mlp`) [encyclopedia/entries/opt.py:42-53]().
- `kind`: Category of sublayer (`"attention"`, `"mlp"`, `"moe"`, `"mixer"`).
- `contribution`: Standard value name representing what is added to the residual stream (e.g., `attention_output`, `fc2.output`, `mlp_output`) [encyclopedia/entries/opt.py:46-59]().
- `interior`: List of internal standard values (e.g., `attention_queries`, `attention_keys`, `attention_values`, `router_logits`) [encyclopedia/entries/opt.py:26-29]().
- `identity`: Mathematical string equation proving how residual additions sum to `layer_output` [encyclopedia/entries/opt.py:64-67]().

```mermaid
Title: "Encyclopedia Entry Block Resolution and Schema Mapping"

graph TD
    A["EntryModule opt.py"] --> B["BLOCK definition"]
    B --> C{{"Conditional Lambda"}}
    C -->|config.do_layer_norm_before| D["PRE_NORM Topology"]
    C -->|not config.do_layer_norm_before| E["POST_NORM Topology"]
    D --> F["Sublayer: self_attn"]
    D --> G["Sublayer: fc2 (MLP Path)"]
    F --> H["Contribution: attention_output"]
    G --> I["Contribution: fc2.output"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
```

Sources: `encyclopedia/entries/opt.py:38-107`, `encyclopedia/entries/stablelm.py:39-98`

---

## 3. Model-Level Strip and Markdown Notes (`STRIP` and `NOTES`)

Beyond the individual blocks, entries document the model's global boundaries via the `STRIP` dictionary and detailed explanations via the `NOTES` markdown block.

### The `STRIP` Dictionary
Documents the top-level pipeline nodes:
- `"embed"`: How token embeddings, position embeddings, and initial scaling multipliers interact before `layers[0].input` [encyclopedia/entries/opt.py:110-113]().
- `"layers"`: High-level overview of block execution [encyclopedia/entries/opt.py:114-115]().
- `"norm"`: Final layer normalization specifics [encyclopedia/entries/opt.py:116-117]().
- `"head"`: Language modeling head (`lm_head`) weight tying, biases, and logit scaling [encyclopedia/entries/opt.py:118-119]().

### The `NOTES` Markdown Block
Contains exhaustive markdown prose detailing implementation corner cases, tensor shapes, activation functions (e.g., squared ReLU in `bitnet.py`, gated DeltaNet in `qwen3_5_text.py`), and executable code verification snippets [encyclopedia/entries/bitnet.py:62-108]().

Sources: `encyclopedia/entries/opt.py:109-138`, `encyclopedia/entries/bitnet.py:62-108`

---

## 4. Vision and Multimodal Wrappers (`WRAPPERS`)

Many text models support multimodal extensions. Multimodal entries define a `WRAPPERS` dictionary keyed by the vision-language config's `model_type` (e.g., `"llava"`, `"vipllava"`, `"deepseek_vl"`, `"idefics3"`).

### Wrapper Schema Elements
- `title`: Display name for the multimodal variant [encyclopedia/entries/llama.py:37-37]().
- `pinned`: Pinned tiny checkpoint for test execution [encyclopedia/entries/llama.py:38-38]().
- `projector`: Description of the projection network (e.g., two-layer MLP, pixel-shuffle adapter, aligner) [encyclopedia/entries/llama.py:39-39]().
- `projector_input`: Source expression of tensor feeding the projector [encyclopedia/entries/llama.py:40-40]().
- `notes`: Markdown documentation detailing patch selection strategies (`vision_feature_layer`), CLS token dropping, and image token masking [encyclopedia/entries/llama.py:41-63]().
- `tower`: For custom vision encoders hosted entirely within the family module (e.g., `llama4_text.py`, `gemma4_text.py`), an inline vision tower specification including its own `BLOCK` topology and quirks [encyclopedia/entries/llama4_text.py:28-74]().

```mermaid
Title: "Vision Wrapper Data Flow to Text Backbone"

graph TD
    A["PixelValues input"] --> B["VisionEncoder model.vision"]
    B --> C["vision.layers[i].layer_output"]
    C --> D["Feature Extraction Strategy"]
    D -->|Drop CLS / Select Layers| E["projector.input"]
    E --> F["Multimodal Projector model.projector"]
    F --> G["vision.image_features"]
    G --> H["Text Backbone layers[0].input via image_token_mask"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```

Sources: `encyclopedia/entries/llama.py:33-136`, `encyclopedia/entries/llama4_text.py:28-113`

---

## 5. Natural Language Space to Code Entity Space

To facilitate maintenance and ensure alignment between architectural concepts documented in encyclopedia entries and the underlying Python implementation, entries map conceptual system components directly to code entities (`nnterp/components/`, `nnterp/families/`, and `transformers` modules).

```mermaid
Title: "Mapping Conceptual Architecture Entities to Codebase Symbols"

graph TD
    A["Conceptual System Concept"] --> B["Encyclopedia Entry Schema Field"]
    B --> C["Codebase Entity Class / Module"]

    subgraph "Natural Language Space"
        N1["Attention Sublayer"]
        N2["MLP / Mixture of Experts"]
        N3["Residual Stream Identity"]
        N4["Vision Projector Adapter"]
    end

    subgraph "Code Entity Space"
        C1["nnterp.components.attention.AttentionEnvoy"]
        C2["nnterp.components.mlp.MlpEnvoy / MoeEnvoy"]
        C3["StandardizedTransformer.support() / layer_output"]
        C4["nnterp.components.vision.VisionEnvoy / model.projector"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    N4 --> C4

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style N1 fill:none,stroke:#000,stroke-width:2px
    style N2 fill:none,stroke:#000,stroke-width:2px
    style N3 fill:none,stroke:#000,stroke-width:2px
    style N4 fill:none,stroke:#000,stroke-width:2px
    style C1 fill:none,stroke:#000,stroke-width:2px
    style C2 fill:none,stroke:#000,stroke-width:2px
    style C3 fill:none,stroke:#000,stroke-width:2px
    style C4 fill:none,stroke:#000,stroke-width:2px
```

Sources: `encyclopedia/entries/llama.py:1-64`, `encyclopedia/entries/afmoe.py:36-83`

---

## 6. Catalog Summary of Shipped Entries

The ~99 encyclopedia entry modules cover diverse transformer topologies and hybrid architectures. Key families and their defining representation patterns include:

| Family Module | Architecture Type | Key Quirks / Characteristics |
| :--- | :--- | :--- |
| `llama.py` | Standard Pre-Norm Transformer | RMSNorm before each sublayer, rotary embeddings on q/k [encyclopedia/entries/llama.py:1-9]() |
| `opt.py` | LayerNorm Block (No MLP Module) | `fc1`, activation, and `fc2` sit directly on block; optional post-ln [encyclopedia/entries/opt.py:1-33]() |
| `bitnet.py` | Ternary-Weight Quantized Transformer | Quantized projections (`AutoBitLinear`), intermediate sub-norms (`attn_sub_norm`, `ffn_sub_norm`), squared ReLU [encyclopedia/entries/bitnet.py:1-76]() |
| `qwen3_5_text.py` | Gated DeltaNet / Attention Hybrid | Interleaved linear attention and full attention blocks, output-gated heads, gain norm [encyclopedia/entries/qwen3_5_text.py:1-109]() |
| `afmoe.py` | Sandwich MoE Block | Post-attention/post-mlp norms, sigmoid-routed mixture with shared experts, dense first blocks [encyclopedia/entries/afmoe.py:1-83]() |
| `zaya.py` | Scaled Residual Additions | Per-channel scaling/biasing at every residual add, convolutional q/k, MoE with skip class [encyclopedia/entries/zaya.py:1-69]() |

Sources: `encyclopedia/entries/opt.py:1-25`, `encyclopedia/entries/llama.py:1-31`, `encyclopedia/entries/bitnet.py:1-20`, `encyclopedia/entries/qwen3_5_text.py:1-67`, `encyclopedia/entries/afmoe.py:1-29`, `encyclopedia/entries/zaya.py:1-28`

---

# Page: Documentation and Project Infrastructure

# Documentation and Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-docs.yml](.github/workflows/build-docs.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [nnterp_logo.png](nnterp_logo.png)
- [pyproject.toml](pyproject.toml)
- [site/README.md](site/README.md)
- [site/docs/about/index.md](site/docs/about/index.md)
- [site/docs/assets/encyclopedia.svg](site/docs/assets/encyclopedia.svg)
- [site/docs/assets/logo.png](site/docs/assets/logo.png)
- [site/docs/assets/nnsight.svg](site/docs/assets/nnsight.svg)
- [site/docs/getting-started/index.md](site/docs/getting-started/index.md)
- [site/docs/index.md](site/docs/index.md)
- [site/docs/javascripts/extra.js](site/docs/javascripts/extra.js)
- [site/docs/llms.txt](site/docs/llms.txt)
- [site/docs/stylesheets/extra.css](site/docs/stylesheets/extra.css)
- [site/hooks/markdown_pages.py](site/hooks/markdown_pages.py)
- [site/mkdocs.yml](site/mkdocs.yml)
- [site/overrides/main.html](site/overrides/main.html)

</details>



This page provides a high-level overview of the documentation sources, the MkDocs site, continuous integration (CI) workflows, and the release process for `nnterp`. Detailed information for each of these topics can be found in their respective child pages.

## Docs Site Overview

The `nnterp` documentation is built using [MkDocs](https://www.mkdocs.org/) with the Material for MkDocs theme. The site serves as the primary source of information for users and developers, covering installation, usage guides, tutorials, and API references. It also integrates a dynamically generated Model Encyclopedia.

The documentation source files are primarily located in the `site/docs/` directory [site/mkdocs.yml:6-6](). The MkDocs configuration file, `site/mkdocs.yml`, defines the site structure, theme settings, and plugins [site/mkdocs.yml:1-110](). Customizations to the theme and additional JavaScript/CSS are applied through `site/overrides/main.html`, `site/docs/javascripts/extra.js`, and `site/docs/stylesheets/extra.css` [site/mkdocs.yml:16-16]().

The site includes:
*   **Guides**: Found in `site/docs/guide/` [site/mkdocs.yml:115-134]().
*   **Tutorials**: Located in `site/docs/tutorials/` [site/mkdocs.yml:135-147]().
*   **vLLM-specific documentation**: In `site/docs/vllm/` [site/mkdocs.yml:148-151]().
*   **Developer documentation**: Under `site/docs/developing/` [site/mkdocs.yml:152-166]().
*   **API Reference**: Dynamically generated and located under `site/docs/documentation/` [site/mkdocs.yml:168-194]().
*   **Model Encyclopedia**: A separate static site built into `site/build/encyclopedia/` [site/.gitignore:27-28]() and served alongside the main documentation.

For details on how the documentation site is built and configured, see [Docs Site Build](#7.1).

Sources: [site/mkdocs.yml:1-194](), [site/docs/javascripts/extra.js:1-73](), [site/docs/stylesheets/extra.css:1-250](), [site/.gitignore:27-28]()

### Documentation Site Structure

```mermaid
graph TD
    A[nnterp Documentation Site] --> B(MkDocs Configuration: site/mkdocs.yml)
    A --> C(Documentation Content: site/docs/)
    A --> D(Theme Overrides: site/overrides/)
    A --> E(Custom Assets: site/docs/assets/)
    A --> F(Hooks: site/hooks/)
    A --> G(Generated API Reference)
    A --> H(Model Encyclopedia)

    C --> C1(Guides: site/docs/guide/)
    C --> C2(Tutorials: site/docs/tutorials/)
    C --> C3(vLLM: site/docs/vllm/)
    C --> C4(Developing: site/docs/developing/)
    C --> C5(Reference: site/docs/reference/)
    C --> C6(Homepage: site/docs/index.md)

    F --> F1(markdown_pages.py)
    F --> F2(gen_reference.py)

    G --> G1(components/)
    G --> G2(families/)
    G --> G3(nnterp/)

    H --> H1(encyclopedia/site/)

    B -- "Defines structure, theme, plugins" --> A
    C -- "Provides Markdown content" --> A
    D -- "Customizes Material theme" --> A
    E -- "Logos, images" --> A
    F -- "Automates content generation" --> A
    G -- "Generated by mkdocstrings" --> A
    H -- "Built separately, integrated" --> A
```
Sources: [site/mkdocs.yml:1-194](), [site/docs/index.md:1-264](), [site/docs/javascripts/extra.js:1-73](), [site/docs/stylesheets/extra.css:1-250]()

## CI Workflows

The project utilizes GitHub Actions for continuous integration, specifically for building and deploying the documentation site. The `build-docs.yml` workflow [/.github/workflows/build-docs.yml:1-79]() is triggered on pushes to specific branches (`site`, `v2.0.0`) that modify documentation-related files, or manually via `workflow_dispatch` [/.github/workflows/build-docs.yml:4-15]().

This workflow performs the following key steps:
1.  **Checkout**: Fetches the repository content [/.github/workflows/build-docs.yml:29-32]().
2.  **Setup Python**: Configures a Python environment [/.github/workflows/build-docs.yml:34-37]().
3.  **Install dependencies**: Installs `nnterp` and its documentation-specific dependencies (e.g., `mkdocs`, `mkdocstrings`) using `pip install -e ".[docs]"` [/.github/workflows/build-docs.yml:49-51](). This is crucial because `mkdocstrings` imports `nnterp` to generate API documentation.
4.  **Build documentation**: Executes `mkdocs build --strict -f site/mkdocs.yml` to generate the static site [/.github/workflows/build-docs.yml:53-55]().
5.  **Add Encyclopedia**: Copies the pre-built Model Encyclopedia from `encyclopedia/site/` into the `site/build/encyclopedia/` directory of the generated documentation [/.github/workflows/build-docs.yml:57-61]().
6.  **Upload artifact**: Uploads the built documentation as an artifact for deployment [/.github/workflows/build-docs.yml:66-69]().

A subsequent `deploy` job then publishes this artifact to GitHub Pages [/.github/workflows/build-docs.yml:71-79]().

Sources: [/.github/workflows/build-docs.yml:1-79](), [pyproject.toml:33-33]()

## Release Process

The `nnterp` project uses `setuptools_scm` for version management [pyproject.toml:2-2](). This tool automatically determines the package version from Git tags, ensuring that releases are consistently versioned.

The package is published to PyPI, and the `pyproject.toml` file defines project metadata, dependencies, and optional dependencies [pyproject.toml:7-33](). Optional dependencies include `models` for tokenizers, `vllm` for vLLM support, `test` for the test suite, `encyclopedia` for the encyclopedia generator, and `docs` for the documentation site build [pyproject.toml:24-33]().

The `README.md` provides a quick overview, installation instructions, and links to the documentation and PyPI [README.md:1-132]().

For more details on versioning, PyPI publishing, and contributing, see [Release and Contribution Workflow](#7.3).

Sources: [pyproject.toml:2-33](), [README.md:1-132]()

## Guides and Tutorials Content

The `nnterp` documentation includes a comprehensive set of guides and tutorials designed to help users understand and effectively use the library. These are organized into distinct sections within the `site/docs/` directory.

*   **Guides (`site/docs/guide/`)**: These pages cover core concepts and features of `nnterp`, such as loading models, understanding standardized names and values, handling availability, and using various methods [site/mkdocs.yml:115-134]().
*   **Tutorials (`site/docs/tutorials/`)**: These provide practical, step-by-step examples for common interpretability tasks, including logit lens, attention patterns, ablation, and steering [site/mkdocs.yml:135-147]().
*   **vLLM (`site/docs/vllm/`)**: This section is dedicated to using `nnterp` with vLLM, detailing loading procedures, unavailable values, and supported families [site/mkdocs.yml:148-151]().
*   **Developing (`site/docs/developing/`)**: Aimed at contributors, this section explains how to add new families, override values, find source operations, and covers internal architecture details [site/mkdocs.yml:152-166]().

The `llms.txt` file [site/docs/llms.txt:1-111]() provides a structured list of all documentation pages, including their Markdown and HTML links, which can be useful for LLM agents or for quick navigation.

For a detailed map of the content and how to contribute, see [Guides and Tutorials Content](#7.2).

Sources: [site/mkdocs.yml:115-166](), [site/docs/llms.txt:1-111]()

---

# Page: Docs Site Build

# Docs Site Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [docs/developing/index.md](docs/developing/index.md)
- [docs/developing/releasing.md](docs/developing/releasing.md)
- [docs/usage/index.md](docs/usage/index.md)
- [docs/usage/vocabulary.md](docs/usage/vocabulary.md)
- [nnterp/__init__.py](nnterp/__init__.py)
- [site/AGENTS.md](site/AGENTS.md)
- [site/CLAUDE.md](site/CLAUDE.md)
- [site/WRITING.md](site/WRITING.md)
- [site/docs/about/index.md](site/docs/about/index.md)
- [site/docs/assets/logo.png](site/docs/assets/logo.png)
- [site/docs/assets/nnsight.svg](site/docs/assets/nnsight.svg)
- [site/docs/getting-started/index.md](site/docs/getting-started/index.md)
- [site/docs/index.md](site/docs/index.md)
- [site/docs/javascripts/extra.js](site/docs/javascripts/extra.js)
- [site/docs/llms.txt](site/docs/llms.txt)
- [site/docs/stylesheets/extra.css](site/docs/stylesheets/extra.css)
- [site/gen_reference.py](site/gen_reference.py)
- [site/mkdocs.yml](site/mkdocs.yml)

</details>



This page details the technical implementation and operational flow of the `nnterp` documentation site. It covers the `MkDocs` configuration (`site/mkdocs.yml`), the programmatic API reference generator (`site/gen_reference.py`), markdown page hooks (`hooks/markdown_pages.py`), agent context artifacts (`site/docs/llms.txt`), theme overrides, and the documentation build pipeline.

---

## 1. MkDocs Configuration and Theme Architecture

The documentation site is powered by MkDocs using the `material` theme with customized palettes, single-row navigation header injections, and specialized markdown extensions.

```mermaid
graph TD
    A["site/mkdocs.yml"] --> B["Theme Engine (Material)"]
    B --> C["Custom CSS: extra.css"]
    B --> D["Custom JS: extra.js"]
    A --> E["Plugins: mkdocstrings, search, autorefs"]
    A --> F["Markdown Extensions: superfences, tabbed, attr_list"]
    
    classDef default stroke:#000,fill:none;
```
*Figure 1: MkDocs configuration architecture linking site configuration to the Material theme, custom assets, and plugins.*

Sources: [site/mkdocs.yml:1-196](), [site/docs/stylesheets/extra.css:1-250](), [site/docs/javascripts/extra.js:1-88]()

The theme configuration in `site/mkdocs.yml` defines dual color schemes (default light mode and slate dark mode) utilizing custom primary/accent CSS variables [site/mkdocs.yml:14-36](). Navigation features such as `navigation.instant`, `navigation.tabs`, and `content.code.copy` are enabled [site/mkdocs.yml:37-55]().

The single-row navbar and custom header injections are managed dynamically via [site/docs/javascripts/extra.js:1-88](), which inserts top-level navigation links (`Getting Started`, `Guide`, `Tutorials`, `vLLM`, `Developing`, `Documentation`, `About`) directly into the `.md-header__inner` DOM alongside brand logos and the model encyclopedia entry point [site/docs/javascripts/extra.js:1-46](). Corresponding visual offsets, padding, and layout overrides are styled in [site/docs/stylesheets/extra.css:1-250]().

---

## 2. Automated API Reference Generation

To keep the `nnterp` package documentation synchronized with the source tree, `site/gen_reference.py` programmatically inspects the `nnterp` library package, generates individual Markdown pages using `mkdocstrings` directives, and updates the MkDocs navigation block.

```mermaid
sequenceDiagram
    participant Script as site/gen_reference.py
    participant Src as nnterp/ (Package)
    participant Out as site/docs/documentation/
    participant Config as site/mkdocs.yml

    Script->>Src: modules(PACKAGE) walk package tree
    Src--co->Script: Return modules & packages
    Script->>Out: Re-create documentation directory
    loop For each module
        Script->>Out: Write .md page with ::: module.name
    end
    Script->>Config: Read mkdocs.yml and parse reference nav markers
    Script->>Config: Inject auto-generated nav tree block
    Config--co->Script: Updated mkdocs.yml
```
*Figure 2: Data flow for programmatic API documentation generation via `gen_reference.py`.*

Sources: [site/gen_reference.py:1-101]()

### Key Functions and Data Flow in `gen_reference.py`
- `modules(package: Path)`: Recursively yields dotted module names and package status flags, skipping private items (starting with `_`) and test packages [site/gen_reference.py:36-46]().
- `page_path(name: str, is_package: bool)`: Maps package namespace parts to file paths under `site/docs/documentation/` [site/gen_reference.py:48-50]().
- Navigation Injection: Reads `site/mkdocs.yml`, searches for the boundary markers `  # --- reference nav: generated by gen_reference.py, do not edit by hand ---` and `  # --- end reference nav ---`, and splices the generated navigation subtree directly into the configuration file [site/gen_reference.py:23-24, 93-96]().

---

## 3. Content Hooks and Markdown Processing

MkDocs build hooks intercept the build lifecycle to transform or validate markdown contents.

- `hooks/markdown_pages.py`: Registered under the `hooks` section of [site/mkdocs.yml:57-58](), this hook coordinates post-processing of markdown pages during compilation.

Sources: [site/mkdocs.yml:57-58]()

---

## 4. Agent Integration and LLM Context (`llms.txt`)

To support AI coding agents and LLMs interacting with the codebase, `nnterp` exposes structured indexes of all documentation pages.

```mermaid
graph LR
    A["site/docs/llms.txt"] -->|Indexes| B["Guide Pages"]
    A -->|Indexes| C["Tutorials Pages"]
    A -->|Indexes| D["Developing Pages"]
    A -->|Links to| E["llms-full.txt"]
    
    classDef default stroke:#000,fill:none;
```
*Figure 3: Relationship between `llms.txt` routing structure and individual markdown documentation files.*

Sources: [site/docs/llms.txt:1-111]()

`site/docs/llms.txt` lists absolute URLs pointing to every markdown source file in the documentation site [site/docs/llms.txt:31-111](). It also outlines agent setup procedures for tools like Claude Code and OpenAI Codex via external skills packages [site/docs/llms.txt:12-30]().

---

## 5. Build and Deployment Pipeline

The documentation build process compiles the Markdown source files and static assets into a standalone HTML distribution.

- **Output Directory**: Configured via `site_dir: build` in [site/mkdocs.yml:7]().
- **Build Execution**: Typically run locally via `mkdocs build` or executed as part of CI workflows. It relies on the installed plugins (`mkdocstrings`, `search`, `autorefs`) to resolve code references, cross-link Python objects, and build the full-text search index.

Sources: [site/mkdocs.yml:1-8]()

---

# Page: Guides and Tutorials Content

# Guides and Tutorials Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/patterns/image-pathway.md](docs/patterns/image-pathway.md)
- [docs/patterns/index.md](docs/patterns/index.md)
- [docs/usage/generation.md](docs/usage/generation.md)
- [site/docs/developing/index.md](site/docs/developing/index.md)
- [site/docs/guide/architectures/vision-language.md](site/docs/guide/architectures/vision-language.md)
- [site/docs/guide/generation.md](site/docs/guide/generation.md)
- [site/docs/guide/index.md](site/docs/guide/index.md)
- [site/docs/guide/methods.md](site/docs/guide/methods.md)
- [site/docs/guide/remote.md](site/docs/guide/remote.md)
- [site/docs/tutorials/ablation.md](site/docs/tutorials/ablation.md)
- [site/docs/tutorials/activation-patching.md](site/docs/tutorials/activation-patching.md)
- [site/docs/tutorials/attention-patterns.md](site/docs/tutorials/attention-patterns.md)
- [site/docs/tutorials/contribution-decomposition.md](site/docs/tutorials/contribution-decomposition.md)
- [site/docs/tutorials/cross-family-sweep.md](site/docs/tutorials/cross-family-sweep.md)
- [site/docs/tutorials/delta-net-state.md](site/docs/tutorials/delta-net-state.md)
- [site/docs/tutorials/expert-ablation.md](site/docs/tutorials/expert-ablation.md)
- [site/docs/tutorials/image-pathway.md](site/docs/tutorials/image-pathway.md)
- [site/docs/tutorials/index.md](site/docs/tutorials/index.md)
- [site/docs/tutorials/logit-lens.md](site/docs/tutorials/logit-lens.md)
- [site/docs/tutorials/probing.md](site/docs/tutorials/probing.md)
- [site/docs/tutorials/steering.md](site/docs/tutorials/steering.md)

</details>



## Purpose and Scope
This document maps the user documentation structure in the `nnterp` codebase, covering the MkDocs documentation site sources under `site/docs/guide/`, `site/docs/tutorials/`, `site/docs/developing/`, and the legacy `docs/` tree. It details the conceptual breakdown, data flow, and code patterns exposed across methods, architecture-specific guides, mechanistic interpretability tutorials, and developer workflows.

---

## 1. User Guides (`site/docs/guide/`)
The user guides provide conceptual and API-level documentation for core capabilities of `StandardizedTransformer` [site/docs/guide/methods.md:3](), including model methods, generation handling [site/docs/guide/generation.md:3](), remote execution [site/docs/guide/remote.md:3](), and multi-modal vision-language integration [site/docs/guide/architectures/vision-language.md:3]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["TransformResidualStream"] --> B["SteerGeneration"]
    C["ProjectToVocabulary"] --> D["VisionLanguageMasking"]
    end

    subgraph "CodeEntitySpace"
    E["StandardizedTransformer.skip_layers()"] --> F["StandardizedTransformer.steer()"]
    G["StandardizedTransformer.project_on_vocab()"] --> H["StandardizedTransformer.vision.image_token_mask"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: `site/docs/guide/methods.md:1-114`, `site/docs/guide/generation.md:1-63`, `site/docs/guide/remote.md:1-53`, `site/docs/guide/architectures/vision-language.md:1-99`

### Methods and Interventions
Core methods operating on standard values include `skip_layers`, `steer`, `project_on_vocab`, `get_topk_closest_tokens`, and `probs_to_dict` [site/docs/guide/methods.md:3-100]. 
- `skip_layers(start, end)` bypasses submodules by handing the input of block `start` directly to block `end + 1` [site/docs/guide/methods.md:28].
- `steer(layer, vector, factor)` performs activation addition in-place on `layer_output` [site/docs/guide/methods.md:46].
- `project_on_vocab(tensor)` maps hidden states through final norms, unembedding heads, and family-specific post-processing (such as soft-capping on Gemma or logit scaling on Cohere) [site/docs/guide/methods.md:70-84].

Sources: `site/docs/guide/methods.md:1-114`

### Generation and Iteration
During generation via `model.generate(prompt, max_new_tokens=N)`, every standard value is served once per forward call (`[batch, prompt_len, ...]` for prompt processing and `[batch, 1, ...]` for decode steps) [docs/usage/generation.md:13-17, site/docs/guide/generation.md:3]. Iteration over decode steps uses `tracer.iter[:N]` [site/docs/tutorials/steering.md:50], while `tracer.result` captures generated token IDs [docs/usage/generation.md:35].

Sources: `site/docs/guide/generation.md:1-62`, `docs/usage/generation.md:1-121`

### Remote Execution
Setting `remote=True` on `StandardizedTransformer.trace()` dispatches requests to an NDIF/nnsight remote server hosting a standard `TransformersModel` [site/docs/guide/remote.md:3-10]. Envoy trees and descriptors are serialized by reference, requiring `nnterp` to be installed on the remote instance at matching versions [site/docs/guide/remote.md:3-32]. A local dry-run mode (`remote="local"`) verifies serialization and envoy resolution without a backend server [site/docs/guide/remote.md:34-48].

Sources: `site/docs/guide/remote.md:1-53`

### Vision-Language Integration
Multi-modal tasks load with `task="image-text-to-text"` [site/docs/guide/architectures/vision-language.md:3]. The vision tower extracts visual features mapped via `model.projector`, and `model.vision.image_token_mask` delineates text versus image tokens within the sequence embedding tensor [site/docs/guide/architectures/vision-language.md:3-32].

Sources: `site/docs/guide/architectures/vision-language.md:1-101`

---

## 2. Tutorials and Practical Recipes (`site/docs/tutorials/`)
Tutorials provide end-to-end recipes for mechanistic interpretability experiments using standard values.

```mermaid
graph TD
    subgraph "InterpretabilityTask"
    I["ExpertAblationGrid"] --> J["AttentionPatternAnalysis"]
    K["LogitLensProbing"] --> L["DeltaNetStatePatching"]
    end

    subgraph "CodeEntitySpace"
    M["StandardizedTransformer.layers[i].mlp.expert_weights"] --> N["StandardizedTransformer.layers[i].self_attn.attention_probabilities"]
    O["StandardizedTransformer.project_on_vocab()"] --> P["StandardizedTransformer.layers[i].linear_attn.state_input"]
    end

    I --> M
    J --> N
    K --> O
    L --> P
```
Sources: `site/docs/tutorials/expert-ablation.md:1-81`, `site/docs/tutorials/attention-patterns.md:1-73`, `site/docs/tutorials/logit-lens.md:1-54`, `site/docs/tutorials/delta-net-state.md:1-113`

### Attention Patterns and Ablations
- **Attention Patterns**: Accessing `self_attn.attention_probabilities` (`[batch, num_heads, query, key]`) requires loading models with `attn_implementation="eager"` [site/docs/tutorials/attention-patterns.md:5].
- **Component Ablation**: Zeroing `attention_output`, `mlp_output`, or specific heads within `attention_head_outputs` executes sublayer ablations across families [site/docs/tutorials/ablation.md:5-29].
- **Expert Ablation**: Mixture of Experts (MoE) architectures expose routing tensors `expert_indices` and `expert_weights` (`[batch, seq, top_k]`), enabling zero-ablation sweeps over routed experts without re-running routers [site/docs/tutorials/expert-ablation.md:3-33].

Sources: `site/docs/tutorials/attention-patterns.md:1-73`, `site/docs/tutorials/ablation.md:1-84`, `site/docs/tutorials/expert-ablation.md:1-81`

### State-Space Models and Hybrid Architectures
Recurrent and hybrid architectures (such as Mamba, Mamba-2, and Gated DeltaNet) expose states via `state_input`, `state_output`, and `states` [site/docs/tutorials/delta-net-state.md:3-67]. Materializing per-token states (`states`) requires switching to token-by-token kernels via `nnterp.route_kernels(model.family, "torch")` before tracing [site/docs/tutorials/delta-net-state.md:61-62].

Sources: `site/docs/tutorials/delta-net-state.md:1-113`, `site/docs/tutorials/cross-family-sweep.md:1-85`

---

## 3. vLLM Documentation and Engine Guides (`vllm/`)
The vLLM documentation subtree covers `StandardizedVLLM` engine wrappers, mapping optimized serving execution graphs to the standard vocabulary.
- **Prefill vs. Decode Shapes**: Adapts sequence-parallel and paged attention memory layouts to standard tensor dimensions.
- **Unavailable Values**: Highlights values incompatible with vLLM's fused flash-attention execution kernels (e.g., raw attention probability matrices).

Sources: `site/docs/guide/remote.md:1-53`, `site/docs/guide/generation.md:1-62`

---

## 4. Development and Contribution Guidelines (`developing/`)
The `developing/` directory details the internal architecture of `nnterp` for contributors.
- **Registry and Dispatch**: Explains how `families.lookup()` resolves model configurations to concrete family modules.
- **Adding Families**: Guidelines on defining custom envoy classes, mapping source operations, and managing `transformers` library compatibility.
- **Test Suites**: Requirements for family test contracts, conftest fixtures, and registry validation tests.

Sources: `site/docs/guide/methods.md:1-114`, `site/docs/tutorials/cross-family-sweep.md:1-85`

---

## 5. Legacy Documentation Tree (`docs/`)
The older `docs/` tree houses foundational usage patterns and architecture breakdowns predating the MkDocs migration.
- **Root Values & Residual Stream**: Documentation regarding model-level inputs (`input_ids`, `token_embeddings`) and residual stream identity invariants (`layer_input`, `layer_output`).
- **Pattern Implementations**: Legacy markdown notebooks and pattern scripts covering activation patching, probing, and contribution decomposition.

Sources: `docs/usage/generation.md:1-121`

---

# Page: Release and Contribution Workflow

# Release and Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [docs/developing/gotchas.md](docs/developing/gotchas.md)
- [docs/developing/index.md](docs/developing/index.md)
- [docs/developing/releasing.md](docs/developing/releasing.md)
- [docs/usage/index.md](docs/usage/index.md)
- [docs/usage/vocabulary.md](docs/usage/vocabulary.md)
- [nnterp/__init__.py](nnterp/__init__.py)
- [nnterp/py.typed](nnterp/py.typed)
- [site/docs/developing/contributing.md](site/docs/developing/contributing.md)
- [site/docs/developing/internals/architecture.md](site/docs/developing/internals/architecture.md)
- [site/docs/developing/internals/descriptors.md](site/docs/developing/internals/descriptors.md)
- [site/docs/developing/internals/recurrent-mixers.md](site/docs/developing/internals/recurrent-mixers.md)
- [site/docs/developing/internals/vision.md](site/docs/developing/internals/vision.md)
- [site/docs/developing/testing.md](site/docs/developing/testing.md)
- [site/docs/developing/transformers-compatibility.md](site/docs/developing/transformers-compatibility.md)
- [site/gen_reference.py](site/gen_reference.py)

</details>



## Purpose and Scope
This page details the release mechanics, versioning strategy, PyPI deployment pipeline via trusted publishing, contribution workflow, house style rules, and critical contributor gotchas for `nnterp`. It serves as the definitive reference for maintaining and contributing to the codebase.

Sources: `[docs/developing/releasing.md:1-7]`, `[site/docs/developing/contributing.md:1-4]`

---

## 1. Versioning with setuptools-scm

`nnterp` avoids hardcoding version strings in the source tree. Versioning is entirely dynamic, derived automatically from Git tags via `setuptools-scm` as declared in `pyproject.toml`. 

When a commit is tagged (e.g., `v2.0.0` or `v2.0.0rc1`), `setuptools-scm` builds the exact version. Untagged commits resolve to developmental versions like `1.3.1.devN+g<sha>`, which PyPI rejects. At runtime, `nnterp/__init__.py` attempts to retrieve the installed distribution version through `importlib.metadata.version("nnterp")`, falling back to `"0.0.0"` in uninstalled source trees.

```python
from importlib.metadata import PackageNotFoundError, version as _version

try:
    __version__ = _version("nnterp")
except PackageNotFoundError:
    __version__ = "0.0.0"
```

Sources: `[nnterp/__init__.py:31-36]`, `[docs/developing/releasing.md:21-29]`

---

## 2. PyPI Trusted Publishing and Release Pipeline

Releases are fully automated through GitHub Actions via the workflow defined in `.github/workflows/publish.yml`. No manual API tokens or rotating credentials are required because the pipeline uses PyPI Trusted Publishing with OIDC identity minting.

Title: Release Pipeline Architecture
```mermaid
graph TD
    Tag["Git Tag v2.0.0"] --> Workflow["Publish to PyPI Workflow .github/workflows/publish.yml"]
    Workflow --> BuildJob["job: build"]
    BuildJob -->|python -m build| SdistWheel["sdist and wheel packages"]
    SdistWheel -->|twine check| TwineValid["Validated Distribution"]
    TwineValid --> PublishJob["job: publish (environment: pypi)"]
    PublishJob -->|OIDC Token Exchange| PyPI["PyPI Registry (https://pypi.org/p/nnterp)"]
```
Sources: `[.github/workflows/publish.yml:1-70]`, `[docs/developing/releasing.md:11-40]`

The workflow consists of two primary jobs:
1. `build`: Checks out code with full history (`fetch-depth: 0`), sets up Python 3.12, builds sdist and wheel using `python -m build`, runs `twine check`, and verifies that the installed wheel correctly exposes `nnterp/families` and `nnterp/components`.
2. `publish`: Triggered exclusively on published GitHub releases. It requires the `pypi` GitHub environment and utilizes `pypa/gh-action-pypi-publish` with `id-token: write` permissions for short-lived token generation.

Sources: `[.github/workflows/publish.yml:15-70]`, `[docs/developing/releasing.md:11-19]`

---

## 3. Changelog and Release Management

Release notes are managed directly through GitHub Releases corresponding to git tags. Before cutting a release, maintainers ensure that:
1. All tests in `tests/` pass cleanly in offline mode (`HF_HUB_OFFLINE=1`).
2. The documentation and encyclopedia assets are rebuilt if any core values or families changed.
3. The workflow is test-run via `workflow_dispatch` without publishing to confirm clean packaging.

Sources: `[docs/developing/releasing.md:49-57]`, `[site/docs/developing/testing.md:1-13]`

---

## 4. Contribution Workflow and House Style

Contributions follow a strict workflow and house style to ensure consistency across the 160+ model families and component descriptors.

Title: Contribution Validation Workflow
```mermaid
graph TD
    Dev["Developer Branch off main"] --> Edit["Add/Modify Family or Component"]
    Edit --> RunSingle["Run pytest tests/families/test_<model>.py"]
    RunSingle --> RunSuite["Run FamilySuite in tests/families/suite.py"]
    RunSuite --> RegistryCheck["Run tests/test_registry.py"]
    RegistrySupport["model.support() check"] --> PR["Pull Request"]
```
Sources: `[site/docs/developing/contributing.md:63-81]`, `[site/docs/developing/testing.md:1-15]`

### House Style Rules
- **Present Tense**: Documentation and docstrings describe current behavior. No "used to", issue numbers, or TODO comments in prose.
- **Explanatory Comments**: Code comments explain *why* a constraint exists (such as avoiding a specific failure mode), never paraphrasing the code line itself.
- **Value Annotations**: Every value uses a layout annotation like `-> Residual` or `-> Pattern`, never an inline `Float[Tensor, ...]`.
- **Availability Predicates**: Every value inside a forward defines an `unavailable=` predicate (`needs_eager`, `interface_reason`, etc.) so `support()` accurately reflects feature availability before execution.
- **Commit Messages**: Formatted as `area: lowercase imperative summary` with an explanatory body.

Sources: `[site/docs/developing/contributing.md:50-81]`, `[site/docs/developing/testing.md:1-30]`

---

## 5. Contributor Gotchas and Constraints

Contributors must be aware of several architectural constraints and failure modes:
- **Import Isolation**: Family modules must import their respective transformers modeling classes *only* at the top of the family module file, never inside `nnterp/components/` or `nnterp/standardized.py`. This ensures `import nnterp` loads zero heavy modeling code.
- **Kernel Routing**: Tests or utilities that route kernels (e.g., `route_kernels`) must restore `"default"` routing in a `finally` block, as kernel routing is process-wide.
- **Attribute Errors**: Availability check predicates must never let `AttributeError` escape unhandled; they must be wrapped as `RuntimeError` so nnsight's `Envoy.__getattr__` does not misinterpret them as missing attributes.
- **Test Helpers**: `tests/families/suite.py` is imported under the bare module name `suite`; no other test utility may reuse this name.

Sources: `[site/docs/developing/contributing.md:56-77]`, `[site/docs/developing/testing.md:10-15]`, `[site/docs/developing/internals/descriptors.md:74-75]`

---

# Page: Glossary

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