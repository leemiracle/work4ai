<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/UniRL · page 4 Rollout Engines · fetched 2026-11-13 -->

# Rollout Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DRPO/README.md](DRPO/README.md)
- [DRPO/config.yaml](DRPO/config.yaml)
- [README.md](README.md)
- [examples/unified_model/hi3_vllmomni.yaml](examples/unified_model/hi3_vllmomni.yaml)
- [unirl/trainer/pe.py](unirl/trainer/pe.py)
- [unirl/types/media_preview.py](unirl/types/media_preview.py)
- [unirl/types/rollout_req.py](unirl/types/rollout_req.py)
- [unirl/types/rollout_resp.py](unirl/types/rollout_resp.py)
- [unirl/utils/__init__.py](unirl/utils/__init__.py)

</details>



The Rollout subsystem is responsible for generating model completions (rollouts) that are subsequently scored by reward models to drive the RL update. UniRL supports a diverse set of engines to accommodate different modalities (Autoregressive LLMs, Diffusion, and Unified models) and deployment constraints.

The system is built around the `BaseRolloutEngine` contract, which defines a unified interface for dispatching `RolloutReq` containers and receiving `RolloutResp` results.

## The BaseRolloutEngine Contract

Every rollout engine in UniRL implements a common interface that abstracts away the underlying inference backend (e.g., SGLang, vLLM, or in-process PyTorch). This allows the trainers to remain agnostic of the specific inference implementation.

*   **`RolloutReq`**: A State-of-the-Art (SoA) container carrying input primitives (text, images), sampling parameters, and the **$\sigma$ verification boundary** (the source-of-truth noise schedule) [unirl/types/rollout_req.py:65-92]().
*   **`RolloutResp`**: A multi-track container holding generated segments (tokens or latents), decoded media (PIL images or video tensors), and lineage metadata for credit assignment [unirl/types/rollout_resp.py:1-42]().

### Sigma Verification Boundary
For diffusion models, the `RolloutReq` carries a `sigmas` tensor [unirl/types/rollout_req.py:73-77](). This is the **single source of truth** for the noise schedule. Engines must consume this schedule rather than re-computing it locally to ensure that the rollout policy $\mu$ and the training policy $\pi$ are mathematically aligned during the advantage calculation.

**Sources:** [unirl/types/rollout_req.py:1-48](), [unirl/types/rollout_resp.py:1-42]()

## Deployment Modes

UniRL supports three primary deployment layouts for rollout engines, selectable via Hydra configuration:

| Mode | Description | Key Advantage |
| :--- | :--- | :--- |
| **Trainside** | Rollout runs in-process on the same GPUs as the FSDP training ranks. | No weight sync overhead; ratio=1 on the first update. |
| **Colocate** | Rollout runs as a separate process (e.g., SGLang server) on the same GPUs, time-sharing via sleep/wake. | High-throughput inference kernels with FSDP memory offloading. |
| **Separate** | Rollout runs on a distinct set of GPUs/nodes from the trainer. | Maximum throughput; enables massive rollout-to-train ratios. |

**Sources:** [README.md:31-39](), [unirl/trainer/pe.py:105-123]()

## Engine Taxonomy

UniRL provides five specialized engine types to cover the multimodal landscape:

### 1. Trainside Engine
The trainside engine performs sampling directly using the live FSDP-wrapped modules. Because it shares memory with the trainer, it requires no weight synchronization back-edge. In the `PETrainer`, it is used to sample the `PEPipeline` which composes AR and Diffusion stages [unirl/trainer/pe.py:109-119]().

### 2. SGLang Diffusion Engine
Used for high-performance diffusion sampling (e.g., SD3, Flux). It leverages SGLang's optimized kernels and supports the `FlowSDEStrategy` for bit-stable noise generation.

### 3. SGLangLLM Engine
The primary engine for Autoregressive (AR) models. It manages `TextSegment` objects, including tokens, log-probs, and sequence lengths. It supports hot-loading LoRA adapters via the `LocalLoraWeightSync` mechanism [DRPO/config.yaml:53-71]().

### 4. vLLM-Omni Engine
A specialized engine for unified models like **HunyuanImage3**. It supports dual-mode operation: `ar_recaption` (generating text prompts from images/noise) and `dit_recaption` (generating images from text) [examples/unified_model/hi3_vllmomni.yaml:124-154]().

### 5. Composed Engine
Used in Prompt Enhancement (PE) tasks. It chains multiple child engines (e.g., an AR engine for rewriting and a Diffusion engine for rendering) to form a complex fan-out rollout tree (Prompts $\to$ Rewrites $\to$ Images) [unirl/trainer/pe.py:1-19]().

**Sources:** [README.md:90-95](), [unirl/trainer/pe.py:1-19](), [examples/unified_model/hi3_vllmomni.yaml:124-154](), [DRPO/config.yaml:53-71]()

## System Architecture Diagrams

### Data Flow: Request to Response
This diagram illustrates how driver-side entities map to the rollout execution.

```mermaid
graph TD
    subgraph "Driver Space (Python)"
        A["RolloutReq [unirl/types/rollout_req.py]"] --> B["SamplingParams [unirl/types/sampling.py]"]
        A --> C["Sigmas (Source of Truth)"]
    end

    subgraph "Engine Space (Inference Backend)"
        D["BaseRolloutEngine [Contract]"]
        E["SGLang / vLLM-Omni / Trainside"]
    end

    subgraph "Response Space (Result)"
        F["RolloutResp [unirl/types/rollout_resp.py]"]
        G["RolloutTrack (AR/Diffusion)"]
        H["Segment (Text/Latent)"]
    end

    A -- "dispatch()" --> D
    D --> E
    E -- "generate()" --> F
    F --> G
    G --> H
```
**Sources:** [unirl/types/rollout_req.py:65-92](), [unirl/types/rollout_resp.py:72-104](), [unirl/trainer/pe.py:10-15]()

### Deployment Layout: Colocated SGLang
This diagram shows the "Code Entity Space" for a colocated setup using SGLang and FSDP.

```mermaid
graph LR
    subgraph "GPU Node (Process 1: Trainer)"
        T["ARTrainer [unirl/trainer/ar.py]"]
        B["FSDPBackend [unirl/train/backend/fsdp.py]"]
        S["LocalLoraWeightSync [unirl/distributed/weight_sync/lora.py]"]
    end

    subgraph "GPU Node (Process 2: SGLang Server)"
        E["SGLangLLMRolloutEngine [unirl/rollout/engine/sglang_llm/engine.py]"]
        L["LoRA Adapter Pool"]
    end

    T -- "1. sleep()" --> E
    B -- "2. train_step()" --> B
    T -- "3. wake_up()" --> E
    S -- "4. POST /load_lora_adapter" --> L
    L -- "5. Hot-swap weights" --> E
```
**Sources:** [DRPO/config.yaml:53-75](), [examples/unified_model/hi3_vllmomni.yaml:124-154](), [unirl/trainer/pe.py:82-84]()

## Child Pages
For deeper technical details on specific engine implementations and their configuration, see the following child pages:

*   [Trainside and SGLang Engines](#4.1): Details on in-process sampling and the SGLang-based LLM/Diffusion engines.
*   [vLLM-Omni Engine and Composed Engine](#4.2): Details on multimodal unified engines and the logic for chaining multiple rollout stages.

---

