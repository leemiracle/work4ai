<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/HunyuanVideo · page 5 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyvideo/inference.py](hyvideo/inference.py)
- [hyvideo/modules/fp8_optimization.py](hyvideo/modules/fp8_optimization.py)
- [scripts/run_sample_video_fp8.sh](scripts/run_sample_video_fp8.sh)

</details>



This page documents the advanced optimization features available in HunyuanVideo that help manage its substantial memory and computational requirements. These techniques are essential for practical deployment, especially when generating high-resolution videos or when operating with limited GPU resources.

For basic usage instructions, please refer to the [Basic Usage](#4) page.

## FP8 Quantization

FP8 quantization reduces model memory requirements by converting 32-bit floating-point weights to 8-bit floating-point representation (specifically E4M3 format with 4 exponent bits, 3 mantissa bits, and 1 sign bit).

### Implementation Architecture

**FP8 Quantization Pipeline**

```mermaid
graph TD
    subgraph "Weight Preparation"
        FP32["FP32 Model Weights"] --> MaxCalc["get_fp_maxval(bits=8, mantissa_bit=3)"]
        MaxCalc --> MaxVal["maxval calculation"]
        FP32 --> Scale["torch.max(abs(weight)) / maxval"]
        Scale --> QuantFunc["quantize_to_fp8()"]
        FP32 --> QuantFunc
        QuantFunc --> FP8Weight["torch.float8_e4m3fn weights"]
        QuantFunc --> ScaleMap["Scale factors"]
    end
    
    subgraph "Model Conversion: convert_fp8_linear()"
        Model["HYVideoDiffusionTransformer"] --> FindLayers["Iterate nn.Linear layers"]
        FindLayers --> FilterLayers["Filter: double_blocks + single_blocks"]
        FilterLayers --> ConvertWeight["weight.to(torch.float8_e4m3fn)"]
        ScaleMap --> AttachScale["setattr(layer, 'fp8_scale', scale)"]
        ConvertWeight --> AttachScale
        AttachScale --> OverrideForward["Override layer.forward()"]
        OverrideForward --> CustomForward["fp8_linear_forward()"]
    end
    
    subgraph "Inference: fp8_linear_forward()"
        Input["input tensor"] --> Dequant["fp8_activation_dequant()"]
        FP8Weight --> Dequant
        AttachScale --> Dequant
        Dequant --> FP32Compute["F.linear(input, dequant_weight)"]
        FP32Compute --> Output["output tensor"]
    end
```

The implementation in [hyvideo/modules/fp8_optimization.py:1-103]() follows this quantization approach:

1. **Weight Quantization**: The `quantize_to_fp8` function converts FP32 weights to E4M3 format (4 exponent bits, 3 mantissa bits, 1 sign bit), calculating per-tensor scale factors based on maximum absolute values.

2. **Scale Factor Storage**: The `convert_fp8_linear` function loads scale factors from `{model_name}_fp8_map.pt` and attaches them to each layer as the `fp8_scale` attribute.

3. **Forward Pass Override**: Linear layers in `double_blocks` and `single_blocks` have their `forward()` method replaced with `fp8_linear_forward`, which dequantizes weights to the original dtype before computation, maintaining numerical accuracy while saving memory.

Key function in [hyvideo/inference.py:200-201]():
```python
if args.use_fp8:
    convert_fp8_linear(model, args.dit_weight, original_dtype=PRECISION_TO_TYPE[args.precision])
```

### Benefits and Usage

Using FP8 quantization reduces memory requirements by approximately 10GB compared to full precision, making it possible to generate higher-resolution videos on memory-constrained GPUs.

To use FP8 quantization:

1. Download the FP8 weights and scale map:
   - Model weights: `hunyuan-video-t2v-720p/transformers/mp_rank_00_model_states_fp8.pt`
   - Scale map: `hunyuan-video-t2v-720p/transformers/mp_rank_00_model_states_fp8_map.pt`

2. Use the `--use-fp8` flag and specify the weights path:

```bash
python3 sample_video.py \
    --dit-weight /path/to/mp_rank_00_model_states_fp8.pt \
    --video-size 720 1280 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass." \
    --flow-reverse \
    --use-cpu-offload \
    --use-fp8 \
    --save-path ./results
```

Sources: [hyvideo/modules/fp8_optimization.py:1-103](), [scripts/run_sample_video_fp8.sh:1-18](), [README.md:445-469]()

## Multi-GPU Inference with xDiT

HunyuanVideo leverages xDiT (a Scalable Inference Engine for Diffusion Transformers) to distribute inference workloads across multiple GPUs, significantly reducing generation time and per-GPU memory requirements.

### Implementation Architecture

**Parallel Transformer Integration via parallelize_transformer()**

```mermaid
graph TD
    subgraph "Initialization: Inference.from_pretrained()"
        ArgsCheck["args.ulysses_degree > 1 or args.ring_degree > 1"] --> InitDist["dist.init_process_group('nccl')"]
        InitDist --> XDiTInit["init_distributed_environment()"]
        XDiTInit --> ModelPar["initialize_model_parallel(sequence_parallel_degree, ring_degree, ulysses_degree)"]
        ModelPar --> LoadModel["Load HYVideoDiffusionTransformer"]
    end
    
    subgraph "Transformer Parallelization: parallelize_transformer()"
        Pipeline["HunyuanVideoPipeline"] --> GetTrans["pipeline.transformer"]
        GetTrans --> OrigForward["Save original_forward()"]
        OrigForward --> NewForward["Define new_forward()"]
        
        NewForward --> SplitInput["torch.chunk(x, get_sequence_parallel_world_size())"]
        NewForward --> SplitFreqs["Split freqs_cos, freqs_sin by rank"]
        NewForward --> InjectAttn["Inject xFuserLongContextAttention"]
        
        SplitInput --> RankData["Data for get_sequence_parallel_rank()"]
        SplitFreqs --> RankData
        InjectAttn --> BlockLoop["for block in double_blocks + single_blocks"]
        BlockLoop --> SetAttn["block.hybrid_seq_parallel_attn = xFuserLongContextAttention()"]
        
        SetAttn --> CallOrig["Call original_forward()"]
        CallOrig --> Gather["get_sp_group().all_gather(sample)"]
        Gather --> Return["Return gathered output"]
    end
    
    subgraph "Sequence Splitting Strategy"
        SplitDim["Determine split_dim"] --> CheckH["x.shape[-2] // 2 % world_size == 0"]
        CheckH -->|Yes| SplitH["split_dim = -2 (height)"]
        CheckH -->|No| CheckW["x.shape[-1] // 2 % world_size == 0"]
        CheckW -->|Yes| SplitW["split_dim = -1 (width)"]
        CheckW -->|No| Error["ValueError"]
    end
    
    subgraph "xDiT Parameters"
        UlyssesDeg["--ulysses-degree N"] --> SeqPar["Sequence dimension split"]
        RingDeg["--ring-degree M"] --> AttPar["Attention compute split"]
        SeqPar --> WorldSize["world_size = N × M"]
        AttPar --> WorldSize
    end
```

The multi-GPU implementation in [hyvideo/inference.py:40-105]() centers on the `parallelize_transformer` function:

1. **Distributed Initialization** [hyvideo/inference.py:156-176](): When `ulysses_degree > 1` or `ring_degree > 1`, the code initializes NCCL distributed backend and calls xDiT's `initialize_model_parallel` to set up the sequence parallel groups.

2. **Transformer Wrapping** [hyvideo/inference.py:40-105](): The `parallelize_transformer` function wraps the transformer's forward pass:
   - Splits input tensors `x`, `freqs_cos`, and `freqs_sin` across GPUs based on height or width
   - Injects `xFuserLongContextAttention` into each transformer block
   - Gathers outputs from all GPUs after computation

3. **Parameter Constraints**: The product `ulysses_degree × ring_degree` must equal the total number of GPUs, and the spatial dimensions must be evenly divisible by the world size.

Key call site in [hyvideo/inference.py:408-409]():
```python
if self.parallel_args['ulysses_degree'] > 1 or self.parallel_args['ring_degree'] > 1:
    parallelize_transformer(self.pipeline)
```

### Supported Configurations

HunyuanVideo's multi-GPU inference supports specific combinations of resolution, parallelism degrees, and GPU counts. Common configurations include:

| Resolution | Video Length | Parallelism Config (ulysses×ring) | Total GPUs |
|------------|--------------|-----------------------------------|------------|
| 720p/1280p | 129 frames   | 8×1, 4×2, 2×4, 1×8                | 8          |
| 720p/1280p | 129 frames   | 4×1, 2×2, 1×4                     | 4          |
| 720p/1280p | 129 frames   | 2×1, 1×2                          | 2          |
| 544p/960p  | 129 frames   | 6×1, 3×2, 2×3, 1×6                | 6          |
| 544p/960p  | 129 frames   | 4×1, 2×2, 1×4                     | 4          |

### Performance Benefits

Multi-GPU inference provides substantial speedups:

| GPU Count | Latency (sec) | Speedup |
|-----------|---------------|---------|
| 1         | 1904.08       | 1.00×   |
| 2         | 934.09        | 2.04×   |
| 4         | 514.08        | 3.70×   |
| 8         | 337.58        | 5.64×   |

*Measured for 1280×720 resolution, 129 frames, 50 steps*

### Usage

To use multi-GPU inference:

1. Use `torchrun` to launch the distributed process:

```bash
torchrun --nproc_per_node=8 sample_video.py \
    --video-size 720 1280 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass." \
    --flow-reverse \
    --seed 42 \
    --ulysses-degree 8 \
    --ring-degree 1 \
    --save-path ./results
```

When selecting parallelism parameters, ensure that `ulysses_degree × ring_degree = number of GPUs`.

Sources: [scripts/run_sample_video_multigpu.sh:1-47](), [README.md:360-439]()

## Memory Optimization Techniques

HunyuanVideo implements several techniques to manage its substantial memory requirements (60GB for 720p, 45GB for 540p resolution).

```mermaid
graph TD
    subgraph "Memory Optimization Strategy"
        Challenge["Memory Requirements:\n720p: ~60GB\n540p: ~45GB"]
        
        Challenge --> FP8["FP8 Quantization\n(--use-fp8)"]
        Challenge --> CPUOffload["CPU Offloading\n(--use-cpu-offload)"]
        Challenge --> MultiGPU["Multi-GPU Inference\n(torchrun with --ulysses-degree, --ring-degree)"]
        Challenge --> VAETiling["VAE Tiling\n(automatic)"]
        
        FP8 --> MemReduction["~10GB Memory Reduction"]
        CPUOffload --> ReducedGPU["Reduced Peak GPU Memory"]
        MultiGPU --> DistMem["Distributed Memory Usage\n(~60GB / N GPUs)"]
        VAETiling --> EffVAE["Efficient VAE Processing"]
        
        MemReduction --> HiRes["Higher Resolution Support"]
        ReducedGPU --> HiRes
        DistMem --> HiRes
        EffVAE --> HiRes
    end
```

### CPU Offloading

**Implementation via Sequential CPU Offload**

```mermaid
graph LR
    subgraph "Model Loading"
        LoadVAE["VAE: device='cpu' if use_cpu_offload"] 
        LoadTextEnc["Text Encoders: device='cpu' if use_cpu_offload"]
        LoadTrans["Transformer: device='cuda'"]
    end
    
    subgraph "Pipeline Setup"
        CheckOffload["if use_cpu_offload"] --> EnableSeq["pipeline.enable_sequential_cpu_offload()"]
        CheckOffload -->|False| ToDevice["pipeline.to(device)"]
    end
    
    subgraph "Inference Execution"
        Forward["Forward pass"] --> MoveGPU["Move active module to GPU"]
        MoveGPU --> Compute["Compute"]
        Compute --> MoveCPU["Move inactive modules to CPU"]
        MoveCPU --> NextLayer["Next layer"]
    end
```

CPU offloading is enabled via `--use-cpu-offload` and implemented in [hyvideo/inference.py:443-446]():

```python
if self.use_cpu_offload:
    pipeline.enable_sequential_cpu_offload()
else:
    pipeline = pipeline.to(device)
```

During model initialization [hyvideo/inference.py:208-213, 252-253, 263](), the VAE and text encoders are loaded on CPU when offloading is enabled:
- VAE: `device=device if not args.use_cpu_offload else "cpu"`
- Text encoders: `device=device if not args.use_cpu_offload else "cpu"`

The `enable_sequential_cpu_offload()` method dynamically moves model components between CPU and GPU memory during inference, keeping only the actively computing module on GPU.

### VAE Tiling

**Spatial and Temporal Tiling Configuration**

```mermaid
graph TD
    subgraph "Tiling Parameters"
        EnableTiling["--vae-tiling flag"] --> TilingEnabled["enable_tiling=True"]
        TilingEnabled --> SpatialParams["Spatial tiling parameters"]
        TilingEnabled --> TemporalParams["Temporal tiling parameters"]
        
        SpatialParams --> TileSizeMin["tile_sample_min_size"]
        SpatialParams --> BlendH["blend_h (horizontal blend)"]
        SpatialParams --> BlendV["blend_v (vertical blend)"]
        
        TemporalParams --> TileTempSize["tile_sample_min_tsize"]
        TemporalParams --> BlendT["blend_t (temporal blend)"]
        
        TileSizeMin --> Overlap["tile_overlap_factor"]
        BlendH --> Overlap
        BlendV --> Overlap
        BlendT --> Overlap
    end
    
    subgraph "Decode Process"
        Latent["Latent representation"] --> CheckTiling["if enable_tiling"]
        CheckTiling -->|True| TiledDecode["Process in overlapping tiles"]
        CheckTiling -->|False| StandardDecode["Standard decode"]
        
        TiledDecode --> BlendTiles["Blend overlapping regions"]
        BlendTiles --> Reconstructed["Full-resolution video"]
    end
```

VAE tiling is controlled by the `--vae-tiling` flag and passed to the pipeline in [hyvideo/inference.py:665]():

```python
enable_tiling=self.args.vae_tiling
```

The tiling mechanism processes latent representations in smaller spatial and temporal chunks with overlapping boundaries. Overlapping regions are blended to eliminate visible seams, enabling VAE decoding of high-resolution videos without exceeding memory limits.

Configuration in VAE implementation:
- `tile_sample_min_size`: Minimum spatial tile size
- `tile_sample_min_tsize`: Minimum temporal tile size  
- `tile_overlap_factor`: Controls overlap between adjacent tiles
- `blend_h`, `blend_v`, `blend_t`: Blending weights for smooth reconstruction

### Combining Optimizations

For maximum efficiency, these techniques can be combined:

```bash
# Example combining all memory optimization techniques
torchrun --nproc_per_node=4 sample_video.py \
    --dit-weight /path/to/mp_rank_00_model_states_fp8.pt \
    --video-size 720 1280 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass." \
    --flow-reverse \
    --use-cpu-offload \
    --use-fp8 \
    --ulysses-degree 4 \
    --ring-degree 1 \
    --save-path ./results
```

This combination enables generation of high-resolution videos even on systems with limited individual GPU memory.

### Memory Requirement Summary

| Resolution | Default Memory | With FP8 | With FP8 + 8 GPUs |
|------------|---------------|----------|-------------------|
| 720p       | ~60GB         | ~50GB    | ~6-7GB per GPU    |
| 540p       | ~45GB         | ~35GB    | ~4-5GB per GPU    |

Sources: [README.md:219-232](), [README.md:354-356]()

---

