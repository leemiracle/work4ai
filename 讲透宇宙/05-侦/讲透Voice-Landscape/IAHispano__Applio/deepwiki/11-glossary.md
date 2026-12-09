<!-- source: DeepWiki mcp.deepwiki.com · repo IAHispano/Applio · page 11 Glossary · fetched 2026-12-09 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/config_template.json](assets/config_template.json)
- [assets/i18n/i18n.py](assets/i18n/i18n.py)
- [assets/themes/loadThemes.py](assets/themes/loadThemes.py)
- [assets/version_checker.py](assets/version_checker.py)
- [core.py](core.py)
- [rvc/infer/infer.py](rvc/infer/infer.py)
- [rvc/infer/pipeline.py](rvc/infer/pipeline.py)
- [rvc/lib/algorithm/discriminators.py](rvc/lib/algorithm/discriminators.py)
- [rvc/lib/algorithm/synthesizers.py](rvc/lib/algorithm/synthesizers.py)
- [rvc/lib/predictors/f0.py](rvc/lib/predictors/f0.py)
- [rvc/lib/tools/pretrained_selector.py](rvc/lib/tools/pretrained_selector.py)
- [rvc/lib/zluda.py](rvc/lib/zluda.py)
- [rvc/realtime/client.py](rvc/realtime/client.py)
- [rvc/train/extract/extract.py](rvc/train/extract/extract.py)
- [rvc/train/extract/preparing_files.py](rvc/train/extract/preparing_files.py)
- [rvc/train/preprocess/preprocess.py](rvc/train/preprocess/preprocess.py)
- [rvc/train/process/extract_index.py](rvc/train/process/extract_index.py)
- [rvc/train/process/extract_model.py](rvc/train/process/extract_model.py)
- [rvc/train/process/model_information.py](rvc/train/process/model_information.py)
- [rvc/train/train.py](rvc/train/train.py)
- [rvc/train/utils.py](rvc/train/utils.py)
- [tabs/realtime/realtime.py](tabs/realtime/realtime.py)
- [tabs/settings/sections/themes.py](tabs/settings/sections/themes.py)
- [tabs/train/train.py](tabs/train/train.py)

</details>



This page provides technical definitions for codebase-specific terms, jargon, and domain concepts used within the Applio system.

## Core Concepts & Terms

### .pth (PyTorch Checkpoint)
In Applio, a `.pth` file refers to two distinct types of files:
1.  **Full Checkpoints:** Large files saved during training containing the `model`, `optimizer`, `iteration`, and `scaler` states [rvc/train/utils.py:102-108](). These allow training to resume.
2.  **Extracted Models:** Stripped-down versions containing only the Generator weights (converted to half-precision) and a configuration list [rvc/train/process/extract_model.py:60-84](). These are used for inference.

### FAISS Index (.index)
A file generated using the Facebook AI Similarity Search (FAISS) library. It stores features extracted from the training dataset. During inference, the system performs a search in this index to retrieve features that most closely match the input audio's hidden states, improving voice characteristic reproduction [rvc/infer/pipeline.py:7-12]().

### Embedder (ContentVec / HuBERT / SPIN)
The neural network used to extract high-level hidden features (embeddings) from audio. These features are speaker-agnostic and represent the "content" of the speech [rvc/train/extract/extract.py:124-138]().
*   **Default:** `contentvec` [rvc/train/extract/preparing_files.py:39]().
*   **Advanced:** `spin` or `spin-v2` [rvc/train/extract/preparing_files.py:41-44]().

### F0 (Fundamental Frequency)
The physical property corresponding to the perceived pitch of the voice. Applio uses multiple predictors to estimate this:
*   **RMVPE:** Robust Minimum Variance Pitch Estimation [rvc/lib/predictors/f0.py:19]().
*   **FCPE:** Fast Context-based Pitch Estimation [rvc/lib/predictors/f0.py:19]().
*   **CREPE:** Convolutional Representation for Pitch Estimation [rvc/lib/predictors/f0.py:19]().

### Pipeline
The high-level class orchestrating the data flow during inference, from F0 estimation to model forward pass and RMS adjustment [rvc/infer/pipeline.py:165-225]().

---

## Data Flow: Natural Language to Code Entities

### 1. Training Cycle
This diagram maps the user-facing training stages to the core Python execution logic.

"Natural Language Training Stage" to "Code Entity Space"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Preprocess Data"]
        B["Feature Extraction"]
        C["Train Model"]
        D["Save Weights"]
    end

    subgraph "Code Entity Space"
        A --> PRE["rvc/train/preprocess/preprocess.py"]
        B --> EXT["rvc/train/extract/extract.py"]
        C --> TRN["rvc/train/train.py"]
        D --> EXM["rvc/train/process/extract_model.py"]
        
        TRN -.->|"Uses Losses"| LSS["rvc/train/losses.py"]
        TRN -.->|"Uses Utils"| UTL["rvc/train/utils.py"]
        PRE -.->|"Uses Slicer"| SLC["rvc/train/preprocess/slicer.py"]
    end
```
**Sources:** [rvc/train/train.py:1-45](), [rvc/train/preprocess/preprocess.py:43-140](), [rvc/train/extract/extract.py:28-120]().

### 2. Inference & UI Interaction
This diagram maps the Gradio Web UI components to the underlying inference engine.

"UI Interaction Space" to "Inference Engine Space"
```mermaid
graph LR
    subgraph "Gradio UI (tabs/)"
        INF_T["tabs/inference/inference.py"]
        REA_T["tabs/realtime/realtime.py"]
    end

    subgraph "Inference Logic (core.py / rvc/)"
        CR["core.py:run_infer_script"]
        VC["rvc/infer/infer.py:VoiceConverter"]
        PL["rvc/infer/pipeline.py:Pipeline"]
        RT["rvc/realtime/core.py:VoiceChanger"]
    end

    INF_T --> CR
    CR --> VC
    VC --> PL
    REA_T --> RT
```
**Sources:** [core.py:55-115](), [tabs/train/train.py:10-16](), [rvc/infer/infer.py:40-61](), [tabs/realtime/realtime.py:14-17]().

---

## Technical Abbreviations

| Abbreviation | Full Term | Definition | Code Reference |
| :--- | :--- | :--- | :--- |
| **SR** | Sample Rate | The number of samples of audio carried per second (e.g., 40000, 44100). | [rvc/train/train.py:54]() |
| **RMS** | Root Mean Square | A measure of the average power/volume of an audio signal. | [rvc/infer/pipeline.py:30-41]() |
| **SID** | Speaker ID | An integer index used in multi-speaker models to identify a specific voice. | [rvc/infer/infer.py:175]() |
| **HPS** | Hyper-parameters | Configuration settings used to define the model architecture or training loop. | [rvc/train/utils.py:222-225]() |
| **VDP** | DistributedDataParallel | PyTorch wrapper for scaling training across multiple GPUs. | [rvc/train/train.py:17]() |

---

## Architecture Terms

### VoiceConverter
The primary interface for standard file-based inference. It handles model loading, device management (CPU/GPU), and post-processing chains [rvc/infer/infer.py:40-62]().

### VoiceChanger
The real-time equivalent of the VoiceConverter, designed for low-latency streaming audio. It utilizes specialized buffers and the SOLA (Synchronous Overlap-Add) algorithm [rvc/realtime/client.py:11-14]().

### Pedalboard Post-Processing
A chain of audio effects applied after the neural network conversion.
*   **Key Effects:** Reverb, Distortion, Limiter, Compressor, Gain, Chorus, Bitcrush, Delay [rvc/infer/infer.py:11-23]().
*   **Implementation:** Handled via the `Pedalboard` library within the `post_process_audio` method [rvc/infer/infer.py:129-182]().

### Model Blender
A utility to fuse multiple `.pth` weights into a single model using a weighted ratio.
*   **Logic:** `model_blender` function [rvc/train/process/model_blender.py]() (referenced in [core.py:21]()).

**Sources:**
*   `VoiceConverter` definition: [rvc/infer/infer.py:40-62]()
*   `run_infer_script`: [core.py:55-115]()
*   Post-processing effects: [rvc/infer/infer.py:129-182]()
*   FAISS Index usage: [rvc/infer/pipeline.py:7-12]()
*   Embedder extraction: [rvc/train/extract/extract.py:124-138]()
*   Checkpoint structure: [rvc/train/utils.py:102-108]()
*   Model extraction logic: [rvc/train/process/extract_model.py:60-101]()