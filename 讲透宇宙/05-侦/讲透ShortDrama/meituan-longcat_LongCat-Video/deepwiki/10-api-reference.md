<!-- source: DeepWiki mcp.deepwiki.com · repo meituan-longcat/LongCat-Video · page 10 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/context_parallel/context_parallel_util.py
- longcat_video/modules/attention.py
- longcat_video/pipeline_longcat_video.py

</details>



This page provides detailed API documentation for the LongCat-Video system's public interfaces. It covers method signatures, parameters, return types, and usage patterns for the core pipeline and supporting utilities.

For specific implementation details of the 3D Transformer architecture, see [Model Components](#3.3). For distributed computing APIs, see [Context Parallel API](#10.3). For attention mechanism configuration, see [Attention Module API](#10.2).

---

## API Organization

The LongCat-Video API is organized into three primary categories:

```mermaid
graph TB
    subgraph "Core Pipeline API"
        PIPELINE["LongCatVideoPipeline<br/>longcat_video/pipeline_longcat_video.py"]
        T2V["generate_t2v()<br/>Text-to-Video"]
        I2V["generate_i2v()<br/>Image-to-Video"]
        VC["generate_vc()<br/>Video Continuation"]
        REFINE["generate_refine()<br/>Super-Resolution"]
        ENCODE["encode_prompt()<br/>Text Encoding"]
        PREPARE["prepare_latents()<br/>Latent Initialization"]
    end
    
    subgraph "Attention System API"
        ATTN["Attention<br/>longcat_video/modules/attention.py"]
        CROSS_ATTN["MultiHeadCrossAttention<br/>longcat_video/modules/attention.py"]
        KV_CACHE["forward_with_kv_cache()<br/>KV Cache Inference"]
    end
    
    subgraph "Context Parallel API"
        CP_INIT["init_context_parallel()<br/>Topology Setup"]
        SPLIT["split_tensor_in_cp_2d()<br/>Spatial Distribution"]
        GATHER["GatherFunction2D<br/>Tensor Reconstruction"]
        BROADCAST["cp_broadcast()<br/>Group Communication"]
    end
    
    PIPELINE --> T2V
    PIPELINE --> I2V
    PIPELINE --> VC
    PIPELINE --> REFINE
    PIPELINE --> ENCODE
    PIPELINE --> PREPARE
    
    T2V -.uses.-> ATTN
    I2V -.uses.-> ATTN
    VC -.uses.-> ATTN
    VC -.uses.-> KV_CACHE
    REFINE -.uses.-> CROSS_ATTN
    
    T2V -.distributes via.-> SPLIT
    I2V -.distributes via.-> SPLIT
    VC -.distributes via.-> GATHER
```

**Sources:** [longcat_video/pipeline_longcat_video.py:59-1362](), [longcat_video/modules/attention.py:14-184](), [longcat_video/context_parallel/context_parallel_util.py:13-213]()

---

## LongCatVideoPipeline Class

The `LongCatVideoPipeline` class serves as the unified interface for all video generation tasks. It orchestrates the interaction between the tokenizer, text encoder, VAE, scheduler, and DiT model [longcat_video/pipeline_longcat_video.py:59-80]().

### Constructor

**Signature:**
```python
def __init__(
    self,
    tokenizer: AutoTokenizer,
    text_encoder: UMT5EncoderModel,
    vae: AutoencoderKLWan,
    scheduler: FlowMatchEulerDiscreteScheduler,
    dit: LongCatVideoTransformer3DModel,
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `tokenizer` | `AutoTokenizer` | HuggingFace tokenizer for text processing [longcat_video/pipeline_longcat_video.py:70-78]() |
| `text_encoder` | `UMT5EncoderModel` | UMT5 encoder for text embeddings [longcat_video/pipeline_longcat_video.py:71-77]() |
| `vae` | `AutoencoderKLWan` | Variational autoencoder for latent space operations [longcat_video/pipeline_longcat_video.py:72-76]() |
| `scheduler` | `FlowMatchEulerDiscreteScheduler` | Flow matching scheduler for diffusion process [longcat_video/pipeline_longcat_video.py:73-79]() |
| `dit` | `LongCatVideoTransformer3DModel` | 3D transformer model (13.6B parameters) [longcat_video/pipeline_longcat_video.py:74-80]() |

**Internal State:**
- `vae_scale_factor_temporal`: Temporal compression factor (defaults to 4) [longcat_video/pipeline_longcat_video.py:83-83]()
- `vae_scale_factor_spatial`: Spatial compression factor (defaults to 8) [longcat_video/pipeline_longcat_video.py:84-84]()
- `video_processor`: `VideoProcessor` for postprocessing [longcat_video/pipeline_longcat_video.py:85-85]()

**Sources:** [longcat_video/pipeline_longcat_video.py:68-86]()

---

## Generation Methods

### generate_t2v()

Generates video frames from text prompts using the diffusion process [longcat_video/pipeline_longcat_video.py:402-402]().

**Signature:**
```python
@torch.no_grad()
def generate_t2v(
    self,
    prompt: Union[str, List[str]] = None,
    negative_prompt: Union[str, List[str]] = None,
    height: int = 480,
    width: int = 832,
    num_frames: int = 93,
    num_inference_steps: int = 50,
    use_distill: bool = False,
    guidance_scale: float = 4.0,
    num_videos_per_prompt: Optional[int] = 1,
    generator: Optional[Union[torch.Generator, List[torch.Generator]]] = None,
    latents: Optional[torch.Tensor] = None,
    output_type: Optional[str] = "np",
    attention_kwargs: Optional[Dict[str, Any]] = None,
    max_sequence_length: int = 512,
) -> Union[np.ndarray, torch.Tensor]
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | `str \| List[str]` | Required | Text prompt(s) for video content [longcat_video/pipeline_longcat_video.py:405-405]() |
| `negative_prompt` | `str \| List[str]` | `None` | Negative prompt(s) for content exclusion [longcat_video/pipeline_longcat_video.py:406-406]() |
| `height` | `int` | `480` | Frame height (must be divisible by 16) [longcat_video/pipeline_longcat_video.py:407-407]() |
| `width` | `int` | `832` | Frame width (must be divisible by 16) [longcat_video/pipeline_longcat_video.py:408-408]() |
| `num_frames` | `int` | `93` | Number of frames (must satisfy `(num_frames-1) % 4 == 0`) [longcat_video/pipeline_longcat_video.py:409-409]() |
| `num_inference_steps` | `int` | `50` | Number of denoising steps [longcat_video/pipeline_longcat_video.py:410-410]() |
| `use_distill` | `bool` | `False` | Use distillation sampling schedule [longcat_video/pipeline_longcat_video.py:411-411]() |
| `guidance_scale` | `float` | `4.0` | Classifier-free guidance scale [longcat_video/pipeline_longcat_video.py:412-412]() |
| `output_type` | `str` | `"np"` | Output format: `"np"` or `"latent"` [longcat_video/pipeline_longcat_video.py:416-416]() |

**Returns:**
- `np.ndarray` of shape `(B, N, H, W, 3)` if `output_type="np"` [longcat_video/pipeline_longcat_video.py:608-608]()
- `torch.Tensor` of shape `(B, C, T, H/8, W/8)` if `output_type="latent"` [longcat_video/pipeline_longcat_video.py:606-606]()

**Sources:** [longcat_video/pipeline_longcat_video.py:402-609]()

---

### generate_i2v()

Generates video frames from an input image and text prompt [longcat_video/pipeline_longcat_video.py:612-612]().

**Key Differences from T2V:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `image` | `PipelineImageInput` | **Required.** Input image for first frame conditioning [longcat_video/pipeline_longcat_video.py:615-615]() |
| `resolution` | `Literal["480p", "720p"]` | Target resolution (determines H×W via `get_bucket_config`) [longcat_video/pipeline_longcat_video.py:618-618]() |

**Conditioning Mechanism:**
- Input image is encoded via VAE and normalized [longcat_video/pipeline_longcat_video.py:756-764]().
- First latent frame is fixed to the conditioned latent [longcat_video/pipeline_longcat_video.py:788-788]().
- Timestep for first frame is set to 0 to preserve conditioning [longcat_video/pipeline_longcat_video.py:789-789]().

**Sources:** [longcat_video/pipeline_longcat_video.py:612-833]()

---

### generate_vc()

Generates video continuation from a source video with spatio-temporal conditioning and optional KV caching [longcat_video/pipeline_longcat_video.py:836-836]().

**Video Continuation Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `video` | `List[Image.Image]` | Required | Input video frames for conditioning [longcat_video/pipeline_longcat_video.py:839-839]() |
| `num_cond_frames` | `int` | `13` | Number of conditioning frames from input [longcat_video/pipeline_longcat_video.py:843-843]() |
| `use_kv_cache` | `bool` | `True` | Enable KV cache optimization for conditioning frames [longcat_video/pipeline_longcat_video.py:853-853]() |
| `enhance_hf` | `bool` | `True` | Enhanced high-frequency denoising schedule [longcat_video/pipeline_longcat_video.py:855-855]() |

**KV Cache Optimization:**
- If `use_kv_cache` is enabled, the pipeline computes and stores KV caches for conditioning frames [longcat_video/pipeline_longcat_video.py:1024-1025]().
- During denoising, the DiT model reuses these caches via `forward_with_kv_cache` [longcat_video/modules/attention.py:149-181]().

**Sources:** [longcat_video/pipeline_longcat_video.py:836-1094](), [longcat_video/modules/attention.py:149-181]()

---

### generate_refine()

Generates super-resolution video from low-resolution input with optional spatial-only or spatio-temporal refinement [longcat_video/pipeline_longcat_video.py:1097-1097]().

**Refinement Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `stage1_video` | `str \| np.ndarray` | Required | Low-resolution input video (480p) [longcat_video/pipeline_longcat_video.py:1101-1101]() |
| `t_thresh` | `float` | `0.5` | Noise injection threshold [longcat_video/pipeline_longcat_video.py:1111-1111]() |
| `spatial_refine_only` | `bool` | `False` | Upscale resolution only vs upscale + double FPS [longcat_video/pipeline_longcat_video.py:1112-1112]() |

**BSA Requirement:**
- Refinement requires Block Sparse Attention (BSA) enabled to handle high resolution [longcat_video/pipeline_longcat_video.py:1240-1250]().

**Sources:** [longcat_video/pipeline_longcat_video.py:1097-1337]()

---

## Supporting Methods

### encode_prompt()

Encodes text prompts into text encoder hidden states [longcat_video/pipeline_longcat_video.py:126-126]().

**Context Parallel Coordination:**
- In distributed mode, only rank 0 performs encoding [longcat_video/pipeline_longcat_video.py:493-493]().
- Results are broadcast to all CP ranks via `cp_broadcast()` [longcat_video/pipeline_longcat_video.py:508-524]().

**Sources:** [longcat_video/pipeline_longcat_video.py:126-189](), [longcat_video/context_parallel/context_parallel_util.py:84-89]()

---

### prepare_latents()

Initializes latent tensors for diffusion process with optional image/video conditioning [longcat_video/pipeline_longcat_video.py:215-215]().

**Latent Shape Calculation:**
- Temporal size: `(num_frames - 1) // vae_scale_factor_temporal + 1` [longcat_video/pipeline_longcat_video.py:237-237]().
- Spatial size: `height // 8` and `width // 8` [longcat_video/pipeline_longcat_video.py:239-239]().

**Sources:** [longcat_video/pipeline_longcat_video.py:215-283]()

---

## Utility Functions

### torch_gc()

Explicit CUDA memory management utility [longcat_video/pipeline_longcat_video.py:26-26]().

**Signature:**
```python
def torch_gc():
    torch.cuda.empty_cache()
    torch.cuda.ipc_collect()
```

**Sources:** [longcat_video/pipeline_longcat_video.py:26-29]()

---

### Context Parallel Utilities

The `context_parallel_util.py` module provides functions for distributed tensor processing.

**Key Functions:**
- `init_context_parallel()`: Initializes 2D device mesh (DP x CP) [longcat_video/context_parallel/context_parallel_util.py:13-37]().
- `split_tensor_in_cp_2d()`: Splits a tensor across spatial dimensions for CP ranks [longcat_video/context_parallel/context_parallel_util.py:91-121]().
- `GatherFunction2D`: Autograd function to gather spatially sharded tensors [longcat_video/context_parallel/context_parallel_util.py:142-173]().

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:1-213]()

---

For detailed subsection documentation, see:
- [LongCatVideoPipeline API](#10.1) - Complete method reference with examples
- [Attention Module API](#10.2) - Attention mechanism configuration
- [Context Parallel API](#10.3) - Multi-GPU tensor distribution utilities
- [Prompt Enhancer & Utilities](#10.4) - LLM-based prompt rewriting and UI details

---

