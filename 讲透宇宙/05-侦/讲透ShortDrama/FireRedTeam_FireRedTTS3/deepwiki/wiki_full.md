# Page: FireRedTTS3 Overview

# FireRedTTS3 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/fireredtts3_arch.png

</details>



**FireRedTTS3** is a unified speech generation and editing system built on semantically enriched continuous speech representations. It provides a state-of-the-art framework for high-fidelity text-to-speech (TTS), zero-shot voice cloning, and instruction-based speech manipulation across dozens of languages and dialects.

The system is designed to bridge the gap between autoregressive language modeling and high-quality audio synthesis by utilizing a multi-stage pipeline: a text frontend, a Qwen3-based LLM backbone, a Diffusion Transformer (DiT) decoder, and the RedAE neural audio vocoder [README.md:36-40]().

## System Capabilities

FireRedTTS3 is released in two primary variants, both sharing the same underlying architecture but fine-tuned for different interaction paradigms:

*   **FireRedTTS3-Base**: Focused on high-fidelity, zero-shot voice cloning. It can replicate a speaker's identity from a short audio prompt (as brief as 3 seconds) across 24 languages and 21 Chinese dialects [README.md:38]().
*   **FireRedTTS3-Instruct**: An instruction-driven model that supports natural-language **Voice Design** (creating voices from descriptions like "an elderly man with a raspy voice") and **Speech Editing** (modifying existing audio via semantic or acoustic instructions) [README.md:39]().

### Feature Highlights
| Feature | Description |
| :--- | :--- |
| **Multilingual Support** | 24 languages including English, Chinese, Japanese, Russian, and more [README.md:44-45](). |
| **Chinese Dialects** | 21 dialects including Cantonese, Sichuanese, and Minnan [README.md:46-47](). |
| **Voice Design** | Generate voices from text descriptions using Chain-of-Thought (CoT) planning [README.md:48](). |
| **Speech Editing** | Semantic (insert/delete/substitute) and Acoustic (speed/pitch/volume) modifications [README.md:49](). |

## High-Level Architecture

The system follows a modular design where text and audio are processed into a shared latent space. The `FireRedTTS3` and `FireRedTTS3Instruct` classes in `fireredtts3/core.py` act as the primary orchestrators [fireredtts3/core.py:37-41]().

### Core Components Diagram
This diagram illustrates how the natural language input and audio prompts flow through the system's code entities to produce synthesized speech.

```mermaid
graph TD
    subgraph "Input Space"
        A["Input Text"]
        B["Audio Prompt (.wav)"]
        C["Instructions (Instruct Model)"]
    end

    subgraph "fireredtts3/core.py (Orchestrator)"
        D["TextFrontendMixin._apply_frontend"]
        E["FireRedTTS3 / FireRedTTS3Instruct"]
    end

    subgraph "Backbone & Synthesis"
        F["CamppEmbedding (Speaker ID)"]
        G["LLM Backbone (Qwen3)"]
        H["DiT (Diffusion Transformer)"]
        I["RedAE (Vocoder/Decoder)"]
    end

    A --> D
    B --> F
    C --> D
    D --> E
    F --> E
    E --> G
    G --> H
    H --> I
    I --> J["Output Waveform"]

    style E stroke-width:4px
```
**Sources:** [fireredtts3/core.py:37-41](), [README.md:36-40](), [fireredtts3/core.py:175-180]()

## Model Variants

### FireRedTTS3-Base
The base model is optimized for the `generate()` task. It uses a reference audio clip to extract speaker characteristics and synthesizes the target text while maintaining the prosody and timbre of the reference.
*   **Key Class**: `FireRedTTS3` [fireredtts3/core.py:37]()
*   **Primary Method**: `generate()` [fireredtts3/core.py:108]()
*   **Details**: See **[FireRedTTS3 Base: Zero-Shot Voice Cloning](#4.1)**.

### FireRedTTS3-Instruct
The instruct model extends the base capabilities by supporting a `ChatML` prompting format. It allows users to provide natural language descriptions to guide the synthesis process.
*   **Key Class**: `FireRedTTS3Instruct` [fireredtts3/core.py:463]()
*   **Primary Methods**: `generate_voice_design()`, `generate_semantic_edit()`, `generate_acoustic_edit()` [fireredtts3/core.py:555]()
*   **Details**: See **[FireRedTTS3Instruct: Instruction-Driven Tasks](#4.2)**.

## Language and Dialect Support

FireRedTTS3 provides extensive support for global languages and regional Chinese dialects. The system uses specific tokens (e.g., `[ZH]`, `[EN]`, `[ZH_Sichuan]`) to guide the LLM backbone.

*   **Automatic Detection**: The system can optionally use `FastText` to detect the language of input text if not explicitly provided [README.md:92-98]().
*   **Text Normalization**: It includes a rule-based normalizer (`wetext`) for English and Chinese, and an optional LLM-based normalizer for all 24 supported languages [README.md:100-110]().
*   **Details**: See **[Supported Languages and Dialects](#1.2)**.

## System Interaction Flow
The following diagram maps the high-level system names to the specific classes and modules responsible for each stage of the synthesis.

```mermaid
graph LR
    subgraph "Frontend"
        TN["TextNormalizer"]
        FE["TextFrontendMixin"]
    end

    subgraph "Embedding"
        CAMP["CamppEmbedding"]
    end

    subgraph "Generation"
        LLM["FireRedTTS3BaseCore / FireRedTTS3InstructCore"]
        DIT["DiT (Diffusion)"]
    end

    subgraph "Audio Reconstruction"
        RAE["RedAE (ISTFTHead)"]
    end

    TN --> FE
    FE --> LLM
    CAMP --> LLM
    LLM --> DIT
    DIT --> RAE
```
**Sources:** [fireredtts3/core.py:37-50](), [fireredtts3/campp/model.py:15-20](), [fireredtts3/redae/model.py:10-15]()

## Further Documentation

For detailed technical information, please refer to the following child pages:

*   **[Getting Started](#1.1)**: Installation, environment configuration (`.env`), and model weights setup.
*   **[Supported Languages and Dialects](#1.2)**: Complete list of language tags and dialect tokens.
*   **System Architecture**: Deep dives into **[RedAE: Audio Autoencoder](#2.1)**, the **[LLM Backbone: Autoregressive Generation](#2.2)**, and the **[DiT: Diffusion Transformer Decoder](#2.3)**.
*   **[CAM++ Speaker Embedding](#3)**: Details on the speaker verification model used for cloning.
*   **[Public API: Core Pipeline](#4)**: Technical reference for the `FireRedTTS3` and `FireRedTTS3Instruct` classes.
*   **[Text Frontend Pipeline](#5)**: Detailed explanation of text cleaning, segmentation, and normalization.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .gitignore
- requirements.txt

</details>



This page provides a comprehensive guide for setting up the **FireRedTTS3** environment, installing necessary dependencies, configuring the Large Language Model (LLM) based Text Normalization (TN) system, and preparing the directory structure for pretrained models.

FireRedTTS3 relies on a multimodal pipeline combining a Qwen3-based autoregressive backbone with a Diffusion Transformer (DiT) and the RedAE audio autoencoder. Proper environment configuration is essential for leveraging the full capabilities of both the **Base** (zero-shot cloning) and **Instruct** (voice design and editing) models.

## 1. Environment Requirements

FireRedTTS3 requires a modern Python environment with specific versions of PyTorch and hardware-accelerated attention mechanisms.

### Python Dependencies
The system utilizes `flash_attn` for efficient transformer operations and `transformers` for the LLM backbone. Text processing is handled by `wetext` (rule-based normalization) and `fasttext` (language identification).

| Package | Version | Purpose |
| :--- | :--- | :--- |
| `torch` | `2.8.0` | Core tensor operations and neural network backend. |
| `torchaudio` | `2.8.0` | Audio I/O and resampling. |
| `flash_attn` | `2.8.3` | High-performance attention for DiT and LLM blocks. |
| `transformers`| `5.6.2` | Tokenization and model configuration management. |
| `wetext` | `*` | Rule-based text normalization for CJK/English. |
| `fasttext` | `*` | Automatic language detection for the frontend. |
| `faster-whisper`| `*` | Speech-to-text for semantic editing tasks. |

Sources: `[requirements.txt:1-11]()`

### Hardware Requirements
Due to the use of `flash_attn==2.8.3`, an NVIDIA GPU with architecture **Ampere** (e.g., A100, RTX 3090) or newer is required.

---

## 2. Pretrained Models Layout

The codebase expects a specific directory structure for loading model checkpoints. By default, these should be placed in the `pretrained_models/` directory, which is excluded from version control via `.gitignore`.

### Directory Structure
Ensure your local workspace follows this layout:
```text
FireRedTTS3/
├── pretrained_models/
│   ├── fireredtts3_base/
│   │   ├── config.json
│   │   └── model.safetensors
│   ├── fireredtts3_instruct/
│   │   ├── config.json
│   │   └── model.safetensors
│   ├── redae/
│   │   └── redae.bin
│   └── campplus/
│       └── campplus.bin
├── data/
├── assets/
└── .env
```

Sources: `[.gitignore:12-17]()`

---

## 3. Configuration (.env)

FireRedTTS3 uses an LLM-based Text Normalization (TN) pipeline to convert raw text (e.g., numbers, abbreviations) into spoken forms. This requires access to an external LLM API.

### Setting up the Environment File
1. Copy the example file: `cp .env.example .env`.
2. Edit `.env` to include your API credentials.

### Configuration Parameters
The `LLM_TN` system supports specific logic for suppressing Chain-of-Thought (CoT) tokens based on the model name to ensure the output is clean JSON for the frontend.

| Variable | Description | Example / Recommendation |
| :--- | :--- | :--- |
| `LLM_TN_API_URL` | Endpoint for OpenAI-compatible chat completions. | `https://api.provider.com/v1/chat/completions` |
| `LLM_TN_API_KEY` | Your API authentication key. | `sk-xxxx...` |
| `LLM_TN_MODEL` | The model used for text normalization. | `deepseek-v4-flash` or `qwen3-30b-a3b` |

### CoT Suppression Logic
The system automatically detects the model provider from the `LLM_TN_MODEL` string:
- **DeepSeek**: If the name contains `deepseek`, it sends `"thinking": {"type": "disabled"}` in the request.
- **Qwen**: If the name contains `qwen`, it sends `"chat_template_kwargs": {"enable_thinking": False}`.

Sources: `[.env.example:1-11]()`

---

## 4. System Initialization Flow

The following diagram illustrates the relationship between the configuration files, the environment setup, and the core classes `FireRedTTS3` and `FireRedTTS3Instruct`.

### Initialization Sequence Diagram
"This diagram shows how the environment variables and local files are consumed by the system core."

```mermaid
sequenceDiagram
    participant U as User
    participant E as .env File
    participant C as fireredtts3.core
    participant F as TextFrontendMixin
    participant M as Pretrained Models

    U->>E: Configure API Keys & Model Path
    U->>C: Instantiate FireRedTTS3 / FireRedTTS3Instruct
    C->>E: Load LLM_TN_API_URL via dotenv
    C->>M: Load RedAE, CAMP++, and Backbone weights
    C->>F: Initialize TextNormalizer with LLM_TN_MODEL
    F->>F: Load locale templates from utils/llm_tn/templates/
    C-->>U: System Ready for Synthesis
```

Sources: `[.env.example:4-11]()`, `[.gitignore:13-17]()`

---

## 5. Running Your First Synthesis

Once the environment is configured and models are downloaded, you can perform zero-shot synthesis using the `FireRedTTS3` class (Base model).

### Component Association Diagram
"This diagram bridges the conceptual setup to the specific code entities involved in the first run."

```mermaid
graph TD
    subgraph "Configuration Space"
        ENV[".env"] -->|Provides| API["LLM_TN_API_KEY"]
        REQ["requirements.txt"] -->|Installs| PKG["flash_attn / torch"]
    end

    subgraph "Code Entity Space"
        API -->|Used by| TN["TextNormalizer"]
        PKG -->|Used by| DIT["DiTBlock"]
        
        BASE["FireRedTTS3 (Base)"]
        INST["FireRedTTS3Instruct"]
        
        TN -->|Part of| BASE
        TN -->|Part of| INST
        
        DIT -->|Backbone of| BASE
        DIT -->|Backbone of| INST
    end

    subgraph "Data Space"
        DIR["pretrained_models/"] -->|Loaded by| BASE
        DIR -->|Loaded by| INST
    end
```

### Basic Usage Example
```python
from fireredtts3.core import FireRedTTS3

# 1. Initialize the model (automatically loads from pretrained_models/)
model = FireRedTTS3(model_path="pretrained_models/fireredtts3_base")

# 2. Run synthesis
# The generate method handles text normalization, voice cloning, and DiT sampling
audio = model.generate(
    text="Hello, this is a test of FireRedTTS3.",
    prompt_audio="path/to/reference.wav",
    language="en-US"
)
```

Sources: `[requirements.txt:4-5]()`, `[.env.example:5-6]()`, `[.gitignore:13-13]()`

---

# Page: Supported Languages and Dialects

# Supported Languages and Dialects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- fireredtts3/utils/text_tokenizer.py

</details>



FireRedTTS3 provides a robust multilingual and multi-dialect synthesis framework, supporting 24 distinct languages and 21 Chinese dialects. The system utilizes a specialized tokenization strategy to inject language and dialect information into the LLM backbone, ensuring high-quality zero-shot voice cloning and consistent prosody across diverse linguistic contexts [README.md:38-47]().

## Supported Languages

The system supports 24 global languages. These are represented in the codebase via the `MULTI_LANG_TAGS` list [fireredtts3/utils/text_tokenizer.py:5-14]().

| Language | Token Tag | Language | Token Tag |
| :--- | :--- | :--- | :--- |
| Arabic | `<|Arabic|>` | Japanese | `<|Japanese|>` |
| Cantonese | `<|Cantonese|>` | Korean | `<|Korean|>` |
| Chinese | `<|Chinese|>` | Polish | `<|Polish|>` |
| Czech | `<|Czech|>` | Portuguese | `<|Portuguese|>` |
| Dutch | `<|Dutch|>` | Romanian | `<|Romanian|>` |
| English | `<|English|>` | Russian | `<|Russian|>` |
| Finnish | `<|Finnish|>` | Spanish | `<|Spanish|>` |
| French | `<|French|>` | Thai | `<|Thai|>` |
| German | `<|German|>` | Turkish | `<|Turkish|>` |
| Greek | `<|Greek|>` | Ukrainian | `<|Ukrainian|>` |
| Hindi | `<|Hindi|>` | Vietnamese | `<|Vietnamese|>` |
| Indonesian | `<|Indonesian|>` | Italian | `<|Italian|>` |

**Sources:** [README.md:44-45](), [fireredtts3/utils/text_tokenizer.py:5-14]()

## Supported Chinese Dialects

FireRedTTS3-Base excels in zero-shot cloning for major Chinese dialect groups, supporting 21 specific regional variations [README.md:46-47](). These are managed via the `MULTI_DIALECT_TAGS` list [fireredtts3/utils/text_tokenizer.py:16-24]().

| Dialect | Token Tag | Dialect | Token Tag |
| :--- | :--- | :--- | :--- |
| Anhui | `<|ZH_Anhui|>` | Ningxia | `<|ZH_Ningxia|>` |
| Fujian | `<|ZH_Fujian|>` | Shaanxi | `<|ZH_Shaanxi|>` |
| Gansu | `<|ZH_Gansu|>` | Shandong | `<|ZH_Shandong|>` |
| Guizhou | `<|ZH_Guizhou|>` | Shanghai | `<|ZH_Shanghai|>` |
| Hebei | `<|ZH_Hebei|>` | Shanxi | `<|ZH_Shanxi|>` |
| Henan | `<|ZH_Henan|>` | Sichuan | `<|ZH_Sichuan|>` |
| Hubei | `<|ZH_Hubei|>` | Tianjin | `<|ZH_Tianjin|>` |
| Hunan | `<|ZH_Hunan|>` | Wenzhou | `<|ZH_Wenzhou|>` |
| Jiangxi | `<|ZH_Jiangxi|>` | Wu | `<|ZH_Wu|>` |
| Liaoning | `<|ZH_Liaoning|>` | Yunnan | `<|ZH_Yunnan|>` |
| Minnan | `<|ZH_Minnan|>` | | |

**Sources:** [README.md:155-160](), [fireredtts3/utils/text_tokenizer.py:16-24]()

## Automatic Language Detection

If the `language` parameter is not explicitly provided during the `generate()` call, the system defaults to automatic detection [README.md:132]().

### FastText Implementation
The frontend uses Meta's `FastText` (specifically the `lid.176.ftz` model) to identify the language of the input text [README.md:93-97](). This detection occurs within the `TextFrontendMixin` during the `_apply_frontend` stage of the synthesis pipeline.

### Language Tagging Data Flow
The following diagram illustrates how natural language text is transformed into a tagged token sequence for the `FireRedTTS3BaseCore` or `FireRedTTS3InstructCore` backbones.

**Text to Tagged Token Space Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["Raw Text String"]
        RefAudio["Reference Audio"]
    end

    subgraph "Frontend Logic (TextFrontendMixin)"
        LID["FastText (lid.176.ftz)"]
        TN["TextNormalizer (LLM or WeText)"]
        TagSelect["Language/Dialect Tag Selection"]
    end

    subgraph "Code Entity Space"
        Tokenizer["load_text_tokenizer"]
        LangTags["MULTI_LANG_TAGS"]
        DialectTags["MULTI_DIALECT_TAGS"]
        Backbone["LLM Backbone (Qwen3)"]
    end

    InputText --> LID
    LID --> TagSelect
    TagSelect -->|Match| LangTags
    TagSelect -->|Match| DialectTags
    InputText --> TN
    TN --> Tokenizer
    LangTags --> Tokenizer
    DialectTags --> Tokenizer
    Tokenizer -->|Encoded Prompt| Backbone
```

**Sources:** [README.md:93-101](), [fireredtts3/utils/text_tokenizer.py:27-31](), [fireredtts3/core.py:126-130]()

## Implementation Details

### Tokenizer Extension
The `load_text_tokenizer` function extends the base `AutoTokenizer` (Qwen-based) by adding the multilingual and multi-dialect tags as special tokens [fireredtts3/utils/text_tokenizer.py:27-33](). This ensures that the LLM backbone treats these tags as atomic semantic indicators rather than sub-word units.

### Usage in Synthesis
During synthesis, the selected language or dialect tag is prepended to the text sequence within the `ChatML` prompt structure. This conditions the model to generate speech latents consistent with the target language's phonology and prosody.

**Synthesis Data Flow**
```mermaid
sequenceDiagram
    participant U as User API (FireRedTTS3)
    participant F as TextFrontendMixin
    participant T as Tokenizer (fireredtts3/utils/text_tokenizer.py)
    participant B as LLM Backbone

    U->>F: generate(text, language=None)
    alt language is None
        F->>F: detect_language(FastText)
    end
    F->>F: normalize_text(do_tn=True)
    F->>T: encode(normalized_text + lang_tag)
    T->>B: Input IDs (including MULTI_LANG_TAGS)
    B->>B: Autoregressive Latent Generation
```

**Sources:** [fireredtts3/utils/text_tokenizer.py:5-24](), [README.md:117-145](), [fireredtts3/core.py:137-144]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/fireredtts3_arch.png
- fireredtts3/llm/fireredtts3_base.py

</details>



The FireRedTTS3 system is built on a modular pipeline that bridges natural language processing and high-fidelity audio synthesis. It utilizes a large-scale Autoregressive (AR) LLM backbone to model the temporal structure of speech, a Diffusion Transformer (DiT) for fine-grained acoustic detail via flow-matching, and the RedAE neural vocoder for waveform reconstruction.

## Pipeline Overview

The synthesis process follows a multi-stage flow from raw text to 24kHz audio. Text is first normalized and tokenized, then combined with a speaker embedding and audio prompt. This multimodal prefix is processed by the LLM backbone to generate patch-level hidden states, which condition the DiT to produce audio latents. Finally, these latents are decoded into the output waveform.

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level system components map to specific classes and modules within the codebase.

**FireRedTTS3 Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Text Input"]
        B["Speaker Reference"]
        C["Audio Prompt"]
        D["Synthesized Audio"]
    end

    subgraph "Code Entity Space"
        E["TextNormalizer"]
        F["CamppEmbedding"]
        G["RedAE.encode"]
        H["FireRedTTS3BaseCore / FireRedTTS3InstructCore"]
        I["DiT"]
        J["RedAE.decode"]
    end

    A --> E
    B --> F
    C --> G
    E --> H
    F --> H
    G --> H
    H --> I
    I --> J
    J --> D
```
**Sources:**
- `fireredtts3/llm/fireredtts3_base.py:92-135` ()
- `fireredtts3/llm/fireredtts3_instruct.py:100-143` ()
- `fireredtts3/core.py:112-140` ()

---

## Major Subsystems

FireRedTTS3 is divided into three primary subsystems that handle representation, sequence modeling, and acoustic refinement.

### 1. RedAE: Audio Autoencoder
RedAE (Red Audio Encoder) serves as the neural codec for the system. It compresses 24kHz audio into 64-dimensional latent representations at a frame rate of 25Hz. Unlike traditional vocoders, RedAE uses a transformer-based architecture (Qwen3 blocks) and an `ISTFTHead` for high-quality reconstruction.

For details, see [RedAE: Audio Autoencoder](#2.1).

**Sources:**
- `fireredtts3/redae/redae.py:228-265` ()
- `fireredtts3/llm/fireredtts3_base.py:11-11` ()

### 2. LLM Backbone: Autoregressive Generation
The core of the system is a 1.7B parameter Qwen3-based transformer. It operates on "patches"—groups of audio frames—to maintain computational efficiency. The backbone takes text tokens, speaker embeddings (from CAM++), and prompt latents to predict the next audio patch's hidden state. It also includes a `stop_head` to determine when synthesis is complete.

For details, see [LLM Backbone: Autoregressive Generation](#2.2).

**Sources:**
- `fireredtts3/llm/fireredtts3_base.py:102-103` ()
- `fireredtts3/llm/fireredtts3_base.py:128-128` ()
- `fireredtts3/llm/fireredtts3_base.py:144-154` ()

### 3. DiT: Diffusion Transformer Decoder
While the LLM backbone handles the "what" and "when" of speech, the DiT handles the "how." It uses flow-matching to denoise audio latent patches. Conditioned on the LLM's hidden states and speaker identity, the DiT iteratively refines noise into clean RedAE latents. It utilizes `AdaLN` (Adaptive Layer Norm) for conditioning and `ConvBlock` for temporal inductive bias.

For details, see [DiT: Diffusion Transformer Decoder](#2.3).

**Sources:**
- `fireredtts3/llm/dit.py:143-176` ()
- `fireredtts3/llm/fireredtts3_base.py:119-126` ()
- `fireredtts3/llm/fireredtts3_base.py:156-189` ()

---

## Data Flow Architecture

The following diagram tracks the transformation of data through the internal modules of the `FireRedTTS3BaseCore` class.

**System Data Flow**
```mermaid
sequenceDiagram
    participant FE as "Text Frontend"
    participant CAM as "CAM++ (CamppEmbedding)"
    participant PE as "PatchEncoder"
    participant LLM as "Backbone LLM (Qwen3)"
    participant DIT as "DiT (Flow Matching)"
    participant RAE as "RedAE Decoder"

    FE->>LLM: Text Tokens
    CAM->>LLM: Speaker Embedding (512-dim)
    RAE->>PE: Prompt Latents (RedAE frames)
    PE->>LLM: Patch Embeddings
    
    loop Autoregressive Loop
        LLM->>LLM: Generate Hidden State (last_hidden_state)
        LLM->>DIT: Condition Vector (backbone_cond)
        DIT->>DIT: ODE Solver (Flow Step)
        DIT->>RAE: Denoised Latent Patch
    end

    RAE->>RAE: ISTFT Reconstruction
    RAE->>Output: 24kHz Waveform
```

### Key Interfaces
- **`FireRedTTS3BaseCore.generate`**: The main entry point for the model backbone, orchestrating the AR loop and flow-matching steps [fireredtts3/llm/fireredtts3_base.py:193-210]().
- **`PatchEncoder`**: Compresses RedAE latents into tokens suitable for the LLM [fireredtts3/llm/patch_encoder.py:65]().
- **`RotaryEmbedding`**: Applied across the LLM and DiT to maintain relative positional information [fireredtts3/llm/patch_encoder.py:10-50]().

**Sources:**
- `fireredtts3/llm/fireredtts3_base.py:108-116` ()
- `fireredtts3/llm/fireredtts3_base.py:144-154` ()
- `fireredtts3/llm/fireredtts3_base.py:193-210` ()
- `fireredtts3/llm/patch_encoder.py:90-110` ()

---

# Page: RedAE: Audio Autoencoder

# RedAE: Audio Autoencoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/redae/redae.py

</details>



RedAE (Red Audio Encoder) is a high-fidelity neural audio codec designed to compress 24kHz audio into low-dimensional latent representations for efficient processing by the FireRedTTS3 LLM backbone. It utilizes a transformer-based architecture derived from Qwen3 to perform temporal compression, achieving a 25Hz latent frame rate (a 960x compression factor) while maintaining reconstruction quality through an Inverse Short-Time Fourier Transform (ISTFT) head.

### Core Architecture Overview

RedAE consists of a deep Transformer encoder that patchifies raw waveforms and a corresponding decoder that maps latents back to the spectral domain.

| Component | Description |
| :--- | :--- |
| **Input Audio** | 24kHz mono waveform. |
| **Patchification** | Groups raw samples into initial patches of 480 samples (50Hz). |
| **Encoder Backbone** | 24-layer Qwen3-based Transformer blocks. |
| **Downsampling** | CLS-token based aggregation reducing 50Hz to 25Hz. |
| **Latent Space** | 64-dimensional vectors at 25Hz. |
| **Decoder** | Qwen3-based blocks followed by an ISTFT reconstruction head. |

Sources: `fireredtts3/redae/redae.py:81-102` (), `fireredtts3/redae/redae.py:233-255` ()

---

### Encoder: Waveform to Latents

The `RedAEAudioEncoder` class handles the transformation of raw audio into compressed latents. The process follows a "Patch-Transform-Downsample" pipeline.

#### 1. Patchification and Input Projection
The encoder first unfolds the input audio into non-overlapping patches using a `audio_patch_size` of 480 [fireredtts3/redae/redae.py:87](). With a 24kHz sample rate, this initial step creates a sequence at 50Hz. These patches are projected into the Transformer's `hidden_size` (896) via `self.in_proj`, a two-layer MLP [fireredtts3/redae/redae.py:108-111]().

#### 2. Transformer Backbone
The core processing is performed by `self.qwen3`, a `Qwen3Model` configured with 24 hidden layers and Flash Attention 2 [fireredtts3/redae/redae.py:112-124](). It utilizes a sliding window attention mechanism (`sliding_window=64`) to maintain temporal local context while scaling to long sequences [fireredtts3/redae/redae.py:97-98]().

#### 3. CLS-Token Downsampling
To reach the final 25Hz latent rate, the encoder uses the `Qwen3ClsDownsample` module [fireredtts3/redae/redae.py:126-136](). This module:
1. Reshapes the 50Hz sequence into groups of 2 (defined by `extra_downsample_rate`).
2. Appends a learnable `[CLS]` token to each group [fireredtts3/redae/redae.py:66-67]().
3. Passes the groups through a 4-layer Transformer.
4. Extracts the final hidden state of the `[CLS]` token as the representative latent for that time step [fireredtts3/redae/redae.py:72]().

#### RedAE Encoder Data Flow
```mermaid
graph TD
    subgraph "Encoder Space"
        A["audio (b, t)"] --> B["unfold(480)"]
        B --> C["in_proj (Linear)"]
        C --> D["Qwen3Model (24 Layers)"]
        D --> E["Qwen3ClsDownsample"]
        E --> F["out_proj (Linear)"]
        F --> G["latents (b, t//960, 64)"]
    end

    subgraph "Code Entities"
        B -- "audio.unfold" --> B_CODE["redae.py:162"]
        D -- "self.qwen3" --> D_CODE["redae.py:124"]
        E -- "Qwen3ClsDownsample" --> E_CODE["redae.py:12"]
    end
```
Sources: `fireredtts3/redae/redae.py:12-78` (), `fireredtts3/redae/redae.py:161-178` ()

---

### Decoder: Latents to Waveform

The `RedAEAudioDecoder` reverses the encoding process, but instead of direct waveform regression, it predicts magnitude and phase components for ISTFT reconstruction.

#### 1. Latent Upsampling
The decoder receives 64-dimensional latents and projects them back to the transformer `hidden_size`. It uses `Qwen3ClsUpsample` to double the temporal resolution from 25Hz back to 50Hz by repeating the latents and applying a transformer block [fireredtts3/redae/redae.py:260-264]().

#### 2. ISTFT Reconstruction Head
The final reconstruction is performed by the `ISTFTHead` [fireredtts3/redae/redae.py:285](). 
- **Linear Projections**: The transformer output is projected into two branches: `real_proj` and `imag_proj` [fireredtts3/redae/redae.py:214-217]().
- **Spectral Mapping**: These projections correspond to the real and imaginary parts of a Short-Time Fourier Transform.
- **ISTFT Operation**: The `ISTFT` module [fireredtts3/redae/redae.py:182]() applies the Inverse STFT using a Hann window to produce the final 24kHz waveform.

#### RedAE Decoder Interface
```mermaid
graph LR
    subgraph "Decoder Pipeline"
        L["Latents (b, t', 64)"] --> U["Qwen3ClsUpsample"]
        U --> B["Qwen3Model (24 Layers)"]
        B --> H["ISTFTHead"]
        H --> W["Waveform (b, t)"]
    end

    subgraph "Class Mapping"
        U -- "upsample" --> U_CLASS["Qwen3ClsUpsample"]
        H -- "head" --> H_CLASS["ISTFTHead"]
        W -- "istft" --> I_CLASS["ISTFT"]
    end
```
Sources: `fireredtts3/redae/redae.py:206-231` (), `fireredtts3/redae/redae.py:257-287` ()

---

### Configuration and Hyperparameters

The RedAE system is configured via `RedAEConfig`, which inherits from `PretrainedConfig` [fireredtts3/redae/redae.py:317]().

| Parameter | Value | Impact |
| :--- | :--- | :--- |
| `audio_sample_rate` | 24000 | Native processing frequency. |
| `audio_patch_size` | 480 | Determines the base temporal resolution (50Hz). |
| `extra_downsample_rate` | 2 | Final compression to 25Hz. |
| `latent_dim` | 64 | Size of the bottleneck representation. |
| `hidden_size` | 896 | Width of the Transformer blocks. |
| `num_hidden_layers` | 24 | Depth of the encoder/decoder backbones. |

Sources: `fireredtts3/redae/redae.py:317-365` ()

### Key Methods

#### `RedAE.encode(audio)`
Takes a waveform tensor of shape `(b, t)` and returns latents of shape `(b, t//960, 64)`. It ensures the input length is a multiple of the total downsample rate (960) [fireredtts3/redae/redae.py:408-417]().

#### `RedAE.decode(latents)`
Takes latents and reconstructs the waveform. It internally handles the upsampling and ISTFT reconstruction [fireredtts3/redae/redae.py:419-423]().

Sources: `fireredtts3/redae/redae.py:408-423` ()

---

# Page: LLM Backbone: Autoregressive Generation

# LLM Backbone: Autoregressive Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/llm/fireredtts3_base.py
- fireredtts3/llm/fireredtts3_instruct.py

</details>



The FireRedTTS3 system utilizes a Qwen3-based transformer backbone to perform autoregressive (AR) generation of audio latent representations. Unlike traditional TTS models that generate discrete tokens, this backbone generates patch-level hidden states that condition a Diffusion Transformer (DiT) for continuous latent synthesis. The architecture is implemented in two variants: `FireRedTTS3BaseCore` for zero-shot cloning and `FireRedTTS3InstructCore` for instruction-driven tasks.

## Core Architecture Overview

The backbone is built upon a 1.7B parameter Qwen3 model, configured with 28 layers and a hidden size of 2048 [fireredtts3/llm/fireredtts3_base.py:20-50](). It serves as the multimodal bridge, processing text tokens and audio prompts to predict the next sequence of audio patches.

### System Entity Mapping
The following diagram illustrates how high-level architectural components map to specific classes and methods within the codebase.

**Backbone Data Flow and Entity Mapping**
```mermaid
graph TD
    subgraph "Input Processing"
        A["Text Tokens"] --> B["backbone_llm.wte"]
        C["Speaker Embedding (CAM++)"] --> D["spk_proj_llm (Linear)"]
        E["Audio Prompt (RedAE Latents)"] --> F["patch_encoder (PatchEncoder)"]
    end

    subgraph "LLM Backbone (Qwen3)"
        B & D & F --> G["_backbone_one_step"]
        G --> H["backbone_llm (Qwen3Model/ForCausalLM)"]
        H --> I["Hidden States (2048-dim)"]
    end

    subgraph "Output Heads"
        I --> J["dit_head (Linear)"]
        I --> K["stop_head (Linear)"]
        J --> L["DiT Conditioning"]
        K --> M["Stop Prediction"]
    end

    style H stroke-width:4px
```
Sources: [fireredtts3/llm/fireredtts3_base.py:101-128](), [fireredtts3/llm/fireredtts3_instruct.py:103-127]()

## Autoregressive Generation Loop

The generation process follows a standard AR loop but operates on **patches** rather than individual frames. In FireRedTTS3, one LLM token corresponds to one audio patch (typically 4 frames of RedAE latents) [fireredtts3/llm/fireredtts3_base.py:131-133]().

### The Generation Step
1.  **Prefix Construction**: The model concatenates text embeddings, projected speaker embeddings (in Base), and prompt audio patches processed by the `PatchEncoder` [fireredtts3/llm/fireredtts3_base.py:204-225]().
2.  **Backbone Forward**: The `_backbone_one_step` function passes the current embeddings through the Qwen3 layers, utilizing `past_key_values` for KV-caching to maintain O(1) per-step complexity [fireredtts3/llm/fireredtts3_base.py:143-153]().
3.  **Conditioning and Denoising**: The resulting hidden state is projected via `dit_head` and passed to the `_flow_one_step` method. This method runs a flow-matching ODE solver to denoise a new patch of audio latents [fireredtts3/llm/fireredtts3_base.py:156-189]().
4.  **Termination**: The `stop_head` predicts a scalar value. Generation terminates when this value exceeds a `stop_threshold` (typically 0.5) [fireredtts3/llm/fireredtts3_base.py:255-257]().

### Data Flow Diagram
The diagram below details the internal logic of the `generate` method, specifically how the LLM hidden states interact with the DiT.

**AR Loop Internal Logic**
```mermaid
sequenceDiagram
    participant LLM as backbone_llm
    participant SH as stop_head
    participant DH as dit_head
    participant DiT as dit (_flow_one_step)
    participant PE as patch_encoder

    Note over LLM: Start AR Loop
    loop until stop_head > threshold
        LLM->>SH: hidden_state
        SH-->>LLM: stop_val
        LLM->>DH: hidden_state
        DH->>DiT: backbone_cond
        DiT->>DiT: Flow-matching ODE (t_span)
        DiT-->>PE: Generated Latent Patch
        PE->>LLM: Next Input Embedding
    end
```
Sources: [fireredtts3/llm/fireredtts3_base.py:242-263](), [fireredtts3/llm/fireredtts3_instruct.py:246-270]()

## Model Variants

### FireRedTTS3BaseCore
The Base model is optimized for zero-shot cloning. It explicitly projects a 512-dimensional speaker embedding from the CAM++ model into the LLM's hidden space using `spk_proj_llm` [fireredtts3/llm/fireredtts3_base.py:105]().

| Feature | Implementation |
| :--- | :--- |
| **Speaker Input** | Explicit `spk_emb` (512-d) |
| **Backbone Class** | `Qwen3Model` [fireredtts3/llm/fireredtts3_base.py:103]() |
| **Prompting** | `prompt_latents` + `text_tokens` |

### FireRedTTS3InstructCore
The Instruct model supports complex tasks like voice design and semantic editing. It treats audio as a first-class modality within a ChatML structure.

| Feature | Implementation |
| :--- | :--- |
| **Speaker Input** | Implicit (via audio prompts in ChatML) |
| **Backbone Class** | `Qwen3ForCausalLM` [fireredtts3/llm/fireredtts3_instruct.py:105]() |
| **Prompting** | `latents_in` + `text_tokens` (formatted as ChatML) |

In `FireRedTTS3InstructCore`, the `generate` method can also produce text tokens (e.g., for Chain-of-Thought reasoning in voice design) before switching to audio generation [fireredtts3/llm/fireredtts3_instruct.py:214-239]().

## Implementation Details

### Stop Condition
The `stop_head` is a simple linear layer:
`self.stop_head = torch.nn.Linear(self.backbone_llm_config.hidden_size, 1)` [fireredtts3/llm/fireredtts3_base.py:128]().
During inference, the sigmoid of this output is checked against the `stop_threshold`.

### Patch History
To maintain temporal consistency, the DiT receives not just the current conditioning from the LLM, but also a history of previous latent patches. The `history_length` is defined as `num_history_patches * patch_size` [fireredtts3/llm/fireredtts3_base.py:133](). This history is concatenated with the noise `x0` before the flow-matching process [fireredtts3/llm/fireredtts3_base.py:167]().

Sources:
- [fireredtts3/llm/fireredtts3_base.py:92-270]()
- [fireredtts3/llm/fireredtts3_instruct.py:94-280]()
- [fireredtts3/llm/patch_encoder.py:1-65]()

---

# Page: DiT: Diffusion Transformer Decoder

# DiT: Diffusion Transformer Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/llm/dit.py
- fireredtts3/llm/modules.py

</details>



The Diffusion Transformer (DiT) in FireRedTTS3 acts as the generative decoder that transforms abstract hidden states from the LLM backbone into high-fidelity audio latent patches. It utilizes a flow-matching framework to denoise Gaussian noise into structured latents, conditioned on the LLM's temporal hidden states.

### Core Architecture

The `DiT` class [fireredtts3/llm/dit.py:152-164]() implements a transformer-based diffusion model. Unlike standard transformers, it is non-autoregressive and processes the entire sequence of audio patches in parallel during each diffusion step.

#### Component Interaction Diagram
The following diagram maps the logical flow of the DiT system to the specific code entities responsible for each transformation.

```mermaid
graph TD
    subgraph "Input Space"
        XT["x_t (Noised Latents)"]
        LLM_H["LLM Hidden States"]
        TIME["Timestep t"]
    end

    subgraph "DiT: Diffusion Transformer Decoder"
        IN_PROJ["in_proj (nn.Linear)"]
        T_EMB["t_embedder (TimestepEmbedder)"]
        ROPE["rotary_embed (RotaryEmbedding)"]
        
        subgraph "Transformer Backbone"
            BLOCK1["DiTBlock 0"]
            BLOCKN["DiTBlock 27"]
        end
        
        FINAL["final_layer (FinalLayer)"]
    end

    XT & LLM_H --> IN_PROJ
    TIME --> T_EMB
    IN_PROJ --> BLOCK1
    T_EMB -- "c (AdaLN)" --> BLOCK1
    ROPE -- "pos_emb" --> BLOCK1
    BLOCK1 --> BLOCKN
    BLOCKN --> FINAL
    T_EMB -- "c (AdaLN)" --> FINAL
    FINAL --> V_PRED["Velocity Prediction (v)"]

    style DiT fill:transparent,stroke-dasharray: 5 5
```
**Sources:** [fireredtts3/llm/dit.py:152-194](), [fireredtts3/llm/modules.py:26-40]()

---

### DiTBlock and AdaLN Modulation

The `DiTBlock` [fireredtts3/llm/dit.py:90-119]() is the fundamental unit of the decoder. It extends the standard transformer block with **Adaptive Layer Normalization (AdaLN)**, which modulates the features based on the diffusion timestep $t$.

#### Adaptive Modulation Mechanism
For each block, the time embedding $c$ is projected into 9 modulation parameters (shift, scale, and gate for MSA, Conv, and MLP layers) [fireredtts3/llm/dit.py:129-133]().

| Target Layer | Parameters | Implementation |
| :--- | :--- | :--- |
| **Attention (MSA)** | `shift_msa`, `scale_msa`, `gate_msa` | `modulate(norm1(x))` then `gate * attn` [fireredtts3/llm/dit.py:135-139]() |
| **ConvBlock** | `shift_conv`, `scale_conv`, `gate_conv` | `modulate(norm2(x))` then `gate * conv` [fireredtts3/llm/dit.py:141-144]() |
| **FeedForward (MLP)** | `shift_mlp`, `scale_mlp`, `gate_mlp` | `modulate(norm3(x))` then `gate * mlp` [fireredtts3/llm/dit.py:146-148]() |

The `modulate` function applies the affine transformation: $x \cdot (1 + \text{scale}) + \text{shift}$ [fireredtts3/llm/dit.py:66-67]().

**Sources:** [fireredtts3/llm/dit.py:66-67](), [fireredtts3/llm/dit.py:90-149]()

---

### ConvBlock for Temporal Inductive Bias

Unique to this DiT implementation is the inclusion of a `ConvBlock` [fireredtts3/llm/dit.py:25-50]() within every transformer layer. This provides a local temporal inductive bias that helps the model maintain audio continuity and smoothness.

*   **Structure**: It consists of two 1D convolutional layers with `Mish` activation [fireredtts3/llm/dit.py:36-50]().
*   **Inductive Bias**: By using a kernel size of 3 and padding, it allows each patch to communicate with its immediate neighbors in the temporal dimension, complementing the global communication of the `Attention` layer [fireredtts3/llm/dit.py:110]().
*   **Data Flow**: The block transposes the input from `(B, T, C)` to `(B, C, T)` for convolution and back again [fireredtts3/llm/dit.py:59-61]().

**Sources:** [fireredtts3/llm/dit.py:25-64](), [fireredtts3/llm/dit.py:110]()

---

### Flow-Matching and FinalLayer

FireRedTTS3 uses **Flow-Matching** rather than traditional DDPM/DDIM. The model is trained to predict the velocity vector field $v$ that transforms the source distribution (noise) to the target distribution (audio latents).

#### The FinalLayer
The `FinalLayer` [fireredtts3/llm/dit.py:70-87]() performs the last projection to the output latent dimension.
1.  It computes final AdaLN modulation parameters from the time embedding [fireredtts3/llm/dit.py:84]().
2.  It applies `LayerNorm` followed by the affine `modulate` operation [fireredtts3/llm/dit.py:85]().
3.  A linear projection maps the hidden size back to the audio latent `out_channels` [fireredtts3/llm/dit.py:86]().

#### Data Flow Entity Mapping
This diagram tracks how tensors are transformed within the DiT module during a single inference step.

```mermaid
sequenceDiagram
    participant X as x_t (Noised Patches)
    participant T as Timestep t
    participant TE as TimestepEmbedder
    participant DB as DiTBlock (x28)
    participant FL as FinalLayer

    T->>TE: raw float t
    TE->>TE: SinusPositionEmbedding
    TE->>TE: Linear -> SiLU -> Linear
    TE->>DB: time_hidden (c)
    TE->>FL: time_hidden (c)

    X->>DB: hidden_states
    Note over DB: AdaLN Modulation (shift, scale, gate)
    Note over DB: RMSNorm -> Attention -> RoPE
    Note over DB: RMSNorm -> ConvBlock (1D Conv)
    Note over DB: RMSNorm -> FeedForward (GELU)
    DB->>FL: processed hidden_states
    
    FL->>FL: AdaLN Modulation
    FL->>FL: Linear Projection
    FL-->>X: predicted velocity (v)
```
**Sources:** [fireredtts3/llm/dit.py:70-87](), [fireredtts3/llm/dit.py:152-194](), [fireredtts3/llm/modules.py:26-40]()

---

### Supporting Modules

#### TimestepEmbedder
The `TimestepEmbedder` [fireredtts3/llm/modules.py:26-40]() converts a scalar timestep into a high-dimensional vector. It uses `SinusPositionEmbedding` [fireredtts3/llm/modules.py:11-23]() to generate frequency-based features, which are then processed by a two-layer MLP with `SiLU` activation.

#### Rotary Embedding (RoPE)
Global relative positional information is injected into the `Attention` mechanism via `RotaryEmbedding` [fireredtts3/llm/dit.py:170](). The `Attention` class applies these embeddings to the Query and Key tensors using `apply_rotary_pos_emb` [fireredtts3/llm/modules.py:125-129]().

#### RMSNorm
The model uses `RMSNorm` [fireredtts3/llm/modules.py:43-62]() for stabilization. The implementation includes an optimization to use `F.rms_norm` if the PyTorch version is $\ge 2.4$ [fireredtts3/llm/modules.py:48-54]().

**Sources:** [fireredtts3/llm/modules.py:11-143](), [fireredtts3/llm/dit.py:170-175]()

---

# Page: PatchEncoder and Rotary Embeddings

# PatchEncoder and Rotary Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/llm/patch_encoder.py
- fireredtts3/llm/rotary_embedding.py

</details>



The **PatchEncoder** and **Rotary Embedding (RoPE)** modules provide the bridge between high-frequency audio latents and the LLM backbone's token space. The PatchEncoder compresses temporal redundancy in audio latents, while the RoPE implementation ensures precise relative positional information is maintained across the transformer blocks.

## PatchEncoder

The `PatchEncoder` class is responsible for aggregating multiple RedAE latent frames into a single token compatible with the LLM backbone's hidden dimension [fireredtts3/llm/patch_encoder.py:9-21](). This compression is essential for reducing the sequence length handled by the autoregressive LLM.

### Architecture and Data Flow
The encoder operates by treating a fixed-size window of latents (defined by `patch_size`) as a sequence and using a `[CLS]` token to aggregate information across that window [fireredtts3/llm/patch_encoder.py:28, 42-48]().

1.  **Input Projection**: If the input latent dimension does not match the encoder's internal `hidden_size`, a linear projection (`in_proj`) is applied [fireredtts3/llm/patch_encoder.py:34-38]().
2.  **Patchification**: The input sequence of shape `(1, t, c)` is reshaped into `(t//patch_size, patch_size, c)` [fireredtts3/llm/patch_encoder.py:54]().
3.  **CLS Aggregation**: A learnable `cls_tok` is prepended to each patch [fireredtts3/llm/patch_encoder.py:55-56]().
4.  **Transformer Processing**: The patches (now length `1 + patch_size`) are processed through a series of `DiTBlock` layers [fireredtts3/llm/patch_encoder.py:30-32, 59-60]().
5.  **Output Projection**: The processed `[CLS]` token (index 0) is extracted and projected to the target `out_dim` via `FinalLayer` [fireredtts3/llm/patch_encoder.py:39, 61-62]().

### PatchEncoder Internal Structure
The following diagram illustrates the transformation of RedAE latents into LLM-compatible tokens within the `PatchEncoder`.

**Diagram: PatchEncoder Latent Aggregation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputLatents["RedAE Latents (25Hz)"]
    end

    subgraph "Code Entity Space: PatchEncoder"
        PE_IN["inputs_embeds (b, t, c)"]
        PE_PROJ["in_proj (Linear)"]
        PE_RESHAPE["reshape (t//patch_size, patch_size, c)"]
        PE_CLS["cls_tok (Parameter)"]
        PE_CAT["torch.cat"]
        PE_ROPE["RotaryEmbedding"]
        PE_BLOCKS["DiTBlock (depth=8)"]
        PE_FINAL["FinalLayer (out_proj)"]
        PE_OUT["hidden_states (b, t//patch_size, out_dim)"]
        
        PE_IN --> PE_PROJ
        PE_PROJ --> PE_RESHAPE
        PE_RESHAPE --> PE_CAT
        PE_CLS --> PE_CAT
        PE_CAT --> PE_BLOCKS
        PE_ROPE -.-> PE_BLOCKS
        PE_BLOCKS --> PE_FINAL
        PE_FINAL --> PE_OUT
    end

    InputLatents --> PE_IN
```
**Sources:** [fireredtts3/llm/patch_encoder.py:9-64]()

---

## Rotary Positional Embeddings (RoPE)

The implementation uses Rotary Positional Embeddings to inject relative positional information into the self-attention mechanism. The `RotaryEmbedding` class supports NTK-aware scaling to handle longer sequences without performance degradation [fireredtts3/llm/rotary_embedding.py:8-19]().

### RotaryEmbedding Implementation
The `RotaryEmbedding` class calculates frequency components based on a base value (default 10,000) and an optional `interpolation_factor` [fireredtts3/llm/rotary_embedding.py:9-15]().

*   **NTK Scaling**: The base frequency is rescaled using `base_rescale_factor` to allow for sequence length extrapolation [fireredtts3/llm/rotary_embedding.py:20]().
*   **Frequency Generation**: The `forward` method generates the sine and cosine components used for rotation [fireredtts3/llm/rotary_embedding.py:42-50]().
*   **Sequence Length Utility**: `forward_from_seq_len` provides a convenient wrapper to generate embeddings for a specific sequence length starting from zero [fireredtts3/llm/rotary_embedding.py:35-39]().

### Application in Attention
The function `apply_rotary_pos_emb` is the primary interface for applying these embeddings to Query ($Q$) and Key ($K$) tensors within transformer blocks.

*   **Partial RoPE**: It supports partial rotary embeddings (GPT-J style), where only the first `rot_dim` dimensions are rotated, and the remaining dimensions are left untouched [fireredtts3/llm/rotary_embedding.py:71-73]().
*   **Rotation Logic**: The rotation is performed using the `rotate_half` helper function, which swaps and negates halves of the hidden dimension [fireredtts3/llm/rotary_embedding.py:53-57, 72]().

**Diagram: RoPE Application Flow**
```mermaid
graph TD
    subgraph "Attention Mechanism"
        Q_K_Input["Q or K Tensor (b, h, n, d)"]
        Freqs_Input["freqs (b, n, d)"]
    end

    subgraph "Code Entity Space: apply_rotary_pos_emb"
        split["Split: t[..., :rot_dim] & t[..., rot_dim:]"]
        rot_half["rotate_half()"]
        calc["(t * cos) + (rotate_half(t) * sin)"]
        concat["torch.cat (rotated + unrotated)"]
        
        Q_K_Input --> split
        Freqs_Input --> calc
        split --> rot_half
        rot_half --> calc
        calc --> concat
    end
    
    concat --> Result["Rotated Tensor"]
```
**Sources:** [fireredtts3/llm/rotary_embedding.py:53-75]()

---

## Key Classes and Functions

| Entity | Location | Role |
| :--- | :--- | :--- |
| `PatchEncoder` | [fireredtts3/llm/patch_encoder.py:9]() | Aggregates audio patches into LLM tokens using CLS tokens and DiTBlocks. |
| `RotaryEmbedding` | [fireredtts3/llm/rotary_embedding.py:8]() | Generates NTK-aware rotary frequency buffers. |
| `apply_rotary_pos_emb` | [fireredtts3/llm/rotary_embedding.py:61]() | Applies RoPE to input tensors, supporting partial rotation. |
| `rotate_half` | [fireredtts3/llm/rotary_embedding.py:53]() | Helper for the complex-number-like rotation in RoPE. |
| `forward_from_seq_len` | [fireredtts3/llm/rotary_embedding.py:35]() | Generates position indices `[0, ..., seq_len-1]` for RoPE calculation. |

**Sources:** [fireredtts3/llm/patch_encoder.py:1-65](), [fireredtts3/llm/rotary_embedding.py:1-75]()

---

# Page: CAM++ Speaker Embedding

# CAM++ Speaker Embedding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/campp/DTDNN.py
- fireredtts3/campp/campp.py

</details>



The CAM++ (Context-Aware Masking Plus) subsystem is responsible for extracting high-quality speaker identity representations from reference audio. It produces a fixed-length 512-dimensional embedding that captures the acoustic characteristics of a speaker, enabling zero-shot voice cloning and consistent identity maintenance across synthesized segments.

### Overview

In the FireRedTTS3 pipeline, the speaker embedding serves as a global condition for the LLM backbone and the Diffusion Transformer (DiT). The system utilizes a pretrained CAM++ model, originally designed for speaker verification, to map variable-length audio inputs into a discriminative latent space.

The extraction process involves two primary stages:
1.  **Feature Extraction**: Converting raw waveforms into normalized Mel-filterbank features using Kaldi-compatible processing.
2.  **Embedding Projection**: Passing features through a deep Densely Connected TDNN (Time Delay Neural Network) architecture to produce the final vector.

### System Flow: Audio to Embedding

The following diagram illustrates how the `CamppEmbedding` wrapper orchestrates the transformation from raw audio to the 512-dimensional embedding used by the rest of the system.

**Speaker Embedding Extraction Pipeline**
```mermaid
graph TD
    subgraph "Preprocessing (campp.py)"
        A["Input Audio (Tensor)"] --> B["extract_kaldi_mel"]
        B --> C["Resample to 16kHz"]
        C --> D["Kaldi Fbank (80 bins)"]
        D --> E["Mean Subtraction"]
    end

    subgraph "Model Inference (DTDNN.py)"
        E --> F["CAMPPlus Model"]
        F --> G["FCM (2D Conv Front-end)"]
        G --> H["CAMDenseTDNNBlocks"]
        H --> I["StatsPool"]
        I --> J["DenseLayer (Projection)"]
    end

    J --> K["(1, 512) Embedding"]
```
Sources: [fireredtts3/campp/campp.py:7-19](), [fireredtts3/campp/campp.py:36-46](), [fireredtts3/campp/DTDNN.py:58-123]()

---

### Model Architecture

The `CAMPPlus` model is a deep neural network optimized for speaker recognition. It employs a Fast Convolutional Module (FCM) for initial feature processing, followed by a series of densely connected blocks that capture multi-scale temporal context.

Key architectural components include:
*   **FCM (Fast Convolutional Module)**: A 2D convolutional front-end that processes Mel-spectrograms to extract low-level acoustic features [fireredtts3/campp/DTDNN.py:21-56]().
*   **CAMDenseTDNNBlock**: Densely connected TDNN layers with context-aware masking, organized into three main stages with varying depths (12, 24, and 16 layers) [fireredtts3/campp/DTDNN.py:85-94]().
*   **StatsPool**: A temporal aggregation layer that computes the mean and standard deviation across the time dimension, collapsing the sequence into a single vector [fireredtts3/campp/DTDNN.py:108-108]().

For a detailed breakdown of the layer configurations and initialization, see **[CAMPPlus Model Architecture](#3.1)**.

Sources: [fireredtts3/campp/DTDNN.py:58-123]()

---

### Inference Interface

The `CamppEmbedding` class provides a high-level wrapper for integrating speaker embeddings into the TTS pipeline. It handles model loading from `.bin` checkpoints and ensures that input audio is correctly pre-processed to match the model's training distribution.

**Code Entity Relationship**
```mermaid
classDiagram
    class CamppEmbedding {
        +model_path: str
        +model: CAMPPlus
        +forward(audio, audio_sr)
        +device()
    }
    class CAMPPlus {
        +head: FCM
        +xvector: nn.Sequential
        +forward(x)
    }
    CamppEmbedding --> CAMPPlus : contains
    CamppEmbedding ..> extract_kaldi_mel : calls
```

The interface enforces a standard 16kHz sampling rate and 80-bin Mel-filterbank features, as defined in `extract_kaldi_mel` [fireredtts3/campp/campp.py:7-19](). The `forward` method returns a normalized `(1, 512)` tensor suitable for injection into the `FireRedTTS3` core modules [fireredtts3/campp/campp.py:36-46]().

For implementation details regarding the wrapper and feature extraction parameters, see **[CamppEmbedding Inference Interface](#3.2)**.

Sources: [fireredtts3/campp/campp.py:22-46]()

---

# Page: CAMPPlus Model Architecture

# CAMPPlus Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/campp/DTDNN.py
- fireredtts3/campp/layers.py

</details>



The CAMPPlus (Context-Aware Masking Plus) model is a high-performance speaker embedding extractor utilized within FireRedTTS3 to capture 512-dimensional speaker identity vectors from reference audio. The architecture improves upon standard TDNN (Time Delay Neural Network) designs by incorporating 2D convolutional front-ends, dense connectivity, and context-aware masking layers to enhance speaker-discriminative feature extraction.

## System Overview and Data Flow

The model processes Mel-filterbank features through four primary stages: a 2D convolutional front-end (FCM), a sequence of Densely Connected TDNN blocks with context-aware masking (CAM), a statistical pooling layer for temporal aggregation, and a final projection layer.

### Model Data Flow Diagram
This diagram traces the transformation of input features through the internal class structures defined in the `campp` module.

```mermaid
graph TD
    subgraph "Input Processing"
        IN["Input Mel-Spectrogram (B, T, F)"] --> PERM["permute(0, 2, 1)"]
        PERM --> FCM["FCM (2D Front-end)"]
    end

    subgraph "Feature Extraction (xvector Sequential)"
        FCM --> TDNN["TDNNLayer (Initial Projection)"]
        TDNN --> B1["CAMDenseTDNNBlock 1 (12 layers, dil:1)"]
        B1 --> T1["TransitLayer 1 (Bottleneck)"]
        T1 --> B2["CAMDenseTDNNBlock 2 (24 layers, dil:2)"]
        B2 --> T2["TransitLayer 2 (Bottleneck)"]
        T2 --> B3["CAMDenseTDNNBlock 3 (16 layers, dil:2)"]
        B3 --> T3["TransitLayer 3 (Bottleneck)"]
    end

    subgraph "Embedding Projection"
        T3 --> NONL["get_nonlinear (ReLU/BN)"]
        NONL --> POOL["StatsPool (Mean + Std)"]
        POOL --> DENSE["DenseLayer (Projection)"]
        DENSE --> OUT["Speaker Embedding (B, 512)"]
    end

    style FCM fill:none,stroke-width:2px
    style B1 fill:none,stroke-width:2px
    style B2 fill:none,stroke-width:2px
    style B3 fill:none,stroke-width:2px
    style POOL fill:none,stroke-width:2px
```
**Sources:** [fireredtts3/campp/DTDNN.py:58-123](), [fireredtts3/campp/layers.py:35-38]()

---

## 1. FCM: Front-End Convolution Module
The `FCM` class serves as the initial feature extractor, applying 2D convolutions to the input Mel-spectrogram to capture local spectro-temporal patterns.

*   **Structure**: It consists of an initial `nn.Conv2d` followed by two residual stages (`layer1`, `layer2`) using `BasicResBlock` [fireredtts3/campp/DTDNN.py:21-37]().
*   **Downsampling**: The module uses strides of 2 in the residual layers and a final `conv2` with a stride of `(2, 1)` to reduce frequency dimensionality while preserving temporal resolution [fireredtts3/campp/DTDNN.py:32-35]().
*   **Output**: The 4D tensor is reshaped back into a 3D tensor `(B, Channels * Freq, Time)` to be compatible with subsequent 1D TDNN layers [fireredtts3/campp/DTDNN.py:54-56]().

**Sources:** [fireredtts3/campp/DTDNN.py:21-57]()

---

## 2. Densely Connected CAM Stages
The core of the architecture consists of three `CAMDenseTDNNBlock` stages. Each block utilizes dense connectivity, where the input to each layer is the concatenation of all preceding layers' outputs within that block.

### Layer Configuration
| Stage | Layers | Kernel Size | Dilation | Growth Rate |
| :--- | :--- | :--- | :--- | :--- |
| Block 1 | 12 | 3 | 1 | 32 |
| Block 2 | 24 | 3 | 2 | 32 |
| Block 3 | 16 | 3 | 2 | 32 |

**Sources:** [fireredtts3/campp/DTDNN.py:85-96]()

### CAMDenseTDNNLayer and CAMLayer
Each layer within a block (`CAMDenseTDNNLayer`) consists of a bottleneck structure followed by a `CAMLayer` [fireredtts3/campp/layers.py:113-138]().
*   **CAM Mechanism**: The `CAMLayer` implements context-aware masking. It calculates a context vector by combining global average pooling and segment-based pooling (`seg_pooling`) [fireredtts3/campp/layers.py:93-98]().
*   **Segment Pooling**: The `seg_pooling` function applies local temporal averaging (default `seg_len=100`) to capture medium-range dependencies [fireredtts3/campp/layers.py:100-110]().

### TransitLayer (Bottleneck)
Between each dense block, a `TransitLayer` is used to reduce the channel dimensionality (typically by half) to prevent the feature map size from growing excessively due to dense concatenation [fireredtts3/campp/DTDNN.py:97-103]().

**Sources:** [fireredtts3/campp/layers.py:183-195]()

---

## 3. Temporal Aggregation and Projection

### StatsPool (Statistical Pooling)
To convert variable-length temporal sequences into a fixed-length vector, the model employs `StatsPool`. This layer calculates both the **mean** and the **standard deviation** across the time dimension [fireredtts3/campp/layers.py:26-32](). The two statistics are concatenated, resulting in a vector of size `channels * 2` [fireredtts3/campp/layers.py:35-38]().

### DenseLayer
The final `DenseLayer` projects the pooled statistics into the 512-dimensional embedding space. It applies a `nn.Linear` transformation followed by a non-affine `BatchNorm1d` (configured via `batchnorm_`) to normalize the embedding [fireredtts3/campp/DTDNN.py:109-111]().

**Sources:** [fireredtts3/campp/layers.py:10-24](), [fireredtts3/campp/layers.py:211-228]()

---

## 4. Initialization and Configuration

### Kaiming Initialization
The model uses Kaiming Normal initialization for all `nn.Conv1d` and `nn.Linear` layers to ensure stable gradient flow during training. Biases are initialized to zero [fireredtts3/campp/DTDNN.py:113-117]().

### Internal Layer Logic
The following diagram bridges the high-level `CAMPPlus` components to the specific layer implementations in `layers.py`.

```mermaid
graph LR
    subgraph "fireredtts3/campp/layers.py"
        CDT["CAMDenseTDNNLayer"] --> BN1["bn_function (Linear1 + Nonlinear1)"]
        BN1 --> CAML["CAMLayer"]
        
        CAML --> LL["linear_local (Conv1d)"]
        CAML --> SP["seg_pooling (AvgPool1d)"]
        CAML --> MASK["Sigmoid Masking"]
        
        LL & MASK --> PROD["Element-wise Product"]
    end

    subgraph "fireredtts3/campp/DTDNN.py"
        CAMP["CAMPPlus"] -- "calls" --> CDT
    end
```

**Sources:** [fireredtts3/campp/layers.py:70-98](), [fireredtts3/campp/layers.py:113-150](), [fireredtts3/campp/DTDNN.py:85-95]()

---

# Page: CamppEmbedding Inference Interface

# CamppEmbedding Inference Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/campp/campp.py

</details>



The `CamppEmbedding` class serves as the high-level inference wrapper for the CAM++ speaker verification model. It handles the end-to-end transformation of raw reference audio into a fixed-length 512-dimensional speaker embedding, which is subsequently used by the FireRedTTS3 LLM backbone to condition voice cloning tasks [fireredtts3/campp/campp.py:22-46]().

## Overview and Initialization

The interface is designed to load a pre-trained CAM++ model checkpoint and provide a simplified `forward` method for embedding extraction. During initialization, the class instantiates the `CAMPPlus` architecture with a feature dimension of 80 (Mel-bins) and an embedding size of 512 [fireredtts3/campp/campp.py:26]().

### Model Loading
The class loads weights from a `.bin` checkpoint file using `torch.load` with `weights_only=True` for security and maps the tensors to the CPU initially before setting the model to evaluation mode [fireredtts3/campp/campp.py:27-30]().

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `feat_dim` | 80 | Number of Kaldi Mel-filterbank bins |
| `embedding_size` | 512 | Output dimensionality of the speaker vector |
| `sample_rate` | 16000 | Required internal sampling rate |

**Sources:** [fireredtts3/campp/campp.py:22-31]()

## Audio Preprocessing Pipeline

Before the neural network processes the audio, the input undergoes a specific preprocessing pipeline implemented in the `extract_kaldi_mel` utility function [fireredtts3/campp/campp.py:7-19]().

### 1. Resampling and Channel Selection
The interface ensures compatibility by forcing the audio to a single channel (mono) and resampling the signal to 16kHz if the input sampling rate differs [fireredtts3/campp/campp.py:8-11]().

### 2. Kaldi Mel-filterbank Extraction
The system utilizes `torchaudio.compliance.kaldi.fbank` to generate Mel-spectrograms. This ensures compatibility with the feature extraction expected by the original CAM++ training regime. Key parameters include:
*   **num_mel_bins**: 80 [fireredtts3/campp/campp.py:14]().
*   **dither**: 0.0 (disabled to ensure deterministic output) [fireredtts3/campp/campp.py:15]().
*   **sample_frequency**: 16000 [fireredtts3/campp/campp.py:16]().

### 3. Mean Subtraction Normalization
To improve robustness against channel effects and varying recording conditions, the interface performs mean subtraction across the time dimension for each Mel bin [fireredtts3/campp/campp.py:18]().

**Sources:** [fireredtts3/campp/campp.py:7-19]()

## Data Flow Diagram

The following diagram illustrates the transformation from raw audio tensor to the final speaker embedding vector.

### Inference Data Flow
```mermaid
graph TD
    subgraph "Preprocessing (extract_kaldi_mel)"
        A["Input audio:torch.Tensor"] --> B["Select Channel 0"]
        B --> C{"SR == 16000?"}
        C -- "No" --> D["torchaudio.functional.resample"]
        C -- "Yes" --> E["kaldi.fbank (80 bins)"]
        D --> E
        E --> F["Mean Subtraction Normalization"]
    end

    subgraph "Model Inference (CamppEmbedding.forward)"
        F --> G["unsqueeze(0) (Batch Dim)"]
        G --> H["CAMPPlus.forward()"]
        H --> I["(1, 512) Embedding Tensor"]
    end
```
**Sources:** [fireredtts3/campp/campp.py:7-19](), [fireredtts3/campp/campp.py:36-46]()

## The forward() Method

The `forward()` method is the primary entry point for external modules (such as the `FireRedTTS3` core pipeline) to obtain speaker characteristics.

1.  **Feature Extraction**: Calls `extract_kaldi_mel` to get normalized features [fireredtts3/campp/campp.py:41]().
2.  **Device Management**: The features are moved to the device where the model parameters reside (e.g., CUDA or CPU) [fireredtts3/campp/campp.py:44]().
3.  **Inference**: Executes the `CAMPPlus` model within a `torch.no_grad()` context to save memory and compute [fireredtts3/campp/campp.py:43-44]().
4.  **Output**: Returns a CPU-resident tensor of shape `(1, 512)` [fireredtts3/campp/campp.py:45-46]().

### Code Entity Association
This diagram maps the logical inference steps to the specific class methods and external library calls.

```mermaid
graph LR
    subgraph "fireredtts3/campp/campp.py"
        Wrapper["CamppEmbedding.forward"]
        Extractor["extract_kaldi_mel"]
        Model["CAMPPlus (nn.Module)"]
    end

    subgraph "External Dependencies"
        FB["torchaudio.compliance.kaldi.fbank"]
        RS["torchaudio.functional.resample"]
    end

    Wrapper --> Extractor
    Extractor --> RS
    Extractor --> FB
    Wrapper --> Model
```
**Sources:** [fireredtts3/campp/campp.py:7-19](), [fireredtts3/campp/campp.py:22-46]()

## Usage Example

The following logic demonstrates how the interface is invoked within the codebase to process a reference audio file:

```python
# Initialization
campp = CamppEmbedding(model_path='path/to/campplus.bin')

# Loading audio
audio, audio_sr = torchaudio.load('reference.wav')

# Embedding generation
# Returns tensor of shape (1, 512)
embedding = campp.forward(audio, audio_sr)
```
**Sources:** [fireredtts3/campp/campp.py:50-57]()

---

# Page: Public API: Core Pipeline

# Public API: Core Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/core.py

</details>



The **Core Pipeline** represents the top-level interface of the FireRedTTS3 system. It encapsulates the complex orchestration of text processing, neural audio generation, and post-processing into two primary user-facing classes: `FireRedTTS3` (Base) and `FireRedTTS3Instruct`. These classes inherit from `TextFrontendMixin` to provide a unified text normalization and segmentation strategy before passing data to the underlying LLM-DiT backends.

### System Orchestration Overview

The core classes serve as the glue between the **Natural Language Space** (raw user text and instructions) and the **Code Entity Space** (tokenizers, diffusion models, and vocoders). 

The following diagram illustrates how the `FireRedTTS3` classes coordinate these subsystems:

**Core Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["Raw Text Input"]
        AudioPrompt["Reference Audio (Optional)"]
        Instruction["Natural Language Instruction (Instruct Only)"]
    end

    subgraph "Core Pipeline (fireredtts3/core.py)"
        Frontend["TextFrontendMixin._apply_frontend"]
        Loop["Segmented Synthesis Loop"]
        Stitch["cross_fade stitching"]
    end

    subgraph "Code Entity Space"
        TN["TextNormalizer (LLM/WeText)"]
        LLM["FireRedTTS3BaseCore / FireRedTTS3InstructCore"]
        DiT["DiT (Diffusion Transformer)"]
        Vocoder["RedAE (Audio Autoencoder)"]
    end

    InputText --> Frontend
    Frontend --> TN
    TN --> Loop
    AudioPrompt --> Loop
    Instruction --> Loop
    Loop --> LLM
    LLM --> DiT
    DiT --> Vocoder
    Vocoder --> Stitch
    Stitch --> FinalAudio["Final Waveform (24kHz)"]
```
Sources: [fireredtts3/core.py:72-192](), [fireredtts3/core.py:194-207]()

---

### TextFrontendMixin: The Processing Engine

All user-facing classes utilize `TextFrontendMixin` to ensure consistent text handling. This mixin manages the transition from raw strings to cleaned, normalized, and segmented sentences suitable for the autoregressive LLM backbone.

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Language Detection** | `_detect_lang` | Uses `FastText` via `LlmTextNormalizer` to identify the input locale [fireredtts3/core.py:115-120](). |
| **Normalization (TN)** | `_normalize_text` | A fallback chain: `LLM-based TN` $\rightarrow$ `WeText` (Chinese/English) $\rightarrow$ `Raw Text` [fireredtts3/core.py:122-143](). |
| **Segmentation** | `_apply_frontend` | Splits long paragraphs into manageable segments based on token counts or character limits to prevent LLM context overflow [fireredtts3/core.py:145-192](). |

Sources: [fireredtts3/core.py:72-192]()

---

### Synthesis and Stitching

Because the LLM backbone has a finite context window, long texts are processed in a segmented loop. The pipeline generates audio for each segment independently and then joins them using a linear cross-fade to ensure smooth transitions and avoid audible clicks.

**Stitching Logic**
The `cross_fade` function [fireredtts3/core.py:47-69]() calculates a linear ramp to blend the tail of segment $A$ with the head of segment $B$.

```mermaid
graph LR
    subgraph "Segment Stitching (cross_fade)"
        A["Segment A"]
        B["Segment B"]
        Ramp["Linear Ramp (torch.linspace)"]
        Overlap["Overlap = (A_tail * fade_out) + (B_head * fade_in)"]
        
        A --> Overlap
        B --> Overlap
        Ramp --> Overlap
        Overlap --> Final["Concatenated Result"]
    end
```
Sources: [fireredtts3/core.py:47-69]()

---

### User-Facing Classes

The FireRedTTS3 library provides two main entry points depending on the desired task:

#### 1. FireRedTTS3 (Base)
Designed for **Zero-Shot Voice Cloning** (In-Context Learning). It takes a short audio prompt and a target text to replicate the speaker's identity and prosody without further instruction.
*   **Key Method**: `generate()`
*   **Details**: For parameters, inference tuning (seed, cfg), and the synthesis loop, see **[FireRedTTS3 Base: Zero-Shot Voice Cloning](#4.1)**.

#### 2. FireRedTTS3Instruct
Designed for **Instruction-Driven Tasks**. It extends the base capabilities by allowing natural language control over voice design and fine-grained editing of existing audio.
*   **Key Methods**: `generate_tts()`, `generate_voice_design()`, `generate_semantic_edit()`, `generate_acoustic_edit()`.
*   **Details**: For ChatML prompt composition and specific task logic, see **[FireRedTTS3Instruct: Instruction-Driven Tasks](#4.2)**.

Sources: [fireredtts3/core.py:194-195](), [fireredtts3/core.py:228-229]()

---

# Page: FireRedTTS3 Base: Zero-Shot Voice Cloning

# FireRedTTS3 Base: Zero-Shot Voice Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/core.py
- fireredtts3/llm/fireredtts3_base.py

</details>



This page documents the `FireRedTTS3` class, the primary interface for zero-shot text-to-speech synthesis. It details the end-to-end pipeline from raw text input to audio waveform generation, including text normalization, speaker embedding extraction, and the segmented autoregressive synthesis loop.

## Overview

The `FireRedTTS3` class inherits from `TextFrontendMixin` and `FireRedTTS3Base` to provide a high-level API for voice cloning. The core functionality is encapsulated in the `generate()` method, which accepts a reference audio clip and a target text to produce a cloned voice output [fireredtts3/core.py:194-195]().

### System Data Flow

The following diagram illustrates how the `FireRedTTS3.generate` method orchestrates data across the system components.

**FireRedTTS3 Base Inference Pipeline**
```mermaid
graph TD
    subgraph Frontend ["TextFrontendMixin"]
        A["Raw Text"] --> B["_apply_frontend"]
        B --> C["clean_text"]
        C --> D["_detect_lang"]
        D --> E["split_paragraph"]
        E --> F["_normalize_text"]
    end

    subgraph Backend ["FireRedTTS3Base / Core"]
        F --> G["Segmented Loop"]
        H["Prompt Audio"] --> I["CamppEmbedding"]
        I --> J["Speaker Embedding"]
        H --> K["RedAE.encode"]
        K --> L["Prompt Latents"]
        
        J & L & G --> M["FireRedTTS3BaseCore.generate"]
        M --> N["LLM-DiT AR Generation"]
    end

    subgraph PostProcess ["Audio Assembly"]
        N --> O["RedAE.decode"]
        O --> P["cross_fade stitching"]
        P --> Q["Final Waveform"]
    end
```
Sources: [fireredtts3/core.py:72-192](), [fireredtts3/llm/fireredtts3_base.py:228-306]()

## Text Processing Pipeline

The `TextFrontendMixin` provides a unified preprocessing logic shared by both Base and Instruct models [fireredtts3/core.py:72-77]().

### Frontend Stages
1.  **Cleaning**: Removes zero-width characters, emojis, and normalizes symbols via `clean_text` [fireredtts3/core.py:161]().
2.  **Language Detection**: If `language` is not provided, the system uses a `FastText` based detector within `_detect_lang` [fireredtts3/core.py:115-120]().
3.  **Segmentation**: Long paragraphs are split into manageable chunks using `split_paragraph`. For Chinese, splitting is character-based; for other languages, it uses a token-count heuristic [fireredtts3/core.py:169-181]().
4.  **Normalization (TN)**: Converts non-standard tokens (numbers, dates, etc.) into spoken forms. It follows a fallback chain: `llm_tn` (if enabled) $\rightarrow$ `wetext` (for En/Zh/Dialects) $\rightarrow$ raw text [fireredtts3/core.py:122-143]().

Sources: [fireredtts3/core.py:72-192]()

## Core Synthesis Method

The `generate()` method in `FireRedTTS3` coordinates the transformation of text and reference audio into speech.

### Parameters
| Parameter | Type | Description |
| :--- | :--- | :--- |
| `text` | `str` | The target text to be synthesized. |
| `prompt_text` | `str` | The transcript of the reference audio. |
| `prompt_audio` | `torch.Tensor` | Reference audio waveform (1, T). |
| `prompt_audio_sr` | `int` | Sample rate of the reference audio. |
| `language` | `str` | Language tag (e.g., `Chinese`, `English`). `None` triggers auto-detection. |
| `stop_threshold` | `float` | Probability threshold for the AR stop head (default: 0.5). |
| `n_timesteps` | `int` | Number of diffusion steps for the DiT (default: 32). |
| `inference_cfg` | `float` | Classifier-Free Guidance scale (default: 2.0). |

Sources: [fireredtts3/core.py:214-231](), [fireredtts3/llm/fireredtts3_base.py:228-240]()

### Implementation Logic
The method follows these internal steps:
1.  **Frontend Execution**: Calls `_apply_frontend` to get normalized sentences [fireredtts3/core.py:245]().
2.  **Speaker Extraction**: Uses `CamppEmbedding` to extract a 512-dim embedding from `prompt_audio` [fireredtts3/llm/fireredtts3_base.py:249-253]().
3.  **Audio Prompt Encoding**: Encodes the reference audio into `RedAE` latents [fireredtts3/llm/fireredtts3_base.py:256-261]().
4.  **Segmented Loop**: Iterates through each sentence. For each segment, it invokes the `FireRedTTS3BaseCore.generate` AR loop [fireredtts3/core.py:273-289]().
5.  **Decoding**: Converts generated latents back to 24kHz waveforms via `RedAE.decode` [fireredtts3/llm/fireredtts3_base.py:299-302]().
6.  **Stitching**: Combines segments using a linear `cross_fade` to ensure smooth transitions [fireredtts3/core.py:47-69]().

Sources: [fireredtts3/core.py:242-308](), [fireredtts3/llm/fireredtts3_base.py:228-306]()

## Inference Tuning

The quality and speed of synthesis are controlled by several key parameters passed to the `FireRedTTS3BaseCore.generate` method [fireredtts3/llm/fireredtts3_base.py:193-226]().

### Flow-Matching ODE Solver
The `_flow_one_step` function implements the DiT denoising process. It uses a cosine `t_span` schedule to solve the probability flow ODE [fireredtts3/llm/fireredtts3_base.py:173-186]().
*   **n_timesteps**: Increasing this improves audio quality but increases latency.
*   **inference_cfg**: A scale $> 0$ enables Classifier-Free Guidance, which enhances adherence to the speaker embedding at the cost of two forward passes per step [fireredtts3/llm/fireredtts3_base.py:177-184]().

### Stop Condition
The AR loop continues until the `stop_head` (a linear layer projecting from the LLM hidden state) outputs a value exceeding the `stop_threshold`, or until the `max_new_tokens` limit is reached [fireredtts3/llm/fireredtts3_base.py:128](), [fireredtts3/llm/fireredtts3_base.py:219-221]().

**Code Entity Space: Core Generation Loop**
```mermaid
sequenceDiagram
    participant API as FireRedTTS3
    participant Core as FireRedTTS3BaseCore
    participant LLM as Qwen3Model
    participant DiT as DiT
    participant RedAE as RedAE

    API->>Core: generate(spk_emb, text_tokens, prompt_latents)
    loop AR Steps
        Core->>LLM: _backbone_one_step(input_embeds, cache)
        LLM-->>Core: hidden_states, new_cache
        Core->>Core: check stop_head > stop_threshold
        Core->>DiT: _flow_one_step(hist_latents, hidden_states, spk_emb)
        DiT-->>Core: denoised_patch
    end
    Core->>RedAE: decode(all_latents)
    RedAE-->>API: waveform
```
Sources: [fireredtts3/llm/fireredtts3_base.py:144-226](), [fireredtts3/core.py:273-289]()

## Audio Stitching (Cross-Fade)

When processing long texts, the system synthesizes segments individually. The `cross_fade` function merges these segments [fireredtts3/core.py:47]().
*   It calculates a linear `ramp` over a `fade_len` (default 480 samples for 24kHz) [fireredtts3/core.py:60]().
*   The tail of the previous segment is faded out (`1.0 - ramp`) while the head of the current segment is faded in (`ramp`) [fireredtts3/core.py:62-63]().
*   The overlapping regions are summed to prevent clicks at segment boundaries [fireredtts3/core.py:65]().

Sources: [fireredtts3/core.py:47-70]()

---

# Page: FireRedTTS3Instruct: Instruction-Driven Tasks

# FireRedTTS3Instruct: Instruction-Driven Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/core.py
- fireredtts3/llm/fireredtts3_instruct.py

</details>



The `FireRedTTS3Instruct` model is an instruction-driven variant of the FireRedTTS3 architecture, designed to perform diverse speech synthesis tasks via natural language and multimodal prompts. Unlike the Base model which focuses primarily on zero-shot cloning, the Instruct model utilizes a ChatML-based prompting system to handle In-Context Learning (ICL) cloning, voice design via descriptive text, and precise speech editing (semantic and acoustic).

## Overview of Instruction Tasks

The `FireRedTTS3Instruct` class in `fireredtts3/core.py` [fireredtts3/core.py:555]() provides four primary high-level methods. Each method abstracts the complexity of ChatML prompt construction and segment-based synthesis.

| Method | Task Type | Description |
| :--- | :--- | :--- |
| `generate_tts` | **ICL Cloning** | Synthesizes speech using a reference audio prompt and text, similar to the Base model but via the Instruct backbone. |
| `generate_voice_design` | **Voice Design** | Creates a new voice based on a natural language description (e.g., "A gentle female voice, speaking slowly"). |
| `generate_semantic_edit` | **Semantic Edit** | Modifies the content of an existing audio clip (insertion, deletion, or substitution of words). |
| `generate_acoustic_edit` | **Acoustic Edit** | Modifies the style of an existing clip (pitch, speed, volume) using text instructions. |

Sources: [fireredtts3/core.py:555](), [fireredtts3/llm/fireredtts3_instruct.py:22-29]()

---

## Task Implementation and Data Flow

All tasks follow a unified pipeline:
1.  **Text Frontend**: Input text is cleaned, normalized, and segmented using the `TextFrontendMixin` [fireredtts3/core.py:72-191]().
2.  **Prompt Composition**: Task-specific helper functions in `fireredtts3/utils/chatml.py` convert inputs (text, audio latents, instructions) into a structured ChatML sequence.
3.  **AR Generation**: The `FireRedTTS3InstructCore` [fireredtts3/llm/fireredtts3_instruct.py:94-133]() processes the prompt to generate speech latents.
4.  **Vocoding**: The generated latents are converted back to a waveform via the `RedAE` decoder [fireredtts3/redae/redae.py:464-477]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language instructions are mapped to specific internal prompt composition functions and the underlying core model.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserInstr["'A deep male voice'"]
        UserEdit["'Change hello to hi'"]
    end

    subgraph "Code Entity Space: fireredtts3/core.py"
        API_VD["generate_voice_design()"]
        API_SE["generate_semantic_edit()"]
    end

    subgraph "Code Entity Space: fireredtts3/utils/chatml.py"
        CMP_VD["compose_generate_input_voice_design()"]
        CMP_SE["compose_generate_input_semantic_edit()"]
    end

    subgraph "Code Entity Space: fireredtts3/llm/"
        CORE["FireRedTTS3InstructCore.generate()"]
    end

    UserInstr --> API_VD
    UserEdit --> API_SE
    API_VD --> CMP_VD
    API_SE --> CMP_SE
    CMP_VD --> CORE
    CMP_SE --> CORE
```
Sources: [fireredtts3/core.py:555](), [fireredtts3/core.py:555](), [fireredtts3/utils/chatml.py:118]()

---

## Detailed Task Methods

### 1. In-Context Learning (ICL) TTS
`generate_tts(prompt_text, prompt_audio, text, ...)`

This method performs zero-shot cloning. It extracts speaker embeddings using CAM++ and converts the prompt audio into latents using the RedAE encoder.
*   **Prompt Structure**: Uses `compose_generate_input_tts` [fireredtts3/utils/chatml.py:108-118]() to create a sequence: `<|im_start|>system...<|im_start|>user [Audio Prompt] [Text Prompt] [Target Text] <|im_start|>assistant`.
*   **Implementation**: [fireredtts3/core.py:555]()

### 2. Voice Design
`generate_voice_design(instruction, text, ...)`

This task enables voice creation via natural language descriptions. It supports Chain-of-Thought (CoT) where the model first generates a text-based description of the voice characteristics before synthesizing.
*   **Prompt Structure**: Uses `compose_generate_input_voice_design` [fireredtts3/utils/chatml.py:118]().
*   **Implementation**: [fireredtts3/core.py:555]()

### 3. Semantic Editing
`generate_semantic_edit(prompt_text, prompt_audio, text, ...)`

Used for modifying audio content. The model is provided with the original audio and the new target text. It determines which parts of the audio to retain and which to regenerate.
*   **Prompt Structure**: Uses `compose_generate_input_semantic_edit` [fireredtts3/utils/chatml.py:118]().
*   **Implementation**: [fireredtts3/core.py:555]()

### 4. Acoustic Editing
`generate_acoustic_edit(instruction, prompt_text, prompt_audio, ...)`

Modifies acoustic attributes like pitch or speed while keeping the semantic content identical.
*   **Prompt Structure**: Uses `compose_generate_input_acoustic_edit` [fireredtts3/utils/chatml.py:118]().
*   **Implementation**: [fireredtts3/core.py:555]()

---

## ChatML Prompt Composition Logic

The `fireredtts3/utils/chatml.py` file is critical for Instruct tasks. It handles the insertion of special tokens and the alignment of audio latents with text.

### Special Latent Tokens
The system uses specific placeholders to denote where audio latents should be injected or generated:
*   `CHATML_LATENT_IN_PAD_SYM`: Placeholder for input audio patches [fireredtts3/utils/chatml.py:17]().
*   `CHATML_LATENT_OUT_PAD_SYM`: Placeholder for the model to begin generating output audio [fireredtts3/utils/chatml.py:18]().

### Prompt Data Flow Diagram

```mermaid
sequenceDiagram
    participant C as core.FireRedTTS3Instruct
    participant U as utils.chatml
    participant B as llm.FireRedTTS3InstructCore

    C->>U: compose_generate_input_*(text, latents_in)
    Note over U: Maps latents to CHATML_LATENT_IN_PAD_ID
    U-->>C: chatml_ids, latents_in, latents_in_mask
    C->>B: generate(text_tokens=chatml_ids, ...)
    Note over B: AR loop detects CHATML_LATENT_OUT_PAD_ID
    B-->>C: generated_latents
```
Sources: [fireredtts3/utils/chatml.py:75-106](), [fireredtts3/llm/fireredtts3_instruct.py:188-215]()

---

## Core Inference Configuration

The `generate` loop in `FireRedTTS3InstructCore` manages the transition between text generation and audio latent generation.

| Parameter | Function |
| :--- | :--- |
| `stop_threshold` | Probability threshold for the `stop_head` to terminate generation [fireredtts3/llm/fireredtts3_instruct.py:233](). |
| `inference_cfg` | Classifier-Free Guidance scale for the DiT flow-matching process [fireredtts3/llm/fireredtts3_instruct.py:160](). |
| `n_timesteps` | Number of ODE solver steps for the DiT [fireredtts3/llm/fireredtts3_instruct.py:214](). |

Sources: [fireredtts3/llm/fireredtts3_instruct.py:188-250](), [fireredtts3/core.py:555]()

---

# Page: Text Frontend Pipeline

# Text Frontend Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/utils/text_normalize.py
- fireredtts3/utils/text_tokenizer.py

</details>



The **Text Frontend Pipeline** is responsible for transforming raw, noisy user input into a standardized, segmented format suitable for the LLM-based speech synthesis backbone. It handles character-level sanitization, multi-lingual text normalization (TN), and intelligent paragraph segmentation to ensure the audio output is natural and consistent.

The entry point for this pipeline is typically the `_apply_frontend` method within the core API classes [fireredtts3/core.py:108-142]().

### Pipeline Overview

The pipeline consists of three primary stages that process text sequentially:

1.  **Basic Cleaning**: Removal of zero-width characters, Markdown artifacts, and emojis [fireredtts3/utils/text_normalize.py:153-176]().
2.  **Text Normalization (TN)**: Converting non-standard words (numbers, dates, abbreviations) into their spoken forms. This is handled by two distinct systems:
    *   **Rule-based (WeText)**: Used for Chinese and English [fireredtts3/utils/llm_tn/text_normalizer.py:270-281]().
    *   **LLM-based**: Used for 22 other languages or complex cases where rules fail [fireredtts3/utils/llm_tn/text_normalizer.py:284-307]().
3.  **Segmentation**: Breaking long paragraphs into manageable "utterances" based on punctuation and token length constraints to prevent LLM context overflow [fireredtts3/utils/text_normalize.py:193-255]().

### Data Flow and Entity Mapping

The following diagram illustrates how raw text moves through the system components, mapping logical stages to their implementing code entities.

**Text Processing Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw User Text"]
        Cleaned["Sanitized Text"]
        Normalized["Spoken-Form Text"]
        Segments["Utterance List"]
    end

    subgraph "Code Entity Space (fireredtts3/utils/)"
        TN_PY["text_normalize.py"]
        LLM_TN["llm_tn/text_normalizer.py"]
        TOKENIZER["text_tokenizer.py"]
    end

    Input -->|"preprocess_text()"| TN_PY
    TN_PY -->|"clean_markdown()"| TN_PY
    TN_PY -->|"TextNormalizer.normalize()"| LLM_TN
    LLM_TN -->|"build_wetext_normalizer()"| LLM_TN
    LLM_TN -->|"clean_tn_spaces()"| TN_PY
    TN_PY -->|"split_paragraph()"| TN_PY
    Segments -->|"load_text_tokenizer()"| TOKENIZER

    TN_PY -.-> Cleaned
    LLM_TN -.-> Normalized
    TN_PY -.-> Segments
```
**Sources:** [fireredtts3/utils/text_normalize.py:21-44](), [fireredtts3/utils/text_normalize.py:153-176](), [fireredtts3/utils/llm_tn/text_normalizer.py:161-226]().

### Component Breakdown

#### 1. Text Cleaning and Segmentation
This stage focuses on structural sanitization. It removes non-printable characters and Markdown syntax that would otherwise result in "hallucinated" speech or silence from the LLM. It also implements a sophisticated splitting algorithm that protects decimal points (e.g., "1.2") while breaking text at appropriate semantic boundaries.

For details, see [Text Cleaning and Segmentation](#5.1).

**Sources:** [fireredtts3/utils/text_normalize.py:50-73](), [fireredtts3/utils/text_normalize.py:182-190]().

#### 2. LLM-Based Text Normalization
For languages beyond Chinese and English, FireRedTTS3 utilizes a tiered normalization strategy. It first attempts to detect the locale using script statistics and FastText, then applies an LLM-based normalization process using few-shot templates. This ensures that symbols like "€100" are correctly expanded to "one hundred euros" or "一百欧元" depending on the context.

For details, see [LLM-Based Text Normalization](#5.2).

**Sources:** [fireredtts3/utils/llm_tn/text_normalizer.py:75-127](), [fireredtts3/utils/llm_tn/text_normalizer.py:228-267]().

#### 3. LLM TN Language Templates
The LLM-based normalizer relies on a library of per-locale JSON templates. These templates provide the system prompts and few-shot examples (Input/Output pairs) that guide the LLM in converting text to its phonetic representation without introducing Chain-of-Thought (CoT) noise.

For details, see [LLM TN Language Templates](#5.3).

**Sources:** [fireredtts3/utils/llm_tn/text_normalizer.py:46-73]().

#### 4. Rule-Based Normalizer and Tokenizer
For high-resource languages (ZH, EN), the system uses the `wetext` library for efficient, deterministic normalization. Finally, the text is converted into model-specific tokens using a specialized tokenizer that includes language tags (e.g., `<|Chinese|>`), dialect tags, and control tokens for multimodal interleaving.

For details, see [WeText Rule-Based Normalizer and Tokenizer](#5.4).

**Sources:** [fireredtts3/utils/text_tokenizer.py:5-24](), [fireredtts3/utils/text_tokenizer.py:27-48]().

### Frontend Execution Logic

The interaction between the `TextNormalizer` and the cleaning utilities is orchestrated to ensure that the LLM receives the cleanest possible input for inference.

**Normalizer Selection Logic**
```mermaid
graph TD
    Start["Input Text"] --> Check["needs_normalization()"]
    Check -- "False" --> Raw["Return Cleaned Raw Text"]
    Check -- "True" --> Detect["Locale Detection"]
    
    Detect --> Lang{Language?}
    Lang -- "zh / en" --> WeText["Rule-based: wetext"]
    Lang -- "Other (22 Locales)" --> LLM["LLM-based: few-shot JSON"]
    
    WeText --> Post["clean_tn_spaces()"]
    LLM --> Post
    Post --> End["Final Normalized String"]
```
**Sources:** [fireredtts3/utils/llm_tn/text_normalizer.py:161-226](), [fireredtts3/utils/text_normalize.py:91-103]().

---

# Page: Text Cleaning and Segmentation

# Text Cleaning and Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/utils/text_normalize.py

</details>



This page details the text sanitization and segmentation utilities within the FireRedTTS3 frontend. These processes ensure that raw input text—often containing Markdown, emojis, or non-standard characters—is converted into a clean, normalized format and partitioned into optimal lengths for the LLM backbone.

## Overview of Text Sanitization

The text cleaning pipeline is implemented primarily in `fireredtts3/utils/text_normalize.py`. It follows a multi-stage approach to transform raw strings into "synthesis-ready" text by removing non-speech elements and standardizing punctuation.

### Core Cleaning Functions

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `preprocess_text` | UTF-8 Level Sanitization | Removes zero-width characters (except ZWJ `\u200d`), private use area characters, and standardizes line separators. |
| `clean_markdown` | Markdown Stripping | Removes image syntax, strips link URLs (keeping text), and removes heading/list markers. |
| `remove_emoji` | Emoji Removal | Uses regex to strip `Emoji_Presentation` and variation selector sequences. |
| `clean_tn_spaces` | Space Normalization | Removes redundant spaces between CJK characters and between CJK/Latin boundaries. |

### Symbol Reduction and Mapping
The system maps various non-standard symbols to a set of "readable" equivalents that the downstream `wetext` or LLM-based normalizers can handle.

*   **Mapping to Comma:** `…`, `~`, `&`, `*`, `%`, `$`, `#`, `^`, `:`, `;` are converted to standard commas or ellipses to signify pauses [[fireredtts3/utils/text_normalize.py:120-120]]().
*   **Mapping to Space:** Symbols like `·`, `•`, `|`, `/`, `\` are reduced to whitespace [[fireredtts3/utils/text_normalize.py:119-119]]().
*   **Whitelist:** The `_WETEXT_KEEP` regex defines the final allowed character set: CJK characters, alphanumeric, and basic punctuation (`，。、？！：；.,:;!?()[]'"-_`) [[fireredtts3/utils/text_normalize.py:121-129]]().

**Sources:**
* `fireredtts3/utils/text_normalize.py:21-44` (preprocess_text)
* `fireredtts3/utils/text_normalize.py:50-73` (clean_markdown)
* `fireredtts3/utils/text_normalize.py:76-82` (remove_emoji)
* `fireredtts3/utils/text_normalize.py:111-129` (Symbol constants)

---

## The `split_paragraph` Algorithm

To ensure the LLM backbone processes text within its optimal context window, the `split_paragraph` function partitions long text into segments based on linguistic boundaries and token counts.

### Segmentation Logic
1.  **Punctuation Splitting:** The text is initially split at major punctuation marks (e.g., `。`, `！`, `？`, `.`, `!`, `?`).
2.  **Decimal Protection:** The `_is_decimal_dot` helper prevents splitting inside numbers (e.g., `12.5` or `19:30`) [[fireredtts3/utils/text_normalize.py:182-190]]().
3.  **Window Constraints:**
    *   `token_max_n`: The maximum allowed tokens per segment (default: 80).
    *   `token_min_n`: The target minimum length (default: 60).
    *   `merge_len`: Fragments shorter than this threshold are merged into the preceding segment to prevent "choppy" audio [[fireredtts3/utils/text_normalize.py:197-199]]().

### Implementation Diagram: Text to Segments
This diagram bridges the **Natural Language Space** (raw text) to the **Code Entity Space** (processing functions).

"Text to Segments Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space"
        RAW["Raw Input String (Markdown, Emojis, Mixed Lang)"]
    end

    subgraph "Code Entity Space (fireredtts3/utils/text_normalize.py)"
        PROC["preprocess_text()"]
        CMD["clean_markdown()"]
        RE["remove_emoji()"]
        CTN["clean_text() wrapper"]
        SPLIT["split_paragraph()"]
        ISDOT["_is_decimal_dot()"]
    end

    RAW --> CTN
    CTN --> PROC
    PROC --> CMD
    CMD --> RE
    RE --> SPLIT
    SPLIT -.->|Consults| ISDOT
    SPLIT --> OUT["List[str] (Segments)"]
```
**Sources:**
* `fireredtts3/utils/text_normalize.py:153-176` (clean_text implementation)
* `fireredtts3/utils/text_normalize.py:193-253` (split_paragraph implementation)

---

## Data Flow: Raw Text to LLM Input

The synthesis pipeline coordinates these utilities through the `TextFrontendMixin` (inherited by `FireRedTTS3` and `FireRedTTS3Instruct`).

### Synthesis Data Flow Diagram
This diagram shows how the `clean_text` and `split_paragraph` utilities interact with the core model classes.

"Text Sanitization Data Flow"
```mermaid
graph LR
    subgraph "Frontend Logic"
        Input["User Input Text"]
        Clean["clean_text()"]
        Normalize["TextNormalizer.normalize()"]
        Split["split_paragraph()"]
    end

    subgraph "Model Backbone (fireredtts3/core.py)"
        Base["FireRedTTS3._apply_frontend()"]
        Loop["Segmented Synthesis Loop"]
    end

    Input --> Base
    Base --> Clean
    Clean --> Normalize
    Normalize --> Split
    Split --> Loop
    Loop --> LLM["Qwen3 Backbone"]
```

### Key Logic in `_apply_frontend`
In `fireredtts3/core.py`, the `_apply_frontend` method orchestrates the full sequence:
1.  Calls `clean_text` to remove Markdown and Emojis [[fireredtts3/core.py:118-118]]().
2.  Invokes `self.text_normalizer` for language-specific normalization (e.g., converting "123" to "one hundred twenty three") [[fireredtts3/core.py:119-119]]().
3.  Executes `split_paragraph` to generate a list of strings [[fireredtts3/core.py:120-120]]().
4.  Appends language tags (e.g., `<|zh-CN|>`) to each segment before passing them to the LLM [[fireredtts3/core.py:126-128]]().

**Sources:**
* `fireredtts3/core.py:104-135` (TextFrontendMixin._apply_frontend)
* `fireredtts3/utils/text_normalize.py:153-176` (clean_text)
* `fireredtts3/utils/text_normalize.py:193-253` (split_paragraph)

---

# Page: LLM-Based Text Normalization

# LLM-Based Text Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- fireredtts3/utils/llm_tn/text_normalizer.py

</details>



The `TextNormalizer` class provides a sophisticated, multi-stage pipeline for converting non-standard words (NSWs)—such as numbers, dates, URLs, and abbreviations—into their spoken equivalents. Unlike rule-based systems, this implementation leverages few-shot Large Language Models (LLMs) to handle context-dependent normalization (e.g., "1st" as "first" vs. "fir-st") across 24 supported locales.

### 1. Normalization Pipeline Overview

The normalization process is designed to be efficient by avoiding LLM calls for simple prose and using a tiered locale detection strategy to select the correct few-shot template.

#### 1.1 Heuristic Filtering (`needs_normalization`)
To minimize latency and API costs, the system first passes text through a heuristic filter. The `needs_normalization` method [fireredtts3/utils/llm_tn/text_normalizer.py:168-183]() checks for:
*   **Symbols/Digits**: Presence of characters in `_TN_SYMBOLS` (e.g., `0-9`, `$`, `€`, `%`, `+`) [fireredtts3/utils/llm_tn/text_normalizer.py:166-166]().
*   **Web Patterns**: URLs (`https://`, `www.`) or email addresses [fireredtts3/utils/llm_tn/text_normalizer.py:175-176]().
*   **Acronyms**: Uppercase sequences of 2+ letters [fireredtts3/utils/llm_tn/text_normalizer.py:177-178]().
*   **Roman Numerals**: Sequences like `IV`, `XIX`, `MCM` [fireredtts3/utils/llm_tn/text_normalizer.py:179-180]().
*   **Abbreviations**: Short letter sequences followed by a dot [fireredtts3/utils/llm_tn/text_normalizer.py:181-182]().

#### 1.2 Tiered Locale Detection
If normalization is required, the `detect_locale` method [fireredtts3/utils/llm_tn/text_normalizer.py:221-266]() determines the target language using a four-tier fallback mechanism:

1.  **Script Statistics**: The `_script_stats` function [fireredtts3/utils/llm_tn/text_normalizer.py:186-219]() uses Unicode block analysis to identify scripts like Han (Chinese), Kana (Japanese), Hangul (Korean), Cyrillic, Arabic, Thai, Devanagari, and Greek.
2.  **FastText LID**: If the script is ambiguous (primarily Latin), the system uses a Meta FastText language-id model (`lid.176.ftz`) [fireredtts3/utils/llm_tn/text_normalizer.py:35-47]().
3.  **Latin Stop-word Heuristics**: For short Latin snippets where FastText may fail, the system checks for language-specific characters (e.g., `ß` for German, `ñ` for Spanish) and common stop-words [fireredtts3/utils/llm_tn/text_normalizer.py:49-68]().
4.  **LLM Fallback**: If all else fails, a lightweight LLM call is made to identify the language [fireredtts3/utils/llm_tn/text_normalizer.py:255-263]().

**Sources:** [fireredtts3/utils/llm_tn/text_normalizer.py:35-68](), [fireredtts3/utils/llm_tn/text_normalizer.py:168-266]()

---

### 2. LLM Request Lifecycle

The `normalize` method [fireredtts3/utils/llm_tn/text_normalizer.py:297-333]() orchestrates the API interaction. It loads a locale-specific JSON template containing a system prompt and few-shot examples to guide the LLM's output.

#### Data Flow: Text to Normalized Output
The following diagram illustrates the transition from raw text to the final normalized string through the `TextNormalizer` class.

**Sequence: Text Normalization Request**
```mermaid
sequenceDiagram
    participant App as "Frontend/Core"
    participant TN as "TextNormalizer"
    participant FT as "FastText LID"
    participant API as "LLM API Gateway"

    App->>TN: normalize(text, locale=None)
    TN->>TN: needs_normalization(text)
    alt No normalization needed
        TN-->>App: return original text
    else Normalization needed
        TN->>TN: detect_locale(text)
        TN->>FT: _fasttext_locale(text)
        FT-->>TN: returns ISO code (e.g., "en")
        TN->>TN: _load_templates() (cached)
        TN->>TN: compose_payload(text, locale)
        loop Max Retries (3)
            TN->>API: POST /chat/completions
            API-->>TN: JSON Response (Normalized Text)
        end
        TN-->>App: return normalized_text
    end
```
**Sources:** [fireredtts3/utils/llm_tn/text_normalizer.py:116-154](), [fireredtts3/utils/llm_tn/text_normalizer.py:297-333](), [fireredtts3/utils/llm_tn/text_normalizer.py:343-385]()

---

### 3. API Configuration and CoT Suppression

The system is designed to work with OpenAI-compatible APIs, specifically optimized for DeepSeek and Qwen models which often utilize Chain-of-Thought (CoT) reasoning. To ensure the output is strictly the normalized text without internal monologue, the `_call_api` method [fireredtts3/utils/llm_tn/text_normalizer.py:343-385]() implements model-specific flags.

#### Configuration Parameters
Configuration is handled via environment variables defined in `.env` [.env.example:4-11]().

| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `LLM_TN_API_URL` | Base URL for the LLM gateway | `https://api.example.com/v1/chat/completions` |
| `LLM_TN_API_KEY` | Authentication key | `sk-xxxx...` |
| `LLM_TN_MODEL` | Target model name | `deepseek-v4-flash` or `qwen3-30b` |

#### CoT Suppression Logic
Depending on the `LLM_TN_MODEL` string, the payload is modified to disable "thinking" blocks:
*   **DeepSeek**: Sets `"thinking": {"type": "disabled"}` in the payload [fireredtts3/utils/llm_tn/text_normalizer.py:365-366]().
*   **Qwen**: Sets `"chat_template_kwargs": {"enable_thinking": False}` [fireredtts3/utils/llm_tn/text_normalizer.py:368-369]().

**Sources:** [.env.example:4-11](), [fireredtts3/utils/llm_tn/text_normalizer.py:22-24](), [fireredtts3/utils/llm_tn/text_normalizer.py:363-370]()

---

### 4. Template Architecture

Templates are stored as JSON files in `fireredtts3/utils/llm_tn/templates/` [fireredtts3/utils/llm_tn/text_normalizer.py:26-33](). Each template provides the necessary context for the LLM to perform high-quality zero-shot or few-shot normalization.

#### Template Structure
A typical locale template (e.g., `en-US.json`) contains:
1.  **System Prompt**: Instructions on how to handle specific NSW types (dates, currencies, etc.).
2.  **Examples**: A list of `{"input": "...", "output": "..."}` pairs showing desired transformations.

The `TextNormalizer` lazily loads and caches these templates in `self._templates` during initialization [fireredtts3/utils/llm_tn/text_normalizer.py:113-114](), [fireredtts3/utils/llm_tn/text_normalizer.py:156-161]().

**Entity Mapping: Code to Logic**
```mermaid
graph TD
    subgraph "Logic Entities"
        Heuristic["needs_normalization Filter"]
        LID["Locale Detection Pipeline"]
        PromptEng["Few-Shot Prompting"]
        Retry["Retry/Backoff Logic"]
    end

    subgraph "Code Entities (text_normalizer.py)"
        TN_Class["class TextNormalizer"]
        TN_Symbols["_TN_SYMBOLS"]
        FT_Func["_fasttext_locale"]
        Script_Func["_script_stats"]
        Call_API["_call_api"]
    end

    TN_Class --> TN_Symbols
    TN_Class --> FT_Func
    TN_Class --> Script_Func
    TN_Class --> Call_API

    TN_Symbols -.-> Heuristic
    FT_Func -.-> LID
    Script_Func -.-> LID
    PromptEng -.-> TN_Class
    Call_API -.-> Retry
```
**Sources:** [fireredtts3/utils/llm_tn/text_normalizer.py:71-114](), [fireredtts3/utils/llm_tn/text_normalizer.py:166-219](), [fireredtts3/utils/llm_tn/text_normalizer.py:343-385]()

---

### 5. Error Handling and Robustness

The `_call_api` method includes several safeguards to ensure stability in production:
*   **Timeouts**: Configurable request timeout (default 30s) [fireredtts3/utils/llm_tn/text_normalizer.py:82]().
*   **Retries**: Exponential backoff for 5xx errors or network glitches, up to `max_retries` [fireredtts3/utils/llm_tn/text_normalizer.py:375-384]().
*   **Thread Safety**: FastText model loading is protected by `threading.Lock` to prevent race conditions in multi-threaded environments [fireredtts3/utils/llm_tn/text_normalizer.py:112-134]().
*   **Unicode Normalization**: Input text is normalized to `NFKC` before processing to ensure consistent character representation [fireredtts3/utils/llm_tn/text_normalizer.py:307]().

**Sources:** [fireredtts3/utils/llm_tn/text_normalizer.py:82-134](), [fireredtts3/utils/llm_tn/text_normalizer.py:307-385]()

---

# Page: LLM TN Language Templates

# LLM TN Language Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/utils/llm_tn/templates/ar-SA.json
- fireredtts3/utils/llm_tn/templates/en-US.json
- fireredtts3/utils/llm_tn/templates/ja-JP.json
- fireredtts3/utils/llm_tn/templates/zh-CN.json

</details>



The Text Normalization (TN) system in FireRedTTS3 relies on Large Language Models (LLMs) to convert "written-form" text (e.g., "$100", "2023-10-12") into "spoken-form" text (e.g., "one hundred dollars", "October twelfth twenty twenty three"). To ensure consistency and high accuracy across diverse linguistic rules, the system utilizes per-locale JSON templates. These templates provide the necessary context, persona, and few-shot examples to steer the LLM's normalization behavior.

### 1. Template Structure and Schema

Each locale supported by FireRedTTS3 has a corresponding JSON file located in `fireredtts3/utils/llm_tn/templates/`. The templates follow a standardized schema designed to maximize the performance of instruction-following models (e.g., Qwen, DeepSeek, GPT-4o).

| Key | Type | Description |
| :--- | :--- | :--- |
| `locale` | String | The BCP 47 language tag (e.g., `en-US`, `zh-CN`). |
| `language_name` | String | The human-readable name of the language. |
| `system` | String | The system prompt defining the persona and specific normalization rules for the locale. |
| `examples` | List[Dict] | A collection of input/output pairs demonstrating the desired transformation. |

#### System Prompt Details
The `system` string acts as the primary instruction set. It typically includes:
*   **Persona Identification**: Instructing the model to act as an accurate text normalizer for a specific locale [fireredtts3/utils/llm_tn/templates/en-US.json:4-4]().
*   **Category Coverage**: Explicitly listing categories like Cardinal, Date, Currency, and Chemical Formulas to ensure the model attends to these entities [fireredtts3/utils/llm_tn/templates/ar-SA.json:4-4]().
*   **Formatting Rules**: Detailed instructions on how to handle acronyms (e.g., "spell out with spaces"), numbers (e.g., "digit-by-digit for phone numbers"), and symbols [fireredtts3/utils/llm_tn/templates/zh-CN.json:4-4]().
*   **Constraint Enforcement**: Strict requirements to output *only* the normalized text without explanations or conversational filler [fireredtts3/utils/llm_tn/templates/ja-JP.json:4-4]().

#### Few-Shot Examples
The `examples` list provides high-quality demonstrations. These are critical for handling edge cases where rules might be ambiguous. For instance, in `ja-JP.json`, examples demonstrate converting phone numbers into Kanji numerals while maintaining specific spacing [fireredtts3/utils/llm_tn/templates/ja-JP.json:7-7]().

**Sources:** [fireredtts3/utils/llm_tn/templates/ar-SA.json:1-13](), [fireredtts3/utils/llm_tn/templates/en-US.json:1-20](), [fireredtts3/utils/llm_tn/templates/ja-JP.json:1-25](), [fireredtts3/utils/llm_tn/templates/zh-CN.json:1-25]()

---

### 2. Supported Locales

FireRedTTS3 provides out-of-the-box support for 24 distinct locales. This wide range ensures that global applications can use the same LLM-based pipeline for text preparation.

| Region | Supported Locales |
| :--- | :--- |
| **Americas** | `en-US`, `es-MX`, `pt-BR` |
| **Asia-Pacific** | `zh-CN`, `ja-JP`, `ko-KR`, `hi-IN`, `id-ID`, `th-TH`, `vi-VN` |
| **Europe** | `cs-CZ`, `de-DE`, `el-GR`, `fi-FI`, `fr-FR`, `it-IT`, `lt-LT`, `nl-NL`, `pl-PL`, `ro-RO`, `ru-RU`, `tr-TR`, `uk-UA` |
| **Middle East** | `ar-SA` |

**Sources:** [fireredtts3/utils/llm_tn/text_normalizer.py:59-71]()

---

### 3. Implementation: Loading and Caching

The `TextNormalizer` class manages the lifecycle of these templates. At runtime, templates are loaded dynamically based on the detected language of the input text.

#### Data Flow: Template to LLM Prompt
The following diagram illustrates how the JSON files are transformed into a multi-turn conversation format for the LLM API.

**Template Loading Logic**
```mermaid
graph TD
    A["TextNormalizer._normalize_with_llm"] --> B["_load_template(locale)"]
    B --> C{Check self.templates cache}
    C -- "Miss" --> D["Read fireredtts3/utils/llm_tn/templates/{locale}.json"]
    D --> E["Store in self.templates dict"]
    C -- "Hit" --> F["Retrieve cached JSON"]
    E --> G["Construct ChatML/JSON payload"]
    F --> G
    G --> H["Add System Prompt"]
    H --> I["Iterate through Examples"]
    I --> J["Add User/Assistant pairs"]
    J --> K["Append final User Input"]
    K --> L["Call LLM API"]
```
**Sources:** [fireredtts3/utils/llm_tn/text_normalizer.py:289-299](), [fireredtts3/utils/llm_tn/text_normalizer.py:313-334]()

#### Key Code Entities

*   **`TextNormalizer.templates`**: A dictionary attribute used as an in-memory cache to store loaded JSON objects, preventing redundant disk I/O [fireredtts3/utils/llm_tn/text_normalizer.py:46-46]().
*   **`TextNormalizer._load_template()`**: The internal method responsible for resolving the file path and parsing the JSON content [fireredtts3/utils/llm_tn/text_normalizer.py:289-299]().
*   **Template Directory**: The system uses `os.path.dirname(__file__)` to locate the `templates/` folder relative to the `text_normalizer.py` file [fireredtts3/utils/llm_tn/text_normalizer.py:291-291]().

**Sources:** [fireredtts3/utils/llm_tn/text_normalizer.py:44-50](), [fireredtts3/utils/llm_tn/text_normalizer.py:289-299]()

---

### 4. Language-Specific Logic Examples

The templates capture nuance that rule-based systems often struggle with:

#### Japanese (`ja-JP`)
The `ja-JP` template includes a **CRITICAL** instruction to preserve existing Kanji/Hiragana while only converting digits and symbols to their spoken counterparts (often Kanji-based numerals like "二千二十四" for "2024"). This prevents the LLM from accidentally transcribing the entire sentence into Hiragana or Romaji [fireredtts3/utils/llm_tn/templates/ja-JP.json:4-4]().

#### Chinese (`zh-CN`)
The `zh-CN` template distinguishes between "reading by digit" (for years and phone numbers) and "reading by value" (for cardinal numbers like "six thousand"). It also handles Latin acronyms by inserting spaces between letters (e.g., "G P S"), which helps the downstream TTS model pronounce individual letters correctly [fireredtts3/utils/llm_tn/templates/zh-CN.json:4-4]().

#### English (`en-US`)
The `en-US` template focuses on verbalizing punctuation in specific contexts, such as converting "." to "dot" for URLs or "@" to "at" for email addresses [fireredtts3/utils/llm_tn/templates/en-US.json:4-4]().

**Sources:** [fireredtts3/utils/llm_tn/templates/ja-JP.json:4-4](), [fireredtts3/utils/llm_tn/templates/zh-CN.json:4-4](), [fireredtts3/utils/llm_tn/templates/en-US.json:4-4]()

---

# Page: WeText Rule-Based Normalizer and Tokenizer

# WeText Rule-Based Normalizer and Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/utils/text_normalize.py
- fireredtts3/utils/text_tokenizer.py

</details>



The FireRedTTS3 text frontend utilizes a hybrid normalization strategy. While many languages rely on LLM-based normalization, Chinese (zh) and English (en) utilize a high-performance rule-based system powered by **WeText**. This page details the implementation of the WeText-based normalizer, the specialized post-processing logic for CJK (Chinese, Japanese, Korean) scripts, and the custom tokenizer utility that extends standard HuggingFace tokenizers with TTS-specific control tokens.

## WeText Rule-Based Normalizer

The rule-based normalization pipeline is primarily managed within `fireredtts3/utils/text_normalize.py`. It provides a deterministic way to convert non-standard words (numbers, dates, currencies) into spoken forms for English and Chinese.

### Routing and Normalization Flow
The function `build_wetext_normalizer` initializes the `wetext.Normalizer` for the specified language [fireredtts3/utils/text_normalize.py:240-252](). During synthesis, the system applies several cleaning steps before and after the core normalization:

1.  **Symbol Reduction**: Full-width and non-standard symbols are mapped to ASCII equivalents using `_apply_symbol_reduction` [fireredtts3/utils/text_normalize.py:132-134]().
2.  **WeText Normalization**: The core `wetext` engine processes the text.
3.  **Space Cleaning**: The `clean_tn_spaces` function removes unnecessary spaces inserted between CJK characters or between CJK and Latin characters [fireredtts3/utils/text_normalize.py:91-103]().
4.  **Symbol Sanitization**: The `clean_wetext_output` function converts remaining unreadable symbols into commas or spaces to ensure smooth prosody [fireredtts3/utils/text_normalize.py:137-150]().

### CJK Routing Logic
For mixed-language inputs, the system uses regex-based routing to handle spacing. Specifically, it identifies CJK character ranges [fireredtts3/utils/text_normalize.py:85-88]() to prevent the normalizer from introducing English-style word boundaries into Chinese text.

| Pattern Type | Regex Identifier | Purpose |
| :--- | :--- | :--- |
| **CJK to CJK** | `_RE_CJK_SPACE_CJK` | Removes spaces between two Chinese characters. |
| **CJK to Latin** | `_RE_CJK_SPACE_LATIN` | Removes spaces between a Chinese character and a letter/digit. |
| **Latin to CJK** | `_RE_LATIN_SPACE_CJK` | Removes spaces between a letter/digit and a Chinese character. |

**Sources:** [fireredtts3/utils/text_normalize.py:85-103](), [fireredtts3/utils/text_normalize.py:137-150]()

## Code Entity Map: Normalization Pipeline

This diagram bridges the natural language concepts of "Text Cleaning" to the specific Python functions and regex objects in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Text Input"]
        B["Cleaned Text"]
        C["Normalized Text"]
        D["Final TTS Tokens"]
    end

    subgraph "Code Entity Space (fireredtts3/utils/text_normalize.py)"
        E["preprocess_text()"]
        F["clean_markdown()"]
        G["build_wetext_normalizer()"]
        H["clean_tn_spaces()"]
        I["_RE_CJK_SPACE_CJK"]
        J["clean_wetext_output()"]
    end

    A --> E
    E --> F
    F --> G
    G --> H
    H -- "Uses" --> I
    H --> J
    J --> B
    B --> C
    C --> D
```
**Sources:** [fireredtts3/utils/text_normalize.py:21-44](), [fireredtts3/utils/text_normalize.py:50-73](), [fireredtts3/utils/text_normalize.py:91-103](), [fireredtts3/utils/text_normalize.py:240-252]()

## Extended Text Tokenizer

The `load_text_tokenizer` utility in `fireredtts3/utils/text_tokenizer.py` extends the base `AutoTokenizer` from the Transformers library. It injects a large set of special tokens required for multi-lingual, multi-dialect, and instruction-following TTS tasks.

### Special Token Categories
The tokenizer includes several distinct groups of tokens:

*   **Language Tags**: 24 tags such as `<|Chinese|>`, `<|English|>`, and `<|Hindi|>` defined in `MULTI_LANG_TAGS` [fireredtts3/utils/text_tokenizer.py:5-14]().
*   **Dialect Tags**: 21 Chinese dialect tags such as `<|ZH_Shanghai|>` and `<|ZH_Sichuan|>` defined in `MULTI_DIALECT_TAGS` [fireredtts3/utils/text_tokenizer.py:16-24]().
*   **Control Tokens**:
    *   `sosp` / `eosp`: Start/End of Speaker Prompt [fireredtts3/utils/text_tokenizer.py:34-35]().
    *   `sot` / `eot`: Start/End of Text [fireredtts3/utils/text_tokenizer.py:41-42]().
    *   `ASR` / `TTS`: Task-specific identifiers [fireredtts3/utils/text_tokenizer.py:45-46]().
*   **Placeholder Tokens**: 256 placeholder tokens (`<|placeholder_001|>` to `<|placeholder_256|>`) reserved for future use or internal representation [fireredtts3/utils/text_tokenizer.py:50-249]().
*   **SpeechEdit CoT Tokens**: Specialized tokens for SpeechEdit tasks, including `<|thought|>` for Chain-of-Thought reasoning and modification tags like `<|insert|>` or `<|speed|>` [fireredtts3/utils/text_tokenizer.py:251-252]().

### Tokenizer Initialization Logic
The `load_text_tokenizer` function performs the following steps:
1.  Loads the base tokenizer from `tokenizer_dir` [fireredtts3/utils/text_tokenizer.py:28-30]().
2.  Aggregates all special token lists [fireredtts3/utils/text_tokenizer.py:252]().
3.  Filters out tokens already present in the existing vocabulary to avoid duplicates [fireredtts3/utils/text_tokenizer.py:252]().
4.  Adds the new tokens to the tokenizer instance [fireredtts3/utils/text_tokenizer.py:252]().

**Sources:** [fireredtts3/utils/text_tokenizer.py:27-252]()

## Code Entity Map: Tokenizer Structure

This diagram maps the system's token requirements to the constants and functions defined in `text_tokenizer.py`.

```mermaid
graph LR
    subgraph "Tokenizer Utility"
        LT["load_text_tokenizer()"]
    end

    subgraph "Token Sets"
        MLT["MULTI_LANG_TAGS"]
        MDT["MULTI_DIALECT_TAGS"]
        ST["special_tokens (List)"]
    end

    subgraph "Specific Tokens"
        T1["&lt;|sosp|&gt; / &lt;|eosp|&gt;"]
        T2["&lt;|thought|&gt;"]
        T3["&lt;|placeholder_nnn|&gt;"]
    end

    LT -- "Aggregates" --> MLT
    LT -- "Aggregates" --> MDT
    LT -- "Defines" --> ST
    ST -- "Contains" --> T1
    ST -- "Contains" --> T2
    ST -- "Contains" --> T3
```
**Sources:** [fireredtts3/utils/text_tokenizer.py:5-24](), [fireredtts3/utils/text_tokenizer.py:33-252]()

## Data Flow: Raw Text to Token IDs

The following table summarizes the transformation steps for a typical input string.

| Step | Function/Entity | Result Example |
| :--- | :--- | :--- |
| **Input** | User String | `"Hello, it's 2024!"` |
| **Clean** | `clean_text` | `"Hello, it's 2024!"` (Stripped whitespace/markdown) |
| **Normalize** | `wetext.Normalizer` | `"Hello, it's twenty twenty four!"` |
| **Post-Process** | `clean_wetext_output` | `"Hello, it's twenty twenty four"` |
| **Tokenize** | `text_tokenizer.encode` | `[102, 4532, 12, ...]` (Includes language tags) |

**Sources:** [fireredtts3/utils/text_normalize.py:153-176](), [fireredtts3/utils/text_normalize.py:240-252](), [fireredtts3/utils/text_tokenizer.py:27-30]()

---

# Page: ChatML Prompt Formatting

# ChatML Prompt Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/llm/fireredtts3_instruct.py
- fireredtts3/utils/chatml.py

</details>



The `FireRedTTS3Instruct` model utilizes a multimodal ChatML (Chat Markup Language) format to represent text instructions, audio latent sequences, and Chain-of-Thought (CoT) reasoning. The formatting logic resides in `fireredtts3/utils/chatml.py`, which transforms raw text and latent lengths into structured strings compatible with the Qwen3 backbone [fireredtts3/utils/chatml.py:1-118]().

## Multimodal ChatML Structure

The system uses a standard ChatML structure consisting of `<|im_start|>` and `<|im_end|>` tags to delineate roles (`system`, `user`, `assistant`) [fireredtts3/utils/chatml.py:64-75](). Audio latents are represented as sequences of placeholder tokens wrapped in start-of-speech (`<|sosp|>`) and end-of-speech (`<|eosp|>`) tags [fireredtts3/utils/chatml.py:73]().

### Latent Padding Tokens
To allow the LLM to process and generate audio patches, specific placeholder tokens are used in the prompt string. These are later replaced by actual latent embeddings in the model's `PatchEncoder` [fireredtts3/llm/fireredtts3_instruct.py:107-115]().

| Token Symbol | ID | Constant Name | Purpose |
|:---|:---|:---|:---|
| `<|image_pad|>` | 151655 | `CHATML_LATENT_IN_PAD_SYM` | Placeholder for input audio latents (e.g., reference prompts) [fireredtts3/utils/chatml.py:4-5](). |
| `<|video_pad|>` | 151656 | `CHATML_LATENT_OUT_PAD_SYM` | Placeholder for output audio latents to be generated [fireredtts3/utils/chatml.py:6-7](). |

### The `convert_to_chatml` Function
The core utility `convert_to_chatml` constructs the message list and joins them into a single string. It automatically appends a `/no_think` suffix to user inputs for Qwen3 compatibility and wraps the assistant's response in `<think>` tags for Instruct tasks [fireredtts3/utils/chatml.py:29-47]().

**Sources:** [fireredtts3/utils/chatml.py:10-77](), [fireredtts3/llm/fireredtts3_instruct.py:22-29]()

## Task-Specific Prompt Composition

FireRedTTS3 supports four primary instruction-driven tasks. Each task has a specialized composition function that formats the prompt to guide the LLM's behavior.

### 1. Text-to-Speech (TTS) / Zero-Shot Cloning
The `compose_generate_input_tts` function prepares the model for standard synthesis using a reference audio prompt.

*   **Instruction:** "Convert text to speech."
*   **Logic:** It treats the reference audio as an output target prefix to maintain continuity in the AR loop [fireredtts3/utils/chatml.py:85-88]().

### 2. Voice Design
Used for generating audio from natural language descriptions (e.g., "A deep, raspy male voice").

*   **Instruction:** Chinese prompt requesting voice attribute extraction followed by synthesis.
*   **Logic:** It starts the assistant response with `<|sot|>` (start-of-text) to trigger the CoT reasoning phase where the model describes the voice before generating audio [fireredtts3/utils/chatml.py:91-98]().

### 3. Semantic Editing
Handles insertion, deletion, or substitution of speech content.

*   **Instruction:** "Identify the content of the audio."
*   **Logic:** It includes `latent_in_len` to place the source audio in the `user` message, allowing the model to "listen" before editing [fireredtts3/utils/chatml.py:101-108]().

### 4. Acoustic Editing
Modifies prosodic features like speed, pitch, or volume without changing the text content.

*   **Instruction:** Direct user instruction (e.g., "Speak faster").
*   **Logic:** Places source audio in the input and prepares the output buffer for a new latent sequence [fireredtts3/utils/chatml.py:111-117]().

**Sources:** [fireredtts3/utils/chatml.py:80-117]()

## Data Flow: From Text to Embeddings

The following diagrams illustrate how natural language instructions and audio placeholders are transformed into the tensor space required by the `FireRedTTS3InstructCore`.

### Prompt Construction Flow
This diagram shows how `fireredtts3/utils/chatml.py` bridges the gap between natural language strings and the formatted ChatML structure.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserText["User Text/Instruction"]
        RefAudio["Reference Audio Latents"]
    end

    subgraph "Code Entity Space (chatml.py)"
        C_TTS["compose_generate_input_tts()"]
        C_VD["compose_generate_input_voice_design()"]
        C_SE["compose_generate_input_semantic_edit()"]
        Conv["convert_to_chatml()"]
    end

    UserText --> C_TTS
    UserText --> C_VD
    UserText --> C_SE
    
    C_TTS --> Conv
    C_VD --> Conv
    C_SE --> Conv

    Conv --> ChatMLString["Formatted ChatML String"]
    ChatMLString --> Tokenizer["load_text_tokenizer()"]
    Tokenizer --> TokenIDs["Token ID Sequence"]
```
**Sources:** [fireredtts3/utils/chatml.py:80-117](), [fireredtts3/utils/text_tokenizer.py:113-134]()

### Multimodal Embedding Integration
This diagram details how the `FireRedTTS3InstructCore` processes the formatted ChatML tokens, specifically handling the transition from placeholder tokens to audio latent embeddings.

```mermaid
graph LR
    subgraph "Token Sequence"
        T_SYS["System Prompt Tokens"]
        T_USR["User Text Tokens"]
        T_PAD["CHATML_LATENT_IN_PAD_ID"]
        T_ASST["Assistant CoT Tokens"]
    end

    subgraph "FireRedTTS3InstructCore Logic"
        LLM_Emb["backbone_llm.model.embed_tokens"]
        P_Enc["PatchEncoder"]
        Cat["torch.cat (Embedding Space)"]
    end

    T_SYS --> LLM_Emb
    T_USR --> LLM_Emb
    T_ASST --> LLM_Emb
    
    T_PAD -- "Index Lookup" --> LatentData["RedAE Latent Patches"]
    LatentData --> P_Enc
    
    LLM_Emb --> Cat
    P_Enc --> Cat
    
    Cat --> Backbone["backbone_llm.model.forward()"]
```
**Sources:** [fireredtts3/llm/fireredtts3_instruct.py:101-152](), [fireredtts3/utils/chatml.py:5-7]()

## Handling CoT and Special Tokens

The ChatML implementation specifically manages the transition between text reasoning and audio generation using special control tokens:

1.  **`<|sot|>` / `<|eot|>`**: Wraps the semantic text or Chain-of-Thought reasoning generated by the LLM [fireredtts3/utils/chatml.py:47]().
2.  **`/no_think`**: A mandatory suffix for Qwen3-Instruct models to ensure correct behavior during the user-to-assistant transition [fireredtts3/utils/chatml.py:29]().
3.  **Tag Removal**: The `compose_generate_input_*` functions frequently use `.removesuffix()` to strip trailing `<|im_end|>` or `<|eosp|>` tags. This allows the autoregressive generation to start exactly at the point where the model needs to begin producing content (either text reasoning or audio latents) [fireredtts3/utils/chatml.py:87, 97, 107, 116]().

**Sources:** [fireredtts3/utils/chatml.py:29-117]()

---

# Page: Utilities and Infrastructure

# 7. Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- assets/firered_logo.png
- fireredtts3/utils/utils.py

</details>



This section covers the foundational infrastructure and utility functions that support the FireRedTTS3 codebase. It details the project's physical organization, licensing, and the mechanisms used to ensure deterministic behavior across different hardware configurations.

## Overview

The infrastructure of FireRedTTS3 is designed to support high-performance inference and reproducible research. The project follows a modular layout that separates core model logic from supporting assets and evaluation data. Key utilities like `fix_seed` facilitate consistent results during zero-shot voice cloning and instruction-driven synthesis.

### Project Organization
The repository is structured to separate the Python package logic from large binary assets and evaluation datasets:
*   **`fireredtts3/`**: The primary source code directory containing the model architectures (LLM, DiT, RedAE) and text processing pipelines.
*   **`pretrained_models/`**: Reserved for model checkpoints. This directory is excluded from version control via `.gitignore` [/.gitignore:13-13]().
*   **`data/`**: Used for evaluation datasets and test audio samples [/.gitignore:16-17]().
*   **`assets/`**: Contains documentation media, including the system architecture diagrams and the project logo [/assets/firered_logo.png:1-25]().

### Reproducibility Utility
To ensure that synthesis results are consistent across runs, the system provides a centralized seeding utility. The `fix_seed` function synchronizes randomness across the Python standard library and PyTorch's CPU and GPU backends.

```python
def fix_seed(seed: int):
    random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
```
**Sources:** [fireredtts3/utils/utils.py:5-9]()

### Licensing
FireRedTTS3 is distributed under the **Apache License, Version 2.0**. This allows for broad use, reproduction, and distribution, provided that the terms regarding copyright notices and liability are met [LICENSE:1-128]().

---

## Bridge: Infrastructure to Code

The following diagram maps the physical directory structure and utility functions to their roles within the execution environment.

**Infrastructure and Layout Map**
```mermaid
graph TD
    subgraph Repository_Root ["Repository Root"]
        LICENSE["LICENSE (Apache 2.0)"]
        GITIGNORE[".gitignore"]
        ENV[".env / .env.example"]
    end

    subgraph Source_Code ["fireredtts3/ Package"]
        CORE["core.py (API Entry)"]
        UTILS["utils/utils.py"]
        FIXSEED["fix_seed(seed)"]
    end

    subgraph Storage ["External Directories"]
        PRETRAINED["pretrained_models/ (Checkpoints)"]
        DATA["data/ (Eval Sets)"]
        ASSETS["assets/ (Diagrams/Logos)"]
    end

    CORE --> FIXSEED
    FIXSEED -->|"Sets"| TORCH["torch.cuda.manual_seed_all"]
    FIXSEED -->|"Sets"| PYRAND["random.seed"]
    CORE -->|"Loads from"| PRETRAINED
```
**Sources:** [fireredtts3/utils/utils.py:5-9](), [/.gitignore:9-17](), [LICENSE:1-5]()

---

## Child Pages

### [Project Layout and Configuration](#7.1)
Detailed breakdown of the repository structure. Covers the internal organization of the `fireredtts3/` package (LLM, CAMP++, RedAE, and Utils sub-modules) and the environment configuration system using `.env` for managing LLM-based Text Normalization (TN) API credentials.
*   **Key Files**: `.env.example`, `fireredtts3/core.py`.

### [Dependencies and Hardware Requirements](#7.2)
Technical specifications for the execution environment. Documents the specific versions of PyTorch (2.8+), Transformers (5.6+), and FlashAttention2 required for optimal performance. Includes hardware recommendations for GPU VRAM and multi-GPU seed synchronization details.
*   **Key Files**: `requirements.txt`, `fireredtts3/utils/utils.py`.

---

# Page: Project Layout and Configuration

# Project Layout and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .gitignore
- requirements.txt

</details>



This page details the structural organization of the FireRedTTS3 repository, the role of each sub-package, and the configuration system used to manage environment variables and pretrained checkpoints. The project is organized as a modular Python package designed for high-performance speech synthesis and instruction-following tasks.

## Repository Structure

The repository follows a standard layout for deep learning projects, separating the core library logic from external assets, evaluation data, and model weights.

### Directory Tree

| Path | Description |
| :--- | :--- |
| `fireredtts3/` | The primary Python package containing all model architectures and logic. |
| `assets/` | Documentation assets, including the system architecture diagram and project logo. |
| `data/` | Directory reserved for evaluation datasets and test inputs. |
| `pretrained_models/` | Local storage for model checkpoints (RedAE, CAM++, LLM-DiT). |
| `.env.example` | Template for configuring LLM Text Normalization (TN) API credentials. |
| `requirements.txt` | List of Python dependencies including PyTorch 2.8 and FlashAttention. |

**Sources:**
- [.gitignore:1-17]()
- [.env.example:1-11]()
- [requirements.txt:1-11]()

---

## The `fireredtts3/` Package Layout

The `fireredtts3/` directory is the core of the repository. It is divided into functional modules that handle specific parts of the synthesis pipeline, from audio encoding to text normalization.

### Package Components

*   **`core.py`**: The main entry point for the library. It defines the high-level API classes `FireRedTTS3` (Base model) and `FireRedTTS3Instruct`.
*   **`llm/`**: Contains the transformer backbone and Diffusion Transformer (DiT) implementations. This includes the `FireRedTTS3BaseCore` and `FireRedTTS3InstructCore` classes, as well as the flow-matching logic.
*   **`campp/`**: Houses the **CAM++** speaker embedding subsystem. It includes the `CAMPPlus` model definition and the `CamppEmbedding` wrapper for extracting 512-dimensional speaker vectors.
*   **`redae/`**: Contains the **RedAE** (Audio Autoencoder) implementation, including the transformer-based encoder/decoder and the `ISTFTHead` for waveform reconstruction.
*   **`utils/`**: A collection of utility modules:
    *   `chatml.py`: Logic for formatting multimodal prompts into ChatML format.
    *   `llm_tn/`: The LLM-based Text Normalization system, including locale templates and the `TextNormalizer` class.
    *   `text_normalize.py`: Rule-based text cleaning, sanitization, and paragraph segmentation.

### Data Flow Overview

The following diagram bridges the logical components described above to their specific code entities and demonstrates how data flows through the package structure during a synthesis request.

**System Data Flow and Code Entities**

```mermaid
graph TD
    subgraph "Input Layer"
        RAW_TEXT["Raw Text Input"]
        REF_AUDIO["Reference Audio"]
    end

    subgraph "fireredtts3/utils/"
        TN["TextNormalizer (llm_tn/text_normalizer.py)"]
        CLEAN["preprocess_text (text_normalize.py)"]
        CHAT["convert_to_chatml (chatml.py)"]
    end

    subgraph "fireredtts3/campp/"
        CAMPP["CamppEmbedding (campp_embedding.py)"]
    end

    subgraph "fireredtts3/llm/"
        BACKBONE["FireRedTTS3InstructCore (model.py)"]
        DIT["DiT (dit.py)"]
    end

    subgraph "fireredtts3/redae/"
        REDAE["RedAE (model.py)"]
    end

    RAW_TEXT --> CLEAN
    CLEAN --> TN
    TN --> CHAT
    REF_AUDIO --> CAMPP
    CAMPP --> BACKBONE
    CHAT --> BACKBONE
    BACKBONE --> DIT
    DIT --> REDAE
    REDAE --> OUTPUT["Synthesized Waveform"]
```

**Sources:**
- [fireredtts3/core.py]()
- [fireredtts3/llm/]()
- [fireredtts3/campp/]()
- [fireredtts3/redae/]()
- [fireredtts3/utils/chatml.py]()

---

## Pretrained Models and Data

The repository uses specific directories for heavy binary assets and evaluation data, which are excluded from version control via `.gitignore`.

### `pretrained_models/`
This directory is the expected location for all model weights. The system typically expects subdirectories for:
*   **RedAE**: The audio codec weights.
*   **CAM++**: The speaker embedding model weights.
*   **LLM-DiT**: The main backbone weights for either the Base or Instruct variants.

### `data/`
Used for storing evaluation datasets, such as ground-truth audio and text pairs for benchmarking synthesis quality.

**Sources:**
- [.gitignore:12-17]()

---

## Configuration System (.env)

FireRedTTS3 utilizes a `.env` file for configuring external API dependencies, specifically for the **LLM Text Normalization (TN)** module. This module requires access to a high-quality LLM (like Qwen or DeepSeek) to normalize complex text patterns before they are passed to the TTS backbone.

### Configuration Parameters

Users must copy `.env.example` to `.env` and populate the following variables:

| Variable | Description | Example / Recommended Value |
| :--- | :--- | :--- |
| `LLM_TN_API_URL` | The base URL for an OpenAI-compatible API gateway. | `https://api.deepseek.com/chat/completions` |
| `LLM_TN_API_KEY` | The API key for the LLM service. | `sk-xxxxxxxxxxxx` |
| `LLM_TN_MODEL` | The specific model to use for TN tasks. | `deepseek-v4-flash` or `qwen3-30b-a3b` |

### CoT Suppression Logic
The system automatically detects the model provider from the `LLM_TN_MODEL` string to disable Chain-of-Thought (CoT) output, ensuring the API returns clean, parseable JSON:
*   **DeepSeek**: Sets `"thinking": {"type": "disabled"}` in the request body [[.env.example:9]]().
*   **Qwen**: Sets `"chat_template_kwargs": {"enable_thinking": False}` [[.env.example:10]]().

**Sources:**
- [.env.example:1-11]()

---

## Dependency Management

The `requirements.txt` file specifies the technical stack required to run the models efficiently. Key dependencies include:

*   **PyTorch & Torchaudio (2.8.0)**: The primary tensor and audio processing frameworks [[requirements.txt:1-2]]().
*   **FlashAttention (2.8.3)**: Required for memory-efficient and fast transformer attention computations [[requirements.txt:4]]().
*   **Transformers (5.6.2)**: Provides the underlying Qwen3 architecture components [[requirements.txt:5]]().
*   **WeText & FastText**: Used by the text frontend for rule-based normalization and language detection [[requirements.txt:9-10]]().
*   **Dotenv**: Used to load the `.env` configuration file [[requirements.txt:7]]().

**Sources:**
- [requirements.txt:1-11]()

---

# Page: Dependencies and Hardware Requirements

# Dependencies and Hardware Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/utils/utils.py
- requirements.txt

</details>



This page details the software dependencies and hardware prerequisites for running FireRedTTS3. The system relies on modern deep learning libraries and specific GPU kernels to achieve real-time synthesis and high-fidelity audio generation.

## Software Dependencies

FireRedTTS3 specifies exact versions for core libraries to ensure compatibility with its architectural components, such as the Qwen3-based LLM and the Flow-Matching DiT.

### Core Frameworks
*   **PyTorch 2.8.0 & Torchaudio 2.8.0**: Provides the foundational tensor operations and audio signal processing utilities. Torchaudio is specifically used for feature extraction (Mel-spectrograms) in the CAM++ speaker embedding module and waveform manipulation in the RedAE vocoder [requirements.txt:1-2]().
*   **Torchcodec 0.7.0**: Utilized for efficient audio decoding and handling of compressed audio formats during inference and data loading [requirements.txt:3]().

### Model Components & Transformers
*   **Transformers 5.6.2**: Used to implement the `FireRedTTS3BaseCore` and `FireRedTTS3InstructCore` backbones. The codebase extends standard Transformer architectures to support multimodal inputs (text tokens + audio latent patches) [requirements.txt:5]().
*   **Flash-Attn 2.8.3**: Implements FlashAttention-2, which is critical for the long-context requirements of TTS. It reduces memory footprint and increases speed during the autoregressive generation of audio latents [requirements.txt:4]().
*   **Einops 0.8.2**: Employed extensively for tensor reshaping and axis manipulation, particularly in the `PatchEncoder` where audio latents are aggregated, and in the `DiTBlock` for handling spatial-temporal dimensions [requirements.txt:6]().

### Text Processing & Frontend
*   **WeText**: Used in the rule-based normalization pipeline for Chinese and English. It handles tasks like expanding numbers, dates, and currency into spoken forms [requirements.txt:9]().
*   **FastText**: Integrated into the `TextNormalizer` for language identification. It helps route input text to the correct locale-specific normalization template [requirements.txt:10]().
*   **Faster-Whisper**: Provides efficient speech-to-text capabilities, primarily used in the Speech Editing tasks (Semantic/Acoustic) to transcribe and align existing audio prompts for precise manipulation [requirements.txt:11]().

### Dependency Mapping
The following diagram illustrates how external libraries are mapped to specific system modules within the `fireredtts3/` package.

**Dependency-to-Module Mapping**
```mermaid
graph TD
    subgraph "External Libraries"
        A["torch / torchaudio"]
        B["flash_attn"]
        C["transformers"]
        D["wetext"]
        E["fasttext"]
        F["faster-whisper"]
    end

    subgraph "FireRedTTS3 Modules"
        M1["redae/ (Vocoder)"]
        M2["llm/ (Qwen3 Backbone)"]
        M3["campp/ (Speaker Embedding)"]
        M4["utils/llm_tn/ (Frontend)"]
        M5["core.py (Orchestration)"]
    end

    A --> M1
    A --> M3
    B --> M2
    C --> M2
    D --> M4
    E --> M4
    F --> M5
```
Sources: [requirements.txt:1-11]()

## Hardware Requirements

### GPU Requirements and FlashAttention-2
FireRedTTS3 is optimized for NVIDIA GPUs. Due to the hard dependency on `flash_attn` [requirements.txt:4](), the system requires hardware that supports **FlashAttention-2**. 

*   **Architecture Support**: NVIDIA Ampere (A100), Ada Lovelace (RTX 40-series), or Hopper (H100) architectures are recommended for optimal performance. Legacy architectures (Turing/Volta) may experience reduced efficiency or lack support for specific kernels required by the `transformers` 5.6.2 integration.
*   **VRAM**: For the Instruct model, which involves CoT planning and multi-segment generation, a minimum of 16GB VRAM is recommended to accommodate the LLM backbone, the RedAE latents, and the DiT diffusion process.

### Reproducibility and Multi-GPU Synchronization
To ensure consistent output during synthesis, the system provides a centralized seed management utility.

#### Seed Management Implementation
The `fix_seed` function in `fireredtts3/utils/utils.py` synchronizes randomness across the Python environment and all available GPU devices. This is critical for the DiT's flow-matching solver, as deterministic noise initialization is required for reproducible audio samples.

```python
def fix_seed(seed: int):
    random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
```

**Seed Synchronization Flow**
```mermaid
sequenceDiagram
    participant U as User/Core.py
    participant S as fix_seed (utils.py)
    participant R as Python Random
    participant TC as torch.cuda
    participant TCA as torch.cuda.manual_seed_all

    U->>S: Calls fix_seed(seed)
    S->>R: Sets global python seed
    S->>TC: Sets seed for current GPU device
    S->>TCA: Synchronizes seed across all available GPUs
    Note over TCA: Essential for Multi-GPU Inference/Training
```
Sources: [fireredtts3/utils/utils.py:5-9]()

## Environment Configuration
The system uses `python-dotenv` to manage external API credentials (such as OpenAI-compatible keys for the LLM-based Text Normalizer) [requirements.txt:7](). Users must provide a `.env` file based on `.env.example` to ensure the `TextNormalizer` can perform zero-shot or few-shot normalization during the text frontend phase.

Sources: [requirements.txt:7-8]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- fireredtts3/campp/DTDNN.py
- fireredtts3/llm/dit.py
- fireredtts3/llm/fireredtts3_base.py
- fireredtts3/llm/fireredtts3_instruct.py
- fireredtts3/llm/patch_encoder.py
- fireredtts3/llm/rotary_embedding.py
- fireredtts3/redae/redae.py
- fireredtts3/utils/chatml.py
- fireredtts3/utils/text_tokenizer.py

</details>



This glossary defines technical terms, architectural components, and domain-specific concepts used within the FireRedTTS3 codebase. It serves as a reference for engineers to map conceptual terminology to specific implementation details and classes.

## Core Architectural Components

### RedAE (Audio Autoencoder)
The neural vocoder and feature extractor used to bridge the gap between continuous waveforms and discrete-like latent representations. It performs both encoding (audio to latents) and decoding (latents to audio).
*   **Implementation**: `RedAE` class in [fireredtts3/redae/redae.py:236-247]().
*   **Encoding**: Patchifies 24kHz audio and uses Qwen3-based transformer blocks with CLS-token downsampling to produce 64-dimensional latents at 25Hz [fireredtts3/redae/redae.py:81-102]().
*   **Decoding**: Uses an `ISTFTHead` to reconstruct the waveform from latents via Inverse Short-Time Fourier Transform [fireredtts3/redae/redae.py:182-205]().

### LLM Backbone
 the autoregressive (AR) transformer core that predicts the next "patch" of audio hidden states based on a prefix of text and history audio.
*   **Base Variant**: `FireRedTTS3BaseCore` uses a `Qwen3Model` for causal modeling [fireredtts3/llm/fireredtts3_base.py:92-134]().
*   **Instruct Variant**: `FireRedTTS3InstructCore` uses `Qwen3ForCausalLM` to support text-based CoT (Chain of Thought) planning and instruction following [fireredtts3/llm/fireredtts3_instruct.py:94-133]().

### DiT (Diffusion Transformer)
A flow-matching decoder that takes the hidden states from the LLM Backbone and denoises audio latent patches.
*   **Implementation**: `DiT` class in [fireredtts3/llm/dit.py:152-175]().
*   **Mechanism**: Uses `DiTBlock` modules containing Attention, Convolution (for temporal bias), and Feed-Forward layers, modulated by timestep embeddings via `adaLN_modulation` [fireredtts3/llm/dit.py:90-119]().

### PatchEncoder
A module that aggregates multiple `RedAE` latent frames into a single token suitable for the LLM Backbone's input sequence.
*   **Implementation**: `PatchEncoder` in [fireredtts3/llm/patch_encoder.py:9-40]().
*   **Operation**: It reshapes input latents into groups defined by `patch_size` (default 4), prepends a `[CLS]` token, and processes them through `DiTBlocks` before projecting the `[CLS]` token to the LLM's hidden dimension [fireredtts3/llm/patch_encoder.py:41-64]().

### CAM++ Speaker Embedding
A 512-dimensional vector representing speaker identity, extracted from reference audio.
*   **Implementation**: `CAMPPlus` model in [fireredtts3/campp/DTDNN.py:58-118]().
*   **Wrapper**: `CamppEmbedding` handles Mel-filterbank extraction and model inference [fireredtts3/campp/campp.py:14-23]().

---

## Data Flow and Terminology

### Natural Language to Code Entity Mapping

The following diagram maps the logical synthesis flow to the specific classes and methods in the codebase.

**Synthesis Pipeline Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Input Text & Audio Prompt"]
    B["Instruction (Instruct Model)"]
    end

    subgraph "Code Entity Space (fireredtts3/core.py)"
    C["FireRedTTS3.generate()"]
    D["FireRedTTS3Instruct.generate_voice_design()"]
    end

    subgraph "Model Backbone (fireredtts3/llm/)"
    E["FireRedTTS3BaseCore._backbone_one_step()"]
    F["FireRedTTS3BaseCore._flow_one_step()"]
    G["PatchEncoder.forward()"]
    H["DiT.forward()"]
    end

    subgraph "Audio Processing (fireredtts3/redae/)"
    I["RedAE.encode()"]
    J["RedAE.decode()"]
    end

    A --> C
    B --> D
    C --> I
    I --> G
    G --> E
    E --> F
    F --> H
    H --> J
```
**Sources**: [fireredtts3/core.py:100-145](), [fireredtts3/llm/fireredtts3_base.py:143-189](), [fireredtts3/redae/redae.py:252-270]()

### Key Domain Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Latents** | The continuous 64-dim representations produced by RedAE. | `redae_dim` in [fireredtts3/llm/fireredtts3_base.py:56]() |
| **Patch** | A group of 4 latent frames (160ms of audio) treated as a single unit by the LLM. | `patch_size` in [fireredtts3/llm/patch_encoder.py:16]() |
| **Flow-Matching** | The ODE-based generative framework used in the DiT to transform noise to latents. | `_flow_one_step` in [fireredtts3/llm/fireredtts3_base.py:156]() |
| **ChatML** | The prompt format used to interleave text and audio placeholders for the Instruct model. | `convert_to_chatml` in [fireredtts3/utils/chatml.py:10]() |
| **TN (Text Normalization)** | The process of converting symbols/numbers to spoken words (e.g., "100" -> "one hundred"). | `TextNormalizer` in [fireredtts3/utils/llm_tn/text_normalizer.py:24]() |
| **RoPE** | Rotary Positional Embeddings used in attention layers for relative position awareness. | `RotaryEmbedding` in [fireredtts3/llm/rotary_embedding.py:8]() |

---

## System Interaction Diagram

This diagram bridges the conceptual "User Task" to the underlying "Code Modules".

**User Task to Code Module Bridge**
```mermaid
graph LR
    subgraph "User Interaction"
    Task1["Voice Cloning"]
    Task2["Voice Design"]
    Task3["Speech Editing"]
    end

    subgraph "Frontend & Utils"
    FE["TextFrontendMixin"]
    TN["TextNormalizer"]
    ML["chatml.py"]
    end

    subgraph "Neural Backends"
    LLM["Qwen3Model"]
    DIT_MOD["DiT"]
    AE["RedAE"]
    CP["CAMPPlus"]
    end

    Task1 --> FE
    Task2 --> ML
    Task3 --> ML
    FE --> TN
    TN --> LLM
    ML --> LLM
    LLM --> DIT_MOD
    CP --"spk_emb"--> DIT_MOD
    DIT_MOD --> AE
```
**Sources**: [fireredtts3/core.py:30-45](), [fireredtts3/utils/chatml.py:80-117](), [fireredtts3/llm/fireredtts3_base.py:118-126]()

---

## Technical Constants

*   **Sample Rate**: 24,000 Hz for the main synthesis pipeline [fireredtts3/redae/redae.py:88]().
*   **Latent Frequency**: 25 Hz (one 64-dim vector per 40ms) [fireredtts3/redae/redae.py:100]().
*   **Speaker Embedding Dim**: 512 [fireredtts3/campp/DTDNN.py:61]().
*   **LLM Hidden Size**: 2048 (Qwen3-1.7B) [fireredtts3/llm/fireredtts3_base.py:30]().
*   **Stop Threshold**: Probability threshold (default 0.5) to terminate AR generation [fireredtts3/llm/fireredtts3_base.py:246]().

**Sources**: [fireredtts3/redae/redae.py:81-110](), [fireredtts3/llm/fireredtts3_base.py:20-50](), [fireredtts3/campp/DTDNN.py:58-80]()