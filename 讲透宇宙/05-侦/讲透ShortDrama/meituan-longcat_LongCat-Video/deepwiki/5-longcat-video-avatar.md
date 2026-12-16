<!-- source: DeepWiki mcp.deepwiki.com · repo meituan-longcat/LongCat-Video · page 5 LongCat-Video-Avatar · fetched 2026-11-12 -->

# LongCat-Video-Avatar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- assets/LongCat-Video-Avatar-Tech-Report.pdf

</details>



## Purpose and Scope

This document introduces **LongCat-Video-Avatar**, a specialized extension of the LongCat-Video system designed for expressive, audio-driven character animation. LongCat-Video-Avatar leverages the base video generation pipeline to create highly dynamic lip-synchronized videos conditioned on audio inputs, supporting both single-character and multi-character scenarios.

The system has evolved through two major releases:
*   **LongCat-Video-Avatar (v1.0)**: Uses Wav2Vec2 for audio encoding and supports single/multi-stream inputs [README.md:50-51]().
*   **LongCat-Video-Avatar-1.5**: Upgrades to Whisper-Large-v3 for superior lip sync, incorporates step distillation for 8-step inference, and improves generalization to stylized domains (anime, animals) [README.md:49-50]().

This page provides a high-level overview of the Avatar system architecture, generation modes, and entry points. For detailed coverage of specific topics, see:
- **Avatar System Overview**: [Avatar System Overview](#5.1)
- **Audio-Driven Animation** (AT2V and AI2V modes): [Audio-Driven Animation](#5.2)
- **Single vs Multi-Audio Modes**: [Single vs Multi-Audio Modes](#5.3)
- **Avatar Configuration & Parameters**: [Avatar Configuration & Parameters](#5.4)

For information about the base video generation system that Avatar extends, see [LongCatVideoPipeline](#3.2).

---

## System Architecture

LongCat-Video-Avatar extends the foundational LongCat-Video pipeline by adding audio conditioning capabilities. The system reuses the core model components while introducing audio processing modules and specialized generation methods.

### Architecture Diagram: Avatar Extension

```mermaid
graph TB
    subgraph "Base System [LongCatVideoPipeline]"
        BASE_TOK["AutoTokenizer"]
        BASE_TE["UMT5EncoderModel"]
        BASE_VAE["AutoencoderKLWan"]
        BASE_DIT["LongCatVideoTransformer3DModel<br/>13.6B params"]
        BASE_SCHED["FlowMatchEulerDiscreteScheduler"]
    end
    
    subgraph "Avatar Extension"
        AVATAR_WRAP["Avatar Logic Wrapper"]
        AUDIO_ENC["Audio Encoder<br/>Wav2Vec2 or Whisper-Large-v3"]
        AUDIO_PROC["Audio Processing<br/>Single/Multi-stream logic"]
        AT2V["generate_at2v()"]
        AI2V["generate_ai2v()"]
        DISTILL["Step Distillation<br/>8-step inference (v1.5)"]
    end
    
    subgraph "Demo Entry Points"
        SINGLE_DEMO["run_demo_avatar_single_audio_to_video.py"]
        MULTI_DEMO["run_demo_avatar_multi_audio_to_video.py"]
        INPUT_JSON["Input JSON Config<br/>assets/avatar/*.json"]
    end
    
    AVATAR_WRAP --> AUDIO_ENC
    AVATAR_WRAP --> AUDIO_PROC
    
    AUDIO_PROC --> AT2V
    AUDIO_PROC --> AI2V
    
    AT2V --> BASE_DIT
    AI2V --> BASE_DIT
    DISTILL -.accelerates.-> BASE_DIT
    
    SINGLE_DEMO --> INPUT_JSON
    MULTI_DEMO --> INPUT_JSON
    INPUT_JSON --> AVATAR_WRAP
    
    style AVATAR_WRAP fill:#e1ffe1
    style BASE_DIT fill:#ffe1e1
    style AT2V fill:#fff4e6
    style AI2V fill:#fff4e6
```

**Sources:** [README.md:49-51](), [README.md:95-100](), [README.md:163-185]()

The Avatar system operates at the pipeline layer, introducing audio conditioning without modifying the underlying transformer architecture. The `Audio CFG` parameter provides independent control over audio-visual synchronization strength, operating alongside the standard text CFG parameter [README.md:156-161]().

---

## Generation Modes

LongCat-Video-Avatar supports two primary generation modes, both of which can be combined with video continuation for extended sequences:

| Mode | Description | Stage 1 Flag |
|------|-------------|-------------------|
| **Audio-Text-to-Video (AT2V)** | Generates video from text prompt and audio | `--stage_1=at2v` |
| **Audio-Image-to-Video (AI2V)** | Generates video from reference image, text, and audio | `--stage_1=ai2v` |

Both modes support:
- **Single-audio input**: One audio stream for single-character animation.
- **Multi-audio input**: Two audio streams for multi-character dialogues with merge or concatenation processing [README.md:50-51]().

For detailed explanation of audio processing modes, see [Single vs Multi-Audio Modes](#5.3).

---

## Demo Scripts and Workflow

### Entry Points

LongCat-Video-Avatar provides two demo scripts corresponding to single-stream and multi-stream audio processing:

```mermaid
graph LR
    subgraph "Entry Scripts"
        S_SCRIPT["run_demo_avatar_single_audio_to_video.py"]
        M_SCRIPT["run_demo_avatar_multi_audio_to_video.py"]
    end
    
    subgraph "Data Structures"
        JSON["Input JSON Config"]
        BBOX["Bounding Boxes<br/>(Multi-person)"]
    end
    
    subgraph "Pipeline Execution"
        STAGE1["Stage 1: Base Gen<br/>AT2V / AI2V"]
        VC["Stage 2: Continuation<br/>generate_vc()"]
        REFINE["Stage 3: Refinement<br/>generate_refine()"]
    end
    
    S_SCRIPT --> JSON
    M_SCRIPT --> JSON
    JSON --> BBOX
    
    JSON --> STAGE1
    STAGE1 --> VC
    VC --> REFINE
    
    style STAGE1 fill:#fff4e6
    style VC fill:#e6f3ff
    style REFINE fill:#e1ffe1
```

**Sources:** [README.md:163-185](), [README.md:156-161]()

### Execution Examples

**Single-Audio Generation (v1.5):**
```bash
# Fast 8-step inference with Whisper audio encoder
torchrun --nproc_per_node=2 run_demo_avatar_single_audio_to_video.py \
  --context_parallel_size=2 \
  --checkpoint_dir=./weights/LongCat-Video-Avatar-1.5 \
  --stage_1=ai2v \
  --input_json=assets/avatar/single_example_1.json
```

**Multi-Audio Generation:**
```bash
# Audio-Image-to-Video (Multi-Character)
torchrun --nproc_per_node=2 run_demo_avatar_multi_audio_to_video.py \
  --context_parallel_size=2 \
  --checkpoint_dir=./weights/LongCat-Video-Avatar \
  --input_json=assets/avatar/multi_example_1.json \
  --num_segments=5
```

**Sources:** [README.md:163-185]()

---

## Key Parameters

LongCat-Video-Avatar introduces several specialized parameters for controlling audio-visual synchronization and animation quality:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `--stage_1` | `str` | Required | Generation mode: `at2v` or `ai2v` [README.md:163-185]() |
| `--audio_cfg` | `float` | 3.0-5.0 | Audio CFG scale for lip sync strength [README.md:156-161]() |
| `--ref_img_index` | `int` | 10 | Reference frame index for temporal consistency [README.md:156-161]() |
| `--mask_frame_range` | `int` | 3 | Frame masking range to mitigate repeated actions [README.md:156-161]() |
| `--audio_type` | `str` | `para` | Multi-audio mode: `para` (merge) or `add` (concatenate) [README.md:156-161]() |

For detailed parameter documentation and usage guidelines, see [Avatar Configuration & Parameters](#5.4).

---

## Model Weights and Checkpoints

LongCat-Video-Avatar is distributed as separate model checkpoints:

| Model | Audio Encoder | Features |
|-------|---------------|----------|
| **Avatar v1.0** | Wav2Vec2 | Single/Multi-character support [README.md:99]() |
| **Avatar v1.5** | Whisper-Large-v3 | 8-step distillation, high stability [README.md:100]() |

**Download Command (v1.5):**
```bash
huggingface-cli download meituan-longcat/LongCat-Video-Avatar-1.5 \
  --local-dir ./weights/LongCat-Video-Avatar-1.5
```

**Sources:** [README.md:49-51](), [README.md:93-103]()

---

## Integration with Base Pipeline

LongCat-Video-Avatar seamlessly integrates with the base system's optimization features:

- **Context Parallelism**: Supports `--context_parallel_size` for multi-GPU spatial distribution [README.md:163-185]().
- **Efficiency**: Utilizes **Block Sparse Attention (BSA)** for high-resolution processing [README.md:37-38]().
- **Long Video**: Natively pretrained on **Video-Continuation** tasks to prevent color drifting in long sequences [README.md:35-36]().

For distributed processing details, see [Context Parallelism](#7.1). For optimization techniques, see [Performance & Optimization](#9).

---

