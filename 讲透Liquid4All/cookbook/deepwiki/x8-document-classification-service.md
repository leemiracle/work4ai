<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Document Classification Service · fetched 2026-11-26 -->

# Document Classification Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lfm-encoder-classification/.gitignore](examples/lfm-encoder-classification/.gitignore)
- [examples/lfm-encoder-classification/.python-version](examples/lfm-encoder-classification/.python-version)
- [examples/lfm-encoder-classification/Makefile](examples/lfm-encoder-classification/Makefile)
- [examples/lfm-encoder-classification/README.md](examples/lfm-encoder-classification/README.md)
- [examples/lfm-encoder-classification/config.ecthr-a.yaml](examples/lfm-encoder-classification/config.ecthr-a.yaml)
- [examples/lfm-encoder-classification/config.yaml](examples/lfm-encoder-classification/config.yaml)
- [examples/lfm-encoder-classification/predict.py](examples/lfm-encoder-classification/predict.py)
- [examples/lfm-encoder-classification/pyproject.toml](examples/lfm-encoder-classification/pyproject.toml)
- [examples/lfm-encoder-classification/sample_data/test.jsonl](examples/lfm-encoder-classification/sample_data/test.jsonl)
- [examples/lfm-encoder-classification/train.py](examples/lfm-encoder-classification/train.py)
- [examples/lfm-encoder-classification/uv.lock](examples/lfm-encoder-classification/uv.lock)

</details>



## Purpose and Scope

This page provides a complete technical guide to the `lfm-encoder-classification` example application located in `examples/lfm-encoder-classification/`. It demonstrates how to fine-tune the bidirectional LFM2.5 Encoder family (`LiquidAI/LFM2.5-Encoder-230M` and `LiquidAI/LFM2.5-Encoder-350M`) for long-document multi-label classification tasks. 

This guide covers environment initialization via `uv`, Makefile task execution, data formatting using JSONL and Hugging Face datasets (`coastalcph/lex_glue`), configuration via YAML (`config.yaml` and `config.ecthr-a.yaml`), training mechanics with validation-based threshold tuning (`train.py`), and single-document inference (`predict.py`).

---

## 1. Architecture and Pipeline Overview

The service repurposes the pretrained LFM2.5 bidirectional encoder backbone by bypassing its masked language modeling head, applying mean pooling over contextual token representations, and routing through a linear classification head to output per-label logits in a single forward pass.

### Training and Model Architecture Mapping

```mermaid
flowchart LR
    subgraph Natural_Language_Space["Natural Language Space"]
        Doc["Raw Document Text"]
        Labels["Multi-label Categories"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        Config["load_config()"] --> Splits["load_splits()"]
        Splits --> Tokenizer["AutoTokenizer.from_pretrained()"]
        Tokenizer --> Model["DocumentClassifier"]
        Model --> Backbone["Pretrained LFM2.5 Backbone"]
        Backbone --> Pooling["Mean Pooling Layer"]
        Pooling --> LinHead["Linear Classification Head"]
        LinHead --> Metrics["compute_metrics() & Threshold Tuning"]
    end

    Doc --> Config
    Labels --> Config
```

*Sources: [examples/lfm-encoder-classification/README.md:25-36](), [examples/lfm-encoder-classification/train.py:51-182]()*

---

## 2. Makefile Automation and Environment Setup

The example provides a `Makefile` to streamline common developer workflows including training, single-document prediction, linting, and formatting.

### Makefile Targets

| Target | Command | Description |
| :--- | :--- | :--- |
| `train` | `uv run train.py --config $(CONFIG)` | Fine-tunes the encoder using the specified YAML config. |
| `predict` | `uv run predict.py --config $(CONFIG) --text "$(TEXT)"` | Runs single-document inference using the saved checkpoint. |
| `lint` | `uv run ruff check .` | Runs Ruff linter over the codebase. |
| `format` | `uv run ruff format .` | Formats Python files using Ruff. |

*Sources: [examples/lfm-encoder-classification/Makefile:1-16]()*

### Dependency Management

The project uses `uv` for lightning-fast dependency resolution and environment management, pinned via `pyproject.toml`:

```toml
[project]
name = "lfm-encoder-classification"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = [
    "accelerate>=1.2,<2",
    "datasets>=3.2,<5",
    "huggingface-hub>=0.27,<2",
    "numpy>=1.26,<3",
    "pyyaml>=6.0,<7",
    "scikit-learn>=1.6,<2",
    "torch>=2.5,<3",
    "transformers>=5,<6",
]
```

*Sources: [examples/lfm-encoder-classification/pyproject.toml:1-16](), [examples/lfm-encoder-classification/README.md:45-52]*

---

## 3. Data Formats and Dataset Sources

The pipeline supports local JSONL files and Hugging Face datasets. 

### Local JSONL Format

Each line in the JSONL file contains a document text (or a list of paragraph strings) and an array of associated string labels:

```json
{"text": "I am contacting support about this issue: Someone changed my account details...", "labels": ["account", "billing"]}
```

*Sources: [examples/lfm-encoder-classification/README.md:67-75](), [examples/lfm-encoder-classification/sample_data/test.jsonl:1-5]*

### Configuration Profiles

Two primary configuration profiles are provided:
1. `config.yaml`: Uses synthetic support-ticket JSONL data under `sample_data/` with the `LiquidAI/LFM2.5-Encoder-350M` model, `max_length: 512`, and `fp32` precision.
2. `config.ecthr-a.yaml`: Uses the Hugging Face dataset `coastalcph/lex_glue` (`ecthr_a`), leveraging an 8,192-token context length, `bf16` precision, gradient checkpointing, and gradient accumulation.

```yaml
model:
  id: LiquidAI/LFM2.5-Encoder-350M

dataset:
  source:
    type: json
    data_files:
      train: sample_data/train.jsonl
      validation: sample_data/validation.jsonl
      test: sample_data/test.jsonl
  text_column: text
  labels_column: labels
  labels:
    - account
    - billing
    - shipping
    - technical

training:
  output_dir: local/classifier
  max_length: 512
  epochs: 3
  learning_rate: 2.0e-5
  precision: fp32
```

*Sources: [examples/lfm-encoder-classification/config.yaml:1-31](), [examples/lfm-encoder-classification/config.ecthr-a.yaml:1-36]*

---

## 4. Training and Threshold Tuning Implementation

The training script `train.py` handles configuration validation, dataset splitting, multi-hot encoding, and threshold optimization.

### Key Data Processing Functions

* `load_config(path)`: Validates configuration existence, required sections (`model`, `dataset`, `training`), and label uniqueness.
* `load_splits(config)`: Loads either JSON-backed files or Hugging Face hub datasets, enforcing presence of `train`, `validation`, and `test` splits.
* `multi_hot(values, labels, source_label_names)`: Maps string labels or integer IDs (backed by `ClassLabel` metadata) into a binary multi-hot floating-point target vector.

```python
def multi_hot(
    values: Any,
    labels: tuple[str, ...],
    source_label_names: Sequence[str] | None = None,
) -> list[float]:
    ...
    selected = set(normalized)
    return [float(label in selected) for label in labels]
```

*Sources: [examples/lfm-encoder-classification/train.py:51-138]()*

---

## 5. Single-Document Inference (`predict.py`)

Single-document classification is handled via `predict.py`, which loads the fine-tuned checkpoint, reads run metadata and optimized decision thresholds, executes tokenization, and computes sigmoid probabilities.

### Inference Pipeline Mapping

```mermaid
flowchart TD
    subgraph Natural_Language_Space["Natural Language Space"]
        CLIInput["--text string or --file path"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        Args["parse_args()"] --> ConfigLoad["load_config()"]
        ConfigLoad --> Meta["Read run_metadata.json & thresholds.json"]
        Meta --> Tok["AutoTokenizer.from_pretrained()"]
        Meta --> Mod["DocumentClassifier.load_checkpoint()"]
        Tok --> Tensorize["tokenizer(text, return_tensors='pt')"]
        Mod --> Forward["model(**inputs)"]
        Tensorize --> Forward
        Forward --> Sigmoid["torch.sigmoid(logits)"]
        Sigmoid --> Thresholding["Filter by per-label thresholds"]
        Thresholding --> Output["Print JSON Output"]
    end

    CLIInput --> Args
```

*Sources: [examples/lfm-encoder-classification/predict.py:15-69]()*

### Execution Example

To classify a custom text string using the trained model:

```bash
uv run predict.py --config config.yaml --text "I was charged twice for express delivery, and my package has not shipped."
```

The script evaluates the input tensor against the model, applies the tuned decision thresholds from `thresholds.json`, and outputs a formatted JSON result containing predicted labels and per-label probabilities.

*Sources: [examples/lfm-encoder-classification/Makefile:9-10](), [examples/lfm-encoder-classification/predict.py:54-65]*

---

