<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · page 6 Examples and Recipes · fetched 2026-11-18 -->

# Examples and Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This page provides practical examples and implementation recipes for common use cases of the Qwen3-VL-Embedding system. It demonstrates how to use the models through working code examples covering classification, retrieval, reranking, and complete RAG pipelines.

For architectural details about the models themselves, see [Model Architecture](#3). For evaluation framework usage, see [Running Evaluations](#5.4). For model configuration options, see [Advanced Configuration](#4.3).

## Overview of Available Examples

The repository provides two primary example notebooks that demonstrate different usage patterns:

| Example Type | File | Use Cases Covered |
|-------------|------|-------------------|
| Basic Tasks | [examples/embedding.ipynb]() | Text/image classification, QA, retrieval |
| RAG Pipeline | [examples/Qwen3VL_Multimodal_RAG.ipynb]() | PDF processing, embedding, retrieval, reranking, generation |

**Sources:** [examples/embedding.ipynb:1-100](), [examples/Qwen3VL_Multimodal_RAG.ipynb:1-100]()

## Basic Embedding Generation

### Initial Setup

All examples begin by loading the `Qwen3VLEmbedder` class, which provides the interface for generating embeddings from multimodal inputs:

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

embedder = Qwen3VLEmbedder(
    model_name_or_path="path/to/model",
    max_length=8192,
    max_frames=16,
    fps=1
)
```

The embedder supports text, image, and video inputs through a unified interface. The `process()` method accepts a list of input dictionaries and returns normalized embeddings as a PyTorch tensor.

**Sources:** [examples/embedding.ipynb:86-100](), [examples/Qwen3VL_Multimodal_RAG.ipynb:252-262]()

### Text Classification Pattern

```mermaid
graph TB
    subgraph "Input Preparation"
        DATASET["AG News Dataset<br/>load_dataset('ag_news')"]
        LABELS["Label Corpus<br/>['World', 'Sports', 'Business', 'Sci/Tech']"]
        QUERY["Query Text<br/>news article"]
    end
    
    subgraph "Embedding Generation"
        LABEL_EMB["Label Embeddings<br/>embedder.process([{'text': label}])"]
        QUERY_EMB["Query Embeddings<br/>embedder.process([{'text': text, 'instruction': ...}])"]
    end
    
    subgraph "Classification"
        SIMILARITY["Similarity Computation<br/>torch.mm(query_emb, label_emb.T)"]
        TOPK["retrieve_topk()<br/>np.argsort()"]
    end
    
    LABELS --> LABEL_EMB
    QUERY --> QUERY_EMB
    LABEL_EMB --> SIMILARITY
    QUERY_EMB --> SIMILARITY
    SIMILARITY --> TOPK
    
    DATASET --> QUERY
```

**Text Classification Implementation**

The classification pattern encodes label names as the corpus and queries as documents to classify. The highest similarity score determines the predicted class:

1. **Encode Label Corpus** - Each possible class label becomes a document embedding [examples/embedding.ipynb:218-221]()
2. **Encode Query with Instruction** - The text to classify is embedded with task-specific instructions [examples/embedding.ipynb:291-293]()
3. **Compute Similarity Matrix** - Matrix multiplication computes all query-label similarities [examples/embedding.ipynb:136-146]()
4. **Select Top Predictions** - Ranked indices identify the most likely classes [examples/embedding.ipynb:295-307]()

**Sources:** [examples/embedding.ipynb:172-308]()

### Image Classification Pattern

Image classification follows the same pattern as text classification but with image inputs:

```python
# Encode label corpus (text)
corpus_inputs = [{"text": label} for label in IMAGE_CLS_LABELS]
corpus_embeddings = embedder.process(corpus_inputs)

# Encode queries (images)
query_inputs = [{"image": pil_image, "instruction": "Classify the object..."} 
                for pil_image in images]
query_embeddings = embedder.process(query_inputs)

# Retrieve and rank
results = retrieve_topk(query_embeddings, corpus_embeddings, k=10)
```

The key difference is that queries contain `{"image": PIL.Image}` instead of `{"text": str}`. The embedding model handles cross-modal alignment internally, allowing text labels to match image queries.

**Sources:** [examples/embedding.ipynb:671-812]()

### Retrieval Helper Functions

```mermaid
graph LR
    subgraph "Helper Functions"
        RETRIEVE["retrieve_topk()<br/>compute similarity<br/>return ranked indices"]
        ENCODE["encode_corpus()<br/>batch processing<br/>concatenate embeddings"]
        SAVE["save results<br/>pickle.dump()"]
    end
    
    subgraph "Usage Pattern"
        CORPUS["Large Corpus<br/>1000s of documents"]
        BATCH["Batch Processing<br/>batch_size=8"]
        RESULTS["Ranked Results<br/>indices + scores"]
    end
    
    CORPUS --> ENCODE
    ENCODE --> BATCH
    BATCH --> RETRIEVE
    RETRIEVE --> RESULTS
    RESULTS --> SAVE
```

Three core helper functions support retrieval tasks:

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `retrieve_topk()` | Rank documents by similarity | `torch.mm()`, `np.argsort()` |
| `encode_corpus()` | Batch encode large corpora | Iterate batches, `torch.cat()` |
| `save_*()` | Persist embeddings/results | `pickle.dump()`, JSON serialization |

The `retrieve_topk()` function computes cosine similarity through matrix multiplication and returns ranked indices:

```python
def retrieve_topk(query_embeddings, corpus_embeddings, k=10):
    similarity_scores = torch.mm(query_embeddings, corpus_embeddings.T)
    results = []
    for i in range(len(query_embeddings)):
        scores = similarity_scores[i].cpu().float().numpy()
        ranked_indices = np.argsort(scores)[::-1][:k]
        ranked_scores = scores[ranked_indices]
        results.append({
            "ranked_indices": ranked_indices.tolist(),
            "ranked_scores": ranked_scores.tolist()
        })
    return results
```

**Sources:** [examples/embedding.ipynb:134-157]()

### Text QA and Retrieval Examples

The notebook demonstrates two retrieval patterns:

**Question Answering Retrieval** - Uses SQuAD dataset where queries are questions and the corpus contains contextual passages [examples/embedding.ipynb:314-463](). The instruction "Retrieve passages that answer this question" guides the embedding model.

**General Passage Retrieval** - Uses MS MARCO dataset with keyword queries retrieving relevant passages [examples/embedding.ipynb:466-656](). The instruction "Retrieve relevant passages" provides task context.

Both patterns follow the same workflow:
1. Build unique corpus from dataset
2. Encode corpus in batches with `encode_corpus()`
3. Encode queries with task-specific instructions
4. Compute similarity and rank results
5. Save embeddings for reranking (optional)

**Sources:** [examples/embedding.ipynb:314-656]()

## Multimodal RAG Pipeline

### Complete Pipeline Architecture

```mermaid
graph TB
    subgraph "Stage 1: Document Processing"
        PDF["PDF Document<br/>climate_change.pdf"]
        CONVERT["pdf_to_images()<br/>convert_from_path()"]
        IMAGES["Document Images<br/>List[PIL.Image]"]
    end
    
    subgraph "Stage 2: Embedding"
        EMB_MODEL["Qwen3VLEmbedder<br/>model_name_or_path"]
        DOC_INPUTS["document_inputs<br/>[{'image': path}]"]
        QRY_INPUTS["query_inputs<br/>[{'text': query}]"]
        DOC_EMB["document_embeddings<br/>torch.Tensor"]
        QRY_EMB["query_embeddings<br/>torch.Tensor"]
    end
    
    subgraph "Stage 3: Retrieval"
        RETRIEVE["retrieve_top_k()<br/>query_emb @ doc_emb.T<br/>np.argsort()"]
        TOP_K["top_k_indices<br/>top_k_scores"]
    end
    
    subgraph "Stage 4: Reranking"
        RERANKER["Qwen3VLReranker<br/>model_name_or_path"]
        RERANK_INPUT["reranker_inputs<br/>query + top-k docs"]
        RERANK_SCORES["reranker_scores<br/>refined relevance"]
        BEST_DOC["best_page_idx<br/>argmax(scores)"]
    end
    
    subgraph "Stage 5: Generation"
        VLM["Qwen3VLForConditionalGeneration<br/>2B-Instruct"]
        PROCESSOR["AutoProcessor<br/>apply_chat_template()"]
        MESSAGES["messages<br/>user prompt + image"]
        ANSWER["generated answer<br/>natural language"]
    end
    
    PDF --> CONVERT
    CONVERT --> IMAGES
    
    IMAGES --> DOC_INPUTS
    DOC_INPUTS --> EMB_MODEL
    EMB_MODEL --> DOC_EMB
    
    QRY_INPUTS --> EMB_MODEL
    EMB_MODEL --> QRY_EMB
    
    QRY_EMB --> RETRIEVE
    DOC_EMB --> RETRIEVE
    RETRIEVE --> TOP_K
    
    TOP_K --> RERANK_INPUT
    QRY_INPUTS --> RERANK_INPUT
    RERANK_INPUT --> RERANKER
    RERANKER --> RERANK_SCORES
    RERANK_SCORES --> BEST_DOC
    
    BEST_DOC --> MESSAGES
    QRY_INPUTS --> MESSAGES
    MESSAGES --> PROCESSOR
    PROCESSOR --> VLM
    VLM --> ANSWER
```

This diagram shows the complete five-stage pipeline implemented in [examples/Qwen3VL_Multimodal_RAG.ipynb](). Each stage uses specific classes and functions from the codebase.

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:20-582]()

### Stage 1: PDF Processing

The pipeline begins by converting PDF documents into images, with each page becoming a searchable document:

```python
from pdf2image import convert_from_path

def download_pdf(url, save_path="document.pdf"):
    response = requests.get(url)
    with open(save_path, 'wb') as f:
        f.write(response.content)
    return save_path

def pdf_to_images(pdf_path):
    images = convert_from_path(pdf_path)
    return images
```

The notebook demonstrates this with a climate change PDF, processing pages 5-10 for demonstration purposes [examples/Qwen3VL_Multimodal_RAG.ipynb:203-207]().

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:169-230]()

### Stage 2: Embedding Generation

Document images are saved to temporary files and embedded using `Qwen3VLEmbedder`:

```python
embedder = Qwen3VLEmbedder("Qwen/Qwen3-VL-Embedding-2B")

# Prepare document inputs
document_inputs = []
for idx, img in enumerate(document_images):
    img_path = f"temp_page_{idx}.png"
    img.save(img_path)
    document_inputs.append({"image": img_path})

# Generate embeddings
document_embeddings = embedder.process(document_inputs)
query_embeddings = embedder.process(queries)
```

The embedding model returns tensors of shape `[N, 2048]` or `[N, 4096]` depending on model variant. Queries are text-only but match against image embeddings through the model's cross-modal capabilities.

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:242-281]()

### Stage 3: Initial Retrieval

The retrieval function computes similarity between query and document embeddings:

```python
def retrieve_top_k(query_embedding, document_embeddings, k=3):
    if torch.is_tensor(query_embedding):
        query_embedding = query_embedding.cpu().float().numpy()
    if torch.is_tensor(document_embeddings):
        document_embeddings = document_embeddings.cpu().float().numpy()
    similarity_scores = query_embedding @ document_embeddings.T
    top_k_indices = np.argsort(similarity_scores)[-k:][::-1]
    top_k_scores = similarity_scores[top_k_indices]
    return top_k_indices, top_k_scores
```

This returns the top-k most similar documents for each query. The notebook retrieves top-3 pages per query [examples/Qwen3VL_Multimodal_RAG.ipynb:310-318]().

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:292-349]()

### Stage 4: Reranking

The reranker provides more accurate relevance scoring by processing query-document pairs jointly:

```python
from scripts.qwen3_vl_reranker import Qwen3VLReranker

reranker = Qwen3VLReranker("Qwen/Qwen3-VL-Reranker-2B")

reranker_inputs = {
    "instruction": "Retrieve pages relevant to the user's query...",
    "query": query_for_reranking,
    "documents": [{"image": f"temp_page_{idx}.png"} for idx in top_indices],
    "fps": 1.0
}

reranker_scores = reranker.process(reranker_inputs)
best_page_idx = top_indices[np.argmax(reranker_scores)]
```

The reranker takes an instruction, query, and list of candidate documents. It returns relevance scores for each document. The notebook shows reranking improving the top result from Page 1 (similarity: 0.4605) to Page 2 (reranker: 0.6626) [examples/Qwen3VL_Multimodal_RAG.ipynb:408-412]().

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:381-458]()

### Stage 5: Answer Generation

The final stage uses `Qwen3VLForConditionalGeneration` to generate natural language answers:

```python
from transformers import Qwen3VLForConditionalGeneration, AutoProcessor

vlm_model = Qwen3VLForConditionalGeneration.from_pretrained(
    "Qwen/Qwen3-VL-2B-Instruct",
    dtype="auto",
    device_map="auto"
)
processor = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-2B-Instruct")

messages = [{
    "role": "user",
    "content": [
        {"type": "image", "image": f"temp_page_{best_page_idx}.png"},
        {"type": "text", "text": f"Based on this page...: {query['text']}"}
    ]
}]

inputs = processor.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
    return_dict=True,
    return_tensors="pt"
).to(vlm_model.device)

generated_ids = vlm_model.generate(**inputs, max_new_tokens=256)
output_text = processor.batch_decode(generated_ids_trimmed, ...)
```

The model receives both the retrieved document image and the query text, generating a contextualized answer. The notebook demonstrates answering "How much did the world temperature change?" with "approximately 1.1°C since the late 19th century" [examples/Qwen3VL_Multimodal_RAG.ipynb:560-566]().

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:489-570]()

### Memory Management

Between stages, models can be deleted to conserve GPU memory:

```python
del embedder  # After embedding stage
del reranker  # After reranking stage
```

This is particularly important when running the full pipeline on consumer GPUs [examples/Qwen3VL_Multimodal_RAG.ipynb:363-477]().

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:32-32]()

## Two-Stage Retrieval Implementation

### Architecture Overview

```mermaid
graph TB
    subgraph "Input Processing"
        QUERY["User Query<br/>{'text': query_str}"]
        CORPUS["Document Corpus<br/>millions of items"]
    end
    
    subgraph "Stage 1: Efficient Retrieval"
        EMB_MODEL["Qwen3VLEmbedder<br/>Dual-Tower Architecture"]
        QRY_ENC["Query Encoding<br/>embedder.process([query])"]
        CORP_ENC["Corpus Encoding<br/>encode_corpus(corpus, batch_size=8)"]
        SIM_MATRIX["Similarity Matrix<br/>torch.mm(qry_emb, corp_emb.T)"]
        TOPK["Top-K Selection<br/>np.argsort()[::-1][:k]"]
        CANDIDATES["Candidate Set<br/>k=100 typical"]
    end
    
    subgraph "Stage 2: Precise Reranking"
        RERANK_MODEL["Qwen3VLReranker<br/>Single-Tower Architecture"]
        PAIRS["Query-Doc Pairs<br/>query + each candidate"]
        CROSS_ATT["Cross-Attention Scoring<br/>reranker.process()"]
        REL_SCORES["Relevance Scores<br/>yes/no probabilities"]
        FINAL["Final Ranking<br/>np.argsort(scores)"]
    end
    
    QUERY --> QRY_ENC
    CORPUS --> CORP_ENC
    QRY_ENC --> SIM_MATRIX
    CORP_ENC --> SIM_MATRIX
    SIM_MATRIX --> TOPK
    TOPK --> CANDIDATES
    
    CANDIDATES --> PAIRS
    QUERY --> PAIRS
    PAIRS --> CROSS_ATT
    CROSS_ATT --> REL_SCORES
    REL_SCORES --> FINAL
    
    EMB_MODEL -.-> QRY_ENC
    EMB_MODEL -.-> CORP_ENC
    RERANK_MODEL -.-> CROSS_ATT
```

This architecture combines efficient first-stage retrieval with accurate second-stage reranking.

**Sources:** [examples/embedding.ipynb:134-157](), [examples/Qwen3VL_Multimodal_RAG.ipynb:381-412]()

### Stage 1: Embedding-Based Retrieval

The first stage uses the dual-tower embedding model for efficient retrieval from large corpora:

**Corpus Encoding (Offline)**
```python
def encode_corpus(inputs, batch_size=8):
    embeddings_list = []
    for i in range(0, len(inputs), batch_size):
        batch = inputs[i:i+batch_size]
        batch_emb = embedder.process(batch)
        embeddings_list.append(batch_emb)
    return torch.cat(embeddings_list, dim=0)

# Encode entire corpus once
corpus_inputs = [{"text": doc} for doc in corpus]
corpus_embeddings = encode_corpus(corpus_inputs, batch_size=8)

# Save for reuse
with open("corpus_embeddings.pkl", "wb") as f:
    pickle.dump(corpus_embeddings, f)
```

**Query Processing (Online)**
```python
# Encode query
query_embeddings = embedder.process([{"text": query, "instruction": "..."}])

# Compute similarities
similarity_scores = torch.mm(query_embeddings, corpus_embeddings.T)

# Select top-k
k = 100
ranked_indices = torch.argsort(similarity_scores[0], descending=True)[:k]
candidates = [corpus[idx] for idx in ranked_indices]
```

The dual-tower architecture enables independent encoding, allowing corpus embeddings to be pre-computed and reused [examples/embedding.ipynb:148-155]().

**Sources:** [examples/embedding.ipynb:148-656]()

### Stage 2: Reranker Refinement

The second stage applies the single-tower reranker to the candidate set:

```python
from scripts.qwen3_vl_reranker import Qwen3VLReranker

reranker = Qwen3VLReranker("Qwen/Qwen3-VL-Reranker-2B")

# Prepare reranker inputs
reranker_inputs = {
    "instruction": "Retrieve passages that answer this question.",
    "query": {"text": query_text},
    "documents": [{"text": doc} for doc in candidates]
}

# Get refined scores
reranker_scores = reranker.process(reranker_inputs)

# Final ranking
final_indices = np.argsort(reranker_scores)[::-1]
final_results = [candidates[i] for i in final_indices]
```

The reranker processes all query-document pairs jointly, using cross-attention to compute precise relevance scores. This trades computational cost for accuracy.

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:383-412]()

### Performance Characteristics

| Stage | Model Type | Encoding Cost | Accuracy | Typical Use |
|-------|-----------|---------------|----------|-------------|
| Stage 1 | Dual-Tower Embedder | O(N) offline, O(1) online | Good | Filter millions to hundreds |
| Stage 2 | Single-Tower Reranker | O(k) per query | Excellent | Refine top-k to final results |

The two-stage approach balances efficiency and accuracy:
- **Stage 1** filters from millions to ~100 candidates in milliseconds using precomputed embeddings
- **Stage 2** reranks top candidates with cross-attention for high precision

This pattern is demonstrated in the MS MARCO example [examples/embedding.ipynb:608-656]() where embeddings are saved for subsequent reranking.

**Sources:** [examples/embedding.ipynb:608-656](), [examples/Qwen3VL_Multimodal_RAG.ipynb:20-32]()

### Evaluation Integration

The production evaluation framework implements this pattern at scale using distributed processing:

```mermaid
graph TB
    subgraph "Distributed Encoding"
        WORLD["World Size<br/>dist.get_world_size()"]
        SPLIT["Dataset Splitting<br/>split_dataset_by_node()"]
        LOCAL["Local Encoding<br/>encode_embeddings()"]
        GATHER["DDP Gathering<br/>dist.all_gather()"]
    end
    
    subgraph "Scoring"
        LOAD_QRY["Load Query Embeddings<br/>pickle.load()"]
        LOAD_CAND["Load Candidate Dict<br/>pickle.load()"]
        COMPUTE["Compute Similarity<br/>model.compute_similarity()"]
        METRICS["RankingMetrics<br/>hit, ndcg, precision, recall"]
    end
    
    WORLD --> SPLIT
    SPLIT --> LOCAL
    LOCAL --> GATHER
    
    GATHER --> LOAD_QRY
    GATHER --> LOAD_CAND
    LOAD_QRY --> COMPUTE
    LOAD_CAND --> COMPUTE
    COMPUTE --> METRICS
```

The `encode_embeddings()` function in the evaluation framework demonstrates production-grade implementation:
- DDP-based distributed encoding [src/evaluation/mmeb_v2/eval_embedding.py:39-105]()
- Automatic gathering and padding [src/evaluation/mmeb_v2/eval_embedding.py:86-101]()
- Progress tracking with tqdm [src/evaluation/mmeb_v2/eval_embedding.py:60-68]()
- Memory-efficient batch processing [src/evaluation/mmeb_v2/eval_embedding.py:68-80]()

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:39-384]()

### Multimodal Considerations

The two-stage pattern extends naturally to multimodal scenarios:

**Cross-Modal Retrieval**
- Stage 1: Text query → Image corpus (or vice versa)
- Stage 2: Rerank with full multimodal context

**Video Retrieval**
- Stage 1: Text query → Video frame embeddings  
- Stage 2: Rerank using temporal context

The notebook examples demonstrate text-to-image retrieval [examples/embedding.ipynb:671-812]() and image-based document retrieval [examples/Qwen3VL_Multimodal_RAG.ipynb:242-349]().

**Sources:** [examples/embedding.ipynb:671-812](), [examples/Qwen3VL_Multimodal_RAG.ipynb:242-349]()

---

