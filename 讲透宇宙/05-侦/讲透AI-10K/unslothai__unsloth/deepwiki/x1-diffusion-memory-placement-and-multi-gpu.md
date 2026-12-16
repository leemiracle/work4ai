<!-- source: DeepWiki mcp.deepwiki.com · repo unslothai/unsloth · extra page Diffusion Memory, Placement and Multi-GPU · fetched 2026-11-19 -->

# Diffusion Memory, Placement and Multi-GPU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/video_quality.py](scripts/video_quality.py)
- [studio/backend/core/inference/diffusion_convrot.py](studio/backend/core/inference/diffusion_convrot.py)
- [studio/backend/core/inference/diffusion_device.py](studio/backend/core/inference/diffusion_device.py)
- [studio/backend/core/inference/diffusion_multigpu.py](studio/backend/core/inference/diffusion_multigpu.py)
- [studio/backend/core/inference/diffusion_offload_prefetch.py](studio/backend/core/inference/diffusion_offload_prefetch.py)
- [studio/backend/core/inference/diffusion_small_host.py](studio/backend/core/inference/diffusion_small_host.py)
- [studio/backend/core/inference/diffusion_zimage_cfg_split.py](studio/backend/core/inference/diffusion_zimage_cfg_split.py)
- [studio/backend/core/inference/safetensors_pread.py](studio/backend/core/inference/safetensors_pread.py)
- [studio/backend/core/inference/video_minimax_h3_residency.py](studio/backend/core/inference/video_minimax_h3_residency.py)
- [studio/backend/core/inference/video_minimax_h3_te.py](studio/backend/core/inference/video_minimax_h3_te.py)
- [studio/backend/tests/test_diffusion_auto_multigpu_policy.py](studio/backend/tests/test_diffusion_auto_multigpu_policy.py)
- [studio/backend/tests/test_diffusion_auto_placement.py](studio/backend/tests/test_diffusion_auto_placement.py)
- [studio/backend/tests/test_diffusion_bf16_seed.py](studio/backend/tests/test_diffusion_bf16_seed.py)
- [studio/backend/tests/test_diffusion_cfg_parallel_tier.py](studio/backend/tests/test_diffusion_cfg_parallel_tier.py)
- [studio/backend/tests/test_diffusion_convrot.py](studio/backend/tests/test_diffusion_convrot.py)
- [studio/backend/tests/test_diffusion_dense_tier_activation.py](studio/backend/tests/test_diffusion_dense_tier_activation.py)
- [studio/backend/tests/test_diffusion_device.py](studio/backend/tests/test_diffusion_device.py)
- [studio/backend/tests/test_diffusion_learned_peaks.py](studio/backend/tests/test_diffusion_learned_peaks.py)
- [studio/backend/tests/test_diffusion_measured_placement_dense.py](studio/backend/tests/test_diffusion_measured_placement_dense.py)
- [studio/backend/tests/test_diffusion_multigpu.py](studio/backend/tests/test_diffusion_multigpu.py)
- [studio/backend/tests/test_diffusion_multigpu_cuda.py](studio/backend/tests/test_diffusion_multigpu_cuda.py)
- [studio/backend/tests/test_diffusion_native_quant.py](studio/backend/tests/test_diffusion_native_quant.py)
- [studio/backend/tests/test_diffusion_offload_prefetch.py](studio/backend/tests/test_diffusion_offload_prefetch.py)
- [studio/backend/tests/test_diffusion_reference_phase_seeds.py](studio/backend/tests/test_diffusion_reference_phase_seeds.py)
- [studio/backend/tests/test_diffusion_small_host.py](studio/backend/tests/test_diffusion_small_host.py)
- [studio/backend/tests/test_diffusion_small_host_int8_act.py](studio/backend/tests/test_diffusion_small_host_int8_act.py)
- [studio/backend/tests/test_diffusion_small_host_planner.py](studio/backend/tests/test_diffusion_small_host_planner.py)
- [studio/backend/tests/test_diffusion_small_host_prefetch.py](studio/backend/tests/test_diffusion_small_host_prefetch.py)
- [studio/backend/tests/test_diffusion_small_host_spill.py](studio/backend/tests/test_diffusion_small_host_spill.py)
- [studio/backend/tests/test_diffusion_small_host_te_resident.py](studio/backend/tests/test_diffusion_small_host_te_resident.py)
- [studio/backend/tests/test_diffusion_unet_cfg_parallel.py](studio/backend/tests/test_diffusion_unet_cfg_parallel.py)
- [studio/backend/tests/test_diffusion_zimage_cfg_split.py](studio/backend/tests/test_diffusion_zimage_cfg_split.py)
- [studio/backend/tests/test_h3_background_block_pin.py](studio/backend/tests/test_h3_background_block_pin.py)
- [studio/backend/tests/test_h3_resident_unpin.py](studio/backend/tests/test_h3_resident_unpin.py)
- [studio/backend/tests/test_h3_stream_block_pin.py](studio/backend/tests/test_h3_stream_block_pin.py)
- [studio/backend/tests/test_h3_stream_carry.py](studio/backend/tests/test_h3_stream_carry.py)
- [studio/backend/tests/test_h3_stream_compile_and_top_group.py](studio/backend/tests/test_h3_stream_compile_and_top_group.py)
- [studio/backend/tests/test_h3_stream_prefetch.py](studio/backend/tests/test_h3_stream_prefetch.py)
- [studio/backend/tests/test_image_encoder_background_pin.py](studio/backend/tests/test_image_encoder_background_pin.py)
- [studio/backend/tests/test_inference_dispatcher_resilience.py](studio/backend/tests/test_inference_dispatcher_resilience.py)
- [studio/backend/tests/test_safetensors_pread.py](studio/backend/tests/test_safetensors_pread.py)
- [studio/backend/tests/test_video_h3_te_quant.py](studio/backend/tests/test_video_h3_te_quant.py)
- [studio/backend/tests/test_video_h3_te_resident.py](studio/backend/tests/test_video_h3_te_resident.py)

</details>



## Purpose and Scope
This document covers the technical implementation of Unsloth's Studio diffusion inference memory planning, offload tier routing, small-host memory management, empirical peak calibration, hardware device abstraction, and multi-GPU/CFG-parallel orchestration. These components ensure high-performance execution of large image and video generation backbones (such as Flux, Qwen-Image, and MiniMax-H3) across varying hardware constraints without relying on heavyweight NCCL distributed communication.

---

## 1. Memory Planning and Offload Tiers (`plan_diffusion_memory`)

The diffusion inference pipeline dynamically evaluates the available VRAM and system constraints to select an optimal execution strategy. The core memory planner estimates the memory footprints of individual pipeline components (denoiser, text encoders, VAE) and allocates them across distinct tiers:

* **Dense Tier**: All components reside fully in VRAM.
* **Group Offload Tier**: The denoiser is partitioned into groups/blocks that are dynamically paged into VRAM on demand using event-fenced prefetch.
* **Model Offload Tier**: Complete model components are swapped between host RAM and VRAM.
* **Streamed / Small-Host Tiers**: Used when VRAM or system RAM is constrained, relying on memory-mapped INT8 spill files or quantized residency sets.

```mermaid
graph TD
    A["Model Load Request"] --> B["plan_diffusion_memory\n(studio/backend/core/inference/diffusion_memory.py)"]
    B --> C{{"VRAM Budget Check"}}
    C -->|Fits VRAM| D["Dense Tier\n(All Weights Resident)"]
    C -->|Exceeds VRAM| E["Group Offload Tier\n(Block-wise Paging)"]
    C -->|Exceeds Host/VRAM| F["Small-Host / Int8 Spill Tier\n(diffusion_small_host.py)"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [studio/backend/tests/test_diffusion_multigpu.py:92-127](), [studio/backend/tests/test_diffusion_learned_peaks.py:32-50]()*

---

## 2. Small-Host Memory Planner and Int8 Spill (`diffusion_small_host.py`)

When system RAM is insufficient to hold uncompressed model checkpoints in standard bfloat16 or float32 formats, the small-host planner (`decide_small_host`) intervenes [studio/backend/core/inference/diffusion_small_host.py:4-16](). It inspects available host RAM, commit limits, and platform-specific constraints (especially on Windows or restricted Linux environments).

### Key Structures and Functions
* `decide_small_host()`: Evaluates stored components (`StoredComponent`) against physical RAM and pagefile commit headroom.
* `Int8Spill`: Manages a preallocated, unlinked scratch file mapped with `MAP_SHARED` (`os.posix_fallocate`) to store converted INT8 weights without expanding anonymous host RAM usage.
* `spill_capacity_mib()`: Validates disk availability on valid non-RAM filesystems to host the memory-mapped spill file.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["StoredComponent\n(diffusion_small_host.py)"] --> B["decide_small_host()\n(Evaluates Host RAM & Commit)"]
    B --> C{{"System RAM Sufficient?"}}
    C -->|Yes| D["Standard Load Route"]
    C -->|No / Forced| E["Int8Spill\n(Map Shared Scratch File)"]
    E --> F["os.posix_fallocate()\n(Preallocates Disk Space)"]
    F --> G["torch.from_file(..., shared=True)\n(Memory-Mapped Tensor Storage)"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [studio/backend/core/inference/diffusion_small_host.py:4-189](), [studio/backend/tests/test_diffusion_small_host.py:40-64]()*

---

## 3. Measured Peaks and Calibration (`diffusion_measured_peaks.py`)

To prevent Out-Of-Memory (OOM) errors during inference phases (such as high-resolution VAE decodes or transformer attention steps), Unsloth records and queries empirical activation peaks [studio/backend/tests/test_diffusion_learned_peaks.py:1-11]().

### Peak Tracking Mechanics
* **Resolution Bucketing**: Resolution requests are mapped to power-of-two megapixel buckets (`resolution_bucket()`) to group memory profiles effectively [studio/backend/tests/test_diffusion_learned_peaks.py:119-125]().
* **Persistent JSON Store**: Peaks are recorded per family, quantization scheme, speed mode, and device name in a JSON backing store controlled by `LEARNED_PEAKS_FILE_ENV` [studio/backend/tests/test_diffusion_learned_peaks.py:53-66]().
* **Phase Calibration Seeds**: If a model family lacks historical entries in the peak table, fallback phase calibration seeds estimate headroom requirements based on individual component executions [studio/backend/tests/test_diffusion_learned_peaks.py:89-100]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["inference_execution\n(Diffusion Pipeline Run)"] --> B["resolution_bucket()\n(diffusion_measured_peaks.py)"]
    B --> C["mp.lookup()\n(Query Peak Store)"]
    C --> D{{"Peak Recorded?"}}
    D -->|Yes| E["Use Empirical Peak Memory"]
    D -->|No| F["Fallback Phase Calibration Seeds\n(_MEASURED_IMAGE_PEAK_MIB)"]
    E --> G["mp.record()\n(Update Max Peak in JSON Store)"]
    F --> G
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [studio/backend/tests/test_diffusion_learned_peaks.py:53-155]()*

---

## 4. Device Abstraction and Hardware Policy (`diffusion_device.py`)

The device abstraction layer unifies hardware backend targets across NVIDIA CUDA, AMD ROCm, Intel XPU, and Apple Silicon MPS through the `DiffusionDeviceTarget` dataclass [studio/backend/core/inference/diffusion_device.py:16-52]().

### Device-Specific Policies
* **Float64 RoPE Demotion**: Apple Silicon Metal (MPS) lacks native float64 support. `force_float32_rope()` automatically demotes double-precision RoPE tables to float32 [studio/backend/core/inference/diffusion_device.py:54-74]().
* **VAE Frame Padding Fix**: `install_frame_pad_fix()` hooks into 3D downsampling modules on MPS devices to bypass faulty native 5D tensor padding implementations via explicit zero-frame concatenation [studio/backend/core/inference/diffusion_device.py:81-118]().
* **VAE Synchronization**: `install_vae_sync()` registers forward hooks on VAE encoders and decoders to synchronize MPS execution streams, preventing runaway buffer accumulation during tiled decoding loops [studio/backend/core/inference/diffusion_device.py:121-155]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["DiffusionDeviceTarget\n(diffusion_device.py)"] --> B{{"Device Backend?"}}
    B -->|MPS| C["force_float32_rope()\n(Demotes double precision)"]
    B -->|MPS| D["install_frame_pad_fix()\n(Concatenates zero-frames)"]
    B -->|MPS| E["install_vae_sync()\n(torch.mps.synchronize())"]
    B -->|CUDA/ROCm| F["Native Hardware Streams"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [studio/backend/core/inference/diffusion_device.py:16-155]()*

---

## 5. Multi-GPU and CFG-Parallel Placement (`diffusion_multigpu.py`)

To scale generation across multiple cards without the complexity and communication overhead of NCCL, Unsloth implements component-level and denoiser-call boundary splitting [studio/backend/core/inference/diffusion_multigpu.py:4-52]().

### Multi-GPU Selection and Splitting
* `make_selection()`: Validates primary and secondary card ordinals, checking against visibility masks and environment flags (`MULTIGPU_ENV`) [studio/backend/core/inference/diffusion_multigpu.py:148-178]().
* **Companion Split**: When the primary GPU cannot hold both the denoiser and runtime headroom, secondary components (such as text encoders) are offloaded to a secondary GPU.
* **CFG-Parallel Execution**: Classifier-Free Guidance (CFG) performs two generation branches per step (unconditional and conditional). `UnetCfgParallelRouter` splits the batch across two cards of the same model architecture, executing halves concurrently on the primary and an automatically assigned partner card [studio/backend/tests/test_diffusion_unet_cfg_parallel.py:44-54]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["MultiGpuSelection\n(diffusion_multigpu.py)"] --> B["make_selection()\n(Primary & Secondary Ordinals)"]
    B --> C{{"CFG Parallel Mode Active?"}}
    C -->|Yes| D["UnetCfgParallelRouter\n(Split Batch-2B into B halves)"]
    D --> E["Primary Card\n(Unconditional Branch)"]
    D --> F["Partner Card\n(Conditional Branch)"]
    C -->|No| G["Single Card Execution"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [studio/backend/core/inference/diffusion_multigpu.py:1-178](), [studio/backend/tests/test_diffusion_unet_cfg_parallel.py:44-108]()*

---

## 6. GPU Arbiter and System Orchestration

The multi-GPU placement engine includes an automated GPU arbiter (`automatic_partner()`) that safely lends idle GPUs for companion splits or CFG-parallel execution without interrupting other workloads [studio/backend/core/inference/diffusion_multigpu.py:85-107]().

### Arbiter Rules and Checks
1. **Model Identity Match**: Candidate partner cards must match the primary card model's architecture and kernel specifications to prevent synchronization bottlenecks [studio/backend/core/inference/diffusion_multigpu.py:113-119]().
2. **Idle Verification (`_idle_card`)**: A card is considered idle only when its driver utilization percentage (`util_pct`) stays below `AUTO_CFG_PARALLEL_IDLE_UTIL_PCT` (5.0%) and allocated memory delta is below `AUTO_CFG_PARALLEL_IDLE_USED_MIB` (1024 MiB) [studio/backend/core/inference/diffusion_multigpu.py:75-83]().
3. **Thread-Scoped Selection**: Selections are maintained via `contextvars.ContextVar` (`_SELECTION`), ensuring thread-safe isolation during concurrent inference requests [studio/backend/core/inference/diffusion_multigpu.py:156-158](), [studio/backend/tests/test_diffusion_multigpu.py:64-74]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["automatic_partner()\n(diffusion_multigpu.py)"] --> B["_idle_card()\n(Checks util_pct & free_mib)"]
    B --> C{{"Card Meets Thresholds?"}}
    C -->|No| D["Reject Card (Busy / Model Mismatch)"]
    C -->|Yes| E["Evaluate Usable Free Memory & P2P Link"]
    E --> F["Select Best Partner Ordinal"]
    F --> G["selection_scope()\n(ContextVar Thread Isolation)"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [studio/backend/core/inference/diffusion_multigpu.py:75-134](), [studio/backend/tests/test_diffusion_multigpu.py:64-74]()*

---
Sources:
- [studio/backend/core/inference/diffusion_multigpu.py:1-3993]()
- [studio/backend/core/inference/diffusion_small_host.py:1-1413]()
- [studio/backend/core/inference/diffusion_device.py:1-988]()
- [studio/backend/tests/test_diffusion_multigpu.py:1-2840]()
- [studio/backend/tests/test_diffusion_learned_peaks.py:1-2450]()
- [studio/backend/tests/test_diffusion_small_host.py:1-808]()
- [studio/backend/tests/test_diffusion_unet_cfg_parallel.py:1-360]()

---

