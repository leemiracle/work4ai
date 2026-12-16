<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · page 12 Quantization-Aware Training (QAT) · fetched 2026-11-22 -->

# Quantization-Aware Training (QAT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qat/README.md](qat/README.md)
- [qat/config/dapo_qat_megatron_trainer.yaml](qat/config/dapo_qat_megatron_trainer.yaml)
- [qat/config/dapo_qat_trainer.yaml](qat/config/dapo_qat_trainer.yaml)
- [qat/config/nvfp4_w4a16_megatron.json](qat/config/nvfp4_w4a16_megatron.json)
- [qat/img/image4.png](qat/img/image4.png)
- [qat/img/image5.png](qat/img/image5.png)
- [qat/run_qwen3_30b_w4a16.sh](qat/run_qwen3_30b_w4a16.sh)
- [qat/run_qwen3_30b_w4a16_FFN_only.sh](qat/run_qwen3_30b_w4a16_FFN_only.sh)
- [qat/run_qwen3_30b_w4a16_megatron.sh](qat/run_qwen3_30b_w4a16_megatron.sh)
- [qat/run_qwen3_30b_w4a16_megatron_FFN_only.sh](qat/run_qwen3_30b_w4a16_megatron_FFN_only.sh)

</details>



Quantization-Aware Training (QAT) in the `verl-recipe` repository provides a specialized workflow for training Large Language Models (LLMs) to be resilient to **NVFP4** (4-bit floating point) precision. By simulating quantization noise during the training process, the framework enables significant memory savings and high-performance inference via vLLM without the catastrophic KL divergence explosion typically seen in post-training quantization (PTQ) for reinforcement learning.

### Purpose and Scope
The QAT module is designed to bridge the gap between high-precision training (BF16) and low-precision deployment (NVFP4). It supports two primary distributed training backends: **PyTorch FSDP** and **NVIDIA Megatron-LM**. This page serves as a high-level entry point to the QAT infrastructure, linking to specific implementation details for each backend and the underlying mathematical concepts.

### Implementation Overview
QAT maintains weights in **BF16** precision during the optimization steps but injects "fake quantization" noise during the forward pass. This process involves quantizing weights to FP4 and immediately dequantizing them back to BF16 before the actual linear operation. Gradients are propagated through the non-differentiable quantization step using the **Straight-Through Estimator (STE)**.

#### QAT Lifecycle
The workflow follows a training-to-rollout cycle to ensure consistency between the training objective and the experience gathered by the rollout engine:

1.  **Training (BF16/STE):** The model performs forward passes with fake quantization and updates BF16 weights.
2.  **Packing:** Weights are gathered and packed into the actual NVFP4 hardware format.
3.  **Rollout (NVFP4):** The packed weights are loaded into **vLLM** using specialized kernels (e.g., Marlin) for low-precision inference.

#### QAT Workflow Diagram
"NVFP4 Training to Rollout Flow"
```mermaid
graph LR
    subgraph "Training Phase (Actor)"
        A["BF16 Weights"] --> B["FakeQuant Layer"]
        B --> C["Forward Pass (Quantized Noise)"]
        C --> D["Loss Computation"]
        D --> E["Backward Pass (STE)"]
        E --> A
    end

    subgraph "Transition"
        A -- "Gather & Pack" --> F["NVFP4 Compressed Weights"]
    end

    subgraph "Rollout Phase (vLLM)"
        F --> G["vLLM Engine"]
        G --> H["NVFP4 Inference"]
        H -- "Experience" --> D
    end
    
    style A stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```
Sources: [qat/README.md:158-171](), [qat/README.md:7-9]()

### Supported Precision Modes
The recipe currently focuses on **W4A16** (4-bit weight, 16-bit activation) quantization, which provides a balance between memory efficiency and numerical stability. 

| Mode | Weight Precision | Activation Precision | Hardware Target |
| :--- | :--- | :--- | :--- |
| **W4A16** | NVFP4 (4-bit) | BF16 (16-bit) | NVIDIA Blackwell / Hopper |
| **W4A4** | NVFP4 (4-bit) | NVFP4 (4-bit) | Experimental |

Sources: [qat/config/dapo_qat_trainer.yaml:4-6](), [qat/README.md:57-58]()

### Backend Integration
The `verl-recipe` QAT implementation is split into two distinct backends to support different scaling requirements.

#### FSDP Backend
The FSDP implementation utilizes custom `QATLinear` layers and Triton-based kernels. It uses the `compressed-tensors` format for weight packing before sending models to vLLM.
*   **Key Feature:** Support for `ignore_patterns` using regex to exclude sensitive layers (like `lm_head` or `embed_tokens`) from quantization.
*   **For details, see [FSDP QAT Backend](#12.2).**

#### Megatron Backend
The Megatron implementation integrates with **NVIDIA ModelOpt**. It is designed for extreme scale, supporting models up to 235B+ parameters.
*   **Key Feature:** Uses `fnmatch` glob patterns for layer exclusion and integrates with the `Megatron-Bridge`.
*   **For details, see [Megatron QAT Backend](#12.3).**

### Configuration and Usage
QAT is enabled via Hydra configurations under the `actor_rollout_ref.actor` block. Both backends share a similar configuration structure for ease of use.

"QAT Code Entity Mapping"
```mermaid
classDiagram
    class ActorConfig {
        +fsdp_config
        +megatron
    }
    class QATConfig {
        +bool enable
        +str mode
        +int group_size
        +list ignore_patterns
        +str quantization_config_path
    }
    ActorConfig *-- QATConfig : "contained in fsdp_config.qat or megatron.qat"
    
    class QATLinear {
        <<verl.utils.qat>>
        +forward(input)
    }
    
    class ModelOptIntegration {
        <<verl.utils.modelopt>>
        +apply_qat(model)
    }
```
Sources: [qat/config/dapo_qat_trainer.yaml:50-70](), [qat/config/dapo_qat_megatron_trainer.yaml:49-67](), [qat/README.md:173-178]()

#### Basic Configuration Example
To enable QAT in a training run, the following parameters are typically overridden in the run script:
```bash
python3 -m recipe.dapo.main_dapo \
    --config-path recipe/qat/config \
    --config-name dapo_qat_trainer \
    actor_rollout_ref.actor.fsdp_config.qat.enable=True \
    actor_rollout_ref.actor.fsdp_config.qat.mode="w4a16" \
    actor_rollout_ref.actor.fsdp_config.qat.quantization_config_path="recipe/qat/config/nvfp4_w4a16.json"
```
Sources: [qat/run_qwen3_30b_w4a16.sh:133-135](), [qat/config/dapo_qat_megatron_trainer.yaml:8-12]()

### Child Pages
For deeper technical dives, refer to the following sub-pages:
*   **[QAT Concepts and Lifecycle](#12.1):** Detailed explanation of NVFP4 math, STE, and memory savings (up to 70% weight reduction).
*   **[FSDP QAT Backend](#12.2):** Technical details on Triton kernels, `QATLinear` implementation, and FSDP-specific rollout correction.
*   **[Megatron QAT Backend](#12.3):** Guide to NVIDIA ModelOpt integration and scaling QAT for massive models.

---

