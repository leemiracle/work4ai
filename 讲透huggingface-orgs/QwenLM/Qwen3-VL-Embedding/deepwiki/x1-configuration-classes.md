<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · extra page Configuration Classes · fetched 2026-11-18 -->

# Configuration Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evaluation/mmeb_v2/arguments.py](src/evaluation/mmeb_v2/arguments.py)

</details>



## Purpose and Scope

This page documents the configuration dataclasses used throughout the evaluation framework in the Qwen3-VL-Embedding system. These classes define the arguments and parameters for model initialization, data loading, distributed evaluation execution, and reranking operations. All configuration classes are defined in [src/evaluation/mmeb_v2/arguments.py]() and are used extensively by the evaluation scripts documented in [5.4](#5.4) Running Evaluations.

For information about the evaluation framework architecture that uses these configurations, see [5.2.1](#5.2.1) Evaluation Framework Architecture. For the model classes themselves, see [7.2.1](#7.2.1) MMEBEmbeddingModel.

---

## Configuration Classes Overview

The evaluation framework uses four primary configuration dataclasses, each serving a distinct purpose in the evaluation pipeline:

| Class | Location | Purpose | Key Responsibility |
|-------|----------|---------|-------------------|
| `ModelArguments` | [src/evaluation/mmeb_v2/arguments.py:7-18]() | Model configuration | Specifies the embedding model, normalization settings, and default instructions |
| `DataArguments` | [src/evaluation/mmeb_v2/arguments.py:21-38]() | Data and I/O configuration | Defines dataset locations, output paths, and data directory structure |
| `EvalArguments` | [src/evaluation/mmeb_v2/arguments.py:41-42]() | Distributed training settings | Extends `TrainingArguments` for DDP configuration |
| `RerankArguments` | [src/evaluation/mmeb_v2/arguments.py:45-56]() | Reranking configuration | Specifies reranker model, instruction, and top-K parameters |

All classes use Python's `@dataclass` decorator with `field()` definitions that include metadata for help text and default values.

**Sources:** [src/evaluation/mmeb_v2/arguments.py:1-57]()

---

## Configuration Flow in Evaluation Pipeline

```mermaid
graph TB
    subgraph "Configuration Files"
        YAML["dataset YAML configs<br/>(image.yaml, video.yaml, visdoc.yaml)"]
        CLI["Command-line arguments<br/>(bash scripts)"]
    end
    
    subgraph "Configuration Dataclasses"
        ModelArgs["ModelArguments<br/>- model_name_or_path<br/>- normalize<br/>- instruction"]
        DataArgs["DataArguments<br/>- dataset_config<br/>- data_basedir<br/>- encode_output_path"]
        EvalArgs["EvalArguments<br/>(extends TrainingArguments)<br/>- per_device_eval_batch_size<br/>- output_dir<br/>- local_rank"]
        RerankArgs["RerankArguments<br/>- model_name_or_path<br/>- instruction<br/>- topk"]
    end
    
    subgraph "Evaluation Scripts"
        EMBED_PY["eval_embedding.py<br/>parse_arguments()"]
        RERANK_PY["eval_reranker module<br/>parse_arguments()"]
    end
    
    subgraph "Core Components"
        MODEL["MMEBEmbeddingModel<br/>initialization"]
        LOADER["AutoEvalPairDataset<br/>dataset loading"]
        DDP["PyTorch DDP<br/>distributed processing"]
        RERANKER["Qwen3VLReranker<br/>initialization"]
    end
    
    YAML --> DataArgs
    CLI --> ModelArgs
    CLI --> DataArgs
    CLI --> EvalArgs
    CLI --> RerankArgs
    
    ModelArgs --> EMBED_PY
    DataArgs --> EMBED_PY
    EvalArgs --> EMBED_PY
    
    RerankArgs --> RERANK_PY
    DataArgs --> RERANK_PY
    
    EMBED_PY --> MODEL
    EMBED_PY --> LOADER
    EMBED_PY --> DDP
    
    RERANK_PY --> RERANKER
    RERANK_PY --> LOADER
    
    ModelArgs -.instruction.-> MODEL
    ModelArgs -.normalize.-> MODEL
    DataArgs -.dataset_config.-> LOADER
    DataArgs -.data_basedir.-> LOADER
    EvalArgs -.per_device_eval_batch_size.-> DDP
    RerankArgs -.topk.-> RERANKER
```

**Diagram: Configuration Flow Through Evaluation Pipeline**  
This diagram shows how configuration classes are populated from YAML files and command-line arguments, then passed to evaluation scripts that instantiate models and datasets using these configurations.

**Sources:** [src/evaluation/mmeb_v2/arguments.py:1-57]()

---

## ModelArguments

The `ModelArguments` dataclass configures embedding model settings for evaluation.

### Field Specifications

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `model_name_or_path` | `str` | *required* | HuggingFace Hub repository ID or local path to the embedding model |
| `normalize` | `bool` | `True` | Whether to L2-normalize query and document embeddings before similarity computation |
| `instruction` | `str` | `"Represent the user's input."` | Default instruction prepended to inputs for instruction-aware embedding generation |

### Usage Context

The `model_name_or_path` field accepts either:
- A HuggingFace Hub repository ID (e.g., `"Qwen/Qwen3-VL-Embedding-2B"`)
- An absolute or relative path to a locally saved model directory

The `normalize` field controls whether embeddings are normalized to unit length. Normalization is standard practice for cosine similarity computations and is enabled by default [src/evaluation/mmeb_v2/arguments.py:11-14]().

The `instruction` field provides a default instruction that can be overridden on a per-task basis. Different retrieval tasks may benefit from task-specific instructions (e.g., "Retrieve documents that answer the question" vs. "Find visually similar images") [src/evaluation/mmeb_v2/arguments.py:15-18]().

### Code Example

```python
model_args = ModelArguments(
    model_name_or_path="Qwen/Qwen3-VL-Embedding-2B",
    normalize=True,
    instruction="Given a query, retrieve relevant documents."
)
```

**Sources:** [src/evaluation/mmeb_v2/arguments.py:7-18]()

---

## DataArguments

The `DataArguments` dataclass specifies dataset locations, directory structure, and output paths for evaluation results.

### Field Specifications

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `dataset_config` | `str` | `None` | Path to YAML file defining dataset configurations (e.g., `configs/image.yaml`) |
| `data_basedir` | `str` | `None` | Absolute path to base directory containing all evaluation datasets; prepended to dataset paths |
| `encode_output_path` | `str` | `None` | Directory where encoded embeddings and similarity scores are saved as `.pkl` and `.json` files |
| `rerank_output_path` | `str` | `None` | Directory for reranking results; defaults to `{encode_output_path}/rerank_output` if not specified |

### Dataset Configuration YAML Structure

The `dataset_config` YAML files follow this structure:

```yaml
datasets:
  - name: "image_classification"
    type: "image_cls"
    path: "image_datasets/classification"
    split: "test"
    # ... additional task-specific parameters
```

The `data_basedir` is prepended to each dataset's `path` field to construct the full dataset path [src/evaluation/mmeb_v2/arguments.py:26-29]().

### Output Path Conventions

- **encode_output_path**: Contains cached embeddings in pickle format (`.pkl`) and evaluation scores in JSON format (`.json`)
- **rerank_output_path**: Contains reranked candidate lists and final relevance scores after the two-stage retrieval process [src/evaluation/mmeb_v2/arguments.py:35-38]()

### Code Example

```python
data_args = DataArguments(
    dataset_config="configs/image.yaml",
    data_basedir="/data/mmeb_datasets",
    encode_output_path="./outputs/embeddings",
    rerank_output_path="./outputs/rerank_results"
)
```

**Sources:** [src/evaluation/mmeb_v2/arguments.py:21-38]()

---

## EvalArguments

The `EvalArguments` dataclass extends HuggingFace's `TrainingArguments` to provide distributed training and evaluation configuration.

### Architecture

```mermaid
graph LR
    TrainingArguments["transformers.TrainingArguments<br/>(Base Class)"]
    EvalArguments["EvalArguments<br/>(Inherits all fields)"]
    
    TrainingArguments --> EvalArguments
    
    subgraph "Inherited Fields (Partial List)"
        BS["per_device_eval_batch_size"]
        OUT["output_dir"]
        RANK["local_rank"]
        WORLD["world_size"]
        DDP_FIND["ddp_find_unused_parameters"]
        FP16["fp16"]
        BF16["bf16"]
    end
    
    EvalArguments -.uses.-> BS
    EvalArguments -.uses.-> OUT
    EvalArguments -.uses.-> RANK
    EvalArguments -.uses.-> WORLD
    EvalArguments -.uses.-> DDP_FIND
    EvalArguments -.uses.-> FP16
    EvalArguments -.uses.-> BF16
```

**Diagram: EvalArguments Inheritance Structure**  
`EvalArguments` is a thin wrapper that provides all distributed training capabilities from `TrainingArguments` without adding custom fields.

### Key Inherited Fields

The `EvalArguments` class inherits all fields from `transformers.TrainingArguments` [src/evaluation/mmeb_v2/arguments.py:41-42](). The most relevant inherited fields for distributed evaluation include:

| Inherited Field | Purpose in Evaluation Context |
|-----------------|-------------------------------|
| `per_device_eval_batch_size` | Batch size per GPU during evaluation |
| `output_dir` | Directory for saving checkpoints and logs |
| `local_rank` | GPU rank in distributed training (set by `torchrun`) |
| `world_size` | Total number of processes in distributed setup |
| `ddp_find_unused_parameters` | Whether to find unused parameters in DDP |
| `fp16` / `bf16` | Mixed precision training/evaluation flags |
| `dataloader_num_workers` | Number of subprocesses for data loading |
| `dataloader_pin_memory` | Whether to pin memory in data loaders |

### Usage in Distributed Evaluation

The `eval_embedding.sh` and `eval_reranker.sh` scripts use `torchrun` to launch distributed processes. The `TrainingArguments` infrastructure automatically handles:
- Process group initialization via NCCL backend
- Rank and world size assignment
- Gradient synchronization (though not used during inference)
- Output directory creation and management

### Code Example

```python
eval_args = EvalArguments(
    output_dir="./outputs",
    per_device_eval_batch_size=8,
    dataloader_num_workers=4,
    fp16=True,
    local_rank=-1  # Automatically set by torchrun
)
```

**Sources:** [src/evaluation/mmeb_v2/arguments.py:41-42]()

---

## RerankArguments

The `RerankArguments` dataclass configures the reranking stage of the two-stage retrieval pipeline.

### Field Specifications

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `model_name_or_path` | `str` | `None` | Path or HuggingFace repository ID for the Qwen3-VL-Reranker model |
| `instruction` | `str` | `"Given a search query, retrieve relevant candidates that answer the query."` | Instruction prepended to query-document pairs for relevance scoring |
| `topk` | `int` | `100` | Number of top candidates from embedding-based retrieval to rerank |

### Two-Stage Retrieval Context

The `topk` parameter defines the cutoff between the two retrieval stages:

1. **Stage 1 (Embedding-based recall)**: Fast similarity search retrieves top-K candidates from the full corpus
2. **Stage 2 (Reranking)**: Expensive cross-attention reranker scores only the top-K candidates

The default value of `topk=100` balances recall (ensuring relevant documents are in the candidate set) against computational cost (reranking overhead is proportional to K) [src/evaluation/mmeb_v2/arguments.py:56]().

### Instruction Format

The `instruction` field is incorporated into the reranker prompt template (typically defined in a Jinja file). The reranker uses a different default instruction than the embedding model because it performs a different task:
- **Embedding instruction**: Describes the semantic space (e.g., "Represent the document")
- **Reranker instruction**: Frames the relevance judgment task (e.g., "Given a query, determine if the document is relevant")

[src/evaluation/mmeb_v2/arguments.py:50-53]()

### Code Example

```python
rerank_args = RerankArguments(
    model_name_or_path="Qwen/Qwen3-VL-Reranker-2B",
    instruction="Determine if the document answers the user's question.",
    topk=100
)
```

**Sources:** [src/evaluation/mmeb_v2/arguments.py:45-56]()

---

## Configuration Parsing and Integration

```mermaid
graph TB
    subgraph "Shell Script Layer"
        EMBED_SH["eval_embedding.sh"]
        RERANK_SH["eval_reranker.sh"]
    end
    
    subgraph "Python Argument Parsing"
        PARSER["HfArgumentParser<br/>from transformers"]
        PARSE_FUNC["parse_arguments()<br/>function"]
    end
    
    subgraph "Dataclass Instantiation"
        MA["ModelArguments<br/>instance"]
        DA["DataArguments<br/>instance"]
        EA["EvalArguments<br/>instance"]
        RA["RerankArguments<br/>instance"]
    end
    
    subgraph "Model and Pipeline Setup"
        EMBEDDER["MMEBEmbeddingModel"]
        RERANKER["Qwen3VLReranker"]
        DATASET["AutoEvalPairDataset"]
        DDP_SETUP["DDP initialization"]
    end
    
    EMBED_SH -->|"--model_name_or_path<br/>--dataset_config<br/>--per_device_eval_batch_size"| PARSER
    RERANK_SH -->|"--model_name_or_path<br/>--topk<br/>--instruction"| PARSER
    
    PARSER --> PARSE_FUNC
    
    PARSE_FUNC -->|"parse_args_into_dataclasses()"| MA
    PARSE_FUNC -->|"parse_args_into_dataclasses()"| DA
    PARSE_FUNC -->|"parse_args_into_dataclasses()"| EA
    PARSE_FUNC -->|"parse_args_into_dataclasses()"| RA
    
    MA -->|"model_name_or_path<br/>normalize<br/>instruction"| EMBEDDER
    RA -->|"model_name_or_path<br/>instruction"| RERANKER
    DA -->|"dataset_config<br/>data_basedir"| DATASET
    EA -->|"local_rank<br/>per_device_eval_batch_size"| DDP_SETUP
    
    EMBEDDER --> EVAL_LOOP["Evaluation Loop"]
    RERANKER --> EVAL_LOOP
    DATASET --> EVAL_LOOP
    DDP_SETUP --> EVAL_LOOP
```

**Diagram: Configuration Parsing and Model Initialization Flow**  
This diagram traces the complete path from shell script arguments through dataclass instantiation to model and pipeline component initialization.

### Parsing Mechanism

The evaluation scripts use `transformers.HfArgumentParser` to automatically parse command-line arguments into dataclass instances. The parser:

1. Inspects dataclass field definitions and types
2. Generates command-line argument names from field names (e.g., `model_name_or_path` becomes `--model_name_or_path`)
3. Uses field metadata `"help"` strings for argument help text
4. Applies default values from field definitions
5. Validates argument types and raises errors for invalid inputs

This approach eliminates boilerplate argument parsing code and ensures consistency between configuration definition and usage.

### Integration Pattern

The typical integration pattern in evaluation scripts follows this structure:

```python
# Parse arguments into dataclass instances
parser = HfArgumentParser((ModelArguments, DataArguments, EvalArguments))
model_args, data_args, eval_args = parser.parse_args_into_dataclasses()

# Use configurations to initialize components
model = MMEBEmbeddingModel(
    model_name_or_path=model_args.model_name_or_path,
    normalize=model_args.normalize,
    instruction=model_args.instruction
)

# Load datasets based on configuration
dataset_loader = AutoEvalPairDataset(
    config_path=data_args.dataset_config,
    base_dir=data_args.data_basedir
)
```

**Sources:** [src/evaluation/mmeb_v2/arguments.py:1-57]()

---

## Field Reference Summary

### Complete Field Listing

| Configuration Class | Field Name | Type | Required | Default Value |
|---------------------|------------|------|----------|---------------|
| `ModelArguments` | `model_name_or_path` | `str` | Yes | - |
| `ModelArguments` | `normalize` | `bool` | No | `True` |
| `ModelArguments` | `instruction` | `str` | No | `"Represent the user's input."` |
| `DataArguments` | `dataset_config` | `str` | No | `None` |
| `DataArguments` | `data_basedir` | `str` | No | `None` |
| `DataArguments` | `encode_output_path` | `str` | No | `None` |
| `DataArguments` | `rerank_output_path` | `str` | No | `None` |
| `EvalArguments` | *(inherits all)* | *(various)* | - | *(see TrainingArguments)* |
| `RerankArguments` | `model_name_or_path` | `str` | No | `None` |
| `RerankArguments` | `instruction` | `str` | No | `"Given a search query, retrieve relevant candidates that answer the query."` |
| `RerankArguments` | `topk` | `int` | No | `100` |

### Command-Line Usage Examples

**Embedding evaluation:**
```bash
python eval_embedding.py \
  --model_name_or_path Qwen/Qwen3-VL-Embedding-2B \
  --normalize true \
  --instruction "Represent the document for retrieval." \
  --dataset_config configs/image.yaml \
  --data_basedir /data/mmeb_v2 \
  --encode_output_path ./outputs/embeddings \
  --per_device_eval_batch_size 8 \
  --output_dir ./outputs
```

**Reranking evaluation:**
```bash
python eval_reranker.py \
  --model_name_or_path Qwen/Qwen3-VL-Reranker-2B \
  --instruction "Determine relevance between query and document." \
  --topk 100 \
  --dataset_config configs/image.yaml \
  --encode_output_path ./outputs/embeddings \
  --rerank_output_path ./outputs/rerank
```

**Sources:** [src/evaluation/mmeb_v2/arguments.py:1-57]()

---

