<!-- source: DeepWiki mcp.deepwiki.com · repo lllyasviel/FramePack · page 6 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffusers_helper/models/hunyuan_video_packed.py](diffusers_helper/models/hunyuan_video_packed.py)

</details>



This page explores advanced features and optimizations in the FramePack video generation system. We cover specialized techniques that enhance performance, memory efficiency, and generation quality. For basic usage information, see [Usage Guide](#4), and for core component details, see [Core Components](#5).

## TeaCache Optimization

TeaCache is a sophisticated optimization system that skips redundant computation during diffusion sampling by tracking input changes and reusing previous transformer block outputs when changes are minimal.

### TeaCache Implementation Architecture

The TeaCache system monitors the relative L1 distance between consecutive transformer inputs and decides whether to skip computation based on accumulated change thresholds:

```mermaid
flowchart TD
    Start["initialize_teacache()"] --> Setup["Setup Parameters:
    • rel_l1_thresh: 0.15
    • num_steps: 25
    • teacache_rescale_func: Polynomial"]
    
    Setup --> ProcessStep["Process Diffusion Step"]
    ProcessStep --> GetInput["modulated_inp = norm1(hidden_states, temb)"]
    
    GetInput --> FirstOrLast{"cnt == 0 or cnt == num_steps-1?"}
    FirstOrLast -->|"Yes"| ForceCalc["should_calc = True"]
    FirstOrLast -->|"No"| CalcDiff["curr_rel_l1 = |curr - prev| / |prev|"]
    
    CalcDiff --> Rescale["Apply teacache_rescale_func(curr_rel_l1)"]
    Rescale --> Accumulate["accumulated_rel_l1_distance += rescaled"]
    Accumulate --> ThreshCheck{"accumulated >= rel_l1_thresh?"}
    
    ThreshCheck -->|"Yes"| ForceCalc
    ThreshCheck -->|"No"| SkipCalc["should_calc = False"]
    
    ForceCalc --> FullCompute["Run Full Transformer Blocks"]
    SkipCalc --> ReuseOutput["hidden_states += previous_residual"]
    
    FullCompute --> StoreResidual["previous_residual = output - input"]
    ReuseOutput --> NextStep["Continue to next step"]
    StoreResidual --> NextStep
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:822-995]()

### TeaCache Configuration Parameters

The TeaCache system uses several key parameters that control its behavior:

| Parameter | Variable | Default | Purpose |
|-----------|----------|---------|---------|
| Threshold | `rel_l1_thresh` | 0.15 | Accumulated change threshold for triggering computation |
| Steps | `num_steps` | 25 | Total diffusion steps for the current generation |
| Rescale Function | `teacache_rescale_func` | Polynomial | Maps raw L1 distance to accumulated distance |

The polynomial rescale function is defined as:
```
teacache_rescale_func = np.poly1d([7.33226126e+02, -4.01131952e+02, 
                                  6.75869174e+01, -3.14987800e+00, 
                                  9.61237896e-02])
```

This function calibrates the raw relative L1 distance to better predict when computation can be safely skipped.

Sources: [diffusers_helper/models/hunyuan_video_packed.py:822-830]()

## Attention Mechanisms and Backends

FramePack supports multiple attention backends for optimal performance across different hardware configurations. The system automatically detects available backends and selects the most appropriate one.

### Attention Backend Detection

The system detects and configures available attention backends at startup:

```mermaid
flowchart TD
    Start["Import Time"] --> DetectNative["Detect Native PyTorch Backends"]
    DetectNative --> CheckFlash["torch.backends.cuda.flash_sdp_enabled()"]
    DetectNative --> CheckMath["torch.backends.cuda.math_sdp_enabled()"]
    DetectNative --> CheckMemEff["torch.backends.cuda.mem_efficient_sdp_enabled()"]
    DetectNative --> CheckCuDNN["torch.backends.cuda.cudnn_sdp_enabled()"]
    
    CheckFlash --> TryXformers["Try Import xformers"]
    CheckMath --> TryXformers
    CheckMemEff --> TryXformers
    CheckCuDNN --> TryXformers
    
    TryXformers --> TryFlashAttn["Try Import flash_attn"]
    TryFlashAttn --> TrySageAttn["Try Import sageattention"]
    
    TrySageAttn --> PrintEnabled["Print Enabled Backends"]
    PrintEnabled --> ConfigureProcessors["Configure Attention Processors"]
```

| Backend | Function | Priority | Use Case |
|---------|----------|----------|----------|
| SageAttention | `sageattn` / `sageattn_varlen` | Highest | Best overall performance |
| Flash Attention | `flash_attn_func` / `flash_attn_varlen_func` | High | Modern GPU optimization |
| xformers | `memory_efficient_attention` | Medium | Memory efficiency |
| PyTorch Native | `scaled_dot_product_attention` | Fallback | Universal compatibility |

Sources: [diffusers_helper/models/hunyuan_video_packed.py:21-58]()

### Attention Processor Architecture

FramePack implements specialized attention processors for different transformer block types:

```mermaid
flowchart LR
    subgraph "HunyuanAttnProcessorFlashAttnDouble"
        A1["hidden_states"] --> B1["to_q, to_k, to_v"]
        A2["encoder_hidden_states"] --> B2["add_q_proj, add_k_proj, add_v_proj"]
        B1 --> C1["norm_q, norm_k"]
        B2 --> C2["norm_added_q, norm_added_k"]
        C1 --> D1["apply_rotary_emb_transposed"]
        C2 --> D1
        D1 --> E1["torch.cat([query, encoder_query])"]
        E1 --> F1["attn_varlen_func"]
        F1 --> G1["to_out, to_add_out"]
    end
    
    subgraph "HunyuanAttnProcessorFlashAttnSingle"
        A3["torch.cat([hidden_states, encoder_hidden_states])"] --> B3["to_q, to_k, to_v"]
        B3 --> C3["norm_q, norm_k"]
        C3 --> D3["apply_rotary_emb_transposed (image part only)"]
        D3 --> E3["attn_varlen_func"]
        E3 --> F3["Split back to hidden_states, encoder_hidden_states"]
    end
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:143-217]()

## Memory Management Strategies

FramePack implements sophisticated memory management through gradient checkpointing and dynamic model component handling.

### Gradient Checkpointing System

The transformer model implements gradient checkpointing to reduce memory usage during training and inference:

```mermaid
flowchart TD
    Start["Forward Pass"] --> CheckFlag{"use_gradient_checkpointing?"}
    
    CheckFlag -->|"True"| GradCheck["torch.utils.checkpoint.checkpoint()"]
    CheckFlag -->|"False"| Direct["Direct Function Call"]
    
    GradCheck --> Params["Parameters:
    • use_reentrant=False
    • Automatic differentiation
    • Memory trade-off for computation"]
    
    Direct --> NoOverhead["No Computational Overhead"]
    
    Params --> MemorySaved["Memory Usage Reduced"]
    NoOverhead --> MemorySaved
    MemorySaved --> Continue["Continue Forward Pass"]
```

The system applies gradient checkpointing to all major components:
- `x_embedder.proj` (patch embedding)
- `clean_x_embedder` operations
- `time_text_embed` 
- `context_embedder`
- `image_projection`
- All transformer blocks
- `norm_out` and `proj_out`

Sources: [diffusers_helper/models/hunyuan_video_packed.py:814-838](), [diffusers_helper/models/hunyuan_video_packed.py:846-1026]()

## Rotary Position Embeddings

FramePack implements 3D rotary position embeddings (`HunyuanVideoRotaryPosEmbed`) to encode spatiotemporal relationships in video data.

### RoPE Architecture

The rotary position embedding system handles temporal, height, and width dimensions separately:

```mermaid
flowchart TD
    Start["HunyuanVideoRotaryPosEmbed"] --> InitParams["Initialize Parameters:
    • rope_dim: (DT, DY, DX) = (16, 56, 56)
    • theta: 256.0"]
    
    InitParams --> CreateMesh["torch.meshgrid(frame_indices, height, width)"]
    CreateMesh --> GetFreq["get_frequency() for each dimension"]
    
    GetFreq --> FreqT["Temporal Frequencies: FCT, FST"]
    GetFreq --> FreqY["Height Frequencies: FCY, FSY"]
    GetFreq --> FreqX["Width Frequencies: FCX, FSX"]
    
    FreqT --> Concat["torch.cat([FCT, FCY, FCX, FST, FSY, FSX])"]
    FreqY --> Concat
    FreqX --> Concat
    
    Concat --> ApplyRotary["apply_rotary_emb_transposed()"]
    ApplyRotary --> Output["Rotary Embedded Features"]
```

The frequency calculation follows the standard RoPE formula:
```
freqs = 1.0 / (theta ** (torch.arange(0, dim, 2) / dim))
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:425-461]()

### Rotary Embedding Application

The rotary embeddings are applied differently for image and text tokens:

```mermaid
flowchart LR
    subgraph "Image Tokens"
        A1["query[:, :-txt_length]"] --> B1["apply_rotary_emb_transposed"]
        A2["key[:, :-txt_length]"] --> B2["apply_rotary_emb_transposed"]
        B1 --> C1["Spatiotemporally Encoded Query"]
        B2 --> C2["Spatiotemporally Encoded Key"]
    end
    
    subgraph "Text Tokens"
        A3["query[:, -txt_length:]"] --> B3["No Rotary Embedding"]
        A4["key[:, -txt_length:]"] --> B4["No Rotary Embedding"]
        B3 --> C3["Original Text Query"]
        B4 --> C4["Original Text Key"]
    end
    
    C1 --> D["torch.cat([image_tokens, text_tokens])"]
    C2 --> D
    C3 --> D
    C4 --> D
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:99-105](), [diffusers_helper/models/hunyuan_video_packed.py:208-209]()

## Multi-Scale Patch Embedding

FramePack supports multi-scale patch embedding through the `HunyuanVideoPatchEmbedForCleanLatents` system, enabling efficient processing of different temporal and spatial resolutions.

### Multi-Scale Embedding Architecture

The clean latent embedder provides three different patch sizes for hierarchical processing:

```mermaid
flowchart TD
    Start["HunyuanVideoPatchEmbedForCleanLatents"] --> Init["Initialize Conv3D Layers:
    • proj: (1,2,2) stride (1,2,2)
    • proj_2x: (2,4,4) stride (2,4,4)  
    • proj_4x: (4,8,8) stride (4,8,8)"]
    
    Init --> Process1x["Process 1x Resolution"]
    Init --> Process2x["Process 2x Downsampled"]
    Init --> Process4x["Process 4x Downsampled"]
    
    Process1x --> Embed1x["16 → inner_dim channels"]
    Process2x --> Pad2x["pad_for_3d_conv(clean_latents_2x, (2,4,4))"]
    Process4x --> Pad4x["pad_for_3d_conv(clean_latents_4x, (4,8,8))"]
    
    Pad2x --> Embed2x["16 → inner_dim channels"]
    Pad4x --> Embed4x["16 → inner_dim channels"]
    
    Embed1x --> Concat["torch.cat() multi-scale features"]
    Embed2x --> Concat
    Embed4x --> Concat
    
    Concat --> RoPE["Apply corresponding RoPE"]
    RoPE --> Output["Multi-scale embedded features"]
```

### Weight Initialization Strategy

The multi-scale embedders initialize from a base layer using einops operations:

```python
# 2x embedder weights
proj_2x.weight = einops.repeat(base_weight, 'b c t h w -> b c (t tk) (h hk) (w wk)', 
                               tk=2, hk=2, wk=2) / 8.0

# 4x embedder weights  
proj_4x.weight = einops.repeat(base_weight, 'b c t h w -> b c (t tk) (h hk) (w wk)', 
                               tk=4, hk=4, wk=4) / 64.0
```

The scaling factors (1/8 and 1/64) normalize for the increased receptive field size.

Sources: [diffusers_helper/models/hunyuan_video_packed.py:700-725](), [diffusers_helper/models/hunyuan_video_packed.py:868-894]()

## Transformer Block Architecture

FramePack implements a dual-stream transformer architecture with separate processing paths for different phases of video generation.

### Dual-Stream vs Single-Stream Processing

The transformer uses two distinct block types for different processing phases:

```mermaid
flowchart TD
    Start["Input Processing"] --> DualStream["HunyuanVideoTransformerBlock (num_layers=20)"]
    DualStream --> SingleStream["HunyuanVideoSingleTransformerBlock (num_single_layers=40)"]
    
    subgraph "Dual-Stream Processing"
        DS1["hidden_states"] --> DS2["AdaLayerNormZero"]
        DS3["encoder_hidden_states"] --> DS4["AdaLayerNormZero"]
        DS2 --> DS5["HunyuanAttnProcessorFlashAttnDouble"]
        DS4 --> DS5
        DS5 --> DS6["Separate FF networks"]
        DS6 --> DS7["Separate residual connections"]
    end
    
    subgraph "Single-Stream Processing"
        SS1["torch.cat([hidden_states, encoder_hidden_states])"] --> SS2["AdaLayerNormZeroSingle"]
        SS2 --> SS3["HunyuanAttnProcessorFlashAttnSingle"]
        SS2 --> SS4["proj_mlp + act_mlp"]
        SS3 --> SS5["torch.cat([attn_output, mlp_output])"]
        SS4 --> SS5
        SS5 --> SS6["proj_out + gate modulation"]
    end
    
    SingleStream --> Output["Final Output"]
```

### Adaptive Layer Normalization

The transformer blocks use adaptive normalization that modulates the layer norm based on timestep embeddings:

```mermaid
flowchart LR
    subgraph "AdaLayerNormZero"
        A1["temb"] --> B1["SiLU()"]
        B1 --> C1["Linear(embedding_dim, 6 * embedding_dim)"]
        C1 --> D1["chunk(6): shift_msa, scale_msa, gate_msa, shift_mlp, scale_mlp, gate_mlp"]
        
        A2["x"] --> B2["LayerNorm(elementwise_affine=False)"]
        B2 --> C2["x * (1 + scale_msa) + shift_msa"]
        
        D1 --> E1["Return: normalized_x, gate_msa, shift_mlp, scale_mlp, gate_mlp"]
        C2 --> E1
    end
    
    subgraph "AdaLayerNormZeroSingle"
        A3["temb"] --> B3["SiLU()"]
        B3 --> C3["Linear(embedding_dim, 3 * embedding_dim)"]
        C3 --> D3["chunk(3): shift_msa, scale_msa, gate_msa"]
        
        A4["x"] --> B4["LayerNorm(elementwise_affine=False)"]
        B4 --> C4["x * (1 + scale_msa) + shift_msa"]
        
        D3 --> E3["Return: normalized_x, gate_msa"]
        C4 --> E3
    end
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:463-506](), [diffusers_helper/models/hunyuan_video_packed.py:534-606](), [diffusers_helper/models/hunyuan_video_packed.py:608-681]()

## Advanced Input Processing

FramePack's `process_input_hidden_states` method handles complex multi-resolution input processing with sophisticated indexing and RoPE application.

### Multi-Resolution Input Flow

The input processing system manages multiple scales of latent representations:

```mermaid
flowchart TD
    Start["process_input_hidden_states()"] --> MainEmbed["self.x_embedder.proj(latents)"]
    MainEmbed --> SetIndices["Set latent_indices if None"]
    SetIndices --> FlattenRope["Flatten & create RoPE freqs"]
    
    FlattenRope --> CheckClean{"clean_latents != None?"}
    CheckClean -->|"Yes"| CleanEmbed["self.clean_x_embedder.proj(clean_latents)"]
    CheckClean -->|"No"| Check2x{"clean_latents_2x != None?"}
    
    CleanEmbed --> ConcatClean["torch.cat([clean_latents, hidden_states])"]
    ConcatClean --> Check2x
    
    Check2x -->|"Yes"| Pad2x["pad_for_3d_conv(clean_latents_2x, (2,4,4))"]
    Check2x -->|"No"| Check4x{"clean_latents_4x != None?"}
    
    Pad2x --> Embed2x["self.clean_x_embedder.proj_2x(clean_latents_2x)"]
    Embed2x --> Downsample2x["center_down_sample_3d(rope_freqs, (2,2,2))"]
    Downsample2x --> Concat2x["torch.cat([clean_latents_2x, hidden_states])"]
    Concat2x --> Check4x
    
    Check4x -->|"Yes"| Pad4x["pad_for_3d_conv(clean_latents_4x, (4,8,8))"]
    Check4x -->|"No"| Return["Return hidden_states, rope_freqs"]
    
    Pad4x --> Embed4x["self.clean_x_embedder.proj_4x(clean_latents_4x)"]
    Embed4x --> Downsample4x["center_down_sample_3d(rope_freqs, (4,4,4))"]
    Downsample4x --> Concat4x["torch.cat([clean_latents_4x, hidden_states])"]
    Concat4x --> Return
```

### Variable-Length Attention Masking

For batch processing with variable sequence lengths, FramePack implements sophisticated attention masking:

```mermaid
flowchart TD
    Start["Attention Masking"] --> CheckBatch{"batch_size == 1?"}
    
    CheckBatch -->|"Yes"| SimpleMask["Simple cropping:
    • text_len = encoder_attention_mask.sum()
    • encoder_hidden_states = encoder_hidden_states[:, :text_len]
    • attention_mask = None"]
    
    CheckBatch -->|"No"| VarLen["Variable-length processing:
    • cu_seqlens_q = get_cu_seqlens()
    • cu_seqlens_kv = cu_seqlens_q
    • max_seqlen_q/kv = img_seq_len + txt_seq_len"]
    
    SimpleMask --> Process["Process with standard attention"]
    VarLen --> ProcessVarLen["Process with attn_varlen_func()"]
    
    ProcessVarLen --> Explanation["cu_seqlens format:
    [0, s1, max_len, s2, 2*max_len, ...]
    where si = text_len[i] + img_len"]
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:839-896](), [diffusers_helper/models/hunyuan_video_packed.py:933-948](), [diffusers_helper/models/hunyuan_video_packed.py:82-96]()

## Advanced Customization Options

FramePack offers several advanced customization options that aren't exposed in the standard UI but can be modified for specific use cases.

### Transformer Quality Settings

The transformer model can be configured for higher quality output:

```python
transformer.high_quality_fp32_output_for_inference = True
```

This setting ensures that the model outputs in FP32 precision for maximum quality, regardless of the internal computation precision.

Sources: [demo_gradio.py:70-71]()

### Alternative Attention Mechanisms

While PyTorch's native attention is used by default, FramePack supports several alternative attention mechanisms:

| Attention Mechanism | Pros | Cons |
|---------------------|------|------|
| PyTorch Attention | Default, no additional dependencies | Slower than alternatives |
| xformers | Faster, memory efficient | May need compilation |
| flash-attn | Very fast for newer GPUs | Requires specific hardware |
| sage-attention | Good balance of speed/memory | May affect results slightly |

As noted in the README, alternative attention mechanisms may influence results, though typically minimally.

Sources: [README.md:66-72]()

### Frame Section Control

The `latent_window_size` parameter controls how many frames are generated in each section:

```python
latent_window_size = gr.Slider(label="Latent Window Size", minimum=1, maximum=33, value=9, step=1, visible=False)
```

While hidden in the UI (visible=False), this parameter could be exposed for advanced users who want to control the generation section size.

Sources: [demo_gradio.py:379]()

## Conclusion

FramePack's advanced features like TeaCache, dynamic model swapping, and context compression make it possible to generate long videos efficiently even on consumer hardware. Understanding these advanced topics allows users to optimize the generation process for their specific needs, balancing speed, quality, and memory usage.

For guidance on everyday usage, see the [Usage Guide](#4), and for information about the core components that make up the system, see [Core Components](#5).

---

