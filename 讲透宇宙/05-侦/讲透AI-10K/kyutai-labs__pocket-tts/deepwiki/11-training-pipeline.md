<!-- source: DeepWiki mcp.deepwiki.com · repo kyutai-labs/pocket-tts · page 11 Training Pipeline · fetched 2026-11-19 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/README.md](training/README.md)
- [training/args.py](training/args.py)
- [training/distributed.py](training/distributed.py)
- [training/train.py](training/train.py)

</details>



The `training/` subproject provides an end-to-end training pipeline for Pocket TTS, following the CALM (Continuous Acoustic Language Modeling) architecture [training/README.md:1-5]. It enables training models from scratch, fine-tuning existing checkpoints, distilling teacher models, and running reinforcement learning from feedback (REFL) [training/README.md:3, training/args.py:85-107]. 

The training pipeline integrates data preparation manifests, distributed execution under PyTorch DDP, advanced optimizers like Muon, and evaluation suites tracking Word Error Rate (WER), speaker similarity, and UTMOS [training/train.py:24-41, training/args.py:56-82, training/README.md:50].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SpeechAudioAndTranscripts"] --> B["ForcedAlignmentAndManifests"]
    end
    subgraph "Code Entity Space"
        B --> C["DataArgs" --> "training/args.py"]
        C --> D["DataLoader" --> "training/dataloader/__init__.py"]
        D --> E["TrainableTTS" --> "training/modules/model.py"]
        E --> F["TrainArgs" --> "training/train.py"]
    end
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [training/README.md:1-125](), [training/args.py:16-47](), [training/train.py:28-56]()*

---

## 11.1 Training Loop and Configuration

The training orchestration is driven by `training/train.py`, which handles configuration validation, distributed process initialization, model instantiation, and the main training loop [training/train.py:80-173]. Configuration schemas are centralized in `training/args.py` via dataclasses such as `TrainArgs`, `DataArgs`, `FlowArgs`, `OptimArgs`, and `ReflArgs` [training/args.py:15-115]. 

Distributed training is managed via PyTorch `DistributedDataParallel` (DDP) or rank-aware gradient handling [training/train.py:26, 150-156]. Optimization leverages a hybrid strategy combining AdamW with the Muon optimizer (Newton-Schulz orthogonalized momentum) for 2D backbone weights [training/args.py:56-82]. Checkpointing and Exponential Moving Average (EMA) weights are handled natively to ensure stable training states [training/train.py:30, 135].

For details, see [Training Loop and Configuration](#11.1).

*Sources: [training/train.py:63-173](), [training/args.py:15-115]() *

---

## 11.2 Data Pipeline

The data preparation and ingestion layer converts raw audio transcripts into structured training inputs. Datasets are defined using JSONL manifests pointing to audio files, transcripts, and precomputed word boundaries [training/README.md:84-125]. To maximize throughput, the `DataLoader` and `SubprocessDataLoader` implement multi-process shard loading and bucketing strategies based on utterance lengths [training/train.py:31, training/args.py:34-45].

Additionally, the pipeline supports precomputing Mimi audio codec latents on first run to avoid runtime encoding bottlenecks, alongside automated scripts for text tokenization and forced alignment [training/args.py:42-45, training/README.md:98-128].

For details, see [Data Pipeline](#11.2).

*Sources: [training/train.py:31](), [training/args.py:16-46](), [training/README.md:84-129]()*

---

## 11.3 Model Builders and Distillation

Model construction is handled by `build_models` in `training/modules/builders.py`, instantiating the `TrainableTTS` architecture which combines the FlowLM transformer backbone with Mimi audio codec modules [training/train.py:42-43, 121]. This module supports building models from scratch or warm-starting from pretrained checkpoints [training/args.py:125-128].

Advanced training paradigms include classifier-free guidance (CFG) distillation, depth distillation to compress model layers, and REFL (Reward Fine-Learning) which rolls out predictions and optimizes rewards using perceptual metrics like UTMOS and text CTC scores [training/args.py:85-107].

For details, see [Model Builders and Distillation](#11.3).

*Sources: [training/train.py:42-44, 121](), [training/args.py:85-107]() *

---

## 11.4 Evaluation and Release Checks

To ensure quality control prior to releasing checkpoints, the `training/` pipeline features automated evaluation tools. These scripts evaluate validation datasets against metrics such as Word Error Rate (WER) using ASR models, speaker similarity via embedding comparisons, and subjective audio quality scoring via UTMOS [training/README.md:50]. 

The evaluation framework also includes checkpoint shrinking utilities to strip optimizer states for inference distribution, alongside regression test suites integrated into continuous integration workflows [training/README.md:50].

For details, see [Evaluation and Release Checks](#11.4).

*Sources: [training/README.md:50]*

---

```mermaid
graph TD
    subgraph "Execution Pipeline"
        G["Run dataclass" --> "training/train.py"] --> H["init_distributed" --> "training/distributed.py"]
        H --> I["build_models" --> "training/modules/builders.py"]
        I --> J["build_optimizer" --> "training/train_utils.py"]
        J --> K["DDP / Distributed" --> "training/train.py"]
        K --> L["EMA and Checkpointing" --> "training/checkpointing.py"]
    end
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
    style K fill:#fff,stroke:#000,stroke-width:1px
    style L fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [training/train.py:63-173](), [training/distributed.py:41-48](), [training/checkpointing.py:1-30]() *

---

