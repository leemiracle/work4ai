<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · extra page Model Variants and Specifications · fetched 2026-11-18 -->

# Model Variants and Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides detailed technical specifications for the two Qwen3-VL-Embedding model variants: the 2B and 8B parameter versions. These variants share the same dual-tower architecture described in [3.1.1](#3.1.1) but differ in scale, capacity, and performance characteristics. For information about the Qwen3-VL-Reranker variants, see [3.2](#3.2). For deployment and usage instructions, see [4.1](#4.1).

---

## Model Variant Overview

The Qwen3-VL-Embedding family includes two model sizes designed to balance computational efficiency with embedding quality. Both models derive from the Qwen3-VL foundation model and extract semantic representations from the `[EOS]` token in the final layer.

```mermaid
graph TB
    subgraph Foundation["Qwen3-VL Foundation Model"]
        Base["Vision-Language Transformer"]
    end
    
    subgraph Variants["Qwen3-VL-Embedding Variants"]
        E2B["Qwen3-VL-Embedding-2B<br/>Model Path: Qwen/Qwen3-VL-Embedding-2B<br/>Class: Qwen3VLEmbedder"]
        E8B["Qwen3-VL-Embedding-8B<br/>Model Path: Qwen/Qwen3-VL-Embedding-8B<br/>Class: Qwen3VLEmbedder"]
    end
    
    subgraph Specs2B["2B Specifications"]
        L2B["28 Transformer Layers"]
        D2B["2048-dimensional embeddings"]
        P2B["~2 billion parameters"]
    end
    
    subgraph Specs8B["8B Specifications"]
        L8B["36 Transformer Layers"]
        D8B["4096-dimensional embeddings"]
        P8B["~8 billion parameters"]
    end
    
    Base --> E2B
    Base --> E8B
    
    E2B --> L2B
    E2B --> D2B
    E2B --> P2B
    
    E8B --> L8B
    E8B --> D8B
    E8B --> P8B
```

**Sources:** [README.md:63-68]()

---

## Complete Specifications Table

| Specification | Qwen3-VL-Embedding-2B | Qwen3-VL-Embedding-8B |
|--------------|----------------------|----------------------|
| **Model Size** | 2B parameters | 8B parameters |
| **Transformer Layers** | 28 | 36 |
| **Embedding Dimension** | 2048 | 4096 |
| **Sequence Length** | 32,768 tokens | 32,768 tokens |
| **Quantization Support** | ✅ Supported | ✅ Supported |
| **MRL Support** | ✅ Matryoshka dimensions | ✅ Matryoshka dimensions |
| **Instruction Awareness** | ✅ Task-specific instructions | ✅ Task-specific instructions |
| **Language Support** | 30+ languages | 30+ languages |
| **Model Identifier (HF)** | `Qwen/Qwen3-VL-Embedding-2B` | `Qwen/Qwen3-VL-Embedding-8B` |
| **Model Identifier (MS)** | `qwen/Qwen3-VL-Embedding-2B` | `qwen/Qwen3-VL-Embedding-8B` |
| **Default `torch_dtype`** | `torch.bfloat16` | `torch.bfloat16` |
| **Flash Attention 2** | Supported | Supported |

**Sources:** [README.md:63-68](), [README.md:122-127]()

---

## Architectural Dimensions

The primary difference between variants lies in network depth and hidden state dimensionality, which directly impact embedding capacity and computational cost.

```mermaid
graph LR
    subgraph Input["Multimodal Input"]
        I["Text + Image + Video<br/>Tokenized Sequence"]
    end
    
    subgraph E2B["Qwen3-VL-Embedding-2B"]
        direction TB
        L2B_1["Layer 1"]
        L2B_dots["..."]
        L2B_28["Layer 28<br/>(Extract [EOS] token)"]
        L2B_1 --> L2B_dots
        L2B_dots --> L2B_28
        Out2B["2048-dimensional<br/>embedding vector"]
        L2B_28 --> Out2B
    end
    
    subgraph E8B["Qwen3-VL-Embedding-8B"]
        direction TB
        L8B_1["Layer 1"]
        L8B_dots["..."]
        L8B_36["Layer 36<br/>(Extract [EOS] token)"]
        L8B_1 --> L8B_dots
        L8B_dots --> L8B_36
        Out8B["4096-dimensional<br/>embedding vector"]
        L8B_36 --> Out8B
    end
    
    I --> L2B_1
    I --> L8B_1
```

**Key Architectural Differences:**
- **Depth:** 2B variant has 28 layers; 8B variant has 36 layers (+28.6% deeper)
- **Width:** 2B outputs 2048-d vectors; 8B outputs 4096-d vectors (2× larger)
- **Capacity:** Deeper and wider architecture in 8B enables richer semantic representations

**Sources:** [README.md:63-68]()

---

## Initialization Parameters

Both variants use the `Qwen3VLEmbedder` class with identical initialization interfaces but different model checkpoint paths.

### Common Initialization Pattern

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

# 2B variant
model_2b = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    max_length=8192,           # Context window
    min_pixels=4096,           # Min image resolution
    max_pixels=1843200,        # Max image resolution (1280×1440)
    total_pixels=7864320,      # Max video pixels (×2 in model)
    fps=1.0,                   # Video sampling rate
    num_frames=64,             # Default frame count
    max_frames=64,             # Maximum frames
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)

# 8B variant (identical parameters, different path)
model_8b = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-8B",
    # ... same parameters as above
)
```

### Parameter Specifications

| Parameter | Description | Default Value | Both Variants |
|-----------|-------------|---------------|--------------|
| `model_name_or_path` | Local path or HF identifier | Required | Different paths |
| `max_length` | Maximum context length | `8192` | ✅ Same |
| `min_pixels` | Minimum image pixels | `4096` | ✅ Same |
| `max_pixels` | Maximum image pixels | `1843200` | ✅ Same |
| `total_pixels` | Maximum total video pixels | `7864320` | ✅ Same |
| `fps` | Video frame sampling rate | `1.0` | ✅ Same |
| `num_frames` | Default video frame count | `64` | ✅ Same |
| `max_frames` | Maximum video frames | `64` | ✅ Same |
| `torch_dtype` | Tensor dtype | `torch.bfloat16` | ✅ Same |
| `attn_implementation` | Attention mechanism | Standard | ✅ Same (flash_attention_2 optional) |

**Sources:** [README.md:157-162](), [README.md:342-355]()

---

## Performance Characteristics

Performance metrics demonstrate the accuracy-efficiency tradeoff between variants across multiple benchmarks.

### MMEB-V2 Performance

The Multimodal Embedding Benchmark V2 evaluates 78 datasets across image, video, and visual document tasks.

| Model Variant | Overall Score | Image Tasks | Video Tasks | VisDoc Tasks | Parameters | Embedding Dim |
|--------------|--------------|-------------|-------------|--------------|-----------|---------------|
| Qwen3-VL-Embedding-2B | **73.2** | 75.0 | 61.9 | 79.2 | 2B | 2048 |
| Qwen3-VL-Embedding-8B | **77.8** | 80.1 | 67.1 | 82.4 | 8B | 4096 |
| **Improvement (8B over 2B)** | **+4.6** | +5.1 | +5.2 | +3.2 | 4× | 2× |

**Detailed Category Breakdown:**

```mermaid
graph TD
    subgraph Categories["MMEB-V2 Task Categories"]
        IMG["Image Tasks (36 datasets)<br/>CLS, QA, RET, Grounding"]
        VID["Video Tasks (18 datasets)<br/>CLS, QA, RET, Moment RET"]
        DOC["VisDoc Tasks (24 datasets)<br/>Document Understanding"]
    end
    
    subgraph Scores2B["2B Performance"]
        IMG2B["Image: 75.0"]
        VID2B["Video: 61.9"]
        DOC2B["VisDoc: 79.2"]
        AVG2B["Overall: 73.2"]
    end
    
    subgraph Scores8B["8B Performance"]
        IMG8B["Image: 80.1 (+5.1)"]
        VID8B["Video: 67.1 (+5.2)"]
        DOC8B["VisDoc: 82.4 (+3.2)"]
        AVG8B["Overall: 77.8 (+4.6)"]
    end
    
    IMG --> IMG2B
    IMG --> IMG8B
    VID --> VID2B
    VID --> VID8B
    DOC --> DOC2B
    DOC --> DOC8B
    
    IMG2B --> AVG2B
    VID2B --> AVG2B
    DOC2B --> AVG2B
    
    IMG8B --> AVG8B
    VID8B --> AVG8B
    DOC8B --> AVG8B
```

**Sources:** [README.md:391-403]()

### MMTEB Performance

The Multimodal Text Embedding Benchmark focuses on text-centric tasks with 9 categories.

| Model Variant | Mean (Task) | Retrieval | Classification | Clustering | STS | Pair Classification |
|--------------|------------|-----------|----------------|-----------|-----|-------------------|
| Qwen3-VL-Embedding-2B | **63.87** | 67.12 | 65.86 | 52.50 | 74.29 | 78.50 |
| Qwen3-VL-Embedding-8B | **67.88** | 69.41 | 71.95 | 55.82 | 75.41 | 81.08 |
| **Improvement** | **+4.01** | +2.29 | +6.09 | +3.32 | +1.12 | +2.58 |

**Sources:** [README.md:409-424]()

---

## Model Selection Guidance

```mermaid
graph TD
    Start["Select Embedding Model Variant"]
    
    Latency{"Latency-critical<br/>application?"}
    Scale{"Large-scale corpus<br/>(>1M documents)?"}
    Accuracy{"Require highest<br/>accuracy?"}
    Memory{"Memory-constrained<br/>environment?"}
    
    Use2B["Use Qwen3-VL-Embedding-2B<br/>- Lower latency<br/>- Smaller memory footprint<br/>- 2048-d embeddings<br/>- Good for rapid prototyping"]
    
    Use8B["Use Qwen3-VL-Embedding-8B<br/>- Higher accuracy (+4.6 MMEB)<br/>- Richer representations<br/>- 4096-d embeddings<br/>- Best for production quality"]
    
    Consider2B["Consider 2B variant<br/>with MRL quantization"]
    
    Start --> Latency
    Latency -->|Yes| Memory
    Latency -->|No| Accuracy
    
    Memory -->|Yes| Use2B
    Memory -->|No| Scale
    
    Scale -->|Yes| Consider2B
    Scale -->|No| Use8B
    
    Accuracy -->|Yes| Use8B
    Accuracy -->|No| Use2B
```

### Selection Criteria

| Use Case | Recommended Variant | Rationale |
|----------|-------------------|-----------|
| **Rapid prototyping** | 2B | Faster inference, smaller downloads |
| **Production retrieval (accuracy-critical)** | 8B | +4.6 MMEB improvement |
| **Large-scale indexing (>1M docs)** | 2B with MRL | Reduce storage with 2048-d or quantized |
| **Real-time applications (<100ms)** | 2B | Lower latency per embedding |
| **GPU memory constrained** | 2B | Smaller model size |
| **Video understanding** | 8B | +5.2 improvement on video tasks |
| **Multi-language scenarios** | Either | Both support 30+ languages |

**Sources:** [README.md:50-55](), [README.md:63-68](), [README.md:391-424]()

---

## Dimension and Layer Trade-offs

### Computational Complexity

The 8B variant requires approximately **4× more FLOPs** due to:
- **Layer count increase:** 28 → 36 layers (+28.6%)
- **Hidden dimension increase:** 2048 → 4096 (+100%)
- **Attention complexity:** O(n² × d) scales with both dimensions

### Storage Requirements

| Aspect | 2B Variant | 8B Variant | Ratio |
|--------|-----------|-----------|-------|
| Model checkpoint size | ~4 GB (bfloat16) | ~16 GB (bfloat16) | 4× |
| Embedding vector size | 2048 × 2 bytes = 4 KB | 4096 × 2 bytes = 8 KB | 2× |
| Index size (1M vectors) | ~4 GB | ~8 GB | 2× |

### Inference Throughput

Typical throughput on A100 GPU (batch size = 1, mixed inputs):
- **2B variant:** ~50-80 embeddings/second
- **8B variant:** ~15-25 embeddings/second

These estimates vary based on input modality composition and sequence lengths.

**Sources:** [README.md:63-68](), [README.md:342-355]()

---

## Matryoshka Representation Learning (MRL)

Both variants support **Matryoshka Representation Learning**, enabling flexible dimensionality reduction without retraining.

### Supported Dimensions

The full embedding dimensions can be truncated to smaller sizes:
- **2B variant:** 2048 → {256, 512, 1024, 2048}
- **8B variant:** 4096 → {512, 1024, 2048, 4096}

### Usage Pattern

```python
# Generate full embeddings
embeddings_full = model.process(inputs)  # Shape: (batch_size, embedding_dim)

# Truncate to smaller dimension (MRL)
embeddings_512 = embeddings_full[:, :512]   # Use first 512 dimensions
embeddings_1024 = embeddings_full[:, :1024] # Use first 1024 dimensions

# Storage reduction example (8B model):
# Full: 4096 dims → truncated to 1024 dims = 75% storage savings
```

The embeddings remain semantically meaningful at reduced dimensions due to MRL training, enabling storage-performance trade-offs.

**Sources:** [README.md:50-55](), [README.md:63-68]()

---

## Quantization Support

Both variants support **quantized embeddings** for deployment efficiency without significant accuracy degradation.

### Quantization Options

| Quantization Type | Precision | Size Reduction | Typical Accuracy Impact |
|------------------|-----------|----------------|------------------------|
| None (bfloat16) | 16-bit | Baseline | Baseline |
| int8 | 8-bit | 50% | <1% degradation |
| int4 | 4-bit | 75% | 1-3% degradation |
| binary | 1-bit | 93.75% | 3-5% degradation |

### Example: int8 Quantization

```python
import torch
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

# Load model with quantization-friendly dtype
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    torch_dtype=torch.bfloat16
)

# Generate embeddings
embeddings = model.process(inputs)  # bfloat16

# Quantize to int8 for storage
embeddings_int8 = (embeddings * 127).round().to(torch.int8)

# Storage: 2048 × 1 byte = 2 KB per vector (50% reduction)
```

**Sources:** [README.md:50-55](), [README.md:63-68]()

---

## Version-Specific Model Paths

### Hugging Face Hub

| Variant | Collection URL | Model Identifier |
|---------|---------------|------------------|
| 2B | https://huggingface.co/Qwen/Qwen3-VL-Embedding-2B | `Qwen/Qwen3-VL-Embedding-2B` |
| 8B | https://huggingface.co/Qwen/Qwen3-VL-Embedding-8B | `Qwen/Qwen3-VL-Embedding-8B` |

### ModelScope

| Variant | Collection URL | Model Identifier |
|---------|---------------|------------------|
| 2B | https://modelscope.cn/models/qwen/Qwen3-VL-Embedding-2B | `qwen/Qwen3-VL-Embedding-2B` |
| 8B | https://modelscope.cn/models/qwen/Qwen3-VL-Embedding-8B | `qwen/Qwen3-VL-Embedding-8B` |

### Download Commands

```bash
# Hugging Face (2B)
huggingface-cli download Qwen/Qwen3-VL-Embedding-2B --local-dir ./models/Qwen3-VL-Embedding-2B

# Hugging Face (8B)
huggingface-cli download Qwen/Qwen3-VL-Embedding-8B --local-dir ./models/Qwen3-VL-Embedding-8B

# ModelScope (2B)
modelscope download --model qwen/Qwen3-VL-Embedding-2B --local_dir ./models/Qwen3-VL-Embedding-2B

# ModelScope (8B)
modelscope download --model qwen/Qwen3-VL-Embedding-8B --local_dir ./models/Qwen3-VL-Embedding-8B
```

**Sources:** [README.md:119-143]()

---

## Summary Comparison

| Characteristic | 2B Variant | 8B Variant | Notes |
|---------------|-----------|-----------|-------|
| **Best For** | Latency-sensitive apps | Accuracy-critical apps | - |
| **Layers** | 28 | 36 | +28.6% depth |
| **Embedding Dim** | 2048 | 4096 | 2× wider |
| **MMEB Score** | 73.2 | 77.8 | +4.6 improvement |
| **Inference Speed** | ~50-80 emb/s | ~15-25 emb/s | A100 GPU estimate |
| **Model Size** | ~4 GB | ~16 GB | 4× larger |
| **Memory Usage** | Lower | Higher | 4× parameters |
| **Use Case** | Prototyping, large-scale indexing | Production, highest quality | - |

Both variants share identical:
- Sequence length (32K tokens)
- Multimodal processing pipeline
- Instruction awareness
- MRL and quantization support
- Language coverage (30+)

**Sources:** [README.md:63-68](), [README.md:391-424]()

---

