<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_vision · page 4 Generative Models · fetched 2026-11-24 -->

# Generative Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/proj/jet/imagenet64.py](big_vision/configs/proj/jet/imagenet64.py)
- [big_vision/models/proj/jet/jet.py](big_vision/models/proj/jet/jet.py)
- [big_vision/models/proj/jetformer/jetformer.py](big_vision/models/proj/jetformer/jetformer.py)
- [big_vision/models/proj/jetformer/patch_pca.py](big_vision/models/proj/jetformer/patch_pca.py)
- [big_vision/trainers/proj/jet/train.py](big_vision/trainers/proj/jet/train.py)
- [big_vision/trainers/proj/jetformer/predict_fns.py](big_vision/trainers/proj/jetformer/predict_fns.py)
- [big_vision/trainers/proj/jetformer/train.py](big_vision/trainers/proj/jetformer/train.py)

</details>



This page documents the generative modeling approaches in big_vision, focusing on likelihood-based and autoregressive models for image and multimodal generation. The repository includes two main generative model families: **Jet** (a transformer-based normalizing flow for image generation) and **JetFormer** (a multimodal autoregressive model for joint image-text generation).

For discriminative vision models (ViT, MLP-Mixer, BiT), see [Core Components - Models](#2.3). For vision-language models focused on retrieval and classification, see [Vision-Language Models](#3).

---

## Architecture Overview

The generative models in big_vision follow two distinct paradigms:

| Model | Type | Modality | Key Architecture | Training Objective |
|-------|------|----------|------------------|-------------------|
| **Jet** | Normalizing Flow | Image-only | Transformer coupling layers | Bits per dimension (NLL) |
| **JetFormer** | Autoregressive Transformer | Image + Text | Gemma decoder + adaptor | Next-token prediction (NLL) |

### High-Level Generative Model System

```mermaid
graph TB
    subgraph "Jet: Normalizing Flow"
        JetModel["jet.Model<br/>(proj/jet/jet.py)"]
        JetCoupling["Coupling layers<br/>forward/inverse"]
        JetDNN["DNN blocks<br/>(ViT-based)"]
        JetTrain["train.py<br/>bits_per_dim loss"]
        
        JetModel --> JetCoupling
        JetCoupling --> JetDNN
        JetTrain --> JetModel
    end
    
    subgraph "JetFormer: Multimodal AR"
        JFModel["jetformer.Model<br/>(proj/jetformer/jetformer.py)"]
        PatchPCA["patch_pca.Model<br/>Image encoder"]
        Adaptor["Invertible adaptor<br/>(NVP)"]
        GemmaBackbone["GemmaBackbone<br/>Transformer decoder"]
        JFTrain["train.py<br/>NLL loss"]
        JFPredict["predict_fns<br/>Sampling functions"]
        
        JFModel --> PatchPCA
        JFModel --> Adaptor
        JFModel --> GemmaBackbone
        JFTrain --> JFModel
        JFPredict --> JFModel
    end
    
    subgraph "Shared Infrastructure"
        InputPipe["input_pipeline<br/>Data loading"]
        Optax["bv_optax<br/>Optimizer"]
        Sharding["bv_sharding<br/>Distributed training"]
        EvalCommon["eval_common<br/>Evaluation"]
    end
    
    JetTrain --> InputPipe
    JetTrain --> Optax
    JetTrain --> Sharding
    JFTrain --> InputPipe
    JFTrain --> Optax
    JFTrain --> Sharding
    JFTrain --> EvalCommon
```

**Sources:**
- [big_vision/models/proj/jet/jet.py:1-335]()
- [big_vision/models/proj/jetformer/jetformer.py:1-657]()
- [big_vision/trainers/proj/jet/train.py:1-536]()
- [big_vision/trainers/proj/jetformer/train.py:1-888]()

---

## Jet: Normalizing Flow Model

Jet is a modern transformer-based normalizing flow model for image generation. It uses reversible coupling layers parameterized by Vision Transformer blocks to learn a bijective mapping between image space and a simple latent distribution (standard Gaussian).

### Model Architecture

The `jet.Model` class implements a normalizing flow with the following key components:

| Component | Description | Configuration |
|-----------|-------------|---------------|
| **Coupling layers** | Reversible transformations (channel-wise or spatial) | `depth` (number of layers) |
| **DNN blocks** | ViT-based neural networks inside couplings | `block_depth`, `emb_dim`, `num_heads` |
| **Projection matrices** | Fixed permutation/splitting patterns | `channels_coupling_projs`, `spatial_coupling_projs` |
| **Patch size** | Image patchification before processing | `ps` (default: 4) |

### Jet Model Components

```mermaid
graph TB
    Input["Input image<br/>[B, H, W, C]"]
    Patchify["Patchify<br/>einops.rearrange<br/>[B, N, ps²·C]"]
    
    subgraph "Coupling Layers (scanned)"
        C1["Coupling 1"]
        C2["Coupling 2"]
        Cn["Coupling n"]
        
        C1 -.-> C2
        C2 -.-> Cn
    end
    
    subgraph "Single Coupling Layer"
        Split["split_channels or<br/>split_spatial"]
        DNN["DNN(x1, context)<br/>→ bias, scale"]
        Transform["x2 = (x2+bias)·scale<br/>logdet = Σlog(scale)"]
        Merge["merge_channels or<br/>merge_spatial"]
        
        Split --> DNN
        DNN --> Transform
        Transform --> Merge
    end
    
    subgraph "DNN Block"
        InitProj["Dense(emb_dim)"]
        PosEmb["+ posemb"]
        CtxAttn["Cross-attention<br/>(if context)"]
        ViTEnc["vit.Encoder<br/>(depth layers)"]
        FinalProj["Dense(2·out_dim)<br/>→ split to bias,scale"]
        
        InitProj --> PosEmb
        PosEmb --> CtxAttn
        CtxAttn --> ViTEnc
        ViTEnc --> FinalProj
    end
    
    Unpatchify["Unpatchify<br/>einops.rearrange<br/>[B, H, W, C]"]
    Output["Output latent<br/>(or reconstructed image)"]
    
    Input --> Patchify
    Patchify --> C1
    Cn --> Unpatchify
    Unpatchify --> Output
```

**Sources:**
- [big_vision/models/proj/jet/jet.py:150-263]()
- [big_vision/models/proj/jet/jet.py:68-148]()
- [big_vision/models/proj/jet/jet.py:34-66]()

### Forward and Inverse Passes

Jet implements bidirectional transformations:

**Forward pass** (`model.forward`): Maps images to latent space
```
image → patchify → coupling layers → latent + log_det
```

**Inverse pass** (`model.inverse`): Maps latent back to images
```
latent → coupling layers (reversed) → unpatchify → image - log_det
```

The coupling layers are applied in sequence during the forward pass and in reverse order during the inverse pass. Each coupling layer modifies half the variables while using the other half as input to a DNN.

**Coupling Layer Mechanics:**
1. **Split**: Divide input into two parts (x1, x2) using channel-wise or spatial projections
2. **Transform**: Compute `bias, scale = DNN(x1, context)` and apply affine transformation to x2
3. **Merge**: Concatenate transformed parts back together
4. **Invertibility**: The affine transformation `x2' = (x2 + bias) * scale` is inverted as `x2 = x2' / scale - bias`

**Sources:**
- [big_vision/models/proj/jet/jet.py:232-246]()
- [big_vision/models/proj/jet/jet.py:248-262]()
- [big_vision/models/proj/jet/jet.py:133-148]()

### Coupling Projections

Jet supports multiple coupling projection patterns for splitting/merging data:

**Channel-wise projections:**
- `"random"`: Random permutation of channels (frozen during training)

**Spatial projections:**
- `"checkerboard"` / `"checkerboard-inv"`: Checkerboard pattern splitting
- `"vstripes"` / `"vstripes-inv"`: Vertical stripe pattern
- `"hstripes"` / `"hstripes-inv"`: Horizontal stripe pattern

These projection matrices are initialized once and frozen (indicated by the parameter name suffix `-FREEZE_ME`).

### Coupling Projection Initialization

```mermaid
graph LR
    subgraph "Channel-wise Coupling"
        CInit["get_channels_coupling_init"]
        CPerm["Random permutation<br/>jax.random.permutation"]
        CMask["Projection matrix<br/>[depth, C, C]"]
        
        CInit --> CPerm
        CPerm --> CMask
    end
    
    subgraph "Spatial Coupling"
        SInit["get_spatial_coupling_init"]
        SPattern["Checkerboard/stripes pattern"]
        SMask["Projection matrix<br/>[depth, N, N]"]
        
        SInit --> SPattern
        SPattern --> SMask
    end
    
    FrozenParam["Param name:<br/>*-FREEZE_ME<br/>(excluded from optimization)"]
    
    CMask --> FrozenParam
    SMask --> FrozenParam
```

**Sources:**
- [big_vision/models/proj/jet/jet.py:265-283]()
- [big_vision/models/proj/jet/jet.py:286-318]()
- [big_vision/configs/proj/jet/imagenet64.py:69]()

### Training Objective

Jet is trained to maximize the log-likelihood of the data, which is equivalent to minimizing the negative log-likelihood measured in bits per dimension (bpd).

**Loss Computation:**
```python
def _bits_per_dim(logits, logdet, dim_count):
    normal = distrax.Normal(0.0, 1.0)
    nll = -normal.log_prob(logits)  # NLL in latent space
    nll = sum(nll + log(127.5))     # Account for quantization
    bits = (nll - logdet) / (log(2) * dim_count)
    return bits
```

**Training Loop Components:**

| Component | Purpose |
|-----------|---------|
| **Dequantization noise** | Add uniform[0, 1/127.5] to images during training |
| **Condition dropping** | Randomly drop class labels with probability `condition_drop_prob` |
| **Log-determinant** | Track volume change through coupling layers |
| **Bits per dimension** | Normalize NLL by image dimensions and log(2) |

### Jet Training Flow

```mermaid
graph TB
    Batch["Batch: image, label"]
    AddNoise["Add dequant noise<br/>uniform(0, 1/127.5)"]
    DropCond["Condition dropping<br/>(cfg support)"]
    
    Forward["model.forward<br/>(images, context)"]
    Latent["latent, logdet"]
    
    BPD["_bits_per_dim<br/>Normal(0,1).nll(latent)<br/>- logdet"]
    Loss["Loss: bits"]
    
    Grad["jax.value_and_grad"]
    Update["tx.update<br/>optax.apply_updates"]
    
    Batch --> AddNoise
    AddNoise --> DropCond
    DropCond --> Forward
    Forward --> Latent
    Latent --> BPD
    BPD --> Loss
    Loss --> Grad
    Grad --> Update
```

**Sources:**
- [big_vision/trainers/proj/jet/train.py:272-286]()
- [big_vision/trainers/proj/jet/train.py:291-333]()
- [big_vision/trainers/proj/jet/train.py:298-303]()

### Configuration Example

```python
# From imagenet64.py
config.model = dict(
    depth=32,                    # 32 coupling layers
    block_depth=2,               # 2 ViT layers per DNN
    emb_dim=512,                 # Embedding dimension
    num_heads=8,                 # Attention heads
    kinds=('channels', 'channels', 'channels', 'channels', 'spatial'),
    channels_coupling_projs=('random',),
    spatial_coupling_projs=('checkerboard', 'checkerboard-inv',
                            'vstripes', 'vstripes-inv',
                            'hstripes', 'hstripes-inv')
)
```

**Sources:**
- [big_vision/configs/proj/jet/imagenet64.py:48-56]()

---

## JetFormer: Multimodal Autoregressive Generation

JetFormer is a transformer-based autoregressive model that supports joint image-text generation. Unlike Jet's normalizing flow approach, JetFormer uses next-token prediction with a Gemma-style decoder architecture.

### Overall Architecture

JetFormer combines three main components:

1. **Patch PCA encoder**: Converts images to latent sequences (replaces VAE)
2. **Invertible adaptor** (optional): Maps PCA latents to modeling space
3. **Gemma backbone**: Autoregressive transformer decoder

### JetFormer Architecture Diagram

```mermaid
graph TB
    subgraph "Image Path"
        Img["Input Image<br/>[B, H, W, 3]"]
        PCA["patch_pca.encode<br/>→ mu, logvar"]
        Reparam["reparametrize<br/>(add noise)"]
        LatSeq["Latent sequence<br/>[B, N, D]"]
        
        Img --> PCA
        PCA --> Reparam
        Reparam --> LatSeq
    end
    
    subgraph "Adaptor (optional)"
        Unflatten["unflatten_latents<br/>[B,N,D]→[B,H,W,D]"]
        NVP["adaptor.forward<br/>(normalizing flow)"]
        Flatten["flatten_latents<br/>[B,H,W,D]→[B,N,D]"]
        
        LatSeq --> Unflatten
        Unflatten --> NVP
        NVP --> Flatten
    end
    
    subgraph "Text Path"
        Text["Text tokens<br/>[B, L]"]
        TextEmb["text_emb<br/>Embed(vocab_size)"]
        TextSeq["Text sequence<br/>[B, L, E]"]
        
        Text --> TextEmb
        TextEmb --> TextSeq
    end
    
    subgraph "Sequence Preparation"
        ImgEmb["img_emb<br/>Dense(width)"]
        Concat["embed_image_and_text<br/>[BOS, prefix, suffix]"]
        Mask["Attention mask<br/>(causal + prefix)"]
        
        Flatten --> ImgEmb
        TextSeq --> Concat
        ImgEmb --> Concat
        Concat --> Mask
    end
    
    subgraph "GemmaBackbone"
        Decoder["GemmaBackbone<br/>(depth layers)"]
        Norm["RMSNorm"]
        PreLogits["pre_logits"]
        
        Mask --> Decoder
        Decoder --> Norm
        Norm --> PreLogits
    end
    
    subgraph "Output Heads"
        TextLogits["text_logits<br/>→ Categorical PMF"]
        ImgLogits["img_logits<br/>→ GMM PDF"]
        
        PreLogits --> TextLogits
        PreLogits --> ImgLogits
    end
```

**Sources:**
- [big_vision/models/proj/jetformer/jetformer.py:220-322]()
- [big_vision/models/proj/jetformer/jetformer.py:452-500]()
- [big_vision/trainers/proj/jetformer/train.py:188-267]()

### Patch PCA Encoding

The `patch_pca.Model` replaces traditional VAE encoders with a simpler PCA-based approach:

**Key Features:**
- Pre-trained PCA components loaded from file (`pca_init_file`)
- Whitening transformation for normalized latents
- Optional VAE-style reparametrization with Gaussian noise
- Deterministic reconstruction via inverse PCA transform

**Encoding Process:**

| Step | Operation | Shape |
|------|-----------|-------|
| 1. Flatten | `einops.rearrange` patches to vectors | `[B, N, p²·3]` |
| 2. PCA project | `x @ components.T - mean @ components.T` | `[B, N, D]` |
| 3. Whiten | `x / sqrt(explained_variance)` | `[B, N, D]` |
| 4. Reparametrize | `mu + noise * exp(logvar/2)` | `[B, N, D]` |

**Decoding Process:**
```python
# Inverse PCA transform
scaled_components = sqrt(explained_variance) * components
x_rec = x @ scaled_components + mean
x_rec = unflatten_patches(x_rec)
```

**Sources:**
- [big_vision/models/proj/jetformer/patch_pca.py:44-159]()
- [big_vision/models/proj/jetformer/patch_pca.py:85-120]()
- [big_vision/models/proj/jetformer/patch_pca.py:133-158]()

### Invertible Adaptor

An optional normalizing flow adaptor (typically another normalizing flow model like Jet) maps PCA latents to a different space:

**Usage in Training:**
```python
image_tokens = patch_pca_encode(images, rng)
if adaptor is not None:
    image_tokens = unflatten_latents(image_tokens)  # [B,N,D]→[B,H,W,D]
    image_tokens, log_det = adaptor.forward(image_tokens)
    image_tokens = flatten_latents(image_tokens)    # [B,H,W,D]→[B,N,D]
```

**Benefits:**
- Additional modeling flexibility
- Can learn better latent distributions
- Invertible for both encoding and decoding
- Log-determinant contributes to training loss

**Sources:**
- [big_vision/trainers/proj/jetformer/train.py:219-228]()
- [big_vision/trainers/proj/jetformer/train.py:372-378]()
- [big_vision/trainers/proj/jetformer/predict_fns.py:27-53]()

### Sequence Embedding and Masking

JetFormer supports two sequence orderings:
1. **Text-first**: `[BOS, text, BOI, image]` (for image generation given text)
2. **Image-first**: `[BOI, image, BOS, text]` (for captioning given image)

The `embed_image_and_text` method handles:
- Token embedding for both modalities
- Special tokens (BOS, BOI) insertion
- Sequence concatenation based on `text_first_mask`
- Input masking for variable-length sequences
- Causal attention mask construction

**Attention Mask Configuration:**

```mermaid
graph LR
    subgraph "Text-first Sequence"
        TF_Seq["BOS text BOI image"]
        TF_Mask["Causal mask"]
        TF_Prefix["Optional: full attention<br/>on prefix (text+BOI)"]
    end
    
    subgraph "Image-first Sequence"
        IF_Seq["BOI image BOS text"]
        IF_Mask["Causal mask"]
        IF_Prefix["Optional: full attention<br/>on prefix (image+BOI)"]
    end
    
    Config["causal_mask_on_prefix<br/>(config flag)"]
    
    Config --> TF_Prefix
    Config --> IF_Prefix
```

**Sources:**
- [big_vision/models/proj/jetformer/jetformer.py:501-592]()
- [big_vision/models/proj/jetformer/jetformer.py:573-585]()

### Loss Function and Training

JetFormer is trained with a combined loss function:

**Loss Components:**

| Component | Description | Weight |
|-----------|-------------|--------|
| `nll_text` | Negative log-likelihood of text tokens | `text_loss_weight` |
| `nll_image` | Bits per dimension for image latents | 1.0 |
| `nll_image_tokens` | NLL before log-determinant adjustment | - |
| `logdet` | Log-determinant from adaptor (if used) | - |
| `noise_nll` | NLL of dropped latent dimensions | - |

**Training Features:**
- **Prefix dropping**: Randomly drop prefix for classifier-free guidance (CFG) support
- **Input noise**: Add Gaussian noise to latents during training for robustness
- **RGB noise**: Optionally add pixel-level noise before PCA encoding
- **Loss on prefix**: Configure whether to compute loss on prefix tokens

### JetFormer Training Loss Computation

```mermaid
graph TB
    Batch["Batch<br/>image, text, masks"]
    
    subgraph "Preprocessing"
        RGBNoise["Optional: RGB noise<br/>scale * N(0,1)"]
        PCAEnc["patch_pca_encode"]
        AdaptorFwd["adaptor.forward<br/>(if present)"]
        NoiseSplit["Split latent noise dims<br/>(if configured)"]
        InputNoise["Optional: input noise<br/>for teacher forcing"]
    end
    
    subgraph "Forward Pass"
        EmbedSeq["embed_image_and_text"]
        Decoder["GemmaBackbone"]
        SplitPre["split prelogits<br/>text/image parts"]
    end
    
    subgraph "Loss Computation"
        TextNLL["text NLL<br/>-log p(text|prefix)"]
        ImgNLL["image NLL<br/>-log p(image|prefix)"]
        LogDet["adaptor logdet<br/>/ num_subpixels"]
        Combined["Combined loss<br/>text_w*nll_text + nll_image"]
    end
    
    Batch --> RGBNoise
    RGBNoise --> PCAEnc
    PCAEnc --> AdaptorFwd
    AdaptorFwd --> NoiseSplit
    NoiseSplit --> InputNoise
    InputNoise --> EmbedSeq
    EmbedSeq --> Decoder
    Decoder --> SplitPre
    SplitPre --> TextNLL
    SplitPre --> ImgNLL
    AdaptorFwd --> LogDet
    TextNLL --> Combined
    ImgNLL --> Combined
    LogDet --> ImgNLL
```

**Sources:**
- [big_vision/trainers/proj/jetformer/train.py:345-502]()
- [big_vision/trainers/proj/jetformer/train.py:359-370]()
- [big_vision/trainers/proj/jetformer/train.py:442-499]()

### Autoregressive Sampling with KV-Cache

JetFormer implements efficient autoregressive sampling using key-value caching to avoid recomputing previous tokens.

**Sampling Process:**

1. **Prefill**: Initialize cache with prefix tokens (text for image generation, image for captioning)
2. **Sample first token**: Decode initial output token from prefilled state
3. **Extend loop**: Iteratively sample remaining tokens using cached representations

**Cache Management:**

```python
def prefill_cache(x, attn_mask, input_mask, cache_size):
    """Initializes KV-cache and returns pre-logits for last position."""
    # Right-align inputs for variable-length sequences
    x, attn_mask, input_mask = right_align(x, attn_mask, input_mask)
    
    # Store cache metadata
    seq_len = sum(input_mask, axis=-1)
    cache["seq_len"] = seq_len
    cache["cache_begin"] = prefill_len - seq_len
    cache["cache_end"] = prefill_len
    
    # Run decoder with decode=True
    x, out = decoder(x, positions=positions, mask=attn_mask, decode=True)
    return x

def extend_cache(x):
    """Extends cache by one token and returns pre-logits."""
    positions = cache["seq_len"]
    cache["seq_len"] = positions + 1
    cache["cache_end"] += 1
    
    # Construct attention mask for new token
    mask = (arange(cache_size) >= cache_begin) & (arange(cache_size) < cache_end)
    
    x, out = decoder(x, positions=positions, mask=mask, decode=True)
    return x
```

**Sources:**
- [big_vision/models/proj/jetformer/jetformer.py:323-374]()
- [big_vision/trainers/proj/jetformer/predict_fns.py:65-193]()

### Sampling Functions

The `predict_fns` module provides high-level sampling functions:

**Image Generation:**
```python
sample_image_latents(params, batch, model, 
                     decode_len=256,           # Number of latent tokens to sample
                     temperature=1.0,          # Scale sampling distribution
                     temperature_probs=1.0,    # Scale mixture weights
                     cfg_weight=0.0)           # Classifier-free guidance weight
```

**Text Generation:**
```python
sample_text(params, batch, model,
            decode_len=64,                    # Number of text tokens to sample
            temperature=1.0)                  # Sampling temperature
```

**Classifier-Free Guidance (CFG):**
- Requires both conditional and unconditional forward passes
- Combines distributions: `p_cfg = p_uncond^(1-w) * p_cond^w`
- Controlled via `cfg_weight` parameter

### JetFormer Sampling Flow

```mermaid
graph TB
    Input["Input:<br/>text (for images) or<br/>image (for text)"]
    
    subgraph "Preparation"
        Encode["Encode input<br/>(PCA + adaptor)"]
        PrepSeq["Prepare sequence<br/>[prefix, BOI/BOS]"]
        CFGDup["Duplicate for CFG<br/>(if cfg_weight > 0)"]
    end
    
    subgraph "Prefill Phase"
        PrefillCache["prefill_cache<br/>(initialize KV-cache)"]
        SampleFirst["Sample first token<br/>from pre_logits"]
    end
    
    subgraph "Extend Loop (nn.scan)"
        LoopState["State:<br/>out_tokens, out_logp"]
        Embed["Embed last token"]
        ExtendCache["extend_cache<br/>(append to cache)"]
        SampleNext["Sample next token"]
        UpdateState["Update state arrays<br/>dynamic_update_slice"]
        
        LoopState --> Embed
        Embed --> ExtendCache
        ExtendCache --> SampleNext
        SampleNext --> UpdateState
        UpdateState --> LoopState
    end
    
    subgraph "Post-processing"
        RemoveCFG["Remove unconditional<br/>(if CFG used)"]
        Decode["Decode outputs<br/>(adaptor.inverse + PCA)"]
    end
    
    Output["Generated<br/>image or text"]
    
    Input --> Encode
    Encode --> PrepSeq
    PrepSeq --> CFGDup
    CFGDup --> PrefillCache
    PrefillCache --> SampleFirst
    SampleFirst --> LoopState
    UpdateState --> RemoveCFG
    RemoveCFG --> Decode
    Decode --> Output
```

**Sources:**
- [big_vision/trainers/proj/jetformer/predict_fns.py:65-193]()
- [big_vision/trainers/proj/jetformer/predict_fns.py:195-297]()
- [big_vision/trainers/proj/jetformer/predict_fns.py:162-180]()

### Output Distribution Modeling

JetFormer uses different distributions for text and image modalities:

**Text Tokens:** Categorical distribution
```python
text_logits = model.text_logits(pre_logits)     # [B, L, vocab_size]
pmf = distrax.Categorical(logits=text_logits)
```

**Image Latents:** Gaussian mixture model (GMM) or multivariate Gaussian
```python
image_logits = model.img_logits(pre_logits)     # [B, L, num_logits]
pdf = model.get_pdf(image_logits,               # distrax.MixtureSameFamily
                    temperature_scales=temp,
                    temperature_probs=temp_probs)
```

**GMM Parameters:**
- `num_mixtures`: Number of Gaussian components (default: 4)
- `multivariate`: If True, use full covariance matrix (single component only)
- Logits encode: mixture weights + means + scales (or covariance)

**Sources:**
- [big_vision/models/proj/jetformer/jetformer.py:380-446]()
- [big_vision/models/proj/jetformer/jetformer.py:621-631]()

---

## Training Infrastructure

Both Jet and JetFormer share common training infrastructure patterns:

### Common Training Components

| Component | File | Purpose |
|-----------|------|---------|
| **Device mesh** | `train.py:131-150` | Configure data and model parallelism |
| **Sharding strategy** | `train.py:233-240` (Jet), `train.py:303-306` (JetFormer) | Distribute parameters across devices |
| **Input pipeline** | `train.py:158-183` | Load and preprocess training data |
| **Optimizer** | `train.py:214-218` (Jet), `train.py:279-284` (JetFormer) | Create optimizer with schedules |
| **Checkpoint management** | `train.py:341-387` (Jet), `train.py:563-606` (JetFormer) | Save/restore training state |
| **Evaluation** | `train.py:398-423` (Jet), `train.py:614-796` (JetFormer) | Run validation during training |

### Distributed Training Configuration

```python
# Mesh configuration (data and model parallelism)
config.mesh = [("data", 16), ("fsdp", -1)]

# Sharding rules (logical to physical axis mapping)
config.sharding_rules = [("act_batch", "data")]

# Sharding strategy (parameter distribution)
config.sharding_strategy = [(".*", "fsdp(axis='fsdp')")]
```

**Sources:**
- [big_vision/trainers/proj/jet/train.py:127-150]()
- [big_vision/trainers/proj/jetformer/train.py:127-147]()
- [big_vision/configs/proj/jet/imagenet64.py:73-75]()

### Evaluation Modes

**Jet Evaluators:**
- `loss`: Compute bits-per-dimension on validation split

**JetFormer Evaluators:**
- `validation`: Compute NLL metrics without training
- `sample_images`: Generate images from text prompts
- `sample_text`: Generate captions from images
- `score_captions`: Rank multiple captions for images (retrieval)
- `image_representation`: Extract pooled features from images

**Sources:**
- [big_vision/trainers/proj/jet/train.py:398-413]()
- [big_vision/trainers/proj/jetformer/train.py:614-758]()
- [big_vision/trainers/proj/jetformer/train.py:761-775]()

---

