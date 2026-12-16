<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Speech · page 1 NeMo Speech — Project Overview · fetched 2026-11-19 -->

# NeMo Speech — Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/asr/asr_checkpoints.rst](docs/source/asr/asr_checkpoints.rst)
- [docs/source/asr/featured_models.rst](docs/source/asr/featured_models.rst)
- [docs/source/asr/intro.rst](docs/source/asr/intro.rst)
- [docs/source/core/core.rst](docs/source/core/core.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/speechlm2/intro.rst](docs/source/speechlm2/intro.rst)
- [docs/source/speechlm2/nemotron_transcribe.rst](docs/source/speechlm2/nemotron_transcribe.rst)
- [docs/source/speechlm2/vllm_serving.rst](docs/source/speechlm2/vllm_serving.rst)
- [docs/source/starthere/choosing_a_model.rst](docs/source/starthere/choosing_a_model.rst)
- [docs/source/starthere/ten_minutes.rst](docs/source/starthere/ten_minutes.rst)
- [nemo/collections/tts/g2p/models/ctc.py](nemo/collections/tts/g2p/models/ctc.py)
- [nemo/core/classes/modelPT.py](nemo/core/classes/modelPT.py)
- [nemo/core/connectors/save_restore_connector.py](nemo/core/connectors/save_restore_connector.py)
- [tests/core/test_artifact_paths.py](tests/core/test_artifact_paths.py)
- [tests/core/test_g2p_artifact_compatibility.py](tests/core/test_g2p_artifact_compatibility.py)
- [tests/core/test_restored_artifacts.py](tests/core/test_restored_artifacts.py)
- [tests/core/test_save_restore.py](tests/core/test_save_restore.py)

</details>



NVIDIA NeMo Speech is an open-source toolkit for speech, audio, and multimodal language model research, bridging the gap between experimentation and production deployment [docs/source/index.rst:4-4](). It provides a modular framework for building state-of-the-art models across Automatic Speech Recognition (ASR), Text-to-Speech (TTS), Audio Processing, and Speech Language Modeling (SpeechLM2) [docs/source/index.rst:22-53]().

The project leverages **PyTorch Lightning** for scalable multi-GPU/multi-node training, **Hydra** and **OmegaConf** for YAML-based configuration management, and **NeMo Core** abstractions like `ModelPT` and `NeuralModule` [docs/source/core/core.rst:17-66]().

Sources: [docs/source/index.rst:4-65](), [docs/source/core/core.rst:17-66]()

## System Architecture and Tech Stack

NeMo Speech is built around a model-centric design philosophy where a `ModelPT` instance encapsulates neural network weights, data loaders, preprocessing pipelines, optimizers, and tokenizers into a single self-contained unit [docs/source/core/core.rst:7-16]().

### Core Technologies
*   **PyTorch Lightning**: Decouples conversational AI models from training boilerplate via `LightningModule` and `Trainer` [docs/source/core/core.rst:52-66]().
*   **Hydra & OmegaConf**: Manages hierarchical configurations for both models and training parameters [docs/source/core/core.rst:17-17]().
*   **SaveRestoreConnector**: Serializes and deserializes `.nemo` model archives containing `model_config.yaml` and `model_weights.ckpt` [nemo/core/connectors/save_restore_connector.py:44-74]().

### Code-to-Concept Mapping

**Diagram: Speech Task Mapping to Code Entities**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["'Convert audio to text'"]
        B["'Generate speech from text'"]
        C["'Understand speech with LLM'"]
        D["'Clean noisy audio'"]
    end

    subgraph "Code_Entity_Space"
        ASR["nemo.collections.asr"]
        TTS["nemo.collections.tts"]
        SLM["nemo.collections.speechlm2"]
        AUD["nemo.collections.audio"]
    end

    subgraph "Primary_Model_Classes"
        CTC["EncDecCTCModel"]
        FP["FastPitchModel"]
        SALM["SALMAutomodel"]
        A2A["AudioToAudioModel"]
    end

    A --> ASR
    B --> TTS
    C --> SLM
    D --> AUD

    ASR --> CTC
    TTS --> FP
    SLM --> SALM
    AUD --> A2A
```
Sources: [docs/source/index.rst:22-47](), [docs/source/core/core.rst:34-42]()

## Active Collections

NeMo is organized into functional collections, each grouping specialized models and infrastructure for a specific domain [docs/source/index.rst:109-121]().

| Collection | Focus Area | Key Components |
| :--- | :--- | :--- |
| **ASR** | Speech-to-Text | CTC, RNN-T, TDT, Canary (AED), Conformer encoders, Speaker Recognition [docs/source/index.rst:23-36]() |
| **TTS** | Text-to-Speech | FastPitch, MagpieTTS, HifiGAN vocoder, AudioCodec, G2P tokenizers [docs/source/index.rst:28-32]() |
| **Audio** | Signal Processing | Mask-based enhancement, score-based models, STFT/SI-SNR losses [docs/source/index.rst:43-47]() |
| **SpeechLM2** | Multimodal LLM | SALM, SALMAutomodel, Duplex models, vLLM serving plugin [docs/source/index.rst:38-42]() |
| **Common** | Shared Infrastructure | Lhotse data integration, tokenizers, metrics, dataset scripts [docs/source/index.rst:135-151]() |

Sources: [docs/source/index.rst:22-53]()

## Framework Hierarchy

**Diagram: Framework Class Hierarchy**
```mermaid
graph BT
    subgraph "PyTorch_Lightning"
        PL["LightningModule"]
    end

    subgraph "NeMo_Core"
        NM["NeuralModule"]
        MPT["ModelPT"]
    end

    subgraph "Domain_Collections"
        ASRM["ASRModel"]
        TTSM["TTSModel"]
    end

    subgraph "Concrete_Implementations"
        CN["EncDecCTCModel"]
        FPM["FastPitchModel"]
        MAG["MagpieTTSModel"]
    end

    MPT -- "inherits" --> PL
    ASRM -- "inherits" --> MPT
    TTSM -- "inherits" --> MPT
    CN -- "inherits" --> ASRM
    FPM -- "inherits" --> TTSM
    MAG -- "inherits" --> TTSM
    NM -- "used by" --> MPT
```
Sources: [nemo/core/classes/modelPT.py:60-63](), [docs/source/core/core.rst:68-75]()

## Navigation and Child Sections

For detailed technical guides and reference documentation, explore the child sections below:

*   **[Installation and Environment Setup](#1.1)** — Covers all installation paths: `uv` (recommended), `pip`, Docker, dependency extras (`core`, `asr`, `tts`, `audio`, `speechlm2`, `compiled`, `compiled-a100`), GPU targets, and the `uv.lock` reproducibility guarantee.
*   **[Repository Layout and Contribution Guide](#1.2)** — Explains top-level directory structures (`nemo/`, `examples/`, `scripts/`, `tests/`, `tools/`, `tutorials/`, `docs/`), the Hydra entry-point pattern, code style rules, and CI conventions.
*   **[Tutorials and AI Agent Skills](#1.3)** — Covers the `tutorials/` notebook collection (ASR, TTS, audio, speaker tasks, SpeechLM2 fine-tuning) and `.claude/skills/` agent workflows.

Sources: [docs/source/index.rst:85-95]()

---

