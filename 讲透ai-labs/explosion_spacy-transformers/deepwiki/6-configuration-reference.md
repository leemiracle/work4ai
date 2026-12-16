<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-transformers · page 6 Configuration Reference · fetched 2026-11-19 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/joint-core-bert.cfg](examples/configs/joint-core-bert.cfg)
- [examples/configs/ner-albert.cfg](examples/configs/ner-albert.cfg)
- [setup.cfg](setup.cfg)

</details>



This page is a reference for all configuration keys relevant to `spacy-transformers` pipelines, structured around the spaCy `.cfg` file format. It covers the `[components.transformer]` section, every registered architecture parameter, span getter options, and training settings that affect transformer training.

- For a conceptual overview of the `Transformer` component and `TransformerListener`, see [Pipeline Components](#2).
- For detailed parameter documentation of registered architectures (`TransformerModel`, `Tok2VecTransformer`, `TransformerListener`), see [Registered Architectures](#3).
- For annotated walkthroughs of the bundled example configs, see [Example Pipeline Configurations](#6.2).
- For the full list of registered entry points, see [Package Entry Points and Dependencies](#6.1).

---

## Config File Structure

`spacy-transformers` components are configured through the standard spaCy `.cfg` INI-style format. Every config key resolves to a registered factory or architecture. The diagram below shows how the top-level config sections map to code entities.

**Config Section to Code Entity Map**

```mermaid
flowchart TD
    cfg["config.cfg"]

    cfg --> nlp["[nlp]"]
    cfg --> components["[components]"]
    cfg --> training["[training]"]

    nlp --> pipeline["pipeline list\ne.g. transformer, tagger, parser, ner"]

    components --> trf["[components.transformer]\nfactory = transformer\nmake_transformer()"]
    components --> downstream["[components.tagger / parser / ner]\nstandard spaCy factories"]

    trf --> trfmodel["[components.transformer.model]\n@architectures = TransformerModel.v3\ncreate_TransformerModel_v3()"]
    trfmodel --> getspans["[components.transformer.model.get_spans]\n@span_getters = strided_spans.v1"]

    downstream --> listenerarch["[components.X.model.tok2vec]\n@architectures = TransformerListener.v1\ntransformer_listener_tok2vec_v1()"]
    listenerarch --> pooling["[components.X.model.tok2vec.pooling]\n@layers = reduce_mean.v1"]
```

Sources: [examples/configs/joint-core-bert.cfg:66-149]()

---

## `[components.transformer]`

The `transformer` factory is registered at the `spacy_factories` entry point in [setup.cfg:67-68]().

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `factory` | str | `"transformer"` | Selects `make_transformer` from `spacy_transformers.pipeline_component`. |
| `max_batch_items` | int | `4096` | Maximum total wordpieces across all spans in a single forward pass. Prevents OOM errors. |

Example:

```ini
[components.transformer]
factory = "transformer"
max_batch_items = 4096
```

Sources: [examples/configs/joint-core-bert.cfg:68-70]()

---

## `[components.transformer.model]`

This section configures the Thinc model that wraps the Hugging Face transformer. The `@architectures` key selects one of three registered versions.

### TransformerModel versions

| Version | Architecture key | New parameters vs previous |
|---------|-----------------|---------------------------|
| v1 | `spacy-transformers.TransformerModel.v1` | `name`, `get_spans`, `tokenizer_config` |
| v2 | `spacy-transformers.TransformerModel.v2` | adds `transformer_config` |
| v3 | `spacy-transformers.TransformerModel.v3` | adds `mixed_precision`, `grad_scaler_config` |

**Recommended version:** `v3` for all new pipelines.

### TransformerModel.v3 parameters

| Key | Type | Example | Description |
|-----|------|---------|-------------|
| `name` | str | `"roberta-base"` | Hugging Face model name or local path passed to `from_pretrained`. |
| `tokenizer_config` | dict | `{"use_fast": true}` | Kwargs forwarded to `AutoTokenizer.from_pretrained`. |
| `transformer_config` | dict | `{"output_attentions": false}` | Kwargs forwarded to `AutoModel.from_pretrained`. |
| `mixed_precision` | bool | `false` | Enable FP16 mixed-precision training via `PyTorchGradScaler`. |
| `grad_scaler_config` | dict | `{}` | Options passed to `PyTorchGradScaler` constructor when `mixed_precision = true`. |
| `get_spans` | subconfig | — | Span getter strategy (see [Span Getters](#5)). |

Example (v3 with RoBERTa):

```ini
[components.transformer.model]
@architectures = "spacy-transformers.TransformerModel.v3"
name = "roberta-base"
tokenizer_config = {"use_fast": true}
transformer_config = {"output_attentions": false}

[components.transformer.model.get_spans]
@span_getters = "strided_spans.v1"
window = 128
stride = 96
```

Sources: [examples/configs/joint-core-bert.cfg:88-99]()

---

## `[components.X.model.tok2vec]` — Listener Architecture

Downstream components (tagger, parser, ner) use either a `TransformerListener` (multi-task mode) or a standalone `Tok2VecTransformer` (single-component mode).

### TransformerListener.v1

Registered as `spacy-transformers.TransformerListener.v1` in [setup.cfg:71]().

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `grad_factor` | float | `1.0` | Scalar multiplier applied to gradients before accumulation into the shared transformer. Set `< 1.0` to reduce a component's influence on transformer weights. |
| `pooling` | subconfig | — | Layer for reducing wordpiece vectors to token vectors (see Pooling section below). |

Example:

```ini
[components.tagger.model.tok2vec]
@architectures = "spacy-transformers.TransformerListener.v1"
grad_factor = 1.0

[components.tagger.model.tok2vec.pooling]
@layers = "reduce_mean.v1"
```

Sources: [examples/configs/joint-core-bert.cfg:123-149]()

### Tok2VecTransformer.v3

Use this architecture when the transformer is embedded directly in a single downstream component, rather than as a shared pipeline component. Registered as `spacy-transformers.Tok2VecTransformer.v3` in [setup.cfg:74]().

| Key | Type | Description |
|-----|------|-------------|
| `name` | str | Hugging Face model name. |
| `tokenizer_config` | dict | Kwargs for `AutoTokenizer.from_pretrained`. |
| `transformer_config` | dict | Kwargs for `AutoModel.from_pretrained`. |
| `grad_factor` | float | Gradient scalar (same as listener). |
| `get_spans` | subconfig | Span getter. |
| `pooling` | subconfig | Pooling layer. |

Example (ALBERT for NER, standalone):

```ini
[nlp.pipeline.ner.model.tok2vec]
@architectures = "spacy.Tok2VecTransformer.v3"
name = "albert-base-v2"
tokenizer_config = {"use_fast": false}
transformer_config = {"output_attentions": false}
grad_factor = 1.0

[nlp.pipeline.ner.model.tok2vec.get_spans]
@span_getters = "spacy-transformers.strided_spans.v1"
window = 256
stride = 256

[nlp.pipeline.ner.model.tok2vec.pooling]
@layers = "reduce_mean.v1"
```

Sources: [examples/configs/ner-albert.cfg:56-69]()

---

## Span Getter Configuration

The `get_spans` subconfig selects the strategy for splitting `Doc` objects into `Span` objects before tokenization. For full documentation see [Span Getters and Annotation Setters](#5).

| `@span_getters` key | Parameters | Description |
|--------------------|------------|-------------|
| `strided_spans.v1` | `window`, `stride` | Overlapping windows. `stride < window` produces overlap. |
| `sent_spans.v1` | _(none)_ | One span per sentence boundary. |
| `doc_spans.v1` | _(none)_ | Entire doc as a single span. |

```ini
[components.transformer.model.get_spans]
@span_getters = "strided_spans.v1"
window = 128
stride = 96
```

Choosing `stride < window` creates overlapping context regions to reduce boundary effects. Choosing `stride == window` (as in `ner-albert.cfg`) is faster but has no overlap.

Sources: [examples/configs/joint-core-bert.cfg:94-99](), [examples/configs/ner-albert.cfg:63-65]()

---

## Pooling Configuration

The `pooling` subconfig controls how subword (wordpiece) vectors are reduced to spaCy token vectors.

| `@layers` key | Behavior |
|--------------|----------|
| `reduce_mean.v1` | Average all aligned wordpieces for a token. |
| `reduce_last.v1` | Take the last aligned wordpiece. |
| `reduce_first.v1` | Take the first aligned wordpiece. |
| `reduce_sum.v1` | Sum all aligned wordpieces. |
| `reduce_max.v1` | Element-wise max across aligned wordpieces. |

These are standard Thinc layers; no additional parameters are required.

Sources: [examples/configs/joint-core-bert.cfg:141-149]()

---

## Training Section Parameters

The following keys in `[training]` are relevant when training transformer pipelines.

| Key | Recommended value | Description |
|-----|------------------|-------------|
| `use_pytorch_for_gpu_memory` | `true` | Delegates GPU memory allocation to PyTorch rather than CuPy, avoiding conflicts with HF models. |
| `accumulate_gradient` | `2`–`4` | Accumulates gradients over N batches before updating. Simulates larger batch sizes with limited VRAM. |
| `dropout` | `0.1` | Applied to downstream model layers (not the transformer itself). |
| `max_length` | `500` | Truncates documents longer than this during training. Helps control memory usage. |
| `discard_oversize` | `true` | Discards examples exceeding `max_length` rather than truncating. |
| `batch_by` | `"padded"` | Batching strategy. `"padded"` accounts for padding cost. |

### Optimizer

Transformer fine-tuning typically uses Adam with a warmup-linear learning rate schedule:

```ini
[training.optimizer]
@optimizers = "Adam.v1"
beta1 = 0.9
beta2 = 0.999
eps = 1e-8
L2_is_weight_decay = true
L2 = 0.01
grad_clip = 1.0
use_averages = false

[training.optimizer.learn_rate]
@schedules = "warmup_linear.v1"
warmup_steps = 250
total_steps = 20000
initial_rate = 5e-5
```

The `initial_rate` of `5e-5` is standard for BERT-scale fine-tuning. Reduce for larger models.

Sources: [examples/configs/joint-core-bert.cfg:1-46](), [examples/configs/ner-albert.cfg:26-41]()

---

## Architecture and Component Wiring

The following diagram shows exactly how config sections map to registered Python callables for the multi-task listener pattern.

**Multi-task listener pattern: config keys → registered callables**

```mermaid
flowchart LR
    A["[components.transformer]\nfactory = transformer"]
    B["make_transformer()\nspacy_transformers.pipeline_component"]
    A --> B

    C["[components.transformer.model]\n@architectures = TransformerModel.v3"]
    D["create_TransformerModel_v3()\nspacy_transformers.architectures"]
    C --> D

    E["[components.transformer.model.get_spans]\n@span_getters = strided_spans.v1"]
    F["spacy_transformers.span_getters.strided_spans"]
    E --> F

    G["[components.tagger.model.tok2vec]\n@architectures = TransformerListener.v1"]
    H["transformer_listener_tok2vec_v1()\nspacy_transformers.architectures"]
    G --> H

    I["[components.tagger.model.tok2vec.pooling]\n@layers = reduce_mean.v1"]
    J["thinc.api.reduce_mean"]
    I --> J

    B -- "registers listener" --> H
    D -- "owned by" --> B
```

Sources: [setup.cfg:66-77](), [examples/configs/joint-core-bert.cfg:66-149]()

---

## Parameter Quick Reference

The table below collects every configurable parameter mentioned in this page, grouped by section path.

| Config path | Key | Type | Notes |
|-------------|-----|------|-------|
| `[components.transformer]` | `factory` | str | Always `"transformer"` |
| `[components.transformer]` | `max_batch_items` | int | Default `4096` |
| `[components.transformer.model]` | `@architectures` | str | `TransformerModel.v1/v2/v3` |
| `[components.transformer.model]` | `name` | str | HF model identifier |
| `[components.transformer.model]` | `tokenizer_config` | dict | Forwarded to `AutoTokenizer` |
| `[components.transformer.model]` | `transformer_config` | dict | Forwarded to `AutoModel` (v2+) |
| `[components.transformer.model]` | `mixed_precision` | bool | FP16 (v3 only) |
| `[components.transformer.model]` | `grad_scaler_config` | dict | `PyTorchGradScaler` kwargs (v3 only) |
| `[components.transformer.model.get_spans]` | `@span_getters` | str | `strided_spans.v1` / `sent_spans.v1` / `doc_spans.v1` |
| `[components.transformer.model.get_spans]` | `window` | int | Tokens per span (strided only) |
| `[components.transformer.model.get_spans]` | `stride` | int | Step between spans (strided only) |
| `[components.X.model.tok2vec]` | `@architectures` | str | `TransformerListener.v1` or `Tok2VecTransformer.v1/v2/v3` |
| `[components.X.model.tok2vec]` | `grad_factor` | float | Default `1.0` |
| `[components.X.model.tok2vec.pooling]` | `@layers` | str | `reduce_mean.v1` etc. |
| `[training]` | `use_pytorch_for_gpu_memory` | bool | Recommended `true` with GPU |
| `[training]` | `accumulate_gradient` | int | Gradient accumulation steps |
| `[training]` | `dropout` | float | Downstream dropout |
| `[training]` | `max_length` | int | Max doc length during training |
| `[training.optimizer.learn_rate]` | `initial_rate` | float | Typically `5e-5` |
| `[training.optimizer.learn_rate]` | `warmup_steps` | int | Typical range `200`–`500` |

Sources: [examples/configs/joint-core-bert.cfg:1-150](), [examples/configs/ner-albert.cfg:1-69](), [setup.cfg:66-78]()

---

