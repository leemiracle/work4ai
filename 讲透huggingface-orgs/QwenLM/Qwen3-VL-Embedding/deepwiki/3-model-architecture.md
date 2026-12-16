<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · page 3 Model Architecture · fetched 2026-11-18 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides comprehensive technical details about the model architectures in the Qwen3-VL-Embedding repository. It covers the design principles, architectural components, and implementation details of both the embedding and reranking models. For practical usage instructions and API details, see [Usage Guide](#4). For initial setup and quick examples, see [Getting Started](#2).

---

## Foundation and Training Paradigm

Both the Qwen3-VL-Embedding and Qwen3-VL-Reranker models are built upon the [Qwen3-VL](https://huggingface.co/collections/Qwen/qwen3-vl) foundation model, which provides powerful multimodal semantic understanding capabilities. These models are trained through a multi-stage training paradigm that leverages the pre-trained vision-language understanding of Qwen3-VL to specialize in retrieval and ranking tasks.

The foundation model provides:
- **Unified multimodal processing**: Text, images, and videos processed through a single transformer architecture
- **Strong semantic understanding**: Pre-trained on large-scale vision-language data
- **Extensible architecture**: Allows specialization for embedding generation and relevance scoring

**Architecture Hierarchy:**

```mermaid
graph TB
    Foundation["Qwen3-VL Foundation Model<br/>Vision-Language Transformer"]
    
    subgraph Specializations["Specialized Retrieval Models"]
        Embedding["Qwen3VLEmbedder<br/>src.models.qwen3_vl_embedding<br/>Dual-Tower Architecture"]
        Reranker["Qwen3VLReranker<br/>src.models.qwen3_vl_reranker<br/>Single-Tower Architecture"]
    end
    
    subgraph Variants["Model Variants"]
        Emb2B["Qwen3-VL-Embedding-2B<br/>28 layers, 2048-dim vectors"]
        Emb8B["Qwen3-VL-Embedding-8B<br/>36 layers, 4096-dim vectors"]
        Rank2B["Qwen3-VL-Reranker-2B<br/>28 layers, scalar scores"]
        Rank8B["Qwen3-VL-Reranker-8B<br/>36 layers, scalar scores"]
    end
    
    Foundation --> Embedding
    Foundation --> Reranker
    
    Embedding --> Emb2B
    Embedding --> Emb8B
    Reranker --> Rank2B
    Reranker --> Rank8B
```

**Sources:** [README.md:36-38](), [README.md:92]()

---

## Model Specifications

The following table summarizes the technical specifications of all model variants:

| Model | Size | Layers | Sequence Length | Embedding Dimension | Quantization Support | MRL Support | Instruction Aware |
|---|---|---|---|---|---|---|---|
| **Qwen3-VL-Embedding-2B** | 2B | 28 | 32K | 2048 | ✅ | ✅ | ✅ |
| **Qwen3-VL-Embedding-8B** | 8B | 36 | 32K | 4096 | ✅ | ✅ | ✅ |
| **Qwen3-VL-Reranker-2B** | 2B | 28 | 32K | - | - | - | ✅ |
| **Qwen3-VL-Reranker-8B** | 8B | 36 | 32K | - | - | - | ✅ |

**Key Observations:**
- **Layer scaling**: The 8B variants have 8 additional transformer layers (36 vs 28), providing deeper semantic processing
- **Embedding dimensions**: Scale proportionally with model size (2048 for 2B, 4096 for 8B)
- **Context length**: All models support up to 32K tokens, enabling long multimodal documents
- **Instruction awareness**: All models can accept task-specific instructions to guide representation

**Sources:** [README.md:63-68]()

---

## Qwen3-VL-Embedding: Dual-Tower Architecture

### Architecture Design

The embedding model implements a **dual-tower architecture** optimized for efficient large-scale retrieval. This design enables independent encoding of queries and documents, which is essential for scalable search systems.

**Core Design Principle:**

```mermaid
graph LR
    subgraph DualTower["Dual-Tower Architecture"]
        Input1["Query Input<br/>(text/image/video/mixed)"]
        Input2["Document Input<br/>(text/image/video/mixed)"]
        
        Tower1["Qwen3-VL Transformer<br/>Independent Encoding<br/>28 or 36 layers"]
        Tower2["Qwen3-VL Transformer<br/>Independent Encoding<br/>28 or 36 layers"]
        
        EOS1["[EOS] Token<br/>Last Layer Hidden State"]
        EOS2["[EOS] Token<br/>Last Layer Hidden State"]
        
        Vec1["Query Vector<br/>2048-d or 4096-d"]
        Vec2["Document Vector<br/>2048-d or 4096-d"]
        
        Similarity["Cosine Similarity<br/>dot product / norms"]
    end
    
    Input1 --> Tower1
    Input2 --> Tower2
    
    Tower1 --> EOS1
    Tower2 --> EOS2
    
    EOS1 --> Vec1
    EOS2 --> Vec2
    
    Vec1 --> Similarity
    Vec2 --> Similarity
```

**Key Architectural Properties:**

1. **Independent Encoding**: Each input is processed separately through the transformer, with no cross-attention between inputs. This allows:
   - **Offline document processing**: Documents can be encoded once and cached
   - **Sub-linear search complexity**: Using approximate nearest neighbor algorithms
   - **Batch processing efficiency**: Documents encoded in parallel

2. **EOS Token Extraction**: The final semantic representation is extracted from the hidden state of the `[EOS]` token at the last transformer layer. This token acts as a pooling mechanism, aggregating information from all preceding tokens (both text and vision tokens).

3. **Shared Weight Architecture**: Both "towers" use the same transformer weights—the term "dual-tower" refers to the processing flow, not weight duplication. This ensures consistent semantic space across queries and documents.

**Implementation Reference:**

The `Qwen3VLEmbedder` class in [src/models/qwen3_vl_embedding.py]() implements this architecture. Key initialization parameters include:

```python
Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    max_length=8192,           # Default context length
    min_pixels=4096,           # Minimum pixels for input images
    max_pixels=1843200,        # Maximum pixels (1280×1440 resolution)
    total_pixels=7864320,      # Maximum total video pixels
    fps=1.0,                   # Video sampling frame rate
    num_frames=64,             # Default frames for video sequences
    max_frames=64,             # Maximum frames for video input
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

The `.process()` method accepts a list of multimodal objects and returns normalized embedding vectors [README.md:176-177]().

**Sources:** [README.md:72-75](), [README.md:155-177](), [README.md:342-355]()

---

### Unified Representation Space

The embedding model maps all input modalities into a **unified semantic vector space** where:
- **Same-modality similarity**: Text-to-text, image-to-image comparisons work naturally
- **Cross-modal similarity**: Text-to-image, video-to-text comparisons are semantically meaningful
- **Mixed-modal inputs**: Inputs combining multiple modalities (e.g., text + image) are supported

This unified space is achieved through the multimodal pre-training of Qwen3-VL, which learns joint representations across modalities.

**Representation Space Properties:**

```mermaid
graph TD
    subgraph UnifiedSpace["Unified Semantic Vector Space<br/>(2048-d or 4096-d)"]
        TextVec["Text Embeddings"]
        ImageVec["Image Embeddings"]
        VideoVec["Video Embeddings"]
        MixedVec["Mixed-Modal Embeddings"]
    end
    
    TextVec -.->|"cosine similarity"| ImageVec
    TextVec -.->|"cosine similarity"| VideoVec
    ImageVec -.->|"cosine similarity"| VideoVec
    MixedVec -.->|"cosine similarity"| TextVec
    MixedVec -.->|"cosine similarity"| ImageVec
    MixedVec -.->|"cosine similarity"| VideoVec
```

**Sources:** [README.md:46-47](), [README.md:164-177]()

---

### Model Variants Comparison

| Specification | 2B Variant | 8B Variant |
|---------------|------------|------------|
| **Model Path** | `Qwen/Qwen3-VL-Embedding-2B` | `Qwen/Qwen3-VL-Embedding-8B` |
| **Transformer Layers** | 28 | 36 |
| **Embedding Dimension** | 2048 | 4096 |
| **Parameters** | ~2 billion | ~8 billion |
| **MMEB-V2 Score** | 73.2 | 77.8 |
| **MMTEB Score** | 63.87 | 67.88 |
| **Use Case** | Fast inference, resource-constrained environments | Maximum accuracy, production systems |

The 8B variant consistently outperforms the 2B variant across all benchmarks (+4.6 points on MMEB-V2, +4.01 points on MMTEB), demonstrating effective scaling of multimodal understanding with model size.

**Sources:** [README.md:63-68](), [README.md:402-424]()

---

## Qwen3-VL-Reranker: Single-Tower Architecture

### Architecture Design

The reranker model implements a **single-tower architecture** optimized for precise relevance scoring. Unlike the embedding model's independent encoding, the reranker jointly processes query-document pairs, enabling deep cross-attention interactions.

**Core Design Principle:**

```mermaid
graph TB
    subgraph SingleTower["Single-Tower Architecture"]
        Query["Query<br/>(text/image/video/mixed)"]
        Doc["Document<br/>(text/image/video/mixed)"]
        
        Concat["Concatenated Token Sequence<br/>[query_tokens] [doc_tokens] [EOS]"]
        
        Transformer["Qwen3-VL Transformer<br/>Joint Processing<br/>Cross-Attention Between Query and Doc<br/>28 or 36 layers"]
        
        FinalState["Final Hidden States<br/>All Token Positions"]
        
        Classifier["Classification Head<br/>Predicts Token Probabilities"]
        
        YesNo["P(yes) and P(no)<br/>Special Token Logits"]
        
        Score["Relevance Score<br/>Normalized Probability"]
    end
    
    Query --> Concat
    Doc --> Concat
    
    Concat --> Transformer
    Transformer --> FinalState
    FinalState --> Classifier
    Classifier --> YesNo
    YesNo --> Score
```

**Key Architectural Properties:**

1. **Joint Processing**: The query and document are concatenated into a single token sequence and processed together. This enables:
   - **Cross-attention**: Query tokens attend to document tokens and vice versa
   - **Deep interaction**: Information flows bidirectionally across all transformer layers
   - **Semantic alignment**: Fine-grained matching between query and document elements

2. **Pointwise Scoring**: Each query-document pair receives an independent relevance score. This contrasts with listwise or pairwise ranking approaches.

3. **Yes/No Token Classification**: The model predicts the probability of generating `yes` and `no` tokens, which represent relevance and irrelevance. The score is derived from these probabilities.

**Implementation Reference:**

The `Qwen3VLReranker` class in [src/models/qwen3_vl_reranker.py]() implements this architecture. The `.process()` method accepts a dictionary with query and documents:

```python
inputs = {
    "instruction": "Retrieve images or text relevant to the user's query.",
    "query": {"text": "A woman playing with her dog on a beach at sunset."},
    "documents": [
        {"text": "A woman shares a joyful moment with her golden retriever..."},
        {"image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/..."},
        {"text": "...", "image": "..."}  # Mixed-modal document
    ],
    "fps": 1.0, 
    "max_frames": 64
}
scores = model.process(inputs)
```

**Sources:** [README.md:77-80](), [README.md:232-256]()

---

### Relevance Scoring Mechanism

The reranker's scoring mechanism differs fundamentally from the embedding model's cosine similarity:

**Scoring Process:**

```mermaid
graph LR
    Input["Query-Document Pair<br/>Concatenated Sequence"]
    
    Transformer["Joint Transformer Processing<br/>Full Cross-Attention"]
    
    Logits["Output Logits<br/>for All Vocabulary Tokens"]
    
    YesToken["P(yes token)<br/>Relevance Probability"]
    NoToken["P(no token)<br/>Irrelevance Probability"]
    
    Normalize["Normalization<br/>P(yes) / (P(yes) + P(no))"]
    
    Score["Final Relevance Score<br/>[0, 1] range"]
    
    Input --> Transformer
    Transformer --> Logits
    Logits --> YesToken
    Logits --> NoToken
    YesToken --> Normalize
    NoToken --> Normalize
    Normalize --> Score
```

**Scoring Formula:**

The relevance score is computed as:
```
score = P(yes) / (P(yes) + P(no))
```

Where `P(yes)` and `P(no)` are the softmax probabilities of the `yes` and `no` tokens in the model's vocabulary.

**vLLM Configuration:**

When using vLLM for reranking, the `hf_overrides` parameter specifies the classification tokens [README.md:267-271]():

```python
hf_overrides={
    "architectures": ["Qwen3VLForSequenceClassification"],
    "classifier_from_token": ["no", "yes"],
    "is_original_qwen3_reranker": True,
}
```

**Comparison: Reranker vs Embedding Scoring:**

| Aspect | Embedding Model (Cosine Similarity) | Reranker Model (Yes/No Probability) |
|--------|-------------------------------------|-------------------------------------|
| **Computation** | Independent encoding + dot product | Joint processing + classification |
| **Complexity** | O(1) per pair (vectors pre-computed) | O(n) for n documents (full forward pass) |
| **Interaction Depth** | No cross-attention | Full cross-attention across layers |
| **Score Range** | [-1, 1] (cosine similarity) | [0, 1] (probability) |
| **Use Case** | Initial recall from large corpus | Precision reranking of top-K candidates |

**Sources:** [README.md:77-80](), [README.md:267-271]()

---

### Model Variants Performance

| Specification | 2B Variant | 8B Variant |
|---------------|------------|------------|
| **Model Path** | `Qwen/Qwen3-VL-Reranker-2B` | `Qwen/Qwen3-VL-Reranker-8B` |
| **Transformer Layers** | 28 | 36 |
| **Parameters** | ~2 billion | ~8 billion |
| **MMEB-V2 (Retrieval Avg)** | 75.1 | 79.2 |
| **MMEB-V2 (Image Retrieval)** | 73.8 | 80.7 |
| **MMEB-V2 (VisDoc Retrieval)** | 83.4 | 86.3 |
| **JinaVDR** | 80.9 | 83.6 |
| **ViDoRe v3** | 60.8 | 66.7 |

**Key Observation:** Both reranker variants outperform their corresponding embedding models on retrieval tasks (e.g., 8B reranker: 79.2 vs 8B embedding: 77.8 on MMEB-V2 retrieval), validating the two-stage architecture design where the reranker provides precision refinement.

**Sources:** [README.md:63-68](), [README.md:430-435]()

---

## Multimodal Input Processing

### Token Sequence Construction

Both models process multimodal inputs by converting them into unified token sequences. This section details how text, images, videos, and mixed-modal inputs are transformed into tokens that the transformer can process.

**Processing Pipeline:**

```mermaid
graph TB
    subgraph Inputs["Multimodal Input Types"]
        TextIn["Text Input<br/>String"]
        ImageIn["Image Input<br/>Path/URL/PIL.Image"]
        VideoIn["Video Input<br/>Path/URL/Frame Sequence"]
        MixedIn["Mixed Input<br/>Text + Image + Video"]
    end
    
    subgraph Processor["Qwen3VLProcessor"]
        Tokenizer["Text Tokenizer<br/>Converts text to token IDs"]
        ImageProc["Image Processor<br/>min_pixels: 4096<br/>max_pixels: 1843200"]
        VideoProc["Video Processor<br/>fps: 1.0<br/>max_frames: 64<br/>total_pixels: 7864320"]
    end
    
    subgraph Tokens["Token Sequence"]
        TextTokens["Text Token IDs"]
        VisionStart["&lt;|vision_start|&gt;<br/>Special Token"]
        ImagePad["&lt;|image_pad|&gt; × N<br/>Vision Token Placeholders"]
        VisionEnd["&lt;|vision_end|&gt;<br/>Special Token"]
        EOSToken["[EOS] Token<br/>Sequence Terminator"]
    end
    
    subgraph Model["Model Processing"]
        Transformer["Transformer Layers<br/>Process all tokens"]
        EOSExtract["Extract [EOS] Hidden State<br/>(Embedding Model)"]
        FullSeq["Process Full Sequence<br/>(Reranker Model)"]
    end
    
    TextIn --> Tokenizer
    ImageIn --> ImageProc
    VideoIn --> VideoProc
    MixedIn --> Tokenizer
    MixedIn --> ImageProc
    MixedIn --> VideoProc
    
    Tokenizer --> TextTokens
    ImageProc --> VisionStart
    ImageProc --> ImagePad
    ImageProc --> VisionEnd
    VideoProc --> VisionStart
    VideoProc --> ImagePad
    VideoProc --> VisionEnd
    
    TextTokens --> Transformer
    VisionStart --> Transformer
    ImagePad --> Transformer
    VisionEnd --> Transformer
    
    Transformer --> EOSToken
    EOSToken --> EOSExtract
    EOSToken --> FullSeq
```

**Sources:** [README.md:304-335]()

---

### Vision Token Representation

Images and videos are represented using special vision tokens that delimit visual content within the token sequence:

**Vision Token Structure:**
- `<|vision_start|>`: Marks the beginning of visual content
- `<|image_pad|>`: Placeholder tokens representing visual patches (repeated N times based on image resolution)
- `<|vision_end|>`: Marks the end of visual content

**Example Token Sequence for Mixed-Modal Input:**

```
Text describing the query <|vision_start|> <|image_pad|> <|image_pad|> ... <|image_pad|> <|vision_end|> Additional text context [EOS]
```

The number of `<|image_pad|>` tokens depends on the image resolution, with constraints defined by `min_pixels` and `max_pixels`.

**vLLM Image Placeholder Usage:**

When using vLLM, the image placeholder must be explicitly included [README.md:202-217]():

```python
image_placeholder = "<|vision_start|><|image_pad|><|vision_end|>"
inputs = [{
    "prompt": image_placeholder,
    "multi_modal_data": {"image": image},
}]
```

**Sources:** [README.md:202](), [README.md:304-313]()

---

### Processing Parameters

The following parameters control how multimodal inputs are processed:

**Image Processing Parameters:**

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `min_pixels` | 4096 | Minimum pixels for input images (approx. 64×64) |
| `max_pixels` | 1843200 | Maximum pixels for images (equivalent to 1280×1440) |

**Video Processing Parameters:**

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `fps` | 1.0 | Frame sampling rate (frames per second) when input is video file |
| `num_frames` | 64 | Default number of frames when input is frame sequence |
| `max_frames` | 64 | Maximum number of frames for video input |
| `total_pixels` | 7864320 | Maximum total pixels for videos (multiplied by 2 internally) |

**Effective Video Resolution:**

For a 16-frame video with `total_pixels=7864320`:
- Per-frame budget: 7864320 / 16 = 491520 pixels
- Internally doubled: 491520 × 2 = 983040 pixels per frame
- Approximate resolution: 1280×768 per frame

**Context Length:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `max_length` | 8192 (default) | Maximum token sequence length |
| Supported | up to 32K | All models support 32K token sequences |

**Sources:** [README.md:342-355](), [README.md:318-335]()

---

### Multimodal Object Format

Both models accept inputs as **multimodal objects**—dictionaries that can contain any combination of modalities.

**Supported Keys:**

- **`text`**: String input
- **`image`**: Image input, supports:
  - Local file path (string)
  - URL (string)
  - `PIL.Image.Image` object
- **`video`**: Video input, supports:
  - Local file path (string)
  - URL (string)
  - Sequence of video frames (list)
- **`instruction`**: Optional task description (default: "Represent the user's input")

**Example Multimodal Objects:**

```python
# Text-only
{"text": "A woman playing with her dog on a beach at sunset."}

# Image-only
{"image": "https://example.com/image.jpg"}

# Text with instruction
{
    "text": "Find similar documents",
    "instruction": "Retrieve relevant passages for the query"
}

# Mixed-modal (text + image)
{
    "text": "A woman shares a joyful moment with her golden retriever...",
    "image": "path/to/local/image.jpg"
}

# Video with sampling parameters
{
    "video": "path/to/video.mp4",
    "fps": 2.0,
    "max_frames": 32
}
```

**Sources:** [README.md:304-335]()

---

## Architecture Comparison Summary

The following table summarizes the key differences between the embedding and reranking architectures:

| Feature | Qwen3-VL-Embedding | Qwen3-VL-Reranker |
|---------|-------------------|-------------------|
| **Architecture Type** | Dual-Tower | Single-Tower |
| **Input Format** | Single multimodal object | Query-document pair |
| **Processing** | Independent encoding | Joint processing with cross-attention |
| **Output** | Dense vector (2048-d or 4096-d) | Relevance score (0-1 range) |
| **Scoring Method** | Cosine similarity | Yes/no token probability |
| **Computational Cost** | O(1) per pair (after encoding) | O(n) for n documents |
| **Use Case** | Initial recall from large corpus | Precision reranking of top-K |
| **Scalability** | Enables billion-scale search | Limited to hundreds of candidates |
| **Cacheability** | Documents encoded offline | Requires online computation |
| **Code Class** | `Qwen3VLEmbedder` | `Qwen3VLReranker` |
| **vLLM Runner** | `runner="pooling"` | `runner="pooling"` with `hf_overrides` |
| **vLLM Method** | `.embed()` | `.score()` |

**Sources:** [README.md:84-90](), [README.md:145-299]()

---

## Two-Stage Retrieval Integration

The embedding and reranking models are designed to work together in a two-stage pipeline:

```mermaid
graph LR
    subgraph Stage1["Stage 1: Recall (Embedding)"]
        Corpus["Document Corpus<br/>(millions of documents)"]
        OfflineEncode["Offline Encoding<br/>Qwen3VLEmbedder.process()"]
        VectorDB["Vector Database<br/>Cached embeddings"]
        Query1["Query Encoding<br/>Qwen3VLEmbedder.process()"]
        Search["ANN Search<br/>cosine similarity"]
        TopK["Top-K Candidates<br/>(e.g., K=100)"]
    end
    
    subgraph Stage2["Stage 2: Rerank (Reranker)"]
        Pairs["Query-Document Pairs<br/>(K pairs)"]
        Rerank["Joint Processing<br/>Qwen3VLReranker.process()"]
        Scores["Relevance Scores<br/>(K scores)"]
        Final["Final Ranked Results<br/>(top N results)"]
    end
    
    Corpus --> OfflineEncode
    OfflineEncode --> VectorDB
    Query1 --> Search
    VectorDB --> Search
    Search --> TopK
    
    TopK --> Pairs
    Pairs --> Rerank
    Rerank --> Scores
    Scores --> Final
```

This architecture balances efficiency (Stage 1) with precision (Stage 2), enabling both scalable and accurate multimodal retrieval.

**Sources:** [README.md:36-38](), High-level diagrams provided in context

---

