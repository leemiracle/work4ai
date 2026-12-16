# Page: OmniVoice Overview

# OmniVoice Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/OmniVoice.ipynb](docs/OmniVoice.ipynb)
- [docs/community-projects.md](docs/community-projects.md)
- [docs/tips.md](docs/tips.md)
- [omnivoice/__init__.py](omnivoice/__init__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



OmniVoice is a state-of-the-art zero-shot multilingual Text-to-Speech (TTS) model supporting more than 600 languages [README.md:17-23](). It is built on a novel diffusion language model architecture that operates over discrete audio tokens, delivering high-quality speech synthesis with superior inference speeds—achieving Real-Time Factors (RTF) as low as 0.025 (40x faster than real-time) [README.md:17-30]().

The system is designed for versatility, offering three distinct generation modes: **Voice Cloning**, **Voice Design**, and **Auto Voice**. It also supports advanced features like inline non-verbal sounds (e.g., `[laughter]`) and fine-grained pronunciation control via Pinyin or phonemes [README.md:23-30]().

### Key Capabilities

*   **Zero-Shot Multilingual TTS**: Supports over 600 languages, providing the broadest language coverage among current zero-shot models [README.md:23-25]().
*   **Voice Cloning**: High-fidelity cloning of a target speaker from a short (3–10s) reference audio clip [README.md:26](), [README.md:143]().
*   **Voice Design**: Generates unique voices based on natural language descriptions (instruct strings) covering gender, age, pitch, style (e.g., whisper), and accents/dialects [README.md:27](), [README.md:151-155]().
*   **Fast Inference**: Optimized diffusion-style architecture allows for rapid generation on both NVIDIA GPUs and Apple Silicon [README.md:29-30](), [README.md:44-62]().

### Architecture Summary

OmniVoice utilizes a diffusion language model architecture. The core model, represented by the `OmniVoice` class, leverages a Qwen-based LLM backbone to perform iterative unmasking and diffusion over multi-codebook discrete audio tokens [README.md:30](), [omnivoice/__init__.py:22-26]().

#### System Logic Flow
The following diagram illustrates how high-level concepts map to specific code entities within the OmniVoice repository.

**Diagram: Logic to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Voice Cloning"] -- "ref_audio" --> D
        ["Voice Design"] -- "instruct" --> D
        ["Auto Voice"] -- "text only" --> D
    end

    subgraph "Code Entity Space"
        D["model.generate()"]
        E["OmniVoice Class"]
        F["OmniVoiceGenerationConfig"]
        G["Whisper ASR (load_asr=True)"]
    end

    E -- "from_pretrained()" --> D
    D -- "uses" --> F
    D -- "optional transcription" --> G
    
    style E stroke-width:4px
    style D stroke-width:4px
```
**Sources:** [README.md:113-180](), [omnivoice/__init__.py:22-26](), [docs/OmniVoice.ipynb:50-51]()

### Technical Components

The codebase is organized into several functional areas:
1.  **Inference Engine**: Managed via the `OmniVoice` class, supporting `from_pretrained()` loading and the `generate()` API which returns `np.ndarray` audio at 24 kHz [README.md:118-133]().
2.  **CLI Tools**: Entrypoints for single inference (`omnivoice-infer`), batch processing (`omnivoice-infer-batch`), and a Gradio web interface (`omnivoice-demo`) [pyproject.toml:57-60]().
3.  **Data Pipeline**: Tools for converting raw audio into discrete tokens and WebDataset shards for scalable training [pyproject.toml:40]().
4.  **Evaluation Suite**: A framework for measuring Word Error Rate (WER), Speaker Similarity (SIM-o), and Naturalness (UTMOS) [pyproject.toml:48-55]().

**Diagram: System Component Overview**
```mermaid
graph LR
    subgraph "User Interfaces"
        ["omnivoice-infer"] --> API
        ["omnivoice-demo"] --> API
        API["OmniVoice.generate()"]
    end

    subgraph "Core Model"
        API --> Backbone["Qwen Backbone"]
        Backbone --> Config["OmniVoiceConfig"]
        Backbone --> Diff["Diffusion Logic"]
    end

    subgraph "Data & Training"
        WDS["WebDataset"] --> Trainer["OmniTrainer"]
        Trainer --> Backbone
    end
```
**Sources:** [README.md:17-30](), [pyproject.toml:32-44](), [pyproject.toml:57-60](), [omnivoice/__init__.py:22-26]()

### Child Pages Map

For detailed technical documentation on specific aspects of OmniVoice, please refer to the following child pages:

| Page | Description |
| :--- | :--- |
| **[Getting Started](#1.1)** | Installation via `pip` or `uv`, hardware requirements (NVIDIA/Apple Silicon), and quick-start code examples for all generation modes. |
| **[Supported Languages](#1.2)** | Detailed overview of the 600+ supported languages and how to specify language IDs during inference. |

---
**Sources:** [README.md:1-201](), [pyproject.toml:1-97](), [omnivoice/__init__.py:1-29]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [README.md](README.md)
- [docs/OmniVoice.ipynb](docs/OmniVoice.ipynb)
- [docs/community-projects.md](docs/community-projects.md)
- [docs/tips.md](docs/tips.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides technical instructions for installing OmniVoice, setting up the required hardware environment, and utilizing the Python API to perform zero-shot speech synthesis across its three primary operational modes.

## Installation

OmniVoice requires Python 3.10 or higher [pyproject.toml:11-11](). It depends on `torch`, `torchaudio`, and the `transformers` library [pyproject.toml:32-35]().

### Hardware Requirements
*   **NVIDIA GPU**: Recommended for optimal inference speed (RTF ~0.025). CUDA 12.8 is the preferred toolkit version [pyproject.toml:80-82]().
*   **Apple Silicon**: Supported via the `mps` device mapping [README.md:127-127]().
*   **Memory**: Sufficient VRAM to load the model weights (typically 16GB+ for float16 inference).

### Setup Methods

#### Using pip
It is recommended to install PyTorch with the specific CUDA index first to ensure GPU acceleration is enabled.

```bash
# Install PyTorch with CUDA 12.8 support
pip install torch==2.8.0+cu128 torchaudio==2.8.0+cu128 --extra-index-url https://download.pytorch.org/whl/cu128

# Install OmniVoice from PyPI
pip install omnivoice
```
[README.md:48-50](), [README.md:68-68]()

#### Using uv
For developers using the `uv` package manager, the project includes a configured `pyproject.toml` with tool-specific indices for PyTorch [pyproject.toml:78-84]().

```bash
git clone https://github.com/k2-fsa/OmniVoice.git
cd OmniVoice
uv sync
```
[README.md:84-86]()

**Sources:** [README.md:34-90](), [pyproject.toml:1-91]()

---

## Loading the Pretrained Model

The entry point for interacting with the model is the `OmniVoice` class. The `from_pretrained` method handles weight downloading and device allocation.

### Model Initialization Flow

The diagram below illustrates how the `OmniVoice` class initializes the underlying architecture and prepares for inference.

**OmniVoice Initialization Logic**
```mermaid
graph TD
    subgraph "Entrypoint: omnivoice/__init__.py"
        Init["OmniVoice.from_pretrained()"]
    end

    subgraph "Core Architecture Entities"
        OVClass["class OmniVoice"]
        OVConfig["class OmniVoiceConfig"]
        Backbone["Qwen2Model Backbone"]
    end

    Init -->|1. Load Config| OVConfig
    Init -->|2. Instantiate| OVClass
    OVClass -->|3. Initialize| Backbone
    OVClass -->|4. Map Device| Device["CUDA / MPS / CPU"]
```

**Sources:** [README.md:118-126](), [docs/OmniVoice.ipynb:50-50]()

### Python Example
```python
from omnivoice import OmniVoice
import torch

model = OmniVoice.from_pretrained(
    "k2-fsa/OmniVoice",
    device_map="cuda:0", # Use "mps" for Mac
    dtype=torch.float16,
    load_asr=True # Load Whisper for automatic ref_text transcription
)
```
[README.md:122-126](), [docs/OmniVoice.ipynb:50-50]()

---

## Generation Modes

The `model.generate()` method is the unified interface for all synthesis tasks. It accepts text and optional conditioning signals to determine the voice characteristics.

### 1. Voice Cloning
This mode uses a short reference audio clip (3–10 seconds recommended) to extract speaker characteristics [README.md:143-143](). If `ref_text` is not provided, the system utilizes a Whisper ASR fallback to transcribe the reference audio automatically [README.md:135-136]().

```python
audio = model.generate(
    text="Hello, this is a test of zero-shot voice cloning.",
    ref_audio="path/to/reference.wav",
    ref_text="The transcription of the reference audio." # Optional
)
```
[README.md:129-133](), [docs/OmniVoice.ipynb:77-81]()

### 2. Voice Design
Voice design allows for "prompt-engineering" a voice using natural language attributes (gender, age, pitch, accent) without requiring an audio sample. Attributes are comma-separated [README.md:155-155]().

```python
audio = model.generate(
    text="Hello, this is a test of zero-shot voice design.",
    instruct="female, low pitch, british accent"
)
```
[README.md:158-161](), [docs/OmniVoice.ipynb:98-101]()

### 3. Auto Voice
In this mode, the model generates speech without specific speaker conditioning, selecting a voice based on its internal prior distribution [README.md:171-171]().

```python
audio = model.generate(text="This is a sentence without any voice prompt.")
```
[README.md:174-174](), [docs/OmniVoice.ipynb:118-120]()

---

## Data Flow: Text to Audio

The following diagram bridges the high-level API calls to the internal code entities responsible for processing the request.

**Inference Data Flow**
```mermaid
sequenceDiagram
    participant User as "Python Script"
    participant OV as "omnivoice.OmniVoice"
    participant GenCfg as "OmniVoiceGenerationConfig"
    participant ASR as "Whisper ASR (Optional)"
    participant LLM as "Qwen2Model Backbone"
    participant Diff as "Diffusion Loop"

    User->>OV: .generate(text, ref_audio, instruct)
    Note over OV: Check if ref_text is missing
    OV->>ASR: Transcription Fallback (if ref_audio exists)
    OV->>GenCfg: Initialize with params (num_step, speed, duration)
    OV->>OV: Preprocess Text & Audio Tokens
    OV->>LLM: Forward Pass (Context Embedding)
    loop Diffusion Steps
        Diff->>LLM: Iterative Unmasking (Denoise)
    end
    OV->>User: Return List[np.ndarray] (24kHz)
```

### Key Parameters
The generation behavior can be tuned using the following arguments in `model.generate()`:

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `num_step` | `int` | Number of diffusion steps (default 32; 16 for faster inference) [README.md:184-184]() |
| `speed` | `float` | Speed factor (>1.0 is faster) [README.md:185-185]() |
| `duration` | `float` | Target duration in seconds (overrides speed) [README.md:186-186]() |
| `guidance_scale` | `float` | Classifier-free guidance scale for quality/diversity trade-off |

**Sources:** [README.md:129-186](), [docs/OmniVoice.ipynb:50-123]()

---

# Page: Supported Languages

# Supported Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/lang_id_name_map.tsv](docs/lang_id_name_map.tsv)
- [docs/languages.md](docs/languages.md)
- [omnivoice/utils/lang_map.py](omnivoice/utils/lang_map.py)

</details>



OmniVoice provides extensive multilingual support, covering **646 languages** trained on a massive dataset of approximately **581,000 hours** of audio [docs/languages.md:3-3](). This section details the language identification system, the mapping between natural language names and internal codes, and how to utilize these languages during inference.

## Language Mapping System

OmniVoice uses a unified mapping system to translate human-readable language names into internal language IDs. These IDs are primarily based on ISO 639-3 codes, though some variations exist for specific dialects [docs/lang_id_name_map.tsv:1-1]().

### Core Mapping Logic
The system relies on a pre-computed dictionary to resolve user input. This mapping is defined in `omnivoice/utils/lang_map.py`, which is auto-generated from the master TSV file [omnivoice/utils/lang_map.py:20-24]().

*   **`LANG_NAME_TO_ID`**: A dictionary mapping lowercase language names (e.g., "english") to internal IDs (e.g., "en") [omnivoice/utils/lang_map.py:29-30]().
*   **`LANG_IDS`**: A set containing all supported internal ID codes used for validation during the generation process [omnivoice/utils/lang_map.py:20-23]().

### Data Flow: Language Resolution
The following diagram illustrates how a user-provided language string is resolved to a system ID during the inference initialization phase.

**Language Identification Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input: --language 'French'"]
    end

    subgraph "Code Entity Space: omnivoice/utils/lang_map.py"
        B["lower() Transformation"]
        C{"LANG_NAME_TO_ID Lookup"}
        D["System ID: 'fr'"]
        E["Error: Unsupported Language"]
    end

    A --> B
    B --> C
    C -- "Match Found" --> D
    C -- "No Match" --> E
```
Sources: [omnivoice/utils/lang_map.py:29-209](), [docs/lang_id_name_map.tsv:1-188]()

## Training Data Distribution

The model's proficiency in a language is generally correlated with the duration of training data available. The distribution ranges from major global languages with over 100,000 hours to low-resource languages with approximately 10 hours of data.

| Language | OmniVoice ID | ISO 639-3 | Training Duration (h) |
| :--- | :---: | :---: | :---: |
| English | `en` | `eng` | 206,061.1 |
| Chinese | `zh` | `cmn` | 111,343.3 |
| Spanish | `es` | `spa` | 27,559.74 |
| French | `fr` | `fra` | 23,675.32 |
| German | `de` | `deu` | 21,927.13 |
| Japanese | `ja` | `jpn` | 13,853.53 |
| Standard Arabic | `arb` | `arb` | 1,483.53 |
| Abkhazian | `ab` | `abk` | 57.27 |

Sources: [docs/lang_id_name_map.tsv:5-188](), [docs/languages.md:125-173]()

## Specifying Languages during Inference

When using the `OmniVoice.generate()` method or the CLI tools, the language can be specified using either the full name or the internal ID.

### Inference Parameters
The language parameter influences the text normalization and phonetic estimation stages of the pipeline.

*   **CLI Usage**: Use the `--language` flag with the `omnivoice-infer` tool.
*   **Python API**: Pass the `language` argument to `model.generate()`.

**Code-to-System Association**
```mermaid
graph LR
    subgraph "Input Configuration"
        CONFIG["OmniVoiceGenerationConfig"]
    end

    subgraph "Internal Processing"
        GEN["model.generate()"]
        MAP["lang_map.py"]
        DUR["RuleDurationEstimator"]
    end

    CONFIG -- "language='en'" --> GEN
    GEN -- "Lookup" --> MAP
    MAP -- "ID: 'en'" --> DUR
    DUR -- "Phonetic Weighting" --> Output["Audio Tokens"]
```
Sources: [omnivoice/utils/lang_map.py:20-24](), [docs/languages.md:5-9]()

### Handling Low-Resource Languages
For the 600+ languages with smaller data footprints (often ~10 hours), the model leverages cross-lingual transfer from high-resource languages. The `RuleDurationEstimator` uses Unicode range mapping to determine the appropriate script-based duration logic even if specific phonetic tables for a rare language are limited.

Sources: [docs/languages.md:1-10](), [docs/lang_id_name_map.tsv:2-100]()

---

# Page: Core Model Architecture

# Core Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnivoice/models/__init__.py](omnivoice/models/__init__.py)
- [omnivoice/models/omnivoice.py](omnivoice/models/omnivoice.py)

</details>



The OmniVoice model is a diffusion-based language model designed for high-fidelity, multilingual speech synthesis. It leverages a large language model (LLM) backbone to perform iterative refinement (unmasking) on discrete audio tokens. This architecture allows OmniVoice to support diverse tasks such as zero-shot voice cloning, attribute-based voice design, and autonomous speech generation across over 600 languages.

## Model Components

The architecture consists of three primary pillars: a transformer-based backbone, a multi-codebook discrete audio representation, and a diffusion-based generation mechanism.

### 1. LLM Backbone (Qwen)
OmniVoice utilizes a **Qwen**-based LLM as its core processing engine [omnivoice/models/omnivoice.py:158-174](). The model is registered with the HuggingFace Transformers library as `OmniVoice`, extending `PreTrainedModel` [omnivoice/models/omnivoice.py:193-196]().

### 2. Multi-Codebook Audio Representation
Audio is represented as discrete tokens across multiple layers (codebooks).
- **Vocab & Codebooks**: The model typically uses 8 audio codebooks with a vocabulary size of 1025 per codebook [omnivoice/models/omnivoice.py:163-165]().
- **Embeddings**: Audio tokens are projected into the LLM's hidden dimension using `audio_embeddings` [omnivoice/models/omnivoice.py:209-212]().
- **Layer Offsets**: To distinguish between tokens from different codebooks, the model applies `codebook_layer_offsets` [omnivoice/models/omnivoice.py:213-216]().

### 3. Diffusion Language Model
Unlike traditional autoregressive TTS, OmniVoice treats speech generation as a non-autoregressive diffusion process over discrete tokens.
- **Masking**: The model is trained to predict original tokens from masked versions.
- **Iterative Unmasking**: During inference, the model starts with a sequence of mask tokens and iteratively "fills them in" over a specified number of steps (e.g., 32 steps) [omnivoice/models/omnivoice.py:93]().

---

## Code Entity Mapping: Architecture to Implementation

The following diagram bridges the conceptual "Natural Language Space" of model components to the specific "Code Entity Space" found in `omnivoice/models/omnivoice.py`.

### System Component Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Configuration"]
        B["Backbone LLM"]
        C["Audio Token Logic"]
    end

    subgraph "Code Entity Space"
        A --> ["OmniVoiceConfig"]
        B --> ["OmniVoice.llm"]
        C --> ["audio_embeddings"]
        C --> ["audio_heads"]
        C --> ["codebook_layer_offsets"]
    end

    ["OmniVoiceConfig"] --> [omnivoice/models/omnivoice.py:157-183]
    ["OmniVoice.llm"] --> [omnivoice/models/omnivoice.py:198-207]
    ["audio_embeddings"] --> [omnivoice/models/omnivoice.py:209-212]
    ["audio_heads"] --> [omnivoice/models/omnivoice.py:217-220]
```
**Sources:** [omnivoice/models/omnivoice.py:157-220]()

---

## Data Flow: From Prompt to Tokens

OmniVoice processes three distinct types of inputs (text, voice prompts, and instructions) and maps them into a unified sequence for the transformer.

### Sequence Assembly Diagram
```mermaid
graph LR
    subgraph "Input Processing"
        Text["Target Text"]
        RefA["Reference Audio"]
        RefT["Reference Text"]
        Inst["Instruct String"]
    end

    subgraph "Code Entities"
        VCP["VoiceClonePrompt"]
        GT["GenerationTask"]
    end

    Text --> GT
    RefA --> VCP
    RefT --> VCP
    VCP --> GT
    Inst --> GT

    GT -- "model.forward()" --> LLM["Qwen LLM"]
    LLM -- "logits" --> Output["OmniVoiceModelOutput"]
```
**Sources:** [omnivoice/models/omnivoice.py:85-150]()

---

## Key Subsystems

The model's functionality is partitioned into several specialized subsystems that handle the complexities of speech generation.

### Generation Pipeline
The `model.generate()` method is the primary entry point for inference. It handles the iterative diffusion loop, classifier-free guidance (CFG), and long-form audio chunking.
*For details, see [Generation Pipeline](#2.1).*

### Generation Configuration
Inference behavior is governed by the `OmniVoiceGenerationConfig` [omnivoice/models/omnivoice.py:92-109](). This includes parameters for the diffusion schedule (`num_step`, `t_shift`), sampling temperatures, and audio processing flags (`denoise`, `preprocess_prompt`).
*For details, see [Generation Configuration Reference](#2.2).*

### Voice Modes
The model operates in three distinct modes:
1.  **Voice Cloning**: Mimics a reference speaker using `ref_audio` and `ref_text` encapsulated in `VoiceClonePrompt` [omnivoice/models/omnivoice.py:85-88]().
2.  **Voice Design**: Generates a voice based on descriptive attributes (e.g., "high pitch, fast speed").
3.  **Auto Voice**: Generates speech without specific speaker conditioning.
*For details, see [Voice Modes](#2.3).*

### Duration and Text Utilities
Accurate speech timing is critical for the diffusion process. The `RuleDurationEstimator` [omnivoice/models/omnivoice.py:63]() predicts the target audio length based on phonetic weights, while text utilities handle punctuation and chunking for long-form synthesis.
*For details, see [Duration Estimation and Text Utilities](#2.4).*

---

## Summary Table: Core Model Classes

| Class | Purpose | Source |
| :--- | :--- | :--- |
| `OmniVoiceConfig` | Defines LLM backbone, audio vocab size, and codebook weights. | [omnivoice/models/omnivoice.py:157-183]() |
| `OmniVoice` | Main model class; manages LLM, embeddings, and `forward`/`generate`. | [omnivoice/models/omnivoice.py:193-220]() |
| `OmniVoiceGenerationConfig` | Holds hyperparameters for the diffusion sampling process. | [omnivoice/models/omnivoice.py:92-109]() |
| `VoiceClonePrompt` | Dataclass for reference audio tokens and text during cloning. | [omnivoice/models/omnivoice.py:85-88]() |
| `GenerationTask` | Internal structure for batching and slicing inference requests. | [omnivoice/models/omnivoice.py:113-143]() |

**Sources:** [omnivoice/models/omnivoice.py:85-220]()

---

# Page: Generation Pipeline

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnivoice/models/omnivoice.py](omnivoice/models/omnivoice.py)
- [omnivoice/scripts/jsonl_to_webdataset.py](omnivoice/scripts/jsonl_to_webdataset.py)
- [omnivoice/utils/audio.py](omnivoice/utils/audio.py)

</details>



The `model.generate()` method in OmniVoice is a sophisticated inference pipeline that transforms text into high-quality speech through a multi-stage process involving text preprocessing, duration estimation, iterative unmasking diffusion, and audio post-processing. It supports three primary modes: **Voice Cloning**, **Voice Design**, and **Auto Voice**.

## Pipeline Overview

The generation flow is managed by the `OmniVoice` class [omnivoice/models/omnivoice.py:193-216](). The pipeline handles everything from raw input string manipulation to the final neural vocoding of discrete audio tokens.

### Data Flow and Code Entities
The following diagram maps the logical stages of generation to the specific classes and functions in the codebase.

**Generation Pipeline Architecture**
```mermaid
graph TD
    subgraph "Input Preprocessing"
        A["OmniVoice.generate()"] --> B["_prepare_generation_task()"]
        B --> C["RuleDurationEstimator"]
        B --> D["add_punctuation()"]
    end

    subgraph "Conditioning & Prompting"
        E["VoiceClonePrompt"] --> F["Whisper ASR (Fallback)"]
        F --> G["HiggsAudioV2TokenizerModel"]
    end

    subgraph "Core Diffusion Loop"
        H["_generate_short()"] --> I["Iterative Unmasking Loop"]
        I --> J["Classifier-Free Guidance"]
        J --> K["layer_penalty_factor"]
    end

    subgraph "Long-Form Strategy"
        L["_generate_long()"] --> M["chunk_text_punctuation()"]
        M --> H
        H --> N["cross_fade_chunks()"]
    end

    subgraph "Output Post-processing"
        N --> O["remove_silence()"]
        O --> P["fade_and_pad_audio()"]
    end

    style A stroke-width:2px
    style H stroke-width:2px
    style L stroke-width:2px
```
Sources: [omnivoice/models/omnivoice.py:1016-1112](), [omnivoice/models/omnivoice.py:1174-1350](), [omnivoice/models/omnivoice.py:1352-1405]()

---

## 1. Input Preprocessing

Before the model begins decoding, the input text and reference audio undergo normalization and preparation.

### Text Normalization and Chunking
*   **Punctuation**: The pipeline ensures the input text ends with appropriate punctuation (e.g., `.` or `。`) using `add_punctuation()` to improve prosody [omnivoice/utils/text.py:207-219]().
*   **Long-form Splitting**: If the estimated duration exceeds `audio_chunk_threshold` (default 30s), the text is split into smaller segments using `chunk_text_punctuation()` [omnivoice/utils/text.py:119-204](). This function is abbreviation-aware (e.g., it won't split on "Mr.") to maintain semantic integrity [omnivoice/utils/text.py:62-116]().

### Duration Estimation
The model requires a target sequence length for the audio tokens.
*   **Rule-Based Estimation**: `RuleDurationEstimator` calculates the required number of audio frames based on character counts and script-specific weights (e.g., CJK characters vs. Latin characters) [omnivoice/utils/duration.py:34-118]().
*   **Speed Control**: The `speed` parameter scales this estimate. A speed of 1.2x reduces the target length by dividing the estimate by 1.2 [omnivoice/models/omnivoice.py:1020-1035]().

Sources: [omnivoice/models/omnivoice.py:996-1050](), [omnivoice/utils/text.py:207-219](), [omnivoice/utils/duration.py:34-118]()

---

## 2. Voice Conditioning Modes

The pipeline adapts based on the provided conditioning signals:

| Mode | Input Requirements | Logic |
| :--- | :--- | :--- |
| **Voice Cloning** | `ref_audio`, `ref_text` (optional) | Uses Whisper ASR if `ref_text` is missing. Preprocesses reference audio to remove silence [omnivoice/models/omnivoice.py:954-994](). |
| **Voice Design** | `instruct` string | Maps natural language attributes (e.g., "whispering") to internal instruction tokens [omnivoice/models/omnivoice.py:1134-1155](). |
| **Auto Voice** | None | Generates speech using default internal embeddings [omnivoice/models/omnivoice.py:1115-1132](). |

Sources: [omnivoice/models/omnivoice.py:910-994]()

---

## 3. The Iterative Unmasking Loop

The core of OmniVoice is a non-autoregressive diffusion process over discrete audio tokens. This happens within `_generate_short()` [omnivoice/models/omnivoice.py:1174-1350]().

### The Diffusion Mechanism
1.  **Initialization**: The audio sequence is initialized with a special `audio_mask_id` (default 1024) across all 8 codebook layers [omnivoice/models/omnivoice.py:1210-1215]().
2.  **Iterative Refinement**: Over `num_step` (default 32), the model predicts the most likely tokens for the masked positions.
3.  **Confidence-Based Unmasking**: In each step, a portion of the masks is replaced by actual tokens based on the model's prediction confidence [omnivoice/models/omnivoice.py:1320-1345]().
4.  **Layer Penalty**: The `layer_penalty_factor` (default 5.0) ensures that lower (more significant) codebook layers are unmasked before higher (fine-detail) layers [omnivoice/models/omnivoice.py:1305-1315]().

### Classifier-Free Guidance (CFG)
To improve adherence to the prompt (voice or instruction), the model performs two forward passes per step:
*   **Conditional**: Prompt tokens are provided.
*   **Unconditional**: Prompt tokens are masked or dropped.
The final logits are extrapolated: $Logits_{final} = Logits_{uncond} + guidance\_scale \times (Logits_{cond} - Logits_{uncond})$ [omnivoice/models/omnivoice.py:1240-1270]().

Sources: [omnivoice/models/omnivoice.py:1210-1350](), [omnivoice/models/omnivoice.py:92-98]()

---

## 4. Long-Form Generation Strategy

For texts longer than the threshold, the `_generate_long()` method orchestrates the chunking strategy [omnivoice/models/omnivoice.py:1352-1405]().

**Long-Form Execution Flow**
```mermaid
sequenceDiagram
    participant M as OmniVoice.generate()
    participant L as _generate_long()
    participant S as _generate_short()
    participant P as AudioUtilities

    M->>L: Text > audio_chunk_threshold
    loop For each Text Chunk
        L->>S: Generate Audio Segment
        S-->>L: Return Waveform
    end
    L->>P: cross_fade_chunks()
    P-->>M: Final Continuous Audio
```

*   **Chunking**: Text is split at punctuation boundaries [omnivoice/models/omnivoice.py:1365-1375]().
*   **Cross-Fading**: To prevent audible "clicks" or transitions between segments, chunks are merged using `cross_fade_chunks()`, which applies a linear fade-in/out overlap [omnivoice/utils/audio.py:238-275]().

Sources: [omnivoice/models/omnivoice.py:1352-1405](), [omnivoice/utils/audio.py:238-275]()

---

## 5. Output Post-Processing

Once the tokens are generated and decoded into a waveform via the `HiggsAudioV2TokenizerModel` [omnivoice/models/omnivoice.py:1100-1105](), the following steps are applied:

1.  **Silence Removal**: Long silences within the generated audio are trimmed using `remove_silence()`, which leverages `pydub`'s `split_on_silence` [omnivoice/utils/audio.py:150-186]().
2.  **Fade and Pad**: To ensure a professional finish, `fade_and_pad_audio()` applies a 0.1s smooth fade-in/out and adds a tiny buffer of pure silence to the start and end [omnivoice/utils/audio.py:208-236]().
3.  **RMS Normalization**: If a reference audio was provided, the output volume is matched to the reference RMS level to ensure consistent loudness [omnivoice/models/omnivoice.py:1100-1110]().

Sources: [omnivoice/utils/audio.py:150-186](), [omnivoice/utils/audio.py:208-236](), [omnivoice/models/omnivoice.py:1090-1112]()

---

# Page: Generation Configuration Reference

# Generation Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/generation-parameters.md](docs/generation-parameters.md)
- [omnivoice/models/omnivoice.py](omnivoice/models/omnivoice.py)

</details>



This page provides a comprehensive technical reference for `OmniVoiceGenerationConfig`, the primary data structure used to control the behavior of the OmniVoice inference pipeline. These parameters influence the iterative unmasking process, classifier-free guidance, sampling randomness, and long-form audio segmentation.

## Configuration Overview

The generation configuration can be managed in two ways:
1.  **Direct Keyword Arguments**: Passing parameters directly to `model.generate(...)` [docs/generation-parameters.md:5-7]().
2.  **Configuration Object**: Instantiating an `OmniVoiceGenerationConfig` object and passing it to the `generate` method [docs/generation-parameters.md:9-13]().

The `OmniVoiceGenerationConfig` class is defined as a dataclass in the core model file [omnivoice/models/omnivoice.py:91-103]().

### Configuration Flow

The following diagram illustrates how the `OmniVoiceGenerationConfig` interacts with the `OmniVoice` model and the `GenerationTask` during the inference lifecycle.

**Figure 1: Generation Configuration Data Flow**
```mermaid
graph TD
    subgraph "Input_Space"
        A["User_Parameters"]
        B["OmniVoiceGenerationConfig"]
    end

    subgraph "Code_Entity_Space"
        C["OmniVoice.generate"]
        D["GenerationTask"]
        E["OmniVoice._generate_batch"]
        F["OmniVoice._iterative_unmasking"]
    end

    A -->|kwargs| C
    B -->|generation_config| C
    C -->|Extract_Params| D
    D -->|get_indices| E
    E -->|Apply_num_step_guidance_scale| F
    B -->|audio_chunk_threshold| D
```
Sources: [omnivoice/models/omnivoice.py:91-103](), [omnivoice/models/omnivoice.py:112-128](), [docs/generation-parameters.md:5-14]()

---

## Parameter Reference

### Decoding Parameters
These parameters control the fundamental behavior of the Diffusion Language Model (DLM) iterative process.

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `num_step` | `int` | `32` | The number of iterative unmasking steps. Higher values improve quality but increase latency. |
| `guidance_scale` | `float` | `2.0` | Classifier-free guidance (CFG) scale. Controls how strongly the model follows the conditioning (text/voice). |
| `t_shift` | `float` | `0.1` | Time-step shift for the noise schedule. Lower values focus more on early decoding steps. |
| `denoise` | `bool` | `True` | If enabled, prepends the `<|denoise|>` token to the input to signal cleaner speech production. |

**Technical Detail**: The `num_step` parameter determines the granularity of the unmasking schedule. A value of `16` is recommended for high-speed inference, while `32` or `64` are used for maximum quality [docs/generation-parameters.md:20]().

Sources: [omnivoice/models/omnivoice.py:92-99](), [docs/generation-parameters.md:16-23]()

### Sampling and Penalty Parameters
These parameters adjust the stochastic nature of token selection and the relationship between different audio codebook layers.

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `layer_penalty_factor` | `float` | `5.0` | Penalty applied to deeper codebook layers. Higher values force the model to unmask lower (more critical) layers first. |
| `position_temperature` | `float` | `5.0` | Temperature for selecting which masked positions to fill next. `0.0` is deterministic. |
| `class_temperature` | `float` | `0.0` | Temperature for sampling specific token values. `0.0` is greedy (deterministic). |

**Layer Penalty Implementation**: In the OmniVoice architecture, there are 8 codebook layers [omnivoice/models/omnivoice.py:179](). The `layer_penalty_factor` ensures hierarchical consistency by prioritizing the reconstruction of coarse acoustic features before fine-grained details [docs/generation-parameters.md:31]().

Sources: [omnivoice/models/omnivoice.py:95-98](), [docs/generation-parameters.md:27-31]()

### Duration and Speed Control
OmniVoice supports both explicit duration targets and relative speed adjustments. These can be passed as single values or per-item lists for batching [docs/generation-parameters.md:35]().

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `duration` | `float` | `None` | Fixed output duration in seconds. Overrides `speed`. |
| `speed` | `float` | `None` | Speed factor (e.g., `1.2` for 20% faster). Ignored if `duration` is set. |

**Priority Logic**: `duration` > `speed`. If both are `None`, the model defaults to a speed of `1.0` using the `RuleDurationEstimator` [docs/generation-parameters.md:45-50]().

Sources: [docs/generation-parameters.md:33-50](), [omnivoice/models/omnivoice.py:121-122]()

### Pre/Post Processing Parameters
These flags control the automatic cleaning of audio data before and after the core generation loop.

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `preprocess_prompt` | `bool` | `True` | Whether to remove long silences in reference audio and normalize reference text [docs/generation-parameters.md:56](). |
| `postprocess_output` | `bool` | `True` | Apply post-processing (silence removal) to the final generated waveform [docs/generation-parameters.md:57](). |

Sources: [omnivoice/models/omnivoice.py:100-101](), [docs/generation-parameters.md:53-57]()

### Long-Form Generation Parameters
These settings manage the automatic chunking of long text inputs to maintain constant VRAM consumption regardless of sequence length [docs/generation-parameters.md:61]().

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `audio_chunk_duration` | `float` | `15.0` | Target duration for individual chunks when splitting long text. |
| `audio_chunk_threshold` | `float` | `30.0` | The estimated duration limit (in seconds) that triggers the chunking pipeline. |

**Implementation**: The `GenerationTask.get_indices` method uses `audio_chunk_threshold` multiplied by the `frame_rate` to categorize tasks into `short_idx` and `long_idx` [omnivoice/models/omnivoice.py:124-128]().

Sources: [omnivoice/models/omnivoice.py:102-103](), [docs/generation-parameters.md:59-67]()

---

## System Interaction Diagram

This diagram maps the high-level configuration parameters to the internal logic used during the unmasking loop.

**Figure 2: Configuration Mapping to Code Entities**
```mermaid
graph LR
    subgraph "OmniVoiceGenerationConfig"
        GS["guidance_scale"]
        LPF["layer_penalty_factor"]
        PT["position_temperature"]
        TS["t_shift"]
    end

    subgraph "Inference_Logic"
        DLM["OmniVoice._iterative_unmasking"]
        SCHED["Noise_Schedule_Calculation"]
        SAMP["Token_Sampling_Logic"]
    end

    GS -->|Scale_Logits| DLM
    TS -->|Adjust_Alpha_Bar| SCHED
    LPF -->|Modify_Mask_Scores| SAMP
    PT -->|Gumbel_Softmax_Positions| SAMP

    SCHED --> DLM
    SAMP --> DLM
```
Sources: [omnivoice/models/omnivoice.py:92-103](), [docs/generation-parameters.md:16-31]()

## Trade-offs and Best Practices

1.  **Latency vs. Quality**: Decreasing `num_step` from 32 to 16 provides a near 2x speedup with a slight reduction in prosodic nuance [docs/generation-parameters.md:20]().
2.  **Guidance Scale**: A `guidance_scale` of 2.0 is standard. Increasing it to 3.0+ can improve speaker similarity in Voice Cloning but may introduce robotic artifacts or "over-processed" audio [docs/generation-parameters.md:22]().
3.  **Denoising**: The `denoise=True` flag is highly recommended for most tasks as it invokes the `<|denoise|>` special token, which leverages the model's ability to filter out background noise present in the training data [docs/generation-parameters.md:21]().
4.  **Deterministic vs. Stochastic**: For production environments requiring reproducible outputs, set `position_temperature` and `class_temperature` to `0.0` [docs/generation-parameters.md:29-30]().

Sources: [docs/generation-parameters.md:1-67]()

---

# Page: Voice Modes

# Voice Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/voice-design.md](docs/voice-design.md)
- [omnivoice/models/omnivoice.py](omnivoice/models/omnivoice.py)
- [omnivoice/utils/voice_design.py](omnivoice/utils/voice_design.py)

</details>



OmniVoice provides three distinct generation modes to control the identity and characteristics of the synthesized speech. These modes allow users to either replicate an existing voice, design a new one using natural language descriptors, or let the model autonomously select a speaker. All modes are unified under the `model.generate()` interface [omnivoice/models/omnivoice.py:21-26]().

## 1. Voice Cloning

Voice Cloning (Zero-Shot TTS) allows the model to replicate a speaker's identity based on a short reference audio clip (typically 3-10 seconds).

### Technical Implementation
The cloning process relies on the `VoiceClonePrompt` dataclass [omnivoice/models/omnivoice.py:84-89](). When `ref_audio` is provided to `model.generate()`, the following data flow occurs:

1.  **Audio Tokenization**: The reference audio is processed by the `HiggsAudioV2TokenizerModel` [omnivoice/models/omnivoice.py:49]() to extract discrete audio tokens across 8 codebook layers [omnivoice/models/omnivoice.py:165-182]().
2.  **Transcription (Whisper Fallback)**:
    *   If `ref_text` is provided, it is used directly as the prompt prefix.
    *   If `ref_text` is omitted, the model automatically invokes **Whisper ASR** to transcribe the reference audio [omnivoice/models/omnivoice.py:59-65]().
3.  **Conditioning**: The extracted `ref_audio_tokens` and the corresponding `ref_text` are encapsulated into a `GenerationTask` [omnivoice/models/omnivoice.py:113-122](). The model uses these as a prefix to maintain speaker consistency and prosody during the iterative unmasking process.

### Data Structure: VoiceClonePrompt
| Field | Type | Description |
| :--- | :--- | :--- |
| `ref_audio_tokens` | `torch.Tensor` | Shape (8, T), discrete tokens from the codec. |
| `ref_text` | `str` | Normalized transcription of the reference audio. |
| `ref_rms` | `float` | Root Mean Square value used for volume normalization. |

**Sources:** [omnivoice/models/omnivoice.py:84-122](), [omnivoice/models/omnivoice.py:177-182]()

---

## 2. Voice Design

Voice Design enables the creation of synthetic voices using an `instruct` string. This mode maps natural language attributes to the model's latent speaker space without requiring reference audio.

### Attribute Categories and Normalization
Attributes are categorized into mutually exclusive sets within `_INSTRUCT_CATEGORIES` [omnivoice/utils/voice_design.py:31-46](). The model supports bilingual instructions (English and Chinese) and performs internal normalization.

| Category | Supported Attributes (Examples) |
| :--- | :--- |
| **Gender** | `male`, `female`, `男`, `女` |
| **Age** | `child`, `young adult`, `elderly`, `少年`, `中年` |
| **Pitch** | `low pitch`, `high pitch`, `低音调`, `极高音调` |
| **Style** | `whisper`, `耳语` |
| **Accent (EN)** | `american accent`, `british accent`, `indian accent` |
| **Dialect (ZH)** | `四川话`, `东北话`, `河南话`, `陕西话` |

### Implementation Logic
The `omnivoice.utils.voice_design` module handles the mapping and validation of these strings:
*   **`_INSTRUCT_MUTUALLY_EXCLUSIVE`**: A list of sets ensuring that conflicting attributes (e.g., "male" and "female") are not processed simultaneously [omnivoice/utils/voice_design.py:50-57]().
*   **`_INSTRUCT_EN_TO_ZH` / `_INSTRUCT_ZH_TO_EN`**: Translation dictionaries that allow mixed-language strings like `"female, 青年"` to be normalized to a consistent internal representation [omnivoice/utils/voice_design.py:48-54]().
*   **Bilingual Handling**: The regex `_ZH_RE` identifies Chinese characters to route attributes to `_INSTRUCT_VALID_ZH` or `_INSTRUCT_VALID_EN` [omnivoice/utils/voice_design.py:27-66]().

**Sources:** [docs/voice-design.md:34-104](), [omnivoice/utils/voice_design.py:27-67]()

---

## 3. Auto Voice

Auto Voice is the default mode when neither `ref_audio` nor `instruct` is provided.

*   **Behavior**: The model samples a speaker identity from its learned distribution.
*   **Use Case**: Ideal for generic narrations where a specific voice identity is not required.
*   **Code Trigger**: In `model.generate()`, the `GenerationTask` is initialized with `ref_audio_tokens=None` and `instructs=None`. The model then proceeds with unconditioned generation [omnivoice/models/omnivoice.py:113-122]().

**Sources:** [omnivoice/models/omnivoice.py:113-143]()

---

## Data Flow and Code Entity Mapping

The following diagrams illustrate how user inputs translate into internal code structures and the logic flow within the generation pipeline.

### Diagram: Input Space to Code Entity Mapping
This diagram shows how the three modes are parsed into the `GenerationTask` object.

```mermaid
graph TD
    subgraph "User_Input_Space"
        A1["ref_audio + ref_text"] -- "Voice Cloning" --> B
        A2["instruct string"] -- "Voice Design" --> B
        A3["text only"] -- "Auto Voice" --> B
    end

    subgraph "Code_Entity_Space_(omnivoice/models/omnivoice.py)"
        B["model.generate()"]
        C["GenerationTask"]
        D["VoiceClonePrompt"]
        
        B --> C
        C -->|ref_audio_tokens| D
        C -->|instructs| E["List[Optional[str]]"]
    end

    subgraph "Utility_Space"
        F["Whisper_ASR_Fallback"]
        G["_INSTRUCT_ALL_VALID"]
    end

    A1 -.->|if_ref_text_is_None| F
    F -.->|transcribes| D
    A2 -.->|validation| G
    G -.-> E
```
**Sources:** [omnivoice/models/omnivoice.py:84-143](), [omnivoice/utils/voice_design.py:59-67]()

### Diagram: Voice Design Normalization Flow
This diagram details the internal processing of the `instruct` parameter.

```mermaid
graph LR
    subgraph "Input_Normalization"
        IN["'female, 青年, british accent'"] --> SPLIT["re.split"]
        SPLIT --> CLEAN["strip_and_lower"]
    end

    subgraph "Logic_(omnivoice/utils/voice_design.py)"
        CLEAN --> TRANS["_INSTRUCT_ZH_TO_EN"]
        TRANS --> VALID["_INSTRUCT_ALL_VALID_Check"]
        VALID --> EXCL["_INSTRUCT_MUTUALLY_EXCLUSIVE_Check"]
    end

    subgraph "Model_Injection"
        EXCL --> TOK["Tokenized_Instruct"]
        TOK --> LLM["Qwen_LLM_Backbone"]
    end
```
**Sources:** [omnivoice/utils/voice_design.py:25-67](), [docs/voice-design.md:105-120]()

---

# Page: Duration Estimation and Text Utilities

# Duration Estimation and Text Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnivoice/utils/common.py](omnivoice/utils/common.py)
- [omnivoice/utils/duration.py](omnivoice/utils/duration.py)
- [omnivoice/utils/text.py](omnivoice/utils/text.py)

</details>



The generation pipeline in OmniVoice relies on sophisticated text processing to ensure high-quality audio synthesis. This involves two primary stages: preparing the text for the model via chunking and normalization, and estimating the required audio duration based on the linguistic properties of the input text across more than 600 supported languages.

## Duration Estimation with RuleDurationEstimator

OmniVoice uses a rule-based approach to estimate the duration of generated audio when a specific duration is not provided by the user. The `RuleDurationEstimator` class calculates these estimates by mapping Unicode characters to phonetic weights that represent relative speaking time [omnivoice/utils/duration.py:20-23,31]().

### Phonetic Weight Table
The estimator uses a baseline where one Latin character represents a weight of `1.0` (approximately 40-50ms of audio) [omnivoice/utils/duration.py:38-39,55](). Other scripts are weighted relative to this baseline based on their information density and syllabic structure:

| Category | Weight | Script Examples |
| :--- | :--- | :--- |
| `cjk` | 3.0 | Chinese, Japanese Kanji [omnivoice/utils/duration.py:41]() |
| `hangul` | 2.5 | Korean Hangul [omnivoice/utils/duration.py:43]() |
| `kana` | 2.2 | Japanese Hiragana/Katakana [omnivoice/utils/duration.py:44]() |
| `indic` | 1.8 | Hindi, Bengali, Tamil, etc. [omnivoice/utils/duration.py:48]() |
| `arabic` | 1.5 | Arabic, Persian, Urdu [omnivoice/utils/duration.py:52]() |
| `digit` | 3.5 | Numbers (expanded during speech) [omnivoice/utils/duration.py:63]() |
| `punctuation`| 0.5 | Pause capability [omnivoice/utils/duration.py:61]() |
| `mark` | 0.0 | Diacritics/Accents (Silent) [omnivoice/utils/duration.py:64]() |

### Implementation Details
The estimation process utilizes a list of Unicode ranges (`self.ranges`) stored as tuples of `(End_Codepoint, Type_Key)` [omnivoice/utils/duration.py:73](). To ensure high performance, the estimator uses `bisect` for fast binary searching of these ranges [omnivoice/utils/duration.py:25,72]().

**Logic Flow of RuleDurationEstimator**
The following diagram illustrates how a string is converted into a duration estimate.

Title: "RuleDurationEstimator Logic Flow"
```mermaid
graph TD
    subgraph "RuleDurationEstimator_Logic"
        Input["Input_Text_String"] --> Loop["Iterate_Characters"]
        Loop --> Unicode["Get_ord_char"]
        Unicode --> Bisect["bisect_left_self_ranges"]
        Bisect --> Map["Map_to_Script_Category"]
        Map --> Weight["Lookup_weight_in_self_weights"]
        Weight --> Accumulate["Sum_total_weight"]
        Accumulate --> Final["Multiply_by_0_05s_Baseline"]
    end
```

**Sources:**
* [omnivoice/utils/duration.py:31-158]()
* [omnivoice/utils/duration.py:20-25]()

---

## Text Processing Utilities

Text utilities in `omnivoice/utils/text.py` handle the structural preparation of text before it is passed to the diffusion model. This ensures that the model receives text in manageable chunks and with proper terminal punctuation.

### Sentence Splitting and Chunking
The function `chunk_text_punctuation` splits long input text into smaller segments based on punctuation boundaries [omnivoice/utils/text.py:119-123]().

*   **Abbreviation Awareness:** The splitter avoids breaking sentences at common abbreviations (e.g., "Mr.", "Dr.", "Jan.") by checking the `ABBREVIATIONS` set [omnivoice/utils/text.py:62-116,152-158]().
*   **Punctuation Handling:** It identifies split points using `SPLIT_PUNCTUATION` (`.,;:!?。，；：！？`) [omnivoice/utils/text.py:29]().
*   **Chunk Merging:** After splitting into sentences, it merges short sentences into chunks up to a specified `chunk_len` to optimize model throughput [omnivoice/utils/text.py:166-178]().
*   **Undersized Chunk Post-processing:** If a `min_chunk_len` is provided, the function merges undersized trailing chunks with previous ones to prevent the model from generating audio for fragments that are too short [omnivoice/utils/text.py:182-198]().

### Punctuation Normalization
The `add_punctuation` utility ensures that every input string ends with a valid terminal mark [omnivoice/utils/text.py:207](). This is critical for the model to correctly predict the prosody of the end of an utterance.

*   **Language Detection:** It checks if the text contains Chinese characters using the Unicode range `\u4e00` to `\u9fff` [omnivoice/utils/text.py:215]().
*   **Terminal Marks:** If no terminal punctuation from `END_PUNCTUATION` is present, it appends `。` for Chinese text or `.` for other languages [omnivoice/utils/text.py:214-217,32-59]().

**Sources:**
* [omnivoice/utils/text.py:29-59]()
* [omnivoice/utils/text.py:119-204]()
* [omnivoice/utils/text.py:207-219]()

---

## Integration in Generation Pipeline

The text utilities and duration estimator are integrated directly into the `OmniVoice.generate()` workflow. This ensures that raw user input is transformed into a format the diffusion model can process effectively.

Title: "Text and Duration Utility Integration"
```mermaid
graph LR
    UserText["User_Input_Text"] --> AddPunc["add_punctuation"]
    AddPunc --> Chunking["chunk_text_punctuation"]
    
    subgraph "Per_Chunk_Processing"
        Chunking --> Estimator["RuleDurationEstimator"]
        Estimator --> Dur["Calculated_Duration"]
        Dur --> Model["OmniVoice_Diffusion_Model"]
        Chunking --> Model
    end
    
    Model --> Audio["Synthesized_Audio"]
```

### System Entity Mapping

| System Concept | Code Entity | File Location |
| :--- | :--- | :--- |
| Text Chunking | `chunk_text_punctuation` | [omnivoice/utils/text.py:119]() |
| Terminal Punctuation | `add_punctuation` | [omnivoice/utils/text.py:207]() |
| Duration Logic | `RuleDurationEstimator` | [omnivoice/utils/duration.py:31]() |
| Abbreviation List | `ABBREVIATIONS` | [omnivoice/utils/text.py:62]() |
| Script Ranges | `self.ranges` | [omnivoice/utils/duration.py:73]() |
| Boolean Parsing | `str2bool` | [omnivoice/utils/common.py:27]() |
| Determinism | `fix_random_seed` | [omnivoice/utils/common.py:46]() |

**Sources:**
* [omnivoice/utils/text.py:1-220]()
* [omnivoice/utils/duration.py:1-158]()
* [omnivoice/utils/common.py:18-57]()

---

# Page: Command-Line Interfaces

# Command-Line Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnivoice/cli/__init__.py](omnivoice/cli/__init__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



OmniVoice provides a suite of command-line interfaces (CLIs) designed to facilitate everything from quick local testing to large-scale batch processing and interactive web demonstrations. These tools wrap the underlying `OmniVoice` model class and its `generate` method, providing a user-friendly way to access the model's three primary voice modes: Voice Cloning, Voice Design, and Auto Voice.

The CLI entrypoints are registered as console scripts in the package configuration, allowing them to be invoked directly from the terminal after installation.

### High-Level CLI Architecture

The CLI tools act as orchestration wrappers. They handle device detection, model loading via `OmniVoice.from_pretrained`, and argument parsing before passing parameters to the generation pipeline.

**CLI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "CLI Entrypoints (Natural Language Space)"
        A["omnivoice-infer"] 
        B["omnivoice-infer-batch"]
        C["omnivoice-demo"]
    end

    subgraph "Code Entity Space (omnivoice/cli/)"
        A1["omnivoice.cli.infer:main"]
        B1["omnivoice.cli.infer_batch:main"]
        C1["omnivoice.cli.demo:main"]
    end

    subgraph "Core Model Logic"
        D["OmniVoice.from_pretrained()"]
        E["OmniVoice.generate()"]
    end

    A --> A1
    B --> B1
    C --> C1
    
    A1 --> D
    A1 --> E
    B1 --> D
    B1 --> E
    C1 --> D
    C1 --> E
```
**Sources:** [pyproject.toml:57-60](), [omnivoice/cli/__init__.py:1-1]()

---

### 3.1 omnivoice-infer (Single Inference)
The `omnivoice-infer` tool is the primary interface for generating individual speech samples. It supports all model features, including zero-shot cloning from a reference file and attribute-based voice design via natural language instructions.

**Key Capabilities:**
*   **Voice Cloning**: Pass `--ref_audio` and optionally `--ref_text`. If `--ref_text` is omitted, the tool typically triggers Whisper ASR for transcription.
*   **Voice Design**: Use the `--instruct` flag to provide attributes (e.g., `"female, low pitch"`).
*   **Hardware Selection**: Automatically detects CUDA or MPS devices.

For a full reference of all flags (such as `--num_step`, `--guidance_scale`, and `--speed`) and usage examples, see **[omnivoice-infer (Single Inference)](#3.1)**.

**Sources:** [pyproject.toml:58-58]()

---

### 3.2 omnivoice-infer-batch (Batch Inference)
For processing large datasets or running evaluations, `omnivoice-infer-batch` provides a high-throughput execution engine. It is designed to consume a manifest file (JSONL) containing multiple generation tasks.

**Key Capabilities:**
*   **JSONL Manifests**: Reads a list of tasks where each line specifies the text, language, and voice conditioning.
*   **Parallelism**: Designed to utilize multi-GPU distribution strategies to maximize hardware utilization.
*   **Structured Output**: Automatically organizes generated `.wav` files into a specified output directory.

For details on the JSONL schema and multi-GPU configuration, see **[omnivoice-infer-batch (Batch Inference)](#3.2)**.

**Sources:** [pyproject.toml:59-59]()

---

### 3.3 omnivoice-demo (Gradio Web UI)
The `omnivoice-demo` command launches a local Gradio-based web interface. This is the most accessible way to experiment with the model's capabilities without managing complex CLI flags.

**Key Capabilities:**
*   **Interactive Tabs**: Separate interfaces for Voice Cloning and Voice Design.
*   **Real-time Tuning**: Sliders for parameters like `num_step`, `guidance_scale`, and `speed`.
*   **Network Configuration**: Supports `--ip` and `--port` flags for hosting the demo.

For instructions on launching and navigating the UI, see **[omnivoice-demo (Gradio Web UI)](#3.3)**.

**Sources:** [pyproject.toml:60-60](), [pyproject.toml:38-38]()

---

### CLI Implementation Map

The following table maps the terminal commands to their respective implementation entrypoints within the `omnivoice` source tree.

| Command | Python Entrypoint | Primary Purpose |
| :--- | :--- | :--- |
| `omnivoice-infer` | `omnivoice.cli.infer:main` | Single file generation & quick testing |
| `omnivoice-infer-batch` | `omnivoice.cli.infer_batch:main` | Large-scale synthesis & evaluation |
| `omnivoice-demo` | `omnivoice.cli.demo:main` | Interactive Gradio Web UI |

**Sources:** [pyproject.toml:57-60]()

---

# Page: omnivoice-infer (Single Inference)

# omnivoice-infer (Single Inference)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [omnivoice/cli/infer.py](omnivoice/cli/infer.py)

</details>



The `omnivoice-infer` CLI is the primary entry point for performing single-item text-to-speech synthesis with OmniVoice. It wraps the high-level `OmniVoice` class API into a command-line tool, supporting all three primary generation modes: **Voice Cloning**, **Voice Design**, and **Auto Voice**.

## Device Auto-Detection Logic

When the `--device` flag is not explicitly provided, the CLI employs an automatic detection strategy to select the most performant available hardware.

### Implementation: get_best_device()
The detection follows a strict hierarchy defined in the `get_best_device` function [omnivoice/cli/infer.py:33-39]():
1.  **CUDA**: If `torch.cuda.is_available()` returns `True`, the model defaults to the primary NVIDIA GPU [omnivoice/cli/infer.py:35-36]().
2.  **MPS**: If running on Apple Silicon and `torch.backends.mps.is_available()` is `True`, it uses the Metal Performance Shaders backend [omnivoice/cli/infer.py:37-38]().
3.  **CPU**: Falls back to CPU if no specialized accelerators are detected [omnivoice/cli/infer.py:39]().

The model is loaded with `dtype=torch.float16` by default to optimize VRAM usage and inference speed [omnivoice/cli/infer.py:130-132]().

**Sources:**
- [omnivoice/cli/infer.py:33-39]() (Device detection logic)
- [omnivoice/cli/infer.py:130-132]() (Model loading implementation)

## CLI Reference

The CLI uses `argparse` to manage a wide array of parameters ranging from model paths to diffusion sampling hyperparameters [omnivoice/cli/infer.py:42-119]().

### Core Arguments
| Flag | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--model` | `str` | `k2-fsa/OmniVoice` | HuggingFace repo ID or local path to checkpoint [omnivoice/cli/infer.py:47-52](). |
| `--text` | `str` | **Required** | The input text to be synthesized [omnivoice/cli/infer.py:53-58](). |
| `--output` | `str` | **Required** | Path to save the generated `.wav` file [omnivoice/cli/infer.py:59-64](). |
| `--language` | `str` | `None` | Language name (e.g., "English") or code (e.g., "en") [omnivoice/cli/infer.py:86-90](). |

### Mode-Specific Arguments
| Flag | Type | Description |
| :--- | :--- | :--- |
| `--ref_audio` | `str` | Path to reference audio for **Voice Cloning** [omnivoice/cli/infer.py:66-71](). |
| `--ref_text` | `str` | Transcript of the reference audio. If omitted, the pipeline may use fallback transcription [omnivoice/cli/infer.py:72-77](). |
| `--instruct` | `str` | Comma-separated attributes (e.g., "male, British accent") for **Voice Design** [omnivoice/cli/infer.py:79-84](). |

### Generation Hyperparameters
| Flag | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--num_step` | `int` | `32` | Number of diffusion sampling steps [omnivoice/cli/infer.py:92](). |
| `--guidance_scale` | `float` | `2.0` | Classifier-free guidance scale [omnivoice/cli/infer.py:93](). |
| `--speed` | `float` | `1.0` | Speed factor (>1.0 is faster) [omnivoice/cli/infer.py:94](). |
| `--duration` | `float` | `None` | Fixed output duration in seconds. Overrides speed [omnivoice/cli/infer.py:95-102](). |
| `--t_shift` | `float` | `0.1` | Time shift for the diffusion scheduler [omnivoice/cli/infer.py:103](). |
| `--denoise` | `bool` | `True` | Whether to apply the denoiser to the output [omnivoice/cli/infer.py:104](). |
| `--layer_penalty_factor`| `float` | `5.0` | Penalty factor for layer-wise sampling [omnivoice/cli/infer.py:110](). |

**Sources:**
- [omnivoice/cli/infer.py:42-119]() (Full ArgumentParser definition)

---

## Data Flow and Implementation

The CLI serves as a bridge between the user's shell and the `OmniVoice.generate()` method. The following diagram illustrates how CLI arguments are mapped to internal model components.

### Data Flow: CLI to Model Engine
Title: omnivoice-infer Execution Pipeline
```mermaid
graph TD
    subgraph CLI_Layer ["omnivoice.cli.infer"]
        A["get_parser()"] --> B["main()"]
        B --> C["get_best_device()"]
    end

    subgraph Model_Layer ["omnivoice.models.omnivoice"]
        C --> D["OmniVoice.from_pretrained()"]
        B --> E["OmniVoice.generate()"]
    end

    subgraph Generation_Pipeline ["omnivoice.models.omnivoice.generate"]
        E --> F["Duration Estimation"]
        E --> G["Diffusion Sampling Loop"]
        E --> H["Vocoder / Denoise"]
    end

    F --> G
    G --> H
    H --> I["soundfile.write()"]
```
**Sources:**
- [omnivoice/cli/infer.py:122-154]() (Main execution flow)
- [omnivoice/cli/infer.py:33-39]() (Device detection)

---

## Usage Examples

### 1. Voice Cloning
Synthesize speech using a reference audio file to capture a specific speaker's identity [omnivoice/cli/infer.py:7-10]().
```bash
omnivoice-infer \
    --model k2-fsa/OmniVoice \
    --text "Zero-shot voice cloning allows me to speak like you." \
    --ref_audio ./path/to/speaker_ref.wav \
    --ref_text "The transcription of the reference audio." \
    --output cloned_voice.wav
```

### 2. Voice Design
Synthesize speech by describing the voice characteristics using natural language instructions [omnivoice/cli/infer.py:12-15]().
```bash
omnivoice-infer \
    --model k2-fsa/OmniVoice \
    --text "This voice was designed using text instructions." \
    --instruct "male, British accent" \
    --output designed_voice.wav
```

### 3. Auto Voice
Generate speech with a default or randomly assigned voice profile [omnivoice/cli/infer.py:17-19]().
```bash
omnivoice-infer \
    --model k2-fsa/OmniVoice \
    --text "Hello, this is a text for text-to-speech." \
    --output auto_voice.wav
```

### 4. Advanced Control (Speed & Duration)
To force a specific duration (e.g., for fitting an advertisement slot), use the `--duration` flag [omnivoice/cli/infer.py:95-102]().
```bash
omnivoice-infer \
    --text "This sentence must be exactly five seconds long." \
    --duration 5.0 \
    --output timed_output.wav
```

**Sources:**
- [omnivoice/cli/infer.py:6-20]() (Usage examples in docstrings)

---

## Code Entity Mapping

The following diagram maps the CLI flags to the specific code entities and data structures they manipulate within the system.

### Entity Mapping: Flags to Logic
Title: CLI Flag to Code Entity Mapping
```mermaid
classDiagram
    class CLI_Args {
        --model: str
        --text: str
        --ref_audio: str
        --instruct: str
        --num_step: int
        --guidance_scale: float
    }

    class OmniVoice {
        +from_pretrained(model_id, device_map, dtype)
        +generate(text, language, ref_audio, ref_text, instruct, ...)
    }

    class soundfile {
        +write(file, data, samplerate)
    }

    CLI_Args --> OmniVoice : "invokes from_pretrained [line 130]"
    CLI_Args --> OmniVoice : "invokes generate [line 135]"
    OmniVoice --> soundfile : "output passed to sf.write [line 153]"
```

**Sources:**
- [omnivoice/cli/infer.py:130-153]() (Argument to function mapping)
- [omnivoice/models/omnivoice.py:29]() (OmniVoice class import)

---

# Page: omnivoice-infer-batch (Batch Inference)

# omnivoice-infer-batch (Batch Inference)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnivoice/cli/infer_batch.py](omnivoice/cli/infer_batch.py)
- [omnivoice/utils/data_utils.py](omnivoice/utils/data_utils.py)

</details>



The `omnivoice-infer-batch` CLI is designed for high-throughput speech generation across multiple GPUs. It processes a manifest of requests from a JSONL file, distributes them across available hardware using a process pool, and saves the resulting audio files to a structured output directory.

## Overview and Purpose

While `omnivoice-infer` is intended for single-sample testing, `omnivoice-infer-batch` provides the necessary infrastructure for large-scale evaluation and production-grade synthesis [omnivoice/cli/infer_batch.py:18-21](). It leverages `ProcessPoolExecutor` to manage worker processes, where each worker holds its own instance of the `OmniVoice` model on a dedicated GPU [omnivoice/cli/infer_batch.py:41-47](), [omnivoice/cli/infer_batch.py:207-213]().

### Key Capabilities
*   **Multi-GPU Distribution**: Automatically detects available CUDA or MPS devices and scales workers accordingly [omnivoice/cli/infer_batch.py:56-62]().
*   **Flexible Generation Modes**: Supports Voice Cloning, Voice Design, and Auto Voice within the same batch file [omnivoice/cli/infer_batch.py:27-32]().
*   **Throughput Optimization**: Supports both fixed-size batching (`--batch_size`) and duration-based batching (`--batch_duration`), grouping samples by total audio length to maximize GPU utilization [omnivoice/cli/infer_batch.py:141-152]().
*   **Error Resilience**: Individual task failures are caught within a `try-except` block, logged with tracebacks, and reported without crashing the entire batch process [omnivoice/cli/infer_batch.py:280-285]().

Sources: [omnivoice/cli/infer_batch.py:18-62](), [omnivoice/cli/infer_batch.py:141-152](), [omnivoice/cli/infer_batch.py:207-213](), [omnivoice/cli/infer_batch.py:280-285]()

---

## JSONL Test List Schema

The input to the CLI is a JSONL (JSON Lines) file where each line is a self-contained generation request. The file is parsed by `read_test_list()` [omnivoice/utils/data_utils.py:29-68]().

### Schema Definition

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `id` | String | Yes | Unique identifier for the sample (used for the output filename). |
| `text` | String | Yes | The target text to be synthesized. |
| `ref_audio` | String | Optional | Path to reference audio (Required for Voice Cloning). |
| `ref_text` | String | Optional | Transcript of reference audio (If omitted, Whisper ASR is used). |
| `instruct` | String | Optional | Speaker attributes (e.g., "male, low pitch") for Voice Design. |
| `language_id` | String | Optional | ISO language code (e.g., "en", "zh"). |
| `language_name`| String | Optional | Full language name. Used by evaluation scripts, not the model [omnivoice/utils/data_utils.py:37-40](). |
| `duration` | Float | Optional | Fixed output duration in seconds. |
| `speed` | Float | Optional | Speed factor (default: 1.0). |

Sources: [omnivoice/cli/infer_batch.py:79-92](), [omnivoice/utils/data_utils.py:29-68]()

---

## System Architecture and Data Flow

The batch inference system uses a producer-consumer model. The main process reads the test list and submits tasks to a `ProcessPoolExecutor`.

### Logic Flow Diagram
This diagram illustrates the transition from the CLI entry point to the parallel worker processes.

```mermaid
graph TD
    subgraph "Main Process [omnivoice.cli.infer_batch]"
        START["CLI Start"] --> PARSE["argparse: get_parser()"]
        PARSE --> READ["read_test_list()"]
        READ --> DETECT["get_best_device()"]
        DETECT --> QUEUE["Create Rank Queue [mp.Queue]"]
        QUEUE --> POOL["ProcessPoolExecutor"]
    end

    subgraph "Worker Processes (N per GPU)"
        POOL --> INIT["process_init()"]
        INIT --> LOAD["OmniVoice.from_pretrained()"]
        LOAD --> WARM["Warmup Inference"]
        WARM --> EXEC["worker_task()"]
        EXEC --> GEN["worker_model.generate()"]
        GEN --> SAVE["sf.write()"]
    end

    SAVE -->|"Return Result"| POOL
    POOL -->|"tqdm Update"| FINISH["All Tasks Complete"]
```

Sources: [omnivoice/cli/infer_batch.py:56-62](), [omnivoice/cli/infer_batch.py:207-221](), [omnivoice/cli/infer_batch.py:254-290](), [omnivoice/cli/infer_batch.py:317-353]()

---

## Implementation Details

### Multi-GPU Distribution Strategy
The CLI uses a `multiprocessing.Queue` to distribute GPU ranks to workers. If multiple GPUs are detected, the system spawns `nj_per_gpu` workers for each device [omnivoice/cli/infer_batch.py:119-123](), [omnivoice/cli/infer_batch.py:321-332]().

1.  **Device Detection**: `get_best_device()` checks for CUDA, then MPS, then CPU [omnivoice/cli/infer_batch.py:56-62]().
2.  **Rank Assignment**: A list of tuples `(device_type, device_id)` is populated and put into a `rank_queue` [omnivoice/cli/infer_batch.py:321-330]().
3.  **Initialization**: `process_init()` pulls a rank from the queue and initializes the global `worker_model` for that specific process [omnivoice/cli/infer_batch.py:207-221]().

### Worker Execution Logic
The `worker_task` function is the core execution unit for each sample in the JSONL [omnivoice/cli/infer_batch.py:254-290]().

*   **Dynamic Configuration**: It extracts `duration`, `speed`, and `language` overrides from the JSON object [omnivoice/cli/infer_batch.py:261-267]().
*   **Model Invocation**: Calls `worker_model.generate()` with the parameters provided in the CLI and the specific JSONL line [omnivoice/cli/infer_batch.py:269-278]().
*   **Output Management**: Saves the generated tensor to `{res_dir}/{id}.wav` using `soundfile.write` at 24kHz [omnivoice/cli/infer_batch.py:66](), [omnivoice/cli/infer_batch.py:286-288]().

### Code Entity Mapping
The following diagram maps high-level CLI concepts to specific classes and functions in the codebase.

```mermaid
classDiagram
    class CLI_Entry {
        +main()
        +get_parser()
    }
    class DataHandling {
        +read_test_list(path)
        +load_audio(path)
    }
    class WorkerManagement {
        +process_init(rank_queue, model_checkpoint)
        +worker_task(sample, args)
    }
    class ModelCore {
        +OmniVoice.from_pretrained()
        +model.generate()
    }

    CLI_Entry --> DataHandling : "Uses omnivoice.utils.data_utils"
    CLI_Entry --> WorkerManagement : "Spawns via ProcessPoolExecutor"
    WorkerManagement --> ModelCore : "Uses omnivoice.models.omnivoice"
```

Sources: [omnivoice/cli/infer_batch.py:47-53](), [omnivoice/cli/infer_batch.py:207-213](), [omnivoice/cli/infer_batch.py:254-260](), [omnivoice/utils/data_utils.py:29-68]()

---

## Output Directory Layout

When the batch process finishes, the `res_dir` will contain the synthesized audio files named after their corresponding `id` field in the input JSONL.

```text
results/
├── sample_001.wav
├── sample_002.wav
├── custom_id_voice_clone.wav
└── ...
```

The system ensures that the directory exists before starting workers by calling `os.makedirs(args.res_dir, exist_ok=True)` [omnivoice/cli/infer_batch.py:315]().

Sources: [omnivoice/cli/infer_batch.py:286-288](), [omnivoice/cli/infer_batch.py:315]()

---

# Page: omnivoice-demo (Gradio Web UI)

# omnivoice-demo (Gradio Web UI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnivoice/cli/demo.py](omnivoice/cli/demo.py)

</details>



The `omnivoice-demo` CLI provides a graphical interface for interacting with the OmniVoice model. It allows users to perform zero-shot voice cloning, voice design, and automated text-to-speech without writing code. The UI is built using the [Gradio](https://gradio.app/) library and exposes the core capabilities of the `OmniVoice.generate()` pipeline.

## CLI Usage and Configuration

The demo is launched via the `omnivoice-demo` entry point. It supports several flags to configure the server and model backend.

| Option | Default | Description |
| :--- | :--- | :--- |
| `--model` | `k2-fsa/OmniVoice` | Model checkpoint path or HuggingFace repo ID [[omnivoice/cli/demo.py:120-123]](). |
| `--device` | `None` | Device to use (e.g., `cuda`, `mps`, `cpu`). Auto-detected if not specified [[omnivoice/cli/demo.py:125-126]](). |
| `--ip` | `0.0.0.0` | Server IP address [[omnivoice/cli/demo.py:127]](). |
| `--port` | `7860` | Server port [[omnivoice/cli/demo.py:129-130]](). |
| `--root-path` | `None` | Root path for reverse proxy setups [[omnivoice/cli/demo.py:132-135]](). |
| `--share` | `False` | Create a public Gradio share link [[omnivoice/cli/demo.py:137-138]](). |
| `--no-asr` | `False` | Skip loading Whisper ASR for reference audio transcription [[omnivoice/cli/demo.py:140-145]](). |
| `--asr-model` | `openai/whisper-large-v3-turbo` | Whisper model version to use for auto-transcription [[omnivoice/cli/demo.py:147-151]](). |

**Device Auto-detection Logic:**
The script uses `get_best_device()` to prioritize hardware acceleration in the following order: `cuda` -> `mps` -> `cpu` [[omnivoice/cli/demo.py:38-44]]().

**Sources:**
- [omnivoice/cli/demo.py:38-44]()
- [omnivoice/cli/demo.py:113-152]()

---

## UI Layout and Functionality

The interface is organized into two primary tabs: **Voice Cloning** and **Voice Design**.

### Voice Cloning Tab
This tab implements the `VoiceClonePrompt` workflow [[omnivoice/cli/demo.py:206-212]]().
- **Reference Audio**: An upload component for the source voice [[omnivoice/cli/demo.py:236]]().
- **Reference Text (Optional)**: If provided, this text is used as the transcript for the reference audio. If left blank, the system invokes Whisper ASR (unless `--no-asr` is set) to transcribe the audio automatically [[omnivoice/cli/demo.py:209-212]]().
- **Target Text**: The text to be synthesized in the cloned voice.

### Voice Design Tab
This tab allows users to "construct" a voice using categorical attributes.
- **Attribute Selectors**: Dropdowns for Gender, Age, Pitch, Style, English Accent, and Chinese Dialect [[omnivoice/cli/demo.py:58-101]]().
- **Instruction Assembly**: Selecting options from these categories dynamically builds a comma-separated `instruct` string (e.g., "Female, Young Adult, High Pitch") which is passed to the model [[omnivoice/cli/demo.py:214-215]]().

### Shared Components
- **Language Selector**: A dropdown containing over 600 supported languages derived from `LANG_NAMES` [[omnivoice/cli/demo.py:50]](). Selecting "Auto" allows the model to infer the language from the input text.
- **Generation Parameters**: Sliders for `num_step` (diffusion steps), `guidance_scale`, `denoise`, `speed`, and `duration` [[omnivoice/cli/demo.py:187-204]]().

**Sources:**
- [omnivoice/cli/demo.py:50]()
- [omnivoice/cli/demo.py:58-101]()
- [omnivoice/cli/demo.py:187-215]()
- [omnivoice/cli/demo.py:236]()

---

## Data Flow: UI to Model

The Gradio UI acts as a wrapper around `OmniVoice.generate()`. When the "Generate" button is clicked, the `_gen_core` function is triggered.

### Internal Logic Diagram (UI to Model Mapping)

This diagram illustrates how UI components map to the `OmniVoice` class methods and the `OmniVoiceGenerationConfig` entity.

```mermaid
graph TD
    subgraph "Gradio UI (omnivoice/cli/demo.py)"
        UI_Text["Text Input"]
        UI_Lang["Language Dropdown"]
        UI_RefAudio["Audio Upload (Cloning)"]
        UI_Instruct["Attribute Selectors (Design)"]
        UI_Params["Step/Scale/Speed/Denoise Sliders"]
    end

    subgraph "Logic Layer (_gen_core)"
        Config["OmniVoiceGenerationConfig"]
        PromptBuilder["model.create_voice_clone_prompt()"]
    end

    subgraph "Core Model (omnivoice/model.py)"
        Gen["OmniVoice.generate()"]
    end

    UI_Params -->|"Maps to fields"| Config
    UI_RefAudio -->|"Passed to"| PromptBuilder
    UI_Text -->|"text="| Gen
    UI_Lang -->|"language="| Gen
    UI_Instruct -->|"instruct="| Gen
    Config -->|"generation_config="| Gen
    PromptBuilder -->|"voice_clone_prompt="| Gen
```

**Sources:**
- [omnivoice/cli/demo.py:169-218]()
- [omnivoice/model.py:125-206]()

### Implementation Detail: `_gen_core`

The `_gen_core` function handles the conversion of UI state into model-ready tensors and configurations:
1.  **Config Initialization**: It instantiates `OmniVoiceGenerationConfig` using values from the UI sliders, specifically setting `num_step`, `guidance_scale`, and `denoise` [[omnivoice/cli/demo.py:187-193]]().
2.  **Prompt Preparation**:
    - For **Cloning**: It calls `model.create_voice_clone_prompt(ref_audio=ref_audio, ref_text=ref_text)` [[omnivoice/cli/demo.py:209-212]]().
    - For **Design**: It cleans the instruction string from the UI and adds it to the keyword arguments [[omnivoice/cli/demo.py:214-215]]().
3.  **Inference**: It executes `model.generate(**kw)` where `kw` contains the text, language, and the prepared prompts/configs [[omnivoice/cli/demo.py:218]]().
4.  **Post-processing**: The output `torch.Tensor` is converted to a 16-bit PCM NumPy array for Gradio's audio player [[omnivoice/cli/demo.py:221-224]]().

**Sources:**
- [omnivoice/cli/demo.py:187-224]()

---

## Interaction Sequence

The following diagram shows the sequence of events when a user generates audio using the Voice Cloning mode.

```mermaid
sequenceDiagram
    participant User
    participant Gradio as Gradio Interface
    participant Core as _gen_core (demo.py)
    participant Model as OmniVoice (model.py)
    participant Whisper as Whisper ASR (Optional)

    User->>Gradio: Upload ref_audio & Input text
    User->>Gradio: Click 'Generate'
    Gradio->>Core: Trigger _gen_core(mode='clone')
    
    alt ref_text is missing
        Core->>Model: create_voice_clone_prompt(ref_audio)
        Model->>Whisper: Transcribe ref_audio
        Whisper-->>Model: Transcription text
        Model-->>Core: VoiceClonePrompt Object
    else ref_text provided
        Core->>Model: create_voice_clone_prompt(ref_audio, ref_text)
        Model-->>Core: VoiceClonePrompt Object
    end

    Core->>Model: generate(text, voice_clone_prompt, generation_config)
    Model-->>Core: torch.Tensor
    Core->>Gradio: Convert to int16 NumPy array
    Gradio-->>User: Playable Audio
```

**Sources:**
- [omnivoice/cli/demo.py:169-224]()
- [omnivoice/model.py:125-206]()
- [omnivoice/model.py:1100-1130]() (Reference to ASR fallback in `create_voice_clone_prompt`)

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data_preparation.md](docs/data_preparation.md)
- [omnivoice/scripts/jsonl_to_webdataset.py](omnivoice/scripts/jsonl_to_webdataset.py)
- [omnivoice/utils/audio.py](omnivoice/utils/audio.py)

</details>



The OmniVoice data pipeline is designed to transform raw, heterogeneous audio collections into a unified, high-performance training format based on **WebDataset**. This architecture minimizes disk I/O bottlenecks by packing thousands of small audio files into sequential tar shards, paired with external JSONL metadata for flexible filtering and modification.

The pipeline transitions data from the **Natural Language Space** (raw transcripts and file paths) into the **Code Entity Space** (discrete multi-layer tokens) through a series of specialized scripts and processing stages.

### Pipeline Flow Overview

The following diagram illustrates the standard progression from raw input to training-ready manifests, highlighting the primary scripts involved in the transformation.

**Title: OmniVoice Data Transformation Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["Raw Audio (.wav/.flac)"] 
        B["JSONL Manifest"]
    end

    subgraph "Processing Stage (Scripts)"
        C["jsonl_to_webdataset.py"]
        D["extract_audio_tokens.py"]
        E["denoise_audio.py"]
    end

    subgraph "Output Space (WebDataset)"
        F["shard-000000.tar (Audio Tokens)"]
        G["shard-000000.jsonl (Metadata)"]
        H["data.lst (Global Manifest)"]
    end

    B --> C
    A --> C
    C -- "Raw Audio Shards" --> D
    B -- "Direct Input" --> D
    D --> F
    D --> G
    D --> H
    
    A -- "Optional" --> E
    E -- "Denoised Shards" --> D
```
Sources: [docs/data_preparation.md:3-42](), [omnivoice/scripts/jsonl_to_webdataset.py:18-49]()

---

### Standard Data Preparation
The standard pipeline focuses on converting raw audio and text transcripts into discrete audio tokens. OmniVoice utilizes the `higgs-audio-v2-tokenizer` to represent audio as an 8-layer matrix of discrete codes stored as `.npy` files within tar archives [docs/data_preparation.md:144-152]().

Key components include:
*   **`jsonl_to_webdataset.py`**: A utility to pack raw audio files into WebDataset shards. It handles resampling via `torchaudio.functional.resample` and uses `ProcessPoolExecutor` for parallel processing [omnivoice/scripts/jsonl_to_webdataset.py:154-194]().
*   **`extract_audio_tokens.py`**: The primary entry point that performs tokenization and sharding. It can consume either raw JSONL manifests or existing raw-audio WebDatasets [docs/data_preparation.md:24-57]().
*   **`data.lst`**: A manifest file where each line contains the absolute path to a `.tar` shard, its companion `.jsonl` metadata, the sample count, and the total duration [docs/data_preparation.md:124-133]().

For a step-by-step guide on running these scripts and the required JSONL schema, see [Standard Data Preparation](#4.1).

Sources: [docs/data_preparation.md:6-70](), [omnivoice/scripts/jsonl_to_webdataset.py:37-48](), [omnivoice/utils/audio.py:69-88]()

---

### Advanced Data Preparation
For datasets with environmental noise or varying recording quality, OmniVoice provides an advanced pipeline that integrates speech enhancement and robustness augmentation.

*   **Denoising**: Uses the `Sidon` model via `denoise_audio.py` to extract clean speech from noisy backgrounds before tokenization.
*   **Noise Augmentation**: The script `extract_audio_tokens_add_noise.py` injects environmental noise and Room Impulse Responses (RIR) into the prompt prefix. This ensures the model remains robust to noisy reference audio during zero-shot voice cloning.

For details on Sidon model integration and RIR augmentation, see [Advanced Data Preparation (Denoising & Noise Augmentation)](#4.2).

Sources: [docs/data_preparation.md:182-182]()

---

### Dataset and DataLoader Internals
The training engine consumes the processed shards through a sophisticated loading stack designed for high-throughput multi-node training. The pipeline handles complex logic such as sequence packing to minimize padding and length-based bucketing.

**Title: Data Loading Architecture (Code Entity Space)**
```mermaid
graph BT
    subgraph "PyTorch DataLoader"
        Collator["PackingDataCollator"]
    end

    subgraph "Iterable Stack"
        Packer["PackingIterableDataset"]
        Bucket["StreamLengthGroupDataset"]
        Processor["OmniVoiceSampleProcessor"]
        Mux["MuxWebDatasetReader"]
    end

    subgraph "Source Shards"
        S1["WebDatasetReader (Dataset A)"]
        S2["WebDatasetReader (Dataset B)"]
    end

    S1 --> Mux
    S2 --> Mux
    Mux --> Processor
    Processor --> Bucket
    Bucket --> Packer
    Packer --> Collator
```

The loading stack includes:
*   **`WebDatasetReader`**: Reads `.npy` tokens and `.jsonl` metadata from shards.
*   **`OmniVoiceSampleProcessor`**: Handles runtime logic including language/instruction token injection and the diffusion masking strategy.
*   **`PackingIterableDataset`**: Efficiently packs multiple short samples into a single training sequence of fixed length [docs/data_preparation.md:3-4]().
*   **Data Config**: A JSON structure that defines training/validation sets, manifest paths, and dataset weights via the `repeat` parameter [docs/data_preparation.md:158-178]().

For technical details on the `OmniVoiceSampleProcessor` and `PackingIterableDataset`, see [Dataset and DataLoader Internals](#4.3).

Sources: [docs/data_preparation.md:3-4](), [docs/data_preparation.md:158-178](), [omnivoice/utils/audio.py:150-185]()

---

# Page: Standard Data Preparation

# Standard Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data_preparation.md](docs/data_preparation.md)
- [examples/config/data_config_emilia.json](examples/config/data_config_emilia.json)
- [omnivoice/scripts/extract_audio_tokens.py](omnivoice/scripts/extract_audio_tokens.py)
- [omnivoice/scripts/jsonl_to_webdataset.py](omnivoice/scripts/jsonl_to_webdataset.py)
- [omnivoice/utils/audio.py](omnivoice/utils/audio.py)

</details>



This page details the standard pipeline for transforming raw audio datasets into the optimized WebDataset format required for OmniVoice training. The pipeline ensures efficient disk I/O by packing samples into tar shards and provides high-performance audio tokenization using discrete codebooks.

## Overview of the Pipeline

The data preparation process typically follows one of two paths:
1.  **Direct Tokenization**: Converting a raw JSONL manifest directly into audio token shards.
2.  **Two-Stage Preparation**: First packing raw audio into tar shards (FLAC), then tokenizing those shards into discrete audio tokens.

The final output is a set of `.tar` files containing `.npy` token arrays and corresponding `.jsonl` metadata files, indexed by a `data.lst` manifest [docs/data_preparation.md:96-121]().

### Data Flow Diagram

The following diagram illustrates the transformation from raw files to training-ready shards.

"Data Preparation Flow"
```mermaid
graph TD
    subgraph "Input Space"
        A["Raw Audio (.wav/.flac/.mp3)"]
        B["JSONL Manifest"]
    end

    subgraph "jsonl_to_webdataset.py"
        C["ProcessPoolExecutor"]
        D["load_waveform & resample"]
        E["WebDataset TarWriter"]
    end

    subgraph "extract_audio_tokens.py"
        F["HiggsAudioV2TokenizerModel"]
        G["Discrete Tokens (8 layers)"]
        H["Sharded WebDataset (.tar + .jsonl)"]
    end

    B --> C
    A --> D
    C --> D
    D --> E
    E -- "Raw Audio Shards (FLAC)" --> F
    B -- "Direct Path" --> F
    F --> G
    G --> H
    H --> I["data.lst Manifest"]
```
**Sources:** [docs/data_preparation.md:24-42](), [omnivoice/scripts/jsonl_to_webdataset.py:19-49](), [omnivoice/scripts/extract_audio_tokens.py:19-45](), [omnivoice/utils/audio.py:45-67]()

---

## 1. Raw Audio Sharding (`jsonl_to_webdataset.py`)

This script is used to pack raw audio files into WebDataset shards. It resamples audio to a target sample rate (default 24kHz) and saves them as FLAC files within tar archives to save space while maintaining quality [omnivoice/scripts/jsonl_to_webdataset.py:23-29]().

### Key Components
- **`load_waveform`**: Located in `omnivoice.utils.audio`, it attempts to load audio using `soundfile` and falls back to `librosa` for formats like MP3/M4A [omnivoice/utils/audio.py:45-67]().
- **`process_audio_item`**: Loads audio, calculates `audio_duration`, and resamples using `torchaudio.functional.resample` if the source rate differs from the target [omnivoice/scripts/jsonl_to_webdataset.py:154-190]().
- **`ProcessPoolExecutor`**: Distributes shard creation across multiple CPU cores [omnivoice/scripts/jsonl_to_webdataset.py:58-64]().
- **`wds.TarWriter`**: Writes the processed FLAC bytes into the tar archive using the `__key__` (from the sample ID) and `flac` extension [omnivoice/scripts/jsonl_to_webdataset.py:185-188]().

### Output Format
The script produces two parallel directories:
- `audios/`: Contains `.tar` files with audio samples [omnivoice/scripts/jsonl_to_webdataset.py:39-42]().
- `txts/`: Contains `.jsonl` files with metadata (including calculated `audio_duration`) [omnivoice/scripts/jsonl_to_webdataset.py:43-46]().

**Sources:** [omnivoice/scripts/jsonl_to_webdataset.py:154-243](), [omnivoice/utils/audio.py:45-89](), [docs/data_preparation.md:59-68]()

---

## 2. Audio Tokenization (`extract_audio_tokens.py`)

This is the primary script for generating training data. It uses the `HiggsAudioV2TokenizerModel` to convert audio into 8 layers of discrete tokens [docs/data_preparation.md:24-25]().

### Implementation Details
The script utilizes a multi-GPU processing strategy. Each worker process is initialized via `process_init`, which assigns a specific GPU and loads the tokenizer and feature extractor onto that device [omnivoice/scripts/extract_audio_tokens.py:187-217]().

"Tokenization Code Entity Map"
```mermaid
graph LR
    subgraph "omnivoice.scripts.extract_audio_tokens"
        START["main()"]
        POOL["ProcessPoolExecutor"]
        INIT["process_init()"]
        SAMP["process_single_sample()"]
        SER["serialise_numpy()"]
    end

    subgraph "Model Entities (HuggingFace)"
        TOK["HiggsAudioV2TokenizerModel"]
        EXT["AutoFeatureExtractor"]
    end

    subgraph "Data Readers (omnivoice.data.dataset)"
        JSR["JsonlDatasetReader"]
        WDR["WebDatasetReader"]
    end

    START --> POOL
    POOL --> INIT
    INIT --> TOK
    INIT --> EXT
    POOL --> SAMP
    SAMP --> JSR
    SAMP --> WDR
    SAMP --> TOK
    SAMP --> SER
```
**Sources:** [omnivoice/scripts/extract_audio_tokens.py:187-217](), [omnivoice/scripts/extract_audio_tokens.py:65-66](), [omnivoice/scripts/extract_audio_tokens.py:181-184]()

### Sharding Parameters
| Parameter | Default | Function |
| :--- | :--- | :--- |
| `--samples_per_shard` | 1000 | Max records per tar file [omnivoice/scripts/extract_audio_tokens.py:103-107](). |
| `--min_num_shards` | 32 | Ensures enough shards for distributed data loading [omnivoice/scripts/extract_audio_tokens.py:109-114](). |
| `--nj_per_gpu` | 3 | Number of worker processes to spawn per GPU [omnivoice/scripts/extract_audio_tokens.py:150-154](). |
| `--min_length` / `--max_length` | 0.0 / inf | Filters audio by duration (seconds) [omnivoice/scripts/extract_audio_tokens.py:125-135](). |

**Sources:** [omnivoice/scripts/extract_audio_tokens.py:103-172](), [docs/data_preparation.md:76-94]()

---

## 3. Manifest and Configuration

### The `data.lst` Format
The manifest file is the single point of entry for the trainer to locate data. Each line describes one shard [docs/data_preparation.md:126-133]():
` <tar_path> <jsonl_path> <num_samples> <total_duration_seconds> `

- **Tar Shard**: Contains `.npy` files created via `serialise_numpy`. Each file is a numpy array of shape `[8, T]` and dtype `int16` [omnivoice/scripts/extract_audio_tokens.py:181-184](), [docs/data_preparation.md:147-152]().
- **JSONL Shard**: Contains the original metadata for those specific samples, allowing metadata access without extracting the tar [docs/data_preparation.md:137]().

### Training Data Config Schema
The training configuration references these manifests in a JSON structure, typically found in `examples/config/` [examples/config/data_config_emilia.json:1-36]().

```json
{
    "train": [
        {
            "language_id": "en",
            "manifest_path": ["data/custom/tokens/train/data.lst"],
            "repeat": 1
        }
    ]
}
```
- **`manifest_path`**: A list of absolute paths to `data.lst` files [docs/data_preparation.md:176]().
- **`repeat`**: Integer used for dataset balancing during multi-task or multilingual training [docs/data_preparation.md:177]().
- **`language_id`**: Used for organizational purposes in the config [docs/data_preparation.md:178]().

**Sources:** [docs/data_preparation.md:124-180](), [examples/config/data_config_emilia.json:1-36]()

---

# Page: Advanced Data Preparation (Denoising & Noise Augmentation)

# Advanced Data Preparation (Denoising & Noise Augmentation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data_preparation_advanced.md](docs/data_preparation_advanced.md)
- [omnivoice/scripts/denoise_audio.py](omnivoice/scripts/denoise_audio.py)
- [omnivoice/scripts/extract_audio_tokens_add_noise.py](omnivoice/scripts/extract_audio_tokens_add_noise.py)

</details>



The advanced data preparation pipeline extends the standard workflow by adding speech enhancement and robust noise augmentation. These stages are designed to improve the quality of training data and make the model resilient to noisy reference prompts during inference [docs/data_preparation_advanced.md:1-4]().

## Pipeline Overview

The advanced pipeline typically consists of two primary stages that chain together:

1.  **Denoising**: Raw audio is processed through the Sidon speech enhancement model to remove background noise [docs/data_preparation_advanced.md:13-14]().
2.  **Tokenization with Noise Augmentation**: Cleaned audio is tokenized, but a specific proportion of the **prompt prefix** (reference audio) is augmented with environmental noise and room impulse responses (RIR) [docs/data_preparation_advanced.md:16-17](), [docs/data_preparation_advanced.md:47-49]().

### Data Flow and Code Entities

The following diagram illustrates how the scripts and models interact to transform raw audio into augmented tokens.

**Advanced Preparation Data Flow**
```mermaid
graph TD
    subgraph "Denoising Stage (denoise_audio.py)"
        A["Raw JSONL / data.lst"] --> B["JsonlDatasetReader / WebDatasetReader"]
        B --> C["StreamLengthGroupDataset (Dynamic Batching)"]
        C --> D["Sidon Model (Feature Extractor + Decoder)"]
        D --> E["WebDataset Shards (.flac + .json)"]
    end

    subgraph "Tokenization Stage (extract_audio_tokens_add_noise.py)"
        E --> F["WebDatasetReader"]
        G["Noise Manifest (data.lst)"] --> H["SimpleWorkerSampler (Noise)"]
        I["RIR Manifest (data.lst)"] --> J["SimpleWorkerSampler (RIR)"]
        F & H & J --> K["ProcessPoolExecutor Workers"]
        K --> L["HiggsAudioV2TokenizerModel"]
        L --> M["Augmented Token Shards (.npy + .json)"]
    end
```
Sources: [omnivoice/scripts/denoise_audio.py:18-48](), [omnivoice/scripts/extract_audio_tokens_add_noise.py:18-51](), [docs/data_preparation_advanced.md:11-18]()

---

## Denoising with Sidon

The `denoise_audio.py` script utilizes the **Sidon** speech enhancement model to clean raw datasets. It supports high-throughput batch denoising by grouping audio by length to minimize padding overhead [omnivoice/scripts/denoise_audio.py:74]().

### Implementation Details
- **Model Architecture**: Sidon consists of a feature extractor and a decoder [omnivoice/scripts/denoise_audio.py:117-126]().
- **Sample Rates**: Input is resampled to 16 kHz for the model and output at a target rate (default 24 kHz) [omnivoice/scripts/denoise_audio.py:78-79](), [omnivoice/scripts/denoise_audio.py:128-132]().
- **Batching Strategy**: Uses `StreamLengthGroupDataset` for dynamic batching based on `batch_duration` [omnivoice/scripts/denoise_audio.py:150-154]().

### Usage Example
```bash
python -m omnivoice.scripts.denoise_audio \
    --input_jsonl data.jsonl \
    --tar_output_pattern data/denoised/audios/shard-%06d.tar \
    --feature_extractor_path sidon_feature_extractor_cuda.pt \
    --decoder_path sidon_decoder_cuda.pt \
    --batch_duration 200.0
```
Sources: [omnivoice/scripts/denoise_audio.py:30-35](), [docs/data_preparation_advanced.md:25-35]()

---

## Tokenization with Noise Augmentation

The `extract_audio_tokens_add_noise.py` script extends the standard tokenization by injecting noise and reverberation into the reference portion of the audio [omnivoice/scripts/extract_audio_tokens_add_noise.py:21-23](). This ensures the model can handle non-studio quality reference clips during zero-shot voice cloning.

### Augmentation Logic
The script samples noise and RIRs using `SimpleWorkerSampler`, which provides an infinite stream of augmentation data within each worker process [omnivoice/scripts/extract_audio_tokens_add_noise.py:219-222]().

| Feature | Description | Code Entity |
| :--- | :--- | :--- |
| **Noise Sampling** | Environmental noise mixed at varying SNR | `SimpleWorkerSampler` |
| **RIR Convolution** | Room impulse responses applied via FFT convolution | `SimpleWorkerSampler` |
| **Prompt Focus** | Augmentation is applied primarily to the reference prefix | `extract_audio_tokens_add_noise.py` |
| **Tokenizer** | Discrete token extraction via Higgs | `HiggsAudioV2TokenizerModel` |

### Implementation Mapping
The following diagram maps the augmentation logic to specific code entities.

**Augmentation Logic Mapping**
```mermaid
graph LR
    subgraph "Worker Initialization"
        W["ProcessPoolExecutor"] --> I["init_worker()"]
        I --> T["worker_tokenizer (Higgs)"]
        I --> NS["worker_noise_sampler"]
        I --> RS["worker_rir_sampler"]
    end

    subgraph "Processing Loop"
        D["Audio Data"] --> P["process_sample()"]
        NS --> P
        RS --> P
        P --> T
        T --> O["Discrete Tokens (.npy)"]
    end
```
Sources: [omnivoice/scripts/extract_audio_tokens_add_noise.py:84-89](), [omnivoice/scripts/extract_audio_tokens_add_noise.py:219-225](), [omnivoice/scripts/extract_audio_tokens_add_noise.py:73]()

### Usage Example
```bash
python -m omnivoice.scripts.extract_audio_tokens_add_noise \
    --input_manifest data/denoised/data.lst \
    --noise_manifest data/noise_shards/data.lst \
    --rir_manifest data/rir_shards/data.lst \
    --tokenizer_path eustlb/higgs-audio-v2-tokenizer \
    --tar_output_pattern data/tokens/shard-%06d.tar
```
Sources: [omnivoice/scripts/extract_audio_tokens_add_noise.py:28-32](), [docs/data_preparation_advanced.md:55-65]()

## Key Classes and Functions

| Entity | Location | Purpose |
| :--- | :--- | :--- |
| `JsonlDatasetReader` | [omnivoice/data/dataset.py:75]() | Reads raw JSONL manifests for denoising or tokenization. |
| `WebDatasetReader` | [omnivoice/data/dataset.py:75]() | Reads existing WebDataset shards (e.g., from a previous denoising step). |
| `StreamLengthGroupDataset` | [omnivoice/data/batching.py:74]() | Handles dynamic batching by duration for the Sidon model. |
| `SimpleWorkerSampler` | [omnivoice/scripts/extract_audio_tokens_add_noise.py:219]() | Manages infinite loading of noise/RIR files in worker processes. |
| `_load_aug_audio` | [omnivoice/scripts/extract_audio_tokens_add_noise.py:208]() | Utility to load and resample augmentation audio files. |

Sources: [omnivoice/scripts/denoise_audio.py:71-75](), [omnivoice/scripts/extract_audio_tokens_add_noise.py:71-75](), [omnivoice/scripts/extract_audio_tokens_add_noise.py:208-222]()

---

# Page: Dataset and DataLoader Internals

# Dataset and DataLoader Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnivoice/data/__init__.py](omnivoice/data/__init__.py)
- [omnivoice/data/batching.py](omnivoice/data/batching.py)
- [omnivoice/data/collator.py](omnivoice/data/collator.py)
- [omnivoice/data/dataset.py](omnivoice/data/dataset.py)
- [omnivoice/data/processor.py](omnivoice/data/processor.py)

</details>



This page details the training data layer of OmniVoice, covering the transition from raw WebDataset shards to packed, masked, and tokenized tensors ready for the diffusion language model. The pipeline handles multi-codebook audio tokens, text prompt injection, and efficient sequence packing to maximize GPU utilization.

## Data Loading and Manifest Management

OmniVoice uses a hierarchical manifest system to manage large-scale multilingual datasets. The primary entry point is a JSON configuration file that organizes data into `train` and `dev` splits [omnivoice/data/dataset.py:66-107]().

### Manifest Structure
A `data.lst` file contains space-separated entries for each shard:
1.  **Tar Path**: Path to the WebDataset `.tar` file containing audio or token data.
2.  **Label Path**: Path to the `.jsonl` file containing metadata (text, language, etc.).
3.  **Num Items**: Number of samples in the shard.
4.  **Num Seconds**: Total duration of audio in the shard.

The `prepare_data_manifests_from_json` function parses these manifests, supporting dataset repetition via the `repeat` field [omnivoice/data/dataset.py:143-149]().

### Reader Classes
The codebase provides several reader implementations for different stages of the pipeline:

| Class | Purpose | File Reference |
| :--- | :--- | :--- |
| `WebDatasetReader` | Reads audio/text pairs from WebDataset tar shards as an iterable. | [omnivoice/data/dataset.py:29-32]() |
| `MuxWebDatasetReader` | Multiplexes multiple readers to balance multilingual data. | [omnivoice/data/dataset.py:31-32]() |
| `JsonlDatasetReader` | Reads from raw JSONL files (used primarily in preprocessing scripts). | [omnivoice/data/dataset.py:33-34]() |

**Sources:** [omnivoice/data/dataset.py:29-190]()

## Sample Processing and Token Injection

The `OmniVoiceSampleProcessor` is the core logic engine that transforms a raw sample (audio tokens + text) into a model-ready dictionary. It handles prompt creation, masking for the diffusion objective, and conditional dropout.

### Processing Logic
1.  **Conditioning Dropout**: Randomly drops text or prompts based on `drop_cond_ratio` to support unconditional generation [omnivoice/data/processor.py:75-82]().
2.  **Style Injection**: Injects special tokens for language and instructions (e.g., `<|lang_start|>en<|lang_end|>`) [omnivoice/data/processor.py:94-107]().
3.  **Text Prompting**: Prepends the transcript (or Pinyin if `use_pinyin_ratio` is met) surrounded by `<|text_start|>` and `<|text_end|>` [omnivoice/data/processor.py:117-127]().
4.  **Audio Masking**: 
    *   Determines a `prompt_length`. If `clean_start_token_idx` is present in the label (used for prompt denoising training), it uses that index; otherwise, it calculates it based on `prompt_ratio_range` [omnivoice/data/processor.py:133-136]().
    *   Applies a random mask to the remaining "maskable region" using the `audio_mask_id` [omnivoice/data/processor.py:141-144]().
    *   Sets labels to `-100` for unmasked tokens or prompt regions to exclude them from the loss calculation [omnivoice/data/processor.py:145-150]().

### Data Flow: Natural Language to Code Entity

The following diagram illustrates how raw inputs are transformed into the `return_dict` by the `OmniVoiceSampleProcessor`.

**Title: Sample Processor Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language & Metadata"
        A["Text Transcript"]
        B["Language ID"]
        C["Instruct String"]
    end

    subgraph "OmniVoiceSampleProcessor Entity Space"
        D["text_tokenizer"]
        E["style_inputs"]
        F["text_inputs"]
        G["audio_tokens"]
        H["audio_mask_id"]
    end

    A --> D
    B --> E
    C --> E
    D --> F
    
    subgraph "Output Construction [omnivoice/data/processor.py]"
        I["torch.cat([style_inputs, text_inputs, audio_inputs])"]
        J["audio_mask [Boolean Tensor]"]
        K["labels [Loss Masking]"]
    end

    E --> I
    F --> I
    G --> I
    H --> I
    I --> L["return_dict"]
    J --> L
    K --> L
```
**Sources:** [omnivoice/data/processor.py:35-172]()

## Batching and Sequence Packing

OmniVoice uses sequence packing instead of standard padding to maximize GPU efficiency. This is handled by `PackingIterableDataset` and `PackingDataCollator`.

### Packing Mechanism
*   **`PackingIterableDataset`**: Iterates through the processed samples and accumulates them until the total number of tokens reaches `batch_tokens` [omnivoice/data/batching.py:150-162]().
*   **`PackingDataCollator`**: Concatenates multiple samples into a single continuous sequence. It generates `document_ids` to allow the model's attention mechanism (via Flash Attention) to distinguish between different samples within the same packed sequence [omnivoice/data/collator.py:79-90](). It also pads the final sequence to exactly `batch_tokens` using the tokenizer's `pad_token_id` [omnivoice/data/collator.py:56-60]().

### Length Bucketing
For preprocessing tasks (like token extraction), the `StreamLengthGroupDataset` is used. It maintains multiple "buckets" based on audio duration to ensure that each batch contains samples of similar lengths, minimizing padding within the batch [omnivoice/data/batching.py:39-63]().

**Title: Packing and Batching Entity Relationship**
```mermaid
graph LR
    subgraph "Dataset Layer"
        DR["IterableDataReader"]
        PI["PackingIterableDataset"]
    end

    subgraph "Processing Layer"
        OP["OmniVoiceSampleProcessor"]
    end

    subgraph "Collation Layer"
        PC["PackingDataCollator"]
    end

    DR -- "raw_sample" --> PI
    PI -- "calls" --> OP
    OP -- "processed_sample" --> PI
    PI -- "List[Dict]" --> PC
    PC -- "Dict[Tensors]" --> DL["DataLoader Output"]

    style PI stroke-width:2px
    style PC stroke-width:2px
```

### Key Batching Classes

| Class | Logic | Source |
| :--- | :--- | :--- |
| `StreamLengthGroupDataset` | Groups by `boundaries` calculated via `np.linspace` [omnivoice/data/batching.py:63](). | [omnivoice/data/batching.py:39]() |
| `PackingIterableDataset` | Aggregates until `current_token_count > batch_tokens`. | [omnivoice/data/batching.py:108]() |
| `PackingDataCollator` | Pads the final concatenated sequence to exactly `batch_tokens`. | [omnivoice/data/collator.py:30]() |

**Sources:** [omnivoice/data/batching.py:1-167](), [omnivoice/data/collator.py:1-93]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/training.md](docs/training.md)
- [omnivoice/training/builder.py](omnivoice/training/builder.py)

</details>



The OmniVoice training system is designed for high-performance, large-scale training of diffusion language models. It leverages `HuggingFace Accelerate` and `DeepSpeed` to handle multi-GPU distribution, mixed-precision training, and efficient gradient accumulation. The system supports training from scratch on massive datasets like Emilia, as well as fine-tuning from pretrained checkpoints.

### Training Overview

Training is driven by the `omnivoice.cli.train` entrypoint [docs/training.md:31-31](), which initializes the `OmniTrainer` to manage the optimization loop. The process is governed by two primary configuration files: a **Training Config** (hyperparameters, paths, logging) and a **Data Config** (dataset manifests and sampling ratios) [docs/training.md:5-5]().

The training setup is orchestrated by `omnivoice.training.builder.build_model_and_tokenizer`, which handles the expansion of the LLM vocabulary to include special tokens like `<|lang_start|>` and `<|instruct_start|>` [omnivoice/training/builder.py:49-79]().

#### Core Components
*   **Launcher**: Uses `accelerate launch` to manage distributed processes across multiple GPUs [docs/training.md:28-35]().
*   **Optimizer**: Supports standard LLM optimization techniques, typically using AdamW with a peak learning rate around `1e-4` for scratch training [docs/training.md:20-20]().
*   **Data Loading**: Utilizes a sophisticated pipeline involving `WebDataset` and `PackingIterableDataset` for streaming and packing large-scale tokenized audio data into fixed-size token batches [omnivoice/training/builder.py:125-150]().

### Training Execution and Component Mapping

The following diagrams illustrate how the training command maps to the underlying code entities and how the system builds the model from a base LLM.

**Training Execution Flow**
```mermaid
graph TD
    subgraph "CLI Layer"
        START["accelerate launch"] --> TRAIN_CLI["omnivoice.cli.train"]
    end

    subgraph "Configuration Space"
        TRAIN_CLI --> T_CONFIG["TrainingConfig"]
        TRAIN_CLI --> D_CONFIG["DataConfig"]
    end

    subgraph "Builder Logic"
        TRAIN_CLI --> BUILDER["omnivoice.training.builder"]
        BUILDER --> B_MOD["build_model_and_tokenizer()"]
        BUILDER --> B_DATA["build_dataloaders()"]
    end

    subgraph "Logic Layer"
        TRAIN_CLI --> OT["OmniTrainer Class"]
        OT --> ACCEL["Accelerator (HF)"]
        OT --> OPT["Optimizer & Scheduler"]
        OT --> LOOP["Training Loop"]
    end

    subgraph "Persistence"
        LOOP --> CKPT["save_checkpoint()"]
        LOOP --> LOG["TrainLogger / TensorBoard"]
    end
```
Sources: [docs/training.md:14-35](), [omnivoice/training/builder.py:18-27]()

**Model Construction Mapping**
```mermaid
graph LR
    subgraph "Base Components"
        LLM["AutoModel (Qwen)"]
        TOKEN["AutoTokenizer"]
    end

    subgraph "OmniVoice Assembly"
        B_MOD["build_model_and_tokenizer"]
        B_MOD --> ADD_T["tokenizer.add_special_tokens"]
        B_MOD --> RESIZE["model.llm.resize_token_embeddings"]
        B_MOD --> OV["OmniVoice(config, llm)"]
    end

    LLM --> B_MOD
    TOKEN --> B_MOD
```
Sources: [omnivoice/training/builder.py:49-122]()

---

### Launching and Resuming

#### Starting Training
To start a new training run, specify the number of GPUs and the configuration files. The `batch_tokens` parameter in the config defines the number of tokens processed per GPU per step [docs/training.md:21-21]().

```bash
accelerate launch \
    --gpu_ids "0,1,2,3,4,5,6,7" \
    --num_processes 8 \
    -m omnivoice.cli.train \
    --train_config examples/config/train_config_emilia.json \
    --data_config examples/config/data_config_emilia.json \
    --output_dir exp/omnivoice_emilia
```
Sources: [docs/training.md:27-35]()

#### Resuming vs. Fine-tuning
The system distinguishes between resuming an interrupted run and starting a new fine-tuning task from a pretrained model.

| Mode | Config Key | Behavior |
|---|---|---|
| **Resume** | `resume_from_checkpoint` | Restores model weights, optimizer state, and scheduler step [docs/training.md:39-45](). |
| **Fine-tune** | `init_from_checkpoint` | Loads model weights via `OmniVoice.from_pretrained`; resets optimizer and scheduler for a new task [omnivoice/training/builder.py:80-87](), [docs/training.md:49-55](). |

Sources: [docs/training.md:37-55](), [omnivoice/training/builder.py:80-87]()

---

### Monitoring and Logging

The training system uses a `TrainLogger` to track metrics. By default, logs are written to TensorBoard within the specified `output_dir` [docs/training.md:59-62]().

**Monitored Metrics:**
*   **Loss**: Total diffusion loss and per-task losses.
*   **Learning Rate**: Current LR after scheduler updates.
*   **Throughput**: Tokens per second across the cluster.

**Monitoring System Architecture**
```mermaid
graph LR
    subgraph "Execution"
        STEP["Training Step"]
    end

    subgraph "Logging System"
        STEP --> TL["TrainLogger"]
        TL --> TB["TensorBoard Event Files"]
        TL --> STDOUT["Console Output"]
    end

    subgraph "Visualization"
        TB --> VIEW["tensorboard --logdir"]
    end
```
Sources: [docs/training.md:57-62]()

---

### Detailed Documentation

For specific details on configuring, implementing, or running training, refer to the following child pages:

*   **[Training Configuration](#5.1)**: Complete reference for `TrainingConfig` fields, hyperparameters, and the JSON schema for data manifests.
*   **[Training Loop and Checkpointing](#5.2)**: Deep dive into the `OmniTrainer` internals, including DeepSpeed integration, gradient accumulation, and the checkpoint saving mechanism.
*   **[Training Examples and Scripts](#5.3)**: Practical guide for using `run_emilia.sh` and `run_finetune.sh` to automate the multi-stage pipeline (data check → tokenization → training).

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/config/ds_config_zero2.json](examples/config/ds_config_zero2.json)
- [examples/config/train_config_emilia.json](examples/config/train_config_emilia.json)
- [examples/config/train_config_finetune.json](examples/config/train_config_finetune.json)
- [examples/config/train_config_multilingual.json](examples/config/train_config_multilingual.json)
- [omnivoice/training/config.py](omnivoice/training/config.py)

</details>



This page provides a technical reference for the configuration systems used in OmniVoice training. It covers the `TrainingConfig` dataclass, the JSON schema for data manifests, and the DeepSpeed integration.

## Purpose and Scope

The training system in OmniVoice is driven by centralized configuration files that define the model architecture, data sampling strategies, and optimization hyperparameters. The configuration is split into three main components:
1.  **Training Config**: Global hyperparameters and system settings.
2.  **Data Config**: Manifest paths and language-specific sampling weights.
3.  **DeepSpeed Config**: Low-level optimization and memory management settings.

## TrainingConfig Reference

The `TrainingConfig` class is the primary container for all training-related parameters. It is defined as a dataclass and is typically instantiated from a JSON file via the `from_json()` method [omnivoice/training/config.py:31-93]().

### Model Architecture & Paths
| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `llm_name_or_path` | `str` | `"Qwen/Qwen3-0.6B"` | Backbone LLM identifier or local path [omnivoice/training/config.py:37](). |
| `audio_vocab_size` | `int` | `1025` | Total audio tokens including the mask token (valid vocab + 1) [omnivoice/training/config.py:38](). |
| `audio_mask_id` | `int` | `1024` | The specific ID used for masking in the diffusion process [omnivoice/training/config.py:39](). |
| `num_audio_codebook` | `int` | `8` | Number of hierarchical codebooks in the audio representation [omnivoice/training/config.py:40](). |
| `init_from_checkpoint` | `str` | `None` | Path/ID to initialize weights for fine-tuning [omnivoice/training/config.py:56](). |
| `resume_from_checkpoint`| `str` | `None` | Path to resume a paused training run (includes optimizer state) [omnivoice/training/config.py:55](). |

### Training Hyperparameters
| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `learning_rate` | `float` | `1e-4` | Peak learning rate [omnivoice/training/config.py:59](). |
| `weight_decay` | `float` | `0.01` | L2 regularization factor [omnivoice/training/config.py:60](). |
| `steps` | `int` | `300000` | Total number of training steps [omnivoice/training/config.py:62](). |
| `lr_scheduler_type` | `str` | `"cosine"` | Type of learning rate scheduler [omnivoice/training/config.py:64](). |
| `warmup_type` | `str` | `"ratio"` | Whether warmup is defined by `"ratio"` or `"steps"` [omnivoice/training/config.py:65](). |
| `warmup_ratio` | `float` | `0.03` | Proportion of total steps for LR warmup [omnivoice/training/config.py:66](). |
| `warmup_steps` | `int` | `2000` | Fixed number of warmup steps (if `warmup_type` is `"steps"`) [omnivoice/training/config.py:67-68](). |
| `batch_tokens` | `int` | `8192` | Target number of tokens per batch (dynamic batching) [omnivoice/training/config.py:70](). |
| `mixed_precision` | `str` | `"bf16"` | Precision mode (`fp16`, `bf16`, or `no`) [omnivoice/training/config.py:75](). |

### Task-Specific Ratios
These parameters control the distribution of training tasks (Voice Cloning, Voice Design, etc.) and data augmentation during a single run:
*   **`audio_codebook_weights`**: A list of weights applied to the CrossEntropy loss for each codebook layer, typically decreasing for deeper layers [omnivoice/training/config.py:43-45]().
*   **`drop_cond_ratio` (0.1)**: Probability of dropping conditioning for Classifier-Free Guidance training [omnivoice/training/config.py:46]().
*   **`prompt_ratio_range` (0.0, 0.3)**: Range for the length of the prompt prefix relative to the total sequence [omnivoice/training/config.py:47]().
*   **`mask_ratio_range` (0.0, 1.0)**: Range for the proportion of tokens to be masked during training [omnivoice/training/config.py:48]().
*   **`language_ratio` (0.8)**: Probability of including the language ID token [omnivoice/training/config.py:49]().
*   **`use_pinyin_ratio` (0.3)**: Probability of using Pinyin representations for Chinese text [omnivoice/training/config.py:50]().
*   **`instruct_ratio` (1.0)**: Probability of including instruction tokens for Voice Design [omnivoice/training/config.py:51]().
*   **`only_instruct_ratio` (0.5)**: Ratio of instruction-only samples vs. mixed samples [omnivoice/training/config.py:52]().

**Sources:**
* [omnivoice/training/config.py:31-84]()

## Data Configuration Format

The `data_config` JSON file specifies the location of training and development datasets. It allows for multi-dataset mixing and language-specific repetition.

### Schema Structure
The JSON must contain two top-level keys: `"train"` and `"dev"`. Each is a list of dataset objects.

```json
{
    "train": [
        {
            "language_id": "en",
            "manifest_path": ["path/to/en_train/data.lst"],
            "repeat": 1
        },
        {
            "language_id": "zh",
            "manifest_path": ["path/to/zh_train/data.lst"],
            "repeat": 1
        }
    ],
    "dev": [...]
}
```

### Key Fields
*   **`language_id`**: The ISO code or identifier for the language subset.
*   **`manifest_path`**: A list of paths to `data.lst` files. These files contain pointers to the WebDataset `.tar` shards.
*   **`repeat`**: Integer multiplier for oversampling specific datasets.

**Sources:**
* [omnivoice/training/config.py:34]()

## DeepSpeed Configuration

OmniVoice supports DeepSpeed for memory-efficient training, particularly useful for larger LLM backbones.

### ZeRO Optimization
The default example uses ZeRO Stage 2, which partitions gradients and optimizer states across GPUs to reduce memory footprint [examples/config/ds_config_zero2.json:3-11]().

### Auto-Configuration
Many fields in the DeepSpeed config are set to `"auto"`. These values are dynamically populated by the `OmniTrainer` based on the `TrainingConfig` [examples/config/ds_config_zero2.json:12-18]().
*   `train_batch_size`: Derived from `batch_tokens` and `gradient_accumulation_steps`.
*   `bf16.enabled`: Derived from `mixed_precision`.
*   `gradient_clipping`: Derived from `max_grad_norm`.

**Sources:**
* [examples/config/ds_config_zero2.json:1-20]()
* [omnivoice/training/config.py:77-78]()

## System Architecture Diagrams

### Configuration Data Flow
This diagram illustrates how configuration files are ingested by the training entrypoint and distributed to internal components.

**Configuration Ingestion Flow**
```mermaid
graph TD
    subgraph "Filesystem"
        TC_JSON["train_config.json"]
        DC_JSON["data_config.json"]
        DS_JSON["ds_config.json"]
    end

    subgraph "omnivoice.cli.train"
        CFG_LOAD["TrainingConfig.from_json()"]
        DATA_LOAD["Data Config Parser"]
    end

    subgraph "omnivoice.training.trainer"
        TRAINER["OmniTrainer"]
        ACCEL["accelerate.Accelerator"]
    end

    TC_JSON --> CFG_LOAD
    DC_JSON --> DATA_LOAD
    DS_JSON --> ACCEL
    
    CFG_LOAD --> TRAINER
    DATA_LOAD --> TRAINER
    TRAINER --> ACCEL
```
**Sources:**
* [omnivoice/training/config.py:21-22]()
* [omnivoice/training/config.py:87-93]()

### Hyperparameter Mapping to Code Entities
This diagram maps `TrainingConfig` fields to the specific classes and logic they control within the codebase.

**Parameter to Entity Mapping**
```mermaid
graph LR
    subgraph "TrainingConfig Fields"
        BT["batch_tokens"]
        ACW["audio_codebook_weights"]
        LR["learning_rate"]
        DCR["drop_cond_ratio"]
        UPR["use_pinyin_ratio"]
    end

    subgraph "Code Entity Space"
        PDS["PackingIterableDataset"]
        COLL["PackingDataCollator"]
        MODEL["OmniVoiceModel"]
        OPT["torch.optim.AdamW"]
        PROC["OmniVoiceSampleProcessor"]
    end

    BT -- "Controls sequence packing" --> PDS
    BT -- "Sets batch dimension" --> COLL
    ACW -- "Weighted CrossEntropy loss" --> MODEL
    LR -- "Optimizer init" --> OPT
    DCR -- "Condition masking logic" --> PROC
    UPR -- "Text normalization/Pinyin injection" --> PROC
```
**Sources:**
* [omnivoice/training/config.py:43-71]()
* [examples/config/train_config_emilia.json:7-28]()

## Example Configurations

The repository provides several templates in `examples/config/` for different scenarios:

1.  **Emilia (Pre-training)**: Standard configuration for large-scale training on the Emilia dataset. It uses a learning rate of `1e-4` and focuses on the base audio modeling without heavy instruction tuning [examples/config/train_config_emilia.json:1-39]().
2.  **Fine-tuning**: Reduced learning rate (`5e-5`) and fewer total steps (`5000`), initialized from the `k2-fsa/OmniVoice` checkpoint [examples/config/train_config_finetune.json:1-39]().
3.  **Multilingual**: Higher `language_ratio` (0.8) and `instruct_ratio` (1.0) to emphasize cross-lingual capabilities and instruction-following (Voice Design) [examples/config/train_config_multilingual.json:1-39]().

### Comparison of Ratios
| Config | `language_ratio` | `instruct_ratio` | `use_pinyin_ratio` | `only_instruct_ratio` |
| :--- | :--- | :--- | :--- | :--- |
| `train_config_emilia.json` | 0.0 | 0.0 | 0.0 | 0.0 |
| `train_config_finetune.json` | 0.8 | 0.0 | 0.0 | 0.0 |
| `train_config_multilingual.json` | 0.8 | 1.0 | 0.3 | 0.5 |

**Sources:**
* [examples/config/train_config_emilia.json:8-15]()
* [examples/config/train_config_finetune.json:8-15]()
* [examples/config/train_config_multilingual.json:8-15]()

---

# Page: Training Loop and Checkpointing

# Training Loop and Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnivoice/cli/train.py](omnivoice/cli/train.py)
- [omnivoice/training/__init__.py](omnivoice/training/__init__.py)
- [omnivoice/training/checkpoint.py](omnivoice/training/checkpoint.py)
- [omnivoice/training/trainer.py](omnivoice/training/trainer.py)

</details>



This page details the internals of the `OmniTrainer` class, the primary engine responsible for the OmniVoice training lifecycle. It covers the initialization of distributed environments via HuggingFace Accelerate and DeepSpeed, the configuration of optimizers and schedulers, the mechanics of the gradient accumulation loop, and the robust checkpointing system used for resuming long-running experiments.

## System Architecture and Data Flow

The training process is orchestrated by `OmniTrainer`, which bridges the gap between the raw `OmniVoice` model and the distributed hardware. It manages the transition from data loading to loss computation and backpropagation.

### Training Logic Flow
The following diagram illustrates how the CLI entrypoint initializes the system and enters the main training loop.

**Diagram: Training Initialization and Loop Flow**
```mermaid
graph TD
    subgraph "CLI Entrypoint: omnivoice.cli.train"
        START["main()"] --> CFG["TrainingConfig.from_json()"]
        CFG --> BUILD_MOD["build_model_and_tokenizer()"]
        CFG --> BUILD_DATA["build_dataloaders()"]
        BUILD_MOD & BUILD_DATA --> INIT_TRAINER["OmniTrainer.__init__()"]
    end

    subgraph "OmniTrainer Internals"
        INIT_TRAINER --> ACCEL["_init_accelerator()"]
        ACCEL --> OPT["create_optimizer_and_scheduler()"]
        OPT --> PREP["accelerator.prepare(model, optimizer, lr_scheduler)"]
        PREP --> LOOP["train() Loop"]
    end

    subgraph "Main Loop Step"
        LOOP --> FORWARD["model(**batch)"]
        FORWARD --> LOSS["Compute Loss"]
        LOSS --> BACK["accelerator.backward(loss)"]
        BACK --> STEP["optimizer.step() & lr_scheduler.step()"]
        STEP --> LOG["TrainLogger.log_metrics()"]
        LOG --> SAVE["save_checkpoint() (Periodic)"]
        SAVE --> LOOP
    end
```
**Sources:** [omnivoice/cli/train.py:40-70](), [omnivoice/training/trainer.py:57-94](), [omnivoice/training/trainer.py:202-270]()

---

## Accelerator and DeepSpeed Initialization

The `OmniTrainer` uses `accelerate.Accelerator` to handle device placement, mixed precision (including TF32 support), and distributed strategies.

*   **TF32 Support**: If `allow_tf32` is enabled in the config, the trainer sets `torch.set_float32_matmul_precision("high")` [omnivoice/training/trainer.py:102-103]().
*   **DeepSpeed Integration**: When `use_deepspeed` is active, the trainer initializes a `DeepSpeedPlugin` with the provided configuration path, handling gradient accumulation and clipping [omnivoice/training/trainer.py:110-121]().
*   **DeepSpeed Batch Size Hack**: To accommodate the complex packing logic of the `PackingIterableDataset`, the trainer manually overrides `train_micro_batch_size_per_gpu` to 1 within the DeepSpeed configuration, as batching is handled upstream by the data loader [omnivoice/training/trainer.py:84-87]().
*   **Logging**: The main process initializes `logging` to write to both `stdout` and a `train.log` file in the output directory [omnivoice/training/trainer.py:134-151]().

**Sources:** [omnivoice/training/trainer.py:99-159]()

---

## Optimizer and Scheduler Setup

The trainer defaults to the `AdamW` optimizer and provides two primary learning rate scheduling strategies via the `create_optimizer_and_scheduler` method.

| Component | Implementation | Configuration Source |
| :--- | :--- | :--- |
| **Optimizer** | `torch.optim.AdamW` | `learning_rate`, `weight_decay` |
| **Warmup** | Linear | `warmup_steps` or `warmup_ratio` |
| **Scheduler (Cosine)** | `get_cosine_schedule_with_warmup` | `lr_scheduler_type="cosine"` |
| **Scheduler (Constant)** | `get_constant_schedule_with_warmup` | `lr_scheduler_type="constant"` |

The number of warmup steps can be defined either as a fixed integer or as a ratio of the total training steps [omnivoice/training/trainer.py:169-172]().

**Sources:** [omnivoice/training/trainer.py:161-185]()

---

## Training Loop and Gradient Accumulation

The `train()` method executes the main loop. It supports resuming from a specific checkpoint using `load_checkpoint`, which restores the model, optimizer, and scheduler states [omnivoice/training/trainer.py:195-201]().

### Step Logic
1.  **Forward Pass**: Inputs are fetched from the `train_dataloader`.
2.  **Gradient Accumulation**: The trainer uses `accelerator.accumulate(self.model)` context manager to handle multi-step gradients before performing an optimizer step [omnivoice/training/trainer.py:218-220]().
3.  **Loss Scaling**: Handled automatically by the `Accelerator` during the backward pass [omnivoice/training/trainer.py:224]().
4.  **Logging**: Every `logging_steps`, metrics (loss, learning rate) are sent to TensorBoard via the `TrainLogger` [omnivoice/training/trainer.py:236-247]().

**Sources:** [omnivoice/training/trainer.py:202-270]()

---

## Checkpointing and Logging

The `TrainLogger` and checkpointing utilities ensure that training progress is visible and recoverable.

### TrainLogger Class
The `TrainLogger` manages a `tqdm` progress bar and handles communication with Accelerate's trackers (e.g., TensorBoard).
*   **Progress Bar**: Displays real-time loss and LR [omnivoice/training/checkpoint.py:72-83]().
*   **Metric Formatting**: Automatically formats floating-point metrics for clean console output, using scientific notation for very small values [omnivoice/training/checkpoint.py:95-104]().

### Checkpoint Management
The `save_checkpoint` function (aliased as `engine_save_checkpoint` in the trainer) performs a multi-stage save:
1.  **Accelerator State**: Saves optimizer, scheduler, and RNG states using `accelerator.save_state()` [omnivoice/training/checkpoint.py:133]().
2.  **Model State**: Saves the model in standard HuggingFace format (`config.json` + weights) using `save_pretrained` [omnivoice/training/checkpoint.py:136-141]().
3.  **Tokenizer**: Saved alongside the model to ensure the checkpoint is self-contained [omnivoice/training/checkpoint.py:144-145]().
4.  **Rotation**: Keeps only the last `N` checkpoints (default 3) to manage disk space [omnivoice/training/checkpoint.py:150-164]().

**Diagram: Checkpoint Structure**
```mermaid
graph LR
    subgraph "Checkpoint Directory (checkpoint-STEP/)"
        A["pytorch_model.bin / .safetensors"]
        B["config.json"]
        C["tokenizer_config.json / vocab.json"]
        D["optimizer.bin"]
        E["scheduler.bin"]
        F["random_states.pkl"]
    end
    
    SAVE_FUNC["unwrap_model.save_pretrained()"] --> A & B
    TOKEN_SAVE["tokenizer.save_pretrained()"] --> C
    ACCEL_SAVE["accelerator.save_state()"] --> D & E & F
```

**Sources:** [omnivoice/training/checkpoint.py:42-116](), [omnivoice/training/checkpoint.py:118-166](), [omnivoice/training/trainer.py:187-193]()

---

# Page: Training Examples and Scripts

# Training Examples and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/config/data_config_finetune.json](examples/config/data_config_finetune.json)
- [examples/run_emilia.sh](examples/run_emilia.sh)
- [examples/run_finetune.sh](examples/run_finetune.sh)

</details>



This page provides a practical guide to the shell scripts used for training and fine-tuning OmniVoice. These scripts automate the multi-stage process of data verification, audio tokenization, and model training using `accelerate`.

## Overview of Training Scripts

The `examples/` directory contains pre-configured scripts for common training scenarios. These scripts serve as wrappers around the core CLI tools, managing environment variables, GPU allocation, and directory structures [examples/README.md:1-9]().

| Script | Use Case | Primary Stages |
| :--- | :--- | :--- |
| `run_emilia.sh` | Training from scratch | Data Check → Tokenization → Training |
| `run_finetune.sh` | Fine-tuning | Tokenization → Training |
| `run_eval.sh` | Evaluation | WER/CER → Similarity → UTMOS |

Sources: [examples/README.md:5-10]()

---

## The 3-Stage Pipeline: run_emilia.sh

The `run_emilia.sh` script is designed for large-scale training on the Emilia dataset. It implements a robust 3-stage pipeline to ensure data integrity before launching compute-intensive training [examples/run_emilia.sh:7-8]().

### Stage 0: Data Verification
This stage checks for the physical presence of the raw Emilia dataset and the required JSONL manifests. It expects a specific directory structure under the `download/` directory [examples/run_emilia.sh:45-63]().

- **Raw Data**: `download/Amphion___Emilia/raw/{EN,ZH}` [examples/run_emilia.sh:55-58]()
- **Manifests**: `data/emilia/manifests/{split}.jsonl` where split is one of `emilia_en_dev`, `emilia_zh_dev`, `emilia_en_train`, or `emilia_zh_train` [examples/run_emilia.sh:72-74]().

### Stage 1: Audio Tokenization
Raw audio files are processed into discrete tokens using a neural audio codec. This stage uses `omnivoice.scripts.extract_audio_tokens` to generate WebDataset shards (`.tar` files) containing the 8-layer audio tokens [examples/run_emilia.sh:84-101](). It processes each split and outputs shards to `${TOKEN_DIR}/${split}/audios/` and metadata to `${TOKEN_DIR}/${split}/txts/` [examples/run_emilia.sh:93-94]().

### Stage 2: Training Execution
The final stage invokes `accelerate launch` to start the `omnivoice.cli.train` module. It consumes the `TRAIN_CONFIG` and `data_config` JSON files to initialize the model and data loaders [examples/run_emilia.sh:105-115]().

### Data Flow Diagram: run_emilia.sh
The following diagram illustrates how raw data transitions through the pipeline into a trained model checkpoint.

**Emilia Training Pipeline Flow**
```mermaid
graph TD
    subgraph "Stage 0: Verification"
        RAW["Raw Audio (.wav)"]
        JSONL["JSONL Manifests"]
    end

    subgraph "Stage 1: Tokenization"
        EXTRACT["omnivoice.scripts.extract_audio_tokens"]
        TOKENIZER["higgs-audio-v2-tokenizer"]
        SHARDS["WebDataset Shards (.tar)"]
    end

    subgraph "Stage 2: Training"
        TRAIN_CLI["omnivoice.cli.train"]
        ACCEL["accelerate launch"]
        CKPT["Model Checkpoints (.pt)"]
    end

    RAW --> EXTRACT
    JSONL --> EXTRACT
    TOKENIZER -.-> EXTRACT
    EXTRACT --> SHARDS
    SHARDS --> TRAIN_CLI
    ACCEL --> TRAIN_CLI
    TRAIN_CLI --> CKPT
```
Sources: [examples/run_emilia.sh:45-115](), [examples/README.md:15-21]()

---

## Fine-tuning: run_finetune.sh

The `run_finetune.sh` script is optimized for adapting a pretrained OmniVoice model to custom datasets. It differs from the scratch training pipeline primarily in its configuration and initialization [examples/run_finetune.sh:1-3]().

### Key Differences for Fine-tuning
Compared to training from scratch, fine-tuning uses a lower learning rate and a smaller number of total steps [examples/README.md:91-96]().

| Parameter | Fine-tuning Value | Source |
| :--- | :--- | :--- |
| `init_from_checkpoint` | `"k2-fsa/OmniVoice"` | [examples/README.md:93]() |
| `learning_rate` | `5e-5` | [examples/README.md:95]() |
| `steps` | `5,000` | [examples/README.md:94]() |

### Input Data Format
Fine-tuning requires a JSONL manifest where each line represents a sample with mandatory fields [examples/README.md:58-63]():
- `id`: Unique identifier.
- `audio_path`: Absolute path to the source audio.
- `text`: Transcription of the audio.
- `language_id`: (Optional) ISO language code.

### Script Logic: run_finetune.sh
The script iterates through `TRAIN_JSONL` and `DEV_JSONL` to generate tokens before launching the training process [examples/run_finetune.sh:42-83](). It uses the same `omnivoice.scripts.extract_audio_tokens` utility as the scratch training script [examples/run_finetune.sh:59-65]().

**Fine-tuning Entity Mapping**
```mermaid
graph LR
    subgraph "Configuration Space"
        CONFIG["config/train_config_finetune.json"]
        DATA_CONFIG["config/data_config_finetune.json"]
    end

    subgraph "Code Execution"
        FINETUNE_SH["run_finetune.sh"]
        EXTRACT_MOD["omnivoice.scripts.extract_audio_tokens"]
        TRAIN_MOD["omnivoice.cli.train"]
    end

    subgraph "Model State"
        PRETRAINED["k2-fsa/OmniVoice"]
        NEW_CKPT["exp/omnivoice_finetune/"]
    end

    FINETUNE_SH -- "Stage 0" --> EXTRACT_MOD
    FINETUNE_SH -- "Stage 1" --> TRAIN_MOD
    CONFIG -- "init_from_checkpoint" --> PRETRAINED
    PRETRAINED --> TRAIN_MOD
    TRAIN_MOD --> NEW_CKPT
    DATA_CONFIG --> TRAIN_MOD
```
Sources: [examples/run_finetune.sh:1-83](), [examples/README.md:52-98](), [examples/config/data_config_finetune.json:1-12]()

---

## Configuration and Control

Both scripts provide a set of variables at the top of the file to control the execution environment and stage range.

### GPU and Directory Setup
Users should modify these variables to match their hardware and filesystem layout [examples/run_emilia.sh:11-39](), [examples/run_finetune.sh:11-35]():

- `GPU_IDS`: Comma-separated list of GPU indices (e.g., `"0,1"`).
- `NUM_GPUS`: Total number of GPUs for `accelerate`.
- `TOKEN_DIR`: Where the intermediate `.tar` shards will be stored.
- `OUTPUT_DIR`: Where the final model checkpoints and logs will be saved.
- `TOKENIZER_PATH`: Path or HF repo for the audio tokenizer (default: `"eustlb/higgs-audio-v2-tokenizer"`) [examples/run_emilia.sh:30]().

### Stage Range Control
The `stage` and `stop_stage` variables allow for resuming a pipeline or running specific parts in isolation [examples/run_emilia.sh:7-8]():

- `stage=0, stop_stage=0`: Only verify data (or tokenize for fine-tuning).
- `stage=1, stop_stage=1`: Only run tokenization (or training for fine-tuning).
- `stage=2, stop_stage=2`: Only run training (Emilia specific).

### Environment Variables
The scripts automatically set `PYTHONPATH` to the root of the repository to ensure that the `omnivoice` package and its internal modules are importable [examples/run_emilia.sh:42](), [examples/run_finetune.sh:38]().

Sources: [examples/run_emilia.sh:7-42](), [examples/run_finetune.sh:7-38]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/evaluation.md](docs/evaluation.md)
- [examples/run_eval.sh](examples/run_eval.sh)
- [omnivoice/eval/__init__.py](omnivoice/eval/__init__.py)
- [omnivoice/eval/utils.py](omnivoice/eval/utils.py)

</details>



The OmniVoice evaluation framework provides a comprehensive suite of tools to measure the performance of speech generation models across three primary dimensions: intelligibility, speaker similarity, and naturalness. The system supports multiple standardized test sets and leverages specialized Automatic Speech Recognition (ASR) backends tailored to specific languages and datasets.

## System Overview

The evaluation architecture is designed to be modular, allowing users to run individual metric scripts or execute a full pipeline across various benchmarks. It utilizes a centralized directory for evaluation models and datasets, typically managed via the `run_eval.sh` entry point.

### Evaluation Workflow

The following diagram illustrates the relationship between the inference process and the evaluation subsystems:

**OmniVoice Evaluation Pipeline**
```mermaid
graph TD
    subgraph "Inference Space"
        A["omnivoice.cli.infer_batch"] -- "Generates" --> B["Audio Results (.wav)"]
        C["Test List (.jsonl)"] -- "Provides Metadata" --> A
    end

    subgraph "Metric Subsystems"
        B --> D["WER/CER Subsystem"]
        B --> E["Speaker Sim Subsystem"]
        B --> F["UTMOS Subsystem"]
        
        C --> D
        C --> E
        C --> F
    end

    subgraph "Code Entity Space"
        D --- D1["omnivoice.eval.wer"]
        E --- E1["omnivoice.eval.speaker_similarity.sim"]
        F --- F1["omnivoice.eval.mos.utmos"]
    end
```

**Sources:** [docs/evaluation.md:1-13](), [examples/run_eval.sh:116-144]()

## Supported Metrics

OmniVoice evaluates generated speech using three industry-standard metrics:

| Metric | Description | Key Code Entities |
|---|---|---|
| **WER / CER** | **Word/Character Error Rate**: Measures intelligibility by transcribing audio via ASR and comparing it to reference text. | `omnivoice.eval.wer` |
| **SIM-o** | **Speaker Similarity**: Calculates the cosine similarity between embeddings of the reference audio and generated audio. | `omnivoice.eval.speaker_similarity.sim` |
| **UTMOS** | **Naturalness (MOS)**: A neural network-based Mean Opinion Score (MOS) predictor that rates the "human-likeness" of audio. | `omnivoice.eval.mos.utmos` |

For details on the transcription backends and normalization, see [Word Error Rate (WER/CER) Evaluation](#6.1).
For details on the embedding models and similarity computation, see [Speaker Similarity (SIM-o) Evaluation](#6.2).
For details on the UTMOS architecture and scoring, see [UTMOS (Naturalness / MOS) Evaluation](#6.3).

**Sources:** [docs/evaluation.md:34-48]()

## Supported Test Sets

The framework includes automated scripts to download and evaluate on several major benchmarks. Each benchmark uses a specific ASR model to ensure consistency with existing literature.

| Test Set | Language(s) | ASR Backend |
|---|---|---|
| **LibriSpeech-PC** | English | HuBERT-based ASR |
| **Seed-TTS** | English, Chinese | Whisper (en) / Paraformer (zh) |
| **FLEURS** | 102 Languages | Omnilingual-ASR |
| **MiniMax** | 24 Languages | Whisper / Paraformer |

**Sources:** [docs/evaluation.md:5-13](), [examples/run_eval.sh:52-61]()

## Running the Evaluation Suite

The primary entry point for evaluation is the `examples/run_eval.sh` script. This script automates the multi-stage process of data preparation, batch inference, and metric calculation.

### Execution Stages

1.  **Stage 1: Preparation** - Downloads evaluation models from `k2-fsa/TTS_eval_models` and datasets from `k2-fsa/TTS_eval_datasets` [examples/run_eval.sh:67-109]().
2.  **Stage 2-6: Benchmark Execution** - Performs batch inference using `omnivoice.cli.infer_batch` followed by metric computation for each specific test set [examples/run_eval.sh:116-215]().

### Common Utilities

The evaluation system shares core audio processing logic in `omnivoice/eval/utils.py`. The `load_eval_waveform` function handles essential preprocessing tasks to ensure audio is in the correct format for evaluation models.

**Evaluation Utility Mapping**
```mermaid
graph LR
    subgraph "Utility Functions"
        LW["load_eval_waveform"]
    end

    subgraph "Processing Logic"
        LW --> SR["Resampling (torchaudio.functional.resample)"]
        LW --> MC["Mono Conversion (mean)"]
        LW --> TR["Truncation (max_seconds)"]
    end

    subgraph "File Location"
        LW --- F1["omnivoice/eval/utils.py"]
    end
```

**Sources:** [omnivoice/eval/utils.py:26-82](), [examples/run_eval.sh:15-43]()

## Child Pages

- [Word Error Rate (WER/CER) Evaluation](#6.1) — Details the ASR backends (HuBERT, Whisper, Paraformer, SenseVoice), text normalization rules, and per-language evaluation logic.
- [Speaker Similarity (SIM-o) Evaluation](#6.2) — Covers the ECAPA-TDNN and WavLM-Large architectures used for speaker verification and multi-GPU similarity scoring.
- [UTMOS (Naturalness / MOS) Evaluation](#6.3) — Details the UTMOS model implementation and the process for generating naturalness scores.

---

# Page: Word Error Rate (WER/CER) Evaluation

# Word Error Rate (WER/CER) Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnivoice/eval/wer/common.py](omnivoice/eval/wer/common.py)
- [omnivoice/eval/wer/fleurs.py](omnivoice/eval/wer/fleurs.py)
- [omnivoice/eval/wer/hubert.py](omnivoice/eval/wer/hubert.py)
- [omnivoice/eval/wer/minimax.py](omnivoice/eval/wer/minimax.py)
- [omnivoice/eval/wer/norm_config_module.py](omnivoice/eval/wer/norm_config_module.py)
- [omnivoice/eval/wer/punctuations.lst](omnivoice/eval/wer/punctuations.lst)
- [omnivoice/eval/wer/seedtts.py](omnivoice/eval/wer/seedtts.py)
- [omnivoice/eval/wer/sensevoice.py](omnivoice/eval/wer/sensevoice.py)
- [omnivoice/eval/wer/text_norm_omni.py](omnivoice/eval/wer/text_norm_omni.py)

</details>



The OmniVoice evaluation framework provides a comprehensive subsystem for calculating Word Error Rate (WER) and Character Error Rate (CER) across diverse datasets and languages. Because OmniVoice is a multilingual model, the evaluation suite employs specialized ASR backends tailored to specific test sets and scripts to ensure high-fidelity transcription for comparison against ground truth.

## Subsystem Architecture

The evaluation system is structured into dataset-specific drivers that utilize various ASR models (Whisper, HuBERT, Paraformer, SenseVoice, and Omnilingual-ASR). These drivers share common utilities for metric calculation and text normalization.

### ASR Backends by Dataset
| Dataset | ASR Backend Model | Metrics | Target Languages |
| :--- | :--- | :--- | :--- |
| **LibriSpeech-PC** | HuBERT-Large (LS960-ft) | WER | English |
| **Seed-TTS / MiniMax** | Whisper-large-v3 & Paraformer | WER | English, Chinese |
| **Cantonese (yue)** | SenseVoiceSmall | CER | Cantonese |
| **FLEURS** | Omnilingual-ASR (7B) | WER | 100+ Languages |

### Evaluation Data Flow

The following diagram illustrates how generated audio is processed through the evaluation pipeline to produce error rates.

**Evaluation Data Flow: From Audio to Metrics**
```mermaid
graph TD
    subgraph "InputSpace"
        A["GeneratedWavs"] --> B["test.jsonl"]
    end

    subgraph "Execution:ProcessPoolExecutor"
        B --> C["run_eval_worker"]
        C --> D["ASRInferencePipeline"]
        D --> E["RawHypothesisText"]
    end

    subgraph "NormalizationSpace"
        E --> F["post_process"]
        G["GroundTruthText"] --> F
        F --> H["text_normalize"]
        H --> I["NormalizedPairs"]
    end

    subgraph "MetricSpace"
        I --> J["process_one"]
        J --> K["jiwer.compute_measures"]
        K --> L["log_metrics"]
    end
```
**Sources:** [omnivoice/eval/wer/common.py:27-65](), [omnivoice/eval/wer/seedtts.py:215-270](), [omnivoice/eval/wer/fleurs.py:241-310]()

---

## Text Normalization and Configuration

To ensure fair comparison, both the ASR hypothesis and the ground truth transcript undergo rigorous normalization. This is handled primarily by `text_normalize` in `text_norm_omni.py`, which relies on language-specific configurations defined in `norm_config_module.py`.

### Key Normalization Components
*   **`text_normalize`**: The central function that applies Unicode normalization (NFKC), case folding, punctuation removal, and digit filtering based on the provided ISO language code [omnivoice/eval/wer/text_norm_omni.py:23-113]().
*   **`norm_config`**: A dictionary mapping ISO codes to specific normalization rules (e.g., whether to remove diacritics or how to handle specific digit sets) [omnivoice/eval/wer/norm_config_module.py:252-280]().
*   **`punctuations.lst`**: A comprehensive list of Unicode punctuation characters across multiple scripts (Tibetan, Ethiopic, Arabic, etc.) used to build regex patterns for text cleaning [omnivoice/eval/wer/punctuations.lst:1-188](), [omnivoice/eval/wer/norm_config_module.py:187-198]().

### Language-Specific Handling
For CJK (Chinese, Japanese, Korean) languages, the system includes specialized logic to handle character-level spacing:
*   **Chinese/Japanese**: `clean_cjk_spaces` removes spaces between CJK characters to facilitate CER calculation while preserving spaces for English/Numbers [omnivoice/eval/wer/fleurs.py:120-145]().
*   **Cantonese**: Uses `zhconv` to convert traditional characters to simplified and `cn2an` to transform numbers before character-level splitting [omnivoice/eval/wer/sensevoice.py:162-182]().

**Sources:** [omnivoice/eval/wer/text_norm_omni.py:51-111](), [omnivoice/eval/wer/norm_config_module.py:70-108](), [omnivoice/eval/wer/fleurs.py:120-145]()

---

## Implementation Details

### Common Utilities (`common.py`)
The `common.py` file provides the mathematical foundation for the evaluation scripts.
*   **`process_one`**: Wraps the `jiwer` library to compute substitutions, deletions, and insertions for a single pair [omnivoice/eval/wer/common.py:27-65]().
*   **`log_metrics`**: Aggregates error counts across the entire dataset to calculate the final weighted WER percentage [omnivoice/eval/wer/common.py:68-88]().

### Multi-GPU Execution Pattern
All evaluation scripts follow a parallel execution pattern using `ProcessPoolExecutor` to distribute ASR inference across available GPUs.

**Code Entity Space: Parallel Evaluation Pattern**
```mermaid
graph TD
    subgraph "MainProcess"
        M["main"] --> RL["read_test_list"]
        RL --> PPE["ProcessPoolExecutor"]
    end

    subgraph "WorkerProcess"
        PPE --> PI["process_init"]
        PI --> LM["load_hubert_model / load_whisper_model"]
        LM --> REW["run_eval_worker"]
        REW --> WP["worker_pipe"]
    end

    subgraph "UtilityFunctions"
        REW --> PO["process_one"]
        PO --> PP["post_process"]
    end
```
**Sources:** [omnivoice/eval/wer/hubert.py:199-250](), [omnivoice/eval/wer/seedtts.py:183-213](), [omnivoice/eval/wer/common.py:27-48]()

### Backend Specifics

#### HuBERT (LibriSpeech)
The HuBERT backend uses `transformers.pipeline` with `hubert-large-ls960-ft`. It specifically targets English WER and applies basic regex-based normalization (lowercase and alphanumeric only) [omnivoice/eval/wer/hubert.py:120-156]().

#### Seed-TTS / MiniMax
This backend employs a dual-model approach:
1.  **Whisper-large-v3**: Used for English transcription [omnivoice/eval/wer/seedtts.py:106-125]().
2.  **Paraformer-zh**: Used for Chinese transcription via the `funasr.AutoModel` [omnivoice/eval/wer/seedtts.py:128-153]().
The `post_process` function here handles the splitting of Chinese characters with spaces to ensure `jiwer` treats each character as a "word" for CER calculation [omnivoice/eval/wer/seedtts.py:156-180]().

#### FLEURS (Omnilingual)
The FLEURS script uses the `omnilingual_asr` package. It includes a complex language mapping system (`iso_639_3_id_to_mixed_id`) to reconcile differences between OmniVoice language codes and the ASR model's expected identifiers [omnivoice/eval/wer/fleurs.py:81-118]().

#### SenseVoice (Cantonese)
The `sensevoice.py` script specifically targets Cantonese (`yue`) CER using `iic/SenseVoiceSmall` [omnivoice/eval/wer/sensevoice.py:118-124](). It utilizes `zhconv` for script conversion and `cn2an` for number normalization before character-level splitting [omnivoice/eval/wer/sensevoice.py:175-180]().

**Sources:** [omnivoice/eval/wer/hubert.py:120-141](), [omnivoice/eval/wer/seedtts.py:128-153](), [omnivoice/eval/wer/fleurs.py:48-53](), [omnivoice/eval/wer/sensevoice.py:116-124]()

---

# Page: Speaker Similarity (SIM-o) Evaluation

# Speaker Similarity (SIM-o) Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnivoice/eval/models/ecapa_tdnn_wavlm.py](omnivoice/eval/models/ecapa_tdnn_wavlm.py)
- [omnivoice/eval/speaker_similarity/sim.py](omnivoice/eval/speaker_similarity/sim.py)

</details>



The Speaker Similarity (SIM-o) evaluation subsystem provides a quantitative measure of how closely a generated audio sample matches the vocal characteristics of a reference speaker. This is a critical metric for the **Voice Cloning** mode, where the model's ability to preserve speaker identity is paramount.

## Architecture Overview

The evaluation utilizes a hybrid architecture combining a Self-Supervised Learning (SSL) front-end with a specialized speaker verification back-end.

### ECAPA_TDNN_WAVLM Model
The core model, defined in `ECAPA_TDNN_WAVLM` [omnivoice/eval/models/ecapa_tdnn_wavlm.py:25-34](), integrates two powerful components:

1.  **WavLM Large Front-end**: A `wavlm_large` model is used as the feature extractor [omnivoice/eval/models/ecapa_tdnn_wavlm.py:38-46](). It extracts high-level speech representations from raw waveforms. The implementation can load WavLM from `s3prl/s3prl` or a local path [omnivoice/eval/models/ecapa_tdnn_wavlm.py:39-46]().
2.  **Weighted Feature Aggregation**: The model learns a `feature_weight` parameter [omnivoice/eval/models/ecapa_tdnn_wavlm.py:64]() to perform a weighted sum of the hidden states from the WavLM layers [omnivoice/eval/models/ecapa_tdnn_wavlm.py:133-139]().
3.  **ECAPA-TDNN Back-end**: The aggregated features pass through a series of Squeeze-and-Excitation Res2Blocks (`SE_Res2Block`) [omnivoice/eval/models/ecapa_tdnn_wavlm.py:71-100]().
4.  **Attentive Statistics Pooling**: The `AttentiveStatsPool` layer [omnivoice/eval/models/ecapa_tdnn_wavlm.py:105-109]() calculates the mean and standard deviation of the frame-level features, weighted by an attention mechanism, to produce a fixed-length speaker embedding.

### Data Flow and Embedding Extraction
The model converts raw audio into a 256-dimensional embedding vector [omnivoice/eval/speaker_similarity/sim.py:129]().

| Stage | Component | Output Shape |
| :--- | :--- | :--- |
| Input | Raw Waveform (16kHz) | `[Batch, Samples]` |
| SSL Feature Extraction | `wavlm_large` | `[24, Batch, Frames, 1024]` |
| Aggregation | `feature_weight` (Softmax) | `[Batch, 1024, Frames]` |
| TDNN Layers | `SE_Res2Block` (x3) | `[Batch, 512, Frames]` |
| Pooling | `AttentiveStatsPool` | `[Batch, 1024]` |
| Projection | `nn.Linear` | `[Batch, 256]` (Embedding) |

**Sources:**
- [omnivoice/eval/models/ecapa_tdnn_wavlm.py:25-158]()
- [omnivoice/eval/speaker_similarity/sim.py:126-132]()

---

## Evaluation Workflow

The evaluation process is orchestrated by `omnivoice/eval/speaker_similarity/sim.py`. It compares generated audio files against the reference audio specified in a JSONL test list.

### Multi-GPU Parallelization
To handle large-scale evaluation, the system uses a `ProcessPoolExecutor` [omnivoice/eval/speaker_similarity/sim.py:29]() to distribute workloads across multiple GPUs.

1.  **Worker Initialization**: The `worker_init` function [omnivoice/eval/speaker_similarity/sim.py:102-142]() is called for each process. Each worker is assigned a specific GPU rank and initializes its own instance of `ECAPA_TDNN_WAVLM` [omnivoice/eval/speaker_similarity/sim.py:126-138]().
2.  **Task Distribution**: The `main` function reads the test list using `read_test_list` [omnivoice/eval/speaker_similarity/sim.py:207]() and submits tasks to the pool via `executor.submit(run_similarity_worker, ...)` [omnivoice/eval/speaker_similarity/sim.py:225]().
3.  **Similarity Computation**: Inside `run_similarity_worker` [omnivoice/eval/speaker_similarity/sim.py:151-181](), the worker extracts embeddings for both the reference and generated audio using `get_embedding` [omnivoice/eval/speaker_similarity/sim.py:145-149](), then calculates the **Cosine Similarity** using `torch.nn.functional.cosine_similarity` [omnivoice/eval/speaker_similarity/sim.py:165-169]().

### SIM-o Logic Diagram
This diagram maps the natural language evaluation steps to the specific code entities responsible for them.

```mermaid
graph TD
    subgraph "Input Preparation"
        A["JSONL Test List"] --> B["read_test_list()"]
        B --> C["ProcessPoolExecutor"]
    end

    subgraph "Worker Process (GPU-bound)"
        C --> D["worker_init()"]
        D --> E["ECAPA_TDNN_WAVLM"]
        E --> F["run_similarity_worker()"]
        
        F --> G["load_eval_waveform()"]
        G --> H["get_embedding()"]
        H --> I["torch.nn.functional.cosine_similarity"]
    end

    subgraph "Results"
        I --> J["SIM-o Score (0.0 to 1.0)"]
        J --> K["decode-path (Output File)"]
    end
```

**Sources:**
- [omnivoice/eval/speaker_similarity/sim.py:102-181]()
- [omnivoice/eval/speaker_similarity/sim.py:207-225]()
- [omnivoice/eval/utils.py:36]()
- [omnivoice/utils/data_utils.py:37]()

---

## CLI Interface: `sim.py`

The SIM-o evaluation is executed via the `omnivoice/eval/speaker_similarity/sim.py` entrypoint [omnivoice/eval/speaker_similarity/sim.py:183]().

### Arguments Reference
| Flag | Type | Description |
| :--- | :--- | :--- |
| `--wav-path` | `str` | Directory containing the generated audio files to be evaluated [omnivoice/eval/speaker_similarity/sim.py:52-56](). |
| `--test-list` | `str` | Path to the JSONL file containing metadata (must include `id` and `ref_audio`) [omnivoice/eval/speaker_similarity/sim.py:58-63](). |
| `--model-dir` | `str` | Directory containing `wavlm_large_finetune.pth` and `wavlm_large/` config [omnivoice/eval/speaker_similarity/sim.py:65-72](). |
| `--decode-path`| `str` | (Optional) Path to save detailed per-sample results [omnivoice/eval/speaker_similarity/sim.py:80-85](). |
| `--nj-per-gpu` | `int` | Number of parallel processes to spawn per available GPU [omnivoice/eval/speaker_similarity/sim.py:87-91](). |

### Example Usage
```bash
python3 omnivoice/eval/speaker_similarity/sim.py \
    --wav-path ./outputs/generated_audio \
    --test-list ./data/test_sets/librispeech_test.jsonl \
    --model-dir ./models/tts_eval_models \
    --decode-path ./results/sim_scores.txt \
    --nj-per-gpu 2
```

**Sources:**
- [omnivoice/eval/speaker_similarity/sim.py:47-92]()
- [omnivoice/eval/speaker_similarity/sim.py:196-203]()

---

## Model Components and Layers

The `ECAPA_TDNN_WAVLM` architecture relies on several custom modules to process the SSL features effectively.

### Key Classes
*   **`SE_Res2Block`**: Implements the Res2Net bottleneck block with Squeeze-and-Excitation (SE) blocks. It uses dilated convolutions to increase the receptive field [omnivoice/eval/models/ecapa_tdnn_wavlm.py:71-100]().
*   **`AttentiveStatsPool`**: Instead of simple global average pooling, this module learns which frames are more important for speaker identity [omnivoice/eval/models/ecapa_tdnn_wavlm.py:105-109]().
*   **`Conv1dReluBn`**: A standard utility block for 1D convolution followed by ReLU and Batch Normalization [omnivoice/eval/models/ecapa_tdnn_wavlm.py:229-231]().
*   **`Res2Conv1dReluBn`**: A multi-scale residual block used within the architecture to capture features at different granularities [omnivoice/eval/models/ecapa_tdnn_wavlm.py:167-181]().

### Architecture Diagram (Code Entity Space)
The following diagram illustrates the internal class structure of the model defined in `ecapa_tdnn_wavlm.py`.

```mermaid
graph TD
    subgraph "ECAPA_TDNN_WAVLM"
        WAV["wavlm_large (S3PRL)"] --> AGG["Weighted Sum (feature_weight)"]
        AGG --> LN["InstanceNorm1d"]
        LN --> L1["Conv1dReluBn (Layer 1)"]
        L1 --> L2["SE_Res2Block (Layer 2)"]
        L2 --> L3["SE_Res2Block (Layer 3)"]
        L3 --> L4["SE_Res2Block (Layer 4)"]
        
        L2 & L3 & L4 --> CAT["torch.cat"]
        CAT --> CONV["nn.Conv1d (1x1)"]
        CONV --> POOL["AttentiveStatsPool"]
        POOL --> BN["nn.BatchNorm1d"]
        BN --> LIN["nn.Linear (Embedding)"]
    end
```

**Sources:**
- [omnivoice/eval/models/ecapa_tdnn_wavlm.py:25-158]()
- [omnivoice/eval/models/ecapa_tdnn_wavlm.py:167-222]()

---

# Page: UTMOS (Naturalness / MOS) Evaluation

# UTMOS (Naturalness / MOS) Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnivoice/eval/models/utmos.py](omnivoice/eval/models/utmos.py)
- [omnivoice/eval/mos/utmos.py](omnivoice/eval/mos/utmos.py)

</details>



The UTMOS evaluation subsystem provides an automated Mean Opinion Score (MOS) prediction system to assess the naturalness of synthesized speech. It utilizes a "strong learner" architecture based on the Saeki 2022 paper, combining Self-Supervised Learning (SSL) features with a Transformer-based encoder and a BiLSTM-projection head to predict human-like naturalness scores.

## UTMOS Model Architecture

The core architecture is implemented in `UTMOS22Strong`, which acts as a non-intrusive MOS predictor (it does not require a reference ground-truth audio). It maps raw waveforms to a scalar score typically ranging from 1 to 5.

### Key Components

1.  **Wav2Vec2 Feature Extractor**: A `Wav2Vec2Model` [omnivoice/eval/models/utmos.py:96-131]() that processes raw audio into latent representations. It consists of a `ConvFeatureExtractionModel` [omnivoice/eval/models/utmos.py:133-171]() followed by a `TransformerEncoder` [omnivoice/eval/models/utmos.py:173-214]().
2.  **Domain & Judge Embeddings**: The model uses non-trainable (fixed) embeddings for `domain_emb` and `judge_emb` [omnivoice/eval/models/utmos.py:52-57](). These are expanded and concatenated with the SSL features to provide context to the recurrent layers [omnivoice/eval/models/utmos.py:77-82]().
3.  **BiLSTM Head**: A bidirectional LSTM processes the concatenated feature series [omnivoice/eval/models/utmos.py:58-63]().
4.  **Projection & Scaling**: A linear projection layer reduces the hidden dimensions to a single value per frame [omnivoice/eval/models/utmos.py:64-66](). The final utterance-level score is calculated by averaging these frame scores and applying a linear transformation: `score * 2 + 3` [omnivoice/eval/models/utmos.py:91]().

### Model Data Flow

The following diagram traces the transformation of a raw waveform into a MOS score within the `UTMOS22Strong` class.

**UTMOS Score Computation Flow**
```mermaid
graph TD
    subgraph "UTMOS22Strong.forward"
        WAV["wave (B, T)"] --> W2V["Wav2Vec2Model"]
        W2V --> FEAT["unit_series (B, Frame, 768)"]
        
        DOM["domain_emb"] --> D_EXP["domain_series (B, Frame, 128)"]
        JUD["judge_emb"] --> J_EXP["judge_series (B, Frame, 128)"]
        
        FEAT --> CAT["torch.cat"]
        D_EXP --> CAT
        J_EXP --> CAT
        
        CAT --> LSTM["self.blstm (BiLSTM)"]
        LSTM --> PROJ["self.projection (Linear/ReLU)"]
        PROJ --> S_SERIES["score_series (B, Frame, 1)"]
        
        S_SERIES --> MEAN["mean(dim=1)"]
        MEAN --> SCALE["* 2 + 3"]
        SCALE --> OUT["utter_score (B,)"]
    end
```
Sources: [omnivoice/eval/models/utmos.py:32-94]()

---

## Evaluation Pipeline

The evaluation is managed by `omnivoice/eval/mos/utmos.py`, which provides a multi-GPU CLI for scoring large test sets.

### Initialization and Worker Logic
The system uses a `ProcessPoolExecutor` [omnivoice/eval/mos/utmos.py:219-224]() to distribute audio files across available GPUs.
*   **Worker Setup**: Each worker process is initialized via `worker_init` [omnivoice/eval/mos/utmos.py:101-134](), which assigns a specific CUDA device via `get_device` [omnivoice/eval/mos/utmos.py:94-98]() and loads the `UTMOS22Strong` weights.
*   **Audio Loading**: Waveforms are loaded at a fixed sampling rate of 16,000 Hz using `load_eval_waveform` [omnivoice/eval/mos/utmos.py:143]().
*   **Inference**: The `run_utmos_worker` function [omnivoice/eval/mos/utmos.py:136-157]() performs the forward pass and handles errors for individual files.

### CLI Interface
The main entry point parses a JSONL test list to identify the synthesized audio files to be evaluated.

| Argument | Description |
| :--- | :--- |
| `--wav-path` | Directory containing the generated `.wav` files [omnivoice/eval/mos/utmos.py:51-55](). |
| `--test-list` | Path to the JSONL file containing metadata (ids, language) [omnivoice/eval/mos/utmos.py:57-62](). |
| `--model-dir` | Path to the directory containing `utmos22_strong_step7459_v1.pt` [omnivoice/eval/mos/utmos.py:64-71](). |
| `--nj-per-gpu` | Number of worker processes to spawn per GPU (default: 1) [omnivoice/eval/mos/utmos.py:86-90](). |
| `--decode-path` | Optional file path to save per-file scores [omnivoice/eval/mos/utmos.py:79-84](). |

**Code Entity Mapping: CLI to Model**
```mermaid
graph LR
    subgraph "CLI Space (omnivoice/eval/mos/utmos.py)"
        MAIN["main()"] --> READ["read_test_list()"]
        MAIN --> POOL["ProcessPoolExecutor"]
        POOL --> W_INIT["worker_init()"]
        POOL --> W_RUN["run_utmos_worker()"]
    end

    subgraph "Model Space (omnivoice/eval/models/utmos.py)"
        W_INIT --> MODEL_CLASS["UTMOS22Strong"]
        W_RUN --> FORWARD["UTMOS22Strong.forward()"]
        FORWARD --> W2V_MOD["Wav2Vec2Model"]
    end

    READ -- "Provides wav_path" --> W_RUN
    MODEL_CLASS -- "Instantiates" --> FORWARD
```
Sources: [omnivoice/eval/mos/utmos.py:46-91](), [omnivoice/eval/mos/utmos.py:159-224]()

---

## Technical Implementation Details

### Feature Extraction Specifics
The `Wav2Vec2Model` uses a standard architecture for speech SSL:
*   **Conv Layers**: 7 layers of 1D convolutions with specific strides `[5, 2, 2, 2, 2, 2, 2]` to downsample the raw audio [omnivoice/eval/models/utmos.py:103-105]().
*   **Transformer**: 12 layers of `TransformerSentenceEncoderLayer` with 12 attention heads and an embedding dimension of 768 [omnivoice/eval/models/utmos.py:178-206]().
*   **Positional Encoding**: Uses a convolutional positional encoding (`pos_conv`) with a kernel size of 128 [omnivoice/eval/models/utmos.py:194-204]().

### Score Aggregation
After the worker processes finish, the main process aggregates scores by language [omnivoice/eval/mos/utmos.py:228-245](). It calculates:
1.  **Mean UTMOS**: The average score across the entire test set.
2.  **Per-Language UTMOS**: A breakdown of naturalness scores for each language present in the test list metadata.

Sources: [omnivoice/eval/models/utmos.py:96-131](), [omnivoice/eval/mos/utmos.py:228-250]()

---

# Page: Glossary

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