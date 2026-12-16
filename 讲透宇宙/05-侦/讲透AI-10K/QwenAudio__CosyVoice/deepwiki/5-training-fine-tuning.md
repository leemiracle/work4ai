<!-- source: DeepWiki mcp.deepwiki.com · repo QwenAudio/CosyVoice · page 5 Training & Fine-Tuning · fetched 2026-11-19 -->

# Training & Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosyvoice/bin/train.py](cosyvoice/bin/train.py)
- [cosyvoice/dataset/dataset.py](cosyvoice/dataset/dataset.py)
- [cosyvoice/utils/train_utils.py](cosyvoice/utils/train_utils.py)
- [examples/libritts/cosyvoice/local/prepare_data.py](examples/libritts/cosyvoice/local/prepare_data.py)
- [examples/libritts/cosyvoice2/run.sh](examples/libritts/cosyvoice2/run.sh)
- [examples/libritts/cosyvoice2/run_dpo.sh](examples/libritts/cosyvoice2/run_dpo.sh)
- [examples/libritts/cosyvoice3/run.sh](examples/libritts/cosyvoice3/run.sh)
- [tools/make_parquet_list.py](tools/make_parquet_list.py)

</details>



This page provides a high-level overview of the CosyVoice training system. The pipeline is designed to support large-scale multi-stage training across different model architectures (LLM, Flow, and HiFiGAN) and includes advanced reinforcement learning techniques like DPO and GRPO for preference alignment.

## Training Pipeline Overview

The CosyVoice training workflow typically follows a multi-stage process where each component of the neural pipeline is trained or fine-tuned. The system supports three primary model targets:
*   **LLM**: Generates speech tokens from text and speaker embeddings.
*   **Flow**: Generates acoustic features (Mel-spectrograms) from speech tokens.
*   **HiFiGAN**: Synthesizes the final waveform from acoustic features.

Training is orchestrated via `cosyvoice/bin/train.py` [cosyvoice/bin/train.py:98-175](), which dynamically loads model configurations from YAML files (e.g., `cosyvoice2.yaml`) using `hyperpyyaml` [cosyvoice/bin/train.py:111-112]().

### Training Engine Architecture
The system supports two primary distributed training engines:
1.  **Native PyTorch DDP**: Standard `DistributedDataParallel` implementation [cosyvoice/utils/train_utils.py:97-100]().
2.  **DeepSpeed**: Supports ZeRO-2 optimization for memory-efficient training of larger models [cosyvoice/utils/train_utils.py:101-108]().

### Training Logic Flow
The following diagram illustrates the relationship between the training CLI and the underlying utility classes.

Title: Training System Entity Relationship
```mermaid
graph TD
    subgraph "CLI Layer"
        TRAIN_PY["cosyvoice/bin/train.py"]
    end

    subgraph "Execution & Utilities"
        EXECUTOR["Executor Class"]
        TRAIN_UTILS["train_utils.py"]
        DATASET["Dataset Class"]
    end

    subgraph "Models"
        LLM["TransformerLM / Qwen2LM"]
        FLOW["MaskedDiffWithXvec"]
        HIFT["HiFTGenerator"]
    end

    TRAIN_PY -->|"init_distributed()"| TRAIN_UTILS
    TRAIN_PY -->|"init_dataset_and_dataloader()"| DATASET
    TRAIN_PY -->|"wrap_cuda_model()"| TRAIN_UTILS
    TRAIN_PY -->|"execute training loop"| EXECUTOR
    EXECUTOR -->|"batch_forward()"| LLM
    EXECUTOR -->|"batch_forward()"| FLOW
    EXECUTOR -->|"batch_forward()"| HIFT
```
Sources: [cosyvoice/bin/train.py:31-37](), [cosyvoice/bin/train.py:118-122](), [cosyvoice/bin/train.py:173](), [cosyvoice/utils/train_utils.py:39-50]()

## Data Pipeline & Preparation

CosyVoice uses a sophisticated data pipeline centered around Parquet shards for efficient large-scale training. Data is first processed into Kaldi-style manifests (`wav.scp`, `text`, `utt2spk`) before being converted into Parquet files that store raw audio, text, speaker embeddings, and speech tokens.

Key components include:
*   **Feature Extraction**: Offline extraction of speaker embeddings (CAM++) and speech tokens (Whisper-based) via ONNX tools [examples/libritts/cosyvoice3/run.sh:29-43]().
*   **Parquet Sharding**: `make_parquet_list.py` packages processed features into `.tar` Parquet files for high-throughput I/O [tools/make_parquet_list.py:26-55]().
*   **Streaming Dataset**: The `Dataset` class implements an `IterableDataset` pattern with `Processor` chains to handle online augmentation and tokenization [cosyvoice/dataset/dataset.py:125-155]().

For details, see [Data Pipeline & Preparation](#5.1).

Sources: [examples/libritts/cosyvoice3/run.sh:19-54](), [tools/make_parquet_list.py:109-129](), [cosyvoice/dataset/dataset.py:26-50]()

## Training Execution & Configuration

Training is executed through `torchrun` and configured via hierarchical YAML files. The system manages complex scheduling, including WarmupLR and NoamHoldAnnealing, and supports Automatic Mixed Precision (AMP).

### Training Process Flow
Title: Training Execution Sequence
```mermaid
sequenceDiagram
    participant CLI as cosyvoice/bin/train.py
    participant UTILS as train_utils.py
    participant DS as Dataset/DataLoader
    participant MDL as Model (LLM/Flow/HiFT)
    participant OPT as Optimizer/Scheduler

    CLI->>UTILS: init_distributed()
    CLI->>DS: init_dataset_and_dataloader()
    CLI->>MDL: Load Checkpoint (strict=False)
    CLI->>UTILS: wrap_cuda_model (DDP/DeepSpeed)
    CLI->>OPT: init_optimizer_and_scheduler()
    loop Every Epoch
        CLI->>DS: set_epoch()
        loop Every Batch
            CLI->>MDL: forward()
            CLI->>OPT: step()
        end
        CLI->>UTILS: save_model()
    end
```
Sources: [cosyvoice/bin/train.py:118-159](), [cosyvoice/utils/train_utils.py:94-108](), [cosyvoice/utils/train_utils.py:111-150]()

For details, see [Training Execution & Configuration](#5.2).

## RL Fine-Tuning (DPO & GRPO)

CosyVoice supports advanced preference-based optimization to improve speech quality and instruction following.

*   **DPO (Direct Preference Optimization)**: Used primarily for the LLM stage. It requires a reference model and a dataset of "chosen" vs "rejected" speech tokens [cosyvoice/bin/train.py:162-170](). The `DPOLoss` is used to align the model with preferred speech patterns [cosyvoice/utils/losses.py:30]().
*   **GRPO (Group Relative Policy Optimization)**: A reinforcement learning loop used in CosyVoice3 to optimize for lower Phoneme Error Rates (PER) and better prosody using an ASR-based reward system.

For details, see [DPO & GRPO Reinforcement Learning Fine-Tuning](#5.3).

Sources: [cosyvoice/bin/train.py:79-82](), [examples/libritts/cosyvoice2/run_dpo.sh:27-34](), [examples/libritts/cosyvoice2/run_dpo.sh:79-103]()

---

