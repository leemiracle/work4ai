# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This page covers how to install `spacy-transformers`, its required dependencies, optional GPU extras, version constraints, and how to build from source. For information about the registered entry points and full dependency rationale, see [Package Entry Points and Dependencies](#6.1). For build system internals (Cython compilation details), see [Build System](#7.1).

---

## Standard Installation

Install the package from PyPI using pip:

```
pip install spacy-transformers
```

This installs the package along with all mandatory runtime dependencies declared in `install_requires` [setup.cfg:32-40]().

---

## Dependency Version Constraints

The following table lists every mandatory runtime dependency and its pinned version range:

| Package | Version Constraint | Purpose |
|---|---|---|
| `spacy` | `>=3.5.0,<4.1.0` | Core NLP pipeline framework |
| `transformers` | `>=3.4.0,<4.53.3` | Hugging Face transformers models |
| `torch` | `>=1.8.0` | PyTorch backend |
| `numpy` | `>=1.19.0` (Python ≥ 3.9) | Array operations |
| `srsly` | `>=2.4.0,<3.0.0` | Serialization utilities |
| `spacy-alignments` | `>=0.7.2,<1.0.0` | Tokenization alignment |

Sources: [setup.cfg:32-40]()

The package requires **Python 3.9 or later**, up to (but not including) 3.14 [setup.cfg:31]().

---

## GPU / CUDA Installation

For GPU acceleration, install the appropriate CUDA extra corresponding to your local CUDA toolkit version. Each extra installs a version-matched `cupy` build.

The following extras are available:

| Extra | Installed Package |
|---|---|
| `cuda` | `cupy>=5.0.0b4` (generic, detects CUDA version) |
| `cuda80` | `cupy-cuda80>=5.0.0b4` |
| `cuda90` | `cupy-cuda90>=5.0.0b4` |
| `cuda91` | `cupy-cuda91>=5.0.0b4` |
| `cuda92` | `cupy-cuda92>=5.0.0b4` |
| `cuda100` | `cupy-cuda100>=5.0.0b4` |
| `cuda101` | `cupy-cuda101>=5.0.0b4` |
| `cuda102` | `cupy-cuda102>=5.0.0b4` |
| `cuda110` | `cupy-cuda110>=5.0.0b4` |
| `cuda111` | `cupy-cuda111>=5.0.0b4` |
| `cuda112` | `cupy-cuda112>=5.0.0b4` |

Install an extra like this (replace `cuda112` with your CUDA version):

```
pip install spacy-transformers[cuda112]
```

Sources: [setup.cfg:42-64]()

---

## Version Compatibility Overview

The diagram below maps the key version constraints between `spacy-transformers` and its major dependencies:

**Dependency Version Ranges**

```mermaid
graph LR
  spacy_transformers["spacy-transformers\n1.3.10"]
  spacy["spacy\n>=3.5.0,<4.1.0"]
  transformers["transformers\n>=3.4.0,<4.53.3"]
  torch["torch\n>=1.8.0"]
  spacy_alignments["spacy-alignments\n>=0.7.2,<1.0.0"]
  cupy["cupy\n>=5.0.0b4\n(optional, CUDA only)"]

  spacy_transformers --> spacy
  spacy_transformers --> transformers
  spacy_transformers --> torch
  spacy_transformers --> spacy_alignments
  spacy_transformers -.-> cupy
```

Sources: [setup.cfg:32-64]()

---

## Installing from Source

When installing from source (e.g., for development), the package requires **Cython** to compile the `spacy_transformers.align` extension module, which is built from `spacy_transformers/align.pyx` [setup.py:46-53]().

Steps:

```
# 1. Clone the repository
git clone https://github.com/explosion/spacy-transformers

# 2. Install dev dependencies (includes Cython)
pip install -r requirements.txt

# 3. Build and install in editable mode
pip install -e .
```

The `requirements.txt` file specifies `cython>=0.25` as a build dependency [requirements.txt:9](). The `setup.py` file uses `cythonize` to compile `align.pyx` into a C++ extension [setup.py:56]().

**Build artifact chain:**

```mermaid
flowchart LR
  pyx["align.pyx\n(Cython source)"]
  cpp["align.cpp\n(generated C++)"]
  so["spacy_transformers/align\n(.so / .pyd shared library)"]
  build_ext_subclass["build_ext_subclass\n(setup.py)"]

  pyx --> build_ext_subclass
  build_ext_subclass --> cpp
  cpp --> so
```

Sources: [setup.py:1-68](), [requirements.txt:9]()

The `build_ext_subclass` class in `setup.py` applies compiler-specific optimization flags (`/Ox` for MSVC, `-O2` for GCC/Clang) before the Cython compilation step [setup.py:27-42]().

> **Note:** Pre-built wheels on PyPI already contain the compiled `align` extension. Cython is only required when building from source.

For full details on the build system internals, see [Build System](#7.1).

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spacy_transformers/data_classes.py](spacy_transformers/data_classes.py)

</details>



This page explains the fundamental concepts needed to understand how spacy-transformers works before diving into the details of individual components or configurations. It covers the four main ideas: the `Transformer` pipeline component, the `TransformerListener` multi-task pattern, subword tokenization alignment, and the batch data structures that carry information through the pipeline.

For details on configuring or customizing individual components, see [Pipeline Components](#2). For registered architecture names and parameters, see [Registered Architectures](#3).

---

## The Transformer Pipeline Component

spacy-transformers adds a spaCy pipeline component named `transformer` (implemented in `spacy_transformers/pipeline_component.py`). This component sits at the front of a spaCy pipeline and runs a Hugging Face transformer model over each batch of `Doc` objects. After it runs, each `Doc` has its transformer output stored in the custom extension attribute `doc._.trf_data`.

**Key responsibilities of the `Transformer` component:**

| Responsibility | Description |
|---|---|
| Run the HF model | Calls the underlying `TransformerModel` Thinc layer |
| Store outputs on Docs | Writes a `TransformerData` object to `doc._.trf_data` |
| Notify listeners | Pushes batch outputs to any registered `TransformerListener` layers |
| Manage gradients | Accumulates gradients from all listeners during backprop |

The component is registered under the factory name `"transformer"` via spaCy's component registry.

Sources: `README.md`, `spacy_transformers/data_classes.py`

---

## The TransformerListener Pattern

Multi-task learning — training multiple downstream components (e.g., `ner`, `tagger`) against a single shared transformer — is the central design challenge that spacy-transformers solves.

The solution is the **listener pattern**:

- The upstream `Transformer` component runs the HF model and stores results.
- Downstream components (e.g., `ner`) contain a `TransformerListener` layer in their model architecture.
- Each `TransformerListener` registers itself with the `Transformer` component at pipeline assembly time.
- During a forward pass, the `Transformer` pushes the `FullTransformerBatch` to all registered listeners via a `receive` callback.
- During the backward pass, each listener returns its gradient contribution, and the `Transformer` sums these gradients before backpropagating into the HF model.

**Listener registration flow:**

```mermaid
sequenceDiagram
    participant P as "spaCy Pipeline"
    participant T as "Transformer component"
    participant L1 as "TransformerListener (ner)"
    participant L2 as "TransformerListener (tagger)"

    P->>T: "assemble pipeline"
    L1->>T: "register via listener_map"
    L2->>T: "register via listener_map"

    P->>T: "forward pass (batch)"
    T->>T: "run HFWrapper"
    T->>L1: "receive(FullTransformerBatch, is_train)"
    T->>L2: "receive(FullTransformerBatch, is_train)"

    L1->>T: "backprop gradients"
    L2->>T: "backprop gradients"
    T->>T: "sum gradients, backprop into HF model"
```

This means the HF model weights are updated once per batch, informed by the combined gradient signal from all listening components.

Sources: `README.md`

---

## Tokenization Alignment

A core technical challenge is that spaCy and Hugging Face tokenizers produce different token sequences for the same text. spaCy tokenizes on whitespace and punctuation rules (producing `Doc` tokens), while HF models use subword tokenization (e.g., WordPiece, BPE), which can split a single spaCy token into multiple subword tokens.

**Example:**

| Input text | `"unbelievable"` |
|---|---|
| spaCy token | `unbelievable` (1 token) |
| WordPiece tokens | `un`, `##believe`, `##able` (3 tokens) |

spacy-transformers tracks this mapping using a `Ragged` array stored in `TransformerData.align` ([spacy_transformers/data_classes.py:154-158]()). The `align` field is a Thinc `Ragged` array where:

- `align.lengths[i]` = number of wordpiece tokens that spaCy token `i` maps to
- `align.dataXd[j]` = the wordpiece token indices for that span

This alignment is computed by the `get_alignment` function in `spacy_transformers/align.py` using offset mappings from the HF tokenizer.

**Alignment structure:**

```mermaid
flowchart LR
    subgraph "spaCy Tokens"
        T0["token[0]: 'un'"]
        T1["token[1]: 'believe'"]
        T2["token[2]: 'able'"]
    end

    subgraph "HF Subword Tokens"
        W0["wp[0]: '[CLS]'"]
        W1["wp[1]: 'un'"]
        W2["wp[2]: '##believe'"]
        W3["wp[3]: '##able'"]
        W4["wp[4]: '[SEP]'"]
    end

    subgraph "Ragged align"
        A0["align.lengths[0] = 1"]
        A1["align.lengths[1] = 1"]
        A2["align.lengths[2] = 1"]
        A0-->W1
        A1-->W2
        A2-->W3
    end

    T0 --- A0
    T1 --- A1
    T2 --- A2
```

Special tokens such as `[CLS]` and `[SEP]` do not align to any spaCy token and are excluded from the alignment.

When the transformer output is pooled back to spaCy token space (via `trfs2arrays`), the `align` ragged array is used to select and reduce the relevant subword embeddings for each token.

Sources: `spacy_transformers/data_classes.py:154-158`

---

## The Batch Data Structures

Four dataclasses carry data through the pipeline. Understanding their relationships is key to reading the rest of the codebase.

### Class Hierarchy Overview

```mermaid
flowchart TD
    HFT["HF Tokenizer\n(BatchEncoding)"] -->|"WordpieceBatch.from_batch_encoding"| WB["WordpieceBatch"]
    HFM["HF Transformer Model\n(forward pass)"] -->|"ModelOutput"| MO["ModelOutput"]
    AL["get_alignment\n(align.py)"] -->|"Ragged"| RA["Ragged (align)"]

    WB --> FTB["FullTransformerBatch\n(one per batch)"]
    MO --> FTB
    RA --> FTB

    FTB -->|"split_by_doc()"| TD["TransformerData\n(one per Doc)"]
    TD -->|"doc._.trf_data"| DOC["spaCy Doc"]
```

### `WordpieceBatch`

Defined at [spacy_transformers/data_classes.py:17-135]().

Wraps the output of the HF tokenizer for a batch of spans. Contains:

| Field | Type | Description |
|---|---|---|
| `strings` | `List[List[str]]` | The subword token strings per span |
| `input_ids` | `Ints2d` | Token ID integers, padded |
| `attention_mask` | `Floats2d` | Mask indicating real vs. pad tokens |
| `lengths` | `List[int]` | Number of real (non-padded) tokens per span |
| `token_type_ids` | `Optional[Ints2d]` | Segment IDs, if applicable |

`WordpieceBatch` intentionally stores arrays as NumPy/CuPy (not PyTorch tensors), and converts to torch only at the point of calling the HF model via `to_hf_dict()`.

### `TransformerData`

Defined at [spacy_transformers/data_classes.py:138-224]().

Holds transformer output for **one** `Doc`. This is what gets stored on `doc._.trf_data`.

| Field | Type | Description |
|---|---|---|
| `wordpieces` | `WordpieceBatch` | The tokenized subwords for this Doc's spans |
| `model_output` | `ModelOutput` | The HF model output tensors (hidden states, etc.) |
| `align` | `Ragged` | Alignment from spaCy tokens to wordpieces |

Key properties:
- `.tensors` — returns `model_output.to_tuple()`
- `.width` — the hidden state width (embedding dimension)

### `FullTransformerBatch`

Defined at [spacy_transformers/data_classes.py:241-376]().

Holds transformer output for an **entire batch** of `Doc` objects. The `Transformer` component operates on this level.

| Field | Type | Description |
|---|---|---|
| `spans` | `List[List[Span]]` | Per-Doc list of spans passed to the model |
| `wordpieces` | `WordpieceBatch` | Subword tokens for all spans, concatenated |
| `model_output` | `ModelOutput` | HF model output over the full batch |
| `align` | `Ragged` | Alignment for all tokens across all Docs |
| `cached_doc_data` | `Optional[List[TransformerData]]` | Cache of `split_by_doc()` result |

The key methods are:

- `split_by_doc()` — splits a batch-level `FullTransformerBatch` into one `TransformerData` per `Doc` ([spacy_transformers/data_classes.py:323-376]())
- `unsplit_by_doc(arrays)` — the reverse operation used during backprop to reassemble per-Doc gradient arrays into a full-batch `FullTransformerBatch` ([spacy_transformers/data_classes.py:304-321]())

### `HFObjects`

Defined at [spacy_transformers/data_classes.py:379-387]().

A simple container for the three Hugging Face objects — `tokenizer`, `transformer`, and `vocab_file_contents` — plus their initialization configs. Managed by `HFShim` for serialization.

---

## Data Flow: Forward Pass

The following diagram maps the full forward-pass data flow from raw `Doc` objects through to per-token embeddings available to downstream components.

```mermaid
flowchart TD
    DOCS["List[Doc]"] -->|"get_spans (span getter)"| SPANS["List[List[Span]]"]
    SPANS -->|"HF tokenizer"| BE["BatchEncoding"]
    BE -->|"WordpieceBatch.from_batch_encoding"| WPB["WordpieceBatch"]
    WPB -->|"get_alignment"| ALIGN["Ragged (align)"]
    WPB -->|"to_hf_dict() -> HF model"| MOUT["ModelOutput (tensors)"]

    SPANS --> FTB
    WPB --> FTB
    MOUT --> FTB
    ALIGN --> FTB

    FTB["FullTransformerBatch"] -->|"split_by_doc()"| TDS["List[TransformerData]"]
    TDS -->|"doc._.trf_data = ..."| DOCS2["List[Doc] (annotated)"]
    TDS -->|"TransformerListener.receive()"| LISTENERS["TransformerListener layers"]
    LISTENERS -->|"trfs2arrays + pooling"| EMBEDS["token embeddings (Floats2d)"]
    EMBEDS --> TASK["downstream task model (ner, tagger, ...)"]
```

Sources: `spacy_transformers/data_classes.py:241-376`, `spacy_transformers/data_classes.py:138-224`, `spacy_transformers/data_classes.py:17-135`

---

## Span Getters

The `Transformer` component does not necessarily run the HF model on entire `Doc` texts. It uses a configurable **span getter** function to extract the spans that will be processed. The three built-in strategies are:

| Span Getter | Description |
|---|---|
| `doc_spans.v1` | One span per entire `Doc` |
| `sent_spans.v1` | One span per sentence |
| `strided_spans.v1` | Sliding-window spans of fixed length and stride |

This matters for long documents that exceed the model's maximum sequence length. By splitting into smaller spans, the model can process long texts. The alignment and pooling machinery downstream handles the reassembly.

For full documentation on span getters and annotation setters, see [Span Getters and Annotation Setters](#5).

---

## Summary

| Concept | Key Code Entity | Role |
|---|---|---|
| Pipeline entry point | `Transformer` component | Runs HF model, stores `doc._.trf_data` |
| Multi-task sharing | `TransformerListener` layer | Receives outputs, sends gradients back |
| Subword alignment | `Ragged` in `TransformerData.align` | Maps spaCy tokens ↔ HF subword tokens |
| Batch data | `FullTransformerBatch` | Holds full-batch HF outputs |
| Per-doc data | `TransformerData` | HF outputs for a single `Doc` |
| Tokenizer output | `WordpieceBatch` | Structured wrapper for HF `BatchEncoding` |
| HF objects | `HFObjects` | Container for `tokenizer`, `transformer`, vocab |

---

# Page: Pipeline Components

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

# Page: Transformer Component

# Transformer Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_transformers/layers/transformer_model.py](spacy_transformers/layers/transformer_model.py)
- [spacy_transformers/pipeline_component.py](spacy_transformers/pipeline_component.py)
- [spacy_transformers/tests/test_pipeline_component.py](spacy_transformers/tests/test_pipeline_component.py)
- [spacy_transformers/tests/util.py](spacy_transformers/tests/util.py)
- [spacy_transformers/util.py](spacy_transformers/util.py)

</details>



This page documents the `Transformer` pipeline component defined in [spacy_transformers/pipeline_component.py](), which is the main user-facing entry point for running a Hugging Face transformer model inside a spaCy pipeline. It covers the factory function, default configuration, inference and training lifecycles, batching strategy, the listener mechanism, and serialization.

For the architecture layers that the component wraps (e.g., `TransformerModel`, `HFShim`), see [4.1](#4.1) and [4.2](#4.2). For downstream components that consume transformer outputs, see the `TransformerListener` page [2.2](#2.2).

---

## Overview

The `Transformer` component is a spaCy `TrainablePipe` that:

1. Runs a Hugging Face transformer model on a batch of `Doc` objects.
2. Stores per-document activations in `doc._.trf_data` (a `TransformerData` object).
3. Propagates transformer output—and gradients—to any downstream `TransformerListener` sublayers attached to other pipeline components.

**Key identifiers:**

| Symbol | Location | Role |
|---|---|---|
| `Transformer` | `pipeline_component.py:87` | The `TrainablePipe` subclass |
| `make_transformer` | `pipeline_component.py:52` | The `@Language.factory` that instantiates `Transformer` |
| `DOC_EXT_ATTR` | `pipeline_component.py:44` | The string `"trf_data"` — the `Doc` extension attribute name |
| `DEFAULT_CONFIG_STR` | `pipeline_component.py:22` | The default config block registered with the factory |
| `listener_map` | `pipeline_component.py:124` | Maps downstream component names → their `TransformerListener` instances |

Sources: [spacy_transformers/pipeline_component.py:1-50]()

---

## Factory and Default Configuration

The component is registered via:

```python
@Language.factory("transformer", assigns=["doc._.trf_data"], ...)
def make_transformer(nlp, name, model, set_extra_annotations, max_batch_items):
```

[spacy_transformers/pipeline_component.py:47-79]()

The factory accepts the following parameters:

| Parameter | Type | Default | Description |
|---|---|---|---|
| `model` | `Model[List[Doc], FullTransformerBatch]` | `TransformerModel.v3` | Thinc model wrapping the HF transformer |
| `set_extra_annotations` | `Callable` | `null_annotation_setter` | Called after `doc._.trf_data` is set, for custom annotations |
| `max_batch_items` | `int` | `4096` | Maximum total wordpiece tokens in a sub-batch (length × count) |

The full default configuration block:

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

[spacy_transformers/pipeline_component.py:22-43]()

Sources: [spacy_transformers/pipeline_component.py:22-79]()

---

## Component Initialization

`Transformer.__init__` stores the model, vocabulary, and configuration. It also installs the `doc._.trf_data` extension attribute on `Doc` if it is not already present, via `install_extensions()`.

**Constructor parameters of `Transformer`:**

| Parameter | Default | Description |
|---|---|---|
| `vocab` | — | The spaCy `Vocab` |
| `model` | — | A Thinc `Model[List[Doc], FullTransformerBatch]` |
| `set_extra_annotations` | `null_annotation_setter` | Optional annotation callback |
| `name` | `"transformer"` | Component name in the pipeline |
| `max_batch_items` | `4096` | Padded batch size limit |

After construction, `listener_map` is an empty `Dict[str, List[TransformerListener]]`.

Sources: [spacy_transformers/pipeline_component.py:107-125]()

---

## Inference Lifecycle

**Diagram: Inference data flow through the Transformer component**

```mermaid
flowchart TD
    A["nlp(doc) or pipe(stream)"] --> B["Transformer.__call__ / Transformer.pipe"]
    B --> C["batch_by_length(outer_batch, max_batch_items)"]
    C --> D["Transformer.predict(subbatch)"]
    D --> E{"any tokens?"}
    E -- "no" --> F["FullTransformerBatch.empty(len(docs))"]
    E -- "yes" --> G["model.predict(docs)"]
    G --> H["FullTransformerBatch"]
    F --> H
    H --> I["Transformer.set_annotations(docs, predictions)"]
    I --> J["doc._.trf_data = TransformerData (per doc)"]
    I --> K["set_extra_annotations(docs, predictions)"]
```

Sources: [spacy_transformers/pipeline_component.py:181-247]()

### `predict`

[spacy_transformers/pipeline_component.py:215-230]()

Calls `self.model.predict(docs)` to get a `FullTransformerBatch`. If all docs are empty (zero tokens), it short-circuits by returning `FullTransformerBatch.empty(len(docs))`.

### `set_annotations`

[spacy_transformers/pipeline_component.py:232-247]()

Iterates over `predictions.doc_data` (a per-document view of the batch) and assigns each `TransformerData` to `doc._.trf_data`. Then calls `set_extra_annotations(docs, predictions)`.

### Batching with `batch_by_length`

The `pipe` method does not send the full stream to `predict` at once. Instead, it uses `batch_by_length` from [spacy_transformers/util.py:98-128]() to group documents into sub-batches, bounded by `max_batch_items`.

**How `batch_by_length` works:**

1. Sort sequences by length (ascending).
2. Accumulate a batch; start a new batch when `length × (batch_size + 1) > max_words`.
3. Return batches sorted by descending length, with indices sorted within each batch.

This limits the total padded tokens per forward pass to approximately `max_batch_items`, reducing GPU memory fragmentation from padding.

Sources: [spacy_transformers/pipeline_component.py:196-213](), [spacy_transformers/util.py:98-128]()

---

## Training Lifecycle

**Diagram: Training update flow and gradient routing**

```mermaid
sequenceDiagram
    participant spaCy as "spaCy nlp.update"
    participant T as "Transformer.update"
    participant M as "model.begin_update(docs)"
    participant L1 as "listeners[0..n-2]"
    participant Ln as "listeners[-1]"
    participant BP as "bp_trf_full"

    spaCy->>T: "update(examples, sgd=sgd)"
    T->>M: "begin_update(docs)"
    M-->>T: "trf_full, bp_trf_full"
    T->>L1: "receive(batch_id, trf_full.doc_data, accumulate_gradient)"
    T->>Ln: "receive(batch_id, trf_full.doc_data, backprop)"
    Note over L1: "stores output + accumulate_gradient callback"
    Note over Ln: "stores output + backprop callback"
    Ln-->>T: "(called later by downstream component)"
    T->>BP: "bp_trf_full(d_trf_full)"
    BP-->>T: "d_docs"
    T->>M: "model.finish_update(sgd)"
```

Sources: [spacy_transformers/pipeline_component.py:249-328]()

### `update` Method

[spacy_transformers/pipeline_component.py:249-328]()

The `Transformer` component has no gold-standard annotations of its own. It does not compute a loss directly. Instead:

1. Calls `self.model.begin_update(docs)` to get `(trf_full, bp_trf_full)`.
2. Defines two closures:
   - `accumulate_gradient`: sums incoming `d_tensors` from downstream listeners; increments `losses[self.name]` by the L2 norm squared.
   - `backprop`: calls `accumulate_gradient`, then invokes `trf_full.unsplit_by_doc(d_tensors)` and `bp_trf_full(d_trf_full)`, then calls `model.finish_update(sgd)`.
3. Distributes `trf_full.doc_data` to all registered listeners via `listener.receive(...)`.
   - All listeners except the last receive `accumulate_gradient`.
   - The last listener receives `backprop`.

This pattern ensures that if multiple downstream components (e.g., tagger + NER) each contribute gradients, they accumulate before a single backward pass through the transformer.

### `get_loss`

[spacy_transformers/pipeline_component.py:330-334]()

A no-op. It exists only for `TrainablePipe` API compatibility.

---

## Listener Map Mechanism

The `listener_map` is the coordination structure for multi-task learning.

```mermaid
flowchart LR
    TRF["Transformer\n(pipeline_component.py)"]
    LM["listener_map\nDict[str, List[TransformerListener]]"]
    TAGGER["tagger → [TransformerListener]"]
    NER["ner → [TransformerListener]"]
    TRF --> LM
    LM --> TAGGER
    LM --> NER
```

**Key methods on `Transformer`:**

| Method | Signature | Description |
|---|---|---|
| `add_listener` | `(listener, component_name)` | Registers a listener; propagates `nO` dim if known |
| `remove_listener` | `(listener, component_name) → bool` | Deregisters a listener |
| `find_listeners` | `(component)` | Walks `component.model` for `TransformerListener` nodes matching `self.name` or `"*"` |
| `listeners` | property → `List[TransformerListener]` | Flat list of all registered listeners |
| `listening_components` | property → `List[str]` | Names of all downstream components |

`find_listeners` is called from `initialize` after the model is set up, scanning all pipeline components that come after the transformer:

[spacy_transformers/pipeline_component.py:336-357]()

A `TransformerListener` with `upstream_name = "*"` matches any `Transformer` component.

Sources: [spacy_transformers/pipeline_component.py:127-179](), [spacy_transformers/pipeline_component.py:336-357]()

---

## Initialization

[spacy_transformers/pipeline_component.py:336-357]()

`initialize` performs two tasks:

1. Calls `self.model.initialize(X=docs)` with a dummy document to trigger the HF model download and weight initialization (see [4.1](#4.1)).
2. If `nlp` is provided, iterates over the pipeline starting from the `Transformer` position and calls `find_listeners` on each subsequent component.

```python
docs = [Doc(Vocab(), words=["hello"])]
self.model.initialize(X=docs)
```

This ensures the `nO` dimension (hidden size) is set before listeners query it.

Sources: [spacy_transformers/pipeline_component.py:336-357]()

---

## Serialization

### `to_disk`

[spacy_transformers/pipeline_component.py:359-373]()

Writes three artifacts under the given path:

| Key | Content |
|---|---|
| `cfg` | JSON-serialized `self.cfg` (contains `max_batch_items`) |
| `vocab` | spaCy `Vocab` |
| `model` | Thinc model binary (includes HF model weights via `HFShim.to_bytes`) |

### `from_disk`

[spacy_transformers/pipeline_component.py:375-417]()

Reads the same three artifacts. The `load_model` closure handles a backward-compatibility case: if the model path is a directory (v1.0 format), it re-downloads the HF model using `huggingface_from_pretrained` and calls `model.attrs["set_transformer"](model, hf_model)` to inject it.

```mermaid
flowchart TD
    A["from_disk(path)"]
    B["load cfg from JSON"]
    C["load vocab"]
    D["load_model(p)"]
    E{"IsADirectoryError?"}
    F["model.from_bytes(file)"]
    G["huggingface_from_pretrained(p, ...)"]
    H["model.attrs['set_transformer'](model, hf_model)"]

    A --> B
    A --> C
    A --> D
    D --> E
    E -- "no" --> F
    E -- "yes (v1.0 compat)" --> G
    G --> H
```

Sources: [spacy_transformers/pipeline_component.py:359-417]()

---

## Component Wiring Diagram

This diagram maps the high-level pipeline concept to the concrete code entities.

```mermaid
flowchart TD
    NLP["Language (nlp)"]
    TRF_PIPE["Transformer\n(TrainablePipe)\npipeline_component.py:87"]
    TRF_MODEL["TransformerModel\n(Thinc Model)\nlayers/transformer_model.py:24"]
    HFW["HFWrapper\n(Thinc Model)\nlayers/hf_wrapper.py"]
    HFS["HFShim\n(PyTorchShim)"]
    FTB["FullTransformerBatch\ndata_classes.py"]
    TDATA["doc._.trf_data\n(TransformerData)"]
    LISTENER["TransformerListener\nlayers/listener.py"]

    NLP --> TRF_PIPE
    TRF_PIPE -- "model" --> TRF_MODEL
    TRF_MODEL -- "layers[0]" --> HFW
    HFW -- "shims[0]" --> HFS
    TRF_PIPE -- "predict → set_annotations" --> TDATA
    TRF_PIPE -- "listener_map" --> LISTENER
    TRF_MODEL -- "returns" --> FTB
    FTB -- "doc_data" --> TDATA
```

Sources: [spacy_transformers/pipeline_component.py:87-125](), [spacy_transformers/layers/transformer_model.py:24-67]()

---

# Page: TransformerListener

# TransformerListener

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_transformers/architectures.py](spacy_transformers/architectures.py)
- [spacy_transformers/layers/_util.py](spacy_transformers/layers/_util.py)
- [spacy_transformers/layers/listener.py](spacy_transformers/layers/listener.py)
- [spacy_transformers/layers/trfs2arrays.py](spacy_transformers/layers/trfs2arrays.py)
- [spacy_transformers/tests/regression/test_spacy_issue6401.py](spacy_transformers/tests/regression/test_spacy_issue6401.py)
- [spacy_transformers/tests/regression/test_spacy_issue7029.py](spacy_transformers/tests/regression/test_spacy_issue7029.py)
- [spacy_transformers/tests/test_pipeline_component.py](spacy_transformers/tests/test_pipeline_component.py)
- [spacy_transformers/tests/test_tok2vectransformer.py](spacy_transformers/tests/test_tok2vectransformer.py)
- [spacy_transformers/tests/util.py](spacy_transformers/tests/util.py)

</details>



This page documents the `TransformerListener` layer: its class interface, how it connects to an upstream `Transformer` pipeline component, the data flow during training and inference, and the `trfs2arrays` pooling step that converts wordpiece-level data into token-level arrays. For background on the upstream `Transformer` component that feeds this layer, see [2.1](#2.1). For the registered architectures that wrap this layer (`TransformerListener.v1`, `Tok2VecTransformer.v3`), see [3.2](#3.2).

---

## Overview

`TransformerListener` solves a specific problem in multi-task spaCy pipelines: multiple downstream components (tagger, parser, NER, etc.) need to share the same transformer representations without each independently running the transformer forward pass. The listener acts as a **passive receiver** — it caches the outputs that the upstream `Transformer` component pushes to it, and returns those cached outputs when its own `forward` function is called.

The key communication mechanism is:

- During **training**, the `Transformer` component calls `listener.receive(batch_id, outputs, backprop)` for every registered listener before the downstream component's forward pass runs.
- During **inference**, the listener reads `doc._.trf_data` that was set by `Transformer.set_annotations`.

**Listener data flow during training**

```mermaid
sequenceDiagram
    participant "Transformer.update()" as TU
    participant "TransformerListener.receive()" as LR
    participant "DownstreamComponent.update()" as DU
    participant "TransformerListener.forward()" as LF
    participant "TransformerListener.backprop_and_clear()" as LB
    participant "Transformer backprop" as TB

    TU->>LR: "receive(batch_id, outputs, backprop)"
    TU->>DU: "downstream update begins"
    DU->>LF: "forward(docs, is_train=True)"
    LF-->>DU: "cached outputs, backprop_and_clear"
    DU->>LB: "backprop_and_clear(d_outputs)"
    LB->>TB: "backprop(d_outputs)"
    LB->>LB: "clear _batch_id, _outputs, _backprop"
```

Sources: [spacy_transformers/layers/listener.py:1-88]()

---

## The `TransformerListener` Class

`TransformerListener` is defined in [spacy_transformers/layers/listener.py:8-57]() and is a direct subclass of Thinc's `Model`.

### Class-level attributes and instance state

| Attribute | Type | Description |
|---|---|---|
| `name` | `str` | Fixed value `"transformer-listener"` |
| `upstream_name` | `str` | Name of the upstream `Transformer` component, or `"*"` for wildcard |
| `_batch_id` | `Optional[int]` | Fingerprint of the last batch received from upstream |
| `_outputs` | `Optional[List[TransformerData]]` | Cached per-doc transformer outputs |
| `_backprop` | `Optional[Callable]` | Backprop callback from the upstream `Transformer` |

The model dimension `"nO"` is initialised to `None` and is filled in during the pipeline's `initialize` step.

### Constructor

[spacy_transformers/layers/listener.py:19-24]()

```
TransformerListener(upstream_name: str)
```

Calls `Model.__init__` with `name=self.name`, `forward=forward`, and `dims={"nO": None}`. The `forward` function is a module-level function rather than a method; see below.

### Key methods

**`get_batch_id(inputs: List[Doc]) → int`** [spacy_transformers/layers/listener.py:27-28]()

Class method. Produces an integer fingerprint of the batch by summing all token orthographic IDs. This is used to verify that the cached outputs in `_outputs` correspond to the same set of documents currently being processed.

**`receive(batch_id, outputs, backprop)`** [spacy_transformers/layers/listener.py:30-33]()

Stores the three arguments directly as instance state. Called by `Transformer.update` for each registered listener after the upstream model's forward pass has run.

**`backprop_and_clear(*args, **kwargs)`** [spacy_transformers/layers/listener.py:35-47]()

Calls `self._backprop` if it is set, then unconditionally resets `_batch_id`, `_outputs`, and `_backprop` to `None`. Clearing the callback immediately after use frees the closure memory (which holds onto activations) so it is not carried across batches.

**`verify_inputs(inputs: List[Doc]) → bool`** [spacy_transformers/layers/listener.py:49-57]()

Recomputes the batch fingerprint and asserts it matches `_batch_id`. Raises `ValueError` on mismatch. Used in tests and as a safety check.

Sources: [spacy_transformers/layers/listener.py:1-88]()

---

## The `forward` Function

The module-level `forward` function [spacy_transformers/layers/listener.py:60-83]() handles the two modes separately.

### Training mode (`is_train=True`)

```mermaid
flowchart TD
    A["forward called with is_train=True"]
    B{"_batch_id is None?"}
    C["Read doc._.trf_data for each doc\n(transformer is frozen/annotating)"]
    D["return outputs, _empty_backprop"]
    E["verify_inputs: batch_id matches?"]
    F["return _outputs, backprop_and_clear"]
    G["raise ValueError if doc._.trf_data is None"]

    A --> B
    B -- "Yes (frozen transformer)" --> C
    C --> G
    C --> D
    B -- "No (normal training)" --> E
    E --> F
```

- **Normal path**: `_batch_id` is populated by a preceding `receive()` call. `verify_inputs` checks the batch fingerprint, then `_outputs` and `backprop_and_clear` are returned.
- **Frozen transformer path**: When the `Transformer` component is excluded from `nlp.update` (e.g., `exclude=["transformer"]` with `annotates=["transformer"]`), `receive()` is never called, so `_batch_id` is `None`. In this case, the listener falls back to reading `doc._.trf_data` and returns an `_empty_backprop` that does nothing.

### Inference mode (`is_train=False`)

[spacy_transformers/layers/listener.py:75-83]()

Reads `doc._.trf_data` for every doc. For docs without `trf_data` (e.g., empty docs or when the transformer pipe was disabled), it returns `TransformerData.zeros(len(doc), width)` using `model.get_dim("nO")` for the width.

The inference path never touches `_batch_id`/`_outputs`/`_backprop`.

Sources: [spacy_transformers/layers/listener.py:60-87]()

---

## Registration with the Upstream Transformer Component

The `Transformer` component (see [2.1](#2.1)) tracks all registered listeners in `listener_map`. During `nlp.initialize()`, the `Transformer` component scans the pipeline for `TransformerListener` instances and registers them. The listener is identified by its `upstream_name` attribute, which must match either the name of the `Transformer` component or the wildcard `"*"`.

At training time (inside `Transformer.update`), after the upstream model's forward pass, the `Transformer` component calls `listener.receive(batch_id, doc_data, backprop)` for each registered listener. The `doc_data` passed is the per-document split of the `FullTransformerBatch` (a `List[TransformerData]`).

```mermaid
flowchart LR
    subgraph "spaCy pipeline"
        TC["Transformer component\n(pipeline_component.py)"]
        DC["Downstream component\ne.g. tagger, parser, ner"]
    end

    subgraph "Thinc model tree (downstream component)"
        TL["TransformerListener\n(layers/listener.py)"]
        T2A["trfs2arrays\n(layers/trfs2arrays.py)"]
        REST["...rest of component model..."]
    end

    TC -- "listener.receive(batch_id, outputs, backprop)" --> TL
    DC --> TL
    TL --> T2A
    T2A --> REST
```

Sources: [spacy_transformers/layers/listener.py:30-33](), [spacy_transformers/tests/test_pipeline_component.py:199-201]()

---

## `trfs2arrays`: Pooling Wordpiece Vectors to Token Vectors

`TransformerListener` alone outputs `List[TransformerData]`. Downstream spaCy components expect `List[Floats2d]` with one row per spaCy token. The `trfs2arrays` layer [spacy_transformers/layers/trfs2arrays.py:12-21]() bridges this gap.

### What it does

For each `TransformerData` in the input:

1. Extracts `last_hidden_state` from `trf_data.model_output`.
2. Reshapes it to a 2-D array `(total_wordpieces, hidden_size)`.
3. Applies `apply_alignment` using `trf_data.align` (a `Ragged` structure mapping spaCy tokens to wordpiece indices) to produce a `Ragged` array with one variable-length list of wordpiece vectors per spaCy token.
4. Passes the aligned `Ragged` through the `pooling` model (e.g. `reduce_mean`) to reduce each token's wordpiece vectors to a single vector.

Zero-length documents are handled specially: they bypass alignment and pooling, and a `(0, width)` array is returned.

### Backpropagation and `grad_factor`

In the backward pass [spacy_transformers/layers/trfs2arrays.py:82-121]():

1. Gradients flow back through the pooling layer.
2. `apply_alignment`'s backprop scatters token-level gradients back to wordpiece positions.
3. The `grad_factor` scalar is applied: `d_src *= grad_factor`.
4. The result is wrapped in a `TransformerData` with `last_hidden_state` set to the scaled gradient array.

This `List[TransformerData]` gradient is what gets passed to `backprop_and_clear`, which passes it on to the upstream `Transformer` component's own backprop chain.

### `grad_factor`

| Value | Effect |
|---|---|
| `1.0` | Gradients flow normally (default) |
| `0.0` | Blocks all gradients — effectively freezes the transformer with respect to this component |
| `0.5` | Halves the influence of this component on transformer weight updates |

Setting `grad_factor = 0.0` for one listener while keeping it at `1.0` for another allows asymmetric multi-task training where some tasks update the transformer and others do not.

Sources: [spacy_transformers/layers/trfs2arrays.py:1-157]()

---

## Data Flow Diagram (Training, End-to-End)

**End-to-end training data flow through TransformerListener**

```mermaid
flowchart TD
    DOCS["List[Doc]"]
    TRF["Transformer component\nforward pass"]
    FTB["FullTransformerBatch"]
    SPLIT["split_by_doc()"]
    TDATA["List[TransformerData]\none per Doc"]
    RECV["TransformerListener.receive()\nbatch_id, outputs, backprop"]

    DOCS2["List[Doc] (same batch)"]
    LFWD["TransformerListener.forward()\nis_train=True"]
    TDATA2["List[TransformerData]"]
    ALIGN["apply_alignment\n(trfs2arrays.py)"]
    POOL["pooling Model\ne.g. reduce_mean"]
    ARRAYS["List[Floats2d]\none row per spaCy token"]
    COMPFWD["Downstream component\nforward pass"]
    LOSS["Loss + d_arrays"]
    BPPOOL["backprop pooling"]
    BPALIGN["backprop alignment"]
    BPSCALE["d_src *= grad_factor"]
    DTDATA["List[TransformerData]\nwith d_last_hidden_state"]
    BPANDC["backprop_and_clear(d_trf_datas)"]
    BPTRF["Transformer backprop\n(HFShim)"]

    DOCS --> TRF
    TRF --> FTB
    FTB --> SPLIT
    SPLIT --> TDATA
    TDATA --> RECV

    DOCS2 --> LFWD
    LFWD -- "returns _outputs" --> TDATA2
    TDATA2 --> ALIGN
    ALIGN --> POOL
    POOL --> ARRAYS
    ARRAYS --> COMPFWD
    COMPFWD --> LOSS
    LOSS --> BPPOOL
    BPPOOL --> BPALIGN
    BPALIGN --> BPSCALE
    BPSCALE --> DTDATA
    DTDATA --> BPANDC
    BPANDC --> BPTRF
```

Sources: [spacy_transformers/layers/listener.py:60-87](), [spacy_transformers/layers/trfs2arrays.py:24-124]()

---

## The `TransformerListener.v1` Architecture

The registered architecture `spacy-transformers.TransformerListener.v1` is defined in [spacy_transformers/architectures.py:12-44]().

It composes:

```
chain(TransformerListener(upstream_name=upstream), trfs2arrays(pooling, grad_factor))
```

and exposes a `"listener"` ref pointing to the inner `TransformerListener` so it can be retrieved via `model.get_ref("listener")`.

### Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `pooling` | `Model[Ragged, Floats2d]` | required | Reduction layer (e.g. `reduce_mean.v1`) |
| `grad_factor` | `float` | `1.0` | Gradient scaling factor |
| `upstream` | `str` | `"*"` | Name of the upstream `Transformer` component, or `"*"` for wildcard |

### Return type

`Model[List[Doc], List[Floats2d]]`

Each `Floats2d` has shape `(n_tokens, hidden_size)` for the corresponding doc.

### Minimal config block

```ini
[components.tagger.model.tok2vec]
@architectures = "spacy-transformers.TransformerListener.v1"
grad_factor = 1.0
upstream = "transformer"

[components.tagger.model.tok2vec.pooling]
@layers = "reduce_mean.v1"
```

Sources: [spacy_transformers/architectures.py:12-44](), [spacy_transformers/tests/test_pipeline_component.py:133-179]()

---

## Class and Module Structure

**Code entity map for TransformerListener**

```mermaid
classDiagram
    class TransformerListener {
        +name: str = "transformer-listener"
        +upstream_name: str
        +_batch_id: Optional[int]
        +_outputs: Optional[List[TransformerData]]
        +_backprop: Optional[Callable]
        +get_batch_id(inputs) int
        +receive(batch_id, outputs, backprop)
        +backprop_and_clear(*args) result
        +verify_inputs(inputs) bool
    }

    class "forward()" {
        <<module function>>
        "listener.py:60"
    }

    class "trfs2arrays()" {
        <<layer factory>>
        "trfs2arrays.py:12"
        +pooling: Model
        +grad_factor: float
    }

    class "transformer_listener_tok2vec_v1()" {
        <<registered architecture>>
        "architectures.py:13"
        +pooling
        +grad_factor
        +upstream
    }

    class TransformerData {
        +model_output: ModelOutput
        +wordpieces: WordpieceBatch
        +align: Ragged
        +tensors: tuple
        +width: int
    }

    TransformerListener --> TransformerData : "stores in _outputs"
    TransformerListener --> "forward()" : "delegates to"
    "transformer_listener_tok2vec_v1()" --> TransformerListener : "creates and chains"
    "transformer_listener_tok2vec_v1()" --> "trfs2arrays()" : "chains after"
    "trfs2arrays()" --> TransformerData : "consumes"
```

Sources: [spacy_transformers/layers/listener.py:1-88](), [spacy_transformers/layers/trfs2arrays.py:12-21](), [spacy_transformers/architectures.py:12-44]()

---

## Behavior with a Frozen Transformer

When training a downstream component while excluding the `Transformer` from updates (i.e., passing `exclude=["transformer"]` and `annotates=["transformer"]` to `nlp.update`), the `Transformer` runs in annotation mode only. It calls `set_annotations` to write `doc._.trf_data` but **does not call** `listener.receive()`.

The `forward` function detects `_batch_id is None` and falls back to reading `doc._.trf_data`. An `_empty_backprop` function is returned that discards all gradients [spacy_transformers/layers/listener.py:62-71](), preventing any updates to the transformer weights.

The test `test_frozen_listener` in [spacy_transformers/tests/test_pipeline_component.py:449-478]() demonstrates this: only the tagger's bytes change, not the transformer's.

Sources: [spacy_transformers/layers/listener.py:60-87](), [spacy_transformers/tests/test_pipeline_component.py:449-478]()

---

## Replacing Listeners

A `TransformerListener` can be replaced by a self-contained `Tok2VecTransformer` model using `nlp.replace_listeners`. The utilities in [spacy_transformers/layers/_util.py:5-19]() support this:

- `replace_listener(model)` wraps the `TransformerModel` with `split_trf_batch()` to match the listener's output shape.
- `replace_listener_cfg(tok2vec_model_cfg, listener_model_cfg)` rewrites the config, changing `@architectures` from `TransformerModel.*` to `spacy-transformers.Tok2VecTransformer.v3` and copying `pooling` and `grad_factor` from the listener config.

After replacement, the downstream component no longer needs the upstream `Transformer` component and carries its own copy of the transformer weights.

Sources: [spacy_transformers/layers/_util.py:1-19](), [spacy_transformers/tests/test_pipeline_component.py:338-405]()

---

# Page: Registered Architectures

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

# Page: TransformerModel Architectures

# TransformerModel Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_transformers/architectures.py](spacy_transformers/architectures.py)
- [spacy_transformers/layers/_util.py](spacy_transformers/layers/_util.py)
- [spacy_transformers/layers/transformer_model.py](spacy_transformers/layers/transformer_model.py)
- [spacy_transformers/tests/test_model_wrapper.py](spacy_transformers/tests/test_model_wrapper.py)
- [spacy_transformers/tests/test_tok2vectransformer.py](spacy_transformers/tests/test_tok2vectransformer.py)
- [spacy_transformers/util.py](spacy_transformers/util.py)

</details>



This page documents the three registered `TransformerModel` architectures (`v1`, `v2`, `v3`) that are registered under the `spacy_architectures` entry point. These architectures produce a `FullTransformerBatch` output and are the primary way to configure a pretrained Hugging Face transformer for use inside the spaCy `Transformer` pipeline component.

For architectures that wrap `TransformerModel` further to produce token vectors (`List[Floats2d]`), see the `Tok2VecTransformer` and `TransformerListener` architectures in [3.2](#3.2). For a description of the `TransformerModel` Thinc layer itself (its `forward`, `init`, and backprop logic), see [4.1](#4.1). For details on `FullTransformerBatch` and related data classes, see [4.3](#4.3).

---

## Role in the Pipeline

The `TransformerModel` architectures are thin factory functions that instantiate the `TransformerModel` Thinc layer. They take a list of `Doc` objects as input and return a `FullTransformerBatch` that carries the raw transformer output, wordpiece data, span groupings, and token alignment. This output is consumed by the `Transformer` pipeline component, which then stores it on each `Doc` and notifies any downstream `TransformerListener` layers.

**Data flow diagram — TransformerModel architectures**

```mermaid
flowchart LR
    A["List[Doc]"] --> B["TransformerModel\n(spacy_transformers/layers/transformer_model.py)"]
    B --> C["FullTransformerBatch\n(data_classes.py)"]
    C --> D["Transformer\npipeline component\n(pipeline/transformer.py)"]
    D --> E["Doc._.trf_data\n(TransformerData per doc)"]
    D --> F["TransformerListener\n(downstream components)"]
```

Sources: [spacy_transformers/architectures.py:179-243](), [spacy_transformers/layers/transformer_model.py:24-68]()

---

## Registered Architecture Versions

All three versions are registered in [spacy_transformers/architectures.py]() and delegate directly to the `TransformerModel` constructor in [spacy_transformers/layers/transformer_model.py:24-68](). Each version adds additional configuration parameters:

| Parameter | v1 | v2 | v3 | Type | Default |
|---|---|---|---|---|---|
| `name` | ✓ | ✓ | ✓ | `str` | *(required)* |
| `get_spans` | ✓ | ✓ | ✓ | `Callable` | *(required)* |
| `tokenizer_config` | ✓ | ✓ | ✓ | `dict` | `{}` |
| `transformer_config` | — | ✓ | ✓ | `dict` | `{}` |
| `mixed_precision` | — | — | ✓ | `bool` | `False` |
| `grad_scaler_config` | — | — | ✓ | `dict` | `{}` |

**Return type for all versions:** `Model[List[Doc], FullTransformerBatch]`

Sources: [spacy_transformers/architectures.py:179-243]()

---

## Version Details

### TransformerModel.v1

Registered name: `spacy-transformers.TransformerModel.v1`

[spacy_transformers/architectures.py:179-186]()

The simplest version. Accepts a model name, a span getter, and optional tokenizer settings. No control over the transformer's forward-pass arguments.

```
@architectures = "spacy-transformers.TransformerModel.v1"
name = "bert-base-cased"
tokenizer_config = {}

[get_spans]
@span_getters = "spacy-transformers.strided_spans.v1"
window = 128
stride = 96
```

---

### TransformerModel.v2

Registered name: `spacy-transformers.TransformerModel.v2`

[spacy_transformers/architectures.py:189-197]()

Adds `transformer_config`, a dictionary passed to the Hugging Face model's forward call (and to `AutoConfig.from_pretrained`). This enables flags like `output_attentions` and `output_hidden_states`.

```
@architectures = "spacy-transformers.TransformerModel.v2"
name = "bert-base-cased"
tokenizer_config = {}
transformer_config = {"output_attentions": true}
```

---

### TransformerModel.v3

Registered name: `spacy-transformers.TransformerModel.v3`

[spacy_transformers/architectures.py:200-243]()

Adds mixed-precision training support via `mixed_precision` and `grad_scaler_config`. This is the current recommended version.

```
@architectures = "spacy-transformers.TransformerModel.v3"
name = "bert-base-cased"
tokenizer_config = {}
transformer_config = {}
mixed_precision = true

[grad_scaler_config]
init_scale = 65536
backoff_factor = 0.5
growth_interval = 2000
growth_factor = 2.0
```

---

## Parameter Reference

### `name`

A string identifier for the pretrained Hugging Face model, such as `"bert-base-cased"` or `"roberta-large"`. This is passed to `huggingface_from_pretrained` in [spacy_transformers/layers/transformer_model.py:247-277](), which internally calls `AutoTokenizer.from_pretrained`, `AutoConfig.from_pretrained`, and `AutoModel.from_pretrained`. A local filesystem path is also accepted.

---

### `get_spans`

A callable with the signature `(List[Doc]) -> List[List[Span]]`. It divides each `Doc` into one or more spans before tokenization, which is how long documents are handled. The built-in span getters are documented in [5](#5). The most common choices are:

| Span getter | Use case |
|---|---|
| `spacy-transformers.strided_spans.v1` | Long documents; overlapping windows |
| `spacy-transformers.sent_spans.v1` | Sentence-segmented documents |
| `spacy-transformers.doc_spans.v1` | Short documents; whole doc as one span |

The model stores the getter under `model.attrs["get_spans"]`. See [spacy_transformers/layers/transformer_model.py:59]().

---

### `tokenizer_config`

A dictionary forwarded to `AutoTokenizer.from_pretrained` as keyword arguments. Useful keys include:

| Key | Purpose |
|---|---|
| `use_fast` | `True` (default) for fast tokenizers; `False` for slow |
| `pad_token` | Set a pad token for models that lack one (e.g. GPT-2) |

Stored in `HFObjects._init_tokenizer_config`. See [spacy_transformers/layers/transformer_model.py:267]().

---

### `transformer_config`

A dictionary forwarded to `AutoConfig.from_pretrained` (with `return_dict` forced to `True`) and used to construct the model. Useful keys include:

| Key | Purpose |
|---|---|
| `output_attentions` | Return attention weights in `model_output.attentions` |
| `output_hidden_states` | Return all hidden states in `model_output.hidden_states` |

Stored in `HFObjects._init_transformer_config`. See [spacy_transformers/layers/transformer_model.py:272-274]().

---

### `mixed_precision`

When `True`, enables automatic mixed-precision (AMP) via PyTorch's `torch.cuda.amp`. AMP replaces supported operations with `float16` equivalents during the forward pass, reducing memory usage and increasing throughput on modern GPUs. The `HFWrapper` layer receives this flag and configures the underlying `HFShim` accordingly. See [4.2](#4.2) for details on how `HFShim` applies the scaler.

---

### `grad_scaler_config`

A dictionary configuring `PyTorchGradScaler`, which is activated automatically when `mixed_precision = True`. Gradient scaling prevents underflow in `float16` gradients during backpropagation.

| Key | Default | Description |
|---|---|---|
| `enabled` | `True` | Set to `False` to disable scaling even with mixed precision |
| `init_scale` | `65536` (`2**16`) | Initial gradient scale factor |
| `backoff_factor` | `0.5` | Multiplicative reduction on gradient overflow |
| `growth_interval` | `2000` | Steps without overflow before scale increase |
| `growth_factor` | `2.0` | Multiplicative increase after `growth_interval` clean steps |

Sources: [spacy_transformers/architectures.py:200-243]()

---

## Internal Construction Diagram

The following diagram maps each architecture factory to the internal objects it creates.

**Object construction — TransformerModel.v3**

```mermaid
flowchart TD
    reg["create_TransformerModel_v3\n(architectures.py:200)"] --> TM["TransformerModel.__init__\n(layers/transformer_model.py:25)"]
    TM --> HFObj["HFObjects\n(data_classes.py)\ntokenizer=None, transformer=None"]
    TM --> HFW["HFWrapper\n(layers/hf_wrapper.py)\nwraps HFShim"]
    HFW --> HFShim["HFShim\n(layers/hf_wrapper.py)\n_hfmodel=HFObjects"]
    TM --> attrs["model.attrs\n  get_spans\n  name\n  set_transformer\n  has_transformer\n  flush_cache_chance\n  replace_listener\n  replace_listener_cfg"]
    TM --> dims["model.dims\n  nO=None (set during init)"]
```

Sources: [spacy_transformers/layers/transformer_model.py:24-67](), [spacy_transformers/architectures.py:200-243]()

---

## Initialization and Output Dimensions

None of the `TransformerModel` architectures load model weights at construction time. The `init` function in [spacy_transformers/layers/transformer_model.py:125-164]() is called during `model.initialize()`. It:

1. Calls `huggingface_from_pretrained(name, tok_cfg, trf_cfg)` to download or load weights and constructs an `HFObjects` instance.
2. Calls `set_pytorch_transformer` to install the loaded model into the `HFShim`.
3. Runs a dummy forward pass to determine `hidden_size`.
4. Sets `model.dims["nO"]` to `transformer.config.hidden_size`.

After initialization, `model.dims["nO"]` is available and reflects the embedding width of the loaded model.

Sources: [spacy_transformers/layers/transformer_model.py:125-164]()

---

## Forward Pass Output

All three versions return a `FullTransformerBatch` from `model(docs, is_train)`. The fields of `FullTransformerBatch` are:

| Field | Type | Description |
|---|---|---|
| `spans` | `List[List[Span]]` | Per-doc span groupings from `get_spans` |
| `wordpieces` | `WordpieceBatch` | Tokenizer output (ids, mask, strings) |
| `model_output` | `ModelOutput` | Raw Hugging Face output (last hidden state, attentions, etc.) |
| `align` | `Ragged` | Token-to-wordpiece alignment indices |

The backprop function returned alongside the output calls back into the `HFWrapper` with gradient tensors accumulated on `model_output.last_hidden_state`.

Sources: [spacy_transformers/layers/transformer_model.py:167-219]()

---

## Choosing Between v1, v2, and v3

```mermaid
flowchart TD
    start["Need to configure\nTransformerModel?"] --> q1{"Control transformer\nforward-pass options?"}
    q1 -->|"No"| v1["TransformerModel.v1\ntokenizer_config only"]
    q1 -->|"Yes"| q2{"Need mixed-precision\ntraining?"}
    q2 -->|"No"| v2["TransformerModel.v2\nadds transformer_config"]
    q2 -->|"Yes"| v3["TransformerModel.v3\nadds mixed_precision\n+ grad_scaler_config"]
```

- Use **v1** for quick setups where no special tokenizer or model forward-pass flags are needed.
- Use **v2** when you need to set flags like `output_attentions` or `output_hidden_states`.
- Use **v3** for GPU training where memory or throughput is a concern, or when you want the full set of controls.

Sources: [spacy_transformers/architectures.py:179-243]()

---

# Page: Tok2VecTransformer Architectures

# Tok2VecTransformer Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_transformers/architectures.py](spacy_transformers/architectures.py)
- [spacy_transformers/layers/_util.py](spacy_transformers/layers/_util.py)
- [spacy_transformers/layers/listener.py](spacy_transformers/layers/listener.py)
- [spacy_transformers/layers/trfs2arrays.py](spacy_transformers/layers/trfs2arrays.py)
- [spacy_transformers/tests/regression/test_spacy_issue6401.py](spacy_transformers/tests/regression/test_spacy_issue6401.py)
- [spacy_transformers/tests/regression/test_spacy_issue7029.py](spacy_transformers/tests/regression/test_spacy_issue7029.py)
- [spacy_transformers/tests/test_tok2vectransformer.py](spacy_transformers/tests/test_tok2vectransformer.py)

</details>



This page documents the four architectures registered under the `spacy_architectures` entry point that produce `Model[List[Doc], List[Floats2d]]` — the signature consumed directly by spaCy's `Tok2Vec`-style downstream components such as taggers, parsers, and NER models. These are `spacy-transformers.Tok2VecTransformer.v1/v2/v3` and `spacy-transformers.TransformerListener.v1`.

For documentation of the lower-level `spacy-transformers.TransformerModel.v1/v2/v3` architectures, which produce `Model[List[Doc], FullTransformerBatch]` instead, see [TransformerModel Architectures](#3.1). For the runtime pipeline component that populates the listener, see [Transformer Component](#2.1) and [TransformerListener](#2.2).

---

## Two Patterns at a Glance

These architectures solve the same problem — delivering one float vector per spaCy token from a transformer model — via two different wiring patterns.

| Pattern | Architecture | Transformer ownership | Multi-task sharing |
|---|---|---|---|
| Listener | `TransformerListener.v1` | Upstream `Transformer` pipeline component | Yes — multiple components share one transformer |
| Embedded | `Tok2VecTransformer.v1/v2/v3` | Embedded inside the downstream component | No — each component owns its own transformer |

Both patterns output `List[Floats2d]` (one `Floats2d` array per doc, with shape `[n_tokens, width]`), making them drop-in replacements for each other as `tok2vec` sublayers.

---

## Layer Chain Structure

All four architectures are built by chaining three logical stages. The difference is which first stage is used.

**Diagram: Internal chain for each architecture**

```mermaid
flowchart LR
    subgraph "TransformerListener.v1"
        A1["TransformerListener\n(upstream_name)"] --> B1["trfs2arrays\n(pooling, grad_factor)"]
    end
    subgraph "Tok2VecTransformer.v1/v2/v3"
        A2["TransformerModel\n(name, get_spans, ...)"] --> B2["split_trf_batch()"] --> C2["trfs2arrays\n(pooling, grad_factor)"]
    end
```

Sources: [spacy_transformers/architectures.py:12-44](), [spacy_transformers/architectures.py:47-176]()

### Stage descriptions

| Stage | Layer | Input | Output |
|---|---|---|---|
| Transformer embedding | `TransformerListener` or `TransformerModel` | `List[Doc]` | `List[TransformerData]` |
| Batch splitting | `split_trf_batch()` | `FullTransformerBatch` | `List[TransformerData]` |
| Pooling / alignment | `trfs2arrays(pooling, grad_factor)` | `List[TransformerData]` | `List[Floats2d]` |

> **Note:** `TransformerListener` already returns `List[TransformerData]` directly, so it does not need the `split_trf_batch()` intermediate step. `TransformerModel` returns a `FullTransformerBatch`, which must first be split per-document.

Sources: [spacy_transformers/architectures.py:41-43](), [spacy_transformers/layers/trfs2arrays.py:12-21]()

---

## `TransformerListener.v1`

**Registered name:** `spacy-transformers.TransformerListener.v1`

**Factory function:** `transformer_listener_tok2vec_v1`

**Source:** [spacy_transformers/architectures.py:12-44]()

### Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `pooling` | `Model[Ragged, Floats2d]` | _(required)_ | Reduction layer mapping wordpiece vectors to one vector per token (e.g. `reduce_mean.v1`) |
| `grad_factor` | `float` | `1.0` | Scalar multiplier applied to gradients before passing upstream. Set to `0` to freeze transformer weights for this component |
| `upstream` | `str` | `"*"` | Name of the upstream `Transformer` pipeline component, or `"*"` to match any |

### Construction

The factory creates a `TransformerListener` instance (which waits to receive `TransformerData` pushed from the upstream component), chains it with `trfs2arrays`, and stores a `"listener"` ref on the returned model:

[spacy_transformers/architectures.py:41-44]()

The `TransformerListener` class is defined in [spacy_transformers/layers/listener.py:8-57](). It registers with the upstream `Transformer` component via `receive()`, and surfaces gradients back via `backprop_and_clear()`.

### Config example

```ini
[components.tagger.model.tok2vec]
@architectures = "spacy-transformers.TransformerListener.v1"
grad_factor = 1.0
upstream = "*"

[components.tagger.model.tok2vec.pooling]
@layers = "reduce_mean.v1"
```

Sources: [spacy_transformers/architectures.py:12-44](), [spacy_transformers/layers/listener.py:8-57](), [spacy_transformers/tests/regression/test_spacy_issue6401.py:14-39]()

---

## `Tok2VecTransformer.v1`

**Registered name:** `spacy-transformers.Tok2VecTransformer.v1`

**Factory function:** `transformer_tok2vec_v1`

**Source:** [spacy_transformers/architectures.py:47-76]()

### Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `name` | `str` | _(required)_ | Hugging Face model identifier (e.g. `"bert-base-uncased"`) |
| `get_spans` | `Callable` | _(required)_ | Span getter function (see [Span Getters](#5)) |
| `tokenizer_config` | `dict` | _(required)_ | Passed to the HF tokenizer |
| `pooling` | `Model[Ragged, Floats2d]` | _(required)_ | Reduction layer |
| `grad_factor` | `float` | `1.0` | Gradient scaling factor |

### Chain

```
chain(
    TransformerModel(name, get_spans, tokenizer_config),
    split_trf_batch(),
    trfs2arrays(pooling, grad_factor)
)
```

Sources: [spacy_transformers/architectures.py:72-76]()

---

## `Tok2VecTransformer.v2`

**Registered name:** `spacy-transformers.Tok2VecTransformer.v2`

**Factory function:** `transformer_tok2vec_v2`

**Source:** [spacy_transformers/architectures.py:79-111]()

Adds one parameter over v1:

| Parameter | Type | Default | Description |
|---|---|---|---|
| `transformer_config` | `dict` | `{}` | Passed to the HF model's forward pass |

All other parameters are identical to v1.

### Chain

```
chain(
    TransformerModel(name, get_spans, tokenizer_config, transformer_config),
    split_trf_batch(),
    trfs2arrays(pooling, grad_factor)
)
```

Sources: [spacy_transformers/architectures.py:107-111]()

---

## `Tok2VecTransformer.v3`

**Registered name:** `spacy-transformers.Tok2VecTransformer.v3`

**Factory function:** `transformer_tok2vec_v3`

**Source:** [spacy_transformers/architectures.py:115-176]()

Adds mixed-precision support over v2:

| Parameter | Type | Default | Description |
|---|---|---|---|
| `mixed_precision` | `bool` | `False` | Enable AMP; whitelisted ops run in fp16 |
| `grad_scaler_config` | `dict` | `{}` | Config for `PyTorchGradScaler`. Keys: `enabled`, `init_scale` (default `2**16`), `backoff_factor` (default `0.5`), `growth_interval` (default `2000`), `growth_factor` (default `2.0`) |

### Chain (deliberately nested)

Unlike v1/v2, v3 uses a **nested** `chain` structure:

```
chain(
    chain(
        TransformerModel(name, get_spans, tokenizer_config, transformer_config,
                         mixed_precision, grad_scaler_config),
        split_trf_batch()
    ),
    trfs2arrays(pooling, grad_factor)
)
```

This nesting matches the model tree structure produced when `replace_listener` converts a `TransformerListener.v1` setup into a `Tok2VecTransformer.v3` (see the comment at [spacy_transformers/architectures.py:161-162]()). The split at `trfs2arrays` is preserved as a top-level boundary.

Sources: [spacy_transformers/architectures.py:115-176]()

---

## Parameter Progression Across Versions

```mermaid
flowchart TD
    v1["Tok2VecTransformer.v1\nname, get_spans, tokenizer_config,\npooling, grad_factor"]
    v2["Tok2VecTransformer.v2\n+ transformer_config"]
    v3["Tok2VecTransformer.v3\n+ mixed_precision, grad_scaler_config"]
    v1 --> v2 --> v3
```

Sources: [spacy_transformers/architectures.py:47-176]()

---

## `trfs2arrays`: Alignment and Pooling

The `trfs2arrays` layer, defined in [spacy_transformers/layers/trfs2arrays.py:12-21](), is the final stage in every architecture on this page. It:

1. Iterates over `List[TransformerData]`, one entry per document.
2. Calls `apply_alignment` to map wordpiece-level vectors onto spaCy token boundaries, producing a `Ragged` array.
3. Passes all documents through the `pooling` model in a single concatenated forward pass (`concat_pooling_forward`).
4. During backprop, scales gradients by `grad_factor` before returning them upstream.

Zero-length documents are handled explicitly: they receive a `(0, width)` zero array and are excluded from pooling, then reinserted into the correct position in the output list.

Sources: [spacy_transformers/layers/trfs2arrays.py:24-124]()

---

## `replace_listener` and `replace_listener_cfg`

These utilities in [spacy_transformers/layers/_util.py]() convert a pipeline from the `TransformerListener` pattern to the embedded `Tok2VecTransformer` pattern.

### `replace_listener(model)`

[spacy_transformers/layers/_util.py:5-6]()

Takes a `TransformerModel` layer and wraps it with `split_trf_batch()`, producing the inner `chain` that forms the first half of a `Tok2VecTransformer.v3`. This is used during model weight transfer when a listener-based pipeline is converted to a standalone pipeline.

### `replace_listener_cfg(tok2vec_model_cfg, listener_model_cfg)`

[spacy_transformers/layers/_util.py:9-19]()

Merges two config dicts:

- `tok2vec_model_cfg`: a `TransformerModel.vN` config block
- `listener_model_cfg`: a `TransformerListener.v1` config block

If the architecture keys match the expected patterns (`"TransformerModel"` in one, `"TransformerListener"` in the other), the function:

1. Copies `tok2vec_model_cfg`.
2. Replaces `@architectures` with `"spacy-transformers.Tok2VecTransformer.v3"`.
3. Copies `pooling` and `grad_factor` from `listener_model_cfg` into the result (if not already present).

**Diagram: replace_listener_cfg conversion**

```mermaid
flowchart LR
    subgraph "Input A: tok2vec_model_cfg"
        A["@architectures = TransformerModel.v3\nname, get_spans, tokenizer_config,\ntransformer_config, mixed_precision,\ngrad_scaler_config"]
    end
    subgraph "Input B: listener_model_cfg"
        B["@architectures = TransformerListener.v1\npooling, grad_factor, upstream"]
    end
    subgraph "Output: merged cfg"
        C["@architectures = Tok2VecTransformer.v3\nname, get_spans, tokenizer_config,\ntransformer_config, mixed_precision,\ngrad_scaler_config, pooling, grad_factor"]
    end
    A --> C
    B --> C
```

Sources: [spacy_transformers/layers/_util.py:9-19](), [spacy_transformers/architectures.py:114]()

---

## Full Data Flow Diagram

**Diagram: Data flow from `List[Doc]` to `List[Floats2d]` for each pattern**

```mermaid
flowchart TD
    subgraph "Listener Pattern"
        L_in["List[Doc]"] --> L1["TransformerListener\n.forward()"]
        L1 -- "List[TransformerData]" --> L2["trfs2arrays.forward()\napply_alignment + pooling"]
        L2 -- "List[Floats2d]" --> L_out["downstream model\n(tagger/parser/ner)"]
    end
    subgraph "Embedded Pattern"
        E_in["List[Doc]"] --> E1["TransformerModel\n.forward()"]
        E1 -- "FullTransformerBatch" --> E2["split_trf_batch\n.forward()"]
        E2 -- "List[TransformerData]" --> E3["trfs2arrays.forward()\napply_alignment + pooling"]
        E3 -- "List[Floats2d]" --> E_out["downstream model\n(tagger/parser/ner)"]
    end
```

Sources: [spacy_transformers/architectures.py:40-176](), [spacy_transformers/layers/trfs2arrays.py:24-124](), [spacy_transformers/layers/listener.py:60-87]()

---

## Config Example: Embedded Transformer (v1)

The following config wires a `Tok2VecTransformer.v1` directly into a tagger without a separate `transformer` pipeline component.

```ini
[nlp]
lang = "en"
pipeline = ["tagger"]

[components.tagger]
factory = "tagger"

[components.tagger.model]
@architectures = "spacy.Tagger.v1"
nO = null

[components.tagger.model.tok2vec]
@architectures = "spacy-transformers.Tok2VecTransformer.v1"
name = "distilbert-base-uncased"
tokenizer_config = {"use_fast": false}
grad_factor = 1.0

[components.tagger.model.tok2vec.get_spans]
@span_getters = "spacy-transformers.strided_spans.v1"
window = 256
stride = 256

[components.tagger.model.tok2vec.pooling]
@layers = "reduce_mean.v1"
```

Sources: [spacy_transformers/tests/test_tok2vectransformer.py:15-42]()

---

## Choosing Between Patterns

| Consideration | Use `TransformerListener.v1` | Use `Tok2VecTransformer.vN` |
|---|---|---|
| Multiple downstream components | Yes — all share one transformer | No — each component runs its own transformer |
| Single downstream component | Works, but adds complexity | Simpler configuration |
| Writing transformer output to `doc._.trf_data` | Yes (via upstream `Transformer` component) | No |
| Mixed-precision (AMP) | Supported via `TransformerModel.v3` upstream | Supported directly in v3 |
| Pipeline portability (no separate `transformer` component required) | No | Yes |

For multi-component pipelines (e.g. joint tagger + parser + NER), the listener pattern is the standard approach. See the example configs documented in [Example Pipeline Configurations](#6.2).

---

# Page: Internal Implementation

# Internal Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [spacy_transformers/layers/hf_shim.py](spacy_transformers/layers/hf_shim.py)
- [spacy_transformers/layers/hf_wrapper.py](spacy_transformers/layers/hf_wrapper.py)
- [spacy_transformers/layers/transformer_model.py](spacy_transformers/layers/transformer_model.py)
- [spacy_transformers/tests/test_model_sequence_classification.py](spacy_transformers/tests/test_model_sequence_classification.py)
- [spacy_transformers/util.py](spacy_transformers/util.py)

</details>



This page is an overview of the internal layer stack that processes `Doc` objects through a Hugging Face transformer and returns aligned token embeddings. It covers four subsystems: the `TransformerModel` Thinc layer, the `HFShim`/`HFWrapper` PyTorch bridge, the data classes that carry state between layers, and the alignment/truncation utilities.

- For the pipeline-level components that *use* these layers (`Transformer`, `TransformerListener`), see [Pipeline Components](#2).
- For the registered architecture factories that construct `TransformerModel` instances, see [Registered Architectures](#3).

---

## Subsystem Overview

The internal stack has four layers of abstraction. Each layer has a single responsibility and communicates with adjacent layers through well-defined data structures.

**Layer stack diagram**

```mermaid
flowchart TD
    A["Transformer pipeline component\n(spacy_transformers/pipeline/tok2vec_listener.py)"]
    B["TransformerModel\n(spacy_transformers/layers/transformer_model.py)"]
    C["HFWrapper\n(spacy_transformers/layers/hf_wrapper.py)"]
    D["HFShim\n(spacy_transformers/layers/hf_shim.py)"]
    E["HF PyTorch model\n(transformers.AutoModel)"]

    A -->|"List[Doc]"| B
    B -->|"WordpieceBatch"| C
    C -->|"ArgsKwargs (PyTorch tensors)"| D
    D -->|"forward()"| E
    E -->|"ModelOutput"| D
    D -->|"ModelOutput"| C
    C -->|"ModelOutput"| B
    B -->|"FullTransformerBatch"| A
```

Sources: [spacy_transformers/layers/transformer_model.py:24-100](), [spacy_transformers/layers/hf_wrapper.py:1-65](), [spacy_transformers/layers/hf_shim.py:18-50]()

---

## Key Components

| Component | Type | File | Responsibility |
|---|---|---|---|
| `TransformerModel` | `thinc.Model` subclass | `layers/transformer_model.py` | Span extraction, tokenization, alignment, truncation, output assembly |
| `HFWrapper` | `@registry.layers` factory → `thinc.Model` | `layers/hf_wrapper.py` | Bridges Thinc's `Model` API to `HFShim` |
| `HFShim` | `PyTorchShim` subclass | `layers/hf_shim.py` | Owns the HF model/tokenizer, handles serialization |
| `HFObjects` | dataclass | `data_classes.py` | Container for tokenizer, transformer, vocab bytes, and init configs |
| `WordpieceBatch` | dataclass | `data_classes.py` | Padded arrays of token IDs, attention masks, and token strings |
| `FullTransformerBatch` | dataclass | `data_classes.py` | Spans, wordpieces, raw model output, and alignment mapping |
| `get_alignment` / `get_alignment_via_offset_mapping` | functions | `align.py` | Map spaCy token positions to subword token positions |
| `truncate_oversize_splits` | function | `truncate.py` | Drop wordpiece tokens exceeding the model's max sequence length |

---

## Ownership and Containment

The following diagram shows how objects own each other at runtime, using exact field and attribute names from the codebase.

**Object containment diagram**

```mermaid
flowchart LR
    TM["TransformerModel\n.layers[0]"]
    HFW["HFWrapper Model\n.shims[0]"]
    HFS["HFShim\n._hfmodel\n._model"]
    HFO["HFObjects\n.tokenizer\n.transformer\n.vocab_file_contents"]
    PT["PyTorch model\n(AutoModel)"]

    TM -->|".layers[0]"| HFW
    HFW -->|".shims[0]"| HFS
    HFS -->|"._hfmodel"| HFO
    HFS -->|"._model"| PT
    HFO -->|".transformer"| PT
```

Sources: [spacy_transformers/layers/transformer_model.py:44-67](), [spacy_transformers/layers/transformer_model.py:69-83](), [spacy_transformers/layers/hf_shim.py:18-48]()

The `TransformerModel` constructor initializes an empty `HFObjects` (with `None` fields) and passes it to `HFWrapper`, which wraps it in an `HFShim`. The actual model weights are loaded later during the `init` phase by `huggingface_from_pretrained`.

---

## Data Flow

### Forward Pass

The `forward` function in `transformer_model.py` orchestrates the full pipeline:

1. **Span extraction** — `get_spans(docs)` produces `nested_spans: List[List[Span]]`. Each span is a contiguous segment of a `Doc`, allowing long documents to be split.
2. **Tokenization** — `huggingface_tokenize(tokenizer, texts)` applies the HF tokenizer to the flat list of span texts, returning a `BatchEncoding` with NumPy arrays.
3. **WordpieceBatch construction** — `WordpieceBatch.from_batch_encoding(batch_encoding)` wraps the encoding into a typed container.
4. **Alignment** — `get_alignment_via_offset_mapping` (for fast tokenizers) or `get_alignment` (for slow tokenizers) builds a `Ragged` array mapping spaCy token indices to wordpiece indices.
5. **Truncation** — `truncate_oversize_splits` trims wordpieces and alignment data to respect `tokenizer.model_max_length`.
6. **HF forward pass** — `transformer(wordpieces, is_train)` calls `HFWrapper`, which calls `HFShim`, which calls the PyTorch model.
7. **Output assembly** — A `FullTransformerBatch` is constructed from spans, wordpieces, model output (`ModelOutput`), and alignment.

```mermaid
sequenceDiagram
    participant F as "forward()"
    participant GS as "get_spans"
    participant HT as "huggingface_tokenize"
    participant WB as "WordpieceBatch.from_batch_encoding"
    participant GA as "get_alignment*"
    participant TR as "truncate_oversize_splits"
    participant HFW as "HFWrapper(wordpieces)"
    participant OUT as "FullTransformerBatch"

    F->>GS: "docs"
    GS-->>F: "nested_spans"
    F->>HT: "flat span texts"
    HT-->>F: "BatchEncoding (NumPy)"
    F->>WB: "BatchEncoding"
    WB-->>F: "WordpieceBatch"
    F->>GA: "flat_spans, offset_mapping or strings"
    GA-->>F: "Ragged align"
    F->>TR: "WordpieceBatch, align, max_length"
    TR-->>F: "truncated WordpieceBatch, align"
    F->>HFW: "WordpieceBatch"
    HFW-->>F: "ModelOutput, bp_tensors"
    F->>OUT: "spans, wordpieces, model_output, align"
    OUT-->>F: "FullTransformerBatch"
```

Sources: [spacy_transformers/layers/transformer_model.py:167-219]()

### Backward Pass

The `backprop_transformer` closure captures `bp_tensors`. When called with a `FullTransformerBatch` gradient, it calls `bp_tensors(d_output.model_output)`, which propagates gradients back through the PyTorch autograd graph via `HFShim`.

Sources: [spacy_transformers/layers/transformer_model.py:211-218]()

---

## Initialization

When `TransformerModel.init()` is called:

1. `huggingface_from_pretrained(name, tok_cfg, trf_cfg)` downloads and instantiates the tokenizer and model, returning an `HFObjects`.
2. `set_pytorch_transformer(model, hf_model)` installs this into the `HFShim` and sets `model.attrs["has_transformer"] = True`.
3. A dummy forward pass over `WordpieceBatch` is run to infer the hidden dimension, which is stored as `model.set_dim("nO", ...)`.

If real `Doc` objects are provided as `X`, they are used for the dummy pass (including full alignment and truncation). Otherwise, two placeholder texts (`"hello world"`, `"foo bar"`) are used.

Sources: [spacy_transformers/layers/transformer_model.py:125-164]()

---

## Input/Output Conversion

`HFWrapper` uses two converter functions defined in `transformer_model.py` to bridge Thinc's API and the HF PyTorch model:

| Function | Direction | What it does |
|---|---|---|
| `_convert_transformer_inputs` | `WordpieceBatch` → `ArgsKwargs` | Converts NumPy arrays (`input_ids`, `attention_mask`, optional `token_type_ids`) to PyTorch tensors on the correct device |
| `_convert_transformer_outputs` | `(inputs, ModelOutput)` → `ModelOutput` | Passes the `ModelOutput` through; the backprop callback constructs `ArgsKwargs` for `torch.autograd.backward` |

Sources: [spacy_transformers/layers/transformer_model.py:222-244]()

---

## Serialization

Model weights and tokenizer state are serialized through `HFShim.to_bytes` and `HFShim.from_bytes`. The format is a `msgpack`-encoded dict with the following keys:

| Key | Content |
|---|---|
| `config` | HF model config as a plain dict (via `config.to_dict()`) |
| `state` | PyTorch `state_dict` serialized to bytes via `torch.save` |
| `tokenizer` | Dict of tokenizer files (saved via `tokenizer.save_pretrained`) plus a `kwargs` entry for `use_fast` |
| `_init_tokenizer_config` | Stored for the uninitialized case |
| `_init_transformer_config` | Stored for the uninitialized case |

On `from_bytes`, the config is written to a temp directory, the tokenizer and model are reconstructed via `config_cls.from_pretrained` / `model_cls.from_config`, and weights are loaded with a fallback to `strict=False` if a version mismatch is detected.

Sources: [spacy_transformers/layers/hf_shim.py:50-150]()

---

## Subsystem Detail Pages

Each subsystem described above has its own dedicated page:

- **[TransformerModel Layer](#4.1)** — Full constructor, `init`, `forward`, and GPU memory utilities.
- **[HFShim and HFWrapper](#4.2)** — Serialization protocol, `PyTorchGradScaler` integration, and the `HFWrapper` factory.
- **[Data Classes](#4.3)** — `WordpieceBatch`, `TransformerData`, `FullTransformerBatch`, `HFObjects` fields and factory methods.
- **[Token Alignment and Truncation](#4.4)** — `get_alignment`, `apply_alignment`, `get_span2wp_from_offset_mapping`, `truncate_oversize_splits`.

---

# Page: TransformerModel Layer

# TransformerModel Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_transformers/layers/transformer_model.py](spacy_transformers/layers/transformer_model.py)
- [spacy_transformers/tests/test_model_wrapper.py](spacy_transformers/tests/test_model_wrapper.py)
- [spacy_transformers/util.py](spacy_transformers/util.py)

</details>



This page documents the `TransformerModel` Thinc `Model` subclass defined in [spacy_transformers/layers/transformer_model.py](). It covers the class constructor, the initialization phase that loads pretrained weights and infers output dimensions, the full forward-pass data flow, and the internal adapter functions that bridge Thinc and Hugging Face. For the `HFShim`/`HFWrapper` layers that `TransformerModel` delegates to internally, see [4.2](#4.2). For the data classes (`FullTransformerBatch`, `WordpieceBatch`, etc.) that appear throughout this page, see [4.3](#4.3). For the alignment and truncation subsystems, see [4.4](#4.4).

---

## Role in the Stack

`TransformerModel` is the central Thinc layer. Every registered architecture (`TransformerModel.v1/v2/v3`) ultimately instantiates this class. It owns the span-splitting strategy, drives HF tokenization, manages alignment, and wraps the HF model forward pass inside a differentiable Thinc node.

**Class hierarchy diagram — TransformerModel and its composition**

```mermaid
graph TD
    TM["TransformerModel\n(thinc Model subclass)"]
    HFW["HFWrapper\n(thinc Model, layers[0])"]
    HFS["HFShim\n(PyTorchShim, shims[0])"]
    HFO["HFObjects\n(_hfmodel)"]
    TK["HF Tokenizer\n(tokenizer)"]
    TR["HF Transformer\n(transformer)"]

    TM -->|"layers[0]"| HFW
    HFW -->|"shims[0]"| HFS
    HFS -->|"_hfmodel"| HFO
    HFO -->|"tokenizer"| TK
    HFO -->|"transformer"| TR
```

Sources: [spacy_transformers/layers/transformer_model.py:24-101]()

---

## Constructor

`TransformerModel.__init__` does not load any weights. It only wires up the Thinc `Model` graph.

```
TransformerModel(
    name,
    get_spans,
    tokenizer_config={},
    transformer_config={},
    mixed_precision=False,
    grad_scaler_config={},
)
```

| Parameter | Type | Description |
|---|---|---|
| `name` | `str` | HF model name or local path (e.g. `"bert-base-cased"`) |
| `get_spans` | `Callable[[List[Doc]], List[List[Span]]]` | Span-getter strategy; controls how long docs are split before tokenization |
| `tokenizer_config` | `dict` | Passed verbatim to `AutoTokenizer.from_pretrained` |
| `transformer_config` | `dict` | Passed to `AutoConfig.from_pretrained` (and thus the transformer forward pass) |
| `mixed_precision` | `bool` | Enables AMP via `PyTorchGradScaler` inside `HFWrapper` |
| `grad_scaler_config` | `dict` | Kwargs for `PyTorchGradScaler` |

Internally, the constructor:
1. Creates a placeholder `HFObjects(None, None, None, ...)` — tokenizer/transformer are not yet loaded.
2. Creates an `HFWrapper` layer with `_convert_transformer_inputs` and `_convert_transformer_outputs` as adapters.
3. Calls `super().__init__("transformer", forward, init=init, ...)` registering the `forward` and `init` functions.

Key attrs stored on the model:

| Attr key | Value |
|---|---|
| `"get_spans"` | The span getter callable |
| `"name"` | HF model identifier |
| `"set_transformer"` | `set_pytorch_transformer` function |
| `"has_transformer"` | `False` initially |
| `"flush_cache_chance"` | `0.0` (probability of calling `torch.cuda.empty_cache`) |
| `"replace_listener"` | Utility for listener replacement |
| `"replace_listener_cfg"` | Utility for listener config replacement |

The dim `"nO"` starts as `None` and is filled in during `init`.

Sources: [spacy_transformers/layers/transformer_model.py:24-67]()

---

## Properties

`TransformerModel` exposes convenience properties that drill through the layer/shim chain:

| Property | Returns |
|---|---|
| `.tokenizer` | `layers[0].shims[0]._hfmodel.tokenizer` |
| `.transformer` | `layers[0].shims[0]._hfmodel.transformer` |
| `._init_tokenizer_config` | `layers[0].shims[0]._hfmodel._init_tokenizer_config` |
| `._init_transformer_config` | `layers[0].shims[0]._hfmodel._init_transformer_config` |

Sources: [spacy_transformers/layers/transformer_model.py:69-83]()

---

## Initialization Phase

The `init` function is called automatically by Thinc when `model.initialize(X=docs)` is invoked.

**Init flow diagram**

```mermaid
flowchart TD
    A["init(model, X, Y)"]
    B{"has_transformer?"}
    C["huggingface_from_pretrained\n(name, tok_cfg, trf_cfg)"]
    D["set_pytorch_transformer\n(model, hf_model)"]
    E{"X provided?"}
    F1["Run full tokenize+align\non X docs (real data)"]
    F2["Tokenize dummy texts\n'hello world', 'foo bar'"]
    G["model.layers[0].initialize\n(X=wordpieces)"]
    H["model.layers[0].predict\n(wordpieces)"]
    I["model.set_dim('nO',\nlast_hidden_state.shape[-1])"]

    A --> B
    B -->|"True"| Z["return early"]
    B -->|"False"| C
    C --> D
    D --> E
    E -->|"Yes"| F1
    E -->|"No"| F2
    F1 --> G
    F2 --> G
    G --> H
    H --> I
```

**`huggingface_from_pretrained`** [spacy_transformers/layers/transformer_model.py:247-277]()

This function loads all HF artifacts and returns an `HFObjects` instance:

1. Calls `AutoTokenizer.from_pretrained(str_path, **tok_config)`.
2. If the tokenizer has a `vocab_file` attribute, reads its contents into `vocab_file_contents` for later serialization.
3. Forces `trf_config["return_dict"] = True` — required so output is a `ModelOutput` mapping.
4. Calls `AutoConfig.from_pretrained(str_path, **trf_config)`.
5. Calls `AutoModel.from_pretrained(str_path, config=config)`.
6. Moves the transformer to the Thinc default device via `get_torch_default_device()`.
7. Returns `HFObjects(tokenizer, transformer, vocab_file_contents)`.

**`set_pytorch_transformer`** [spacy_transformers/layers/transformer_model.py:114-122]()

Writes the loaded model objects into the shim, sets `has_transformer = True`, and fills `dim["nO"]` from `transformer.config.hidden_size`.

**Dummy forward pass**

After loading, `init` calls `model.layers[0].initialize` then `model.layers[0].predict` on a `WordpieceBatch`. This executes a real forward pass through the HF transformer, and the result's `last_hidden_state.shape[-1]` is used to confirm or override the `"nO"` dim. This is necessary because `transformer.config.hidden_size` may not match the actual output size for all model architectures.

Sources: [spacy_transformers/layers/transformer_model.py:125-164]()

---

## Forward Pass

The `forward` function [spacy_transformers/layers/transformer_model.py:167-219]() handles inference and training. It takes a list of spaCy `Doc` objects and returns a `(FullTransformerBatch, backprop_fn)` pair.

**Forward pass data flow diagram**

```mermaid
flowchart TD
    DOCS["List[Doc]"]
    GS["get_spans(docs)\n→ nested_spans"]
    FLAT["flat_spans\n(flattened List[Span])"]
    FLUSH["maybe_flush_pytorch_cache()"]
    TOK["huggingface_tokenize\n(tokenizer, span_texts)\n→ batch_encoding (BatchEncoding)"]
    WP["WordpieceBatch.from_batch_encoding\n(batch_encoding)"]
    ALIGN["get_alignment_via_offset_mapping\nor get_alignment\n→ align (Ragged)"]
    TRUNC["truncate_oversize_splits\n(wordpieces, align, model_max_length)"]
    FWD["transformer(wordpieces, is_train)\n→ (model_output, bp_tensors)"]
    OUT["FullTransformerBatch\n(spans, wordpieces, model_output, align)"]
    BP["backprop_transformer\n→ bp_tensors(d_output.model_output)"]

    DOCS --> GS
    GS --> FLAT
    FLAT --> FLUSH
    FLUSH --> TOK
    TOK --> WP
    TOK --> ALIGN
    WP --> ALIGN
    ALIGN --> TRUNC
    WP --> TRUNC
    TRUNC --> FWD
    FWD --> OUT
    OUT --> BP
```

### Step-by-step

1. **Span extraction** — `get_spans(docs)` returns a nested list `nested_spans: List[List[Span]]`. This is flattened into `flat_spans` for batch tokenization.

2. **Cache flush** — `maybe_flush_pytorch_cache` is called with `flush_cache_chance` (default `0.0`). Enable by setting the attr to a non-zero probability.

3. **Tokenization** — `huggingface_tokenize(tokenizer, [span.text for span in flat_spans])` [spacy_transformers/layers/transformer_model.py:280-300]() calls the HF tokenizer with:
   - `add_special_tokens=True`
   - `return_attention_mask=True`
   - `return_offsets_mapping=True` only for fast tokenizers (`PreTrainedTokenizerFast`)
   - `return_tensors="np"` — NumPy arrays, not PyTorch tensors, to avoid unnecessary device transfers
   - `padding="longest"`
   - `return_token_type_ids=None` — lets the model pick its default

   The function also adds `"input_texts"` (list of token strings per sequence) and `"pad_token"` to the `BatchEncoding`.

4. **WordpieceBatch construction** — `WordpieceBatch.from_batch_encoding(batch_encoding)` converts the numpy arrays into the internal data class.

5. **Alignment** — If `batch_encoding` contains `"offset_mapping"` (fast tokenizers), `get_alignment_via_offset_mapping` is used. Otherwise, `get_alignment` falls back to string matching. Both return a `Ragged` structure mapping spaCy token indices to wordpiece indices.

6. **Truncation** — `truncate_oversize_splits(wordpieces, align, tokenizer.model_max_length)` trims sequences that exceed the model's maximum length. See [4.4](#4.4).

7. **HF forward pass** — `transformer(wordpieces, is_train)` calls `HFWrapper.__call__`, which routes through `_convert_transformer_inputs` → HF model → `_convert_transformer_outputs`, returning `(model_output: ModelOutput, bp_tensors: Callable)`.

8. **Output assembly** — A `FullTransformerBatch` is built from `spans`, `wordpieces`, `model_output`, and `align`.

9. **Backprop closure** — The returned `backprop_transformer` closure calls `bp_tensors(d_output.model_output)` and returns the original `docs` (gradients flow through PyTorch, not back into the Doc objects).

Sources: [spacy_transformers/layers/transformer_model.py:167-219]()

---

## HF Adapter Functions

These two functions adapt between the Thinc/`WordpieceBatch` world and the Hugging Face world. They are passed into `HFWrapper` as `convert_inputs` and `convert_outputs`.

### `_convert_transformer_inputs`

[spacy_transformers/layers/transformer_model.py:222-232]()

Converts a `WordpieceBatch` into an `ArgsKwargs` suitable for the HF transformer `forward()`:

| `WordpieceBatch` field | HF kwarg | Notes |
|---|---|---|
| `wps.input_ids` | `input_ids` | Moved to the HF model's device |
| `wps.attention_mask` | `attention_mask` | Moved to the HF model's device |
| `wps.token_type_ids` | `token_type_ids` | Only included if not `None` |

Returns `(ArgsKwargs, lambda dX: [])` — the backward function for the input conversion is a no-op because gradients with respect to the integer input IDs are not meaningful.

### `_convert_transformer_outputs`

[spacy_transformers/layers/transformer_model.py:235-244]()

Receives the `(inputs, model_output)` pair from `HFWrapper` and returns the `ModelOutput` directly, along with a backprop closure:

The backprop closure builds `ArgsKwargs(args=(model_output.last_hidden_state,), kwargs={"grad_tensors": d_model_output.values()})`, which is what PyTorch's autograd needs to perform the backward pass on `last_hidden_state`.

**Adapter flow diagram**

```mermaid
flowchart LR
    WPB["WordpieceBatch"]
    CI["_convert_transformer_inputs\n→ ArgsKwargs"]
    HFM["HF transformer\nforward()"]
    CO["_convert_transformer_outputs\n→ ModelOutput"]
    MO["ModelOutput\n(last_hidden_state, ...)"]

    WPB --> CI
    CI --> HFM
    HFM --> CO
    CO --> MO
```

Sources: [spacy_transformers/layers/transformer_model.py:222-244]()

---

## GPU Memory Utilities

The layer provides optional logging hooks to diagnose out-of-memory errors during training.

**`set_logger(model, out_file)`** [spacy_transformers/layers/transformer_model.py:103-111]()

Attaches a Python `logging.Logger` to `model.attrs["logger"]`. When present, `log_gpu_memory` is called at these points during `forward`:

| Checkpoint | Message |
|---|---|
| Before HF forward | `"begin forward"` |
| After HF forward | `"after forward"` |
| Before returning | `"return from forward"` |
| Before backprop | `"Begin backprop"` |
| After backprop | `"After backprop"` |

**`maybe_flush_pytorch_cache(chance)`** [spacy_transformers/util.py:77-85]()

Calls `torch.cuda.empty_cache()` with the given probability. Controlled by `model.attrs["flush_cache_chance"]` (default `0.0`). Set to a non-zero value if GPU memory fragmentation becomes an issue during training.

`log_gpu_memory` and `log_batch_size` helpers are imported from `spacy_transformers.util` and emit `torch.cuda.memory_allocated()` and batch shape info respectively.

Sources: [spacy_transformers/layers/transformer_model.py:103-111](), [spacy_transformers/util.py:77-85](), [spacy_transformers/util.py:131-143]()

---

## `copy()`

[spacy_transformers/layers/transformer_model.py:85-100]()

`TransformerModel.copy()` creates a new `TransformerModel` with a distinct Thinc `model.id`, deep-copying params, dims, and `layers[0]` (the `HFWrapper`). It does **not** deep-copy the HF model weights through Python's normal pickling path; it relies on `copy.deepcopy(self.layers[0])` which in turn copies the `HFShim`.

---

## Summary of Key Functions

| Function | Location | Role |
|---|---|---|
| `TransformerModel.__init__` | [transformer_model.py:25-67]() | Wire up Thinc graph; no weight loading |
| `init` | [transformer_model.py:125-164]() | Load HF weights, run dummy forward, set `nO` dim |
| `forward` | [transformer_model.py:167-219]() | Full forward pass: spans → tokenize → align → truncate → HF |
| `huggingface_from_pretrained` | [transformer_model.py:247-277]() | Load HF tokenizer + model into `HFObjects` |
| `huggingface_tokenize` | [transformer_model.py:280-300]() | Batch-tokenize span texts; return NumPy `BatchEncoding` |
| `set_pytorch_transformer` | [transformer_model.py:114-122]() | Inject loaded HF objects into the shim |
| `_convert_transformer_inputs` | [transformer_model.py:222-232]() | `WordpieceBatch` → `ArgsKwargs` for HF forward |
| `_convert_transformer_outputs` | [transformer_model.py:235-244]() | `ModelOutput` → Thinc-compatible output + backprop |
| `set_logger` | [transformer_model.py:103-111]() | Attach GPU memory logger |
| `maybe_flush_pytorch_cache` | [util.py:77-85]() | Probabilistically flush CUDA cache |

---

# Page: HFShim and HFWrapper

# HFShim and HFWrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [spacy_transformers/layers/hf_shim.py](spacy_transformers/layers/hf_shim.py)
- [spacy_transformers/layers/hf_wrapper.py](spacy_transformers/layers/hf_wrapper.py)
- [spacy_transformers/tests/test_model_sequence_classification.py](spacy_transformers/tests/test_model_sequence_classification.py)

</details>



## Purpose and Scope

This page covers the two classes that form the boundary layer between Thinc and Hugging Face: `HFShim` and the `HFWrapper` factory. Together they are responsible for:

- Owning the raw HF transformer, tokenizer, and configuration objects.
- Bridging the Thinc training loop (optimizer steps, gradient scaling) to PyTorch.
- Serializing and deserializing the full model state, including weights and tokenizer files.

For the data classes (`HFObjects`, `WordpieceBatch`, etc.) that `HFShim` stores and manipulates, see [Data Classes](#4.3). For how the outer `TransformerModel` Thinc layer invokes `HFWrapper`, see [TransformerModel Layer](#4.1).

---

## Relationship to Thinc's PyTorch Integration

Thinc's standard mechanism for embedding a PyTorch module inside a Thinc `Model` has three layers:

**Diagram: Thinc PyTorch Integration Stack**

```mermaid
flowchart TB
    A["Thinc Model\n(pt_forward)"] --> B["PyTorchShim\n(base class)"]
    B --> C["HFShim\n(subclass)"]
    C --> D["HFObjects\n(_hfmodel)"]
    D --> E["transformer\n(nn.Module)"]
    D --> F["tokenizer"]
    D --> G["vocab_file_contents"]
```

- `PyTorchShim` (from `thinc`) handles the generic optimizer step and gradient-scaler lifecycle.
- `HFShim` subclasses `PyTorchShim`, adding HF-specific serialization logic and storing the full `HFObjects` container rather than just a bare `nn.Module`.
- `HFWrapper` is the factory function that creates the outer Thinc `Model` with an `HFShim` in its `shims` list.

Sources: [spacy_transformers/layers/hf_shim.py:1-48](), [spacy_transformers/layers/hf_wrapper.py:1-65]()

---

## HFShim

**File:** `spacy_transformers/layers/hf_shim.py`

`HFShim` is a subclass of Thinc's `PyTorchShim`. Its primary responsibilities are:

1. Holding the `HFObjects` bundle (transformer, tokenizer, vocab bytes, init configs).
2. Configuring gradient scaling for mixed-precision training.
3. Implementing `to_bytes` / `from_bytes` for full model serialization.

### Constructor

[spacy_transformers/layers/hf_shim.py:18-48]()

| Parameter | Type | Default | Description |
|---|---|---|---|
| `model` | `HFObjects` | — | Container holding transformer, tokenizer, and init configs |
| `config` | any | `None` | Passed through to `PyTorchShim` |
| `optimizer` | any | `None` | PyTorch optimizer, passed to `PyTorchShim` |
| `mixed_precision` | `bool` | `False` | Enables mixed-precision training |
| `grad_scaler_config` | `dict` | `{}` | Kwargs for `PyTorchGradScaler`; `enabled` is set automatically from `mixed_precision` if absent |
| `config_cls` | class | `AutoConfig` | HF config class used during deserialization |
| `model_cls` | class | `AutoModel` | HF model class used during deserialization |
| `tokenizer_cls` | class | `AutoTokenizer` | HF tokenizer class used during deserialization |

The constructor passes `model.transformer` (the raw `nn.Module`) to `PyTorchShim.__init__`, which stores it as `self._model`. `HFShim` additionally stores the full `HFObjects` as `self._hfmodel` so that the tokenizer and config are available during serialization.

---

### Serialization: `to_bytes`

[spacy_transformers/layers/hf_shim.py:50-87]()

`to_bytes` serializes the entire shim state into a single `bytes` value using `srsly.msgpack_dumps`. The behavior depends on whether the transformer has been loaded:

**Diagram: to_bytes Decision Flow**

```mermaid
flowchart TD
    A["to_bytes()"] --> B{"hf_model.transformer\nis not None?"}
    B -- "Yes (initialized)" --> C["Serialize transformer.config\nto dict"]
    C --> D["Save tokenizer files\nto make_tempdir, read as bytes"]
    D --> E["torch.save(state_dict)\nto BytesIO"]
    E --> F["Pack config + state + tokenizer\ninto msgpack"]
    B -- "No (uninitialized)" --> G["Pack _init_tokenizer_config\nand _init_transformer_config\ninto msgpack"]
    F --> H["Return bytes"]
    G --> H
```

The packed message always has the following keys:

| Key | Initialized value | Uninitialized value |
|---|---|---|
| `config` | `transformer.config.to_dict()` | `{}` |
| `state` | `torch.save(state_dict)` bytes | `{}` |
| `tokenizer` | dict of tokenizer file contents + `kwargs` | `{}` |
| `_init_tokenizer_config` | `{}` | original tokenizer config dict |
| `_init_transformer_config` | `{}` | original transformer config dict |

Sources: [spacy_transformers/layers/hf_shim.py:50-87]()

---

### Serialization: `from_bytes`

[spacy_transformers/layers/hf_shim.py:89-150]()

`from_bytes` deserializes the msgpack payload and restores the shim in-place. It mirrors the two paths of `to_bytes`:

**Diagram: from_bytes Decision Flow**

```mermaid
flowchart TD
    A["from_bytes(bytes_data)"] --> B["srsly.msgpack_loads"]
    B --> C{"config_dict\nnon-empty?"}
    C -- "Yes" --> D["Write config.json\nto make_tempdir"]
    D --> E["config_cls.from_pretrained\n(config.json)"]
    E --> F["Write tokenizer files\nto make_tempdir"]
    F --> G["tokenizer_cls.from_pretrained\n(temp_dir)"]
    G --> H["model_cls.from_config(config)"]
    H --> I["Rebuild HFObjects"]
    I --> J["torch.load state_dict\n(strict=True)"]
    J -- "RuntimeError" --> K["Retry with strict=False\n+ warn user"]
    J --> L["model.to(device)"]
    K --> L
    C -- "No" --> M["Rebuild HFObjects\nwith init configs only"]
```

When loading weights, `HFShim` first attempts `load_state_dict` with `strict=True`. If that raises a `RuntimeError` (typically due to mismatched `transformers` library versions), it retries with `strict=False` and emits a `warnings.warn` advising the user to validate their model.

Sources: [spacy_transformers/layers/hf_shim.py:89-150]()

---

## HFWrapper

**File:** `spacy_transformers/layers/hf_wrapper.py`

`HFWrapper` is registered as `"HFWrapper.v1"` in Thinc's `registry.layers` and is the standard factory used to produce the Thinc `Model` object that sits inside `TransformerModel`.

### Signature

[spacy_transformers/layers/hf_wrapper.py:13-65]()

| Parameter | Type | Default | Description |
|---|---|---|---|
| `hf_model` | `HFObjects` | — | The HF objects container (may be uninitialized at construction time) |
| `convert_inputs` | `Optional[Callable]` | `convert_pytorch_default_inputs` | Maps Thinc inputs to `ArgsKwargs` for PyTorch |
| `convert_outputs` | `Optional[Callable]` | `convert_pytorch_default_outputs` | Maps PyTorch outputs back to Thinc types |
| `mixed_precision` | `bool` | `False` | Forwarded to `HFShim` |
| `grad_scaler_config` | `dict` | `{}` | Forwarded to `HFShim` |
| `config_cls` | class | `AutoConfig` | Forwarded to `HFShim` |
| `model_cls` | class | `AutoModel` | Forwarded to `HFShim` |
| `tokenizer_cls` | class | `AutoTokenizer` | Forwarded to `HFShim` |

### What It Returns

`HFWrapper` constructs and returns a Thinc `Model` with:

- **name**: `"hf-pytorch"`
- **forward function**: `pt_forward` (imported from `thinc.layers.pytorchwrapper`)
- **attrs**: `{"convert_inputs": ..., "convert_outputs": ...}`
- **shims**: `[HFShim(hf_model, ...)]`
- **dims**: `{"nI": None, "nO": None}` (dimensions resolved after initialization)

The forward pass through this model calls `convert_inputs` to produce an `ArgsKwargs` object, passes it through `HFShim` (which delegates to the underlying `nn.Module`), and then calls `convert_outputs` to convert the result back.

**Diagram: HFWrapper Model Structure**

```mermaid
flowchart LR
    subgraph "HFWrapper Model (hf-pytorch)"
        attr1["attrs.convert_inputs\n(Callable)"]
        attr2["attrs.convert_outputs\n(Callable)"]
        shim["shims[0]\nHFShim"]
        fw["forward = pt_forward"]
    end
    shim --> hfobj["HFShim._hfmodel\n(HFObjects)"]
    hfobj --> tr["HFObjects.transformer\n(nn.Module)"]
    hfobj --> tok["HFObjects.tokenizer"]
```

Sources: [spacy_transformers/layers/hf_wrapper.py:13-65]()

---

## Custom Model Class Usage

The `model_cls` parameter allows `HFWrapper` to wrap HF model classes other than `AutoModel`. For example, in `test_model_sequence_classification.py`, `AutoModelForSequenceClassification` is passed as `model_cls`:

[spacy_transformers/tests/test_model_sequence_classification.py:38-46]()

This pattern makes `HFShim`'s deserialization reconstruct the correct model class during `from_bytes`, since the `model_cls` passed to the constructor is used in `from_bytes` as `self.model_cls.from_config(config)`.

Sources: [spacy_transformers/tests/test_model_sequence_classification.py:26-128](), [spacy_transformers/layers/hf_shim.py:111-119]()

---

## Summary of Responsibilities

| Class / Function | File | Responsibility |
|---|---|---|
| `HFShim` | `layers/hf_shim.py` | Own `HFObjects`; handle `to_bytes`/`from_bytes`; configure grad scaler |
| `HFWrapper` | `layers/hf_wrapper.py` | Registered Thinc layer factory; produce `Model("hf-pytorch", ...)` with `HFShim` in shims |
| `PyTorchShim` (Thinc) | _(external)_ | Base class; optimizer step, `_model` lifecycle |
| `HFObjects` | `data_classes.py` | Container for transformer, tokenizer, vocab bytes, and init configs — see [Data Classes](#4.3) |

---

# Page: Data Classes

# Data Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_transformers/data_classes.py](spacy_transformers/data_classes.py)

</details>



This page documents the four core data classes in `spacy_transformers/data_classes.py`: `WordpieceBatch`, `TransformerData`, `FullTransformerBatch`, and `HFObjects`. These classes carry data through the transformer pipeline — from raw subword tokenization output through alignment to per-`Doc` result objects — and handle serialization of that data.

For details on how alignment between spaCy tokens and wordpieces is computed, see [Token Alignment and Truncation](#4.4). For the pipeline components that produce and consume these classes at runtime, see [Transformer Component](#2.1) and [TransformerListener](#2.2).

---

## Class Hierarchy Overview

**Data flow through a forward pass:**

```mermaid
flowchart TD
    HFTokenizer["HF tokenizer output\n(BatchEncoding)"]
    WPB["WordpieceBatch\n(per-span batch)"]
    FTB["FullTransformerBatch\n(spans + wordpieces + model_output + align)"]
    TD["TransformerData\n(per-Doc slice)"]
    DocAttr["doc._.trf_data\n(TransformerData)"]

    HFTokenizer -->|"WordpieceBatch.from_batch_encoding()"| WPB
    WPB --> FTB
    FTB -->|"split_by_doc()"| TD
    TD --> DocAttr
    TD -->|"unsplit_by_doc() (backward)"| FTB
```

Sources: [spacy_transformers/data_classes.py:1-387]()

---

## `WordpieceBatch`

`WordpieceBatch` wraps the output of a Hugging Face tokenizer for a batch of spans. It intentionally avoids using `BatchEncoding` directly (see docstring rationale at [spacy_transformers/data_classes.py:18-34]()) and stores arrays as numpy/cupy rather than PyTorch tensors.

### Fields

| Field | Type | Description |
|---|---|---|
| `strings` | `List[List[str]]` | Wordpiece token strings, one list per span in the batch |
| `input_ids` | `Ints2d` | Integer token IDs, shape `(batch, seq_len)` |
| `attention_mask` | `Floats2d` | Attention mask, shape `(batch, seq_len)` |
| `lengths` | `List[int]` | Unpadded token count per span |
| `token_type_ids` | `Optional[Ints2d]` | Segment IDs for models that use them (e.g. BERT NSP), or `None` |

`lengths` stores the **unpadded** length of each sequence, unlike the `BatchEncoding` equivalent which gives padded lengths.

### Factory Methods

| Method | Description |
|---|---|
| `WordpieceBatch.empty(xp=numpy)` | Returns a zero-size instance with shape `(0, 0)` arrays |
| `WordpieceBatch.zeros(lengths, xp=numpy)` | Returns an instance filled with zeros/ones for the given per-span lengths |
| `WordpieceBatch.from_batch_encoding(token_data)` | Converts a HF `BatchEncoding` (or dict) into a `WordpieceBatch`; arrays are explicitly placed on CPU |

`from_batch_encoding` uses `NumpyOps` to ensure all arrays stay on CPU at allocation time, reducing unnecessary host-to-device copies ([spacy_transformers/data_classes.py:93-118]()).

### Methods

- `__len__`: Returns the number of spans in the batch.
- `__getitem__`: Supports integer and slice indexing, returning a new `WordpieceBatch` for that subset.
- `to_hf_dict()`: Returns a dict with PyTorch tensors (via `xp2torch`), suitable for passing to a HF model.
- `to_dict()` / `from_dict()`: Plain dict serialization for msgpack use.

Sources: [spacy_transformers/data_classes.py:17-136]()

---

## `TransformerData`

`TransformerData` holds the transformer inputs and outputs for a **single `Doc` object**. Instances are assigned to the `doc._.trf_data` custom extension attribute.

### Fields

| Field | Type | Description |
|---|---|---|
| `wordpieces` | `WordpieceBatch` | A slice of the full batch's wordpiece data for this Doc's spans |
| `model_output` | `ModelOutput` | The transformer's output (hidden states, attentions, etc.) sliced for this Doc |
| `align` | `Ragged` | Alignment from spaCy token indices to wordpiece indices |

The `align` field is a Thinc `Ragged` array. `align.lengths[i]` gives the number of wordpieces that spaCy token `i` maps to, and `align[i].dataXd` provides the actual wordpiece indices.

### Properties

| Property | Description |
|---|---|
| `tensors` | Returns `model_output.to_tuple()` — the raw tensor tuple from the transformer |
| `tokens` | **Deprecated.** Returns `wordpieces.to_hf_dict()` |
| `width` | Returns the hidden size from `last_hidden_state.shape[-1]`; raises `ValueError` if not present |

### Factory Methods

| Method | Description |
|---|---|
| `TransformerData.empty()` | Returns an instance with empty `WordpieceBatch`, empty `ModelOutput`, and zero-length `Ragged` |
| `TransformerData.zeros(length, width, xp=numpy)` | Returns a zero-filled instance for the given token count and hidden width; useful for padding/testing |

### Serialization

`TransformerData` supports full round-trip serialization:

- `to_dict()` → nested dict with `wordpieces`, `model_output`, and `align` (as a two-element list `[data, lengths]`)
- `from_dict(msg)` → restores all fields in-place, returns `self`
- `to_bytes()` → msgpack-encodes via `srsly.msgpack_dumps`
- `from_bytes(byte_string)` → msgpack-decodes via `srsly.msgpack_loads`

Two `srsly` hook functions are registered ([spacy_transformers/data_classes.py:227-238]()):

- `serialize_transformer_data` — encoder tagged `"transformerdata"`
- `deserialize_transformer_data` — decoder tagged `"transformerdata"`

These hooks allow `TransformerData` objects to be transparently embedded inside larger msgpack payloads (for example, as `doc._.trf_data` when a `Doc` is serialized).

Sources: [spacy_transformers/data_classes.py:138-238]()

---

## `FullTransformerBatch`

`FullTransformerBatch` holds the **entire batch** of spans, wordpieces, and model outputs for all `Doc` objects processed in a single forward pass. It is the primary return value of the `TransformerModel` layer's forward function.

### Fields

| Field | Type | Description |
|---|---|---|
| `spans` | `List[List[Span]]` | Outer list indexes Docs; inner list contains spans for that Doc |
| `wordpieces` | `WordpieceBatch` | Wordpiece data for all spans across all Docs |
| `model_output` | `ModelOutput` | Raw transformer output for the entire batch |
| `align` | `Ragged` | Alignment from spaCy tokens (across all Docs) to wordpiece indices |
| `cached_doc_data` | `Optional[List[TransformerData]]` | Lazily-computed per-Doc splits; `None` until first access |

### Properties

| Property | Description |
|---|---|
| `tensors` | Returns `model_output.to_tuple()` |
| `tokens` | **Deprecated.** Returns `wordpieces.to_hf_dict()` |
| `doc_data` | Returns `List[TransformerData]`, computing and caching `split_by_doc()` on first access |

### Factory Methods

| Method | Description |
|---|---|
| `FullTransformerBatch.empty(nr_docs)` | Returns an instance with empty spans, wordpieces, model output, and pre-filled `cached_doc_data` of empty `TransformerData` objects |

### Batch Splitting and Reassembly

The two most important methods on this class implement the forward/backward split pattern:

**`split_by_doc() → List[TransformerData]`**

Iterates over `self.spans`, uses `get_token_positions` to find where each span's tokens appear in the batch, then slices `wordpieces`, `model_output` tensors, and `align` for each Doc. Tensor outputs are converted from PyTorch to numpy/cupy via `torch2xp` before slicing. Alignment data indices are adjusted by `prev_tokens` so that indices within each `TransformerData` are Doc-local, not batch-global.

**`unsplit_by_doc(arrays: List[List[Floats3d]]) → FullTransformerBatch`**

The inverse operation, used during the **backward pass**. Takes a list-of-lists of gradient arrays (one sub-list per output tensor, one entry per Doc), vertically stacks them (`xp.vstack`), and wraps the result in a new `FullTransformerBatch` that shares `spans`, `wordpieces`, and `align` from the current instance.

**Split/Reassembly Pattern Diagram:**

```mermaid
flowchart LR
    subgraph "Forward Pass"
        FTB_fwd["FullTransformerBatch\n(all docs, all spans)"]
        TD0["TransformerData\n(Doc 0)"]
        TD1["TransformerData\n(Doc 1)"]
        TDn["TransformerData\n(Doc N)"]
        FTB_fwd -->|"split_by_doc()"| TD0
        FTB_fwd -->|"split_by_doc()"| TD1
        FTB_fwd -->|"split_by_doc()"| TDn
    end
    subgraph "Backward Pass"
        grads0["grads\n(Doc 0)"]
        grads1["grads\n(Doc 1)"]
        gradsn["grads\n(Doc N)"]
        FTB_bwd["FullTransformerBatch\n(reassembled gradients)"]
        grads0 -->|"unsplit_by_doc()"| FTB_bwd
        grads1 -->|"unsplit_by_doc()"| FTB_bwd
        gradsn -->|"unsplit_by_doc()"| FTB_bwd
    end
```

Sources: [spacy_transformers/data_classes.py:241-376]()

---

## `HFObjects`

`HFObjects` is a simple container that groups the three objects loaded from or associated with a Hugging Face model checkpoint. It is owned by `HFShim` (see [HFShim and HFWrapper](#4.2)).

### Fields

| Field | Type | Description |
|---|---|---|
| `tokenizer` | `Any` | HF tokenizer instance (e.g. `AutoTokenizer`) |
| `transformer` | `Any` | HF model instance (e.g. `AutoModel`) |
| `vocab_file_contents` | `Any` | Raw bytes of vocabulary files needed for serialization |
| `_init_tokenizer_config` | `Dict[str, Any]` | Kwargs passed to the tokenizer at initialization (default: `{}`) |
| `_init_transformer_config` | `Dict[str, Any]` | Kwargs passed to the transformer at initialization (default: `{}`) |

`HFObjects` does not implement its own serialization; instead, `HFShim.to_bytes` and `HFShim.from_bytes` handle saving and restoring these objects using HF's own save/load utilities.

Sources: [spacy_transformers/data_classes.py:379-387]()

---

## Relationships Between Classes

```mermaid
classDiagram
    class WordpieceBatch {
        +strings: List~List~str~~
        +input_ids: Ints2d
        +attention_mask: Floats2d
        +lengths: List~int~
        +token_type_ids: Optional~Ints2d~
        +empty(xp) WordpieceBatch
        +zeros(lengths, xp) WordpieceBatch
        +from_batch_encoding(token_data) WordpieceBatch
        +to_hf_dict() Dict
        +to_dict() Dict
        +from_dict(msg) WordpieceBatch
    }
    class TransformerData {
        +wordpieces: WordpieceBatch
        +model_output: ModelOutput
        +align: Ragged
        +empty() TransformerData
        +zeros(length, width, xp) TransformerData
        +to_dict() Dict
        +from_dict(msg) TransformerData
        +to_bytes() bytes
        +from_bytes(b) TransformerData
    }
    class FullTransformerBatch {
        +spans: List~List~Span~~
        +wordpieces: WordpieceBatch
        +model_output: ModelOutput
        +align: Ragged
        +cached_doc_data: Optional~List~TransformerData~~
        +empty(nr_docs) FullTransformerBatch
        +split_by_doc() List~TransformerData~
        +unsplit_by_doc(arrays) FullTransformerBatch
    }
    class HFObjects {
        +tokenizer: Any
        +transformer: Any
        +vocab_file_contents: Any
        +_init_tokenizer_config: Dict
        +_init_transformer_config: Dict
    }

    FullTransformerBatch "1" --> "1" WordpieceBatch : "wordpieces"
    FullTransformerBatch "1" --> "N" TransformerData : "split_by_doc()"
    TransformerData "1" --> "1" WordpieceBatch : "wordpieces"
```

Sources: [spacy_transformers/data_classes.py:1-387]()

---

## Serialization Summary

| Class | `to_dict` | `from_dict` | `to_bytes` | `from_bytes` | srsly hooks |
|---|---|---|---|---|---|
| `WordpieceBatch` | ✓ | ✓ | — | — | — |
| `TransformerData` | ✓ | ✓ | ✓ (msgpack) | ✓ (msgpack) | ✓ |
| `FullTransformerBatch` | — | — | — | — | — |
| `HFObjects` | — | — | — | — | — (handled by `HFShim`) |

`TransformerData.to_dict()` nests a `WordpieceBatch.to_dict()` under `"wordpieces"` and stores `align` as a two-element list `[align.dataXd, align.lengths]`. This allows the entire per-Doc result to be round-tripped through msgpack, which is how `doc._.trf_data` survives `Doc` serialization.

Sources: [spacy_transformers/data_classes.py:120-136](), [spacy_transformers/data_classes.py:205-238]()

---

# Page: Token Alignment and Truncation

# Token Alignment and Truncation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_transformers/tests/test_alignment.py](spacy_transformers/tests/test_alignment.py)
- [spacy_transformers/tests/test_spanners.py](spacy_transformers/tests/test_spanners.py)
- [spacy_transformers/tests/test_truncation.py](spacy_transformers/tests/test_truncation.py)
- [spacy_transformers/truncate.py](spacy_transformers/truncate.py)

</details>



This page documents the alignment subsystem (`spacy_transformers/align.py`) and the truncation subsystem (`spacy_transformers/truncate.py`). These two subsystems solve the fundamental mismatch between spaCy's word-level tokenization and Hugging Face's subword tokenization.

For information on the span splitting strategies that produce the text regions being aligned, see [Span Getters and Annotation Setters](#5). For the data classes (`WordpieceBatch`, `Ragged`, etc.) that alignment and truncation operate on, see [Data Classes](#4.3).

---

## The Problem: Two Incompatible Tokenizations

spaCy tokenizes text into words and punctuation using rule-based logic. Transformer models use subword tokenizers (WordPiece, BPE, SentencePiece) that split words into fragments. These two tokenizations produce different numbers of tokens over the same text, and their boundaries rarely coincide.

**Example**

| Layer | Tokens |
|---|---|
| spaCy | `["playing", "football"]` |
| WordPiece | `["play", "##ing", "foot", "##ball"]` |

Downstream spaCy components (taggers, parsers, NER) expect one vector per spaCy token. The alignment subsystem bridges these two representations.

A second problem emerges at inference time: the span splitter divides text based on spaCy token counts, but the number of wordpieces per token is unpredictable, so a span that looks small in token-count terms can exceed the model's maximum sequence length. The truncation subsystem handles this.

---

## The `Ragged` Data Structure

Both subsystems rely on Thinc's `Ragged` type to represent variable-length mappings. A `Ragged` object consists of:

- `data`: a flat 1-D (or 2-D) array of values
- `lengths`: a 1-D integer array where `lengths[i]` is the number of entries belonging to item `i`

Indexing a `Ragged` with a slice returns another `Ragged` covering that subset.

**Alignment table as `Ragged`**

For the example above with 2 spaCy tokens mapped to 4 wordpieces:

```
data:    [0, 1, 2, 3]   (wordpiece indices)
lengths: [2, 2]         (2 wordpieces per spaCy token)
```

So `align[0]` → wordpieces `[0, 1]` ("play", "##ing") and `align[1]` → wordpieces `[2, 3]`.

Sources: [spacy_transformers/tests/test_alignment.py:12-14](), [spacy_transformers/truncate.py:1-4]()

---

## Alignment Subsystem

### Overview

**Alignment subsystem data flow**

```mermaid
flowchart TD
    spaCy["spaCy Span\n(word tokens)"] --> GA["get_alignment(\n  spans, wp_words\n)"]
    HFTokens["Hugging Face\nwordpiece strings"] --> GA
    GA --> Ragged1["Ragged align\n(token → wp indices)"]

    spaCy2["spaCy Span"] --> GSOM["get_span2wp_from_offset_mapping(\n  span, offset_mapping\n)"]
    OM["offset_mapping\nfrom BatchEncoding"] --> GSOM
    GSOM --> ListAlign["List[List[int]]\n(token → wp indices)"]

    Ragged1 --> AA["apply_alignment(\n  ops, align, X\n)"]
    WordpieceVecs["Wordpiece vectors (X)\nFloats2d"] --> AA
    AA --> RaggedY["Ragged Y\n(per-token, variable-width)"]
    AA --> BackpropFn["get_dX callback"]
```

Sources: [spacy_transformers/tests/test_alignment.py:8-9](), [spacy_transformers/tests/test_alignment.py:44-61]()

---

### `get_alignment`

```
get_alignment(spans, wordpieces) → Ragged
```

Located in `spacy_transformers/align.py` (compiled from `align.pyx`, see [Build System](#7.1)).

**Inputs**

| Parameter | Type | Description |
|---|---|---|
| `spans` | `List[Span]` | spaCy spans (one per split), each containing spaCy tokens |
| `wordpieces` | `List[List[str]]` | wordpiece string sequences, parallel to `spans` |

**Output**

A `Ragged` where:
- `lengths` has one entry per unique spaCy token across all spans
- `data` contains the flat list of wordpiece indices each token maps to

The alignment is computed by matching character content: spaCy token text is matched against the concatenated text of wordpiece strings. This handles cases where wordpiece boundaries don't align with spaCy token boundaries.

**Covered alignment cases**

| spaCy tokens | Wordpieces | Relationship |
|---|---|---|
| `["ab"]` | `["a", "b"]` | 1 spaCy → 2 WP |
| `["a", "b"]` | `["ab"]` | 2 spaCy → 1 WP |
| `["ab", "c"]` | `["a", "bc"]` | crossing boundaries |
| `["ab", "cd"]` | `["a", "bc", "d"]` | many-to-many |

Sources: [spacy_transformers/tests/test_alignment.py:35-61]()

---

### `get_span2wp_from_offset_mapping`

```
get_span2wp_from_offset_mapping(span, offset_mapping) → List[List[int]]
```

An alternative alignment path used when the Hugging Face `BatchEncoding` provides `offset_mapping`. This is more reliable for tokenizers (e.g., RoBERTa, DeBERTa) that produce character-offset mappings directly.

**Inputs**

| Parameter | Type | Description |
|---|---|---|
| `span` | `Span` | A single spaCy span |
| `offset_mapping` | `numpy.ndarray` (shape `[N, 2]`, dtype `i`) | Array of `(start, end)` character offsets from the tokenizer, including special tokens (which have offset `(0, 0)`) |

**Output**

A `List[List[int]]` — one inner list per spaCy token, containing the wordpiece indices that overlap that token's character range.

**Example from tests**

```
words = ["Áaaa"]
offset_mapping = [(0,0), (0,1), (0,1), (1,4), (0,0)]
result = [[1, 2, 3]]   # token "Áaaa" maps to WP indices 1, 2, 3
```

The `(0, 0)` entries correspond to special tokens (CLS, SEP) and are excluded.

Sources: [spacy_transformers/tests/test_alignment.py:85-106]()

---

### `apply_alignment`

```
apply_alignment(ops, align, X) → Tuple[Ragged, Callable]
```

A differentiable operation that gathers wordpiece vectors from the model output array into a per-token `Ragged`.

**Inputs**

| Parameter | Type | Description |
|---|---|---|
| `ops` | `Ops` | Thinc ops backend |
| `align` | `Ragged` | Token-to-wordpiece index mapping |
| `X` | `Floats2d` | Shape `(n_wordpieces, hidden_size)` |

**Outputs**

| Return | Type | Description |
|---|---|---|
| `Y` | `Ragged` | Shape `(n_mappings, hidden_size)` with `lengths` per token |
| `get_dX` | `Callable[[Ragged], Floats2d]` | Backprop function; accumulates gradients from `Y` into `dX` |

After `apply_alignment`, each token has a `Ragged` slice of wordpiece vectors. A pooling function (mean, max, first, last) is then applied to reduce each variable-length slice to a fixed-size vector. That pooling is handled by `trfs2arrays` in the listener layer (see [TransformerListener](#2.2)).

**Shape invariants**

```
Y.data.shape[0]  == align.data.shape[0]   # same number of (token, wp) pairs
Y.lengths.shape[0] == n_spacy_tokens      # one length entry per token
dX.shape         == X.shape               # gradient has same shape as input
```

Sources: [spacy_transformers/tests/test_alignment.py:64-82]()

---

## Truncation Subsystem

### The Problem

The span splitter (e.g., `strided_spans`) divides documents into spans based on spaCy token counts. But the number of wordpieces per token is unknown until tokenization runs. A span of 100 spaCy tokens might produce 200 wordpieces, exceeding the model's `max_length` (typically 512).

### Main Entry Point: `truncate_oversize_splits`

[spacy_transformers/truncate.py:9-43]()

```
truncate_oversize_splits(wordpieces, align, max_length) → Tuple[WordpieceBatch, Ragged]
```

**Inputs**

| Parameter | Type | Description |
|---|---|---|
| `wordpieces` | `WordpieceBatch` | The full (potentially oversize) batch |
| `align` | `Ragged` | Token→wordpiece alignment for this batch |
| `max_length` | `int` | Model's maximum sequence length |

**Short-circuit:** If `wordpieces.input_ids.shape[1] < max_length`, the inputs are returned unchanged.

Otherwise it calls:
1. `_get_truncation_mask_drop_from_end` → boolean mask
2. `_truncate_tokens` → truncated `WordpieceBatch`
3. `_truncate_alignment` → adjusted `Ragged`

Both the tokens and the alignment are truncated consistently so they remain in sync.

---

### Truncation Strategy: Drop From End

[spacy_transformers/truncate.py:46-56]()

The current strategy is **"drop from end"** (strategy `d` in the source comments). The mask is a 2-D boolean array of shape `(n_sequences, max_padded_length)` where:

- Columns `0 … max_length-1` → `True` (keep)
- Columns `max_length …` → `False` (drop)

Alternative strategies are documented in the source but not implemented:

| Strategy | Score | Advantage |
|---|---|---|
| a) Drop ends of longest WP | `position_in_token` | Gives some rep to every token |
| b) Drop middles of longest WP | `min(len-pos, pos)` | Compact representations |
| c) Drop all WP from longest tokens | `length` | Higher % of intact tokens |
| **d) Drop from end of split** | `position_in_split` | Contiguous chunks, simple |

Sources: [spacy_transformers/truncate.py:14-37]()

---

### `_truncate_tokens`

[spacy_transformers/truncate.py:59-85]()

Applies the boolean mask to all fields of `WordpieceBatch`:

- `strings` — filtered list-of-lists
- `input_ids` — masked 2-D array, then reshaped to `(n_seq, new_len)`
- `attention_mask` — same
- `token_type_ids` — same (if present)
- `lengths` — recomputed from filtered `strings`

The internal helper `filter_array` flattens a 2-D array, applies the 1-D mask, and reshapes back. This handles padding correctly because the mask zeros out padding positions simultaneously with oversize positions.

---

### `_truncate_alignment`

[spacy_transformers/truncate.py:88-115]()

Adjusting the alignment after wordpieces are dropped requires three steps:

**Step 1 — Build index remapping**

```
mask = [T, F, F, T, T, ...]
cumsum = [1, 1, 1, 2, 3, ...]
idx_map = cumsum - 1 = [0, 0, 0, 1, 2, ...]
idx_map[~mask] = -1   → [0, -1, -1, 1, 2, ...]
```

The surviving wordpiece that was at absolute position `i` is now at `idx_map[i]`.

**Step 2 — Remap alignment indices**

```python
new_align = idx_map[align.data.ravel()]
new_align = new_align[new_align >= 0]   # remove dropped entries
```

**Step 3 — Recompute lengths**

For each spaCy token, count how many of its wordpiece entries were masked out and subtract from `align.lengths[i]`.

**Invariant preserved:** `truncated_align.lengths.shape[0]` equals `align.lengths.shape[0]` — every spaCy token still has an alignment entry (possibly with length 0 if all its wordpieces were truncated).

Sources: [spacy_transformers/truncate.py:88-115](), [spacy_transformers/tests/test_truncation.py:88-118]()

---

### Truncation Data Flow

**Truncation subsystem internals**

```mermaid
flowchart TD
    WPB["WordpieceBatch\n(oversize)"] --> TOS["truncate_oversize_splits(\n  wordpieces, align, max_length\n)"]
    AlignIn["Ragged align\n(original)"] --> TOS
    ML["max_length: int"] --> TOS

    TOS --> CheckSize{"input_ids.shape[1]\n< max_length?"}
    CheckSize -- "yes" --> PassThrough["return unchanged"]
    CheckSize -- "no" --> MASK["_get_truncation_mask_drop_from_end(\n  shape, lengths, align, max_length\n)"]

    MASK --> BoolMask["bool mask\nshape (n_seq, padded_len)"]
    BoolMask --> TT["_truncate_tokens(\n  wordpieces, mask\n)"]
    BoolMask --> TA["_truncate_alignment(\n  align, mask\n)"]

    TT --> WPBOut["WordpieceBatch\n(truncated)"]
    TA --> AlignOut["Ragged align\n(remapped indices)"]
```

Sources: [spacy_transformers/truncate.py:9-115]()

---

## End-to-End Flow

The following diagram shows where alignment and truncation sit in the full forward pass of `TransformerModel` (see [TransformerModel Layer](#4.1)):

**Alignment and truncation in the forward pass**

```mermaid
sequenceDiagram
    participant TM as "TransformerModel\n(forward)"
    participant Tok as "HF Tokenizer"
    participant TR as "truncate_oversize_splits"
    participant GA as "get_alignment\nor get_span2wp_from_offset_mapping"
    participant AA as "apply_alignment"
    participant HF as "HFWrapper\n(model forward)"

    TM->>Tok: "tokenize spans → BatchEncoding"
    Tok-->>TM: "WordpieceBatch + offset_mapping"
    TM->>GA: "spans + wp_strings"
    GA-->>TM: "Ragged align (token→wp)"
    TM->>TR: "WordpieceBatch, align, max_length"
    TR-->>TM: "truncated WordpieceBatch + align"
    TM->>HF: "truncated WordpieceBatch"
    HF-->>TM: "hidden states Floats2d"
    TM->>AA: "ops, align, hidden_states"
    AA-->>TM: "Ragged Y (per-token WP vecs)"
```

Sources: [spacy_transformers/tests/test_alignment.py:1-9](), [spacy_transformers/truncate.py:9-43]()

---

## Summary of Public API

| Symbol | File | Role |
|---|---|---|
| `get_alignment` | `spacy_transformers/align.py` | Character-based token↔wordpiece mapping |
| `get_span2wp_from_offset_mapping` | `spacy_transformers/align.py` | Offset-based token↔wordpiece mapping |
| `apply_alignment` | `spacy_transformers/align.py` | Differentiable gather of WP vectors per token |
| `truncate_oversize_splits` | `spacy_transformers/truncate.py` | Top-level truncation entry point |
| `_get_truncation_mask_drop_from_end` | `spacy_transformers/truncate.py` | Produces drop-from-end boolean mask |
| `_truncate_tokens` | `spacy_transformers/truncate.py` | Applies mask to `WordpieceBatch` fields |
| `_truncate_alignment` | `spacy_transformers/truncate.py` | Remaps alignment indices after drop |

---

# Page: Span Getters and Annotation Setters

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

# Page: Configuration Reference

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

# Page: Package Entry Points and Dependencies

# Package Entry Points and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This page documents the entry points registered by `spacy-transformers` into the spaCy plugin system, and all runtime and optional dependencies declared in [setup.cfg](). It covers what each entry point resolves to, what version constraints are applied to each dependency, and how the CUDA extras work.

For information about the architectures themselves (their parameters, behavior, and versioning), see [Registered Architectures](#3). For build-time dependencies such as Cython and the `align` extension, see [Build System](#7.1).

---

## Entry Points

spaCy uses Python's `entry_points` mechanism to discover plugins at runtime. `spacy-transformers` registers two groups: `spacy_factories` and `spacy_architectures`.

These are declared in [setup.cfg:66-77]().

### `spacy_factories`

The `spacy_factories` group registers pipeline component constructors. Registering here allows spaCy to create the component by name from a config file.

| Entry Point Name | Resolved Symbol |
|---|---|
| `transformer` | `spacy_transformers.pipeline_component:make_transformer` |

The single registered factory is `transformer`, which maps to `make_transformer` in `spacy_transformers/pipeline_component.py`. When a spaCy config file contains `factory = "transformer"`, spaCy calls this function to instantiate the component.

### `spacy_architectures`

The `spacy_architectures` group registers Thinc `Model` factory functions. These are referenced in the `[model]` blocks of spaCy config files.

| Entry Point Name | Resolved Symbol |
|---|---|
| `spacy-transformers.TransformerListener.v1` | `spacy_transformers:architectures.transformer_listener_tok2vec_v1` |
| `spacy-transformers.Tok2VecTransformer.v1` | `spacy_transformers:architectures.transformer_tok2vec_v1` |
| `spacy-transformers.Tok2VecTransformer.v2` | `spacy_transformers:architectures.transformer_tok2vec_v2` |
| `spacy-transformers.Tok2VecTransformer.v3` | `spacy_transformers:architectures.transformer_tok2vec_v3` |
| `spacy-transformers.TransformerModel.v1` | `spacy_transformers:architectures.create_TransformerModel_v1` |
| `spacy-transformers.TransformerModel.v2` | `spacy_transformers:architectures.create_TransformerModel_v2` |
| `spacy-transformers.TransformerModel.v3` | `spacy_transformers:architectures.create_TransformerModel_v3` |

The naming convention is `<namespace>.<ClassName>.<vN>`. The namespace is always `spacy-transformers`.

**Entry Point Resolution Diagram**

```mermaid
flowchart LR
    cfg["spaCy config file"]
    
    subgraph "spacy_factories group"
        f1["\"transformer\""]
    end

    subgraph "spacy_architectures group"
        a1["\"spacy-transformers.TransformerListener.v1\""]
        a2["\"spacy-transformers.Tok2VecTransformer.v1/v2/v3\""]
        a3["\"spacy-transformers.TransformerModel.v1/v2/v3\""]
    end

    subgraph "spacy_transformers package"
        make_transformer["make_transformer\n(pipeline_component.py)"]
        tlv1["transformer_listener_tok2vec_v1\n(architectures)"]
        tt["transformer_tok2vec_v1/v2/v3\n(architectures)"]
        tm["create_TransformerModel_v1/v2/v3\n(architectures)"]
    end

    cfg --> f1
    cfg --> a1
    cfg --> a2
    cfg --> a3

    f1 --> make_transformer
    a1 --> tlv1
    a2 --> tt
    a3 --> tm
```

Sources: [setup.cfg:66-77]()

---

## Runtime Dependencies

These are declared under `install_requires` in [setup.cfg:32-40]() and are installed automatically when `pip install spacy-transformers` is run.

| Package | Version Constraint | Purpose |
|---|---|---|
| `spacy` | `>=3.5.0,<4.1.0` | Core NLP framework; provides `Language`, config system, and `Tok2Vec` interface |
| `numpy` | `>=1.15.0` (Python <3.9) / `>=1.19.0` (Python >=3.9) | Array operations; required by Thinc and the alignment layer |
| `transformers` | `>=3.4.0,<4.53.3` | Hugging Face Transformers; provides pretrained model classes and `AutoTokenizer` |
| `torch` | `>=1.8.0` | PyTorch; the underlying deep learning backend for all HF models |
| `srsly` | `>=2.4.0,<3.0.0` | Serialization utilities (JSON, MessagePack); used in data class `to_dict`/`from_dict` |
| `spacy-alignments` | `>=0.7.2,<1.0.0` | Fast token-to-wordpiece alignment; backs the `get_alignment` subsystem |
| `dataclasses` | `>=0.6,<1.0` (Python <3.7 only) | Backport of `dataclasses` for older Python versions |

**Dependency Relationship Diagram**

```mermaid
flowchart TD
    spacy_transformers["spacy_transformers"]

    spacy["spacy\n>=3.5.0,<4.1.0"]
    thinc["thinc\n(transitive via spacy)"]
    transformers_pkg["transformers\n>=3.4.0,<4.53.3"]
    torch["torch\n>=1.8.0"]
    numpy["numpy\n>=1.19.0"]
    srsly["srsly\n>=2.4.0,<3.0.0"]
    spacy_alignments["spacy-alignments\n>=0.7.2,<1.0.0"]

    spacy_transformers --> spacy
    spacy_transformers --> transformers_pkg
    spacy_transformers --> torch
    spacy_transformers --> numpy
    spacy_transformers --> srsly
    spacy_transformers --> spacy_alignments

    spacy --> thinc
    transformers_pkg --> torch
```

Sources: [setup.cfg:32-40](), [requirements.txt:1-7]()

### Notes on Key Constraints

- **`spacy<4.1.0`** — The package is designed for the spaCy v3 API. The `Transformer` pipeline component extends `TrainablePipe` from spaCy v3, and the entry-point registration system depends on v3 conventions.
- **`transformers<4.53.3`** — An upper bound is pinned to guard against breaking API changes in the Hugging Face library, particularly around `BatchEncoding` and model output structures that `FullTransformerBatch` and `WordpieceBatch` depend on.
- **`torch>=1.8.0`** — This is the minimum version that provides stable support for the mixed-precision `GradScaler` used in `TransformerModel.v3` (see [TransformerModel Architectures](#3.1)).
- **`spacy-alignments>=0.7.2`** — This package provides the Cython-accelerated alignment routines used in `get_alignment`. It is a separate compiled package so that the core alignment logic does not need to be re-compiled as part of `spacy-transformers` itself.

---

## Optional CUDA Extras

GPU support requires CuPy. Because CuPy distributes separate wheels for each CUDA version, `spacy-transformers` provides a corresponding optional extra for each supported version.

These are declared in [setup.cfg:42-64]().

| Extra | Installed Package | CUDA Version |
|---|---|---|
| `cuda` | `cupy>=5.0.0b4` | Any (generic wheel) |
| `cuda80` | `cupy-cuda80>=5.0.0b4` | CUDA 8.0 |
| `cuda90` | `cupy-cuda90>=5.0.0b4` | CUDA 9.0 |
| `cuda91` | `cupy-cuda91>=5.0.0b4` | CUDA 9.1 |
| `cuda92` | `cupy-cuda92>=5.0.0b4` | CUDA 9.2 |
| `cuda100` | `cupy-cuda100>=5.0.0b4` | CUDA 10.0 |
| `cuda101` | `cupy-cuda101>=5.0.0b4` | CUDA 10.1 |
| `cuda102` | `cupy-cuda102>=5.0.0b4` | CUDA 10.2 |
| `cuda110` | `cupy-cuda110>=5.0.0b4` | CUDA 11.0 |
| `cuda111` | `cupy-cuda111>=5.0.0b4` | CUDA 11.1 |
| `cuda112` | `cupy-cuda112>=5.0.0b4` | CUDA 11.2 |

Install by specifying the extra that matches your CUDA driver version, for example:

```
pip install spacy-transformers[cuda112]
```

CuPy enables Thinc (and thus spaCy and `spacy-transformers`) to allocate arrays directly on the GPU. Without it, the package runs in CPU-only mode regardless of whether PyTorch itself has CUDA support.

Sources: [setup.cfg:42-64]()

---

## Development Dependencies

The following packages are used during development and testing but are not installed as part of the normal package. They are listed in [requirements.txt:8-14]().

| Package | Purpose |
|---|---|
| `cython>=0.25` | Compiles the `align.pyx` Cython extension |
| `pytest>=5.2.0` | Test runner |
| `pytest-cov>=2.7.0,<5.0.0` | Coverage reporting |
| `mypy>=1.0.0,<1.6.0` | Static type checking (Linux/macOS, Python ≥3.7 only) |
| `types-contextvars`, `types-dataclasses` | Type stubs for Python <3.7 backport packages |

Sources: [requirements.txt:8-14]()

---

# Page: Example Pipeline Configurations

# Example Pipeline Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/joint-core-bert.cfg](examples/configs/joint-core-bert.cfg)
- [examples/configs/ner-albert.cfg](examples/configs/ner-albert.cfg)
- [spacy_transformers/architectures.py](spacy_transformers/architectures.py)
- [spacy_transformers/layers/_util.py](spacy_transformers/layers/_util.py)
- [spacy_transformers/tests/test_tok2vectransformer.py](spacy_transformers/tests/test_tok2vectransformer.py)

</details>



This page walks through the bundled example configuration files in `examples/configs/`, explaining how each component section is constructed and how the wiring between a shared transformer and downstream task components works. The focus is on reading and adapting these files — not on the internal mechanics of the layers themselves. For the underlying architecture registrations, see [Registered Architectures](#3). For the `TransformerListener` pattern in detail, see [TransformerListener](#2.2).

---

## Two Configuration Patterns

The bundled examples demonstrate two distinct patterns for using a transformer in a spaCy pipeline:

| Pattern | Config File | Architecture | Use Case |
|---|---|---|---|
| **Multi-task shared transformer** | `joint-core-bert.cfg` | `TransformerModel.v3` + `TransformerListener.v1` | Tagger + Parser + NER share one transformer |
| **Embedded transformer (single task)** | `ner-albert.cfg` | `Tok2VecTransformer.v3` | NER with transformer internal to the component |

The shared-transformer pattern is preferred when training multiple components simultaneously, because all downstream components contribute gradients back to the single transformer model. The embedded pattern is simpler but the transformer is exclusive to one component.

---

## Pattern 1: Multi-Task Shared Transformer (`joint-core-bert.cfg`)

**Source:** [examples/configs/joint-core-bert.cfg:1-150]()

This config trains a four-component pipeline (`transformer`, `tagger`, `parser`, `ner`) where the tagger, parser, and NER each listen to the shared transformer component.

### Pipeline Declaration

[examples/configs/joint-core-bert.cfg:49-53]()

```ini
[nlp]
lang = "en"
pipeline = ["transformer", "tagger", "parser", "ner"]
```

The `transformer` component must appear **first** in the pipeline so that it runs before any listeners during both prediction and training.

### Transformer Component

[examples/configs/joint-core-bert.cfg:66-99]()

```ini
[components.transformer]
factory = "transformer"
max_batch_items = 4096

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

Key parameters:

| Parameter | Value | Purpose |
|---|---|---|
| `factory` | `"transformer"` | Registers this as the upstream `Transformer` pipeline component |
| `max_batch_items` | `4096` | Limits total wordpieces per GPU batch to prevent OOM |
| `name` | `"roberta-base"` | Hugging Face model identifier |
| `tokenizer_config` | `{"use_fast": true}` | Passed directly to the HF tokenizer constructor |
| `transformer_config` | `{"output_attentions": false}` | Passed to the HF model forward call |
| `window` / `stride` | `128` / `96` | Strided span strategy for long documents (overlap = 32 tokens) |

The `get_spans` entry resolves via the `@span_getters` registry to `strided_spans.v1`. A window of 128 with a stride of 96 means adjacent spans overlap by 32 tokens, giving boundary tokens context from both sides.

### Downstream Components

[examples/configs/joint-core-bert.cfg:72-84]()

Each downstream component is declared with its standard spaCy factory:

```ini
[components.tagger]
factory = "tagger"

[components.parser]
factory = "parser"
learn_tokens = false
min_action_freq = 1

[components.ner]
factory = "ner"
learn_tokens = false
min_action_freq = 1
```

Their task models use standard spaCy architectures:

```ini
[components.tagger.model]
@architectures = "spacy.Tagger.v1"

[components.parser.model]
@architectures = "spacy.TransitionBasedParser.v1"
nr_feature_tokens = 8
hidden_width = 64
maxout_pieces = 2
use_upper = false

[components.ner.model]
@architectures = "spacy.TransitionBasedParser.v1"
nr_feature_tokens = 3
hidden_width = 64
maxout_pieces = 2
use_upper = false
```

The parser uses 8 feature tokens (wider context), while NER uses 3. Both use `use_upper = false`, which is the recommended setting when a transformer provides the token representations.

### TransformerListener Wiring

[examples/configs/joint-core-bert.cfg:118-149]()

Each downstream component's `tok2vec` sublayer uses `TransformerListener.v1`:

```ini
[components.tagger.model.tok2vec]
@architectures = "spacy-transformers.TransformerListener.v1"
grad_factor = 1.0

[components.parser.model.tok2vec]
@architectures = "spacy-transformers.TransformerListener.v1"
grad_factor = 1.0

[components.ner.model.tok2vec]
@architectures = "spacy-transformers.TransformerListener.v1"
grad_factor = 1.0
```

Each listener also declares a `pooling` layer that reduces wordpiece vectors to one vector per spaCy token:

```ini
[components.tagger.model.tok2vec.pooling]
@layers = "reduce_mean.v1"

[components.parser.model.tok2vec.pooling]
@layers = "reduce_mean.v1"

[components.ner.model.tok2vec.pooling]
@layers = "reduce_mean.v1"
```

`reduce_mean.v1` averages all wordpiece embeddings aligned to a token. Alternatives include `reduce_last.v1`, `reduce_first.v1`, `reduce_sum.v1`, or `reduce_max.v1`.

Note that `upstream` is not set explicitly, so it defaults to `"*"` (wildcard), which connects to the first `Transformer` component found in the pipeline.

**Diagram: Multi-Task Component Wiring (joint-core-bert.cfg)**

```mermaid
flowchart TD
    subgraph "spaCy Pipeline"
        TRF["transformer\n(factory=transformer)"]
        TAG["tagger\n(factory=tagger)"]
        PAR["parser\n(factory=parser)"]
        NER["ner\n(factory=ner)"]
    end

    subgraph "transformer component"
        TM["TransformerModel.v3\nname=roberta-base"]
        SG["strided_spans.v1\nwindow=128 stride=96"]
        TM --> SG
    end

    subgraph "tagger component"
        TTOK["TransformerListener.v1\ngrad_factor=1.0"]
        TPOOL["reduce_mean.v1"]
        TTAG["spacy.Tagger.v1"]
        TTOK --> TPOOL --> TTAG
    end

    subgraph "parser component"
        PTOK["TransformerListener.v1\ngrad_factor=1.0"]
        PPOOL["reduce_mean.v1"]
        PPAR["spacy.TransitionBasedParser.v1\nnr_feature_tokens=8"]
        PTOK --> PPOOL --> PPAR
    end

    subgraph "ner component"
        NTOK["TransformerListener.v1\ngrad_factor=1.0"]
        NPOOL["reduce_mean.v1"]
        NNER["spacy.TransitionBasedParser.v1\nnr_feature_tokens=3"]
        NTOK --> NPOOL --> NNER
    end

    TRF -->|"listener_map\ncaches FullTransformerBatch"| TTOK
    TRF -->|"listener_map\ncaches FullTransformerBatch"| PTOK
    TRF -->|"listener_map\ncaches FullTransformerBatch"| NTOK
```

Sources: [examples/configs/joint-core-bert.cfg:66-149](), [spacy_transformers/architectures.py:12-44]()

### Training Section

[examples/configs/joint-core-bert.cfg:1-46]()

```ini
[training]
batch_by = "padded"
batch_size = 2000
accumulate_gradient = 3
discard_oversize = true
max_length = 500
dropout = 0.1
```

| Parameter | Value | Notes |
|---|---|---|
| `batch_by` | `"padded"` | Batches by padded size; suitable for variable-length sequences |
| `batch_size` | `2000` | Token count per batch step |
| `accumulate_gradient` | `3` | Gradient accumulation over 3 mini-batches before optimizer step |
| `discard_oversize` | `true` | Skip examples exceeding `max_length` |
| `max_length` | `500` | Per-document token cap during training |
| `use_pytorch_for_gpu_memory` | `true` | Delegates GPU memory to PyTorch allocator |

The optimizer uses `warmup_linear.v1` with `warmup_steps = 250` and `initial_rate = 5e-5`, which is standard for fine-tuning transformer models.

**Score weights** for this joint config prioritize LAS and entity F1 equally, with POS accuracy as a secondary signal:

```ini
score_weights = {"las": 0.4, "ents_f": 0.4, "tags_acc": 0.2}
```

Sources: [examples/configs/joint-core-bert.cfg:1-46]()

---

## Pattern 2: Embedded Transformer (`ner-albert.cfg`)

**Source:** [examples/configs/ner-albert.cfg:1-70]()

This config uses `Tok2VecTransformer.v3` — the transformer is embedded directly inside the NER component's `tok2vec` sublayer. There is no separate `transformer` pipeline component and no listeners.

### Pipeline Declaration

```ini
[nlp]
lang = "en"

[nlp.pipeline.ner]
factory = "ner"
```

Only a single component is declared. The transformer is entirely internal.

### NER Component with Embedded Transformer

[examples/configs/ner-albert.cfg:49-69]()

```ini
[nlp.pipeline.ner.model]
@architectures = "spacy.TransitionBasedParser.v1"
nr_feature_tokens = 3
hidden_width = 128
maxout_pieces = 3
use_upper = false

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

Note: this config uses `@architectures = "spacy.Tok2VecTransformer.v3"` (spaCy namespace) rather than `"spacy-transformers.Tok2VecTransformer.v3"`. ALBERT requires `use_fast: false` for its tokenizer because the fast tokenizer implementation has known alignment issues with ALBERT's SentencePiece vocabulary.

The `window = 256` and `stride = 256` means no overlap between spans — each span is processed independently. This is valid if documents are short enough to fit in a single window.

**Diagram: Embedded Transformer Wiring (ner-albert.cfg)**

```mermaid
flowchart TD
    subgraph "ner component"
        subgraph "tok2vec sublayer (Tok2VecTransformer.v3)"
            TM["TransformerModel\nname=albert-base-v2"]
            STB["split_trf_batch()"]
            T2A["trfs2arrays()\npooling=reduce_mean.v1\ngrad_factor=1.0"]
            SG["strided_spans.v1\nwindow=256 stride=256"]
            TM --> STB --> T2A
            SG -.->|"get_spans"| TM
        end
        NNER["spacy.TransitionBasedParser.v1\nnr_feature_tokens=3\nhidden_width=128"]
        T2A -->|"List[Floats2d]"| NNER
    end
```

Sources: [examples/configs/ner-albert.cfg:49-69](), [spacy_transformers/architectures.py:114-176]()

### Training Section Differences

[examples/configs/ner-albert.cfg:1-41]()

```ini
[training.batch_size]
@schedules = "compounding.v1"
start = 500
stop = 500
compound = 1.001

accumulate_gradient = 2
orth_variant_level = 0.3
gold_preproc = true
```

This config uses a compounding batch size schedule and enables orthographic variant augmentation (`orth_variant_level = 0.3`), which randomly introduces casing and punctuation variations during training.

---

## Side-by-Side Comparison

| Aspect | `joint-core-bert.cfg` | `ner-albert.cfg` |
|---|---|---|
| **Transformer component** | Separate `transformer` factory | Embedded in NER `tok2vec` |
| **Architecture** | `TransformerModel.v3` | `Tok2VecTransformer.v3` |
| **Downstream connection** | `TransformerListener.v1` per component | Direct chain inside `tok2vec` |
| **Model** | `roberta-base` | `albert-base-v2` |
| **Tokenizer** | Fast (`use_fast: true`) | Slow (`use_fast: false`) |
| **Span window** | 128 tokens, stride 96 (overlapping) | 256 tokens, stride 256 (non-overlapping) |
| **Multi-task** | Yes (tagger + parser + NER) | No (NER only) |
| **Gradient sharing** | All three listeners accumulate into one transformer | Transformer gradient is exclusive to NER |
| **Batch strategy** | `batch_by = "padded"`, token budget | Compounding schedule |
| **Gradient accumulation** | 3 | 2 |

---

## Gradient Flow in Multi-Task Config

During training with the shared-transformer setup, gradients from all three listeners are accumulated before the transformer weights are updated.

**Diagram: Gradient Flow During Backpropagation**

```mermaid
sequenceDiagram
    participant "tagger" as "tagger"
    participant "parser" as "parser"
    participant "ner" as "ner"
    participant "TransformerListener" as "TransformerListener (x3)"
    participant "Transformer component" as "Transformer component"

    "tagger"->>+"TransformerListener": "backprop tagger loss"
    "parser"->>+"TransformerListener": "backprop parser loss"
    "ner"->>+"TransformerListener": "backprop ner loss (last listener)"
    "TransformerListener"->>"Transformer component": "accumulated gradient * grad_factor"
    "Transformer component"->>"Transformer component": "update TransformerModel.v3 weights"
```

The last registered listener is responsible for triggering the actual backward pass into the transformer. The `grad_factor = 1.0` on each listener means all three tasks contribute equally to the transformer update. Setting `grad_factor = 0.0` on a listener would freeze the transformer from that component's perspective without affecting others.

Sources: [examples/configs/joint-core-bert.cfg:118-149](), [spacy_transformers/architectures.py:12-44]()

---

## Adapting the Configs

### Switching the Transformer Model

Change `name` in `[components.transformer.model]` (joint config) or `[nlp.pipeline.ner.model.tok2vec]` (embedded config) to any Hugging Face model identifier. When switching model families, also check whether the fast tokenizer is supported (`use_fast`).

### Adjusting Span Strategy

The `get_spans` subsection accepts:
- `strided_spans.v1` — overlapping windows, good for long documents
- `sent_spans.v1` — sentence-level spans, requires a sentence segmenter earlier in the pipeline
- `doc_spans.v1` — whole-document span, only safe if documents are short

For more details on these options, see [Span Getters and Annotation Setters](#5).

### Freezing the Transformer

Set `grad_factor = 0.0` on a `TransformerListener` to prevent that component's loss from updating the transformer. This is useful when fine-tuning only the task head without touching the transformer weights.

### Removing a Component

In the joint config, removing a component (e.g., removing the parser) requires removing both the `[components.parser]` block and its `tok2vec` listener block, and removing `"parser"` from `pipeline` in `[nlp]`.

Sources: [examples/configs/joint-core-bert.cfg:1-150](), [examples/configs/ner-albert.cfg:1-70](), [spacy_transformers/architectures.py:12-44](), [spacy_transformers/layers/_util.py:1-19]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [spacy_transformers/layers/hf_shim.py](spacy_transformers/layers/hf_shim.py)
- [spacy_transformers/layers/hf_wrapper.py](spacy_transformers/layers/hf_wrapper.py)
- [spacy_transformers/tests/test_model_sequence_classification.py](spacy_transformers/tests/test_model_sequence_classification.py)

</details>



This page covers the contributor workflow for the `spacy-transformers` package: setting up a development environment, building the Cython extension from source, running the test suite locally, using type checking, and understanding the CI pipeline.

For details on what the build system compiles and why, see the [Build System](#7.1) page. For the test suite's contents and CI matrix specifics, see [Testing and CI](#7.2).

---

## Development Environment Setup

### Prerequisites

| Requirement | Version Constraint | Notes |
|---|---|---|
| Python | 3.10 – 3.12 (CI tested) | 3.7+ required for mypy |
| Cython | `>=0.25` | Required for building from source |
| spaCy | `>=3.5.0,<4.1.0` | Runtime dependency |
| transformers | `>=3.4.0,<4.53.3` | Must include sentencepiece extra |
| torch | `>=1.8.0` | CPU build is sufficient for tests |
| numpy | `>=1.15.0` | Also used by build step |

Sources: [requirements.txt:1-14]()

---

### Installing from Source

The package contains a compiled Cython extension (`spacy_transformers/align.pyx`) that must be compiled before the package can be imported from a source checkout.

```
# 1. Install build and dev dependencies
python -m pip install -U build pip setuptools wheel
python -m pip install -r requirements.txt --force-reinstall

# 2. Build the sdist (compiles Cython)
python -m build --sdist

# 3. Install the built sdist
pip install dist/<generated-sdist>.tar.gz
```

Alternatively, to install directly in editable/development mode, invoke `setup.py` so that Cython compilation runs in place:

```
python setup.py build_ext --inplace
pip install -e .
```

The extension is declared in `setup.py` as the `spacy_transformers.align` module, compiled from `spacy_transformers/align.pyx` using C++ mode.

Sources: [setup.py:46-64](), [.github/workflows/tests.yml:50-83]()

---

## Build System Overview

The diagram below maps the source files to the Cython compilation pipeline defined in `setup.py`.

**Cython Build Pipeline**

```mermaid
flowchart TD
    A["align.pyx\n(spacy_transformers/)"] --> B["cythonize()\nwith COMPILER_DIRECTIVES"]
    B --> C["Extension: spacy_transformers.align\n(C++ language, numpy include)"]
    C --> D["build_ext_subclass.build_extensions()"]
    D -->|"applies COMPILE_OPTIONS\n(per compiler type)"| E["Compiled .so / .pyd\nshared library"]
    E --> F["Imported as\nspacy_transformers.align"]
```

Sources: [setup.py:12-64]()

**Compiler option dispatch** in `build_ext_options.build_options` selects flags based on `self.compiler.compiler_type`:

| Compiler Type | Extra Compile Args | Extra Link Args |
|---|---|---|
| `msvc` | `/Ox /EHsc` | `-std=c++11` |
| `mingw32` | `-O2 -Wno-strict-prototypes -Wno-unused-function` | `-std=c++11` |
| other (gcc/clang) | `-O2 -Wno-strict-prototypes -Wno-unused-function` | _(none)_ |

Cython compiler directives applied unconditionally:

| Directive | Value | Effect |
|---|---|---|
| `language_level` | `-3` | Python 3 semantics |
| `embedsignature` | `True` | Preserves function signatures in docstrings |
| `annotation_typing` | `False` | Skips annotation-based type checks in Cython |

Sources: [setup.py:12-22](), [setup.py:27-56]()

---

## Running Type Checks

`mypy` is used for static type checking of the `spacy_transformers` package.

```
python -m mypy spacy_transformers
```

The `mypy` step only runs on Python 3.7+ and is skipped on `aarch64` machines. This restriction is specified in `requirements.txt`:

```
mypy>=1.0.0,<1.6.0; platform_machine!='aarch64' and python_version >= "3.7"
```

Type stubs for `contextvars` and `dataclasses` are included for Python < 3.7:

```
types-contextvars>=0.1.2; python_version < "3.7"
types-dataclasses>=0.1.3; python_version < "3.7"
```

Sources: [requirements.txt:12-14](), [.github/workflows/tests.yml:57-61]()

---

## Running Tests Locally

After installing the package and dev requirements:

```
python -m pytest --pyargs spacy_transformers --cov=spacy_transformers
```

`--pyargs` causes pytest to locate the installed package rather than the source directory. This matches the CI behavior, which deletes the source tree before running tests to verify the installed package is self-contained.

Sources: [.github/workflows/tests.yml:85-92]()

---

## CI Pipeline

The CI workflow is defined in [.github/workflows/tests.yml:1-105](). It triggers on `push` and `pull_request` events, ignoring changes to Markdown files.

**Environment variable** `RUN_MYPY` controls whether the mypy step executes (defaults to `"true"`).

**Test Matrix**

The matrix runs across multiple OS and Python version combinations:

| OS | Python Version |
|---|---|
| ubuntu-latest | 3.12 |
| windows-latest | 3.11 |
| windows-latest | 3.12 |
| macos-latest | 3.12 |
| macos-13 | 3.10 |
| macos-13 | 3.12 |

Sources: [.github/workflows/tests.yml:22-36]()

**CI Step Flow**

```mermaid
flowchart TD
    A["Checkout repo"] --> B["Setup Python (matrix version)"]
    B --> C["Install requirements.txt\n+ build/setuptools/wheel"]
    C --> D["python -m build --sdist\n(compiles Cython extension)"]
    D --> E["Run mypy spacy_transformers\n(skipped on aarch64 or py3.6)"]
    E --> F["Delete source directory\n(rm -rf spacy_transformers)"]
    F --> G["Uninstall all packages\n(except pywin32 and torch)"]
    G --> H["Install torch CPU\n(download.pytorch.org/whl/cpu)"]
    H --> I["Install from sdist\n(dist/*.tar.gz)"]
    I --> J["Reinstall requirements.txt\n+ pin numpy<2"]
    J --> K["pytest --pyargs spacy_transformers\n--cov=spacy_transformers"]
    K --> L{{"python_version == '3.9'?"}}
    L -->|Yes| M["Test backwards compat:\nen_core_web_trf-3.1.0\nen_core_web_trf-3.4.0"]
    L -->|No| N["Done"]
    M --> N
```

Sources: [.github/workflows/tests.yml:39-104]()

### Backwards Compatibility Tests

On Python 3.9, the CI also installs and loads two historical spaCy transformer model releases to verify that serialized models from older versions remain loadable:

| Model | spacy-transformers version | spaCy model release |
|---|---|---|
| `en_core_web_trf-3.1.0` | v1.0 era | 3.1.0 |
| `en_core_web_trf-3.4.0` | v1.1 era | 3.4.0 |

Each test loads the model with `spacy.load()` and runs a single forward pass to confirm no deserialization errors occur.

Sources: [.github/workflows/tests.yml:94-104]()

---

## Dependency Map

The diagram below shows the relationship between the package's runtime and development dependencies, mapped to the code modules that depend on them.

**Module-to-Dependency Relationships**

```mermaid
flowchart LR
    subgraph "Runtime"
        spaCy["spacy\n>=3.5.0,<4.1.0"]
        transformers["transformers[sentencepiece]\n>=3.4.0,<4.53.3"]
        torch["torch\n>=1.8.0"]
        numpy["numpy\n>=1.15.0"]
        srsly["srsly\n>=2.4.0,<3.0.0"]
        alignments["spacy-alignments\n>=0.7.2,<1.0.0"]
    end

    subgraph "Dev / Build"
        cython["cython>=0.25"]
        pytest_["pytest>=5.2.0"]
        pytest_cov["pytest-cov"]
        mypy_["mypy>=1.0.0,<1.6.0"]
    end

    hf_shim["hf_shim.py\nHFShim"] --> torch
    hf_shim --> transformers
    hf_shim --> srsly
    hf_wrapper["hf_wrapper.py\nHFWrapper"] --> transformers
    align_pyx["align.pyx\n(spacy_transformers.align)"] --> cython
    align_pyx --> numpy
    tests["spacy_transformers/tests/"] --> pytest_
    tests --> pytest_cov
```

Sources: [requirements.txt:1-14](), [setup.py:1-7](), [spacy_transformers/layers/hf_shim.py:1-15](), [spacy_transformers/layers/hf_wrapper.py:1-10]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page documents the build process for `spacy-transformers`, focusing on the Cython extension compilation step required when installing from source. It covers the `setup.py` configuration, compiler settings, and the custom `build_ext` subclass used to apply platform-specific flags.

For information about runtime dependencies and entry points, see [Package Entry Points and Dependencies](#6.1). For the test suite and CI pipeline, see [Testing and CI](#7.2).

---

## Overview

The package is pure Python except for one Cython extension: `spacy_transformers.align`. This module is compiled from `spacy_transformers/align.pyx` into a C++ shared library at install time. Pre-built wheels are distributed via PyPI, so most users never need to invoke the compiler manually. Source builds are required when:

- Installing from a cloned repository (`pip install -e .`)
- Building for a platform or Python version not covered by published wheels
- Making changes to `align.pyx` itself

The build entry point is [setup.py:45-68]().

---

## Cython Extension: `spacy_transformers.align`

The single compiled extension is declared in `setup_package()` as a `setuptools.Extension` object.

| Field | Value |
|---|---|
| Module name | `spacy_transformers.align` |
| Source file | `spacy_transformers/align.pyx` |
| Language | C++ |
| Include dirs | NumPy headers via `numpy.get_include()` |
| Base compile flag | `-std=c++11` |

After constructing the `Extension`, `cythonize()` is called with `COMPILER_DIRECTIVES` to produce the intermediate C++ source before the C compiler runs [setup.py:46-56]().

**Build artifact diagram**

```mermaid
flowchart LR
  pyx["spacy_transformers/align.pyx"]
  cpp["align.cpp (generated)"]
  so["spacy_transformers/align.so (or .pyd on Windows)"]

  pyx -->|"cythonize()"| cpp
  cpp -->|"build_ext_subclass.build_extensions()"| so
```

Sources: [setup.py:1-68]()

---

## Compiler Settings

### `COMPILE_OPTIONS`

Platform-specific C++ compiler flags are defined at [setup.py:12-16]().

| Compiler type | Flags |
|---|---|
| `msvc` | `/Ox` (full optimisation), `/EHsc` (exception handling) |
| `mingw32` | `-O2`, `-Wno-strict-prototypes`, `-Wno-unused-function` |
| `other` (GCC, Clang) | `-O2`, `-Wno-strict-prototypes`, `-Wno-unused-function` |

### `LINK_OPTIONS`

Linker flags are defined at [setup.py:17]().

| Compiler type | Flags |
|---|---|
| `msvc` | `-std=c++11` |
| `mingw32` | `-std=c++11` |
| `other` | *(none)* |

### `COMPILER_DIRECTIVES`

Cython-level compilation directives are defined at [setup.py:18-22]().

| Directive | Value | Effect |
|---|---|---|
| `language_level` | `-3` | Use Python 3 semantics |
| `embedsignature` | `True` | Embed Python call signatures in docstrings |
| `annotation_typing` | `False` | Do not enforce PEP-484 annotations as type constraints |

`Options.docstrings = True` is also set globally to preserve `__doc__` on compiled functions and classes [setup.py:10]().

Sources: [setup.py:10-22]()

---

## Custom `build_ext` Class

The standard `setuptools.build_ext` class does not know the actual compiler until after `finalize_options()` is called. To apply the correct platform flags at the right time, two classes cooperate:

**Class hierarchy diagram**

```mermaid
classDiagram
  class build_ext_options {
    +build_options()
  }
  class build_ext_subclass {
    +build_extensions()
  }
  class build_ext {
    +build_extensions()
  }

  build_ext_subclass --|> build_ext : "inherits"
  build_ext_subclass --|> build_ext_options : "inherits"
  build_ext_options ..> COMPILE_OPTIONS : "reads"
  build_ext_options ..> LINK_OPTIONS : "reads"
```

- `build_ext_options.build_options()` [setup.py:28-36]() — iterates over `self.extensions` and appends the correct flags from `COMPILE_OPTIONS` and `LINK_OPTIONS` based on `self.compiler.compiler_type`.
- `build_ext_subclass.build_extensions()` [setup.py:40-42]() — calls `build_ext_options.build_options()` first, then delegates to `build_ext.build_extensions()`. This ensures flags are resolved before the actual compilation step runs.

`build_ext_subclass` is registered as the `build_ext` command handler via the `cmdclass` argument to `setup()` [setup.py:62]().

Sources: [setup.py:27-63]()

---

## Package Data

`setup()` includes the following `package_data` glob so that Cython source files are included in source distributions [setup.py:63]():

```
"": ["*.pyx", "*.pxd", "*.pxi"]
```

This allows downstream packages to re-cythonize from source if needed.

---

## Build Dependencies

The following packages must be present to compile from source [requirements.txt:9]():

| Package | Minimum version | Role |
|---|---|---|
| `cython` | `>=0.25` | Transpiles `.pyx` → C++ |
| `numpy` | `>=1.15.0` | Provides header path via `numpy.get_include()` |

These are listed as development dependencies in `requirements.txt` and are not part of `install_requires` because pre-built wheels do not need them.

---

## Building from Source

To compile the extension in-place for development:

```
pip install cython numpy
python setup.py build_ext --inplace
```

Or install the package in editable mode, which triggers the same build step automatically:

```
pip install -e .
```

After a successful build, `spacy_transformers/align*.so` (Linux/macOS) or `spacy_transformers/align*.pyd` (Windows) will be present alongside the Python source files.

**Full build data flow**

```mermaid
flowchart TD
  A["pip install -e . / python setup.py build_ext"]
  B["setup_package() in setup.py"]
  C["Extension('spacy_transformers.align', 'align.pyx', language='c++')"]
  D["cythonize(ext_modules, compiler_directives=COMPILER_DIRECTIVES)"]
  E["build_ext_subclass.build_extensions()"]
  F["build_ext_options.build_options() -- resolves COMPILE_OPTIONS + LINK_OPTIONS"]
  G["build_ext.build_extensions() -- invokes C++ compiler"]
  H["spacy_transformers/align.so or .pyd"]

  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
```

Sources: [setup.py:45-68](), [requirements.txt:1-14]()

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [spacy_transformers/layers/hf_shim.py](spacy_transformers/layers/hf_shim.py)
- [spacy_transformers/layers/hf_wrapper.py](spacy_transformers/layers/hf_wrapper.py)
- [spacy_transformers/tests/test_model_sequence_classification.py](spacy_transformers/tests/test_model_sequence_classification.py)
- [spacy_transformers/tests/test_model_wrapper.py](spacy_transformers/tests/test_model_wrapper.py)
- [spacy_transformers/tests/test_pipeline_component.py](spacy_transformers/tests/test_pipeline_component.py)
- [spacy_transformers/tests/util.py](spacy_transformers/tests/util.py)

</details>



This page covers the test suite layout, test utilities, how to run tests locally, and the GitHub Actions CI pipeline for spacy-transformers. For background on the components being tested, see the [Pipeline Components](#2) and [Internal Implementation](#4) pages. For build system details referenced in the CI steps, see the [Build System](#7.1) page.

---

## Test Suite Structure

All tests live under `spacy_transformers/tests/`. The suite is divided into test modules by concern, plus a shared utilities module.

| File | What it tests |
|------|---------------|
| `spacy_transformers/tests/test_pipeline_component.py` | `Transformer` pipeline component lifecycle, listeners, serialization, multi-processing, frozen listeners |
| `spacy_transformers/tests/test_model_wrapper.py` | `TransformerModel` with real Hugging Face models; alignment, attention/hidden state outputs |
| `spacy_transformers/tests/test_model_sequence_classification.py` | Custom `HFWrapper`-based architectures using `AutoModelForSequenceClassification` |
| `spacy_transformers/tests/util.py` | Shared test fixtures: `DummyTransformer`, `DummyTokenizer`, `DummyTransformerModel`, `_assert_equal_tensors` |

**Test discovery:** pytest collects tests via `--pyargs spacy_transformers`, which discovers all `test_*.py` files inside the installed package.

Sources: [spacy_transformers/tests/test_pipeline_component.py:1-20](), [spacy_transformers/tests/test_model_wrapper.py:1-13](), [spacy_transformers/tests/test_model_sequence_classification.py:1-25](), [spacy_transformers/tests/util.py:1-15]()

---

## Test Utilities

`spacy_transformers/tests/util.py` provides lightweight fakes that avoid network access and GPU requirements for most tests.

**Test infrastructure diagram**

```mermaid
graph TD
    DT["DummyTransformer()"] -->|"wraps"| DTM["DummyTransformerModel(width, depth)"]
    DT -->|"uses"| DTok["DummyTokenizer"]
    DT -->|"produces"| FTB["FullTransformerBatch"]
    DT -->|"uses forward"| TF["transformer_forward (layers/transformer_model.py)"]
    DTM -->|"returns"| MO["ModelOutput(last_hidden_state=zeros)"]
    DTok -->|"implements"| TOK_API["HF tokenizer API (call, convert_ids_to_tokens)"]
    UTIL["_assert_equal_tensors"] -->|"uses"| ALLCLOSE["numpy.testing.assert_allclose"]
```

Sources: [spacy_transformers/tests/util.py:31-180]()

### `DummyTokenizer`

A pure-Python tokenizer with no model weights. Splits on spaces, wraps sequences in `<s>` / `</s>` special tokens, and builds a vocabulary on the fly. It satisfies the HF tokenizer interface required by `transformer_forward`.

[spacy_transformers/tests/util.py:31-126]()

### `DummyTransformerModel`

A Thinc `Model` that accepts a `WordpieceBatch` and returns a `ModelOutput` whose `last_hidden_state` is a zero tensor of shape `(depth, batch, seq_len, width)`. No parameters are loaded or updated.

[spacy_transformers/tests/util.py:128-140]()

### `DummyTransformer`

Assembles a `DummyModel` (subclass of `Model`) wrapping `DummyTransformerModel` and `DummyTokenizer` through the real `transformer_forward` function. This gives tests the full `FullTransformerBatch` output contract without requiring a real HF model. The `component` fixture in `test_pipeline_component.py` relies on this.

[spacy_transformers/tests/util.py:143-180]()

### `_assert_equal_tensors`

Compares two tensor sequences using `numpy.testing.assert_allclose` with `rtol=1e-4, atol=1e-5` to tolerate minor floating-point differences between runs.

[spacy_transformers/tests/util.py:16-28]()

---

## Test Modules

### `test_pipeline_component.py`

Tests the `Transformer` pipeline component end-to-end. It uses `DummyTransformer` for fast unit tests and real HF models (via `albert-base-v2`) for integration tests.

**Coverage overview**

```mermaid
flowchart LR
    subgraph "Unit tests (DummyTransformer)"
        TI["test_init"] --> TC["component.cfg, vocab, listeners"]
        TP["test_predict"] --> FTB2["FullTransformerBatch shape assertions"]
        TSA["test_set_annotations"] --> TRF["doc._.trf_data is TransformerData"]
        TSEA["test_set_extra_annotations"] --> CUST["custom annotation setter"]
        TL["test_listeners"] --> VER["listener.verify_inputs(docs)"]
    end
    subgraph "Integration tests (albert-base-v2)"
        TTPS["test_transformer_pipeline_simple"] --> RUNS["pipeline runs"]
        TTPL["test_transformer_pipeline_long_token"] --> TRUNC["truncation handled"]
        TTPTS["test_transformer_pipeline_tagger_senter_listener"] --> IO["to_disk / from_disk / to_bytes / from_bytes"]
        TTPIO["test_transformer_sentencepiece_IO"] --> SENTIO["SentencePiece tokenizer IO"]
        TTPE["test_transformer_pipeline_empty"] --> EMPTY["empty doc handling"]
        TRL["test_replace_listeners"] --> SWAP["TransformerListener -> Tok2VecTransformer"]
        TMP["test_multiprocessing"] --> MP["n_process=2"]
        TFL["test_frozen_listener"] --> FREEZE["exclude=[transformer]"]
        TNULP["test_no_update_listener_in_predict"] --> BACKPROP["_backprop not cleared on predict"]
    end
```

Sources: [spacy_transformers/tests/test_pipeline_component.py:58-108](), [spacy_transformers/tests/test_pipeline_component.py:119-425]()

Key test details:

- **`test_transformer_pipeline_tagger_senter_listener`** — builds a `transformer + tagger + senter` pipeline from the inline config string `cfg_string`, trains for 2 iterations, then exercises `to_disk`, `from_disk`, `to_bytes`, and `from_bytes`, asserting tensor equality after each round-trip. [spacy_transformers/tests/test_pipeline_component.py:182-235]()

- **`test_transformer_sentencepiece_IO`** — same round-trip test but with `hf-internal-testing/tiny-xlm-roberta` and `use_fast=False` to exercise the slow SentencePiece tokenizer serialization path. [spacy_transformers/tests/test_pipeline_component.py:238-284]()

- **`test_replace_listeners`** — verifies that `nlp.replace_listeners("transformer", "tagger", ["model.tok2vec"])` swaps `TransformerListener.v1` for `Tok2VecTransformer.v3` while preserving predictions. [spacy_transformers/tests/test_pipeline_component.py:338-405]()

- **`test_source_replace_listeners`** — skipped on spaCy < 3.5.4 (uses `@pytest.mark.skipif`). Tests sourcing components from a saved model and mixing replaced listeners with new listeners. [spacy_transformers/tests/test_pipeline_component.py:499-617]()

- **`test_multiprocessing`** — only runs on `NumpyOps` (CPU), calls `nlp.pipe(texts, n_process=2, batch_size=2)` and asserts doc equality. [spacy_transformers/tests/test_pipeline_component.py:438-446]()

---

### `test_model_wrapper.py`

Tests `TransformerModel` directly with three real HF models downloaded at test time. Uses module-scoped fixtures to avoid repeated downloads.

**Parameterization**

| Fixture | Values |
|---------|--------|
| `name` | `distilbert-base-uncased`, `hf-internal-testing/tiny-random-gpt2`, `hf-internal-testing/tiny-random-xlnet` |
| `output_attentions` | `True`, `False` |
| `output_hidden_states` | `True`, `False` |

Each combination produces a separate `trf_model` fixture (module-scoped), so the full matrix is `3 × 2 × 2 = 12` model instances.

- **`test_model_init`** — asserts tokenizer speed: `distilbert-base-uncased` uses slow tokenizer; others use fast. [spacy_transformers/tests/test_model_wrapper.py:75-81]()
- **`test_model_predict`** — checks `FullTransformerBatch` output shape, `attentions`/`hidden_states` presence, and full wordpiece alignment for fast tokenizers. [spacy_transformers/tests/test_model_wrapper.py:83-108]()

Sources: [spacy_transformers/tests/test_model_wrapper.py:1-109]()

---

### `test_model_sequence_classification.py`

A regression test and usage example for extending `spacy-transformers` to use `AutoModelForSequenceClassification` instead of `AutoModel`. Tests `to_bytes` / `from_bytes` round-trip and logit equality after deserialization.

Uses `sgugger/tiny-distilbert-classification` (a tiny model from HF Hub).

Sources: [spacy_transformers/tests/test_model_sequence_classification.py:26-133]()

---

## Running Tests Locally

```bash
# Install dependencies (including test deps from requirements.txt)
pip install -r requirements.txt

# Run the full test suite with coverage
python -m pytest --pyargs spacy_transformers --cov=spacy_transformers

# Run a single test file
python -m pytest spacy_transformers/tests/test_pipeline_component.py -v

# Run a specific test
python -m pytest spacy_transformers/tests/test_pipeline_component.py::test_replace_listeners -v
```

> **Note:** `torch.set_num_threads(1)` is set at module level in `test_pipeline_component.py` [spacy_transformers/tests/test_pipeline_component.py:21]() to avoid contention during multi-threaded test runs.

---

## GitHub Actions CI Pipeline

The workflow is defined at [.github/workflows/tests.yml:1-104]() and is named `tests`. It triggers on `push` and `pull_request` events (excluding `.md` file changes).

### Matrix

The `tests` job runs across the following OS/Python combinations:

| OS | Python version |
|----|----------------|
| `ubuntu-latest` | 3.12 |
| `windows-latest` | 3.11 |
| `windows-latest` | 3.12 |
| `macos-13` | 3.10 |
| `macos-13` | 3.12 |

`fail-fast: false` — a failure in one matrix entry does not cancel the others.

Sources: [.github/workflows/tests.yml:17-36]()

### Step-by-step workflow

**CI pipeline diagram**

```mermaid
flowchart TD
    CHECKOUT["actions/checkout@v3"] --> PYSETUP["actions/setup-python@v4"]
    PYSETUP --> INSTALL["pip install -r requirements.txt"]
    INSTALL --> SDIST["python -m build --sdist"]
    SDIST --> MYPY["python -m mypy spacy_transformers\n(if RUN_MYPY=true)"]
    MYPY --> DELSRC["rm -rf spacy_transformers\n(delete source dir)"]
    DELSRC --> UNINST["pip uninstall all packages\n(except pywin32, torch)"]
    UNINST --> TORCH["pip install torch --index-url .../whl/cpu"]
    TORCH --> FROMSDIST["pip install dist/SDIST"]
    FROMSDIST --> REQDEP["pip install -r requirements.txt + numpy<2"]
    REQDEP --> PYTEST["pytest --pyargs spacy_transformers --cov=spacy_transformers"]
    PYTEST --> COMPAT10["Test v1.0 model compat\n(python 3.9 only)"]
    PYTEST --> COMPAT11["Test v1.1 model compat\n(python 3.9 only)"]
```

Sources: [.github/workflows/tests.yml:39-104]()

### Key CI design decisions

1. **Build-then-delete pattern** — The source directory is deleted after building the sdist ([.github/workflows/tests.yml:63-65]()). This ensures `pytest --pyargs` runs against the installed sdist rather than the source tree, catching packaging errors.

2. **Torch installed separately** — PyTorch is reinstalled from the CPU wheel index after all other packages are uninstalled. This avoids dependency conflicts with the NumPy version that the test environment requires (`numpy<2`). [.github/workflows/tests.yml:74-91]()

3. **`RUN_MYPY` env var** — mypy is controlled by the `RUN_MYPY` environment variable (set to `"true"` at the top of the workflow), making it easy to disable globally. [.github/workflows/tests.yml:13-14](), [.github/workflows/tests.yml:57-61]()

---

## mypy Type Checking

The mypy step runs as part of every CI build (before the source directory is deleted):

```bash
python -m mypy spacy_transformers
```

It uses the default mypy configuration. The check runs against the source tree, not the installed package.

Sources: [.github/workflows/tests.yml:57-61]()

---

## Backward Compatibility Tests

Two additional steps test that old serialized spaCy transformer models still load and run correctly. These are gated on Python 3.9 (note: the current matrix no longer includes 3.9, making these steps effectively dormant in the current matrix — they are preserved for reference):

| Step | Model wheel | Model version |
|------|-------------|---------------|
| `Test backwards compatibility for v1.0 models` | `en_core_web_trf-3.1.0` | spacy-transformers v1.0 |
| `Test backwards compatibility for v1.1 models` | `en_core_web_trf-3.4.0` | spacy-transformers v1.1 |

Each step installs the model wheel with `--no-deps` and then runs:

```python
import spacy; nlp = spacy.load('en_core_web_trf'); doc = nlp('test')
```

This exercises the `HFShim.from_bytes` deserialization path with older serialization formats, including the `strict=False` fallback for mismatched `transformers` versions documented in [spacy_transformers/layers/hf_shim.py:123-140]().

Sources: [.github/workflows/tests.yml:94-104]()

---

## Test Fixture Dependency Map

```mermaid
graph TD
    subgraph "test_pipeline_component.py"
        vocab["vocab fixture\n(Vocab)"] --> docs_fix["docs fixture\n(List[Doc])"]
        vocab --> comp_fix["component fixture\n(Transformer + DummyTransformer)"]
        simple_nlp["simple_nlp fixture\n(module scope)"] --> test_mp["test_multiprocessing"]
        simple_nlp --> test_simple["test_transformer_pipeline_simple"]
        simple_nlp --> test_long["test_transformer_pipeline_long_token"]
    end
    subgraph "test_model_wrapper.py"
        name_fix["name fixture\n(module scope, 3 HF model names)"] --> trf_model_fix["trf_model fixture\n(module scope)"]
        oa_fix["output_attentions fixture"] --> trf_model_fix
        ohs_fix["output_hidden_states fixture"] --> trf_model_fix
        trf_model_fix --> test_init2["test_model_init"]
        trf_model_fix --> test_pred2["test_model_predict"]
        nlp_fix["nlp fixture\n(spacy.blank en)"] --> docs_fix2["docs fixture"]
        docs_fix2 --> test_pred2
    end
    subgraph "util.py"
        DT2["DummyTransformer()"] --> comp_fix
        DT2 --> simple_nlp
    end
```

Sources: [spacy_transformers/tests/test_pipeline_component.py:24-55](), [spacy_transformers/tests/test_model_wrapper.py:16-72](), [spacy_transformers/tests/util.py:143-161]()