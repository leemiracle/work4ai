<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-transformers · page 2 Pipeline Components · fetched 2026-11-19 -->

# Pipeline Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_transformers/pipeline_component.py](spacy_transformers/pipeline_component.py)
- [spacy_transformers/tests/test_pipeline_component.py](spacy_transformers/tests/test_pipeline_component.py)
- [spacy_transformers/tests/util.py](spacy_transformers/tests/util.py)

</details>



This page introduces the two main runtime components that users interact with in `spacy-transformers`: the `Transformer` pipeline component and the `TransformerListener` layer. It covers what each component does conceptually and how they interact at inference and training time.

For a deeper dive into the `Transformer` component's internals (batching, serialization, the `listener_map`), see [Transformer Component](#2.1). For `TransformerListener` implementation details (the `receive`/`backprop_and_clear` cycle, pooling), see [TransformerListener](#2.2).

---

## Overview

`spacy-transformers` follows the same architectural pattern as spaCy's `Tok2Vec` + `Tok2VecListener` pair. A single upstream component runs the transformer model and writes outputs to each `Doc`. Downstream components read those outputs through listener layers, with gradients flowing back through the same channel during training.

| Component | Type | Role |
|---|---|---|
| `Transformer` | `TrainablePipe` subclass | Runs the HF transformer, writes `doc._.trf_data` |
| `TransformerListener` | Thinc `Model` layer | Reads transformer output for use inside a downstream component's model |

Sources: [spacy_transformers/pipeline_component.py:87-125]()

---

## Component Roles

**`Transformer` component diagram**

```mermaid
flowchart TD
    nlp["nlp pipeline"]
    trf["Transformer\n(TrainablePipe)"]
    taggerModel["tagger model"]
    listener["TransformerListener\n(Thinc Model layer)"]
    doc["doc._.trf_data\n(TransformerData)"]
    hf["HF transformer\n(via TransformerModel)"]

    nlp --> trf
    trf --> hf
    hf --> trf
    trf --> doc
    trf --> listener
    nlp --> taggerModel
    taggerModel --> listener
    listener --> doc
```

Sources: [spacy_transformers/pipeline_component.py:87-180]()

---

### The `Transformer` Component

The `Transformer` class is defined in [spacy_transformers/pipeline_component.py:87-417]() and is registered under spaCy's factory system as `"transformer"` via the `make_transformer` factory at [spacy_transformers/pipeline_component.py:47-79]().

At a glance:

- Wraps a Thinc `Model[List[Doc], FullTransformerBatch]`, typically a `TransformerModel` architecture.
- During inference (`__call__`, `pipe`): runs `predict()` then `set_annotations()`, which writes a `TransformerData` object to `doc._.trf_data` for every document.
- During training (`update()`): runs `begin_update()` on the model, then hands the output and a backprop callback to each registered `TransformerListener` — it does **not** compute its own loss.
- Maintains a `listener_map: Dict[str, List[TransformerListener]]` that tracks which downstream components have listeners registered against this component.

The `doc._.trf_data` extension attribute is installed automatically when the component is constructed ([spacy_transformers/pipeline_component.py:82-84]()).

---

### The `TransformerListener` Layer

`TransformerListener` is a Thinc `Model` layer that lives **inside** a downstream component's model graph (e.g., inside a tagger's `tok2vec` sublayer). It does not run the transformer itself. Instead, it:

1. Registers itself with the upstream `Transformer` component during `nlp.initialize()`.
2. At training time, receives a pre-computed `FullTransformerBatch` and a backprop callback from the `Transformer.update()` method via its `receive()` method.
3. At inference time, reads `doc._.trf_data` directly from each document.

Because a single `TransformerListener` receives the upstream output rather than re-running the model, multiple downstream components can share a single transformer pass with minimal overhead.

---

## How the Two Components Connect

The connection between `Transformer` and `TransformerListener` is established in `initialize()`:

[spacy_transformers/pipeline_component.py:336-357]()

When `nlp.initialize()` is called, the `Transformer` component walks the pipeline, finds downstream components whose models contain `TransformerListener` nodes with a matching `upstream_name`, and registers them via `add_listener()`. The `upstream_name` can be set to `"*"` to match any `Transformer`.

**Listener registration diagram**

```mermaid
sequenceDiagram
    participant nlp as "nlp.initialize()"
    participant trf as "Transformer"
    participant tagger as "tagger component"
    participant listener as "TransformerListener"

    nlp->>trf: "initialize(get_examples, nlp)"
    trf->>tagger: "find_listeners(tagger)"
    tagger-->>trf: "model.walk() yields TransformerListener"
    trf->>trf: "add_listener(listener, 'tagger')"
    trf-->>listener: "set_dim('nO', model.get_dim('nO'))"
```

Sources: [spacy_transformers/pipeline_component.py:162-179](), [spacy_transformers/pipeline_component.py:141-147]()

---

## Data Flow at Inference Time

During inference, the `Transformer` component processes documents and writes results to `doc._.trf_data`. Downstream components with `TransformerListener` layers read from that attribute directly.

**Inference data flow diagram**

```mermaid
flowchart LR
    docs["List[Doc]"]
    predict["Transformer.predict()"]
    full["FullTransformerBatch"]
    set_ann["Transformer.set_annotations()"]
    trf_data["doc._.trf_data\n(TransformerData per doc)"]
    listener["TransformerListener.predict()"]
    tensors["pooled tensors\nfor downstream model"]

    docs --> predict
    predict --> full
    full --> set_ann
    set_ann --> trf_data
    trf_data --> listener
    listener --> tensors
```

Sources: [spacy_transformers/pipeline_component.py:215-247]()

---

## Data Flow at Training Time

At training time, the `Transformer.update()` method is more involved. It runs a differentiable forward pass, then passes a backprop callback to each registered listener. Only the **last** listener triggers actual backpropagation and the optimizer step; earlier listeners only accumulate gradients.

**Training data flow diagram**

```mermaid
sequenceDiagram
    participant update as "Transformer.update()"
    participant model as "TransformerModel\n(begin_update)"
    participant listener1 as "TransformerListener[0..n-1]\n(accumulate_gradient)"
    participant listenerN as "TransformerListener[-1]\n(backprop)"
    participant sgd as "optimizer (sgd)"

    update->>model: "begin_update(docs)"
    model-->>update: "trf_full, bp_trf_full"
    update->>listener1: "receive(batch_id, doc_data, accumulate_gradient)"
    listener1-->>update: "(gradient accumulated)"
    update->>listenerN: "receive(batch_id, doc_data, backprop)"
    listenerN-->>update: "calls backprop(d_trf_datas)"
    update->>model: "bp_trf_full(d_trf_full)"
    update->>sgd: "model.finish_update(sgd)"
```

Sources: [spacy_transformers/pipeline_component.py:249-328]()

Key behaviors:
- `TransformerListener.get_batch_id(docs)` is used to identify which batch is being processed, preventing stale data from being consumed.
- If the `Transformer` component is excluded from an update step (e.g., frozen), downstream listeners can still receive annotations via `annotates=["transformer"]` without the transformer weights being updated. See [spacy_transformers/tests/test_pipeline_component.py:449-478]() for an example.

---

## Factory and Default Configuration

The `make_transformer` factory ([spacy_transformers/pipeline_component.py:47-79]()) registers the component under the name `"transformer"` and is configured via spaCy's config system.

Default configuration:

```ini
[transformer]
max_batch_items = 4096

[transformer.set_extra_annotations]
@annotation_setters = "spacy-transformers.null_annotation_setter.v1"

[transformer.model]
@architectures = "spacy-transformers.TransformerModel.v3"
name = "roberta-base"
tokenizer_config = {"use_fast": true}
transformer_config = {}
mixed_precision = false
grad_scaler_config = {}

[transformer.model.get_spans]
@span_getters = "spacy-transformers.strided_spans.v1"
window = 128
stride = 96
```

Sources: [spacy_transformers/pipeline_component.py:22-43]()

| Parameter | Type | Description |
|---|---|---|
| `model` | `Model[List[Doc], FullTransformerBatch]` | Thinc model wrapping the HF transformer |
| `set_extra_annotations` | `Callable[[List[Doc], FullTransformerBatch], None]` | Optional callback run after `doc._.trf_data` is set |
| `max_batch_items` | `int` | Controls GPU memory usage when batching by length |

---

## Multi-Task Learning Pattern

The canonical use case for `TransformerListener` is multi-task learning: a single `Transformer` component feeds multiple downstream task components (e.g., tagger, parser, NER). All downstream components share the transformer's weights, and all their gradients flow back through a single backward pass.

**Multi-task wiring diagram**

```mermaid
flowchart TD
    trf["Transformer\ncomponent"]
    trfModel["TransformerModel\n(shared weights)"]
    listenerMap["listener_map\nDict[str, List[TransformerListener]]"]
    taggerListener["TransformerListener\n(in tagger.model)"]
    senterListener["TransformerListener\n(in senter.model)"]
    nerListener["TransformerListener\n(in ner.model)"]
    tagger["tagger component"]
    senter["senter component"]
    ner["ner component"]

    trf --> trfModel
    trf --> listenerMap
    listenerMap --> taggerListener
    listenerMap --> senterListener
    listenerMap --> nerListener
    taggerListener --> tagger
    senterListener --> senter
    nerListener --> ner
```

Sources: [spacy_transformers/pipeline_component.py:124](), [spacy_transformers/tests/test_pipeline_component.py:133-178]()

For a complete worked example of this pattern in a config file, see [Example Pipeline Configurations](#6.2). For details on how `TransformerListener` pooling works, see [TransformerListener](#2.2). For the `TransformerModel` architecture options, see [TransformerModel Architectures](#3.1).

---

