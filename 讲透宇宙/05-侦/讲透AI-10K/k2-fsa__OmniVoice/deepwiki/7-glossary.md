<!-- source: DeepWiki mcp.deepwiki.com · repo k2-fsa/OmniVoice · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/OmniVoice.ipynb](docs/OmniVoice.ipynb)
- [docs/community-projects.md](docs/community-projects.md)
- [docs/tips.md](docs/tips.md)
- [docs/voice-design.md](docs/voice-design.md)
- [omnivoice/cli/infer_batch.py](omnivoice/cli/infer_batch.py)
- [omnivoice/models/omnivoice.py](omnivoice/models/omnivoice.py)
- [omnivoice/training/builder.py](omnivoice/training/builder.py)
- [omnivoice/utils/data_utils.py](omnivoice/utils/data_utils.py)
- [omnivoice/utils/duration.py](omnivoice/utils/duration.py)
- [omnivoice/utils/voice_design.py](omnivoice/utils/voice_design.py)

</details>



This glossary defines technical terms, domain-specific concepts, and codebase entities used within the OmniVoice project. It serves as a reference for onboarding engineers to understand the internal mechanics and data structures of the model.

## Core Concepts & Architecture

### Diffusion Language Model
OmniVoice utilizes a "Diffusion Language Model" architecture. Unlike traditional autoregressive models that predict one token at a time, this model performs iterative unmasking across multiple codebook layers simultaneously. It is built upon a Qwen-based LLM backbone.
*   **Implementation**: `OmniVoice` class in [omnivoice/models/omnivoice.py:193-213]().
*   **Backbone**: Initialized via `AutoModel.from_config(self.config.llm_config)` [omnivoice/models/omnivoice.py:207-207]().

### Audio Tokens (Discrete Representation)
Audio is represented as a multi-layered grid of discrete tokens. OmniVoice typically uses 8 layers (codebooks) of tokens.
*   **Vocab Size**: Default is 1025 (1024 values + 1 mask token) [omnivoice/models/omnivoice.py:162-163]().
*   **Codebooks**: Defined by `num_audio_codebook` [omnivoice/models/omnivoice.py:165-165]().
*   **Offsets**: Codebook layers are flattened into a single sequence using `codebook_layer_offsets` to distinguish tokens from different layers [omnivoice/models/omnivoice.py:213-216]().

### Iterative Unmasking
The process of generating audio by starting with a sequence of mask tokens (`audio_mask_id`) and gradually replacing them with predicted audio tokens over several steps.
*   **Step Control**: Regulated by `num_step` (default 32) in `OmniVoiceGenerationConfig` [omnivoice/models/omnivoice.py:93-93]().
*   **Penalty**: `layer_penalty_factor` encourages lower (more significant) codebook layers to be unmasked before higher layers [omnivoice/models/omnivoice.py:96-96]().

### Classifier-Free Guidance (CFG)
A technique used during inference to improve the alignment between the conditioning (text/voice prompt) and the generated output by combining conditional and unconditional logit predictions.
*   **Parameter**: `guidance_scale` in `OmniVoiceGenerationConfig` [omnivoice/models/omnivoice.py:94-94]().

**Sources**: [omnivoice/models/omnivoice.py:92-103](), [omnivoice/models/omnivoice.py:157-183](), [omnivoice/models/omnivoice.py:193-216]().

---

## Voice Generation Modes

OmniVoice supports three primary modes of operation, all routed through the `model.generate()` method [omnivoice/models/omnivoice.py:23-24]().

| Mode | Description | Key Code Entities |
| :--- | :--- | :--- |
| **Voice Cloning** | Uses a short reference audio to mimic a specific speaker. | `VoiceClonePrompt`, `ref_audio`, `ref_text` |
| **Voice Design** | Generates a voice based on text descriptions (e.g., "male, low pitch"). | `instruct`, `_INSTRUCT_CATEGORIES` |
| **Auto Voice** | The model selects a voice automatically without specific conditioning. | `text` (only) |

### System Mapping: Generation Space to Code Space

The following diagram illustrates how high-level generation concepts map to specific classes and functions in the codebase.

**Generation Mode Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Clone this voice'"]
        B["'Design a male voice'"]
        C["'Just speak this'"]
    end

    subgraph "Code Entity Space"
        D["OmniVoice.generate()"]
        E["VoiceClonePrompt"]
        F["_INSTRUCT_CATEGORIES"]
        G["RuleDurationEstimator"]
        H["GenerationTask"]
    end

    A -->|"ref_audio/ref_text"| D
    D --> E
    B -->|"instruct='male'"| D
    D --> F
    C -->|"text='...'"| D
    D --> H
    H -.->|"Estimates Length"| G
```
**Sources**: [omnivoice/models/omnivoice.py:84-103](), [omnivoice/models/omnivoice.py:113-143](), [omnivoice/utils/duration.py:31-66](), [omnivoice/utils/voice_design.py:31-46]().

---

## Data & Training Terms

### WebDataset (.tar + .jsonl)
The training format uses Sharded Tar files for high-performance I/O.
*   **Reader**: Handled by `WebDatasetReader` which parses manifests to stream shards [omnivoice/training/builder.py:147-147]().
*   **Sample Processor**: `OmniVoiceSampleProcessor` handles tokenization, masking, and prompt injection during training [omnivoice/training/builder.py:131-142]().

### Duration Estimation
When a user does not provide a specific `duration` or `speed` during inference, the model must estimate how long the resulting audio should be based on the input text.
*   **Logic**: The `RuleDurationEstimator` assigns phonetic weights to different Unicode scripts (e.g., CJK characters are weighted 3.0, Latin 1.0) [omnivoice/utils/duration.py:39-66]().
*   **Usage**: The `RuleDurationEstimator` is initialized within `OmniVoice.from_pretrained` and used to compute `target_lens` [omnivoice/cli/infer_batch.py:207-222]().

### Voice Design Attributes
A set of mutually exclusive categories used to "design" a voice.
*   **Categories**: Gender, Age, Pitch, Style (Whisper), Accent (English), and Dialect (Chinese) [omnivoice/utils/voice_design.py:31-46]().
*   **Normalization**: The system normalizes these attributes between English and Chinese (e.g., "male" $\leftrightarrow$ "男") [omnivoice/utils/voice_design.py:48-55]().

---

## Code Structure & Data Flow

The diagram below shows the data flow from raw inputs to a trained model state via the training builder.

**Training Pipeline Flow**
```mermaid
graph LR
    subgraph "Input Config"
        TC["TrainingConfig"]
        DC["Data Config JSON"]
    end

    subgraph "Data Loading (training/builder.py)"
        WDR["WebDatasetReader"]
        OSP["OmniVoiceSampleProcessor"]
        PID["PackingIterableDataset"]
        PDC["PackingDataCollator"]
    end

    subgraph "Model Initialization"
        OV["OmniVoice"]
        TOK["AutoTokenizer"]
    end

    TC -->|"build_model_and_tokenizer"| OV
    TC -->|"build_model_and_tokenizer"| TOK
    DC --> WDR
    WDR --> PID
    TOK --> OSP
    OSP --> PID
    PID --> PDC
    PDC -->|"train_loader"| TRAIN["OmniTrainer"]
```
**Sources**: [omnivoice/training/builder.py:49-122](), [omnivoice/training/builder.py:125-182](), [omnivoice/models/omnivoice.py:25-26]().

---

## Evaluation Metrics

OmniVoice uses three primary metrics to determine model quality:

1.  **WER/CER (Word/Character Error Rate)**: Measures intelligibility using ASR models. The `language_name` field in test lists is used for reporting these results [omnivoice/utils/data_utils.py:37-39]().
2.  **SIM-o (Speaker Similarity)**: Measures how well a cloned voice matches the reference.
3.  **UTMOS**: A neural-based Mean Opinion Score (MOS) predictor that evaluates the naturalness of the generated audio.

**Sources**: [README.md:113-176](), [omnivoice/models/omnivoice.py:84-150](), [omnivoice/utils/duration.py:31-158](), [omnivoice/utils/voice_design.py:27-66](), [omnivoice/utils/data_utils.py:29-68]().