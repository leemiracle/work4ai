<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · extra page Dual-Tower Architecture · fetched 2026-11-18 -->

# Dual-Tower Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the dual-tower architecture used in the Qwen3-VL-Embedding model for multimodal information retrieval. It covers the architectural design principles, encoding process, pooling strategy, and efficiency benefits that make this approach suitable for large-scale retrieval tasks.

For information about the single-tower architecture used in the Reranker model, see [Single-Tower Architecture](#3.2.1). For details about the model variants and their specifications, see [Model Variants and Specifications](#3.1.2).

---

## Architectural Overview

The dual-tower architecture separates the encoding of queries and documents into independent forward passes through the same model. This design contrasts with cross-encoder (single-tower) architectures where query and document are processed jointly.

```mermaid
graph TB
    subgraph "Dual-Tower Embedding Architecture"
        Q["Query Input<br/>(text/image/video)"]
        D1["Document 1<br/>(text/image/video)"]
        D2["Document 2<br/>(text/image/video)"]
        Dn["Document N<br/>(text/image/video)"]
        
        ENCODER["Qwen3VLEmbedder<br/>Shared Encoder<br/>(28 or 36 layers)"]
        
        Q --> ENCODER
        D1 --> ENCODER
        D2 --> ENCODER
        Dn --> ENCODER
        
        ENCODER --> QE["Query Embedding<br/>(2048d or 4096d)"]
        ENCODER --> D1E["Doc 1 Embedding<br/>(2048d or 4096d)"]
        ENCODER --> D2E["Doc 2 Embedding<br/>(2048d or 4096d)"]
        ENCODER --> DnE["Doc N Embedding<br/>(2048d or 4096d)"]
        
        QE --> SIM["Similarity Computation<br/>(cosine/dot product)"]
        D1E --> SIM
        D2E --> SIM
        DnE --> SIM
        
        SIM --> SCORES["Similarity Scores"]
    end
```

**Dual-Tower Encoding Process**

The key characteristic is that each input (query or document) is independently encoded without knowledge of other inputs. The model produces fixed-size embedding vectors that can be compared using efficient vector operations.

Sources: [README.md:79-82]()

---

## Model Implementation

The dual-tower architecture is implemented in the `Qwen3VLEmbedder` class, which provides the primary interface for generating embeddings.

```mermaid
graph LR
    subgraph "Code Structure"
        EMBED["Qwen3VLEmbedder<br/>(src/models/qwen3_vl_embedding.py)"]
        
        INIT["__init__()<br/>- model_name_or_path<br/>- max_length<br/>- min_pixels/max_pixels<br/>- torch_dtype<br/>- attn_implementation"]
        
        PROCESS["process(inputs)<br/>- Accepts list of dicts<br/>- Returns tensor embeddings"]
        
        BASE["Qwen3VLForConditionalGeneration<br/>(base model)"]
        
        EMBED --> INIT
        EMBED --> PROCESS
        EMBED --> BASE
    end
    
    subgraph "Processing Flow"
        INPUT["Multimodal Input<br/>{text, image, video}"]
        TOKENIZE["Tokenization &<br/>Vision Processing"]
        FORWARD["Forward Pass<br/>Through Encoder"]
        POOL["EOS Token Pooling"]
        OUTPUT["Embedding Vector"]
        
        INPUT --> TOKENIZE
        TOKENIZE --> FORWARD
        FORWARD --> POOL
        POOL --> OUTPUT
    end
    
    EMBED --> INPUT
```

**Key Components**

The `Qwen3VLEmbedder` class wraps the base `Qwen3VLForConditionalGeneration` model and implements the dual-tower encoding logic. Each call to `process()` independently encodes the provided inputs without cross-attention between them.

Sources: [README.md:159-185](), [README.md:275-288]()

---

## Independent Encoding Process

Each input is processed through the full transformer encoder independently. The model handles multimodal inputs by combining text tokens with vision tokens from images or video frames.

```mermaid
graph TB
    subgraph "Single Input Encoding"
        MM["Multimodal Object<br/>{text, image, video}"]
        
        TOK["Text Tokenization<br/>(input_ids, attention_mask)"]
        VIS["Vision Processing<br/>(pixel_values, vision_attention_mask)"]
        
        MM --> TOK
        MM --> VIS
        
        CONCAT["Token Concatenation<br/>(text + vision tokens)"]
        
        TOK --> CONCAT
        VIS --> CONCAT
        
        L1["Transformer Layer 1"]
        L2["Transformer Layer 2"]
        LDOTS["..."]
        LN["Transformer Layer N<br/>(28 layers for 2B)<br/>(36 layers for 8B)"]
        
        CONCAT --> L1
        L1 --> L2
        L2 --> LDOTS
        LDOTS --> LN
        
        HIDDEN["Last Layer<br/>Hidden States<br/>(sequence_length × hidden_dim)"]
        
        LN --> HIDDEN
        
        EOS["Extract EOS Token<br/>Hidden State"]
        
        HIDDEN --> EOS
        
        EMBED["Final Embedding<br/>(2048d or 4096d)"]
        
        EOS --> EMBED
    end
```

**Processing Steps**

1. **Input Preparation**: Text is tokenized, images/videos are converted to pixel tensors
2. **Token Combination**: Text tokens and vision tokens are concatenated into a single sequence
3. **Transformer Encoding**: The combined sequence passes through all transformer layers
4. **Pooling**: The hidden state corresponding to the EOS token is extracted as the final embedding

Sources: [README.md:79-82]()

---

## EOS Token Pooling Strategy

The embedding model uses EOS (end-of-sequence) token pooling to extract the final semantic representation. This differs from other pooling strategies like mean pooling or CLS token pooling.

```mermaid
graph LR
    subgraph "Hidden States Sequence"
        T1["Token 1<br/>Hidden State"]
        T2["Token 2<br/>Hidden State"]
        T3["..."]
        TN["Token N<br/>Hidden State"]
        EOS["EOS Token<br/>Hidden State"]
    end
    
    subgraph "Pooling Operation"
        EXTRACT["Extract<br/>EOS Position"]
        EMB["Embedding<br/>Vector"]
    end
    
    T1 -.-> EXTRACT
    T2 -.-> EXTRACT
    T3 -.-> EXTRACT
    TN -.-> EXTRACT
    EOS --> EXTRACT
    
    EXTRACT --> EMB
    
    style EOS fill:#f0f0f0
    style EXTRACT fill:#f0f0f0
```

**EOS Token Extraction**

The model extracts the hidden state vector corresponding to the EOS token from the last transformer layer. This token position aggregates information from the entire input sequence through the self-attention mechanism, making it a natural choice for representing the semantic content of the input.

The EOS token pooling strategy provides:
- **Sequence-aware representation**: The EOS token has attended to all previous tokens
- **Consistent dimensionality**: Always produces a fixed-size vector regardless of input length
- **Model compatibility**: Leverages the pre-training objective where EOS marks sequence boundaries

Sources: [README.md:81]()

---

## Efficiency Benefits

The dual-tower architecture provides significant efficiency advantages for large-scale retrieval systems compared to single-tower architectures.

| Aspect | Dual-Tower (Embedding) | Single-Tower (Reranker) |
|--------|------------------------|-------------------------|
| **Encoding Independence** | Query and documents encoded separately | Query-document pairs encoded jointly |
| **Document Pre-computation** | Documents can be encoded offline once | Documents must be re-encoded for each query |
| **Similarity Computation** | Fast vector operations (cosine, dot product) | Requires full model forward pass |
| **Scaling** | O(N) for N documents | O(N × Q) for N documents and Q queries |
| **Index Support** | Compatible with vector databases (FAISS, Milvus) | Not compatible with vector indices |
| **Typical Use Case** | Initial recall from millions of documents | Reranking top-K candidates (K ≈ 100) |

**Retrieval Pipeline Position**

```mermaid
graph LR
    Q["Query"]
    CORPUS["Document Corpus<br/>(Millions)"]
    
    Q --> EMBED_Q["Encode Query<br/>(Dual-Tower)"]
    CORPUS --> EMBED_D["Encode Documents<br/>(Pre-computed)<br/>(Dual-Tower)"]
    
    EMBED_Q --> SEARCH["Vector Search<br/>(Fast)"]
    EMBED_D --> SEARCH
    
    SEARCH --> TOPK["Top-K Candidates<br/>(e.g., K=100)"]
    
    TOPK --> RERANK["Rerank<br/>(Single-Tower)"]
    Q --> RERANK
    
    RERANK --> FINAL["Final Results"]
```

**Pre-computation Strategy**

Because documents are encoded independently, their embeddings can be computed once and stored in a vector database. New queries are encoded on-the-fly and matched against the pre-computed document embeddings using efficient approximate nearest neighbor search algorithms.

Sources: [README.md:79-82]()

---

## Dual-Tower vs Single-Tower Comparison

The architecture choice fundamentally determines the model's role in the retrieval pipeline.

```mermaid
graph TB
    subgraph "Dual-Tower: Qwen3VLEmbedder"
        DQ["Query"]
        DD["Document"]
        
        DE["Shared Encoder"]
        
        DQ --> DE
        DD --> DE
        
        DQE["Query<br/>Embedding"]
        DDE["Document<br/>Embedding"]
        
        DE --> DQE
        DE --> DDE
        
        DSIM["Compute<br/>Similarity"]
        
        DQE --> DSIM
        DDE --> DSIM
        
        DOUT["Similarity<br/>Score"]
        DSIM --> DOUT
    end
    
    subgraph "Single-Tower: Qwen3VLReranker"
        SQ["Query"]
        SD["Document"]
        
        SCAT["Concatenate<br/>Inputs"]
        
        SQ --> SCAT
        SD --> SCAT
        
        SE["Cross-Attention<br/>Encoder"]
        
        SCAT --> SE
        
        SPRED["Predict<br/>yes/no tokens"]
        
        SE --> SPRED
        
        SOUT["Relevance<br/>Score"]
        SPRED --> SOUT
    end
```

**Architectural Differences**

The dual-tower model processes inputs independently, enabling parallel encoding and pre-computation. The single-tower model processes query-document pairs jointly, allowing deep interaction through cross-attention but requiring separate forward passes for each candidate document.

| Feature | Dual-Tower Implementation | Single-Tower Implementation |
|---------|--------------------------|----------------------------|
| **Class Name** | `Qwen3VLEmbedder` | `Qwen3VLReranker` |
| **Source File** | `src/models/qwen3_vl_embedding.py` | `src/models/qwen3_vl_reranker.py` |
| **Input Format** | List of individual multimodal objects | Query-document pairs with special template |
| **Output** | Fixed-dimension embedding vectors | Relevance scores (0-1 range) |
| **Attention Pattern** | Self-attention within each input | Cross-attention between query and document |
| **Pooling Method** | EOS token hidden state | Token prediction (yes/no probabilities) |

Sources: [README.md:79-98]()

---

## Model Specifications

Both the 2B and 8B variants use the dual-tower architecture with different layer counts and embedding dimensions.

| Specification | Qwen3-VL-Embedding-2B | Qwen3-VL-Embedding-8B |
|--------------|----------------------|----------------------|
| **Parameters** | 2 billion | 8 billion |
| **Transformer Layers** | 28 | 36 |
| **Embedding Dimension** | 2048 | 4096 |
| **Max Sequence Length** | 32K tokens | 32K tokens |
| **Base Model** | Qwen3-VL-2B | Qwen3-VL-8B |
| **LoRA Rank** | 32 | 32 |
| **LoRA Alpha** | 32 | 32 |
| **LoRA Targets** | q_proj, v_proj, k_proj, up_proj, down_proj, gate_proj | q_proj, v_proj, k_proj, up_proj, down_proj, gate_proj |

**Training Approach**

Both models are fine-tuned from the Qwen3-VL base model using LoRA (Low-Rank Adaptation). The LoRA adapters are applied to the attention and feed-forward network projection layers, enabling efficient fine-tuning for the embedding task while preserving the base model's multimodal understanding capabilities.

Sources: [README.md:60-75]()

---

## Usage Pattern

The dual-tower architecture is accessed through the `Qwen3VLEmbedder` class, which handles batching and efficient encoding of multiple inputs.

**Basic Usage**

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

# Initialize the dual-tower embedder
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B"
)

# Each input is encoded independently
inputs = [
    {"text": "A woman playing with her dog on a beach at sunset."},
    {"text": "A joyful moment with a golden retriever on a beach."},
    {"image": "https://example.com/image.jpg"}
]

# Returns tensor of shape (3, 2048) for 2B model
embeddings = model.process(inputs)

# Compute similarities using vector operations
similarities = embeddings @ embeddings.T
```

**Independent Encoding**

Each dictionary in the input list is encoded independently. The query "A woman playing with her dog" and the document "A joyful moment with a golden retriever" are processed in separate forward passes without interaction, allowing their embeddings to be computed in parallel or at different times.

Sources: [README.md:160-185]()

---

## Integration with Retrieval Systems

The dual-tower architecture integrates naturally with standard vector search infrastructure.

```mermaid
graph TB
    subgraph "Offline: Document Encoding"
        DOCS["Document Corpus"]
        BATCH["Batch Documents"]
        ENCODE_D["Qwen3VLEmbedder.process()"]
        STORE["Vector Database<br/>(FAISS, Milvus, etc.)"]
        
        DOCS --> BATCH
        BATCH --> ENCODE_D
        ENCODE_D --> STORE
    end
    
    subgraph "Online: Query Processing"
        QUERY["User Query"]
        ENCODE_Q["Qwen3VLEmbedder.process()"]
        SEARCH["ANN Search"]
        RESULTS["Top-K Results"]
        
        QUERY --> ENCODE_Q
        ENCODE_Q --> SEARCH
        STORE --> SEARCH
        SEARCH --> RESULTS
    end
```

**Vector Database Compatibility**

The embeddings produced by the dual-tower model are standard dense vectors that work with any vector search system. Documents can be:
1. Encoded in batches offline
2. Stored in a vector index with metadata
3. Retrieved using approximate nearest neighbor (ANN) search when a query arrives

This workflow is not possible with single-tower architectures, which require query and document to be processed together.

Sources: [README.md:79-82]()

---

