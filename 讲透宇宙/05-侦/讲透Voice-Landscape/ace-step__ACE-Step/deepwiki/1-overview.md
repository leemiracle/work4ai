<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [acestep/__init__.py](acestep/__init__.py)
- [acestep/models/__init__.py](acestep/models/__init__.py)
- [assets/ACE-Step_framework.png](assets/ACE-Step_framework.png)
- [assets/acestep_tech_report.pdf](assets/acestep_tech_report.pdf)
- [assets/application_map.png](assets/application_map.png)
- [assets/cpu_offload_performance.png](assets/cpu_offload_performance.png)
- [assets/rap_machine_demo.gif](assets/rap_machine_demo.gif)
- [assets/train_demo.gif](assets/train_demo.gif)
- [setup.py](setup.py)

</details>



ACE-Step is an open-source foundation model for music generation that combines diffusion-based synthesis with a Deep Compression AutoEncoder (DCAE) and a lightweight linear transformer. The system achieves state-of-the-art performance in generating up to 4 minutes of music with high fidelity, supporting multilingual lyrics, fine-grained control mechanisms, and multiple generation tasks.

This document provides a high-level overview of the ACE-Step architecture, its core components, and how they work together. For detailed information about specific subsystems:
- Installation and setup instructions: see [Installation and Setup](#1.1)
- Detailed feature descriptions: see [Key Features and Capabilities](#1.2)
- Pipeline architecture and generation tasks: see [ACEStepPipeline](#2)
- Model internals: see [Model Components](#3)
- Training and fine-tuning: see [Training System](#5)

Sources: [README.md:1-39](), [setup.py:1-35]()

---

## What is ACE-Step?

ACE-Step addresses key limitations in existing music generation approaches by bridging the trade-offs between generation speed, musical coherence, and controllability. The system integrates:

- **Diffusion-based generation** using flow-matching for fast synthesis (15× faster than LLM-based baselines) [README.md:27-29]()
- **Sana's Deep Compression AutoEncoder (DCAE)** for efficient audio-to-latent conversion [README.md:29-30]()
- **Lightweight linear transformer** (28 layers) with RoPE position encoding [README.md:29-30]()
- **MERT and mHuBERT alignment** (REPA) for semantic coherence during training [README.md:29-30]()

The model synthesizes 4 minutes of music in ~20 seconds on an A100 GPU while maintaining superior musical coherence, lyric alignment, and acoustic detail preservation compared to existing approaches [README.md:29-30]().

**Key Capabilities:**
- **Multilingual support**: 19 languages with strong performance in English, Chinese, Russian, Spanish, Japanese, German, French, Portuguese, Italian, Korean [README.md:91-94]()
- **Multiple generation tasks**: text2music, retake (variations), repaint (segment regeneration), edit (lyric/style modification), extend (duration extension), audio2audio (reference-guided) [README.md:108-127]()
- **Advanced control**: Voice cloning, lyric editing, remixing, track generation (e.g., lyric2vocal, singing2accompaniment) [README.md:29-31]()
- **LoRA fine-tuning**: Enables domain-specific applications like the Chinese Rap model without full model retraining [README.md:42-44]()

Sources: [README.md:24-32](), [README.md:75-158]()

---

## System Architecture

```mermaid
graph TB
    subgraph UI["User Interfaces"]
        CLI["CLI Command<br/>acestep.gui:main"]
        GRADIO["Gradio Web UI<br/>acestep/gui.py"]
        COLAB["Colab Notebook<br/>inference.ipynb"]
    end
    
    subgraph CORE["ACEStepPipeline<br/>acestep/pipeline.py"]
        PIPELINE["ACEStepPipeline<br/>Main Orchestrator"]
        
        subgraph MODELS["Model Components"]
            TRANSFORMER["ACEStepTransformer2DModel<br/>acestep/models/transformer.py"]
            DCAE["MusicDCAE<br/>acestep/models/dcae.py"]
            TEXTENC["UMT5EncoderModel<br/>acestep/models/text_encoder.py"]
        end
        
        subgraph PROC["Processing Modules"]
            SCHEDULER["FlowMatchEulerDiscreteScheduler<br/>FlowMatchHeunDiscreteScheduler<br/>PingPongFlowScheduler"]
            GUIDANCE["APGGuidance<br/>CFGGuidance<br/>DoubleConditionGuidance"]
            LYRIC["VoiceBpeTokenizer<br/>acestep/models/lyrics_utils/"]
        end
    end
    
    subgraph TRAIN["Training System<br/>acestep/train/"]
        TRAINER["trainer.py<br/>PyTorch Lightning"]
        LORA["LoRA Fine-tuning<br/>peft Integration"]
        SSL["SSL Models<br/>MERT + mHuBERT"]
    end
    
    subgraph DATA["Data Layer"]
        DATASET["Text2MusicDataset<br/>HuggingFace Format"]
        SAMPLES["Example Configs<br/>examples/input_params/"]
    end
    
    CLI --> PIPELINE
    GRADIO --> PIPELINE
    COLAB --> PIPELINE
    
    PIPELINE --> TRANSFORMER
    PIPELINE --> DCAE
    PIPELINE --> TEXTENC
    PIPELINE --> SCHEDULER
    PIPELINE --> GUIDANCE
    PIPELINE --> LYRIC
    
    TRAINER --> TRANSFORMER
    TRAINER --> LORA
    TRAINER --> SSL
    TRAINER --> DATASET
    
    SAMPLES --> PIPELINE
    SAMPLES --> GRADIO
    
    LORA -.->|Fine-tuned Models| PIPELINE
    DATASET -.->|Training Data| TRAINER
```

**Architecture Overview:**

The system is organized around the `ACEStepPipeline` class, which serves as the central orchestrator for music generation. The pipeline integrates three core neural network models, multiple processing modules, and provides consistent access through user-facing interfaces.

**Core Models:**
- `ACEStepTransformer2DModel`: 3.5B parameter diffusion transformer for noise prediction in latent space.
- `MusicDCAE`: Bidirectional autoencoder for audio ↔ latent representation conversion.
- `UMT5EncoderModel`: Text encoder for processing prompt descriptions.

**Processing Modules:**
- **Schedulers**: Includes `PingPongFlowScheduler` for improved consistency [README.md:40-41]().
- **Guidance**: Techniques like APG and CFG for conditioning control.
- **Lyric Processing**: `VoiceBpeTokenizer` with multilingual support and `vocab.json` mapping [setup.py:25]().

**Training System:**
- Supports LoRA adaptation for sub-tasks (e.g., pure vocal generation via `Lyric2Vocal`) [README.md:130-133]().
- Integration with `peft` for efficient training [setup.py:29]().

Sources: [README.md:25-31](), [setup.py:18-34]()

---

## Core Components Mapping

```mermaid
graph TB
    subgraph PIPE["acestep.pipeline.ACEStepPipeline"]
        INIT["__init__()<br/>Load models from checkpoints"]
        T2M["text2music()<br/>Generate from text+lyrics"]
        RETAKE["retake()<br/>Generate variations"]
        REPAINT["repaint()<br/>Regenerate segments"]
        EDIT["edit()<br/>Modify lyrics/style"]
        EXTEND["extend()<br/>Extend duration"]
        A2A["audio2audio()<br/>Reference-guided"]
        ENCODE["encode_audio()<br/>Audio → Latents"]
        DECODE["decode_latents()<br/>Latents → Audio"]
    end
    
    subgraph TRANS["acestep.models.transformer.ACEStepTransformer2DModel"]
        FORWARD["forward()<br/>Noise prediction"]
        LAYERS["28 × TransformerBlock"]
        ROPE["Qwen2RotaryEmbedding"]
        ATTN["Attention + Cross-Attention"]
        SSL_HEADS["MERT/mHuBERT Projection Heads"]
    end
    
    subgraph DCAE_MODEL["acestep.models.dcae.MusicDCAE"]
        ENC["encode()<br/>Audio → 8-channel latents"]
        DEC["decode()<br/>Latents → Mel spectrogram"]
        VOCODER["vocoder.generator<br/>Mel → Waveform 48kHz"]
        OVERLAP["overlapped_decode()<br/>Long audio handling"]
    end
    
    subgraph TEXT["acestep.models.text_encoder.UMT5EncoderModel"]
        TEXT_FORWARD["forward()<br/>Text → 768-dim embeddings"]
        TOKENIZER["T5Tokenizer"]
    end
    
    subgraph LYRIC["acestep.models.lyrics_utils"]
        VOICE_TOK["VoiceBpeTokenizer"]
        LANG_DETECT["language_detection.py"]
        CONFORMER["ConformerEncoder<br/>Lyric embedding"]
    end
    
    INIT --> TRANS
    INIT --> DCAE_MODEL
    INIT --> TEXT
    INIT --> LYRIC
    
    T2M --> TEXT_FORWARD
    T2M --> VOICE_TOK
    T2M --> FORWARD
    T2M --> DEC
    
    ENCODE --> ENC
    DECODE --> DEC
    DECODE --> VOCODER
    
    FORWARD --> ATTN
    FORWARD --> ROPE
    FORWARD --> SSL_HEADS
```

**Component Responsibilities:**

| Component | Responsibility |
|-----------|----------------|
| `ACEStepPipeline` | Orchestrates generation tasks and manages model interactions. |
| `ACEStepTransformer2DModel` | 28-layer transformer for noise prediction in latent space. |
| `MusicDCAE` | Audio ↔ latent conversion; supports `overlapped_decode` for memory efficiency [README.md:56](). |
| `UMT5EncoderModel` | Text prompt encoding to semantic embeddings. |
| `VoiceBpeTokenizer` | Multilingual lyric tokenization with `vocab.json` support [setup.py:25](). |
| `PingPongFlowScheduler` | SDE-based scheduler for improved music quality [README.md:40](). |

Sources: [setup.py:1-35](), [README.md:25-61]()

---

## End-to-End Inference Flow

```mermaid
flowchart LR
    subgraph INPUT["User Input"]
        PROMPT["Text Prompt<br/>tags, style, BPM"]
        LYRICS["Lyrics<br/>structured text"]
        CONFIG["GenerationConfig<br/>steps=60<br/>guidance_scale=3.5<br/>seeds"]
        REF["Optional Reference Audio"]
    end
    
    subgraph ENCODE["Encoding Phase"]
        TEXT_ENC["UMT5EncoderModel.forward()<br/>Prompt → embeddings"]
        LYRIC_TOK["VoiceBpeTokenizer<br/>Language detection<br/>BPE tokenization"]
        LYRIC_ENC["ConformerEncoder<br/>Lyric → embeddings"]
        AUDIO_ENC["MusicDCAE.encode()<br/>Reference → latents"]
    end
    
    subgraph GEN["Generation Phase"]
        NOISE["Random Gaussian Noise<br/>or Noisy Latents"]
        
        subgraph LOOP["Diffusion Loop"]
            TRANS_FWD["ACEStepTransformer2DModel.forward()<br/>Predict noise ε_θ"]
            GUIDE["Apply Guidance<br/>APG/CFG"]
            SCHED["Scheduler.step()<br/>Update latents x_t"]
        end
    end
    
    subgraph DECODE["Decoding Phase"]
        DCAE_DEC["MusicDCAE.decode()<br/>Latents → Mel Spec"]
        VOC["vocoder.generator<br/>Mel → Waveform"]
        AUDIO_OUT["Generated Audio<br/>48kHz Stereo WAV"]
    end
    
    PROMPT --> TEXT_ENC
    LYRICS --> LYRIC_TOK
    LYRICS --> LYRIC_ENC
    CONFIG --> LOOP
    REF --> AUDIO_ENC
    
    TEXT_ENC --> LOOP
    LYRIC_ENC --> LOOP
    AUDIO_ENC --> NOISE
    
    NOISE --> LOOP
    LOOP --> TRANS_FWD
    TRANS_FWD --> GUIDE
    GUIDE --> SCHED
    SCHED --> LOOP
    
    LOOP --> DCAE_DEC
    DCAE_DEC --> VOC
    VOC --> AUDIO_OUT
```

**Task Mode Variations:**

- **Variations (Retake)**: Uses inference-time optimization and trigFlow's noise formula to add Gaussian noise to the initial noise [README.md:112-114]().
- **Repainting**: Applies mask constraints during the ODE process to modify specific audio segments [README.md:118-120]().
- **Lyric Editing**: Leverages flow-edit technology for localized lyric modifications while preserving melody and vocals [README.md:124-126]().
- **Audio2Audio**: Reference-guided generation using SDE samplers like `pingpong` for consistency [README.md:40-41]().

Sources: [README.md:108-128]()

---

## User Interfaces

ACE-Step provides multiple entry points for music generation:

1. **CLI (`acestep` command)**:
   - Defined via `entry_points` in `setup.py` [setup.py:18-22]().
   - Command: `acestep=acestep.gui:main`.
   - Supports optimization flags like `--cpu_offload true` to reduce VRAM usage to 8GB [README.md:52-57]().

2. **Gradio Web UI**:
   - Supports all generation modes including `Audio2Audio` [README.md:65]().
   - Integrated with ComfyUI via specialized nodes [README.md:71-72]().

3. **Colab Notebook**:
   - `inference.ipynb` provides a zero-setup environment for experimentation.

Sources: [README.md:52-72](), [setup.py:18-22]()

---

## Deployment and Optimization

**Memory Optimization:**
The system can be optimized for consumer devices (8GB VRAM) using the following recommended launch options [README.md:52-57]():
- `--torch_compile true`: Compiles models for faster execution.
- `--cpu_offload true`: Offloads model weights to CPU memory.
- `--overlapped_decode true`: Processes long audio in overlapping segments.

**Hardware Benchmarks (Real-Time Factor):**
| GPU | RTF (27 steps) | RTF (60 steps) |
|-----|----------------|----------------|
| RTX 4090 | 34.48× | 15.63× |
| A100 | 27.27× | 12.27× |
| RTX 3090 | 12.76× | 6.48× |

Sources: [README.md:52-57](), [README.md:171-184]()

---

