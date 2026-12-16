<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · page 5 Generation Features · fetched 2026-11-19 -->

# Generation Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/ui/gradio/events/results/generation_task_type.py](acestep/ui/gradio/events/results/generation_task_type.py)
- [acestep/ui/gradio/events/results/generation_task_type_test.py](acestep/ui/gradio/events/results/generation_task_type_test.py)
- [docs/en/API.md](docs/en/API.md)
- [docs/en/GRADIO_GUIDE.md](docs/en/GRADIO_GUIDE.md)
- [docs/en/INFERENCE.md](docs/en/INFERENCE.md)
- [docs/en/ace_step_musicians_guide.md](docs/en/ace_step_musicians_guide.md)
- [docs/ja/API.md](docs/ja/API.md)
- [docs/ja/GRADIO_GUIDE.md](docs/ja/GRADIO_GUIDE.md)
- [docs/ja/INFERENCE.md](docs/ja/INFERENCE.md)
- [docs/zh/API.md](docs/zh/API.md)
- [docs/zh/GRADIO_GUIDE.md](docs/zh/GRADIO_GUIDE.md)
- [docs/zh/INFERENCE.md](docs/zh/INFERENCE.md)

</details>



This page provides a comprehensive technical guide to the music generation tasks and features available in ACE-Step 1.5. It covers the different task types (`text2music`, `cover`, `repaint`, `lego`, `extract`, `complete`), their input parameters, control mechanisms, and quality assessment tools. For architectural details about the LM+DiT pipeline that powers these features, see [Core Architecture](#3). For practical usage examples via the Gradio UI, see [Gradio Web UI](#4.1). For API integration details, see [REST API Server](#4.2).

---

## Overview of Generation Tasks

ACE-Step 1.5 supports six distinct generation tasks, each with specific capabilities and model requirements. The system uses a set of `DIRECT_CONDITIONING_TASKS` which bypass the Language Model (LM) to condition directly on reference or source audio [acestep/inference.py:29-38]().

| Task Type | Description | Model Requirements | Primary Use Cases |
|-----------|-------------|-------------------|-------------------|
| `text2music` | Generate music from text descriptions | All models (turbo/sft/base) | Creating new compositions from scratch |
| `cover` | Maintain structure while changing style | All models (turbo/sft/base) | Style transfer, remixes, structural variations |
| `repaint` | Local editing within specific intervals | All models (turbo/sft/base) | Fixing sections, extending duration, lyric changes |
| `lego` | Add new tracks to existing audio | Base model only | Multi-track composition, layering instruments |
| `extract` | Separate stems from mixed audio | Base model only | Vocal isolation, instrument extraction |
| `complete` | Generate accompaniment for vocals | Base model only | Backing track generation, a cappella enhancement |

**Task Selection and Control Flow:**

```mermaid
graph TB
    subgraph "Natural Language Space"
        PROMPT["User Prompt / Song Description"]
        LYRICS["Lyrics Input"]
    end

    subgraph "Code Entity Space"
        PARAMS["GenerationParams<br/>acestep/inference.py"]
        REQ_MIXIN["GenerateMusicRequestMixin<br/>acestep/core/generation/handler/generate_music_request.py"]
        SERVICE["ServiceGenerateMixin<br/>acestep/core/generation/handler/service_generate.py"]
        EXEC["ServiceGenerateExecuteMixin<br/>acestep/core/generation/handler/service_generate_execute.py"]
        
        TASK_RESOLVE["_resolve_generate_music_task()"]
        AUDIO_PREP["_prepare_reference_and_source_audio()"]
        DIFFUSION["_execute_service_generate_diffusion()"]
    end

    PROMPT --> PARAMS
    LYRICS --> PARAMS
    PARAMS --> TASK_RESOLVE
    TASK_RESOLVE --> REQ_MIXIN
    REQ_MIXIN --> AUDIO_PREP
    AUDIO_PREP --> SERVICE
    SERVICE --> EXEC
    EXEC --> DIFFUSION
```

Sources: [acestep/inference.py:56-109](), [acestep/core/generation/handler/generate_music_request.py:47-56](), [acestep/core/generation/handler/service_generate.py:21-68](), [acestep/core/generation/handler/service_generate_execute.py:157-162]()

---

## Text-to-Music Generation

The `text2music` task generates music from textual descriptions. If `thinking` is enabled, the 5Hz Language Model acts as a planner to generate semantic codes and music metadata via Chain-of-Thought (CoT) reasoning [acestep/inference.py:99-108]().

### Input Parameters

Primary controls are defined in the `GenerationParams` dataclass [acestep/inference.py:56-109]():

| Parameter | Type | Description | Code Reference |
|-----------|------|-------------|----------------|
| `caption` | `str` | Main style/instrument description | [acestep/inference.py:61]() |
| `lyrics` | `str` | Song lyrics or [Instrumental] | [acestep/inference.py:62]() |
| `bpm` | `int` | Beats per minute (30-300) | [acestep/inference.py:66]() |
| `keyscale` | `str` | Musical key (e.g., "C Major") | [acestep/inference.py:67]() |
| `duration` | `float` | Target length in seconds | [acestep/inference.py:70]() |

For details, see [Text-to-Music Generation](#5.1).

Sources: [acestep/inference.py:56-109](), [acestep/inference.py:121-133]()

---

## Cover Generation

The `cover` task performs style transfer by maintaining the structural/melodic skeleton of a `reference_audio` file while applying new stylistic attributes from a `caption`. The system can auto-switch from `text2music` to `cover` if `audio_codes` are provided [acestep/core/generation/handler/generate_music_request.py:53-56]().

### Cover Parameters
- `audio_cover_strength`: Controls the influence of the reference audio (0.0–1.0) [acestep/inference.py:96]().
- `cover_noise_strength`: Adjusts noise injection for variety [acestep/core/generation/handler/service_generate.py:39]().

For details, see [Cover Generation](#5.2).

Sources: [acestep/inference.py:90-96](), [acestep/core/generation/handler/generate_music_request.py:53-56]()

---

## Repaint & Local Editing

The `repaint` task allows for selective audio editing by regenerating a specific time window while preserving the surrounding audio.

### Repaint Logic and Splicing
The system uses `_resolve_repaint_config` to determine the balance between source preservation and new generation [acestep/core/generation/handler/generate_music.py:26-48]().

| Mode | Injection Ratio | Crossfade Frames | Description |
|------|-----------------|------------------|-------------|
| `aggressive` | 0.0 | 0 | Pure diffusion, ignores source |
| `conservative` | 1.0 | 25 | Maximum source preservation |
| `balanced` | 1.0 - strength | 25 * inv | Interpolated based on `strength` |

The final audio is processed using `apply_repaint_waveform_splice` to ensure smooth transitions [acestep/core/generation/handler/generate_music.py:15-17]().

For details, see [Repaint & Local Editing](#5.3).

Sources: [acestep/core/generation/handler/generate_music.py:26-48](), [acestep/inference.py:94-95]()

---

## Advanced Tasks (Lego, Extract, Complete)

These tasks are specialized for the base model and handle multi-track or stem-based operations.

- **Lego**: Multi-track generation where new elements are added to a "backing" `src_audio`.
- **Extract**: Isolates specific components (e.g., vocals) from a mixed track.
- **Complete**: Automatically fills in missing musical elements (e.g., adding instruments to a solo vocal).

For details, see [Advanced Tasks (Lego, Extract, Complete)](#5.4).

Sources: [acestep/inference.py:90](), [acestep/constants.py:24]()

---

## Quality Scoring & Metadata

ACE-Step includes built-in systems for assessing output quality and managing metadata:

- **Quality Scoring**: A multi-dimensional system for ranking generated samples. For details, see [Quality Scoring System](#5.6).
- **LRC Lyrics**: Generation of synchronized `.lrc` files for vocal tracks. For details, see [LRC Lyrics & Timestamps](#5.5).
- **External LM**: Integration with providers like OpenAI/Anthropic to pre-process captions. For details, see [External LM Captioning](#5.7).

```mermaid
graph LR
    subgraph "Quality & Metadata System"
        GEN_RES["GenerationResult<br/>acestep/inference.py"]
        AUD_DICT["Audio Dictionary Structure"]
        SCORE["Quality Scoring<br/>(See 5.6)"]
        LRC["LRC Generator<br/>(See 5.5)"]
    end

    subgraph "Post-Processing Entities"
        SAVER["AudioSaver<br/>acestep/audio_utils.py"]
        NORM["normalize_audio()"]
        FADE["apply_fade()"]
    end

    GEN_RES --> AUD_DICT
    AUD_DICT --> SCORE
    AUD_DICT --> LRC
    AUD_DICT --> SAVER
    SAVER --> NORM
    SAVER --> FADE
```

Sources: [acestep/inference.py:56-109](), [acestep/audio_utils.py:23](), [acestep/inference.py:135-138]()

---

