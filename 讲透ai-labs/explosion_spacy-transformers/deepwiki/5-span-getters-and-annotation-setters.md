<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-transformers · page 5 Span Getters and Annotation Setters · fetched 2026-11-19 -->

# Span Getters and Annotation Setters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_transformers/__init__.py](spacy_transformers/__init__.py)
- [spacy_transformers/annotation_setters.py](spacy_transformers/annotation_setters.py)
- [spacy_transformers/span_getters.py](spacy_transformers/span_getters.py)
- [spacy_transformers/tests/test_spanners.py](spacy_transformers/tests/test_spanners.py)
- [spacy_transformers/tests/test_truncation.py](spacy_transformers/tests/test_truncation.py)
- [spacy_transformers/truncate.py](spacy_transformers/truncate.py)

</details>



This page documents two pluggable interfaces in spacy-transformers: **span getters**, which control how documents are segmented before being fed into the transformer, and **annotation setters**, which optionally write transformer outputs back onto `Doc` objects. Both interfaces are designed to be swapped via the spaCy config system.

For details on how transformer outputs are stored and structured after a forward pass, see the Data Classes page ([4.3](#4.3)). For the pipeline component that uses these interfaces at runtime, see the Transformer Component page ([2.1](#2.1)).

---

## Span Getters

A span getter answers the question: *which portions of a document should be processed by the transformer?* Because many transformer models have a fixed maximum sequence length, documents that are long or structured (e.g., sentences) benefit from being split into spans before tokenization.

### The `SpannerT` Interface

[spacy_transformers/span_getters.py:7]()

```
SpannerT = Callable[[List[Doc]], List[List[Span]]]
```

A span getter is any callable that:

- **Accepts** a `List[Doc]`
- **Returns** a `List[List[Span]]` — one inner list per document, each containing the spans to process

The outer list is parallel to the input `docs` list. Each `Span` in the inner list is a contiguous slice of its parent `Doc`.

### Built-in Strategies

Three implementations are registered under `spacy_transformers.span_getters` in `setup.cfg`:

| Registry name | Factory function | Inner function | Parameters |
|---|---|---|---|
| `spacy-transformers.strided_spans.v1` | `configure_strided_spans` | `get_strided_spans` | `window: int`, `stride: int` |
| `spacy-transformers.sent_spans.v1` | `configure_get_sent_spans` | `get_sent_spans` | *(none)* |
| `spacy-transformers.doc_spans.v1` | `configure_get_doc_spans` | `get_doc_spans` | *(none)* |

---

#### `strided_spans.v1` — Sliding Window

[spacy_transformers/span_getters.py:10-38]()

`get_strided_spans` slices each document into overlapping or non-overlapping windows of tokens.

| Parameter | Type | Description |
|---|---|---|
| `window` | `int` | Number of tokens in each span |
| `stride` | `int` | Number of tokens to advance between spans |

**Behavior rules:**

- When `stride == window`: spans tile the document with no overlap (every token appears exactly once).
- When `stride < window`: spans overlap; tokens near boundaries appear in two consecutive spans, giving each token both left and right context.
- The last span of a document may be shorter than `window` if the document length is not evenly divisible.

**Example** (`window=4, stride=3`, doc of 6 tokens `[0..5]`):

```
Span 0: tokens [0, 1, 2, 3]
Span 1: tokens [3, 4, 5]
```

The factory returns `partial(get_strided_spans, window=window, stride=stride)`, which is a valid `SpannerT`.

---

#### `sent_spans.v1` — Sentence Boundaries

[spacy_transformers/span_getters.py:41-53]()

`get_sent_spans` produces one span per sentence. It calls `doc.sents` on each document and wraps the result as a list.

**Requirement:** Sentence boundaries must already be set on the `Doc` objects before this getter is called (e.g., by a `sentencizer` or `senter` component placed earlier in the pipeline).

**Trade-off:** Sentence lengths vary, which can produce uneven batches, but each span is semantically self-contained, giving the transformer a more meaningful context window.

---

#### `doc_spans.v1` — Whole Document

[spacy_transformers/span_getters.py:56-67]()

`get_doc_spans` returns the entire document as a single span (`doc[:]`). Each document produces exactly one span.

**Best used when:** Documents are already short (e.g., social media posts, sentences pre-split upstream). Does not require sentence boundary detection.

---

### Span Getter Data Flow

**Span Getter Placement in the Forward Pass**

```mermaid
flowchart LR
    D["List[Doc]"] --> SG["span_getter\n(SpannerT)"]
    SG --> S["List[List[Span]]"]
    S --> TOK["HF Tokenizer\n(WordpieceBatch)"]
    TOK --> TRF["Transformer\nforward pass"]
    TRF --> FTB["FullTransformerBatch"]
```

Sources: [spacy_transformers/span_getters.py:1-76](), [spacy_transformers/__init__.py:1-20]()

---

### Span Getter Strategy Comparison

**Span Getter Strategy Comparison**

```mermaid
flowchart TD
    Input["List[Doc]"]
    Input --> S1["strided_spans.v1\nget_strided_spans\nwindow, stride params"]
    Input --> S2["sent_spans.v1\nget_sent_spans\nrequires doc.sents"]
    Input --> S3["doc_spans.v1\nget_doc_spans\nwhole doc as one span"]
    S1 --> R1["Overlapping or\nnon-overlapping windows"]
    S2 --> R2["One span\nper sentence"]
    S3 --> R3["One span\nper document"]
    R1 --> Out["List[List[Span]]"]
    R2 --> Out
    R3 --> Out
```

Sources: [spacy_transformers/span_getters.py:10-67]()

---

### Writing a Custom Span Getter

A custom span getter is any callable matching `SpannerT`. It can be registered with the `@registry.span_getters` decorator to be referenced by name in a spaCy config file.

Pattern used by all built-ins:

1. Define a factory function decorated with `@registry.span_getters("your-name.v1")`.
2. The factory accepts configuration parameters and returns an inner function.
3. The inner function accepts `docs: Iterable[Doc]` and returns `List[List[Span]]`.

The test file [spacy_transformers/tests/test_spanners.py:34-67]() demonstrates a custom sentence getter that additionally splits long sentences by a `max_length` token count. This pattern — a factory returning a closure that captures configuration — is idiomatic for this interface.

---

## Annotation Setters

An annotation setter is called after the transformer has run and writes any desired information from the `FullTransformerBatch` back onto the `Doc` objects. It complements the `Doc._.trf_data` extension attribute (set by the `Transformer` component itself) by allowing additional custom annotations.

### The Annotation Setter Interface

[spacy_transformers/annotation_setters.py:1-20]()

The expected signature is:

```
Callable[[List[Doc], FullTransformerBatch], None]
```

| Parameter | Type | Description |
|---|---|---|
| `docs` | `List[Doc]` | The documents in the current batch |
| `trf_data` | `FullTransformerBatch` | The full transformer output for this batch |

The function returns `None`. Any side effects (setting attributes on tokens, spans, or the doc) happen in-place.

### Built-in: `null_annotation_setter`

[spacy_transformers/annotation_setters.py:8-17]()

| Registry name | Factory | Behavior |
|---|---|---|
| `spacy-transformers.null_annotation_setter.v1` | `configure_null_annotation_setter` | No-op; does nothing |

`null_annotation_setter` is the default. The `Transformer` component's `set_annotations` method calls the configured annotation setter after writing `Doc._.trf_data`. With the null setter, only `trf_data` is populated.

### Annotation Setter Lifecycle

**Annotation Setter Lifecycle in `Transformer.set_annotations`**

```mermaid
sequenceDiagram
    participant TC as "Transformer\n(pipeline_component)"
    participant FTB as "FullTransformerBatch"
    participant Doc as "Doc._.trf_data"
    participant AS as "annotation_setter\nCallable"

    TC->>FTB: "split_by_doc(docs)"
    FTB-->>Doc: "assign trf_data per doc"
    TC->>AS: "annotation_setter(docs, trf_data)"
    AS-->>Doc: "optional custom annotations"
```

Sources: [spacy_transformers/annotation_setters.py:1-20]()

---

### Writing a Custom Annotation Setter

To write a custom setter:

1. Define a factory function that returns the setter callable.
2. Optionally register it with `@registry.annotation_setters("your-name.v1")`.
3. Reference it in the config under `[components.transformer.annotation_setter]`.

The setter receives the full `FullTransformerBatch`, which exposes per-document `TransformerData` via `trf_data.doc_data`. Each `TransformerData` object contains aligned `Ragged` tensors indexed by spaCy token position. See page [4.3](#4.3) for the full `FullTransformerBatch` and `TransformerData` field reference.

A setter might, for example, write the mean of a token's wordpiece vectors into a custom `Token` extension attribute, or assign span-level embeddings to named entity spans.

---

## Registry Summary

Both interfaces are pluggable through spaCy's registry system. The relevant namespaces are:

| Namespace | Registry attribute | Purpose |
|---|---|---|
| `spacy_transformers.span_getters` | `registry.span_getters` | Controls document segmentation |
| `spacy_transformers.annotation_setters` | `registry.annotation_setters` | Controls post-forward Doc annotation |

**Registry Entry Points and Callable Types**

```mermaid
flowchart LR
    subgraph "spacy_transformers/span_getters.py"
        SS["configure_strided_spans\n→ SpannerT"]
        GS["configure_get_sent_spans\n→ SpannerT"]
        DS["configure_get_doc_spans\n→ SpannerT"]
    end
    subgraph "spacy_transformers/annotation_setters.py"
        NA["configure_null_annotation_setter\n→ Callable[[List[Doc], FullTransformerBatch], None]"]
    end
    subgraph "registry"
        R1["span_getters\n.strided_spans.v1"]
        R2["span_getters\n.sent_spans.v1"]
        R3["span_getters\n.doc_spans.v1"]
        R4["annotation_setters\n.null_annotation_setter.v1"]
    end
    SS --> R1
    GS --> R2
    DS --> R3
    NA --> R4
```

Sources: [spacy_transformers/span_getters.py:28-67](), [spacy_transformers/annotation_setters.py:13-17]()

---

