<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · page 4 Usage Guide · fetched 2026-11-18 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This document provides comprehensive technical specifications for using the Qwen3-VL-Embedding and Qwen3-VL-Reranker models. It covers both the Transformers interface (native Python API using `Qwen3VLEmbedder` and `Qwen3VLReranker` classes) and the vLLM interface (high-throughput serving using `LLM` class). For architectural details about the dual-tower and single-tower designs, see [Model Architecture](#3). For practical end-to-end examples, see [Examples and Recipes](#6).

The guide assumes models have been downloaded following [Downloading Models](#2.2) and the environment has been configured per [Installation and Environment Setup](#2.1).

---

## Interface Selection Overview

The repository provides two parallel deployment interfaces for both embedding generation and reranking operations:

```mermaid
graph TB
    subgraph Input["Input Layer"]
        MM["Multimodal Objects<br/>{text, image, video}"]
    end
    
    subgraph Interfaces["API Interfaces"]
        TF["Transformers Interface<br/>src.models.*"]
        VLLM["vLLM Interface<br/>vllm.LLM"]
    end
    
    subgraph TF_Classes["Transformers Classes"]
        Embedder["Qwen3VLEmbedder<br/>.process()"]
        Reranker["Qwen3VLReranker<br/>.process()"]
    end
    
    subgraph VLLM_Methods["vLLM Methods"]
        Embed["LLM(runner='pooling')<br/>.embed()"]
        Score["LLM(runner='pooling')<br/>.score()"]
    end
    
    subgraph Output["Output Layer"]
        Vectors["Embeddings<br/>torch.Tensor"]
        Scores["Relevance Scores<br/>List[float]"]
    end
    
    MM --> TF
    MM --> VLLM
    
    TF --> Embedder
    TF --> Reranker
    
    VLLM --> Embed
    VLLM --> Score
    
    Embedder --> Vectors
    Reranker --> Scores
    Embed --> Vectors
    Score --> Scores
```

**Sources:** [README.md:145-299]()

---

## Transformers Interface

The Transformers interface provides native Python classes located in the `src.models` module. This interface offers simplicity and direct control over model parameters.

### Architecture Mapping

```mermaid
graph LR
    subgraph Models["Model Files"]
        EmbedFile["src/models/<br/>qwen3_vl_embedding.py"]
        RerankFile["src/models/<br/>qwen3_vl_reranker.py"]
    end
    
    subgraph Classes["Exported Classes"]
        EmbedClass["Qwen3VLEmbedder"]
        RerankClass["Qwen3VLReranker"]
    end
    
    subgraph Methods["Primary Methods"]
        ProcessEmbed[".process(inputs)<br/>→ torch.Tensor"]
        ProcessRerank[".process(inputs)<br/>→ List[float]"]
    end
    
    EmbedFile --> EmbedClass
    RerankFile --> RerankClass
    
    EmbedClass --> ProcessEmbed
    RerankClass --> ProcessRerank
```

**Sources:** [README.md:149-256]()

### Embedding Generation

The `Qwen3VLEmbedder` class generates semantic embeddings for multimodal inputs through a unified dual-tower architecture.

#### Initialization

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    max_length=8192,
    min_pixels=4096,
    max_pixels=1843200,
    total_pixels=7864320,
    fps=1.0,
    num_frames=64,
    max_frames=64,
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

#### Parameter Specifications

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name_or_path` | str | Required | Local path or Hugging Face model ID |
| `max_length` | int | 8192 | Maximum sequence length for tokenization |
| `min_pixels` | int | 4096 | Minimum pixel count for input images |
| `max_pixels` | int | 1843200 | Maximum pixel count for images (~1280×1440) |
| `total_pixels` | int | 7864320 | Maximum total pixels for videos (multiplied by 2 internally) |
| `fps` | float | 1.0 | Default frame sampling rate for video files |
| `num_frames` | int | 64 | Default frame count for frame sequence inputs |
| `max_frames` | int | 64 | Maximum frames allowed for video inputs |
| `torch_dtype` | torch.dtype | None | Data type for model weights (e.g., `torch.bfloat16`) |
| `attn_implementation` | str | None | Attention mechanism (`"flash_attention_2"` for optimization) |

**Sources:** [README.md:341-356]()

#### Process Method

The `.process()` method accepts a list of multimodal object dictionaries and returns a normalized embedding tensor.

```python
inputs = [
    {
        "text": "A woman playing with her dog on a beach at sunset.",
        "instruction": "Retrieve images or text relevant to the user's query."
    },
    {
        "text": "A woman shares a joyful moment with her golden retriever..."
    },
    {
        "image": "https://example.com/image.jpg"
    },
    {
        "text": "Caption text",
        "image": "/path/to/image.png"
    }
]

embeddings = model.process(inputs)  # Returns: torch.Tensor of shape (4, embedding_dim)
```

**Input Format:**
- **Type:** `List[Dict[str, Any]]`
- **Keys per dictionary:**
  - `text` (optional): String content
  - `image` (optional): Path, URL, or `PIL.Image.Image`
  - `video` (optional): Path, URL, or frame sequence
  - `instruction` (optional): Task-specific instruction string
  - `fps` (optional): Video sampling rate (overrides model default)
  - `max_frames` (optional): Maximum frames (overrides model default)

**Output:**
- **Type:** `torch.Tensor`
- **Shape:** `(batch_size, embedding_dim)`
  - 2B model: `embedding_dim = 2048`
  - 8B model: `embedding_dim = 4096`
- **Normalization:** Embeddings are L2-normalized for cosine similarity

**Sources:** [README.md:152-178](), [README.md:325-329](), [README.md:341-356]()

### Reranking Documents

The `Qwen3VLReranker` class computes relevance scores for query-document pairs through cross-attention mechanisms.

#### Initialization

```python
from src.models.qwen3_vl_reranker import Qwen3VLReranker

model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-2B",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

The reranker shares initialization parameters with the embedder except for dimension-related settings, as it outputs scalar scores rather than vectors.

**Sources:** [README.md:230-239]()

#### Process Method

The `.process()` method accepts a dictionary containing a query and document list, returning relevance scores.

```python
inputs = {
    "instruction": "Retrieve images or text relevant to the user's query.",
    "query": {
        "text": "A woman playing with her dog on a beach at sunset."
    },
    "documents": [
        {"text": "A woman shares a joyful moment with her golden retriever..."},
        {"image": "https://example.com/demo.jpeg"},
        {
            "text": "Mixed-modal document",
            "image": "https://example.com/demo.jpeg"
        }
    ],
    "fps": 1.0,
    "max_frames": 64
}

scores = model.process(inputs)  # Returns: List[float] with 3 scores
```

**Input Format:**
- **Type:** `Dict[str, Any]`
- **Required keys:**
  - `query`: Multimodal object dictionary
  - `documents`: List of multimodal object dictionaries
- **Optional keys:**
  - `instruction`: Task description (default: "Represent the user's input")
  - `fps`: Video sampling rate
  - `max_frames`: Maximum video frames

**Output:**
- **Type:** `List[float]`
- **Length:** Equal to `len(documents)`
- **Range:** Unbounded float values (higher = more relevant)
- **Computation:** Derived from `P(yes) / (P(yes) + P(no))` token probabilities

**Sources:** [README.md:241-256](), [README.md:330-336]()

---

## vLLM Interface

The vLLM interface provides high-throughput serving capabilities using the `vllm.LLM` class with `runner="pooling"` mode. This interface is optimized for production deployments requiring batch processing and efficient GPU utilization.

```mermaid
graph TB
    subgraph Init["Initialization"]
        ModelPath["model='Qwen/Qwen3-VL-Embedding-2B'"]
        Runner["runner='pooling'"]
        Overrides["hf_overrides={...}<br/>(Reranker only)"]
    end
    
    subgraph LLM_Class["vllm.LLM Instance"]
        EmbedMethod[".embed(inputs)<br/>→ List[EmbeddingRequestOutput]"]
        ScoreMethod[".score(query, documents)<br/>→ List[RequestOutput]"]
    end
    
    subgraph Processing["Output Extraction"]
        EmbedExtract["outputs[i].outputs.embedding"]
        ScoreExtract["outputs[i].outputs.score"]
    end
    
    ModelPath --> LLM_Class
    Runner --> LLM_Class
    Overrides --> LLM_Class
    
    LLM_Class --> EmbedMethod
    LLM_Class --> ScoreMethod
    
    EmbedMethod --> EmbedExtract
    ScoreMethod --> ScoreExtract
```

**Sources:** [README.md:180-299]()

### vLLM Embedding Generation

#### Model Initialization

```python
from vllm import LLM

model = LLM(
    model="Qwen/Qwen3-VL-Embedding-2B",  # or local path
    runner="pooling"
)
```

The `runner="pooling"` parameter is required to enable embedding extraction mode. Without this parameter, vLLM defaults to text generation mode.

**Sources:** [README.md:199]()

#### Input Formatting

vLLM requires explicit vision token placeholders and a different input structure:

```python
from io import BytesIO
import requests
from PIL import Image

def get_image_from_url(url) -> Image.Image:
    response = requests.get(url)
    img = Image.open(BytesIO(response.content)).convert("RGB")
    return img

image = get_image_from_url("https://example.com/image.jpg")
image_placeholder = "<|vision_start|><|image_pad|><|vision_end|>"

inputs = [
    {
        "prompt": "Text-only input"
    },
    {
        "prompt": image_placeholder,
        "multi_modal_data": {"image": image}
    },
    {
        "prompt": f"{image_placeholder}\nCaption text",
        "multi_modal_data": {"image": image}
    }
]
```

**Vision Token Requirements:**
- **Text-only:** No special tokens needed
- **Image input:** Must include `<|vision_start|><|image_pad|><|vision_end|>` in prompt
- **Mixed-modal:** Image placeholder followed by text content
- **Multi-modal data:** Passed via `multi_modal_data` dictionary with `"image"` key

**Sources:** [README.md:182-218]()

#### Embed Method

```python
outputs = model.embed(inputs)
embeddings = torch.tensor([o.outputs.embedding for o in outputs])
```

**Output Structure:**
- **Type:** `List[EmbeddingRequestOutput]`
- **Access pattern:** `outputs[i].outputs.embedding`
- **Embedding type:** List or array (convert to `torch.Tensor` for operations)
- **Normalization:** Pre-normalized for cosine similarity

**Sources:** [README.md:220-223]()

### vLLM Reranking

#### Model Initialization with Configuration Override

The reranker requires explicit `hf_overrides` configuration to enable scoring mode:

```python
from vllm import LLM

model = LLM(
    model="Qwen/Qwen3-VL-Reranker-2B",
    runner="pooling",
    hf_overrides={
        "architectures": ["Qwen3VLForSequenceClassification"],
        "classifier_from_token": ["no", "yes"],
        "is_original_qwen3_reranker": True
    }
)
```

**Configuration Keys:**
- `architectures`: Specifies sequence classification architecture
- `classifier_from_token`: Token identifiers for probability computation
- `is_original_qwen3_reranker`: Flag for compatibility mode

**Sources:** [README.md:264-272]()

#### Score Method Input Format

vLLM reranker uses a different input structure compared to Transformers:

```python
query = "A woman playing with her dog on a beach at sunset."

documents = {
    "content": [
        {
            "type": "text",
            "text": "Document text content"
        },
        {
            "type": "image_url",
            "image_url": {
                "url": "https://example.com/image.jpg"
            }
        },
        {
            "type": "video_url",
            "video_url": {
                "url": "https://example.com/video.mp4"
            }
        }
    ]
}

outputs = model.score(query, documents)
scores = [output.outputs.score for output in outputs]
```

**Document Content Types:**

| Type | Structure | Purpose |
|------|-----------|---------|
| `text` | `{"type": "text", "text": "..."}` | Plain text documents |
| `image_url` | `{"type": "image_url", "image_url": {"url": "..."}}` | Image documents via URL |
| `video_url` | `{"type": "video_url", "video_url": {"url": "..."}}` | Video documents via URL |

**Output Extraction:**
```python
relevance_scores = [output.outputs.score for output in outputs]
```

**Sources:** [README.md:274-299]()

---

## Advanced Configuration

### Flash Attention 2 Optimization

Both Transformers and vLLM interfaces support Flash Attention 2 for memory efficiency and speed improvements:

```python
# Transformers
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    attn_implementation="flash_attention_2"
)

# Note: Requires flash-attn package installation
# pip install flash-attn
```

Flash Attention 2 reduces memory consumption during attention computation and accelerates forward passes, particularly beneficial for high-resolution images or long videos.

**Sources:** [README.md:159-161](), [README.md:237-238]()

### Data Type Configuration

Precision control via `torch_dtype` parameter:

```python
import torch

# Full precision (default)
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    torch_dtype=torch.float32
)

# Half precision (recommended)
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    torch_dtype=torch.bfloat16
)
```

**Precision Comparison:**

| Data Type | Memory Usage | Speed | Precision | Recommendation |
|-----------|--------------|-------|-----------|----------------|
| `torch.float32` | High (baseline) | Slower | Highest | Development/debugging |
| `torch.bfloat16` | 50% reduction | ~2x faster | Sufficient | Production (recommended) |
| `torch.float16` | 50% reduction | ~2x faster | Lower range | Use with caution |

**Sources:** [README.md:160](), [README.md:237](), [README.md:352]()

### Video Processing Parameters

Fine-grained control over video sampling behavior:

```mermaid
graph LR
    subgraph Input["Video Input"]
        VidFile["Video File<br/>(e.g., .mp4)"]
        VidFrames["Frame Sequence<br/>(List[PIL.Image])"]
    end
    
    subgraph Params["Sampling Parameters"]
        FPS["fps=1.0<br/>Frames per second"]
        MaxFrames["max_frames=64<br/>Maximum frame count"]
        NumFrames["num_frames=64<br/>Default for sequences"]
        TotalPixels["total_pixels=7864320<br/>Pixel budget"]
    end
    
    subgraph Output["Sampled Frames"]
        SampledFrames["Selected Frames<br/>(≤ max_frames)"]
    end
    
    VidFile --> FPS
    VidFile --> MaxFrames
    VidFile --> TotalPixels
    VidFrames --> NumFrames
    
    FPS --> SampledFrames
    MaxFrames --> SampledFrames
    NumFrames --> SampledFrames
    TotalPixels --> SampledFrames
```

**Parameter Specifications:**

| Parameter | Scope | Default | Description |
|-----------|-------|---------|-------------|
| `fps` | Model init / Per-input | 1.0 | Frame extraction rate for video files (frames per second) |
| `max_frames` | Model init / Per-input | 64 | Upper limit on extracted frames |
| `num_frames` | Model init only | 64 | Default frame count when input is a frame sequence |
| `total_pixels` | Model init only | 7864320 | Total pixel budget for video (internally multiplied by 2)<br/>For 16 frames: 983040 pixels/frame (~1280×768) |

**Calculation Example:**
```python
# For a 10-second video with fps=1.0 and max_frames=64
# Expected frames: min(10 * 1.0, 64) = 10 frames

# For a 100-second video with fps=2.0 and max_frames=64  
# Expected frames: min(100 * 2.0, 64) = 64 frames (capped)
```

**Per-Input Override:**
```python
# Model-level defaults
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    fps=1.0,
    max_frames=64
)

# Override for specific input
inputs = [{
    "video": "/path/to/video.mp4",
    "fps": 2.0,        # Override model default
    "max_frames": 32   # Override model default
}]
```

**Sources:** [README.md:241-256](), [README.md:318-322](), [README.md:349-351]()

### Image Resolution Constraints

Control image processing through pixel boundaries:

```python
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    min_pixels=4096,      # Minimum: 64×64
    max_pixels=1843200    # Maximum: ~1280×1440
)
```

**Pixel Parameter Effects:**

| Parameter | Value | Equivalent Resolution | Behavior |
|-----------|-------|----------------------|----------|
| `min_pixels` | 4096 | 64×64 | Images smaller than this are upscaled |
| `max_pixels` | 1843200 | ~1280×1440 | Images larger than this are downscaled |

**Processing Logic:**
1. If image pixels < `min_pixels`: Upscale to meet minimum
2. If image pixels > `max_pixels`: Downscale to meet maximum
3. Otherwise: Use original resolution
4. Aspect ratio is preserved during scaling

**Sources:** [README.md:345-346]()

---

## Input Format Specifications

### Multimodal Object Dictionary Schema

The fundamental data structure for all model inputs:

```mermaid
graph TB
    subgraph MMObject["Multimodal Object Dictionary"]
        Text["text: str<br/>(optional)"]
        Image["image: str | PIL.Image<br/>(optional)"]
        Video["video: str | List[PIL.Image]<br/>(optional)"]
        Instruction["instruction: str<br/>(optional)"]
        FPS["fps: float<br/>(optional)"]
        MaxFrames["max_frames: int<br/>(optional)"]
    end
    
    subgraph ImageTypes["Image Value Types"]
        ImgPath["Local file path<br/>'/path/to/image.jpg'"]
        ImgURL["Network URL<br/>'https://...'"]
        ImgPIL["PIL.Image.Image instance"]
    end
    
    subgraph VideoTypes["Video Value Types"]
        VidPath["Local file path<br/>'/path/to/video.mp4'"]
        VidURL["Network URL<br/>'https://...'"]
        VidFrames["List[PIL.Image.Image]<br/>Frame sequence"]
    end
    
    Image --> ImgPath
    Image --> ImgURL
    Image --> ImgPIL
    
    Video --> VidPath
    Video --> VidURL
    Video --> VidFrames
```

**Complete Specification:**

| Key | Type | Required | Description |
|-----|------|----------|-------------|
| `text` | `str` | No | Text content or query string |
| `image` | `str \| PIL.Image.Image` | No | Image file path, URL, or PIL object |
| `video` | `str \| List[PIL.Image.Image]` | No | Video file path, URL, or frame sequence |
| `instruction` | `str` | No | Task-specific instruction (embedding only) |
| `fps` | `float` | No | Frame sampling rate for video files |
| `max_frames` | `int` | No | Maximum frames to extract from videos |

**Validity Rules:**
- At least one of `text`, `image`, or `video` must be present
- `instruction` is only applicable for embedding generation, not reranking
- `fps` and `max_frames` only apply when `video` value is a file path or URL
- All keys are optional, but an empty dictionary is invalid

**Sources:** [README.md:303-322]()

### Embedding Model Input Structure

**Transformers Interface:**
```python
inputs: List[Dict[str, Any]] = [
    {"text": "query text", "instruction": "..."},
    {"image": "/path/to/img.jpg"},
    {"video": "https://example.com/vid.mp4", "fps": 2.0, "max_frames": 32},
    {"text": "caption", "image": "img.jpg", "video": "vid.mp4"}
]

embeddings = model.process(inputs)
```

**vLLM Interface:**
```python
inputs: List[Dict[str, Any]] = [
    {"prompt": "text-only prompt"},
    {"prompt": "<|vision_start|><|image_pad|><|vision_end|>",
     "multi_modal_data": {"image": pil_image}},
    {"prompt": "<|vision_start|><|image_pad|><|vision_end|>\ntext",
     "multi_modal_data": {"image": pil_image}}
]

outputs = model.embed(inputs)
```

**Key Differences:**

| Aspect | Transformers | vLLM |
|--------|-------------|------|
| Top-level key | Direct keys in dict | `"prompt"` + `"multi_modal_data"` |
| Vision tokens | Implicit | Explicit placeholders required |
| Image passing | Direct value | Via `multi_modal_data["image"]` |
| Instruction | Separate key | Include in prompt text |

**Sources:** [README.md:164-174](), [README.md:203-218](), [README.md:325-329]()

### Reranker Model Input Structure

**Transformers Interface:**
```python
inputs: Dict[str, Any] = {
    "query": {"text": "query text"},
    "documents": [
        {"text": "doc1"},
        {"image": "doc2.jpg"},
        {"text": "doc3", "image": "doc3.jpg"}
    ],
    "instruction": "Task description",
    "fps": 1.0,
    "max_frames": 64
}

scores = model.process(inputs)
```

**vLLM Interface:**
```python
query: str = "query text"

documents: Dict[str, List[Dict[str, Any]]] = {
    "content": [
        {"type": "text", "text": "doc1"},
        {"type": "image_url", "image_url": {"url": "https://..."}},
        {"type": "video_url", "video_url": {"url": "https://..."}}
    ]
}

outputs = model.score(query, documents)
```

**Structural Comparison:**

| Component | Transformers | vLLM |
|-----------|-------------|------|
| Query format | Multimodal object dict | Plain string |
| Document container | List of multimodal objects | `{"content": [...]}` |
| Document format | Multimodal object dict | Type-specific dicts |
| Instruction | Top-level key | Not supported |
| Video parameters | Top-level keys | Not supported |

**Sources:** [README.md:241-256](), [README.md:274-299](), [README.md:330-336]()

### Vision Token Specifications

For vLLM interface, explicit vision token markers are required:

```python
IMAGE_PLACEHOLDER = "<|vision_start|><|image_pad|><|vision_end|>"
VIDEO_PLACEHOLDER = "<|vision_start|><|video_pad|><|vision_end|>"
```

**Token Semantics:**

| Token | Purpose | Position |
|-------|---------|----------|
| `<|vision_start|>` | Begin vision content | Before vision tokens |
| `<|image_pad|>` | Image content placeholder | Between start/end for images |
| `<|video_pad|>` | Video content placeholder | Between start/end for videos |
| `<|vision_end|>` | End vision content | After vision tokens |

**Usage Patterns:**
```python
# Image-only
prompt = "<|vision_start|><|image_pad|><|vision_end|>"

# Image with text caption
prompt = "<|vision_start|><|image_pad|><|vision_end|>\nCaption text here"

# Text query for image retrieval (no vision tokens needed)
prompt = "Find images of a sunset"
```

**Sources:** [README.md:202]()

### Complete Input Examples

**Text-Only Input:**
```python
# Transformers
{"text": "Machine learning algorithms"}

# vLLM
{"prompt": "Machine learning algorithms"}
```

**Image-Only Input:**
```python
# Transformers
{"image": "/data/images/photo.jpg"}

# vLLM
{
    "prompt": "<|vision_start|><|image_pad|><|vision_end|>",
    "multi_modal_data": {"image": pil_image}
}
```

**Video Input with Parameters:**
```python
# Transformers
{
    "video": "https://example.com/video.mp4",
    "fps": 2.0,
    "max_frames": 32
}

# vLLM (via reranker's document format)
{
    "type": "video_url",
    "video_url": {"url": "https://example.com/video.mp4"}
}
```

**Mixed-Modal Input:**
```python
# Transformers
{
    "text": "A golden retriever playing on the beach",
    "image": "reference.jpg",
    "instruction": "Find similar images"
}

# vLLM
{
    "prompt": "<|vision_start|><|image_pad|><|vision_end|>\nA golden retriever playing on the beach",
    "multi_modal_data": {"image": pil_image}
}
```

**Sources:** [README.md:164-178](), [README.md:203-223](), [README.md:241-256](), [README.md:274-299]()

---

## Interface Compatibility Matrix

Summary of feature availability across interfaces:

| Feature | Transformers Embedder | Transformers Reranker | vLLM Embedder | vLLM Reranker |
|---------|----------------------|----------------------|---------------|---------------|
| Text-only input | ✅ | ✅ | ✅ | ✅ |
| Image input | ✅ | ✅ | ✅ | ✅ |
| Video input | ✅ | ✅ | ❌ | ✅ |
| Mixed-modal input | ✅ | ✅ | ✅ | ✅ |
| Custom instructions | ✅ | ✅ | ⚠️ (manual) | ❌ |
| Per-input fps | ✅ | ✅ | ❌ | ❌ |
| Per-input max_frames | ✅ | ✅ | ❌ | ❌ |
| Flash Attention 2 | ✅ | ✅ | ⚠️ (auto) | ⚠️ (auto) |
| Batch processing | ✅ | ❌ (sequential) | ✅ | ✅ |
| Streaming output | ❌ | ❌ | ❌ | ❌ |

**Legend:**
- ✅ Fully supported
- ⚠️ Supported with limitations
- ❌ Not supported

**Sources:** [README.md:145-356]()

---

