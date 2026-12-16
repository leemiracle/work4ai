<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/HybridAgent · page 4 HybridSFT Training · fetched 2026-12-02 -->

# HybridSFT Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/hybrid_sft.png](assets/hybrid_sft.png)
- [hybrid_sft/README.md](hybrid_sft/README.md)
- [hybrid_sft/__init__.py](hybrid_sft/__init__.py)

</details>



The purpose of HybridSFT (Supervised Fine-Tuning) is to transform a pre-trained base language model into a functional `HybridAgent` by coordinating its backbone with the `HybridLink` adapter for stable, tool-integrated hybrid generation [hybrid_sft/README.md:1-5](). 

The training pipeline consists of three sequential stages: format activation, HybridLink activation, and self-conditioned HybridSFT [hybrid_sft/README.md:8-15](). This parent page provides a high-level architectural overview of these subsystems. For comprehensive technical details, consult the child pages linked below.

Sources: [hybrid_sft/README.md:1-5](), [hybrid_sft/__init__.py:1-3]()

---

## 4.1 Data Pipeline and Tokenization

The data subsystem processes hybrid trajectory records containing system prompts, user questions, assistant conversational turns, latent thought spans enclosed in entry/exit anchors (`<latent>` / `</latent>`), and tool invocation/observation results (`tool_result`) [hybrid_sft/README.md:16-32](). 

Datasets are parsed via the data module, supporting both local JSONL files and Hugging Face dataset repositories such as `togethercomputer/HybridAgent-HybridSFT-v1` and `togethercomputer/HybridAgent-HybridSFT-v2` [hybrid_sft/README.md:31](). The pipeline handles trajectory tokenization, constructs loss masks and latent masks, applies exit-anchor weighting, and collates batches using `collate_batch` [hybrid_sft/README.md:16-32]().

```mermaid
graph TD
    A["RawJSONLOrHFData"] -->|DatasetId| B["HybridSFTDataset"]
    B -->|TokenizeTrajectory| C["TokenizedSequence"]
    C -->|GenerateMasks| D["LossAndLatentMasks"]
    D -->|CollateBatch| E["collate_batch"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.1: Data ingestion and tokenization flow mapping raw dataset entities to batch tensors.*

For details, see [Data Pipeline and Tokenization](#4.1).

Sources: [hybrid_sft/README.md:16-32]()

---

## 4.2 Training Stages and Trainer

The HybridSFT training pipeline is structured around three distinct stages defined in `hybrid_sft/model.py` and orchestrated via `hybrid_sft/train.py` [hybrid_sft/README.md:8-15](), [hybrid_sft/__init__.py:4-4](). 

| Stage | Identifier | Trainable Parameters | Objective |
|---|---|---|---|
| Format activation | `format_activation` | Backbone | Cross-entropy on hybrid trajectories to learn entry and exit anchor placement [hybrid_sft/README.md:10-12]() |
| HybridLink activation | `hybridlink_activation` | `HybridLink` | Regression of adapter outputs at latent positions onto target input embeddings [hybrid_sft/README.md:10-13]() |
| Self-conditioned SFT | `self_conditioned` | Backbone + `HybridLink` | Joint training on the model's own latent inputs to close the train-inference gap [hybrid_sft/README.md:10-14]() |

```mermaid
graph TD
    Sub1["format_activation"] -->|InitModel| Sub2["hybridlink_activation"]
    Sub2 -->|InitWeights| Sub3["self_conditioned"]
    
    Sub1 -->|TrainBackbone| Code1["HybridSFTModel"]
    Sub2 -->|TrainHybridLink| Code2["adapter.pt"]
    Sub3 -->|JointTraining| Code3["train.py"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.2: Progression of training stages from backbone format activation to joint self-conditioned training.*

For details, see [Training Stages and Trainer](#4.2).

Sources: [hybrid_sft/README.md:8-15](), [hybrid_sft/__init__.py:4-4]()

---

## 4.3 Distributed Configs and Launcher

Scaling the multi-stage training across accelerator hardware is managed through Accelerate and DeepSpeed ZeRO-2 configuration files (`hybrid_sft/configs/accelerate_zero2.yaml`, `accelerate_zero2_offload.yaml`) [hybrid_sft/README.md:39](). 

The launcher script `scripts/run_hybrid_sft.sh` orchestrates the sequential execution of all three stages, handling hardware topology adjustments (e.g., gradient accumulation steps and CPU offloading for larger model variants like 14B) [hybrid_sft/README.md:33-48](). Each output checkpoint packages the Hugging Face backbone, tokenizer with registered anchor tokens, and `HybridLink` weights (`adapter.pt`, `adapter_config.json`) ready for downstream reinforcement learning [hybrid_sft/README.md:51]().

```mermaid
graph TD
    Script["scripts/run_hybrid_sft.sh"] -->|Stage1| Launch1["accelerate_zero2.yaml"]
    Script -->|Stage2| Launch2["accelerate_zero2.yaml"]
    Script -->|Stage3| Launch3["accelerate_zero2_offload.yaml"]
    Launch1 --> Out1["outputs/hybrid_sft/format_activation"]
    Launch2 --> Out2["outputs/hybrid_sft/hybridlink_activation"]
    Launch3 --> Out3["outputs/hybrid_sft/self_conditioned"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.3: Launcher orchestration script mapping execution targets to distributed configuration profiles.*

For details, see [Distributed Configs and Launcher](#4.3).

Sources: [hybrid_sft/README.md:33-51]()

---

