<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · extra page Embedding Generation · fetched 2026-11-18 -->

# Embedding Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This page documents how to generate embeddings using the `Qwen3VLEmbedder` class through the Transformers interface. For information about reranking documents using generated embeddings, see [Reranking Documents](#4.1.2). For high-performance inference using vLLM, see [vLLM Embedding Generation](#4.2.1).

## Purpose and Scope

The `Qwen3VLEmbedder` class provides a standardized interface for generating semantic embeddings from multimodal inputs including text, images, and videos. These embeddings map diverse input modalities into a unified semantic space where similarity can be computed via dot product or cosine similarity. This page covers:

- Initializing the `Qwen3VLEmbedder` model
- Formatting multimodal inputs for the `process()` method
- Configuration parameters for input processing
- Output format and normalization
- Batch processing strategies

## Embedding Generation Pipeline

The following diagram illustrates the complete flow from multimodal inputs to normalized embeddings:

**Embedding Generation Data Flow**

```mermaid
graph TB
    subgraph "Input Layer"
        TEXT["Text Input<br/>{'text': str}"]
        IMAGE["Image Input<br/>{'image': path/PIL/URL}"]
        VIDEO["Video Input<br/>{'video': path/frames}"]
        MIXED["Mixed Input<br/>{'text': str, 'image': path}"]
    end
    
    subgraph "Qwen3VLEmbedder"
        INIT["__init__()<br/>model_name_or_path<br/>max_length, fps, etc."]
        PROCESS["process(inputs)<br/>Main API method"]
        PROCESSOR["Qwen2VLProcessor<br/>Tokenization & Vision"]
        MODEL["Qwen3VLForConditionalGeneration<br/>LoRA adapters loaded"]
        POOL["Pooling Layer<br/>Extract [EOS] token hidden state"]
        NORM["Normalization<br/>L2 normalize if enabled"]
    end
    
    subgraph "Output"
        EMBED["torch.Tensor<br/>[Batch, Embedding_Dim]<br/>dtype=float32, normalized"]
    end
    
    TEXT --> PROCESS
    IMAGE --> PROCESS
    VIDEO --> PROCESS
    MIXED --> PROCESS
    
    INIT -.initializes.-> PROCESSOR
    INIT -.initializes.-> MODEL
    
    PROCESS --> PROCESSOR
    PROCESSOR --> MODEL
    MODEL --> POOL
    POOL --> NORM
    NORM --> EMBED
    
    style PROCESS fill:#e1f5ff,stroke:#333,stroke-width:3px
    style EMBED fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:156-185](), [examples/embedding.ipynb:86-100](), [src/models/qwen3_vl_embedding.py]() (inferred structure)

## Qwen3VLEmbedder Class

The `Qwen3VLEmbedder` class is the primary interface for generating embeddings. It wraps the `Qwen3VLForConditionalGeneration` base model with LoRA adapters trained specifically for embedding generation.

### Initialization

**Basic Initialization:**

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B"
)
```

**Advanced Initialization with Configuration:**

```python
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-8B",
    max_length=8192,
    min_pixels=4096,
    max_pixels=1843200,
    total_pixels=7864320,
    fps=1.0,
    max_frames=64,
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

**Sources:** [README.md:164-169](), [README.md:275-288](), [examples/embedding.ipynb:86-100]()

### Configuration Parameters

The following table summarizes the initialization parameters for `Qwen3VLEmbedder`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name_or_path` | str | Required | Path to model directory or HuggingFace model identifier |
| `max_length` | int | 8192 | Maximum sequence length for tokenization |
| `min_pixels` | int | 4096 | Minimum resolution for input images (in pixels) |
| `max_pixels` | int | 1843200 | Maximum resolution for input images (≈1280×1440) |
| `total_pixels` | int | 7864320 | Maximum total pixels for video frames (multiplied by 2 internally) |
| `fps` | float | 1.0 | Default frame sampling rate for video files (frames per second) |
| `max_frames` | int | 64 | Maximum number of frames to extract from video input |
| `torch_dtype` | torch.dtype | None | Model precision (e.g., `torch.bfloat16`, `torch.float16`) |
| `attn_implementation` | str | None | Attention implementation (`"flash_attention_2"` for acceleration) |

**Note on Video Processing:** For a 16-frame video with `total_pixels=7864320`, each frame can have up to 983,040 pixels (≈1280×768 resolution) after the internal multiplication by 2.

**Sources:** [README.md:275-288]()

## The process() Method

The `process()` method is the main API for generating embeddings. It accepts a list of multimodal input dictionaries and returns normalized embeddings as a PyTorch tensor.

### Method Signature

```python
def process(
    inputs: List[Dict[str, Any]]
) -> torch.Tensor
```

**Parameters:**
- `inputs`: List of dictionaries, where each dictionary represents one multimodal input sample

**Returns:**
- `torch.Tensor` of shape `[Batch, Embedding_Dim]` where `Embedding_Dim` is 2048 for 2B models and 4096 for 8B models

**Sources:** [README.md:183](), [examples/embedding.ipynb:153]()

### Input Format Specification

Each input dictionary can contain the following keys:

**Multimodal Content Keys:**

| Key | Type | Description |
|-----|------|-------------|
| `text` | str or List[str] | Text input(s) |
| `image` | str/Path/PIL.Image/List | Image path, URL, PIL.Image instance, or list of these |
| `video` | str/Path/List[PIL.Image]/List | Video path, URL, frame sequence, or list of these |
| `instruction` | str | Optional task description (default: "Represent the user's input") |
| `fps` | float | Optional frame sampling rate for this specific video input |
| `max_frames` | int | Optional maximum frames for this specific video input |

**Examples:**

```python
# Text-only input
{"text": "A woman playing with her dog on a beach at sunset."}

# Text with instruction
{
    "text": "Query text here",
    "instruction": "Retrieve images or text relevant to the user's query."
}

# Image input
{"image": "path/to/image.jpg"}

# Image from URL
{"image": "https://example.com/image.jpg"}

# Multiple images
{"image": ["image1.jpg", "image2.jpg"]}

# Video input
{"video": "path/to/video.mp4", "fps": 2.0, "max_frames": 32}

# Mixed modality (text + image)
{
    "text": "Description text",
    "image": "image.jpg"
}
```

**Sources:** [README.md:171-181](), [README.md:233-269](), [examples/embedding.ipynb:171-181]()

## Multimodal Input Processing Flow

The following diagram shows how different input types are processed by the `Qwen3VLEmbedder`:

**Multimodal Processing Architecture**

```mermaid
graph TB
    subgraph "Input Types"
        T["Text String(s)"]
        I["Image Path/URL/PIL"]
        V["Video Path/Frames"]
        M["Mixed: Text + Image/Video"]
    end
    
    subgraph "Preprocessing"
        LOAD_IMG["Image Loading<br/>URL download or file read<br/>Convert to PIL.Image"]
        LOAD_VID["Video Frame Extraction<br/>cv2.VideoCapture<br/>Sample at fps rate<br/>Limit to max_frames"]
        INST_PREP["Instruction Formatting<br/>Prepend to text input"]
    end
    
    subgraph "Qwen2VLProcessor"
        TOK["Tokenization<br/>text → input_ids<br/>+ attention_mask"]
        VIS["Vision Processing<br/>image/video → pixel_values<br/>+ image_grid_thw"]
        MERGE["Merge Modalities<br/>Combine tokens and vision"]
    end
    
    subgraph "Model Forward Pass"
        EMB["Embedding Extraction<br/>model.forward()<br/>Get hidden_states"]
        EOS["EOS Token Selection<br/>Extract last token<br/>from final layer"]
        NORMALIZE["L2 Normalization<br/>Optional, enabled by default"]
    end
    
    T --> INST_PREP
    I --> LOAD_IMG
    V --> LOAD_VID
    M --> INST_PREP
    M --> LOAD_IMG
    
    INST_PREP --> TOK
    LOAD_IMG --> VIS
    LOAD_VID --> VIS
    TOK --> MERGE
    VIS --> MERGE
    
    MERGE --> EMB
    EMB --> EOS
    EOS --> NORMALIZE
    
    NORMALIZE --> OUT["Output Tensor<br/>[B, D]"]
    
    style MERGE fill:#e1f5ff,stroke:#333,stroke-width:2px
    style EOS fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:171-185](), [examples/embedding.ipynb:86-100](), [src/evaluation/mmeb_v2/eval_embedding.py:68-71]()

## Output Format

The `process()` method returns a normalized PyTorch tensor containing the semantic embeddings.

### Output Characteristics

- **Shape:** `[Batch_Size, Embedding_Dimension]`
- **Embedding Dimensions:**
  - Qwen3-VL-Embedding-2B: 2048 dimensions
  - Qwen3-VL-Embedding-8B: 4096 dimensions
- **Data Type:** `torch.float32` (CPU) or matches input device dtype
- **Normalization:** L2-normalized by default (unit vectors)
- **Device:** Matches the model's device (CPU or CUDA)

### Example Output

```python
embeddings = model.process([
    {"text": "Sample text"},
    {"image": "image.jpg"}
])

print(embeddings.shape)  # torch.Size([2, 2048])
print(embeddings.dtype)  # torch.float32
print(torch.norm(embeddings[0]))  # ~1.0 (normalized)
```

**Sources:** [README.md:183-184](), [examples/embedding.ipynb:153-155]()

## Batch Processing

The `Qwen3VLEmbedder` processes multiple inputs efficiently by batching them together. Larger batch sizes improve throughput but require more GPU memory.

### Encoding Helper Function

For large-scale corpus encoding, use batch processing to manage memory:

```python
def encode_corpus(inputs, batch_size=8):
    """Encode corpus in batches."""
    embeddings_list = []
    for i in range(0, len(inputs), batch_size):
        batch = inputs[i:i+batch_size]
        batch_emb = embedder.process(batch)
        embeddings_list.append(batch_emb)
    return torch.cat(embeddings_list, dim=0)

# Usage
corpus_inputs = [{"text": text} for text in corpus_texts]
corpus_embeddings = encode_corpus(corpus_inputs, batch_size=16)
```

**Sources:** [examples/embedding.ipynb:148-156]()

### Distributed Encoding

For evaluation at scale, the framework supports distributed data parallel (DDP) encoding:

```python
# In eval_embedding.py
@torch.no_grad()
def encode_embeddings(
    model: MMEBEmbeddingModel,
    loader: DataLoader,
    encode_side: str,
    full_dataset_len: int,
    description: str = "Encoding"
) -> tuple[np.ndarray, list]:
    # Distributed encoding with DDP
    local_embeds = []
    for batch_inputs, dataset_info in loader:
        with torch.autocast(enabled=True, dtype=torch.bfloat16, device_type="cuda"):
            reps = model.encode_input(batch_inputs)
        local_embeds.append(reps)
    
    # Gather from all processes
    if dist.is_initialized():
        gathered_embeds = [torch.zeros_like(local_embeds_tensor) for _ in range(world_size)]
        dist.all_gather(gathered_embeds, local_embeds_tensor)
```

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:39-106]()

## Similarity Computation

Once embeddings are generated, compute similarity using matrix multiplication:

```python
# Generate embeddings
query_embeddings = model.process(queries)      # [N_queries, D]
corpus_embeddings = model.process(documents)   # [N_docs, D]

# Compute similarity matrix
similarity_scores = query_embeddings @ corpus_embeddings.T  # [N_queries, N_docs]

# Retrieve top-k for each query
k = 10
top_k_scores, top_k_indices = torch.topk(similarity_scores, k, dim=1)
```

**Sources:** [examples/embedding.ipynb:134-146](), [README.md:183-184]()

## Common Use Cases

### Text Classification

Encode label names as corpus and classify by finding highest similarity:

```python
# Encode labels
labels = ["World", "Sports", "Business", "Sci/Tech"]
label_inputs = [{"text": label} for label in labels]
label_embeddings = model.process(label_inputs)

# Encode query
query_input = [{
    "text": "Stock market reaches new high",
    "instruction": "Classify the news article."
}]
query_embedding = model.process(query_input)

# Find most similar label
scores = query_embedding @ label_embeddings.T
predicted_idx = torch.argmax(scores[0])
print(f"Predicted: {labels[predicted_idx]}")
```

**Sources:** [examples/embedding.ipynb:217-308]()

### Image Classification

Similar to text classification but with image inputs:

```python
# Encode label names
labels = ['airplane', 'automobile', 'bird', 'cat', ...]
label_embeddings = model.process([{"text": label} for label in labels])

# Encode query image
query_input = [{
    "image": "image.jpg",
    "instruction": "Classify the object in this image."
}]
query_embedding = model.process(query_input)

# Classify
scores = query_embedding @ label_embeddings.T
predicted_label = labels[torch.argmax(scores[0])]
```

**Sources:** [examples/embedding.ipynb:693-812]()

### Retrieval Tasks

For document retrieval, encode corpus once and reuse for multiple queries:

```python
# One-time corpus encoding
corpus_inputs = [{"text": doc} for doc in corpus_documents]
corpus_embeddings = encode_corpus(corpus_inputs, batch_size=8)

# Per-query retrieval
for query_text in queries:
    query_input = [{
        "text": query_text,
        "instruction": "Retrieve relevant passages."
    }]
    query_embedding = model.process(query_input)
    
    # Rank documents
    scores = query_embedding @ corpus_embeddings.T
    ranked_indices = torch.argsort(scores[0], descending=True)
    top_k_docs = [corpus_documents[i] for i in ranked_indices[:10]]
```

**Sources:** [examples/embedding.ipynb:490-657]()

### Multimodal RAG Pipeline

Generate embeddings for mixed-modality retrieval:

```python
# Index PDF pages as images
document_inputs = [{"image": page_image} for page_image in pdf_pages]
document_embeddings = model.process(document_inputs)

# Query with text
query_input = [{"text": "How much did world temperature change?"}]
query_embedding = model.process(query_input)

# Retrieve relevant pages
similarity = query_embedding @ document_embeddings.T
top_pages = torch.argsort(similarity[0], descending=True)[:3]
```

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:242-319]()

## Memory and Performance Considerations

### Mixed Precision

Using `torch.bfloat16` reduces memory usage and accelerates inference:

```python
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-8B",
    torch_dtype=torch.bfloat16
)
```

### Flash Attention 2

Enable flash attention for faster attention computation:

```python
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-8B",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

**Sources:** [README.md:167-169](), [README.md:286-287]()

### Batch Size Selection

Recommended batch sizes based on GPU memory:

| GPU Memory | 2B Model | 8B Model |
|------------|----------|----------|
| 16GB | 16-32 | 8-16 |
| 24GB | 32-64 | 16-32 |
| 40GB+ | 64-128 | 32-64 |

Adjust based on input complexity (text-only vs. images vs. videos).

**Sources:** [examples/embedding.ipynb:148-156](), [src/evaluation/mmeb_v2/eval_embedding.py:208-215]()

---

