<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · page 7 Development Guide · fetched 2026-11-18 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evaluation/mmeb_v2/arguments.py](src/evaluation/mmeb_v2/arguments.py)
- [src/evaluation/mmeb_v2/models.py](src/evaluation/mmeb_v2/models.py)

</details>



This document provides technical information for developers who want to extend, modify, or contribute to the Qwen3-VL-Embedding codebase. It covers the repository structure, core model classes, configuration systems, and patterns for adding new dataset loaders.

For information about using the models for inference, see [Usage Guide](#4). For running existing evaluations, see [Running Evaluations](#5.4).

---

## 7.1 Repository Structure

The repository follows a modular organization separating models, evaluation infrastructure, orchestration scripts, and examples.

### Directory Layout

```
Qwen3-VL-Embedding/
├── src/
│   ├── models/                      # Model implementations
│   │   ├── qwen3_vl_embedding.py   # Qwen3VLEmbedder class
│   │   └── qwen3_vl_reranker.py    # Qwen3VLReranker class
│   └── evaluation/
│       └── mmeb_v2/                 # Evaluation framework
│           ├── eval_embedding.py    # Embedding evaluation script
│           ├── eval_reranker.py     # Reranker evaluation script
│           ├── models.py            # MMEBEmbeddingModel wrapper
│           ├── arguments.py         # Configuration dataclasses
│           ├── data_loader.py       # AutoEvalPairDataset registry
│           └── data_loaders/        # Individual dataset loaders
│               ├── image_*.py
│               ├── video_*.py
│               └── visdoc_*.py
├── scripts/
│   ├── eval_embedding.sh            # Multi-node orchestration
│   ├── eval_reranker.sh             # Multi-node orchestration
│   ├── download_data.sh             # Data acquisition
│   └── gather_results.py            # Results aggregation
├── examples/
│   ├── embedding.ipynb              # Basic usage examples
│   ├── Multimodal_RAG.ipynb        # End-to-end pipeline
│   ├── embedding_vllm.ipynb        # vLLM examples
│   └── reranker_vllm.ipynb         # vLLM reranker
└── data/
    ├── image-tasks/                 # MMEB-V2 image datasets
    ├── video-tasks/                 # MMEB-V2 video datasets
    └── visdoc-tasks/                # Visual document datasets
```

### Module Organization

**Core Models** ([src/models/]()): Contains the primary model wrappers `Qwen3VLEmbedder` and `Qwen3VLReranker`. These classes provide the `process()` method interface for both Transformers and vLLM backends.

**Evaluation Framework** ([src/evaluation/mmeb_v2/]()): Implements a distributed evaluation pipeline with DDP support. The main entry points are [eval_embedding.py]() and [eval_reranker.py](), which orchestrate model loading, dataset iteration, and metric computation.

**Orchestration Scripts** ([scripts/]()): Shell scripts that launch distributed evaluation jobs using `torchrun`, handle multi-node coordination, and aggregate results. These scripts set environment variables and pass arguments to the Python evaluation scripts.

**Examples** ([examples/]()): Jupyter notebooks demonstrating various use cases from basic embedding generation to complete RAG pipelines. These serve as both documentation and integration tests.

**Sources**: Repository structure inferred from system diagrams and file organization.

---

## 7.2 Core Model Classes

The codebase uses several wrapper classes to adapt Hugging Face models for evaluation and distributed training.

### Class Hierarchy

```mermaid
graph TB
    subgraph "Model Implementations"
        Qwen3VLEmbedder["Qwen3VLEmbedder<br/>src/models/qwen3_vl_embedding.py"]
        Qwen3VLReranker["Qwen3VLReranker<br/>src/models/qwen3_vl_reranker.py"]
        HFModel["Qwen3VLForConditionalGeneration<br/>Hugging Face base model"]
    end
    
    subgraph "Evaluation Wrappers"
        MMEBModel["MMEBEmbeddingModel<br/>src/evaluation/mmeb_v2/models.py"]
    end
    
    subgraph "Configuration"
        ModelArgs["ModelArguments<br/>src/evaluation/mmeb_v2/arguments.py"]
        DataArgs["DataArguments"]
        EvalArgs["EvalArguments"]
        RerankArgs["RerankArguments"]
    end
    
    HFModel --> Qwen3VLEmbedder
    HFModel --> Qwen3VLReranker
    Qwen3VLEmbedder --> MMEBModel
    
    ModelArgs -.->|"configures"| MMEBModel
    DataArgs -.->|"configures"| EvalScript["eval_embedding.py"]
    EvalArgs -.->|"configures"| EvalScript
    RerankArgs -.->|"configures"| RerankScript["eval_reranker.py"]
    
    MMEBModel --> EvalScript
```

**Sources**: [src/evaluation/mmeb_v2/models.py](), [src/evaluation/mmeb_v2/arguments.py]()

---

### 7.2.1 MMEBEmbeddingModel

The `MMEBEmbeddingModel` class ([src/evaluation/mmeb_v2/models.py:10-122]()) wraps `Qwen3VLEmbedder` to provide distributed training capabilities and contrastive learning loss computation.

#### Key Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| Model Loading | `load()` classmethod instantiates `Qwen3VLEmbedder` |
| Embedding Encoding | `encode_input()` handles both raw and preprocessed inputs |
| Distributed Training | DDP setup via `dist.is_initialized()` check |
| Contrastive Learning | `forward()` computes cross-entropy loss with temperature scaling |
| Tensor Gathering | `_dist_gather()` collects embeddings across processes |
| Similarity Computation | `compute_similarity()` calculates cosine similarity matrix |

#### Initialization Pattern

```mermaid
graph LR
    subgraph "Initialization Flow"
        Load["MMEBEmbeddingModel.load()"]
        CreateEmbedder["Qwen3VLEmbedder()"]
        CheckDDP["dist.is_initialized()"]
        SetRank["dist.get_rank()<br/>dist.get_world_size()"]
        Return["MMEBEmbeddingModel<br/>instance"]
    end
    
    Load --> CreateEmbedder
    CreateEmbedder --> CheckDDP
    CheckDDP -->|"True"| SetRank
    CheckDDP -->|"False"| Return
    SetRank --> Return
```

The `load()` method ([src/evaluation/mmeb_v2/models.py:38-51]()) accepts:
- `model_name_or_path`: Path to model weights or Hugging Face Hub ID
- `normalize`: Whether to L2-normalize embeddings (default: `True`)
- `temperature`: Temperature for contrastive loss scaling (default: `0.02`)
- `instruction`: Default instruction prepended to queries
- `**kwargs`: Additional arguments passed to `Qwen3VLEmbedder`

#### Encoding Process

The `encode_input()` method ([src/evaluation/mmeb_v2/models.py:57-77]()) handles two input formats:

**Format 1: Preprocessed Tensors**
```python
inputs = {
    'input_ids': torch.Tensor,
    'attention_mask': torch.Tensor,
    'pixel_values': torch.Tensor,
    'image_grid_thw': torch.Tensor
}
```
For preprocessed inputs, it calls `self.encoder.forward()` directly and applies last-token pooling via `_pooling_last()` ([src/evaluation/mmeb_v2/models.py:79-84]()).

**Format 2: Raw Multimodal Inputs**
```python
inputs = {
    'text': str,
    'image': str | PIL.Image,
    'video': str,
    'instruction': str
}
```
For raw inputs, it delegates to `self.encoder.process()` which handles tokenization and preprocessing.

#### Distributed Contrastive Learning

The `forward()` method ([src/evaluation/mmeb_v2/models.py:86-109]()) implements in-batch contrastive learning:

1. **Encode Queries and Targets**: Calls `encode_input()` for `qry` and `tgt` batches
2. **Gather Across Processes**: Uses `_dist_gather()` to collect all embeddings if DDP is enabled
3. **Compute Similarity Matrix**: Calculates `scores = (qry @ tgt.T) / temperature`
4. **Create Targets**: Generates diagonal target indices for positive pairs
5. **Compute Loss**: Applies `CrossEntropyLoss` and scales by world size

The `_dist_gather()` method ([src/evaluation/mmeb_v2/models.py:111-117]()) uses `torch.distributed.all_gather()` to collect tensors from all processes while maintaining gradient flow for the local process.

**Sources**: [src/evaluation/mmeb_v2/models.py:10-122]()

---

### 7.2.2 Configuration Classes

The evaluation framework uses dataclasses from [src/evaluation/mmeb_v2/arguments.py]() to manage configuration.

#### Configuration Dataclasses

```mermaid
graph TB
    subgraph "Configuration Classes"
        ModelArgs["@dataclass ModelArguments"]
        DataArgs["@dataclass DataArguments"]
        EvalArgs["@dataclass EvalArguments"]
        RerankArgs["@dataclass RerankArguments"]
        TrainingArgs["TrainingArguments<br/>from transformers"]
    end
    
    subgraph "ModelArguments Fields"
        MA1["model_name_or_path: str"]
        MA2["normalize: bool = True"]
        MA3["instruction: str = 'Represent...'"]
    end
    
    subgraph "DataArguments Fields"
        DA1["dataset_config: str"]
        DA2["data_basedir: str"]
        DA3["encode_output_path: str"]
        DA4["rerank_output_path: str"]
    end
    
    subgraph "RerankArguments Fields"
        RA1["model_name_or_path: str"]
        RA2["instruction: str = 'Given a search...'"]
        RA3["topk: int = 100"]
    end
    
    TrainingArgs --> EvalArgs
    
    ModelArgs --- MA1
    ModelArgs --- MA2
    ModelArgs --- MA3
    
    DataArgs --- DA1
    DataArgs --- DA2
    DataArgs --- DA3
    DataArgs --- DA4
    
    RerankArgs --- RA1
    RerankArgs --- RA2
    RerankArgs --- RA3
```

#### ModelArguments

Defined at [src/evaluation/mmeb_v2/arguments.py:6-18](), this dataclass configures the embedding model:

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `model_name_or_path` | `str` | Required | Path or Hub ID for model weights |
| `normalize` | `bool` | `True` | Apply L2 normalization to embeddings |
| `instruction` | `str` | `"Represent the user's input."` | Default instruction for queries |

#### DataArguments

Defined at [src/evaluation/mmeb_v2/arguments.py:20-38](), this dataclass configures dataset loading and output paths:

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `dataset_config` | `str` | `None` | YAML file path with dataset configuration |
| `data_basedir` | `str` | `None` | Absolute path prepended to dataset paths |
| `encode_output_path` | `str` | `None` | Directory for saving embeddings |
| `rerank_output_path` | `str` | `None` | Directory for reranker outputs |

The `dataset_config` typically points to YAML files like `configs/image.yaml`, `configs/video.yaml`, or `configs/visdoc.yaml` that specify which datasets to evaluate.

#### EvalArguments

Defined at [src/evaluation/mmeb_v2/arguments.py:40-42](), this dataclass inherits from `transformers.TrainingArguments` and controls distributed execution parameters:
- `per_device_eval_batch_size`: Batch size per GPU
- `dataloader_num_workers`: Number of data loading workers
- `local_rank`: Process rank for DDP (set by `torchrun`)

#### RerankArguments

Defined at [src/evaluation/mmeb_v2/arguments.py:44-56](), this dataclass configures the reranking stage:

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `model_name_or_path` | `str` | `None` | Path or Hub ID for reranker model |
| `instruction` | `str` | `"Given a search query..."` | Instruction for reranker |
| `topk` | `int` | `100` | Number of candidates to rerank |

#### Usage in Evaluation Scripts

Both [eval_embedding.py]() and [eval_reranker.py]() use `HfArgumentParser` to parse these dataclasses from command-line arguments or JSON files:

```python
from transformers import HfArgumentParser
parser = HfArgumentParser((ModelArguments, DataArguments, EvalArguments))
model_args, data_args, eval_args = parser.parse_args_into_dataclasses()
```

**Sources**: [src/evaluation/mmeb_v2/arguments.py:1-57]()

---

## 7.3 Dataset Loader Development

The evaluation framework uses a registry pattern to manage 78+ dataset loaders. New datasets can be added by implementing the loader interface and registering it.

### Dataset Loader Architecture

```mermaid
graph TB
    subgraph "Registry System"
        Registry["AutoEvalPairDataset<br/>src/evaluation/mmeb_v2/data_loader.py"]
        Register["@register_dataset<br/>decorator"]
    end
    
    subgraph "Dataset Loader Implementation"
        LoaderFunc["data_prepare()<br/>function"]
        MetaHook["@add_metainfo_hook<br/>decorator"]
        Preprocess["Preprocessing<br/>frame extraction, path resolution"]
    end
    
    subgraph "Structured Output"
        QueryInput["query_input<br/>Dict[str, Any]"]
        CandInput["cand_input<br/>List[Dict[str, Any]]"]
        DatasetInfos["dataset_infos<br/>Dict[str, Any]"]
    end
    
    subgraph "Example Loaders"
        ImageCls["image_cls_dataset.py"]
        ImageQA["image_qa_dataset.py"]
        VideoQA["activitynetqa_dataset.py"]
        VideoRet["didemo_dataset.py"]
        MomentRet["moment_retrieval_datasets.py"]
    end
    
    Register --> LoaderFunc
    MetaHook --> LoaderFunc
    
    LoaderFunc --> Preprocess
    Preprocess --> QueryInput
    Preprocess --> CandInput
    Preprocess --> DatasetInfos
    
    Registry --> ImageCls
    Registry --> ImageQA
    Registry --> VideoQA
    Registry --> VideoRet
    Registry --> MomentRet
```

### Dataset Loader Interface

Each dataset loader must implement a `data_prepare()` function that returns a tuple of three elements:

```python
def data_prepare(
    data_dir: str,
    split: str = 'test',
    **kwargs
) -> Tuple[Dict, List[Dict], Dict]:
    """
    Args:
        data_dir: Base directory containing the dataset
        split: Dataset split ('train', 'test', 'val')
        **kwargs: Additional dataset-specific parameters
    
    Returns:
        query_input: Query specification
        cand_input: List of candidate documents
        dataset_infos: Metadata about the task
    """
    pass
```

### Output Format Specification

#### query_input Structure

Contains the query specification with optional multimodal content:

```python
query_input = {
    'text': str,              # Optional: text query
    'image': str | List[str], # Optional: image path(s) or URL(s)
    'video': str,             # Optional: video path
    'instruction': str,       # Task instruction
}
```

#### cand_input Structure

List of candidate documents, each with the same structure as `query_input`:

```python
cand_input = [
    {
        'text': str,
        'image': str | List[str],
        'video': str,
    },
    # ... more candidates
]
```

#### dataset_infos Structure

Metadata required for metric computation:

```python
dataset_infos = {
    'cand_names': List[str],  # Candidate identifiers for retrieval tasks
    'label_name': str,        # Ground truth label for classification tasks
    # Additional task-specific metadata
}
```

### Registration Pattern

Dataset loaders are registered using the `@register_dataset` decorator:

```python
from src.evaluation.mmeb_v2.data_loader import register_dataset

@register_dataset('my_dataset_name')
def data_prepare(data_dir, split='test', **kwargs):
    # Implementation
    return query_input, cand_input, dataset_infos
```

The registry is accessed via `AutoEvalPairDataset`:

```python
loader = AutoEvalPairDataset.get('my_dataset_name')
query, candidates, info = loader(data_dir='/path/to/data')
```

### Preprocessing Utilities

#### Path Resolution

For image datasets, resolve paths relative to the dataset directory:

```python
import os

def resolve_image_path(image_name: str, data_dir: str) -> str:
    """Resolve relative image path to absolute path."""
    return os.path.join(data_dir, 'images', image_name)
```

#### Video Frame Extraction

For video datasets, extract frames using OpenCV:

```python
import cv2

def extract_frames(video_path: str, num_frames: int = 8) -> List[str]:
    """Extract evenly-spaced frames from video."""
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_indices = np.linspace(0, total_frames - 1, num_frames, dtype=int)
    
    frames = []
    for idx in frame_indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if ret:
            frame_path = f"/tmp/{video_path.stem}_frame_{idx}.jpg"
            cv2.imwrite(frame_path, frame)
            frames.append(frame_path)
    
    cap.release()
    return frames
```

#### Instruction Cleaning

Remove placeholder text from instructions:

```python
def clean_instruction(instruction: str) -> str:
    """Remove common placeholders from instruction text."""
    placeholders = ['<image>', '<video>', '{image}', '{video}']
    for placeholder in placeholders:
        instruction = instruction.replace(placeholder, '')
    return instruction.strip()
```

### Example: Image Classification Loader

A minimal image classification loader implementation:

```python
@register_dataset('image_cls_example')
def data_prepare(data_dir, split='test', **kwargs):
    import json
    
    # Load annotations
    anno_path = os.path.join(data_dir, f'{split}.json')
    with open(anno_path, 'r') as f:
        data = json.load(f)
    
    # Query input (typically empty for classification)
    query_input = {
        'image': resolve_image_path(data['image'], data_dir),
        'instruction': 'Classify this image.',
    }
    
    # Candidates (class labels as text)
    cand_input = [
        {'text': label}
        for label in data['classes']
    ]
    
    # Metadata
    dataset_infos = {
        'label_name': data['ground_truth_label'],
        'cand_names': data['classes'],
    }
    
    return query_input, cand_input, dataset_infos
```

### Example: Retrieval Loader

A minimal retrieval task loader:

```python
@register_dataset('retrieval_example')
def data_prepare(data_dir, split='test', **kwargs):
    import json
    
    # Load query and corpus
    with open(os.path.join(data_dir, f'{split}_query.json')) as f:
        query_data = json.load(f)
    with open(os.path.join(data_dir, 'corpus.json')) as f:
        corpus_data = json.load(f)
    
    # Query input
    query_input = {
        'text': query_data['text'],
        'instruction': 'Find relevant documents for this query.',
    }
    
    # Candidates (corpus documents)
    cand_input = [
        {
            'text': doc['text'],
            'image': resolve_image_path(doc['image'], data_dir)
        }
        for doc in corpus_data
    ]
    
    # Metadata
    dataset_infos = {
        'cand_names': [doc['id'] for doc in corpus_data],
        # Note: ground truth relevance is handled separately
    }
    
    return query_input, cand_input, dataset_infos
```

### Integration with Evaluation Pipeline

Once registered, dataset loaders are automatically discovered by the evaluation scripts. The YAML configuration files ([configs/image.yaml](), [configs/video.yaml](), etc.) specify which datasets to evaluate:

```yaml
datasets:
  - name: my_dataset_name
    type: classification  # or 'retrieval'
    data_dir: /path/to/dataset
    split: test
```

The evaluation script ([eval_embedding.py]()) iterates through configured datasets:

```python
# Load dataset configuration
with open(data_args.dataset_config) as f:
    config = yaml.safe_load(f)

# Process each dataset
for dataset_config in config['datasets']:
    loader = AutoEvalPairDataset.get(dataset_config['name'])
    query, candidates, info = loader(
        data_dir=dataset_config['data_dir'],
        split=dataset_config.get('split', 'test')
    )
    # ... encode and evaluate
```

**Sources**: System diagrams describing AutoEvalPairDataset registry pattern, inferred from evaluation framework architecture.

---

## Summary

This development guide covered three main areas:

1. **Repository Structure**: The modular organization with separate directories for models, evaluation, scripts, and examples
2. **Core Classes**: The `MMEBEmbeddingModel` wrapper for distributed training and configuration dataclasses for argument management
3. **Dataset Loaders**: The registry pattern for adding new evaluation datasets with standardized input/output formats

For implementing custom models or modifying existing architectures, refer to [Model Architecture](#3). For running evaluations with custom configurations, see [Running Evaluations](#5.4).

---

