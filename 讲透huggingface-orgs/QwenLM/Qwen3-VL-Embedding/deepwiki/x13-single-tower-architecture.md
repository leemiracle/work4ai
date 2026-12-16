<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · extra page Single-Tower Architecture · fetched 2026-11-18 -->

# Single-Tower Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides technical details about the single-tower architecture used in the Qwen3-VL-Reranker models. It explains the joint processing design, cross-attention mechanism, and how this architecture enables deeper semantic interaction between query and document pairs for precise relevance scoring. For information about the dual-tower architecture used in the embedding models, see [Dual-Tower Architecture](#3.1.1). For details on how relevance scores are computed from token probabilities, see [Relevance Scoring Mechanism](#3.2.2).

---

## Architecture Overview

The Qwen3-VL-Reranker employs a **single-tower architecture** where the query and document are processed jointly within a single model pass. Unlike the dual-tower embedding model that encodes inputs independently, the single-tower design concatenates the query and document into a unified input sequence, enabling the transformer layers to perform cross-attention between the two inputs.

**Sources:** [README.md:77-81]()

### Single-Tower vs Dual-Tower Design

```mermaid
graph TB
    subgraph DualTower["Dual-Tower Architecture (Embedding Model)"]
        Q1["Query Input"]
        D1["Document Input"]
        E1["Encoder Tower 1"]
        E2["Encoder Tower 2"]
        V1["Query Vector<br/>(2048d or 4096d)"]
        V2["Document Vector<br/>(2048d or 4096d)"]
        CS["Cosine Similarity"]
        
        Q1 --> E1
        D1 --> E2
        E1 --> V1
        E2 --> V2
        V1 --> CS
        V2 --> CS
    end
    
    subgraph SingleTower["Single-Tower Architecture (Reranker Model)"]
        Q2["Query Input"]
        D2["Document Input"]
        Concat["Concatenated Sequence<br/>[Query] + [Document]"]
        ST["Single Transformer Tower<br/>with Cross-Attention"]
        Score["Relevance Score<br/>(yes/no token probability)"]
        
        Q2 --> Concat
        D2 --> Concat
        Concat --> ST
        ST --> Score
    end
    
    style DualTower fill:#f9f9f9
    style SingleTower fill:#f9f9f9
```

**Key architectural differences:**

| Aspect | Dual-Tower (Embedding) | Single-Tower (Reranker) |
|--------|------------------------|-------------------------|
| **Processing** | Independent encoding | Joint encoding |
| **Interaction** | Post-hoc similarity | Cross-attention during encoding |
| **Complexity** | O(1) per pair after encoding | O(n) evaluations for n candidates |
| **Caching** | Documents cached as vectors | No caching, real-time computation |
| **Output** | Dense vectors | Scalar relevance score |
| **Use Case** | Initial recall from large corpus | Precision reranking of top candidates |

**Sources:** [README.md:77-91]()

---

## Joint Processing Design

The single-tower architecture processes query-document pairs as a unified multimodal sequence. Both the query and document can contain arbitrary combinations of text, images, videos, or mixed-modal content.

### Input Concatenation

```mermaid
graph LR
    subgraph Inputs["Input Components"]
        Q["Query<br/>Multimodal Object"]
        D["Document<br/>Multimodal Object"]
        I["Instruction<br/>(Optional)"]
    end
    
    subgraph Concatenation["Sequence Construction"]
        InstToken["Instruction Tokens"]
        QTokens["Query Tokens<br/>(Text + Vision Tokens)"]
        DocTokens["Document Tokens<br/>(Text + Vision Tokens)"]
        Combined["Combined Token Sequence"]
    end
    
    subgraph Processing["Model Processing"]
        Layers["Transformer Layers<br/>(28 for 2B, 36 for 8B)"]
        ClassHead["Classification Head"]
        YesNo["'yes' and 'no'<br/>Token Logits"]
    end
    
    I --> InstToken
    Q --> QTokens
    D --> DocTokens
    
    InstToken --> Combined
    QTokens --> Combined
    DocTokens --> Combined
    
    Combined --> Layers
    Layers --> ClassHead
    ClassHead --> YesNo
    
    style Inputs fill:#f9f9f9
    style Concatenation fill:#f9f9f9
    style Processing fill:#f9f9f9
```

**Sources:** [README.md:241-252](), [README.md:77-80]()

### Code Implementation

The reranker models are accessed through two primary interfaces:

**Transformers Interface:**

```python
# Class: Qwen3VLReranker
# Location: src/models/qwen3_vl_reranker.py

# Initialization
model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-2B",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)

# Input format - joint processing structure
inputs = {
    "instruction": "Retrieve images or text relevant to the user's query.",
    "query": {"text": "...", "image": "...", "video": "..."},  # Multimodal object
    "documents": [
        {"text": "...", "image": "...", "video": "..."},  # Each doc is multimodal
        # ... more documents
    ],
    "fps": 1.0,
    "max_frames": 64
}

# Single method processes all pairs
scores = model.process(inputs)
```

**vLLM Interface:**

```python
# Architecture override for classification
model = LLM(
    model="Qwen/Qwen3-VL-Reranker-2B",
    runner="pooling",
    hf_overrides={
        "architectures": ["Qwen3VLForSequenceClassification"],
        "classifier_from_token": ["no", "yes"],
        "is_original_qwen3_reranker": True,
    },
)

# score() method handles joint processing
outputs = model.score(query, documents)
```

**Sources:** [README.md:230-256](), [README.md:260-299]()

---

## Cross-Attention Mechanism

The defining characteristic of the single-tower architecture is the **cross-attention mechanism** that allows deep interaction between query and document representations within the transformer layers.

### Attention Flow

```mermaid
graph TB
    subgraph Input["Input Token Sequence"]
        QT["Query Tokens<br/>T_q1, T_q2, ..., T_qn"]
        DT["Document Tokens<br/>T_d1, T_d2, ..., T_dm"]
    end
    
    subgraph Layer1["Transformer Layer L"]
        SA1["Self-Attention<br/>All tokens attend to all tokens"]
        FFN1["Feed-Forward Network"]
    end
    
    subgraph Attention["Cross-Modal Attention Patterns"]
        Q2Q["Query ↔ Query<br/>Intra-modal attention"]
        D2D["Document ↔ Document<br/>Intra-modal attention"]
        Q2D["Query ↔ Document<br/>CROSS-ATTENTION"]
        D2Q["Document ↔ Query<br/>CROSS-ATTENTION"]
    end
    
    subgraph Layer2["Transformer Layer L+1"]
        SA2["Self-Attention<br/>(Refined representations)"]
        FFN2["Feed-Forward Network"]
    end
    
    subgraph Output["Output Representations"]
        QRep["Query Representation<br/>(aware of document)"]
        DRep["Document Representation<br/>(aware of query)"]
    end
    
    QT --> SA1
    DT --> SA1
    SA1 --> FFN1
    
    FFN1 --> Q2Q
    FFN1 --> D2D
    FFN1 --> Q2D
    FFN1 --> D2Q
    
    Q2Q --> SA2
    D2D --> SA2
    Q2D --> SA2
    D2Q --> SA2
    
    SA2 --> FFN2
    FFN2 --> QRep
    FFN2 --> DRep
    
    style Q2D fill:#fff8e1
    style D2Q fill:#fff8e1
```

**Key aspects of cross-attention in the single-tower:**

1. **Bidirectional Information Flow**: Query tokens attend to document tokens and vice versa, allowing semantic information to flow in both directions.

2. **Context-Aware Representations**: Each query token's representation is influenced by relevant document tokens, and each document token is aware of the query context.

3. **Multi-Layer Refinement**: Cross-attention occurs at every transformer layer (28 layers for 2B, 36 layers for 8B), progressively refining the interaction.

4. **Semantic Alignment**: The mechanism enables fine-grained alignment between multimodal elements (e.g., query text attending to document images).

**Sources:** [README.md:77-80](), [README.md:63-68]()

### Deep Inter-Modal Interaction

The cross-attention mechanism enables **deeper inter-modal interaction** compared to post-hoc similarity computation:

| Interaction Type | Dual-Tower | Single-Tower |
|------------------|------------|--------------|
| **When** | After encoding (dot product) | During encoding (attention) |
| **Depth** | Shallow (linear operation) | Deep (multi-layer attention) |
| **Information** | Fixed vector representations | Dynamic, context-dependent |
| **Granularity** | Document-level similarity | Token-level alignment |
| **Computation** | O(d) for d-dimensional vectors | O(n×m×L) for n query tokens, m doc tokens, L layers |

**Example of token-level alignment:**
- Query: "A woman playing with her dog on a beach"
- Document: Image of beach scene
- Cross-attention allows specific query tokens ("beach", "dog") to attend to corresponding visual regions in the image encoding, rather than comparing holistic vector representations.

**Sources:** [README.md:84-91]()

---

## Model Architecture Components

### Layer Structure

```mermaid
graph TB
    subgraph ModelSpec["Qwen3-VL-Reranker Specifications"]
        direction LR
        V2B["2B Variant<br/>• 28 layers<br/>• 32K max length<br/>• Classification output"]
        V8B["8B Variant<br/>• 36 layers<br/>• 32K max length<br/>• Classification output"]
    end
    
    subgraph Architecture["Architectural Components"]
        Input["Multimodal Input Processor<br/>(Qwen3VLProcessor)"]
        Embed["Input Embedding Layer"]
        Trans["Transformer Stack<br/>(Self-Attention + FFN)"]
        Class["Classification Head<br/>(Qwen3VLForSequenceClassification)"]
    end
    
    subgraph TokenClass["Token Classification"]
        YesToken["'yes' token logit"]
        NoToken["'no' token logit"]
        Prob["Probability Computation<br/>P(yes | query, doc)"]
    end
    
    ModelSpec --> Input
    Input --> Embed
    Embed --> Trans
    Trans --> Class
    Class --> YesToken
    Class --> NoToken
    YesToken --> Prob
    NoToken --> Prob
    
    style ModelSpec fill:#f9f9f9
    style Architecture fill:#f9f9f9
    style TokenClass fill:#f9f9f9
```

**Sources:** [README.md:63-68](), [README.md:268-270]()

### Code Entity Relationships

```mermaid
graph TB
    subgraph TransformersAPI["Transformers API"]
        Reranker["Qwen3VLReranker<br/>(src/models/qwen3_vl_reranker.py)"]
        ProcessMethod["process(inputs)<br/>Returns: scores tensor"]
    end
    
    subgraph vLLMAPI["vLLM API"]
        LLMClass["LLM(model, runner='pooling')"]
        ScoreMethod["score(query, documents)<br/>Returns: relevance scores"]
        Override["hf_overrides config"]
    end
    
    subgraph BaseModel["Underlying Model"]
        SeqClass["Qwen3VLForSequenceClassification<br/>(HuggingFace architecture)"]
        Processor["Qwen3VLProcessor<br/>(multimodal input handling)"]
        TokenClassifier["Token Classifier<br/>classifier_from_token: ['no', 'yes']"]
    end
    
    subgraph InputFormat["Input Structure"]
        QueryDict["query: dict<br/>(text/image/video)"]
        DocsDict["documents: list[dict]<br/>(multimodal objects)"]
        InstStr["instruction: str"]
    end
    
    Reranker --> ProcessMethod
    ProcessMethod --> SeqClass
    
    LLMClass --> Override
    Override --> SeqClass
    LLMClass --> ScoreMethod
    ScoreMethod --> SeqClass
    
    SeqClass --> Processor
    SeqClass --> TokenClassifier
    
    QueryDict --> ProcessMethod
    DocsDict --> ProcessMethod
    InstStr --> ProcessMethod
    
    QueryDict --> ScoreMethod
    DocsDict --> ScoreMethod
    
    style TransformersAPI fill:#e8f5e9
    style vLLMAPI fill:#fff3e0
    style BaseModel fill:#f9f9f9
```

**Sources:** [README.md:230-299]()

---

## Computational Characteristics

### Performance Trade-offs

The single-tower architecture makes specific trade-offs compared to dual-tower:

| Characteristic | Impact | Rationale |
|----------------|--------|-----------|
| **No Document Caching** | Must re-encode each document for every query | Cross-attention requires joint processing |
| **Higher Per-Pair Cost** | O(n) model evaluations for n candidates | Each (query, doc) pair needs full forward pass |
| **Better Accuracy** | Superior relevance scoring | Deep cross-attention captures subtle semantic relationships |
| **Two-Stage Pipeline** | Used after embedding-based recall | Precision optimization on top-k candidates |

**Typical usage pattern:**
1. Use dual-tower embedding model to retrieve top-100 candidates from large corpus (efficient)
2. Use single-tower reranker to precisely score and rerank top-100 (accurate)

**Sources:** [README.md:38](), [README.md:84-91]()

### Scaling Characteristics

```mermaid
graph LR
    subgraph Scalability["Reranker Scaling"]
        N["Number of Candidates<br/>(k from initial recall)"]
        Compute["Computation Required"]
        Accuracy["Ranking Accuracy"]
    end
    
    N -->|"O(k) evaluations"| Compute
    N -->|"higher k → better"| Accuracy
    Compute -->|"limits practical k"| N
    
    subgraph Practical["Practical Ranges"]
        Small["k = 10-50<br/>Fast reranking"]
        Medium["k = 50-200<br/>Balanced"]
        Large["k = 200-1000<br/>High accuracy"]
    end
    
    style Scalability fill:#f9f9f9
    style Practical fill:#fff8e1
```

The single-tower architecture's linear scaling with candidate count (O(k)) makes it suitable for reranking stage where k << corpus size.

**Sources:** [README.md:38](), [README.md:428-436]()

---

## Multimodal Processing in Single-Tower

The single-tower architecture handles multimodal inputs by concatenating tokenized representations from all modalities into a unified sequence:

**Vision token integration:**
- Images and videos are converted to special vision tokens: `<|vision_start|><|image_pad|><|vision_end|>`
- These tokens are interspersed with text tokens in the concatenated sequence
- Cross-attention operates across all tokens regardless of modality

**Example concatenated sequence structure:**
```
[Instruction tokens] [Query text tokens] [Query vision tokens] [Document text tokens] [Document vision tokens] [EOS]
```

All tokens participate in self-attention/cross-attention at each layer, enabling:
- Text-to-image alignment (query text attending to document images)
- Image-to-text alignment (document images attending to query text)
- Cross-document multimodal reasoning

**Sources:** [README.md:77-80](), [README.md:304-314]()

---

## Performance Implications

The single-tower architecture's cross-attention mechanism delivers measurably superior reranking performance compared to cosine similarity on embeddings:

| Model | MMEB-v2 Retrieval (Avg) | Image Retrieval | Video Retrieval | VisDoc Retrieval |
|-------|-------------------------|-----------------|-----------------|------------------|
| Qwen3-VL-Embedding-2B (dual-tower) | 73.4 | 74.8 | 53.6 | 79.2 |
| Qwen3-VL-Reranker-2B (single-tower) | **75.1** | 73.8 | 52.1 | **83.4** |
| Qwen3-VL-Reranker-8B (single-tower) | **79.2** | **80.7** | **55.8** | **86.3** |

The reranker's single-tower architecture provides:
- **+1.7 to +5.8 point improvement** over embedding baseline across tasks
- **Largest gains** on visual document tasks (+4.2 to +7.1 points) where cross-attention can align text queries with document structure
- **Consistent improvements** as model scale increases (2B → 8B)

**Sources:** [README.md:428-436]()

---

