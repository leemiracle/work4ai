<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 16 ACE-Step Music Generation · fetched 2026-11-19 -->

# ACE-Step Music Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/core/attention/attention.py](diffsynth/core/attention/attention.py)
- [diffsynth/core/data/operators.py](diffsynth/core/data/operators.py)
- [diffsynth/models/ace_step_conditioner.py](diffsynth/models/ace_step_conditioner.py)
- [diffsynth/models/ace_step_dit.py](diffsynth/models/ace_step_dit.py)
- [diffsynth/models/demucs.py](diffsynth/models/demucs.py)
- [diffsynth/pipelines/ace_step.py](diffsynth/pipelines/ace_step.py)
- [docs/en/Model_Details/ACE-Step.md](docs/en/Model_Details/ACE-Step.md)
- [docs/zh/Model_Details/ACE-Step.md](docs/zh/Model_Details/ACE-Step.md)
- [examples/ace_step/model_training/full/Ace-Step1.5.sh](examples/ace_step/model_training/full/Ace-Step1.5.sh)
- [examples/ace_step/model_training/full/acestep-v15-base.sh](examples/ace_step/model_training/full/acestep-v15-base.sh)
- [examples/ace_step/model_training/full/acestep-v15-sft.sh](examples/ace_step/model_training/full/acestep-v15-sft.sh)
- [examples/ace_step/model_training/full/acestep-v15-turbo-continuous.sh](examples/ace_step/model_training/full/acestep-v15-turbo-continuous.sh)
- [examples/ace_step/model_training/full/acestep-v15-turbo-shift1.sh](examples/ace_step/model_training/full/acestep-v15-turbo-shift1.sh)
- [examples/ace_step/model_training/full/acestep-v15-turbo-shift3.sh](examples/ace_step/model_training/full/acestep-v15-turbo-shift3.sh)
- [pyproject.toml](pyproject.toml)

</details>



ACE-Step 1.5 is a high-performance music generation framework integrated into DiffSynth-Studio. It leverages a Diffusion Transformer (DiT) architecture to perform various audio synthesis tasks, including text-to-music generation, music covering, and audio repainting. The system is built upon modern transformer components, utilizing `Qwen3` architectural patterns for its internal attention and MLP structures.

## System Overview

The ACE-Step ecosystem within DiffSynth-Studio consists of a specialized pipeline (`AceStepPipeline`) and a suite of model components designed for high-fidelity audio processing. The architecture bridges the gap between natural language descriptions and raw audio waveforms through a latent diffusion process.

### Architecture Mapping
The following diagram illustrates how the conceptual music generation components map to specific classes in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["Text Prompt"]
        Lyrics["Lyrics"]
    end

    subgraph "Code Entity Space (diffsynth/models/)"
        TE["AceStepTextEncoder"]
        CE["AceStepConditionEncoder"]
        DiT["AceStepDiTModel"]
        VAE["AceStepVAE"]
        TOK["AceStepTokenizer"]
    end

    subgraph "Pipeline Orchestration"
        Pipe["AceStepPipeline"]
        UnitRunner["unit_runner"]
    end

    Prompt --> TE
    Lyrics --> TE
    TE --> Pipe
    Pipe -- "Orchestrates Units" --> UnitRunner
    UnitRunner --> CE
    UnitRunner --> DiT
    DiT --> VAE
    VAE --> Output["Audio Waveform"]
    TOK -- "Used by VAE" --> VAE
```
Sources: [diffsynth/pipelines/ace_step.py:25-56](), [diffsynth/models/ace_step_dit.py:71-140](), [diffsynth/models/ace_step_conditioner.py:88-134]()

## AceStepPipeline Architecture

The `AceStepPipeline` serves as the primary interface for music generation. It manages the complex interplay between the text encoder, the DiT model, and the VAE. The pipeline supports multiple operational modes:
*   **Text-to-Music**: Generating audio from scratch based on a text description and optional lyrics [diffsynth/pipelines/ace_step.py:92-97]().
*   **Cover**: Re-interpreting an existing audio track while maintaining its structural essence using `src_audio` and `audio_cover_strength` [diffsynth/pipelines/ace_step.py:101-103]().
*   **Repaint**: Targeted editing or completion of specific audio segments via `repainting_ranges` [diffsynth/pipelines/ace_step.py:106-108]().

The pipeline utilizes a sequence of `PipelineUnit` objects, such as `AceStepUnit_PromptEmbedder` and `AceStepUnit_ConditionEmbedder`, to process latent tensors [diffsynth/pipelines/ace_step.py:43-51](). It applies classifier-free guidance (CFG) and iterative denoising via the `FlowMatchScheduler` configured for "ACE-Step" [diffsynth/pipelines/ace_step.py:35-35]().

For details, see [AceStepPipeline Architecture](#16.1).

### Pipeline Data Flow
```mermaid
graph LR
    Input["Prompt / Lyrics"] --> PromptEmbedder["AceStepUnit_PromptEmbedder"]
    PromptEmbedder --> CondEmbedder["AceStepUnit_ConditionEmbedder"]
    CondEmbedder --> DenoiseLoop["model_fn_ace_step (AceStepDiTModel)"]
    DenoiseLoop --> VAE_Dec["AceStepVAE.decode"]
    VAE_Dec --> FinalAudio["Audio Output"]

    subgraph "Scheduling"
        FM["FlowMatchScheduler"]
        FM -.-> DenoiseLoop
    end
```
Sources: [diffsynth/pipelines/ace_step.py:43-52](), [diffsynth/pipelines/ace_step.py:132-169]()

## ACE-Step Model Components and Training

The ACE-Step model family is characterized by its use of the `Qwen3` architecture as a backbone for its components, specifically importing `Qwen3MLP`, `Qwen3RMSNorm`, and `Qwen3RotaryEmbedding` [diffsynth/models/ace_step_dit.py:30-35]().

### Core Model Entities
| Component | Class Name | Responsibility |
| :--- | :--- | :--- |
| **DiT Model** | `AceStepDiTModel` | The core transformer that predicts velocity in the latent space [diffsynth/models/ace_step_dit.py:18-18](). |
| **Condition Encoder** | `AceStepConditionEncoder` | Processes text embeddings and auxiliary conditions into a format suitable for the DiT [diffsynth/models/ace_step_conditioner.py:19-19](). |
| **VAE** | `AceStepVAE` | Compresses audio into latents and reconstructs audio from latents [diffsynth/models/ace_step_vae.py:21-21](). |
| **Tokenizer** | `AceStepTokenizer` | Handles the conversion of audio signals into discrete or continuous representations [diffsynth/models/ace_step_tokenizer.py:22-22](). |
| **Text Encoder** | `AceStepTextEncoder` | Transforms prompts into semantic embeddings using `Qwen3` architecture [diffsynth/models/ace_step_text_encoder.py:20-20](). |

### Training Variants
DiffSynth-Studio supports training multiple variants of ACE-Step, including:
*   **Turbo Variants**: High-speed models like `acestep-v15-turbo-shift1` and `acestep-v15-turbo-shift3` [examples/ace_step/model_training/full/acestep-v15-turbo-shift1.sh:12-12]().
*   **Base and SFT**: Standard base models and Supervised Fine-Tuning (SFT) checkpoints.
*   **Training Methods**: Supports both full parameter training and LoRA training [docs/en/Model_Details/ACE-Step.md:69-76]().

For details, see [ACE-Step Model Components and Training](#16.2).

Sources: [diffsynth/models/ace_step_dit.py:1-70](), [diffsynth/models/ace_step_conditioner.py:1-87](), [examples/ace_step/model_training/full/acestep-v15-turbo-shift3.sh:4-18]()

---

