<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Inference and Caption Scripts · fetched 2026-11-19 -->

# Inference and Caption Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/.gitignore](packages/ltx-trainer/.gitignore)
- [packages/ltx-trainer/README.md](packages/ltx-trainer/README.md)
- [packages/ltx-trainer/docs/quick-start.md](packages/ltx-trainer/docs/quick-start.md)
- [packages/ltx-trainer/docs/troubleshooting.md](packages/ltx-trainer/docs/troubleshooting.md)

</details>



This page documents the utility scripts provided in the `ltx-trainer` package for generating content with trained models, automatically captioning datasets, and performing scene detection for video preprocessing.

## Inference CLI

The `inference.py` script is the primary command-line interface for running generation using trained models, including support for LoRA adapters and IC-LoRA conditioning. It serves as a bridge between the training outputs and the `ltx-pipelines` execution environment.

### Implementation and Data Flow
The script initializes a generation pipeline by loading model components (Transformer, VAE, Text Encoder) and applying any specified LoRA weights. It supports both single-stage and two-stage generation workflows, as well as the specialized DFR (Diffusion Fidelity Rendering) path.

**Key Components:**
- **`SingleGPUModelBuilder`**: Responsible for instantiating the model components on a single device [packages/ltx-trainer/scripts/inference.py:280-285]().
- **`Pipeline Factory`**: Selects the appropriate pipeline (e.g., `TI2VidTwoStagesPipeline`, `DistilledPipeline`) based on the input arguments and model configuration [packages/ltx-trainer/scripts/inference.py:340-350]().
- **`STG/CFG Guiders`**: Manages Spatio-Temporal Guidance and Classifier-Free Guidance during the sampling process [packages/ltx-trainer/scripts/inference.py:380-395]().

### Inference Data Flow
The following diagram illustrates the flow from CLI arguments to the final generated output.

**Inference Execution Flow**
```mermaid
graph TD
    subgraph "CLI Entry"
        A["inference.py main()"] --> B["parse_args"]
    end

    subgraph "Model Loading Space"
        B --> C["SingleGPUModelBuilder"]
        C --> D["load_safetensors"]
        D --> E["apply_lora_weights"]
    end

    subgraph "Pipeline Execution"
        E --> F["TI2VidTwoStagesPipeline"]
        F --> G["PromptEncoder (Gemma)"]
        G --> H["DiffusionStage (Stage 1)"]
        H --> I["LatentUpsampler (Stage 2)"]
        I --> J["VideoDecoder (VAE)"]
    end

    subgraph "Output"
        J --> K["export_to_video"]
    end
```
Sources: [packages/ltx-trainer/scripts/inference.py:270-450](), [packages/ltx-trainer/docs/quick-start.md:121-124]()

---

## Automatic Video Captioning

The `caption_videos.py` script automates the generation of structured captions for video datasets using multimodal LLMs. This is a critical step in the dataset preparation pipeline described in the [Quick Start Guide](docs/quick-start.md) [packages/ltx-trainer/docs/quick-start.md:64-65]().

### Core Features
- **Multimodal Support**: Processes both visual frames and audio streams (including speech transcription) [packages/ltx-trainer/src/ltx_trainer/captioning.py:32-36]().
- **Backends**: Supports local execution via `Qwen3-Omni-30B-A3B-Thinking` (via vLLM) and cloud-based processing via `Gemini Flash 3.5` [packages/ltx-trainer/src/ltx_trainer/captioning.py:109-110]().
- **Parallelization**: Supports `num_workers` for concurrent API calls when using cloud backends like Gemini [packages/ltx-trainer/scripts/caption_videos.py:86-98]().
- **Thinking Mode**: Supports Qwen3 chain-of-thought for increased caption detail via the `--enable-thinking` flag [packages/ltx-trainer/scripts/caption_videos.py:25-26]().
- **Memory Management**: Uses `free_gpu_memory` to clear CUDA cache and run garbage collection between heavy operations [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:15-27]().

### Caption Structure and Instructions
The script uses predefined instructions to ensure consistent prose. For videos, it instructs the model to describe shot types, characters, environments, and all audio (dialogue, music, sounds) in a single continuous paragraph [packages/ltx-trainer/src/ltx_trainer/captioning.py:32-61]().

**Captioning System Architecture**
```mermaid
graph TD
    subgraph "ltx_trainer.captioning"
        A["create_captioner()"] --> B["QwenOmniCaptioner"]
        A --> C["GeminiFlashCaptioner"]
        B -- "vLLM HTTP" --> D["Local vLLM Server"]
        C -- "Cloud API" --> E["Google Gemini API"]
    end

    subgraph "Data Entities"
        F["DEFAULT_VIDEO_CAPTION_INSTRUCTION"]
        G["DEFAULT_IMAGE_CAPTION_INSTRUCTION"]
    end

    B --> F
    B --> G
```
Sources: [packages/ltx-trainer/src/ltx_trainer/captioning.py:32-121](), [packages/ltx-trainer/scripts/caption_videos.py:47-53]()

### Captioning Implementation
The script uses a `ThreadPoolExecutor` to manage parallel requests and a `SAVE_INTERVAL` (default 5) to ensure progress is cached periodically [packages/ltx-trainer/scripts/caption_videos.py:58-59](). It calculates relative paths for media files to ensure dataset portability [packages/ltx-trainer/scripts/caption_videos.py:152-153]().

**Captioning Execution Logic**
```mermaid
graph LR
    subgraph "Input Processing"
        A["_get_media_files"] --> B["_load_existing_captions"]
    end

    subgraph "Processing Loop"
        B --> C["ThreadPoolExecutor"]
        C --> D["MediaCaptioningModel.caption()"]
        D --> E["QwenOmniCaptioner / GeminiFlashCaptioner"]
    end

    subgraph "Persistence"
        E --> F["_save_captions"]
        F --> G["JSON/CSV/JSONL/TXT Output"]
    end
```
Sources: [packages/ltx-trainer/scripts/caption_videos.py:68-188](), [packages/ltx-trainer/src/ltx_trainer/captioning.py:113-121]()

---

## Video Scene Splitting

The `split_scenes.py` script is a preprocessing utility used to segment long videos into shorter, semantically consistent clips suitable for training. This helps in creating high-quality datasets by ensuring each training sample contains a single continuous shot [packages/ltx-trainer/docs/quick-start.md:61-62]().

### Detection Algorithms
It leverages `PySceneDetect` and supports several detection modes:
- **Content**: Detects abrupt changes in content.
- **Adaptive**: Better for fast-moving scenes or camera pans.
- **Threshold**: Uses intensity changes.

### Usage and Filtering
The script allows filtering scenes by duration using the `--filter-shorter-than` flag, preventing the inclusion of flicker or transition artifacts in the training set [packages/ltx-trainer/docs/quick-start.md:62]().

| Argument | Description |
| :--- | :--- |
| `--detector` | Selection of `content`, `adaptive`, or `threshold`. |
| `--threshold` | Sensitivity of the scene change detection. |
| `--max-scenes` | Limit the number of clips generated per input file. |
| `--filter-shorter-than` | Minimum duration (e.g., "5s") for a clip to be saved. |

Sources: [packages/ltx-trainer/docs/quick-start.md:61-62](), [packages/ltx-trainer/README.md:15-21]()

---

## Utility Script Summary Table

| Script | Purpose | Key Dependencies |
| :--- | :--- | :--- |
| `inference.py` | Generate video/audio from prompts or images. | `ltx-core`, `ltx-pipelines` |
| `caption_videos.py` | Auto-generate structured dataset captions. | `vLLM` or `google-generativeai` |
| `split_scenes.py` | Segment long videos into training clips. | `scenedetect` |
| `process_dataset.py` | Pre-compute latents for faster training. | `ltx-core` VAE/Text Encoder |

Sources: [packages/ltx-trainer/docs/quick-start.md:50-72](), [packages/ltx-trainer/scripts/caption_videos.py:4-27](), [packages/ltx-trainer/README.md:11-25]()

---

