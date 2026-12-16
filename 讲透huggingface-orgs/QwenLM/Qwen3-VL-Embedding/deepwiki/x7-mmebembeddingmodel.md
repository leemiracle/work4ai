<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · extra page MMEBEmbeddingModel · fetched 2026-11-18 -->

# MMEBEmbeddingModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evaluation/mmeb_v2/models.py](src/evaluation/mmeb_v2/models.py)

</details>



## Purpose and Scope

The `MMEBEmbeddingModel` class is a specialized wrapper around `Qwen3VLEmbedder` designed specifically for the MMEB-V2 evaluation framework. It provides a consistent interface for distributed evaluation, contrastive learning, and similarity computation. This class is primarily used by the evaluation pipeline to encode inputs and compute metrics.

For information about using the embedding model directly in production, see [Embedding Generation](#4.1.1). For details on the evaluation framework architecture, see [Evaluation Framework Architecture](#5.2.1). For the underlying embedder implementation, see [Qwen3-VL-Embedding Model](#3.1).

**Sources:** [src/evaluation/mmeb_v2/models.py:10-11]()

---

## Class Architecture

The `MMEBEmbeddingModel` is implemented as a PyTorch `nn.Module` that wraps a `Qwen3VLEmbedder` instance and adds evaluation-specific functionality including normalization, temperature scaling, distributed training support, and contrastive loss computation.

### Component Diagram

```mermaid
graph TB
    subgraph MMEBEmbeddingModel["MMEBEmbeddingModel (nn.Module)"]
        ENCODER["encoder: Qwen3VLEmbedder"]
        NORMALIZE["normalize: bool"]
        TEMP["temperature: float"]
        LOSS["cross_entropy: nn.CrossEntropyLoss"]
        DDP_STATE["DDP State:<br/>is_ddp, process_rank, world_size"]
    end
    
    subgraph CoreMethods["Core Methods"]
        LOAD["load(model_name_or_path, normalize, temperature, instruction)"]
        ENCODE["encode_input(inputs: Dict)"]
        FORWARD["forward(qry, tgt)"]
        SIMILARITY["compute_similarity(q_reps, p_reps)"]
    end
    
    subgraph InternalMethods["Internal Methods"]
        POOL["_pooling_last(hidden_state, attention_mask)"]
        GATHER["_dist_gather(t: Tensor)"]
    end
    
    subgraph Properties["Properties"]
        DEVICE["device property"]
        CONFIG["config property"]
    end
    
    ENCODER --> ENCODE
    NORMALIZE --> ENCODE
    TEMP --> FORWARD
    LOSS --> FORWARD
    DDP_STATE --> FORWARD
    DDP_STATE --> GATHER
    
    LOAD --> ENCODER
    ENCODE --> POOL
    FORWARD --> ENCODE
    FORWARD --> GATHER
    FORWARD --> LOSS
    
    ENCODER --> DEVICE
    ENCODER --> CONFIG
    
    style MMEBEmbeddingModel fill:#f9f9f9
    style CoreMethods fill:#e1f5ff
    style InternalMethods fill:#fff5e1
```

**Sources:** [src/evaluation/mmeb_v2/models.py:10-28]()

---

## Initialization and Configuration

### Constructor Parameters

The `MMEBEmbeddingModel` constructor accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `encoder` | `Qwen3VLEmbedder` | Required | The underlying embedding model |
| `normalize` | `bool` | `True` | Whether to L2-normalize embeddings |
| `temperature` | `float` | `0.02` | Temperature scaling for contrastive loss |

**Sources:** [src/evaluation/mmeb_v2/models.py:13-21]()

### Class Method: load()

The `load()` class method provides a convenient way to instantiate the model from a pretrained checkpoint:

```python
MMEBEmbeddingModel.load(
    model_name_or_path: str,
    normalize: bool = True,
    temperature: float = 0.02,
    instruction: Optional[str] = None,
    **kwargs
) -> MMEBEmbeddingModel
```

| Parameter | Description |
|-----------|-------------|
| `model_name_or_path` | HuggingFace model identifier or local path |
| `normalize` | Whether to normalize embeddings |
| `temperature` | Temperature for contrastive loss scaling |
| `instruction` | Default instruction for query encoding |
| `**kwargs` | Additional arguments passed to `Qwen3VLEmbedder` (e.g., `attn_implementation`, `torch_dtype`, `device_map`) |

The method creates a `Qwen3VLEmbedder` with the default instruction "Represent the user's input." unless overridden.

**Sources:** [src/evaluation/mmeb_v2/models.py:37-51]()

### Distributed Training Setup

During initialization, the class detects whether PyTorch Distributed Data Parallel (DDP) is active and stores relevant state:

```mermaid
graph LR
    INIT["__init__()"]
    CHECK["dist.is_initialized()"]
    RANK["dist.get_rank()"]
    WORLD["dist.get_world_size()"]
    
    INIT --> CHECK
    CHECK -->|True| RANK
    CHECK -->|True| WORLD
    CHECK -->|False| SINGLE["is_ddp = False"]
    
    RANK --> STATE["process_rank stored"]
    WORLD --> STATE2["world_size stored"]
```

This state is used later for distributed gradient gathering and loss scaling.

**Sources:** [src/evaluation/mmeb_v2/models.py:23-27]()

---

## Encoding Methods

### encode_input()

The `encode_input()` method is the primary interface for generating embeddings from multimodal inputs:

```python
def encode_input(inputs: Dict) -> Tensor
```

**Input Format:** The method accepts two input formats:

1. **Raw multimodal inputs** (dict or list of dicts) containing keys like `'text'`, `'image'`, `'video'`, `'instruction'`
2. **Pre-processed tensor inputs** containing keys like `'input_ids'`, `'attention_mask'`, `'pixel_values'`

**Processing Flow:**

```mermaid
graph TB
    INPUT["inputs: Dict"]
    CHECK{"Contains<br/>'input_ids'?"}
    
    PREPROC["Pre-processed path"]
    RAW["Raw input path"]
    
    FORWARD["encoder.forward(inputs)"]
    PROCESS["encoder.process(inputs)"]
    
    EXTRACT["Extract last_hidden_state<br/>and attention_mask"]
    POOL["_pooling_last()"]
    NORM_CHECK{"normalize<br/>enabled?"}
    NORM["F.normalize(pooled, p=2, dim=-1)"]
    
    LISTCHECK{"Is single dict?"}
    LISTIFY["Convert to [inputs]"]
    
    OUTPUT["Return embeddings"]
    
    INPUT --> CHECK
    CHECK -->|Yes| PREPROC
    CHECK -->|No| RAW
    
    PREPROC --> FORWARD
    FORWARD --> EXTRACT
    EXTRACT --> POOL
    POOL --> NORM_CHECK
    NORM_CHECK -->|Yes| NORM
    NORM_CHECK -->|No| OUTPUT
    NORM --> OUTPUT
    
    RAW --> LISTCHECK
    LISTCHECK -->|Yes| LISTIFY
    LISTCHECK -->|No| PROCESS
    LISTIFY --> PROCESS
    PROCESS --> OUTPUT
```

**Sources:** [src/evaluation/mmeb_v2/models.py:57-77]()

### _pooling_last()

This internal method extracts the representation from the last non-padded token in each sequence:

```python
def _pooling_last(hidden_state: Tensor, attention_mask: Tensor) -> Tensor
```

The implementation:
1. Flips the attention mask along the sequence dimension
2. Finds the first non-zero position (which corresponds to the last actual token)
3. Indexes into the hidden state to extract that token's representation

**Sources:** [src/evaluation/mmeb_v2/models.py:79-84]()

---

## Properties

The class exposes two properties that delegate to the underlying encoder:

| Property | Returns | Description |
|----------|---------|-------------|
| `device` | `torch.device` | The device of the underlying model |
| `config` | `PretrainedConfig` | The model configuration object |

**Sources:** [src/evaluation/mmeb_v2/models.py:29-35]()

---

## Distributed Processing

### Forward Pass with DDP Support

The `forward()` method implements contrastive learning with full DDP support:

```python
def forward(
    qry: Dict[str, Tensor] = None,
    tgt: Dict[str, Tensor] = None
) -> Dict
```

**Processing Pipeline:**

```mermaid
graph TB
    QRY["qry: Dict"]
    TGT["tgt: Dict"]
    
    ENC_Q["encode_input(qry)"]
    ENC_T["encode_input(tgt)"]
    
    QRY_REPS["qry_reps: Tensor"]
    TGT_REPS["tgt_reps: Tensor"]
    
    DDP_CHECK{"is_ddp?"}
    
    GATHER_Q["_dist_gather(qry_reps)"]
    GATHER_T["_dist_gather(tgt_reps)"]
    
    ALL_Q["all_qry: Tensor"]
    ALL_T["all_tgt: Tensor"]
    
    MATMUL["torch.matmul(all_qry, all_tgt.T)"]
    SCALE["scores / temperature"]
    
    TARGET["Create target indices:<br/>arange(scores.size(0)) * ratio"]
    
    LOSS["cross_entropy(scores, target)"]
    
    DDP_SCALE{"is_ddp?"}
    SCALE_LOSS["loss * world_size"]
    
    OUTPUT["Return dict with loss,<br/>qry_reps, tgt_reps"]
    
    QRY --> ENC_Q
    TGT --> ENC_T
    
    ENC_Q --> QRY_REPS
    ENC_T --> TGT_REPS
    
    QRY_REPS --> DDP_CHECK
    TGT_REPS --> DDP_CHECK
    
    DDP_CHECK -->|Yes| GATHER_Q
    DDP_CHECK -->|Yes| GATHER_T
    DDP_CHECK -->|No| ALL_Q
    DDP_CHECK -->|No| ALL_T
    
    GATHER_Q --> ALL_Q
    GATHER_T --> ALL_T
    
    ALL_Q --> MATMUL
    ALL_T --> MATMUL
    
    MATMUL --> SCALE
    SCALE --> LOSS
    
    TARGET --> LOSS
    
    LOSS --> DDP_SCALE
    DDP_SCALE -->|Yes| SCALE_LOSS
    DDP_SCALE -->|No| OUTPUT
    SCALE_LOSS --> OUTPUT
```

**Key Aspects:**

1. **Encoding:** Both query and target inputs are encoded independently
2. **Gathering:** If DDP is active, representations are gathered from all processes
3. **Similarity Matrix:** Computed as `matmul(all_qry, all_tgt.T) / temperature`
4. **Target Labels:** Created with stride to handle unequal batch sizes
5. **Loss Scaling:** Multiplied by `world_size` in DDP mode to account for averaging

**Sources:** [src/evaluation/mmeb_v2/models.py:86-109]()

### _dist_gather()

The distributed gathering method collects tensors from all processes:

```python
def _dist_gather(t: Tensor) -> Tensor
```

**Implementation Details:**
1. Makes the input tensor contiguous in memory
2. Creates placeholder tensors for each process
3. Calls `dist.all_gather()` to collect all tensors
4. Replaces the current process's placeholder with the actual local tensor
5. Concatenates all tensors along dimension 0

**Sources:** [src/evaluation/mmeb_v2/models.py:111-117]()

---

## Similarity Computation

The `compute_similarity()` method provides a simple interface for computing pairwise similarities:

```python
def compute_similarity(q_reps: Tensor, p_reps: Tensor) -> Tensor
```

This method performs a matrix multiplication `q_reps @ p_reps.T` to compute all pairwise dot products. When embeddings are normalized (the default), this is equivalent to cosine similarity.

**Output Shape:** `(num_queries, num_passages)`

**Sources:** [src/evaluation/mmeb_v2/models.py:119-121]()

---

## Model Persistence

### save()

The `save()` method persists the model to disk:

```python
def save(output_dir: str)
```

This saves both:
- The underlying transformer model weights
- The processor configuration

**Sources:** [src/evaluation/mmeb_v2/models.py:53-55]()

---

## Usage Example

The following example demonstrates loading and using the model for multimodal similarity computation:

```python
# Load model with Flash Attention 2
model = MMEBEmbeddingModel.load(
    model_name_or_path='path/to/model',
    attn_implementation='flash_attention_2',
    torch_dtype=torch.bfloat16,
    device_map='cuda'
)

# Prepare inputs
inputs = {
    'inputs': [
        {
            'text': "a woman breaks an egg",
            'instruction': 'Find images that corresponds to the given summary.',
        },
        {
            'image': 'https://example.com/image.jpg',
        },
    ],
}

# Generate embeddings
embeddings = model.encode_input(**inputs)

# Compute similarity matrix
scores = model.compute_similarity(embeddings, embeddings)
```

**Sources:** [src/evaluation/mmeb_v2/models.py:124-155]()

---

## Integration with Evaluation Pipeline

The `MMEBEmbeddingModel` is used by the evaluation scripts as follows:

```mermaid
graph TB
    SCRIPT["eval_embedding.py"]
    LOAD["MMEBEmbeddingModel.load()"]
    DDP_WRAP["Wrap with torch.nn.parallel.DistributedDataParallel"]
    
    DATASET["AutoEvalPairDataset"]
    COLLATOR["MultimodalEvalDataCollator"]
    DATALOADER["torch.utils.data.DataLoader"]
    
    BATCH["Batch of query/target pairs"]
    FORWARD["model.forward(qry, tgt)"]
    ENCODE["model.encode_input(inputs)"]
    
    CACHE["Cache embeddings to .pkl"]
    METRICS["Compute RankingMetrics"]
    
    SCRIPT --> LOAD
    LOAD --> DDP_WRAP
    
    SCRIPT --> DATASET
    DATASET --> COLLATOR
    COLLATOR --> DATALOADER
    
    DATALOADER --> BATCH
    BATCH --> FORWARD
    BATCH --> ENCODE
    
    ENCODE --> CACHE
    CACHE --> METRICS
```

The model serves as the core component that:
1. Encodes multimodal inputs into fixed-dimensional vectors
2. Computes contrastive loss during training/validation
3. Produces embeddings for similarity search and ranking metrics

**Sources:** [src/evaluation/mmeb_v2/models.py:1-123]()

---

## Key Design Decisions

### Why a Wrapper Class?

The `MMEBEmbeddingModel` wrapper exists to:

1. **Standardize the interface** for evaluation across different model architectures
2. **Add evaluation-specific logic** (normalization, temperature, loss computation) without modifying the base `Qwen3VLEmbedder`
3. **Handle distributed training** transparently with DDP support
4. **Separate concerns** between production usage (`Qwen3VLEmbedder`) and evaluation (`MMEBEmbeddingModel`)

### Normalization and Temperature

- **Normalization** converts embeddings to unit vectors, making cosine similarity equivalent to dot product
- **Temperature** (default 0.02) scales the similarity scores, controlling the sharpness of the softmax distribution in contrastive learning

Lower temperature values make the model focus more on hard negatives.

**Sources:** [src/evaluation/mmeb_v2/models.py:10-21]()

---

