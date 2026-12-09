<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS · page 9 Fine-tuning and Training · fetched 2026-12-09 -->

# Fine-tuning and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moss_tts_delay/finetuning/README.md](moss_tts_delay/finetuning/README.md)
- [moss_tts_delay/finetuning/README_zh.md](moss_tts_delay/finetuning/README_zh.md)
- [moss_tts_delay/finetuning/sft.py](moss_tts_delay/finetuning/sft.py)
- [moss_tts_local/finetuning/sft.py](moss_tts_local/finetuning/sft.py)
- [moss_tts_realtime/finetuning/README.md](moss_tts_realtime/finetuning/README.md)
- [moss_tts_realtime/finetuning/README_zh.md](moss_tts_realtime/finetuning/README_zh.md)
- [pyproject.toml](pyproject.toml)

</details>



MOSS-TTS provides a comprehensive Supervised Fine-Tuning (SFT) framework designed to adapt its multi-modal foundation models to specific voices, styles, or tasks. The framework is built on `accelerate` and supports scaling from single-GPU hobbyist setups to multi-node industrial clusters using FSDP or DeepSpeed ZeRO-3.

### Unified Training Workflow

Across all architectures, the training pipeline follows a consistent three-step process:
1.  **Data Preparation**: Using `prepare_data.py` to pre-calculate audio codes using the `MOSS-Audio-Tokenizer` (Cat) to save compute during training [moss_tts_delay/finetuning/README.md:106-117]().
2.  **Dataset Mapping**: Organizing text and audio pairs into a JSONL format that maps to `processor.build_user_message()` [moss_tts_delay/finetuning/README.md:31-35]().
3.  **Distributed Training**: Executing `sft.py` via `accelerate launch` with configurations for DDP, FSDP, or ZeRO-3 [moss_tts_delay/finetuning/README.md:161-235]().

### Architecture to Training Entity Mapping

The following diagram illustrates how high-level training concepts map to specific code entities within the MOSS-TTS repository.

**Training System Architecture**
```mermaid
graph TD
    subgraph "Data Preparation Space"
        A["JSONL Input"] --> B["prepare_data.py"]
        B --> C["MossAudioTokenizer"]
        C --> D["Rank-Sharded JSONL"]
    end

    subgraph "Training Core"
        D --> E["MossTTSSFTDataset"]
        E --> F["DataLoader"]
        F --> G["sft.py (Main Loop)"]
        G --> H["MossTTSDelayModel"]
    end

    subgraph "Optimization & Scaling"
        G --> I["accelerate.Accelerator"]
        I --> J["FSDP / DeepSpeed"]
        G --> K["AdamW Optimizer"]
    end
    
    style H stroke-width:4px
    style G stroke-width:4px
```
Sources: [moss_tts_delay/finetuning/sft.py:28-43](), [moss_tts_delay/finetuning/README.md:5-9]()

### Training Configurations and Requirements

To enable fine-tuning, the environment must be installed with specific dependency groups defined in `pyproject.toml`.

| Dependency Group | Key Packages | Use Case |
| :--- | :--- | :--- |
| `finetune` | `accelerate`, `wandb` | Standard SFT and DDP training [pyproject.toml:33-36]() |
| `finetune-deepspeed` | `deepspeed` | Memory-efficient ZeRO-3 training for 8B models [pyproject.toml:37-41]() |
| `flash-attn` | `flash-attn` | Hardware acceleration for long-sequence training [pyproject.toml:31-32]() |

### Architecture-Specific Guides

MOSS-TTS supports fine-tuning across its three primary architectural variants. Each variant has specific data format requirements and optimization strategies.

#### [MossTTSDelay Fine-tuning](#9.1)
The flagship pipeline for the 8B foundation model and specialized variants like `MOSS-TTSD` (Dialogue) and `MOSS-SoundEffect`. It emphasizes **channelwise loss weighting** [moss_tts_delay/finetuning/sft.py:131-139]() to balance text and multi-head audio code prediction.
For details, see [MossTTSDelay Fine-tuning](#9.1).

#### [MossTTSLocal Fine-tuning](#9.2)
Optimized for the 1.7B Local Transformer architecture. This pipeline focuses on efficient training of the Global-Local hierarchical structure and handles variable bitrates through specific sequence considerations.
For details, see [MossTTSLocal Fine-tuning](#9.2).

#### [MossTTSRealtime Fine-tuning](#9.3)
Designed for low-latency streaming models. The data format uses a `conversations` multi-turn structure [moss_tts_realtime/finetuning/README.md:30-31]() to maintain context awareness and KV-cache efficiency during synthesized dialogue.
For details, see [MossTTSRealtime Fine-tuning](#9.3).

#### [LoRA and Community Fine-tuning](#9.4)
Covers Parameter-Efficient Fine-Tuning (PEFT) methods. This includes instructions for using LoRA adapters to adapt models with minimal VRAM requirements, referencing community implementations like the Norwegian LoRA adapter.
For details, see [LoRA and Community Fine-tuning](#9.4).

### Cross-Model Entity Relationships

This diagram shows how different training scripts interact with the core model classes across the repository.

**Model-Training Interaction**
```mermaid
graph LR
    subgraph "Finetuning Scripts"
        SFT_D["moss_tts_delay/finetuning/sft.py"]
        SFT_L["moss_tts_local/finetuning/sft.py"]
        SFT_R["moss_tts_realtime/finetuning/sft.py"]
    end

    subgraph "Core Modeling Entities"
        MDM["MossTTSDelayModel"]
        MDP["MossTTSDelayProcessor"]
    end

    SFT_D -- "instantiates" --> MDM
    SFT_D -- "uses" --> MDP
    SFT_L -- "imports" --> MDM
    SFT_R -- "trains" --> MDM

    subgraph "Data Entities"
        DS["MossTTSSFTDataset"]
    end

    SFT_D -- "wraps" --> DS
    SFT_L -- "wraps" --> DS
```
Sources: [moss_tts_delay/finetuning/sft.py:41-43](), [moss_tts_local/finetuning/sft.py:41-43]()

---

