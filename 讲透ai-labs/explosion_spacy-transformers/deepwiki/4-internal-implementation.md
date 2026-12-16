<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-transformers · page 4 Internal Implementation · fetched 2026-11-19 -->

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

