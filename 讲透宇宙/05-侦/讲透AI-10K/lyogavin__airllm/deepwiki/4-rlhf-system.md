<!-- source: DeepWiki mcp.deepwiki.com · repo lyogavin/airllm · page 4 RLHF System · fetched 2026-11-19 -->

# RLHF System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [assets/bloome.png](assets/bloome.png)
- [rlhf/README.md](rlhf/README.md)
- [rlhf/RLHF.png](rlhf/RLHF.png)
- [rlhf/qlora_dpo.py](rlhf/qlora_dpo.py)
- [rlhf/run_dpo_training.sh](rlhf/run_dpo_training.sh)
- [training/run_Amina_training.sh](training/run_Amina_training.sh)
- [training/run_finetune_raining_based_on_Anima.sh](training/run_finetune_raining_based_on_Anima.sh)

</details>



The Reinforcement Learning from Human Feedback (RLHF) system in AirLLM provides an efficient implementation for aligning large language models with human preferences using limited computational resources. This system leverages **Direct Preference Optimization (DPO)** and **Quantized Low-Rank Adaptation (QLoRA)** to enable RLHF training on standard consumer hardware, making advanced alignment techniques accessible without specialized infrastructure [rlhf/README.md:14-19]().

For details on the specific models produced using these techniques, see [Anima Models](#4.2). For details on the underlying training process, see [DPO Training](#4.1).

## System Architecture

The RLHF system integrates with the broader AirLLM framework by taking base models and applying a two-stage alignment process.

### Natural Language to Code Entity Mapping
The following diagram bridges the conceptual RLHF workflow with the specific code entities and files in the repository.

```mermaid
graph TD
    subgraph "Data Space (Natural Language)"
        PD["Preference Dataset (Chosen/Rejected)"]
    end

    subgraph "Code Entity Space (rlhf/ directory)"
        Script["run_dpo_training.sh"]
        Entry["qlora_dpo.py"]
        Trainer["DPOSeq2SeqTrainer"]
        LossFn["dpo_loss function"]
        
        Script -- "executes" --> Entry
        Entry -- "instantiates" --> Trainer
        Trainer -- "calculates" --> LossFn
    end

    subgraph "Model Space (Weights)"
        Base["Base Model (SFT)"]
        Ref["Reference Model"]
        Final["Aligned Anima Model"]
    end

    PD -- "--dataset" --> Script
    Base -- "--model_name_or_path" --> Script
    Ref -- "--reference_model" --> Script
    LossFn -- "updates weights" --> Final
```
Sources: [rlhf/run_dpo_training.sh:21-28](), [rlhf/qlora_dpo.py:742-750]()

## Key Concepts

### Direct Preference Optimization (DPO)
DPO is a simplified RLHF technique that eliminates the need for a separate reward model, substantially reducing the complexity and resource requirements of traditional RLHF approaches like PPO [rlhf/README.md:34-47]().

**Key Advantages:**
*   **Stability:** Removes the instability caused by training a separate reward model [rlhf/README.md:41-42]().
*   **Efficiency:** Reduces GPU memory requirements by only needing the SFT and reference models [rlhf/README.md:43-45]().
*   **Performance:** Often exceeds traditional PPO performance in alignment tasks [rlhf/README.md:32-33]().

### QLoRA Integration
The system uses `bitsandbytes` for 4-bit quantization to fit large models (like 33B parameters) into single-GPU memory during the alignment process [rlhf/README.md:18-19](), [rlhf/qlora_dpo.py:158-161]().

## Training Workflow

The RLHF system follows a specific sequence to achieve alignment:

```mermaid
sequenceDiagram
    participant D as Dataset (hh-rlhf format)
    participant M as Model (with LoRA Adapters)
    participant R as Reference Model (Frozen)
    participant T as DPOSeq2SeqTrainer

    D->>T: Provide (Prompt, Chosen, Rejected)
    T->>M: Forward pass (Policy Logits)
    T->>R: Forward pass (Reference Logits)
    Note over T: Calculate Log Probabilities
    T->>T: Compute dpo_loss (KL-divergence constrained)
    T->>M: Backpropagate to LoRA weights
```
Sources: [rlhf/qlora_dpo.py:665-739](), [rlhf/run_dpo_training.sh:38-40]()

1.  **SFT Initialization**: The process starts with a model already fine-tuned on instructions (Supervised Fine-Tuning) [rlhf/README.md:62-63]().
2.  **Preference Learning**: The `DPOSeq2SeqTrainer` compares the probability of the "chosen" response against the "rejected" response relative to the reference model [rlhf/qlora_dpo.py:742-779]().
3.  **Beta Control**: A `beta` hyperparameter (typically 0.1-0.5) controls the strength of the penalty for deviating from the reference model [rlhf/run_dpo_training.sh:40]().

## Dataset Format
The system expects a specific format, typically following the `hh-rlhf` (Helpful and Harmless) structure where each entry contains a `chosen` and `rejected` key [rlhf/README.md:61](), [rlhf/run_dpo_training.sh:22]().

## Implementation Summary

| Component | Code Reference | Purpose |
| :--- | :--- | :--- |
| **Training Script** | [rlhf/run_dpo_training.sh]() | Entry point for starting DPO runs with specific hyperparameters. |
| **DPO Trainer** | [rlhf/qlora_dpo.py:742-779]() | Custom trainer class `DPOSeq2SeqTrainer` managing the DPO logic. |
| **Loss Calculation** | [rlhf/qlora_dpo.py:665-739]() | The `dpo_loss` function implementing the mathematical alignment objective. |
| **Model Prep** | [rlhf/qlora_dpo.py:352-427]() | Logic for loading 4-bit models and attaching LoRA adapters. |

Sources: [rlhf/qlora_dpo.py:1-923](), [rlhf/run_dpo_training.sh:1-42]()

---

