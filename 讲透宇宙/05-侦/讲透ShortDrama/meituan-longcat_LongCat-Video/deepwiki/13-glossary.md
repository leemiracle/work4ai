<!-- source: DeepWiki mcp.deepwiki.com · repo meituan-longcat/LongCat-Video · page 13 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- longcat_video/context_parallel/context_parallel_util.py
- longcat_video/modules/attention.py
- longcat_video/modules/avatar/attention.py
- longcat_video/modules/lora_utils.py
- longcat_video/modules/quantization.py
- longcat_video/pipeline_longcat_video.py

</details>



This glossary defines technical terms, domain-specific jargon, and core architectural concepts used throughout the LongCat-Video codebase. It is intended to help onboarding engineers navigate the system's logic and implementation.

## Domain Concepts & Jargon

| Term | Definition | Code Reference |
|:---|:---|:---|
| **T2V** | Text-to-Video generation. | [longcat_video/pipeline_longcat_video.py:61]() |
| **I2V** | Image-to-Video generation, where an initial frame conditions the video. | [longcat_video/pipeline_longcat_video.py:32]() |
| **VC** | Video Continuation. Generating subsequent frames based on a prompt and a prefix of existing video frames. | [longcat_video/pipeline_longcat_video.py:32]() |
| **DiT** | Diffusion Transformer. The backbone architecture (3D Transformer) used for the denoising process. | [longcat_video/modules/longcat_video_dit.py:17]() |
| **CFG** | Classifier-Free Guidance. A technique to improve prompt adherence by mixing conditional and unconditional outputs. | [longcat_video/pipeline_longcat_video.py:168-181]() |
| **BSA** | Block Sparse Attention. An optimization for high-resolution video that restricts attention to local blocks to save memory/compute. | [longcat_video/modules/attention.py:22]() |
| **CP** | Context Parallelism. A distributed computing strategy to split long sequences (frames/pixels) across multiple GPUs. | [longcat_video/context_parallel/context_parallel_util.py:13]() |
| **RoPE 3D** | 3D Rotary Positional Embedding. Extends 1D/2D RoPE to handle temporal, height, and width dimensions in video latents. | [longcat_video/modules/attention.py:44-47]() |

**Sources:** [README.md:31-40](), [longcat_video/pipeline_longcat_video.py:59-80](), [longcat_video/modules/attention.py:14-48]()

---

## Core System Entities

The following diagram maps high-level system components to their specific implementation classes and files.

### Component Mapping: Natural Language to Code Space

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Text Encoder"]
        B["Video VAE"]
        C["Denoising Backbone"]
        D["Step Scheduler"]
        E["Distributed Logic"]
    end

    subgraph "Code Entity Space"
        A1["UMT5EncoderModel"]
        B1["AutoencoderKLWan"]
        C1["LongCatVideoTransformer3DModel"]
        D1["FlowMatchEulerDiscreteScheduler"]
        E1["init_context_parallel"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
    style D1 stroke-dasharray: 5 5
    style E1 stroke-dasharray: 5 5
```
**Sources:** [longcat_video/pipeline_longcat_video.py:13-18](), [longcat_video/context_parallel/context_parallel_util.py:13]()

---

## Technical Definitions

### 1. Attention Backends
The system supports multiple pluggable attention implementations to optimize for different hardware and sequence lengths.
*   **FlashAttention-2/3**: High-speed kernels for standard attention.
*   **xFormers**: Memory-efficient attention backend.
*   **BSA (Block Sparse Attention)**: Enabled via `enable_bsa` [longcat_video/modules/attention.py:35](). It uses `flash_attn_bsa_3d` to process high-resolution latents [longcat_video/modules/attention.py:58-67]().

### 2. Context Parallelism (CP)
A strategy for distributing the spatial or temporal dimensions of a video across GPUs.
*   **`cp_size`**: The number of GPUs participating in context parallelism [longcat_video/context_parallel/context_parallel_util.py:9]().
*   **`cp_split_hw`**: A list (e.g., `[2, 2]`) defining how to split the height and width dimensions across the CP group [longcat_video/modules/attention.py:24]().
*   **`ulysses_wrapper`**: A decorator used to handle the splitting and gathering of sequences during the attention forward pass [longcat_video/modules/attention.py:49]().

### 3. Quantization
To reduce VRAM usage, the system implements weight-only INT8 quantization.
*   **`QuantizedLinear`**: Replaces standard `nn.Linear` layers. It stores weights as `weight_int8` and dequantizes them on-the-fly using `weight_scale` [longcat_video/modules/quantization.py:12-31]().
*   **`load_quantized_dit`**: Orchestrates loading these INT8 weights from sharded safetensors [longcat_video/modules/quantization.py:158-190]().

### 4. LoRA (Low-Rank Adaptation)
The system supports LoRA for fine-tuning or distillation (e.g., 8-step inference).
*   **`LoRAModule`**: Wraps a target layer (Linear or QuantizedLinear) with `lora_down` and `lora_up` paths [longcat_video/modules/lora_utils.py:27-59]().
*   **`n_seperate`**: Allows splitting the LoRA update across multiple parallel blocks, often used for multi-head attention projections [longcat_video/modules/lora_utils.py:53-55]().

---

## Data Flow: Inference Pipeline

This diagram illustrates the flow of data through the primary code entities during a generation task.

### Inference Data Flow: Code Space Entities

```mermaid
sequenceDiagram
    participant P as "LongCatVideoPipeline"
    participant T as "UMT5EncoderModel"
    participant S as "FlowMatchEulerDiscreteScheduler"
    participant D as "LongCatVideoTransformer3DModel"
    participant V as "AutoencoderKLWan"

    P->>T: encode_prompt(prompt)
    T-->>P: prompt_embeds [B, 1, S, D]
    
    loop Denoising Loop
        P->>S: scale_model_input(latents, t)
        P->>D: forward(latents, t, prompt_embeds)
        D->>D: _process_attn (Attention blocks)
        D-->>P: model_output (noise prediction)
        P->>S: step(model_output, t, latents)
        S-->>P: latents (denoised)
    end

    P->>V: decode(latents)
    V-->>P: video_frames (pixel space)
```
**Sources:** [longcat_video/pipeline_longcat_video.py:68-125](), [longcat_video/modules/attention.py:107-147](), [longcat_video/modules/longcat_video_dit.py:17]()

---

## Key Class/Function Reference

| Code Symbol | Role | Location |
|:---|:---|:---|
| `LongCatVideoPipeline` | Main orchestration class for T2V, I2V, and VC. | [longcat_video/pipeline_longcat_video.py:59]() |
| `Attention` | Implements 3D RoPE and various attention backends. | [longcat_video/modules/attention.py:14]() |
| `RotaryPositionalEmbedding` | Calculates 3D RoPE for (T, H, W) latents. | [longcat_video/modules/attention.py:44]() |
| `QuantizedLinear` | Handles INT8 per-channel symmetric quantization. | [longcat_video/modules/quantization.py:12]() |
| `init_context_parallel` | Initializes the 2D device mesh (DP x CP). | [longcat_video/context_parallel/context_parallel_util.py:13]() |
| `ulysses_wrapper` | Manages sequence all-to-all for distributed attention. | [longcat_video/modules/attention.py:49]() |

**Sources:** [longcat_video/pipeline_longcat_video.py](), [longcat_video/modules/attention.py](), [longcat_video/modules/quantization.py](), [longcat_video/context_parallel/context_parallel_util.py]()