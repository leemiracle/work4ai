<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-transformers · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.cfg](setup.cfg)

</details>



This page describes the purpose, architecture, and codebase structure of **spacy-transformers**. It is intended as an entry point for readers who want to understand what the library does before diving into specific subsystems. For installation instructions, see [Installation](#1.1). For a deeper explanation of the core abstractions, see [Core Concepts](#1.2).

---

## What is spacy-transformers?

`spacy-transformers` is a bridge library that integrates [Hugging Face `transformers`](https://github.com/huggingface/transformers) models into [spaCy v3](https://spacy.io) pipelines. It is listed in [setup.cfg:1-3]() with the description: *"spaCy pipelines for pre-trained BERT and other transformers"*.

It solves three problems that would otherwise require substantial boilerplate:

1. **Tokenization mismatch** — spaCy and Hugging Face tokenizers produce different token boundaries (e.g., WordPiece subwords vs. whitespace-split tokens). The library aligns them automatically.
2. **Multi-task learning** — Multiple downstream components (NER, tagger, parser) can share a single transformer model and all backpropagate gradients through it during training.
3. **Integration with spaCy's config system** — The library registers pipeline factories and Thinc model architectures so that transformer-backed pipelines can be expressed entirely in spaCy's `.cfg` format.

> **Scope note:** `spacy-transformers` provides the *feature extraction* backbone. It does not wrap task-specific Hugging Face classification heads. For that, see [`spacy-huggingface-pipelines`](https://github.com/explosion/spacy-huggingface-pipelines).

---

## Key Features

| Feature | Description |
|---|---|
| Pretrained model support | BERT, RoBERTa, XLNet, ALBERT, GPT-2, and any model loadable by `transformers` |
| Multi-task learning | Multiple spaCy components share one transformer via `TransformerListener` |
| Tokenization alignment | Automatic mapping between spaCy tokens and HF subword tokens |
| Span processing | Configurable strategies for handling long documents (sentence spans, strided spans) |
| Serialization | Transformer weights, tokenizer, and config are serialized alongside the spaCy pipeline |
| Mixed-precision training | Optional via `PyTorchGradScaler` in `TransformerModel.v3` |

Sources: [README.md:20-30](), [setup.cfg:1-3]()

---

## High-Level Architecture

The library sits between spaCy's pipeline execution engine and the Hugging Face `transformers` library. The following diagram shows how the major components relate at runtime.

**Diagram: Runtime data flow through a transformer-backed spaCy pipeline**

```mermaid
flowchart TD
    A["spaCy Doc objects"] --> B["Transformer\n(pipeline_component.py)"]
    B --> C["TransformerModel\n(Thinc Model)"]
    C --> D["HFWrapper\n(Thinc layer)"]
    D --> E["HFShim\n(PyTorchShim subclass)"]
    E --> F["HF AutoModel\n(torch.nn.Module)"]
    F --> E
    E --> D
    D --> C
    C --> G["FullTransformerBatch"]
    G --> B
    B --> H["Doc._.trf_data\n(TransformerData per doc)"]
    H --> I["TransformerListener\n(downstream component model)"]
    I --> J["NER / Tagger / Parser\ncomponent"]
```

Sources: [README.md:5-9](), [setup.cfg:66-77]()

---

## Registered Entry Points

`spacy-transformers` hooks into spaCy's plugin system by registering entry points in [setup.cfg:66-77](). This means spaCy discovers its components automatically on import.

### Factory

| Entry Point Key | Registered Name | Implementation |
|---|---|---|
| `spacy_factories` | `transformer` | `spacy_transformers.pipeline_component:make_transformer` |

### Architectures

| Registered Name | Version | Role |
|---|---|---|
| `spacy-transformers.TransformerModel` | v1, v2, v3 | Core Thinc model wrapping an HF transformer |
| `spacy-transformers.Tok2VecTransformer` | v1, v2, v3 | Drop-in `tok2vec`-compatible embedding layer backed by a transformer |
| `spacy-transformers.TransformerListener` | v1 | Downstream listener that receives features from the `transformer` component |

Sources: [setup.cfg:66-77]()

---

## Codebase Map

The following diagram maps the major source modules to the concepts they implement.

**Diagram: Source modules and their roles**

```mermaid
graph LR
    subgraph "Entry Points"
        PC["pipeline_component.py\nmake_transformer\nTransformer class"]
        AR["architectures.py\ncreate_TransformerModel_v1/v2/v3\ntransformer_tok2vec_v1/v2/v3\ntransformer_listener_tok2vec_v1"]
    end

    subgraph "Thinc Model Layer"
        TM["layers/transformer_model.py\nbuild_TransformerModel_v1/v2/v3"]
        HFW["layers/hf_wrapper.py\nHFWrapper\nHFShim"]
    end

    subgraph "Data Classes"
        DC["data_classes.py\nWordpieceBatch\nTransformerData\nFullTransformerBatch\nHFObjects"]
    end

    subgraph "Alignment and Truncation"
        AL["align.pyx\nget_alignment\napply_alignment"]
        TR["truncate.py\ntruncate_oversize_splits"]
    end

    subgraph "Span Getters and Annotation Setters"
        SG["span_getters.py\nstrided_spans\nsent_spans\ndoc_spans"]
        AS["annotation_setters.py\nnull_annotation_setter"]
    end

    PC --> AR
    AR --> TM
    TM --> HFW
    TM --> DC
    TM --> AL
    TM --> TR
    PC --> SG
    PC --> AS
```

Sources: [setup.cfg:66-77](), [README.md:1-30]()

---

## How the Pieces Fit Together

The table below maps each conceptual role to the specific code entity that implements it.

| Concept | Code Entity | Location |
|---|---|---|
| spaCy pipeline component | `Transformer` class, `make_transformer` factory | `spacy_transformers/pipeline_component.py` |
| HF model as Thinc layer | `TransformerModel` (Thinc `Model`) | `spacy_transformers/layers/transformer_model.py` |
| HF model/tokenizer container | `HFObjects` dataclass | `spacy_transformers/data_classes.py` |
| PyTorch module wrapper | `HFShim` (subclass of `PyTorchShim`) | `spacy_transformers/layers/hf_wrapper.py` |
| Per-document transformer output | `TransformerData` dataclass | `spacy_transformers/data_classes.py` |
| Full-batch transformer output | `FullTransformerBatch` dataclass | `spacy_transformers/data_classes.py` |
| Subword token batch | `WordpieceBatch` dataclass | `spacy_transformers/data_classes.py` |
| Multi-task gradient routing | `TransformerListener` Thinc layer | `spacy_transformers/layers/listener.py` |
| Token alignment | `get_alignment`, `apply_alignment` | `spacy_transformers/align.pyx` |
| Long-document handling | `truncate_oversize_splits` | `spacy_transformers/truncate.py` |
| Span selection strategies | `strided_spans`, `sent_spans`, `doc_spans` | `spacy_transformers/span_getters.py` |
| Doc attribute setter | `null_annotation_setter` | `spacy_transformers/annotation_setters.py` |

Sources: [setup.cfg:66-77](), [README.md:20-30]()

---

## What This Library Is Not

- It does **not** support task-specific Hugging Face heads (e.g., `BertForTokenClassification`). The `transformer` component provides embeddings only.
- It does **not** replace spaCy's native `tok2vec` component; instead it provides a compatible interface (`Tok2VecTransformer`) that can be used wherever `tok2vec` is expected.
- It does **not** support spaCy v2. This release requires **spaCy v3** ([setup.cfg:33]()).

Sources: [README.md:74-92](), [setup.cfg:33]()

---

## Where to Go Next

| Goal | Page |
|---|---|
| Install the package | [Installation](#1.1) |
| Understand `TransformerData`, alignment, and listeners | [Core Concepts](#1.2) |
| Learn the `Transformer` pipeline component API | [Transformer Component](#2.1) |
| Understand multi-task learning via listeners | [TransformerListener](#2.2) |
| Browse all registered architectures | [Registered Architectures](#3) |
| See example `.cfg` configurations | [Example Pipeline Configurations](#6.2) |
| Contribute or build from source | [Development Guide](#7) |

---

