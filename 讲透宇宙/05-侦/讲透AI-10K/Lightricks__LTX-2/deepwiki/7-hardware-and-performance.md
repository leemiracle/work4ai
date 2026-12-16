<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · page 7 Hardware and Performance · fetched 2026-11-19 -->

# Hardware and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE-2](LICENSE-2)
- [LICENSE-2_x](LICENSE-2_x)
- [README.md](README.md)
- [packages/ltx-core/src/ltx_core/color/yuv.py](packages/ltx-core/src/ltx_core/color/yuv.py)
- [packages/ltx-core/src/ltx_core/devices.py](packages/ltx-core/src/ltx_core/devices.py)

</details>



This document provides comprehensive information about hardware requirements and performance characteristics for LTX-2 inference and training. It covers VRAM requirements, optimization strategies, and performance trade-offs across different pipelines and training modes, including new support for Blackwell GPUs and high-resolution DFR rendering.

For detailed configuration of specific training settings, see [Optimization Configuration](#5.3.4) and [Acceleration Configuration](#5.3.5). For inference-specific optimizations, see [Inference Optimization](#4.13). For memory troubleshooting during training, see [Memory Optimization](#5.6).

## Hardware Requirements Overview

LTX-2 is a large-scale audio-video foundation model with 22B parameters, requiring significant computational resources. Requirements vary based on pipeline selection, resolution, and optimization settings. The system supports general CUDA architectures, with specific optimizations for Hopper and Blackwell GPUs. For Apple Silicon users, the repository includes support for Apple's fused MPSGraph SDPA [packages/ltx-core/src/ltx_core/devices.py:23-39]().

For details, see [Hardware Requirements](#7.1).

### VRAM Requirements by Use Case

The following table shows approximate VRAM requirements for different inference pipelines. Note that **DFR** (Diffusion Fidelity Rendering) is now the recommended production path for high-quality video.

| Pipeline | Base VRAM | With FP8/NVFP4 | Notes |
|----------|-----------|----------------|-------|
| `DFRPipeline` | ~60GB+ | ~32GB | Production quality, detailing pass, temporal upscaling [README.md:66-88]() |
| `TI2VidTwoStagesPipeline` | ~40GB | ~24GB | Standard 2-stage with upsampling |
| `DistilledPipeline` | ~28GB | ~18GB | Fastest, fixed 8-step inference [README.md:64-64]() |
| `ICLoraPipeline` | ~28GB | ~18GB | Video-to-video transformations |

**Key Inference Optimizations:**
- **FP8 & NVFP4 Quantization**: The `--quantization fp8-cast` flag reduces VRAM by approximately 40%. Blackwell users can use `--quantization nvfp4-cast` for even greater efficiency [CHANGELOG.md:63-64]().
- **Offloading**: Users with limited VRAM can use `--offload cpu` or `--offload disk` to move model components out of active memory [README.md:62-62]().
- **Device Management**: The `devices.py` utility centralizes backend detection for CUDA, MPS, and CPU, including memory budget queries [packages/ltx-core/src/ltx_core/devices.py:83-140]().

Sources: [README.md:62-88](), [CHANGELOG.md:63-64](), [packages/ltx-core/src/ltx_core/devices.py:1-150]()

## Hardware Architecture and Memory Flow

The following diagram maps high-level hardware components to specific code entities within the LTX-2 architecture.

### Memory Allocation Map

```mermaid
graph TB
    subgraph "GPU Memory (VRAM)"
        subgraph "Transformer Stack"
            Transformer["LTXModel<br/>(BasicAVTransformerBlock)"]
        end
        
        subgraph "Text Conditioning"
            Gemma["GemmaTextEncoder<br/>(Gemma 4 12B)"]
        end
        
        subgraph "Latent Processors"
            VVAE["VideoVAE<br/>(NADiffusionDecoder)"]
            AVAE["AudioVAE<br/>(AudioEncoder/Decoder)"]
        end

        subgraph "Refinement"
            Upsampler["SpatialUpsampler<br/>(LatentUpsampler)"]
        end
    end
    
    subgraph "Memory Control Logic"
        QPolicy["QuantizationPolicy<br/>(fp8-cast, nvfp4-cast)"]
        Budget["activation_budget_bytes<br/>(Memory Planner)"]
    end
    
    QPolicy -.->|"Cast weights"| Transformer
    QPolicy -.->|"Cast weights"| Gemma
    Budget -.->|"Tile Sizing"| VVAE
```

Sources: [CHANGELOG.md:9-13](), [packages/ltx-core/src/ltx_core/devices.py:124-140](), [README.md:30-41]()

## Inference Performance Characteristics

Inference speed is primarily determined by the choice of pipeline and the number of denoising steps. The system leverages advanced attention kernels like FlashAttention 4 and specialized kernels for the Diffusion VAE.

For details, see [Inference Performance](#7.2).

### Pipeline Performance Comparison

```mermaid
graph LR
    subgraph "Inference Efficiency"
        DFR["DFRPipeline<br/>Detailing LoRA + Upscaling<br/>High Quality / Slow"]
        Standard["TI2VidTwoStagesPipeline<br/>EulerDiffusionStep<br/>Standard Quality / Medium"]
        Distilled["DistilledPipeline<br/>SimpleDenoiser<br/>Fast Quality / Fast"]
    end
    
    DFR --- Standard --- Distilled
```

**Optimized Attention and Quantization:**
LTX-2 supports multiple attention backends. For high-performance inference on Blackwell, `nvfp4_cpp` provides specialized quantization kernels [CHANGELOG.md:63-64](). The new `NADiffusionDecoder` (DiffVAE) supports `combined_compile` and `blackwell_dsl` optimization modes for faster video decoding [CHANGELOG.md:21-25]().

Sources: [CHANGELOG.md:21-25](), [CHANGELOG.md:63-64](), [README.md:66-88]()

## Training Performance Characteristics

Training performance depends on the distribution strategy (DDP vs FSDP), the use of `torch.compile`, and memory optimization techniques like gradient checkpointing.

For details, see [Training Performance](#7.3).

### Training Optimization Bridge

This diagram shows how training performance parameters in the configuration bridge to the underlying trainer implementation.

```mermaid
graph TD
    subgraph "Configuration Space (YAML)"
        AccelConfig["AccelerationConfig<br/>(mixed_precision, quantization)"]
        OptConfig["OptimizationConfig<br/>(batch_size, gradient_accumulation)"]
    end

    subgraph "Trainer Logic (Code)"
        Trainer["LtxvTrainer<br/>(training_loop)"]
        Sigma["SigmaBucketTracker<br/>(timestep sampling)"]
        Checkpointer["Gradient Checkpointing<br/>(torch.utils.checkpoint)"]
    end

    AccelConfig -->|"Sets DType"| Trainer
    OptConfig -->|"Drives throughput"| Trainer
    Trainer -->|"Memory reduction"| Checkpointer
    Trainer -->|"Flow Matching"| Sigma
```

**Distributed Scaling:**
- **DDP**: Recommended for LoRA training where the model fits on a single GPU.
- **FSDP**: Required for full fine-tuning to shard model parameters across multiple GPUs.
- **Multi-GPU DFR**: The `ltx_pipelines.dfr_mgpu` runner allows scaling high-quality inference across multiple GPUs using sequence parallelism [CHANGELOG.md:8-8]().

Sources: [CHANGELOG.md:8-8](), [README.md:47-49]()

## LTX-Kernels: Custom CUDA Extensions

The `ltx-kernels` package provides specialized CUDA/C++ extensions for high-performance operations that are not natively available in PyTorch.

For details, see [LTX-Kernels: Custom CUDA Extensions](#7.4).

### Performance Optimization Summary

| Optimization | Target | Impact | Code Pointer |
|--------------|--------|--------|--------------|
| `nvfp4-cast` | Blackwell Inference | Massive VRAM reduction | `nvfp4_cpp` [CHANGELOG.md:63-64]() |
| `fp8-cast` | Inference/Training | ~40% VRAM reduction | `QuantizationPolicy` |
| `Combined Compile` | Diffusion VAE | Faster decoding | `diffvae-optimization` [CHANGELOG.md:21-21]() |
| `Block Streaming` | Inference | Enables large models on small GPUs | `StreamingModelBuilder` |
| `GPU RGB→YUV` | Video Encoding | Bypasses CPU bottlenecks | `ltx_core.color.yuv` [packages/ltx-core/src/ltx_core/color/yuv.py:1-6]() |

Sources: [CHANGELOG.md:21-64](), [packages/ltx-core/src/ltx_core/color/yuv.py:1-6](), [packages/ltx-core/src/ltx_core/devices.py:141-150]()

---

