<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_vision · page 3 Vision-Language Models · fetched 2026-11-24 -->

# Vision-Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/proj/image_text/README.md](big_vision/configs/proj/image_text/README.md)
- [big_vision/configs/proj/image_text/README_lit.md](big_vision/configs/proj/image_text/README_lit.md)
- [big_vision/configs/proj/image_text/README_siglip2.md](big_vision/configs/proj/image_text/README_siglip2.md)
- [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb](big_vision/configs/proj/image_text/SigLIP2_demo.ipynb)
- [big_vision/models/proj/image_text/text_transformer.py](big_vision/models/proj/image_text/text_transformer.py)
- [big_vision/models/proj/image_text/two_towers.py](big_vision/models/proj/image_text/two_towers.py)

</details>



This document covers the multimodal vision-language models in big_vision that process both images and text to produce aligned embeddings. These models enable zero-shot classification, image-text retrieval, and serve as visual encoders for larger vision-language systems.

For information about training workflows for these models, see [Transfer Learning](#5.1). For details on specific model architectures, see the sub-pages: [Two-Tower Architecture](#3.1), [SigLIP](#3.2), [SigLIP2](#3.3), and [PaliGemma](#3.4).

**Scope**: This page covers the common patterns, components, and infrastructure shared across image-text models. Individual model implementations and training recipes are detailed in their respective sub-pages.

## Overview

Vision-language models in big_vision are primarily built on a **two-tower architecture** where separate encoders process images and text independently, projecting them into a shared embedding space. The models support:

- **Contrastive learning** with pairwise similarity computation
- **Zero-shot classification** using text prompts as class labels
- **Image-text retrieval** in both directions (I→T and T→I)
- **Transfer learning** as feature extractors for downstream tasks

The repository contains implementations ranging from the foundational two-tower pattern through SigLIP (Sigmoid Loss for Language Image Pre-training) to advanced multilingual variants with variable resolution support.

**Sources**: [big_vision/configs/proj/image_text/README.md:1-7]()

## Architecture Components

```mermaid
graph TB
    subgraph "Model Factory Pattern"
        TwoTowersModel["two_towers.Model<br/>(nn.Module)"]
        ImageModelStr["image_model: str<br/>default='vit'"]
        TextModelStr["text_model: str<br/>default='proj.image_text.text_transformer'"]
        OutDim["out_dim: Union[int, Tuple[int,int]]"]
        TempInit["temperature_init: float"]
        BiasInit["bias_init: Optional[float]"]
    end
    
    subgraph "Image Tower"
        ImportImage["importlib.import_module<br/>f'big_vision.models.{image_model}'"]
        ImageEncoder["ViT / NaFlex ViT"]
        ImageParams["image: ConfigDict"]
        ZImg["zimg: (B,C) embeddings"]
        ImgNorm["img/normalized"]
    end
    
    subgraph "Text Tower"
        ImportText["importlib.import_module<br/>f'big_vision.models.{text_model}'"]
        TextEncoder["text_transformer.Model"]
        TextParams["text: ConfigDict"]
        ZTxt["ztxt: (B,C) embeddings"]
        TxtNorm["txt/normalized"]
    end
    
    subgraph "Learned Parameters"
        TParam["t: exp(log(temperature_init))<br/>Trainable temperature"]
        BParam["b: bias_init<br/>Optional bias"]
    end
    
    subgraph "Output Dictionary"
        OutputDict["out dict:<br/>- img/norm, txt/norm<br/>- img/normalized, txt/normalized<br/>- t, t/parameter<br/>- b (optional)"]
    end
    
    TwoTowersModel --> ImageModelStr
    TwoTowersModel --> TextModelStr
    TwoTowersModel --> OutDim
    TwoTowersModel --> TempInit
    TwoTowersModel --> BiasInit
    
    ImageModelStr --> ImportImage
    ImportImage --> ImageEncoder
    ImageParams --> ImageEncoder
    ImageEncoder --> ZImg
    ZImg --> ImgNorm
    
    TextModelStr --> ImportText
    ImportText --> TextEncoder
    TextParams --> TextEncoder
    TextEncoder --> ZTxt
    ZTxt --> TxtNorm
    
    TwoTowersModel --> TParam
    TwoTowersModel --> BParam
    
    ImgNorm --> OutputDict
    TxtNorm --> OutputDict
    TParam --> OutputDict
    BParam --> OutputDict
```

**Core Model Structure**

The `two_towers.Model` class implements the foundational pattern where image and text encoders operate independently:

| Component | Type | Purpose |
|-----------|------|---------|
| `image_model` | `str` | Module path for image encoder (default: `"vit"`) |
| `text_model` | `str` | Module path for text encoder (default: `"proj.image_text.text_transformer"`) |
| `out_dim` | `int` or `(int, int)` | Output embedding dimension(s) |
| `temperature_init` | `float` | Initial value for learnable temperature parameter |
| `bias_init` | `float` or `None` | Optional learnable bias for similarity scores |

The model dynamically imports encoder implementations using `importlib.import_module()` and instantiates them with configuration dictionaries. Each encoder produces embeddings that are L2-normalized before being returned.

**Sources**: [big_vision/models/proj/image_text/two_towers.py:28-91]()

## Image and Text Encoders

```mermaid
graph LR
    subgraph "Image Encoding Pipeline"
        ImageInput["Image<br/>(H,W,3)"]
        ImagePreproc["Preprocessing<br/>resize + value_range"]
        ViT["ViT Encoder<br/>variants: B/16, L/16, So400m"]
        ViTPool["Pooling<br/>pool_type='map'"]
        ImageDense["Dense(out_dim)"]
        ImageEmbed["Image Embedding<br/>(B,C)"]
    end
    
    subgraph "Text Encoding Pipeline"
        TextInput["Text tokens<br/>(B,seqlen)"]
        Embedding["nn.Embed<br/>vocab_size=256k"]
        PosEmb["pos_embedding"]
        TextTransformer["Transformer Encoder<br/>depth=12, width=512"]
        TextPool["Pooling<br/>last/first/mean/max/map"]
        TextDense["Dense(num_classes)"]
        TextEmbed["Text Embedding<br/>(B,C)"]
    end
    
    subgraph "Normalization"
        L2Norm["L2 Normalization<br/>x / (norm + 1e-8)"]
        NormEmbed["Normalized Embeddings<br/>used for similarity"]
    end
    
    ImageInput --> ImagePreproc
    ImagePreproc --> ViT
    ViT --> ViTPool
    ViTPool --> ImageDense
    ImageDense --> ImageEmbed
    
    TextInput --> Embedding
    Embedding --> PosEmb
    PosEmb --> TextTransformer
    TextTransformer --> TextPool
    TextPool --> TextDense
    TextDense --> TextEmbed
    
    ImageEmbed --> L2Norm
    TextEmbed --> L2Norm
    L2Norm --> NormEmbed
```

**Image Encoder Configuration**

The image encoder is typically a Vision Transformer (ViT) configured through the `image` parameter dictionary:

```python
# Example configuration from SigLIP2
image=dict(
    pool_type='map',
    scan=True,
    variant='So400m/16',
)
```

Key parameters:
- `variant`: Model size and patch size (e.g., `"B/16"`, `"L/16"`, `"So400m/14"`)
- `pool_type`: Aggregation strategy (`"map"`, `"gap"`, `"gmp"`, `"token"`)
- `scan`: Enable JAX scan for memory efficiency during training

**Text Encoder Configuration**

The text encoder is a transformer-based model with CLIP-style architecture:

```python
# Example configuration
text=dict(
    scan=True,
    variant='So400m',  # Determines width, depth, mlp_dim, num_heads
    vocab_size=256_000,
    pool_type='last',  # Use last token (EOS) for embedding
)
```

The `text_transformer.Model` implements a causal transformer with:
- Token embeddings via `nn.Embed`
- Learned positional embeddings
- Multi-head self-attention with optional autoregressive masking
- Pooling strategies: `"last"` (EOS token), `"first"` (BOS), `"mean"`, `"max"`, `"map"` (attention pooling)

**Sources**: [big_vision/models/proj/image_text/two_towers.py:49-75](), [big_vision/models/proj/image_text/text_transformer.py:29-99]()

## Embedding Space and Similarity Computation

The two-tower architecture produces normalized embeddings that enable efficient similarity computation:

**Normalization Process**

```python
# From two_towers.py __call__ method
out["img/norm"] = jnp.linalg.norm(zimg, axis=1, keepdims=True)
out["img/normalized"] = zimg = zimg / (out["img/norm"] + 1e-8)

out["txt/norm"] = jnp.linalg.norm(ztxt, axis=1, keepdims=True)
out["txt/normalized"] = ztxt = ztxt / (out["txt/norm"] + 1e-8)
```

**Learned Temperature and Bias**

The model includes learnable parameters for scaling similarities:

| Parameter | Purpose | Initialization |
|-----------|---------|----------------|
| `t` | Temperature scaling | `exp(log(temperature_init))` |
| `b` | Additive bias | `bias_init` (optional) |

The temperature parameter `t` is stored in log-space as a trainable parameter and exponentiated during inference. Typical learned values are in the range 50-110.

**Similarity Computation**

```python
# From SigLIP2_demo.ipynb
tempered_logits = zimg @ ztxt.T * t  # (B_img, B_txt)
probs = 1 / (1 + np.exp(-tempered_logits - b))  # Sigmoid with bias
```

This produces a matrix of probabilities where `probs[i, j]` indicates the likelihood that image `i` matches text `j`.

**Sources**: [big_vision/models/proj/image_text/two_towers.py:59-86](), [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:471-476]()

## Model Variants and Checkpoints

The repository provides multiple families of vision-language models with varying capabilities:

| Model Family | Key Features | Checkpoint Access |
|--------------|--------------|-------------------|
| **SigLIP** | English-only, contrastive learning with sigmoid loss | `VANITY_NAMES` dictionary |
| **SigLIP 2** | Multilingual, captioning pretraining, NaFlex variants | `VANITY_NAMES` + README tables |
| **LiT** | Locked-image text tuning, BERT text encoder | Direct GCS paths |

**SigLIP/SigLIP2 Checkpoint Naming**

The `VANITY_NAMES` dictionary in `two_towers.py` maps friendly names to Google Cloud Storage paths:

```python
VANITY_NAMES = {
    "SigLIP B/16 224": "gs://big_vision/siglip/webli_en_b16_224_63724782.npz",
    "SigLIP So400m/14 384": "gs://big_vision/siglip/webli_en_so400m_384_58765454.npz",
    "SigLIP2 B/16 256": "gs://big_vision/siglip2/siglip2_b16_256.npz",
    "SigLIP2 So400m/16 256": "gs://big_vision/siglip2/siglip2_so400m16_256.npz",
    # ... additional variants
}
```

**Supported Resolutions and Variants**

| Encoder Size | Patch Sizes | Resolutions | Special Variants |
|--------------|-------------|-------------|------------------|
| B (Base, 86M) | 16, 32 | 224, 256, 384, 512 | NaFlex |
| L (Large, 303M) | 16 | 256, 384, 512 | - |
| So400m (400M) | 14, 16 | 224, 256, 384, 512 | NaFlex |
| g-opt (1B) | 16 | 256, 384 | - |

**NaFlex Variants** support native aspect ratio preservation and variable sequence lengths, requiring special preprocessing and a different ViT implementation (`proj.image_text.naflex_vit`).

**Sources**: [big_vision/models/proj/image_text/two_towers.py:141-176](), [big_vision/configs/proj/image_text/README_siglip2.md:15-35]()

## Checkpoint Loading System

```mermaid
graph TB
    subgraph "Load Function Entry"
        LoadFunc["two_towers.load(init_params,<br/>init_files, model_cfg)"]
        InitFiles["init_files:<br/>str or dict"]
        VanityCheck["Check VANITY_NAMES"]
    end
    
    subgraph "File Resolution"
        SingleFile["Single file path:<br/>Load img, txt, t, b<br/>from same checkpoint"]
        DictFiles["Dict with keys:<br/>img/image, txt/text,<br/>t/temperature, b/bias"]
    end
    
    subgraph "Image Tower Loading"
        ImgInit["init_files['img']"]
        ImgModel["importlib.import_module<br/>models.{image_model}"]
        ImgLoad["image_model.load(...)"]
        ImgParams["restored_params['img']"]
    end
    
    subgraph "Text Tower Loading"
        TxtInit["init_files['txt']"]
        TxtModel["importlib.import_module<br/>models.{text_model}"]
        TxtLoad["text_model.load(...)"]
        TxtParams["restored_params['txt']"]
    end
    
    subgraph "Parameter Loading"
        TLoad["utils.load_params(t_init)"]
        BLoad["utils.load_params(b_init)"]
        TParams["restored_params['t']"]
        BParams["restored_params['b']"]
    end
    
    subgraph "Validation"
        AssertEmpty["assert not init_files<br/>(detect typos)"]
        Restored["restored_params"]
    end
    
    LoadFunc --> InitFiles
    InitFiles --> VanityCheck
    VanityCheck --> SingleFile
    VanityCheck --> DictFiles
    
    SingleFile --> ImgInit
    DictFiles --> ImgInit
    SingleFile --> TxtInit
    DictFiles --> TxtInit
    
    ImgInit --> ImgModel
    ImgModel --> ImgLoad
    ImgLoad --> ImgParams
    
    TxtInit --> TxtModel
    TxtModel --> TxtLoad
    TxtLoad --> TxtParams
    
    SingleFile --> TLoad
    DictFiles --> TLoad
    TLoad --> TParams
    
    SingleFile --> BLoad
    DictFiles --> BLoad
    BLoad --> BParams
    
    ImgParams --> AssertEmpty
    TxtParams --> AssertEmpty
    TParams --> AssertEmpty
    BParams --> AssertEmpty
    AssertEmpty --> Restored
```

**Loading Mechanisms**

The `two_towers.load()` function supports flexible checkpoint initialization:

**1. Vanity Name Loading**
```python
# Uses friendly name from VANITY_NAMES dictionary
params = model_mod.load(None, "SigLIP2 So400m/16 256", model_cfg)
```

**2. Single File Loading**
```python
# Loads all components from one checkpoint
params = model_mod.load(None, "/tmp/siglip2_b16_256.npz", model_cfg)
# Expands to: {"img": "file:img", "txt": "file:txt", "t": "file:t", "b": "file:b"}
```

**3. Selective Loading**
```python
# Load specific components from different sources
init_files = {
    "img": "gs://path/to/vit_checkpoint.npz",
    "txt": "gs://path/to/text_checkpoint.npz:txt",
    "t": "gs://path/to/temperature.npz",
}
```

**Key Loading Parameters**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `init_params` | `dict` | Initial parameters for shape validation (optional) |
| `init_files` | `str` or `dict` | Checkpoint path(s) to load |
| `model_cfg` | `ConfigDict` | Model configuration with `image_model` and `text_model` keys |
| `img_load_kw` | `dict` | Additional kwargs for image encoder's `load()` function |
| `txt_load_kw` | `dict` | Additional kwargs for text encoder's `load()` function |

The function delegates to each tower's specific `load()` implementation, enabling complex scenarios like loading a ViT trained for classification and repurposing it for contrastive learning.

**Sources**: [big_vision/models/proj/image_text/two_towers.py:93-137]()

## Text Preprocessing and Tokenization

Vision-language models require consistent text tokenization. SigLIP2 uses the Gemma tokenizer with specific settings:

**Tokenization Pipeline**
```python
# From SigLIP2_demo.ipynb
pp_txt = pp_builder.get_preprocess_fn(
    'lower(key="text")|tok(length=64, model="gemma", bos="no", eos="sticky", key="text")'
)
```

**Tokenization Parameters**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model` | `"gemma"` | Use Gemma SentencePiece tokenizer |
| `vocab_size` | `256_000` | Base vocabulary size |
| `length` | `64` (typical) | Fixed sequence length with padding |
| `bos` | `"no"` | Do not add beginning-of-sequence token |
| `eos` | `"sticky"` | Ensure EOS token at sequence end |

**Lowercase Normalization**

SigLIP2 models work best with lowercase text inputs:
```python
# Preprocessing includes lowercase operation
'lower(key="text")|tok(...)'
```

This enables better multilingual understanding and consistency with training data.

**Pooling Strategies**

The text encoder's `pool_type` parameter determines how sequence embeddings are aggregated:

- `"last"`: Use the final token (EOS) representation - assumes "sticky" EOS tokenization
- `"first"`: Use the first token (BOS) representation
- `"mean"`: Average all token embeddings
- `"max"`: Max-pool across sequence dimension  
- `"map"`: Multi-head attention pooling (similar to image MAP pooling)

The `"last"` strategy is most common, assuming the EOS token aggregates sequence information.

**Sources**: [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:437-447](), [big_vision/models/proj/image_text/text_transformer.py:82-95]()

## Usage Patterns

**Basic Inference**

```python
import big_vision.models.proj.image_text.two_towers as model_mod

# Create model
model = model_mod.Model(**model_cfg)

# Load checkpoint
params = model_mod.load(None, "SigLIP2 B/16 256", model_cfg)

# Embed images and text
zimg, ztxt, out = model.apply({'params': params}, images, texts)

# Compute similarities
t, b = out['t'].item(), out['b'].item()
logits = zimg @ ztxt.T * t + b
probs = jax.nn.sigmoid(logits)
```

**Separate Tower Inference**

The model supports calling with only image or text inputs:

```python
# Image-only (e.g., for few-shot learning)
zimg, _, out_img = model.apply({'params': params}, images, None)

# Text-only (e.g., for cached text embeddings)
_, ztxt, out_txt = model.apply({'params': params}, None, texts)
```

This is useful for caching text embeddings when performing repeated image queries.

**Zero-Shot Classification**

```python
# Define class labels as text
class_texts = ["a dog", "a cat", "a bird"]
_, ztxt, out = model.apply({'params': params}, None, tokenized_texts)

# Embed image
zimg, _, _ = model.apply({'params': params}, image, None)

# Classify
logits = zimg @ ztxt.T * out['t'] + out['b']
predictions = jax.nn.softmax(logits, axis=-1)
```

**Image-Text Retrieval**

```python
# Embed corpus
image_embeds = []  # (N_images, embed_dim)
text_embeds = []   # (N_texts, embed_dim)

# Retrieve top-k images for query text
similarities = query_text_embed @ image_embeds.T * t + b
top_k_indices = jnp.argsort(similarities, axis=-1)[:, -k:]
```

**Sources**: [big_vision/models/proj/image_text/two_towers.py:39-90](), [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:383-447]()

## Configuration Examples

**SigLIP2 Standard Model**

```python
model_cfg = ml_collections.ConfigDict(dict(
    image_model='vit',
    image=dict(
        pool_type='map',
        scan=True,
        variant='So400m/16',
    ),
    text_model='proj.image_text.text_transformer',
    text=dict(
        scan=True,
        variant='So400m',
        vocab_size=256_000,
        pool_type='last',
    ),
    out_dim=[None, 1152],  # None uses encoder's natural dimension
    bias_init=-10,
))
```

**SigLIP2 NaFlex Model**

```python
model_cfg = ml_collections.ConfigDict(dict(
    image_model='proj.image_text.naflex_vit',  # Different ViT implementation
    image=dict(
        pool_type='map',
        nposemb=16,           # 4x4 grid of position embeddings
        posemb='learn_2d',    # 2D learnable position embeddings
        variant='B',
    ),
    text_model='proj.image_text.text_transformer',
    text=dict(
        scan=True,
        variant='B',
        vocab_size=256_000,
    ),
    out_dim=[None, 768],
    bias_init=-10,
))
```

NaFlex models require special preprocessing that preserves native aspect ratios and uses sequence-based patch representations.

**Sources**: [big_vision/configs/proj/image_text/SigLIP2_demo.ipynb:267-291]()

## Performance Characteristics

**Typical Model Sizes**

| Variant | Parameters | Embed Dim | Typical Use Case |
|---------|-----------|-----------|------------------|
| B/16 | 86M | 768 | Fast inference, mobile deployment |
| L/16 | 303M | 1024 | Balanced accuracy/speed |
| So400m | 400M | 1152 | High accuracy, reasonable speed |
| g-opt | 1B | 1536 | Maximum accuracy |

**Zero-Shot Performance** (SigLIP2 models)

| Model | ImageNet 0-shot | COCO I→T | COCO T→I |
|-------|-----------------|----------|----------|
| B/16 @ 256 | 79.1% | 53.2 | 69.7 |
| L/16 @ 384 | 83.1% | 55.3 | 71.4 |
| So400m/16 @ 384 | 84.1% | 56.0 | 71.2 |
| g-opt/16 @ 384 | 85.0% | 56.1 | 72.8 |

**Memory Considerations**

- Enabling `scan=True` reduces memory usage during training via JAX scan
- MAP pooling (`pool_type='map'`) adds ~2-5% overhead but improves accuracy
- NaFlex variants support variable sequence lengths, enabling dynamic batching

**Sources**: [big_vision/configs/proj/image_text/README_siglip2.md:15-35]()

---

