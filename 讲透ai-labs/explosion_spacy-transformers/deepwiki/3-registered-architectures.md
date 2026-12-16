<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-transformers · page 3 Registered Architectures · fetched 2026-11-19 -->

# Registered Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.cfg](setup.cfg)
- [spacy_transformers/architectures.py](spacy_transformers/architectures.py)
- [spacy_transformers/layers/_util.py](spacy_transformers/layers/_util.py)
- [spacy_transformers/tests/test_tok2vectransformer.py](spacy_transformers/tests/test_tok2vectransformer.py)

</details>



This page lists and describes every architecture registered under the `spacy_architectures` entry point group by spacy-transformers. These are the names you use in `@architectures` fields inside spaCy config files. For details on the internal `TransformerModel` Thinc layer that underlies most of these architectures, see [TransformerModel Architectures](#3.1). For the full parameter documentation of `Tok2VecTransformer` and `TransformerListener`, see [Tok2VecTransformer Architectures](#3.2). For the pipeline components that consume these architectures at runtime, see [Pipeline Components](#2).

---

## Architecture Registry

All seven architectures are declared in [setup.cfg:70-77]() and implemented in [spacy_transformers/architectures.py]().

| Registered Name | Entry Point Function | Output Type |
|---|---|---|
| `spacy-transformers.TransformerListener.v1` | `transformer_listener_tok2vec_v1` | `List[Floats2d]` |
| `spacy-transformers.Tok2VecTransformer.v1` | `transformer_tok2vec_v1` | `List[Floats2d]` |
| `spacy-transformers.Tok2VecTransformer.v2` | `transformer_tok2vec_v2` | `List[Floats2d]` |
| `spacy-transformers.Tok2VecTransformer.v3` | `transformer_tok2vec_v3` | `List[Floats2d]` |
| `spacy-transformers.TransformerModel.v1` | `create_TransformerModel_v1` | `FullTransformerBatch` |
| `spacy-transformers.TransformerModel.v2` | `create_TransformerModel_v2` | `FullTransformerBatch` |
| `spacy-transformers.TransformerModel.v3` | `create_TransformerModel_v3` | `FullTransformerBatch` |

Sources: [setup.cfg:70-77](), [spacy_transformers/architectures.py:1-10]()

---

## Architecture Families

There are three distinct families of architectures. Each serves a different role in the pipeline graph.

**Architecture Families Overview**

```mermaid
graph TD
    A["spacy-transformers.TransformerModel.v1/v2/v3"]
    B["spacy-transformers.Tok2VecTransformer.v1/v2/v3"]
    C["spacy-transformers.TransformerListener.v1"]

    A -->|"output: FullTransformerBatch"| D["Transformer pipeline component\n(stores annotations on Doc)"]
    B -->|"output: List[Floats2d]"| E["spaCy task component\n(tagger, parser, ner, ...)"]
    C -->|"output: List[Floats2d]"| E

    D -->|"broadcasts via listener_map"| C
```

Sources: [spacy_transformers/architectures.py:1-244]()

---

## Choosing an Architecture

The three families correspond to three usage patterns:

| Scenario | Architecture to use |
|---|---|
| Shared transformer weights across multiple task components (multi-task learning) | `TransformerModel.v*` in the `Transformer` component + `TransformerListener.v1` in each task component |
| Single task component with a private transformer (no weight sharing) | `Tok2VecTransformer.v*` directly in the task component's `tok2vec` sublayer |
| Low-level: need raw `FullTransformerBatch` access in a custom pipeline | `TransformerModel.v*` directly |

**Decision flowchart**

```mermaid
flowchart TD
    Q1{"Multiple task components\nsharing one transformer?"}
    Q1 -->|"Yes"| A1["Use TransformerModel.v* inside\nthe Transformer component\n+ TransformerListener.v1 per task"]
    Q1 -->|"No"| Q2{"Need raw FullTransformerBatch\noutput for custom logic?"}
    Q2 -->|"Yes"| A2["Use TransformerModel.v*\ndirectly"]
    Q2 -->|"No"| A3["Use Tok2VecTransformer.v*\nas the tok2vec sublayer"]
```

Sources: [spacy_transformers/architectures.py:12-176]()

---

## Versioning Scheme

Each family has up to three versions. Versions add parameters incrementally; they do not remove or rename existing ones.

**Parameter progression across versions**

```mermaid
graph LR
    subgraph "TransformerModel"
        TM1["v1\nname\nget_spans\ntokenizer_config"]
        TM2["v2\n+ transformer_config"]
        TM3["v3\n+ mixed_precision\n+ grad_scaler_config"]
        TM1 --> TM2 --> TM3
    end

    subgraph "Tok2VecTransformer"
        TV1["v1\nname\nget_spans\ntokenizer_config\npooling\ngrad_factor"]
        TV2["v2\n+ transformer_config"]
        TV3["v3\n+ mixed_precision\n+ grad_scaler_config"]
        TV1 --> TV2 --> TV3
    end

    subgraph "TransformerListener"
        TL1["v1\npooling\ngrad_factor\nupstream"]
    end
```

Always prefer the highest-numbered version unless you need to load a model trained with an older version.

Sources: [spacy_transformers/architectures.py:47-243]()

---

## `TransformerListener.v1`

**Registered name:** `spacy-transformers.TransformerListener.v1`  
**Function:** `transformer_listener_tok2vec_v1` ([spacy_transformers/architectures.py:12-44]())  
**Input:** `List[Doc]` — **Output:** `List[Floats2d]`

This architecture does **not** own a transformer. It subscribes to an upstream `Transformer` pipeline component and receives pre-computed `FullTransformerBatch` data during both forward and backward passes. It is the standard choice for multi-task learning configurations.

Internally it chains two layers:

```mermaid
graph LR
    docs["List[Doc]"]
    docs --> TL["TransformerListener\n(upstream_name=upstream)"]
    TL -->|"FullTransformerBatch"| T2A["trfs2arrays\n(pooling, grad_factor)"]
    T2A --> out["List[Floats2d]"]
```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `pooling` | `Model[Ragged, Floats2d]` | required | Reduction layer (e.g. `reduce_mean`) for wordpiece → token vectors |
| `grad_factor` | `float` | `1.0` | Gradient rescaling factor; `0.0` freezes transformer weights for this component |
| `upstream` | `str` | `"*"` | Name of the upstream `Transformer` component, or `"*"` to match any |

The constructed model stores a `"listener"` ref on the `model` object, pointing to the raw `TransformerListener` layer, so downstream code can access it for registration.

Sources: [spacy_transformers/architectures.py:12-44]()

---

## `Tok2VecTransformer.v1 / v2 / v3`

**Registered names:** `spacy-transformers.Tok2VecTransformer.v1`, `.v2`, `.v3`  
**Functions:** `transformer_tok2vec_v1`, `transformer_tok2vec_v2`, `transformer_tok2vec_v3` ([spacy_transformers/architectures.py:47-176]())  
**Input:** `List[Doc]` — **Output:** `List[Floats2d]`

These architectures embed a complete `TransformerModel` layer inside the task component. The transformer is private to that component — its weights are not shared and it does not write annotations to `Doc` objects. Useful when you need exactly one task component and want to avoid the overhead of the `Transformer` pipeline component.

All three versions chain the same three-layer pipeline, differing only in which parameters are forwarded to `TransformerModel`:

```mermaid
graph LR
    docs["List[Doc]"]
    docs --> TM["TransformerModel\n(name, get_spans,\ntokenizer_config, ...)"]
    TM -->|"FullTransformerBatch"| STB["split_trf_batch()"]
    STB -->|"Ragged per doc"| T2A["trfs2arrays\n(pooling, grad_factor)"]
    T2A --> out["List[Floats2d]"]
```

> **Note:** `Tok2VecTransformer.v3` wraps the first two layers in a nested `chain` (i.e. `chain(chain(TransformerModel, split_trf_batch), trfs2arrays)`). This structural choice is intentional — it matches the shape produced by `replace_listener` in [spacy_transformers/layers/_util.py:5-6](), enabling round-trip conversion between the `TransformerListener` pattern and `Tok2VecTransformer.v3`.

### Parameter comparison

| Parameter | v1 | v2 | v3 |
|---|---|---|---|
| `name` | ✓ | ✓ | ✓ |
| `get_spans` | ✓ | ✓ | ✓ |
| `tokenizer_config` | ✓ | ✓ | ✓ |
| `pooling` | ✓ | ✓ | ✓ |
| `grad_factor` | ✓ | ✓ | ✓ |
| `transformer_config` | — | ✓ | ✓ |
| `mixed_precision` | — | — | ✓ |
| `grad_scaler_config` | — | — | ✓ |

Sources: [spacy_transformers/architectures.py:47-176]()

---

## `TransformerModel.v1 / v2 / v3`

**Registered names:** `spacy-transformers.TransformerModel.v1`, `.v2`, `.v3`  
**Functions:** `create_TransformerModel_v1`, `create_TransformerModel_v2`, `create_TransformerModel_v3` ([spacy_transformers/architectures.py:179-243]())  
**Input:** `List[Doc]` — **Output:** `FullTransformerBatch`

These architectures produce a raw `FullTransformerBatch` rather than per-token float arrays. They are used as the `model` argument inside the `Transformer` pipeline component, which then exposes the batch to downstream `TransformerListener` layers.

Each version is a thin constructor wrapper around the `TransformerModel` Thinc layer, progressively exposing more of its constructor parameters.

### Parameter comparison

| Parameter | v1 | v2 | v3 |
|---|---|---|---|
| `name` | ✓ | ✓ | ✓ |
| `get_spans` | ✓ | ✓ | ✓ |
| `tokenizer_config` | ✓ | ✓ | ✓ |
| `transformer_config` | — | ✓ | ✓ |
| `mixed_precision` | — | — | ✓ |
| `grad_scaler_config` | — | — | ✓ |

The `mixed_precision` flag (v3 only) enables PyTorch automatic mixed precision (AMP), casting eligible operations to `float16` for speed and memory savings on modern GPUs. When enabled, gradient scaling is automatically applied using `grad_scaler_config` (defaults match PyTorch's `GradScaler` defaults: `init_scale=2**16`, `backoff_factor=0.5`, `growth_interval=2000`, `growth_factor=2.0`).

Sources: [spacy_transformers/architectures.py:179-243]()

---

## Architecture-to-Code Map

The diagram below shows how the string names used in config files map to the Python functions and the underlying layers they compose.

```mermaid
graph TD
    subgraph "setup.cfg spacy_architectures"
        R1["spacy-transformers.TransformerListener.v1"]
        R2["spacy-transformers.Tok2VecTransformer.v1"]
        R3["spacy-transformers.Tok2VecTransformer.v2"]
        R4["spacy-transformers.Tok2VecTransformer.v3"]
        R5["spacy-transformers.TransformerModel.v1"]
        R6["spacy-transformers.TransformerModel.v2"]
        R7["spacy-transformers.TransformerModel.v3"]
    end

    subgraph "architectures.py"
        F1["transformer_listener_tok2vec_v1()"]
        F2["transformer_tok2vec_v1()"]
        F3["transformer_tok2vec_v2()"]
        F4["transformer_tok2vec_v3()"]
        F5["create_TransformerModel_v1()"]
        F6["create_TransformerModel_v2()"]
        F7["create_TransformerModel_v3()"]
    end

    subgraph "layers/"
        L1["TransformerListener"]
        L2["TransformerModel"]
        L3["trfs2arrays()"]
        L4["split_trf_batch()"]
    end

    R1 --> F1
    R2 --> F2
    R3 --> F3
    R4 --> F4
    R5 --> F5
    R6 --> F6
    R7 --> F7

    F1 --> L1
    F1 --> L3
    F2 --> L2
    F2 --> L4
    F2 --> L3
    F3 --> L2
    F3 --> L4
    F3 --> L3
    F4 --> L2
    F4 --> L4
    F4 --> L3
    F5 --> L2
    F6 --> L2
    F7 --> L2
```

Sources: [setup.cfg:70-77](), [spacy_transformers/architectures.py:1-244]()

---

## `replace_listener` and `replace_listener_cfg`

The utility functions `replace_listener` and `replace_listener_cfg` in [spacy_transformers/layers/_util.py:5-19]() allow converting a pipeline that uses the `TransformerListener` + `Transformer` pattern into a self-contained `Tok2VecTransformer.v3` pipeline (and vice versa for config manipulation). The conversion target is always `Tok2VecTransformer.v3` because its nested `chain` structure mirrors what `replace_listener` produces by wrapping a `TransformerModel` with `split_trf_batch`.

This is relevant when you want to export a pipeline that was trained with shared weights into a single-component form for deployment, or when using spaCy's built-in listener replacement utilities.

Sources: [spacy_transformers/layers/_util.py:1-19](), [spacy_transformers/architectures.py:114]()

---

