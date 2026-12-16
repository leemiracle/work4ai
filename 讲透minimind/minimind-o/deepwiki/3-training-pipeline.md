<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind-o · page 3 Training Pipeline · fetched 2026-11-26 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/a2a_training_curves.jpg](images/a2a_training_curves.jpg)
- [images/t2a_training_curves.jpg](images/t2a_training_curves.jpg)
- [images/training_pipeline.jpg](images/training_pipeline.jpg)
- [trainer/train.sh](trainer/train.sh)
- [trainer/train_sft_omni.py](trainer/train_sft_omni.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



The MiniMind-O training pipeline is designed as a multi-stage Supervised Fine-Tuning (SFT) curriculum. It transitions the model from text-to-audio generation (T2A) to full omni-modal interaction (A2A and I2T). The pipeline leverages distributed training, mixed precision, and a unique "Talker warm-start" strategy to efficiently align multimodal inputs with the model's latent space.

### Pipeline Overview

The training process is orchestrated by `train_sft_omni.py`, which supports three primary training modes: `audio_proj` (aligning audio features), `vision_proj` (aligning visual features), and `all` (full parameter tuning) [trainer/train_sft_omni.py:155-157]().

#### Training Workflow
The following diagram illustrates the progression from data ingestion to the evolution of the `MiniMindOmni` model state.

**Training Flow and Code Entity Mapping**
```mermaid
graph TD
    subgraph "Data_Preparation"
        A["sft_t2a.parquet"] --> D["OmniDataset"]
        B["sft_a2a.parquet"] --> D["OmniDataset"]
        C["sft_i2t.parquet"] --> D["OmniDataset"]
    end

    subgraph "Training_Orchestration_[train_sft_omni.py]"
        D --> E["omni_collate_fn"]
        E --> F["train_epoch()"]
        F --> G["Loss_Calculation"]
        G --> H["Text_Loss_(CE)"]
        G --> I["Audio_Loss_(8-layer_CE)"]
    end

    subgraph "Model_State_Evolution"
        J["LLM_Weights"] -- "init_omni_model" --> K["MiniMindOmni"]
        K -- "T2A_Stage" --> L["sft_zero.pth"]
        L -- "A2A/I2T_Stage" --> M["sft_omni.pth"]
    end

    F -.-> |"Update_Params"| K
```
**Sources:** [trainer/train_sft_omni.py:25-49](), [trainer/train_sft_omni.py:52-138](), [trainer/train.sh:23-25](), [trainer/trainer_utils.py:66-91]()

---

### Three-Stage SFT Approach

The training is divided into three distinct stages to ensure stable convergence and effective multimodal alignment.

1.  **Stage 1: Text-to-Audio (T2A):** Focuses on teaching the `TalkerHead` to generate Mimi acoustic codes from text tokens. This establishes the foundation for the model's "voice" [trainer/train.sh:3]().
2.  **Stage 2: Audio-to-Audio (A2A):** Introduces the `MMAudioProjector`. Initial sub-steps often freeze the backbone and only train the projector (`--mode audio_proj`) before moving to full-parameter fine-tuning [trainer/train.sh:4-5]().
3.  **Stage 3: Image-to-Text (I2T):** Integrates the `MMVisionProjector` to allow the model to perceive images and respond via text or audio [trainer/train.sh:6-7]().

The execution of these stages is defined in `train.sh` [trainer/train.sh:1-25]().

For details on the dataset structure and sequence construction, see [Dataset: OmniDataset](#3.1).

---

### Distributed Training and Utilities

MiniMind-O utilizes PyTorch Distributed Data Parallel (DDP) for scaling across multiple GPUs.

*   **Distributed Setup:** `init_distributed_mode` initializes the NCCL backend and sets the local rank [trainer/trainer_utils.py:31-38]().
*   **Checkpointing:** The `omni_checkpoint` function manages saving both the "clean" model weights (stripping external encoders like `audio_encoder` to save space) and the full resume state [trainer/trainer_utils.py:108-163]().
*   **Talker Warm-Start:** During the first initialization, if the `Talker` layers are uninitialized, `init_omni_model` copies weights from the top layers of the `Thinker` (LLM) to the `Talker` to provide a strong semantic starting point [trainer/trainer_utils.py:82-90]().
*   **Freeze Strategies:** The trainer supports freezing the entire backbone (`all`) or all but the last layer (`last1`) to facilitate efficient projector alignment [trainer/trainer_utils.py:92-104]().

**Distributed Training Architecture**
```mermaid
graph LR
    subgraph "DDP_Environment"
        P1["Process_0_(Main)"]
        P2["Process_1"]
        P3["Process_N"]
    end

    subgraph "Trainer_Utilities_[trainer_utils.py]"
        U1["get_lr_(Cosine)"]
        U2["SkipBatchSampler"]
        U3["omni_checkpoint"]
    end

    P1 --> U3
    P1 & P2 & P3 --> U1
    P1 & P2 & P3 --> U2
    
    subgraph "Weight_Management"
        W1["thinker.layers"] -- "init_omni_model_(Copy)" --> W2["talker.layers"]
    end
    
    P1 -.-> W1
```
**Sources:** [trainer/trainer_utils.py:26-28](), [trainer/trainer_utils.py:31-38](), [trainer/trainer_utils.py:82-90](), [trainer/trainer_utils.py:108-127]()

For more information on optimization parameters and command-line arguments, see [Training Script and Stages (train_sft_omni.py)](#3.2).

---

### Training Components

| Component | File | Responsibility |
| :--- | :--- | :--- |
| **Orchestrator** | `train_sft_omni.py` | Implements the `train_epoch` loop, loss weighting (including `stop_mask` for audio), and gradient accumulation [trainer/train_sft_omni.py:52-138](). |
| **Dataset Loader** | `omni_dataset.py` | Handles Parquet loading, `augment_wav` (noise, speed, reverb), and `augment_mel` (SpecAugment) [dataset/omni_dataset.py:44-147](). |
| **Optimization** | `trainer_utils.py` | Cosine learning rate scheduling (`get_lr`) and distributed initialization [trainer/trainer_utils.py:26-38](). |
| **Shell Script** | `train.sh` | Provides the curriculum sequences and hyperparameters for both Dense and MoE model variants [trainer/train.sh:1-25](). |

For a deep dive into the helper functions and weight initialization logic, see [Trainer Utilities (trainer_utils.py)](#3.3).

---

