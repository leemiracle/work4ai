<!-- source: DeepWiki mcp.deepwiki.com · repo axolotl-ai-cloud/axolotl · page 5 Performance Optimizations · fetched 2026-11-19 -->

# Performance Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/optimizations.qmd](docs/optimizations.qmd)
- [examples/voxtral/voxtral-mini-audio-qlora.yml](examples/voxtral/voxtral-mini-audio-qlora.yml)
- [src/axolotl/integrations/liger/README.md](src/axolotl/integrations/liger/README.md)
- [src/axolotl/integrations/liger/__init__.py](src/axolotl/integrations/liger/__init__.py)
- [src/axolotl/integrations/liger/args.py](src/axolotl/integrations/liger/args.py)
- [src/axolotl/loaders/processor.py](src/axolotl/loaders/processor.py)
- [src/axolotl/loaders/tokenizer.py](src/axolotl/loaders/tokenizer.py)
- [src/axolotl/utils/mistral/mistral3_processor.py](src/axolotl/utils/mistral/mistral3_processor.py)
- [src/axolotl/utils/schemas/model.py](src/axolotl/utils/schemas/model.py)
- [tests/test_model_support_callsites.py](tests/test_model_support_callsites.py)
- [tests/test_revision_parameter.py](tests/test_revision_parameter.py)
- [tests/utils/test_mistral3_processor.py](tests/utils/test_mistral3_processor.py)

</details>



Axolotl provides a comprehensive suite of performance and memory optimizations designed to maximize training throughput, reduce VRAM consumption, and support large-scale language model fine-tuning. These capabilities span specialized Triton and CUDA kernels, advanced attention backends, memory management routines like activation and layer offloading, distributed sequence/context parallelism, and alternative optimization algorithms.

## Optimization Overview

The following architecture diagram illustrates how Axolotl translates high-level configuration flags into low-level monkey-patches and plugin integrations during model loading and trainer construction.

### Optimization Architecture
```mermaid
graph TD
    subgraph "Configuration Space"
        CFG["AxolotlInputConfig"]
        OPT_FLG["Optimization Flags"]
    end

    subgraph "Code Entity Space"
        ML["ModelLoader"]
        PM["PatchManager"]
        TB["TrainerBuilderBase"]
        LOM["LayerOffloadingMixin"]
        SPCM["SequenceParallelContextManager"]
    end

    CFG -->|"defines"| OPT_FLG
    OPT_FLG -->|"triggers"| PM
    PM -->|"patches"| ML
    TB -->|"integrates"| LOM
    TB -->|"uses"| SPCM

    subgraph "Specific Optimizations"
        CCE["CutCrossEntropyPlugin"]
        Liger["LigerPlugin"]
        FA["FlashAttention Hijacks"]
        MP["MultipackBatchSampler"]
    end

    PM --> CCE
    PM --> Liger
    PM --> FA
    TB --> MP
```
Sources:
- [src/axolotl/utils/schemas/model.py:12-111]()
- [src/axolotl/integrations/liger/__init__.py:22-27]()

### Code Entity Mapping
The following diagram bridges high-level performance concepts directly to concrete code entities and plugin classes within the Axolotl codebase.

```mermaid
graph LR
    subgraph "Optimization Concepts"
        CCE_CNCPT["VRAM Reduction Loss"]
        PACK_CNCPT["Throughput Packing"]
        KERN_CNCPT["Fused Kernels Liger"]
        ATTN_CNCPT["Attention Speedup"]
    end

    subgraph "Code Entities"
        CCE_CODE["CutCrossEntropyPlugin"]
        MP_CODE["patch_for_multipack"]
        LIG_CODE["LigerPlugin"]
        F_ATTN["patch_fa_llama_cross_entropy"]
    end

    CCE_CNCPT --- CCE_CODE
    PACK_CNCPT --- MP_CODE
    KERN_CNCPT --- LIG_CODE
    ATTN_CNCPT --- F_ATTN
```
Sources:
- [src/axolotl/integrations/liger/__init__.py:22-27]()
- [src/axolotl/integrations/liger/args.py:30-82]()

## Key Optimization Categories

### 1. Cut Cross Entropy
Cut Cross Entropy reduces peak VRAM usage during loss calculation by chunking logit matrices and avoiding full materialization. This optimization is integrated via a dedicated plugin architecture and requires specific runtime support forks.

For details, see [Cut Cross Entropy](#5.1).

Sources:
- [src/axolotl/integrations/liger/__init__.py:15-20]()

### 2. Multipack Optimizations
Multipack sample packing optimizes GPU utilization by packing multiple shorter sequences into a single tensor block up to the sequence length limit. Axolotl patches sequence unpadding functions and handles distributed coordination via specialized samplers.

For details, see [Multipack Optimizations](#5.2).

Sources:
- [docs/optimizations.qmd:14-20]()

### 3. Attention Mechanisms
Axolotl supports multiple attention backends, including Flash Attention 2, xFormers, SDP, Flex Attention, and SageAttention. It handles architecture-specific attention adjustments through dynamic monkey-patching strategies and variable-length sequence support.

For details, see [Attention Mechanisms](#5.3).

Sources:
- [docs/optimizations.qmd:21-30]()

### 4. Gradient Checkpointing & Activation Offloading
To fit larger models into limited hardware, Axolotl provides selective activation checkpointing, tiled MLP computations, and offloading mechanisms that stream intermediate states to CPU RAM or disk.

For details, see [Gradient Checkpointing & Activation Offloading](#5.4).

Sources:
- [docs/optimizations.qmd:49-55]()

### 5. Liger Kernels
Liger Kernel integration provides performant, lightweight Triton-native fused operators (such as RMSNorm, gated activations, and cross-entropy losses) [src/axolotl/integrations/liger/__init__.py:15-20]() configurable via `LigerArgs` [src/axolotl/integrations/liger/args.py:30-82](). It supports alternative backends like `cutile` and `cutedsl` [src/axolotl/integrations/liger/args.py:27-82]().

For details, see [Liger Kernels](#5.5).

Sources:
- [src/axolotl/integrations/liger/args.py:30-82]()

### 6. Quantization & QAT
Axolotl supports quantization-aware training (QAT), post-training quantization (PTQ), and formats such as NF4, NVFP4, and MX formats via `torchao` and `model_quantization_config` bindings [src/axolotl/utils/schemas/model.py:96-101]().

For details, see [Quantization & QAT](#5.6).

Sources:
- [src/axolotl/utils/schemas/model.py:96-101]()

### 7. Custom Optimizers & Schedulers
Non-standard memory-efficient or speed-focused optimizers (such as Muon, DistMuon, Dion, ADOPT, CAME, QGaLore, and LoRA+) along with specialized learning rate schedulers and mixed precision/FP8 recipes are fully integrated.

For details, see [Custom Optimizers & Schedulers](#5.7).

Sources:
- [docs/optimizations.qmd:1-123]()

## Memory Management Techniques

| Technique | Requirement | Description |
|-----------|------------|-------------|
| **Gradient Checkpointing** | Native HF / Trainer | Trades compute for memory by re-calculating activations during backward passes. |
| **Layer Offloading** | `layer_offloading: true` | Offloads frozen decoder layer parameters to CPU and streams them back via CUDA prefetching. |
| **Liger Fused Kernels** | `liger_*` flags | Replaces standard layers with memory-efficient Triton operations [src/axolotl/integrations/liger/args.py:30-82](). |

### Offloading Logic Flow
```mermaid
sequenceDiagram
    participant CPU as "CPU/Disk Pinned Memory"
    participant GPU as "GPU VRAM"
    participant Stream as "CUDA Prefetch Stream"

    Note over CPU, GPU: Forward Pass Offloading
    CPU->>Stream: Async Load Weights/Activations
    GPU->>GPU: Execute Layer N
    Stream->>GPU: Sync Data for Layer N+1
    GPU->>CPU: Offload/Free Layer N
```
Sources:
- [docs/optimizations.qmd:49-63]()

## Compatibility Matrix

| Optimization Category | Supported Backends / Libraries | Primary Target Models |
|-----------------------|--------------------------------|-----------------------|
| **Liger Kernels** | Triton, `cutile`, `cutedsl` [src/axolotl/integrations/liger/args.py:27-82]() | Llama, Mistral, Qwen, Gemma families |
| **Attention Backends** | FlashAttention 2, xFormers, SDPA, Flex | Causal LM & Multimodal architectures |
| **Quantization** | `torchao`, bitsandbytes, `llmcompressor` [src/axolotl/utils/schemas/model.py:96-101]() | MoE and Dense transformer models |

Sources:
- [src/axolotl/integrations/liger/args.py:27-82]()
- [src/axolotl/utils/schemas/model.py:96-101]()

---

