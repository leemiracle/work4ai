<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Encoder Fine-Tuning for Document Classification · fetched 2026-11-26 -->

# Encoder Fine-Tuning for Document Classification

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
- [examples/lfm-encoder-classification/sample_data/train.jsonl](examples/lfm-encoder-classification/sample_data/train.jsonl)
- [examples/lfm-encoder-classification/sample_data/validation.jsonl](examples/lfm-encoder-classification/sample_data/validation.jsonl)
- [examples/lfm-encoder-classification/train.py](examples/lfm-encoder-classification/train.py)
- [examples/lfm-encoder-classification/uv.lock](examples/lfm-encoder-classification/uv.lock)

</details>



### Purpose and Scope
This section documents the `lfm-encoder-classification` example, which demonstrates how to fine-tune the bidirectional `LiquidAI/LFM2.5-Encoder-230M` and `LiquidAI/LFM2.5-Encoder-350M` models for long-document multi-label classification tasks supporting up to an 8,192-token context. The tutorial provides a complete, self-contained Python training and evaluation pipeline featuring padding-aware mean pooling, configurable YAML setups, multi-label metrics with threshold tuning, and a dedicated inference script.

Sources: `examples/lfm-encoder-classification/README.md:1-21`, `examples/lfm-encoder-classification/pyproject.toml:1-16`

---

## 1. Architecture and Data Flow

Unlike generative LFM models that generate text autoregressively, the LFM2.5-Encoder family is pretrained via masked language modeling. For classification, the example retains the bidirectional encoder backbone, leaves the masked-token prediction head unused, applies mean pooling over contextual token representations, and maps the pooled vector through a task-specific linear classifier head for each target label.

### High-Level Architecture Flow
```mermaid
flowchart LR
    A["Document"] --> B["LFM2.5BidirectionalEncoder"]
    B --> C["MeanPoolingLayer"]
    C --> D["LinearClassificationHead"]
    D --> E["MultiLabelLogits"]
```
Sources: `examples/lfm-encoder-classification/README.md:24-37`

### Natural Language Space to Code Entity Space: Training & Inference Architecture
The following diagram maps the conceptual document processing pipeline directly to the Python classes and functions implemented in `train.py` and `predict.py`.

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        Doc["Raw Document Text / JSONL File"]
        TargetLabels["Multi-Hot Target Labels"]
    end

    subgraph CodeSpace["Code Entity Space"]
        SplitLoader["load_splits() & document_text()"]
        MultiHot["multi_hot()"]
        Tokenizer["AutoTokenizer.from_pretrained()"]
        ModelCore["AutoModel (Backbone)"]
        ClassifierClass["DocumentClassifier"]
        TrainerLoop["Trainer (train.py)"]
        InferenceScript["predict.py"]
    end

    Doc --> SplitLoader
    TargetLabels --> MultiHot
    SplitLoader --> Tokenizer
    Tokenizer --> ModelCore
    ModelCore --> ClassifierClass
    ClassifierClass --> TrainerLoop
    ClassifierClass --> InferenceScript
```
Sources: `examples/lfm-encoder-classification/README.md:65-181`, `examples/lfm-encoder-classification/train.py:46-138`, `examples/lfm-encoder-classification/predict.py:24-65`

---

## 2. Configuration and Dataset Processing

The classification pipeline is controlled by declarative YAML configuration files (`config.yaml` for synthetic support tickets and `config.ecthr-a.yaml` for the European Court of Human Rights LexGLUE benchmark). 

### Configuration Schema and Parsing
The configuration specifies model references, dataset type (`json` or `huggingface`), column mappings, explicit target labels, and training hyperparameters.
* `load_config(path)`: Validates that configuration dictionaries contain required sections (`model`, `dataset`, `training`) and a non-empty list of unique target strings in `dataset.labels` [examples/lfm-encoder-classification/train.py:51-65]().
* `model_reference(config)`: Resolves local model paths or remote Hugging Face Hub IDs [examples/lfm-encoder-classification/train.py:68-76]().
* `load_splits(config)`: Dispatches loading logic for local JSONL files or Hugging Face datasets, ensuring required `train`, `validation`, and `test` splits and columns exist [examples/lfm-encoder-classification/train.py:79-98]().
* `document_text(value)`: Normalizes strings or lists of paragraph strings into a single unified document format separated by double newlines [examples/lfm-encoder-classification/train.py:101-108]().
* `multi_hot(values, labels, source_label_names)`: Converts string labels or integer Hugging Face `ClassLabel` IDs into binary multi-hot float vectors [examples/lfm-encoder-classification/train.py:111-137]().

Sources: `examples/lfm-encoder-classification/config.yaml:1-32`, `examples/lfm-encoder-classification/config.ecthr-a.yaml:1-36`, `examples/lfm-encoder-classification/train.py:46-138`

---

## 3. Training Pipeline and Metrics Tuning

Training is driven by `train.py`, which sets up binary cross-entropy with logits (`BCEWithLogitsLoss`) and leverages the Hugging Face `Trainer` API.

### Metrics and Threshold Optimization
* `compute_metrics()`: Evaluates model logits against ground-truth multi-hot targets by applying sigmoid transformations (`1.0 / (1.0 + np.exp(-np.clip(logits, -30, 30)))`) and thresholding [examples/lfm-encoder-classification/train.py:147-160]().
* Computes micro-averaged and macro-averaged precision, recall, and F1 scores, exact match accuracy, Hamming loss, and micro-average precision [examples/lfm-encoder-classification/train.py:162-182]().
* **Model Checkpoint**: The best validation checkpoint is selected using validation average precision, avoiding dependence on a rigid decision threshold during training selection [examples/lfm-encoder-classification/README.md:177-180]().

Sources: `examples/lfm-encoder-classification/README.md:163-181`, `examples/lfm-encoder-classification/train.py:143-182`

---

## 4. Inference Path

The inference workflow is encapsulated in `predict.py`, which loads a fine-tuned checkpoint, tokenizes input text, executes a forward pass under `torch.inference_mode()`, and applies optimized decision thresholds.

### Natural Language Space to Code Entity Space: Inference Flow
```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        InputText["CLI --text or --file Document"]
        OutputJson["JSON Output: predicted_labels & probabilities"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ParseArgs["parse_args()"]
        LoadCfg["load_config() & model_reference()"]
        LoadTok["AutoTokenizer.from_pretrained()"]
        LoadMod["DocumentClassifier.load_checkpoint()"]
        TokenizerCall["tokenizer(text, return_tensors='pt')"]
        ForwardPass["model(**inputs) -> Sigmoid Probabilities"]
        Thresholding["Compare probability >= threshold"]
    end

    InputText --> ParseArgs
    ParseArgs --> LoadCfg
    LoadCfg --> LoadTok
    LoadCfg --> LoadMod
    LoadTok --> TokenizerCall
    LoadMod --> ForwardPass
    TokenizerCall --> ForwardPass
    ForwardPass --> Thresholding
    Thresholding --> OutputJson
```
Sources: `examples/lfm-encoder-classification/predict.py:15-65`, `examples/lfm-encoder-classification/train.py:51-76`

---

## 5. Execution and Automation

A `Makefile` simplifies task automation for dependency synchronization, training, single-document prediction, linting, and formatting.

| Makefile Target | Command Executed | Description |
| :--- | :--- | :--- |
| `train` | `uv run train.py --config $(CONFIG)` | Fine-tunes, validates, tunes thresholds, and evaluates test split [examples/lfm-encoder-classification/Makefile:6-7]() |
| `predict` | `uv run predict.py --config $(CONFIG) --text "$(TEXT)"` | Runs single-document classification inference using the saved checkpoint [examples/lfm-encoder-classification/Makefile:9-10]() |
| `lint` | `uv run ruff check .` | Runs Ruff linter checks [examples/lfm-encoder-classification/Makefile:12-13]() |
| `format` | `uv run ruff format .` | Formats codebase using Ruff [examples/lfm-encoder-classification/Makefile:15-16]() |

Sources: `examples/lfm-encoder-classification/Makefile:1-17`, `examples/lfm-encoder-classification/README.md:45-64`

---

