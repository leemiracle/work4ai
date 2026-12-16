<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · extra page Reranking Documents · fetched 2026-11-18 -->

# Reranking Documents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This page documents how to use the `Qwen3VLReranker.process()` method through the Transformers interface to rerank retrieved documents with precise relevance scores. For embedding-based retrieval, see [Embedding Generation](#4.1.1). For high-throughput reranking using vLLM, see [vLLM Reranking](#4.2.2). For the complete two-stage retrieval pipeline combining both approaches, see [Two-Stage Retrieval Implementation](#6.3).

## Overview

The `Qwen3VLReranker` class provides pointwise reranking of query-document pairs using Qwen3-VL's single-tower architecture. Unlike embedding models that encode queries and documents independently, the reranker processes them jointly to compute precise relevance scores through cross-attention mechanisms.

**Key characteristics:**
- **Input:** Query + list of candidate documents (any modality)
- **Output:** Relevance score for each document (0-1 probability)
- **Architecture:** Single-tower with joint processing
- **Scoring:** Based on `yes`/`no` token probabilities

Sources: [README.md:84-88](), [README.md:193-223]()

## Basic Usage Pattern

```mermaid
graph TB
    subgraph "Input Preparation"
        QUERY["Query<br/>{text/image/video}"]
        DOCS["List of Documents<br/>[{doc1}, {doc2}, ...]"]
        INST["Optional Instruction"]
    end
    
    subgraph "Qwen3VLReranker.process()"
        INPUT_DICT["Input Dictionary<br/>query, documents,<br/>instruction, fps, max_frames"]
        TOKENIZE["Qwen2TokenizerFast<br/>Tokenization + Padding"]
        VISION_PROC["Vision Processing<br/>Qwen3VLProcessor"]
        MODEL["Qwen3VLForSequenceClassification<br/>Single-tower cross-attention"]
        LOGITS["Classification Logits"]
        SOFTMAX["Softmax on yes/no tokens"]
    end
    
    OUTPUT["Relevance Scores<br/>List[float]<br/>Range: 0.0-1.0"]
    
    QUERY --> INPUT_DICT
    DOCS --> INPUT_DICT
    INST --> INPUT_DICT
    INPUT_DICT --> TOKENIZE
    INPUT_DICT --> VISION_PROC
    TOKENIZE --> MODEL
    VISION_PROC --> MODEL
    MODEL --> LOGITS
    LOGITS --> SOFTMAX
    SOFTMAX --> OUTPUT
    
    style INPUT_DICT fill:#e1f5ff
    style MODEL fill:#ffe1f5
    style OUTPUT fill:#e1ffe1
```

**Sources:** [README.md:196-223](), [examples/Qwen3VL_Multimodal_RAG.ipynb:382-412]()

## Initialization

The reranker is initialized similarly to the embedding model but uses a different base model architecture:

```python
from src.models.qwen3_vl_reranker import Qwen3VLReranker

model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-2B",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"  # Optional, for acceleration
)
```

**Model variants:**
| Model | Layers | Context Length | Base Architecture |
|-------|--------|----------------|-------------------|
| Qwen3-VL-Reranker-2B | 28 | 32K | Qwen3VLForSequenceClassification |
| Qwen3-VL-Reranker-8B | 36 | 32K | Qwen3VLForSequenceClassification |

**Sources:** [README.md:199-206](), [README.md:67-68]()

## Input Format Specification

The `process()` method accepts a single dictionary with the following structure:

```mermaid
graph TB
    subgraph "Required Fields"
        QUERY["query:<br/>Multimodal Object<br/>{text/image/video}"]
        DOCS["documents:<br/>List[Multimodal Object]<br/>[{doc1}, {doc2}, ...]"]
    end
    
    subgraph "Optional Fields"
        INST["instruction: str<br/>Default: 'Represent the user's input'"]
        FPS["fps: float<br/>Video frame sampling rate<br/>Default: 1.0"]
        MAX["max_frames: int<br/>Maximum video frames<br/>Default: 64"]
    end
    
    INPUT["Input Dictionary<br/>for process()"]
    
    QUERY --> INPUT
    DOCS --> INPUT
    INST -.-> INPUT
    FPS -.-> INPUT
    MAX -.-> INPUT
```

### Multimodal Object Format

Each query and document is a dictionary supporting:

| Key | Type | Description |
|-----|------|-------------|
| `text` | `str` or `List[str]` | Text content |
| `image` | Path, URL, PIL.Image, or list | Image input(s) |
| `video` | Path, URL, frames, or list | Video input(s) |

### Complete Input Structure

```python
inputs = {
    "query": {
        "text": "A woman playing with her dog on a beach at sunset."
    },
    "documents": [
        {"text": "A woman shares a joyful moment with her golden retriever..."},
        {"image": "https://example.com/beach_dog.jpeg"},
        {"text": "...", "image": "..."}  # Mixed modality
    ],
    "instruction": "Retrieve images or text relevant to the user's query.",
    "fps": 1.0,
    "max_frames": 64
}
```

**Sources:** [README.md:208-219](), [README.md:232-270]()

## Relevance Scoring Mechanism

The reranker uses a classification approach to score relevance:

```mermaid
graph LR
    subgraph "Per Document Pair"
        PAIR["Query + Document<br/>Joint Encoding"]
        FORWARD["model.forward()"]
        LOGITS["Classification Logits<br/>[batch_size, 2]"]
        YES_NO["Index 0: 'no' token<br/>Index 1: 'yes' token"]
    end
    
    subgraph "Score Computation"
        SOFTMAX["torch.nn.functional.softmax<br/>dim=-1"]
        YES_PROB["Probability of 'yes'<br/>Range: 0.0-1.0"]
    end
    
    PAIR --> FORWARD
    FORWARD --> LOGITS
    LOGITS --> YES_NO
    YES_NO --> SOFTMAX
    SOFTMAX --> YES_PROB
    
    style LOGITS fill:#ffe1e1
    style YES_PROB fill:#e1ffe1
```

**Key points:**
- Each query-document pair is processed independently
- The model outputs logits for binary classification (`yes`/`no`)
- Final score = `softmax(logits)[..., 1]` (probability of "yes")
- Higher scores indicate greater relevance

**Sources:** [README.md:84-88]()

## Example: Basic Reranking

From the README example:

```python
from src.models.qwen3_vl_reranker import Qwen3VLReranker

model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-2B"
)

inputs = {
    "instruction": "Retrieve images or text relevant to the user's query.",
    "query": {"text": "A woman playing with her dog on a beach at sunset."},
    "documents": [
        {"text": "A woman shares a joyful moment with her golden retriever on a sun-drenched beach at sunset, as the dog offers its paw in a heartwarming display of companionship and trust."},
        {"image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg"},
        {"text": "A woman shares a joyful moment with her golden retriever on a sun-drenched beach at sunset, as the dog offers its paw in a heartwarming display of companionship and trust.", 
         "image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg"}
    ],
    "fps": 1.0, 
    "max_frames": 64
}

scores = model.process(inputs)
print(scores)
# Output: tensor([0.8234, 0.7891, 0.9123])  # Example scores
```

**Sources:** [README.md:196-223]()

## Example: Reranking in RAG Pipeline

This example from the multimodal RAG notebook demonstrates reranking top-k results from embedding-based retrieval:

```mermaid
graph TB
    subgraph "Stage 1: Initial Retrieval"
        EMB_SEARCH["Embedding Similarity Search<br/>Returns top-k candidates"]
        TOP_K["top_indices = [0, 4, 1]<br/>Initial ranking"]
    end
    
    subgraph "Stage 2: Reranking"
        BUILD_INPUT["Build Reranker Input<br/>query + top-k documents"]
        RERANK["reranker.process()"]
        SCORES["Reranker Scores<br/>[0.5188, 0.4743, 0.6626]"]
        REORDER["np.argmax(scores)<br/>Find best document"]
    end
    
    FINAL["best_page_idx = 2<br/>Final ranking"]
    
    EMB_SEARCH --> TOP_K
    TOP_K --> BUILD_INPUT
    BUILD_INPUT --> RERANK
    RERANK --> SCORES
    SCORES --> REORDER
    REORDER --> FINAL
    
    style EMB_SEARCH fill:#e1f5ff
    style RERANK fill:#ffe1f5
    style FINAL fill:#e1ffe1
```

**Code implementation:**

```python
# Step 1: Get top-k from embedding retrieval
top_indices, _ = retrieve_top_k(query_embeddings[0], document_embeddings, k=3)

# Step 2: Prepare reranker input
reranker_inputs = {
    "instruction": "Retrieve pages relevant to the user's query about climate change.",
    "query": {"text": "How much did the world temperature change so far?"},
    "documents": [{"image": f"temp_page_{idx}.png"} for idx in top_indices],
    "fps": 1.0
}

# Step 3: Rerank
reranker_scores = reranker.process(reranker_inputs)

# Step 4: Select best result
best_page_idx = top_indices[np.argmax(reranker_scores)]
```

**Output:**
```
Reranking results for: How much did the world temperature change so far?
  1. Page 1 (reranker score: 0.5188)
  2. Page 5 (reranker score: 0.4743)
  3. Page 2 (reranker score: 0.6626)

Best page after reranking: Page 2
```

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:382-458]()

## Performance Characteristics

Comparison with embedding-based retrieval:

| Aspect | Embedding Model | Reranker |
|--------|----------------|----------|
| **Speed** | Very fast (precomputed embeddings) | Slower (per-pair inference) |
| **Accuracy** | Good for initial retrieval | Higher precision |
| **Scalability** | Millions of documents | Hundreds of candidates |
| **Use Case** | First-stage recall | Second-stage ranking |

**Typical workflow:**
1. Use embedding model to retrieve top-100 candidates from large corpus
2. Use reranker to precisely rank top-100 down to top-10
3. Use results for downstream tasks (generation, display, etc.)

**Benchmark results on MMEB-v2 (Retrieval tasks):**

| Model | Size | Image Retrieval | Video Retrieval | VisDoc Retrieval |
|-------|------|-----------------|-----------------|------------------|
| Qwen3-VL-Embedding-2B | 2B | 74.8 | 53.6 | 79.2 |
| Qwen3-VL-Reranker-2B | 2B | 74.0 | 53.2 | 83.2 |
| Qwen3-VL-Reranker-8B | 8B | **78.2** | **61.0** | **85.8** |

**Sources:** [README.md:369-377]()

## Configuration Options

The reranker inherits configuration from the base Qwen3-VL model:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_length` | 8192 | Maximum sequence length |
| `min_pixels` | 4096 | Minimum pixels for images |
| `max_pixels` | 1843200 | Maximum pixels per image |
| `total_pixels` | 7864320 | Maximum total pixels for videos |
| `fps` | 1.0 | Video frame sampling rate |
| `max_frames` | 64 | Maximum frames per video |
| `torch_dtype` | - | Model precision (e.g., `torch.bfloat16`) |
| `attn_implementation` | - | Attention type (e.g., `flash_attention_2`) |

**Example with custom configuration:**

```python
model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-8B",
    max_length=8192,
    max_pixels=1843200,
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

For video inputs, adjust `fps` and `max_frames` per-request:

```python
inputs = {
    "query": {"text": "Find videos about cooking"},
    "documents": [
        {"video": "recipe1.mp4"},
        {"video": "recipe2.mp4"}
    ],
    "fps": 2.0,        # Sample 2 frames per second
    "max_frames": 32   # Limit to 32 frames total
}
```

**Sources:** [README.md:275-289]()

## Error Handling

Common issues and solutions:

| Issue | Cause | Solution |
|-------|-------|----------|
| Out of memory | Too many documents or large images | Reduce batch size, resize images |
| Slow inference | Large candidate set | Only rerank top-k from initial retrieval |
| Low scores | Query-document mismatch | Check modality alignment, adjust instruction |
| Tokenization warnings | Long text sequences | Use `max_length` parameter |

**Memory optimization example:**

```python
# Process documents in smaller batches
def rerank_in_batches(query, documents, batch_size=10):
    all_scores = []
    for i in range(0, len(documents), batch_size):
        batch_docs = documents[i:i+batch_size]
        batch_inputs = {
            "query": query,
            "documents": batch_docs
        }
        batch_scores = model.process(batch_inputs)
        all_scores.extend(batch_scores.tolist())
    return all_scores
```

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:383-412]()

---

