# Page: CosyVoice Overview

# CosyVoice Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [FAQ.md](FAQ.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [asset/dingding.png](asset/dingding.png)
- [cosyvoice/__init__.py](cosyvoice/__init__.py)
- [cosyvoice/cli/__init__.py](cosyvoice/cli/__init__.py)
- [examples/libritts/cosyvoice/path.sh](examples/libritts/cosyvoice/path.sh)
- [requirements.txt](requirements.txt)

</details>



CosyVoice is an advanced large language model (LLM) based text-to-speech (TTS) system designed for high-quality, zero-shot multilingual speech synthesis [README.md:13-14](). It provides a unified framework for voice cloning, instruction-following synthesis, and cross-lingual speech generation with industry-leading naturalness and prosody [README.md:16-20]().

### Key Capabilities

*   **Zero-Shot Voice Cloning**: Generates speech in the style of any speaker using only a short reference audio clip [README.md:15]().
*   **Multilingual & Cross-Lingual Support**: Supports 9 languages (Chinese, English, Japanese, Korean, German, Spanish, French, Italian, Russian) and over 18 Chinese dialects [README.md:15]().
*   **Instruction-Following**: Allows fine-grained control over emotions, speed, volume, and dialects through natural language instructions or tags [README.md:20]().
*   **Bi-Streaming Inference**: Achieves ultra-low latency (as low as 150ms) by supporting both text-in and audio-out streaming [README.md:19]().
*   **High Fidelity**: Utilizes a multi-stage pipeline involving an LLM for token generation, Conditional Flow Matching (CFM) for acoustic modeling, and a HiFTNet vocoder for waveform synthesis [README.md:13, README.md:48-58]().

### Model Variants

CosyVoice has evolved through three major iterations, each improving upon stability and performance:

| Variant | Parameters | Highlights |
| :--- | :--- | :--- |
| **CosyVoice 1.0** | 300M | Base model for SFT and Instruct modes; introduced flow matching [README.md:9, README.md:48-58](). |
| **CosyVoice 2.0** | 0.5B | Improved stability and multilingual support; added vLLM and TensorRT support [README.md:7, README.md:40-44](). |
| **CosyVoice 3.0** | 0.5B | State-of-the-art (SOTA) consistency and prosody; supports RL-tuned variants for better naturalness [README.md:5, README.md:13, README.md:80-81](). |

### System Architecture Overview

The following diagram illustrates the high-level data flow from input text to synthesized waveform, mapping conceptual stages to the primary code entities responsible for orchestration.

**CosyVoice Inference Pipeline**
```mermaid
graph TD
    subgraph "Input Layer"
        Text["Input Text / Instructions"]
        Ref["Reference Audio (Zero-shot)"]
    end

    subgraph "Frontend [cosyvoice/frontend/]"
        FE["CosyVoiceFrontEnd"]
        TTSFRD["ttsfrd / wetext (Normalization)"]
        SPE["EmbeddingExtractor (CAM++)"]
        TKN["SpeechTokenExtractor (Whisper)"]
    end

    subgraph "Model Core [cosyvoice/cli/cosyvoice.py]"
        AVM["AutoModel / CosyVoiceModel"]
        LLM["TransformerLM / Qwen2LM"]
        CFM["MaskedDiffWithXvec (Flow Matching)"]
        VOC["HiFTGenerator (Vocoder)"]
    end

    Text --> FE
    Ref --> SPE
    Ref --> TKN
    FE --> TTSFRD
    TTSFRD --> AVM
    SPE --> AVM
    TKN --> AVM
    AVM --> LLM
    LLM --> CFM
    CFM --> VOC
    VOC --> Output["Synthesized Audio"]
```
**Sources:** [README.md:13-20](), [README.md:58-60](), [requirements.txt:23-41]()

### Repository Structure

The repository is organized to support both research (training) and production (inference/serving).

**Code Entity Mapping**
```mermaid
graph LR
    Root["/"] --> Bin["bin/ (Training Entrypoints)"]
    Root --> CLI["cli/ (Inference Wrappers)"]
    Root --> Frontend["frontend/ (Normalization & Embeddings)"]
    Root --> Runtime["runtime/ (FastAPI, gRPC, Triton)"]
    Root --> Models["models/ (LLM, Flow, Vocoder Modules)"]
    Root --> Utils["utils/ (Common Helpers)"]

    Bin --> Train["train.py"]
    CLI --> CM["CosyVoiceModel"]
    CLI --> AM["AutoModel"]
    Models --> TLM["TransformerLM"]
    Models --> CFM["MaskedDiffWithXvec"]
    Models --> HIFT["HiFTGenerator"]
```
**Sources:** [README.md:58-60](), [examples/libritts/cosyvoice/path.sh:3](), [FAQ.md:5]()

### Documentation Map

For detailed technical information, please refer to the following child pages:

*   **[Getting Started & Quick Inference](#1.1)**: Installation steps, environment setup (Conda, `requirements.txt`), and basic usage of `example.py` and the Gradio WebUI.
*   **[Inference Modes & API Reference](#1.2)**: Comprehensive guide to `AutoModel` methods, including `inference_sft`, `inference_zero_shot`, and `inference_instruct`, along with streaming configurations.

**Sources:** [README.md:84-132](), [requirements.txt:1-42](), [FAQ.md:1-17]()

---

# Page: Getting Started & Quick Inference

# Getting Started & Quick Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [asset/cross_lingual_prompt.wav](asset/cross_lingual_prompt.wav)
- [asset/zero_shot_prompt.wav](asset/zero_shot_prompt.wav)
- [cosyvoice/utils/file_utils.py](cosyvoice/utils/file_utils.py)
- [example.py](example.py)
- [requirements.txt](requirements.txt)
- [runtime/python/fastapi/client.py](runtime/python/fastapi/client.py)
- [runtime/python/fastapi/server.py](runtime/python/fastapi/server.py)
- [runtime/python/grpc/client.py](runtime/python/grpc/client.py)
- [runtime/python/grpc/cosyvoice.proto](runtime/python/grpc/cosyvoice.proto)
- [runtime/python/grpc/server.py](runtime/python/grpc/server.py)
- [vllm_example.py](vllm_example.py)
- [webui.py](webui.py)

</details>



This page provides a technical guide for setting up the CosyVoice environment and executing speech synthesis across its various inference modes. CosyVoice is a multi-stage neural pipeline designed for high-fidelity, zero-shot, and instruction-based text-to-speech (TTS).

## 1. Installation

CosyVoice requires a specific environment to handle its neural components, including the Qwen-based LLM, Flow Matching acoustic model, and HiFTNet vocoder.

### 1.1 Requirements
The system relies on `torch` (2.3.1), `torchaudio` (2.3.1), and `onnxruntime-gpu` for optimized feature extraction.
*   **Source:** `requirements.txt` [1-41]()

### 1.2 Setup Steps
1.  **Clone Repository:** Ensure submodules (like Matcha-TTS) are initialized.
    ```sh
    git clone --recursive https://github.com/FunAudioLLM/CosyVoice.git
    cd CosyVoice
    git submodule update --init --recursive
    ```
2.  **Conda Environment:**
    ```sh
    conda create -n cosyvoice -y python=3.10
    conda activate cosyvoice
    pip install -r requirements.txt
    ```
3.  **Text Normalization (Frontend):**
    CosyVoice supports two frontend backends for text normalization (TN).
    *   **ttsfrd:** Provides superior performance for Chinese/English TN. Requires manual extraction of the `CosyVoice-ttsfrd` resource [README.md:135-137]().
    *   **wetext:** The default fallback if `ttsfrd` is not installed [README.md:137]().

### 1.3 Model Download
Pretrained models are hosted on ModelScope and HuggingFace. You must download the specific variant for your intended use case (e.g., SFT for fixed speakers, Instruct for style control).
*   **Example Download (ModelScope):** [README.md:116-123]()
*   **Example Download (HuggingFace):** [README.md:126-132]()

---

## 2. Quick Inference with example.py

The `AutoModel` class in `cosyvoice.cli.cosyvoice` is the primary entry point for inference. It abstracts the complexity of the underlying LLM, Flow, and Vocoder modules.

### 2.1 Inference Workflow
The diagram below illustrates the data flow from `example.py` through the `AutoModel` interface.

**Inference Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["Input Text"]
        PromptAudio["Prompt Audio (WAV)"]
        InstructText["Instruction Text"]
    end

    subgraph "Code Entity Space: cosyvoice.cli.cosyvoice"
        AM["AutoModel Instance"]
        AM -- "inference_sft()" --> SFT["SFT Mode"]
        AM -- "inference_zero_shot()" --> ZS["Zero-Shot Mode"]
        AM -- "inference_cross_lingual()" --> CL["Cross-Lingual Mode"]
        AM -- "inference_instruct()" --> INS["Instruct Mode"]
        AM -- "inference_vc()" --> VC["Voice Conversion"]
    end

    InputText --> AM
    PromptAudio --> ZS
    PromptAudio --> CL
    PromptAudio --> VC
    InstructText --> INS

    SFT --> Output["torchaudio.save()"]
    ZS --> Output
    CL --> Output
    INS --> Output
    VC --> Output
```
**Sources:** `example.py` [1-33](), `cosyvoice/cli/cosyvoice.py` (referenced).

### 2.2 Inference Modes

| Mode | Function | Purpose |
| :--- | :--- | :--- |
| **SFT** | `inference_sft` | Uses pre-defined, high-quality speakers (e.g., '中文女'). |
| **Zero-Shot** | `inference_zero_shot` | Clones a voice from a 3s-30s prompt audio and text. |
| **Cross-Lingual** | `inference_cross_lingual` | Synthesizes text in a language different from the prompt audio. |
| **Instruct** | `inference_instruct` | Controls style (speed, emotion) via natural language tags. |
| **VC** | `inference_vc` | Performs Voice Conversion between two audio files. |

**Code Usage Examples:**
*   **SFT:** `cosyvoice.inference_sft(text, spk_id)` [example.py:14]()
*   **Zero-Shot:** `cosyvoice.inference_zero_shot(text, prompt_text, prompt_wav)` [example.py:19]()
*   **Instruct:** `cosyvoice.inference_instruct(text, spk_id, instruct_text)` [example.py:31]()

---

## 3. Gradio WebUI Usage

For an interactive experience, `webui.py` provides a Gradio-based interface.

### 3.1 Running the WebUI
```sh
python webui.py --port 50000 --model_dir pretrained_models/CosyVoice-300M
```
*   **Parameters:** `--model_dir` can be a local path or a ModelScope repo ID [webui.py:151-155]().

### 3.2 UI Logic Association
The WebUI maps user interactions to `AutoModel` methods via the `generate_audio` function.

**WebUI to Code Mapping**
```mermaid
graph LR
    subgraph "Gradio UI Components"
        Radio["Radio: inference_mode_list"]
        Text["Textbox: tts_text"]
        Audio["Audio: prompt_wav_upload"]
        Btn["Button: generate_button"]
    end

    subgraph "Logic: webui.py"
        GA["generate_audio()"]
        Seed["set_all_random_seed(seed)"]
    end

    subgraph "AutoModel Methods"
        SFT_M["inference_sft"]
        ZS_M["inference_zero_shot"]
        CL_M["inference_cross_lingual"]
        INS_M["inference_instruct"]
    end

    Radio --> GA
    Text --> GA
    Audio --> GA
    Btn --> GA
    GA --> Seed
    GA -- "Mode: 预训练音色" --> SFT_M
    GA -- "Mode: 3s极速复刻" --> ZS_M
    GA -- "Mode: 跨语种复刻" --> CL_M
    GA -- "Mode: 自然语言控制" --> INS_M
```
**Sources:** `webui.py` [29-33](), [96-115](), [128-145]().

### 3.3 Key Features in UI
*   **Seed Control:** Users can set a `seed` to ensure reproducible synthesis results [webui.py:98]().
*   **Streaming:** Supports `stream=True` for real-time audio chunk generation [webui.py:99]().
*   **Validation:** Includes checks for prompt audio sample rates (minimum 16kHz) and required inputs for specific modes [webui.py:74-80]().

---

## 4. Advanced Usage: CosyVoice 2 & 3

CosyVoice 2 and 3 introduce enhanced stability and control.

### 4.1 Bi-Streaming (CosyVoice 2)
CosyVoice 2 supports "bistream" usage where the input text is provided by a generator (e.g., from an LLM).
*   **Implementation:** `cosyvoice.inference_zero_shot(text_generator(), ...)` [example.py:67-68]().

### 4.2 Fine-Grained Control (CosyVoice 3)
CosyVoice 3 allows explicit control tokens like `[breath]` and `[laughter]` directly in the input string.
*   **Example:** `'[breath]因为他们那一辈人[breath]...'` [example.py:81]().
*   **Hotfix:** Supports phonetic corrections using pinyin tags like `[j][ǐ]` [example.py:94]().

### 4.3 Hardware Acceleration
The `AutoModel` supports loading optimized engines:
*   **JIT:** `load_jit=True` for TorchScript optimization [vllm_example.py:15]().
*   **TensorRT:** `load_trt=True` for NVIDIA GPU acceleration [vllm_example.py:15]().
*   **vLLM:** `load_vllm=True` for high-throughput LLM serving [vllm_example.py:15]().

**Sources:** `example.py` [36-103](), `vllm_example.py` [12-30](), `cosyvoice/utils/file_utils.py` [53-89]().

---

# Page: Inference Modes & API Reference

# Inference Modes & API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosyvoice/cli/cosyvoice.py](cosyvoice/cli/cosyvoice.py)
- [cosyvoice/cli/model.py](cosyvoice/cli/model.py)
- [cosyvoice/utils/file_utils.py](cosyvoice/utils/file_utils.py)
- [example.py](example.py)
- [runtime/python/fastapi/client.py](runtime/python/fastapi/client.py)
- [runtime/python/fastapi/server.py](runtime/python/fastapi/server.py)
- [runtime/python/grpc/client.py](runtime/python/grpc/client.py)
- [runtime/python/grpc/cosyvoice.proto](runtime/python/grpc/cosyvoice.proto)
- [runtime/python/grpc/server.py](runtime/python/grpc/server.py)
- [vllm_example.py](vllm_example.py)
- [webui.py](webui.py)

</details>



This page provides a technical reference for the inference capabilities of the CosyVoice system. The `AutoModel` class serves as the primary entry point, orchestrating different inference modes (SFT, Zero-shot, Cross-lingual, and Instruct) by interfacing with the `CosyVoiceFrontEnd` for feature extraction and `CosyVoiceModel` for neural synthesis.

## AutoModel Orchestration

The `AutoModel` class acts as a factory that identifies the model type (CosyVoice 1, 2, or 3) from the configuration and initializes the appropriate CLI wrapper `[cosyvoice/cli/cosyvoice.py:24-25]().` It exposes high-level methods that handle text normalization, speaker information management, and streaming iteration.

### Data Flow: From API to Audio
The following diagram illustrates how a call to an inference method (e.g., `inference_sft`) propagates through the system components.

**Natural Language to Code Entity Mapping: Inference Flow**
```mermaid
graph TD
    API["AutoModel.inference_sft()"] --> FE["CosyVoiceFrontEnd.text_normalize()"]
    FE --> FESFT["CosyVoiceFrontEnd.frontend_sft()"]
    FESFT --> CVModel["CosyVoiceModel.tts()"]
    CVModel --> LLM["TransformerLM / Qwen2LM"]
    LLM --> FLOW["MaskedDiffWithXvec"]
    FLOW --> HIFT["HiFTGenerator"]
    HIFT --> Output["Audio Chunk Generator"]

    subgraph "Frontend Logic [cosyvoice/cli/frontend.py]"
        FE
        FESFT
    end

    subgraph "Model Orchestration [cosyvoice/cli/model.py]"
        CVModel
    end
```
**Sources:** `[cosyvoice/cli/cosyvoice.py:80-90]()`, `[cosyvoice/cli/model.py:157-175]()`.

---

## Inference Modes Reference

### 1. Supervised Fine-Tuning (SFT)
`inference_sft(tts_text, spk_id, stream=False, speed=1.0)`
Used for synthesizing speech using predefined, high-quality "anchor" speakers included in the model package.
*   **Implementation:** It retrieves speaker embeddings and prompt speech tokens from the `spk2info.pt` dictionary `[cosyvoice/cli/cosyvoice.py:82]()`.
*   **Key Function:** `frontend_sft` in `CosyVoiceFrontEnd` `[cosyvoice/cli/cosyvoice.py:82]()`.

### 2. Zero-Shot Voice Cloning
`inference_zero_shot(tts_text, prompt_text, prompt_wav, stream=False, speed=1.0)`
Clones a novel voice from a short (typically 3-10s) reference audio clip.
*   **Requirements:** Requires both the reference audio (`prompt_wav`) and its corresponding transcript (`prompt_text`) `[cosyvoice/cli/cosyvoice.py:91-96]()`.
*   **Behavior:** The system extracts speaker embeddings from `prompt_wav` and uses `prompt_text` to guide the LLM's context `[cosyvoice/cli/cosyvoice.py:96]()`.

### 3. Cross-Lingual Synthesis
`inference_cross_lingual(tts_text, prompt_wav, stream=False, speed=1.0)`
Synthesizes speech in a target language while maintaining the identity of a speaker from a different language reference.
*   **Implementation:** Unlike zero-shot, it does not require a transcript for the prompt audio. It relies on the model's ability to decouple speaker identity from linguistic content `[cosyvoice/cli/cosyvoice.py:105-107]()`.

### 4. Instruct (Natural Language Control)
`inference_instruct(tts_text, spk_id, instruct_text, ...)` (CosyVoice1)
`inference_instruct2(tts_text, instruct_text, prompt_wav, ...)` (CosyVoice2/3)
Allows controlling style, emotion, or dialect via natural language prompts (e.g., "Speak with a happy tone").
*   **Control Tags:** Supports tags like `<strong>text</strong>` for emphasis or `[laughter]`, `[breath]` for paralinguistic events `[example.py:30-33]()`.
*   **Implementation:** The `instruct_text` is appended to the LLM context to condition the generation `[cosyvoice/cli/cosyvoice.py:120]()`.

### 5. Voice Conversion (VC)
`inference_vc(source_wav, prompt_wav, stream=False, speed=1.0)`
Transforms the speaker identity of `source_wav` to match `prompt_wav` while preserving the original prosody and content `[cosyvoice/cli/cosyvoice.py:141-143]()`.

---

## Core API Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `tts_text` | `str` or `Generator` | The text to synthesize. CosyVoice2/3 support `Generator` for text-streaming `[cosyvoice/cli/model.py:104-106]().` |
| `stream` | `bool` | If `True`, yields audio chunks as they are generated. If `False`, yields the full audio `[cosyvoice/cli/model.py:157]().` |
| `speed` | `float` | Playback speed control (0.5 to 2.0). Only supported in non-streaming mode `[webui.py:132]().` |
| `text_frontend` | `bool` | Whether to apply internal text normalization (G2P, number expansion) `[cosyvoice/cli/cosyvoice.py:80]().` |

### Speaker Management
Users can register new speakers for frequent use without re-processing reference audio:
*   `add_zero_shot_spk(prompt_text, prompt_wav, zero_shot_spk_id)`: Extracts and caches embeddings in the `frontend.spk2info` dict `[cosyvoice/cli/cosyvoice.py:69-75]().`
*   `save_spkinfo()`: Persists the current speaker cache to `spk2info.pt` `[cosyvoice/cli/cosyvoice.py:77-78]().`

**Sources:** `[cosyvoice/cli/cosyvoice.py:65-78]()`, `[cosyvoice/cli/model.py:157-160]()`.

---

## Performance & Streaming Metrics

### Real-Time Factor (RTF)
CosyVoice calculates RTF during inference by comparing the wall-clock time of chunk generation to the duration of the audio produced:
`RTF = (time.time() - start_time) / speech_len` `[cosyvoice/cli/cosyvoice.py:87]().`

### Streaming Logic
Streaming is implemented using a producer-consumer pattern where the LLM generates tokens in a background thread (`llm_job`), and the main thread processes these tokens into waveforms via the Flow and HiFiGAN modules `[cosyvoice/cli/model.py:101-135, 177-200]().`

**Natural Language to Code Entity Mapping: Streaming Orchestration**
```mermaid
sequenceDiagram
    participant U as User/API
    participant M as CosyVoiceModel.tts
    participant J as llm_job (Thread)
    participant C as Token Accumulator

    U->>M: call tts(stream=True)
    M->>J: spawn thread
    loop Token Generation
        J->>C: push tokens to queue
    end
    loop Processing
        C->>M: accumulate tokens (min_hop_len)
        M->>M: flow_matching + hift
        M-->>U: yield audio chunk
    end
```
**Sources:** `[cosyvoice/cli/model.py:177-210]()`, `[cosyvoice/cli/model.py:101-125]()`.

---

## Control Tokens & Tags

CosyVoice models support fine-grained control through special tokens embedded in the text.

*   **Paralinguistic Tags:** `[laughter]`, `[breath]`, `[noise]` `[example.py:81-83]().`
*   **Emphasis:** `<strong>word</strong>` `[example.py:31]().`
*   **Task/Language IDs:** `<|zh|>`, `<|en|>`, `<|ja|>`, `<|yue|>`, `<|ko|>` `[example.py:21]().`
*   **Prompt Boundary:** `<|endofprompt|>` is used to separate the reference instruction/text from the target synthesis text `[example.py:32, 76, 86]().`

**Sources:** `[example.py:21-33]()`, `[example.py:76-90]()`.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosyvoice/cli/cosyvoice.py](cosyvoice/cli/cosyvoice.py)
- [cosyvoice/cli/model.py](cosyvoice/cli/model.py)
- [cosyvoice/dataset/processor.py](cosyvoice/dataset/processor.py)
- [cosyvoice/utils/onnx.py](cosyvoice/utils/onnx.py)
- [examples/libritts/cosyvoice2/conf/cosyvoice2.yaml](examples/libritts/cosyvoice2/conf/cosyvoice2.yaml)
- [examples/libritts/cosyvoice3/conf/cosyvoice3.yaml](examples/libritts/cosyvoice3/conf/cosyvoice3.yaml)

</details>



The CosyVoice system implements a multi-stage neural pipeline designed for high-fidelity text-to-speech (TTS) and voice conversion (VC). The architecture transitions from linguistic and speaker representations to discrete speech tokens, then to acoustic features (Mel-spectrograms), and finally to raw audio waveforms.

## Pipeline Overview

The pipeline is orchestrated by the `CosyVoiceModel` class [cosyvoice/cli/model.py:29-63](), which manages the flow of data between three primary neural components:

1.  **LLM (Large Language Model):** Predicts discrete speech tokens from text and speaker embeddings.
2.  **Flow Matching:** Transforms speech tokens into continuous Mel-spectrogram features.
3.  **HiFiGAN Vocoder (HiFTNet):** Synthesizes the final waveform from Mel-spectrograms.

### System Data Flow

The following diagram illustrates the transformation of data from the `CosyVoiceFrontEnd` through the neural stages.

```mermaid
graph TD
    subgraph Frontend ["CosyVoiceFrontEnd [cosyvoice/cli/frontend.py]"]
        A["Input Text"] --> B["Text Normalization"]
        C["Reference Audio"] --> D["EmbeddingExtractor (CAM++)"]
        C --> E["SpeechTokenExtractor (Whisper)"]
    end

    subgraph NeuralPipeline ["CosyVoiceModel Pipeline [cosyvoice/cli/model.py]"]
        B & D & E --> F["LLM Stage (TransformerLM/Qwen2LM)"]
        F -- "Speech Tokens" --> G["Flow Matching Stage (CFM)"]
        G -- "Mel-spectrogram" --> H["Vocoder Stage (HiFTNet)"]
    end

    H --> I["Output Audio (PCM)"]

    style NeuralPipeline stroke-dasharray: 5 5
```
**Sources:** [cosyvoice/cli/model.py:29-63](), [cosyvoice/cli/cosyvoice.py:40-53](), [cosyvoice/cli/frontend.py:27-58]()

---

## Model Variants

CosyVoice has evolved through three major architectural iterations, primarily distinguished by the LLM backbone and the Flow Matching estimator.

| Version | LLM Backbone | Flow Estimator | Key Features |
| :--- | :--- | :--- | :--- |
| **CosyVoice1** | `TransformerLM` | `MaskedDiffWithXvec` | Initial release, standard Transformer-based LLM. |
| **CosyVoice2** | `Qwen2LM` | `CausalMaskedDiffWithXvec` | Qwen2-based LLM, improved streaming support. |
| **CosyVoice3** | `CosyVoice3LM` | `CausalMaskedDiffWithDiT` | Diffusion Transformer (DiT) estimator, FSQ tokenization. |

### Architectural Mapping

This diagram maps the high-level system components to their specific class implementations within the codebase.

```mermaid
graph LR
    subgraph "Model Logic"
        CV["CosyVoiceModel"]
    end

    subgraph "LLM Implementations"
        CV -- "llm" --> LLM1["TransformerLM"]
        CV -- "llm" --> LLM2["Qwen2LM"]
        CV -- "llm" --> LLM3["CosyVoice3LM"]
    end

    subgraph "Flow Implementations"
        CV -- "flow" --> F1["MaskedDiffWithXvec"]
        CV -- "flow" --> F2["CausalMaskedDiffWithXvec"]
        CV -- "flow" --> F3["CausalMaskedDiffWithDiT"]
    end

    subgraph "Vocoder Implementations"
        CV -- "hift" --> V1["HiFTGenerator"]
        CV -- "hift" --> V2["CausalHiFTGenerator"]
    end

    class LLM1,LLM2,LLM3,F1,F2,F3,V1,V2 internal
```
**Sources:** [cosyvoice/cli/model.py:22-22](), [examples/libritts/cosyvoice2/conf/cosyvoice2.yaml:23-88](), [examples/libritts/cosyvoice3/conf/cosyvoice3.yaml:23-101]()

---

## Subsystem Overviews

### Frontend & Preprocessing
The `CosyVoiceFrontEnd` handles text normalization, speaker embedding extraction using CAM++, and speech tokenization via Whisper-based ONNX models. It prepares the multi-modal input sequences required by the LLM.
For details, see [Frontend & Text/Audio Preprocessing](#2.1).

### LLM: Speech Token Generation
The LLM serves as the "brain" of the system, predicting speech tokens in an auto-regressive or bi-stream fashion. CosyVoice2 and 3 utilize Qwen2-based architectures and support Repetition Aware Sampling (RAS) to improve stability.
For details, see [LLM: Speech Token Generation](#2.2).

### Flow Matching: Acoustic Generation
The Flow Matching module uses Conditional Flow Matching (CFM) to bridge the gap between discrete tokens and continuous Mel-spectrograms. Versions 2 and 3 introduce causal mechanisms and Diffusion Transformers (DiT) to support low-latency streaming.
For details, see [Flow Matching: Acoustic Feature Generation](#2.3).

### HiFiGAN Vocoder: Waveform Synthesis
The `HiFTNet` vocoder is a source-filter based GAN that converts Mel-spectrograms into raw audio. It utilizes a harmonic-plus-noise source module and a causal generator for real-time performance.
For details, see [HiFiGAN Vocoder: Waveform Synthesis](#2.4).

### Transformer Building Blocks
Shared primitives such as `ConformerEncoder`, `UpsampleConformerEncoder`, and various attention mechanisms provide the foundation for all three stages of the pipeline.
For details, see [Transformer Building Blocks](#2.5).

### Tokenizer & Special Tokens
The system uses specialized tokenizers that handle a mix of linguistic text, phonetic tokens, and special audio event tokens (e.g., `[breath]`, `[laughter]`).
For details, see [Tokenizer & Special Tokens](#2.6).

---
**Sources:**
- [cosyvoice/cli/model.py:29-63]()
- [cosyvoice/cli/cosyvoice.py:27-63]()
- [examples/libritts/cosyvoice2/conf/cosyvoice2.yaml:1-112]()
- [examples/libritts/cosyvoice3/conf/cosyvoice3.yaml:1-120]()

---

# Page: Frontend & Text/Audio Preprocessing

# Frontend & Text/Audio Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosyvoice/bin/export_jit.py](cosyvoice/bin/export_jit.py)
- [cosyvoice/bin/export_onnx.py](cosyvoice/bin/export_onnx.py)
- [cosyvoice/cli/frontend.py](cosyvoice/cli/frontend.py)
- [cosyvoice/flow/decoder.py](cosyvoice/flow/decoder.py)
- [cosyvoice/tokenizer/tokenizer.py](cosyvoice/tokenizer/tokenizer.py)
- [cosyvoice/transformer/upsample_encoder.py](cosyvoice/transformer/upsample_encoder.py)
- [cosyvoice/utils/frontend_utils.py](cosyvoice/utils/frontend_utils.py)
- [cosyvoice/utils/mask.py](cosyvoice/utils/mask.py)

</details>



The frontend of CosyVoice is responsible for transforming raw input (text and audio) into the structured representations required by the LLM and Flow Matching modules. This includes text normalization, phoneme/token extraction, speaker embedding generation, and speech tokenization.

## CosyVoiceFrontEnd Overview

The `CosyVoiceFrontEnd` class serves as the central orchestrator for all preprocessing tasks. It initializes text normalizers, ONNX sessions for feature extraction, and tokenizers based on the provided configuration [cosyvoice/cli/frontend.py:30-76]().

### Data Flow & Component Mapping
The following diagram illustrates how the frontend components bridge the gap between natural language input and the internal code entities.

**Diagram: Frontend Processing Pipeline**
```mermaid
graph TD
    subgraph InputSpace ["Input Space"]
        RawText["Raw Text (str)"]
        RawAudio["Raw Audio (wav)"]
    end

    subgraph FrontEnd ["CosyVoiceFrontEnd Class"]
        TN["text_normalize()"]
        Tokenizer["_extract_text_token()"]
        SpkEmb["_extract_spk_embedding()"]
        SpeechTok["_extract_speech_token()"]
    end

    subgraph ExternalModels ["Model Entities (ONNX/External)"]
        TTSFRD["ttsfrd (C++ Engine)"]
        WeText["wetext (Normalizer)"]
        CAMPlus["campplus_session (CAM++)"]
        Whisper["speech_tokenizer_session (Whisper)"]
    end

    RawText --> TN
    TN --> TTSFRD
    TN --> WeText
    TN --> Tokenizer
    
    RawAudio --> SpkEmb
    SpkEmb --> CAMPlus
    
    RawAudio --> SpeechTok
    SpeechTok --> Whisper

    Tokenizer --> LLMInput["LLM Text Tokens"]
    SpkEmb --> LLMSpk["Speaker Embedding"]
    SpeechTok --> LLMPrompt["Speech Tokens"]
```
**Sources:** [cosyvoice/cli/frontend.py:30-126](), [cosyvoice/cli/frontend.py:127-180]()

---

## Text Normalization (TN)

CosyVoice supports multiple text normalization paths to handle the complexities of Chinese and English text, such as number expansion and punctuation handling.

### Implementation Logic
The `text_normalize` function follows a hierarchical fallback mechanism:
1.  **ttsfrd**: If the `ttsfrd` library is available, it is used as the primary high-quality frontend for Chinese [cosyvoice/cli/frontend.py:56-65]().
2.  **wetext**: If `ttsfrd` is missing, it falls back to `wetext` for both Chinese (`ZhNormalizer`) and English (`EnNormalizer`) [cosyvoice/cli/frontend.py:66-72]().
3.  **Regex Fallback**: If no libraries are available, basic regex-based cleaning is performed using `cosyvoice.utils.frontend_utils` [cosyvoice/cli/frontend.py:74-75]().

### Key Utility Functions
| Function | Purpose | Implementation |
| :--- | :--- | :--- |
| `contains_chinese` | Detects Chinese characters using Unicode range `\u4e00-\u9fff` | [cosyvoice/utils/frontend_utils.py:21-22]() |
| `spell_out_number` | Converts Arabic numerals to words using `inflect` | [cosyvoice/utils/frontend_utils.py:42-58]() |
| `split_paragraph` | Segments long text into chunks based on `token_max_n` and punctuation | [cosyvoice/utils/frontend_utils.py:65-117]() |
| `replace_blank` | Removes unnecessary spaces between Chinese characters | [cosyvoice/utils/frontend_utils.py:121-130]() |

**Sources:** [cosyvoice/cli/frontend.py:127-180](), [cosyvoice/utils/frontend_utils.py:1-137]()

---

## Audio Feature Extraction

The frontend extracts three distinct types of information from reference or prompt audio:

### 1. Speaker Embedding (CAM++)
Used for zero-shot voice cloning.
- **Process**: Raw audio is resampled to 16kHz, and 80-bin Fbank features are extracted via `kaldi.fbank` [cosyvoice/cli/frontend.py:109-113]().
- **Model**: An ONNX version of the **CAM++** model is used to produce a fixed-length embedding [cosyvoice/cli/frontend.py:115-118]().

### 2. Speech Tokenization (Whisper-based)
Used to represent the acoustic content of the prompt audio in the LLM.
- **Process**: Audio is converted to a log-mel spectrogram (128 bins) using the `whisper` library [cosyvoice/cli/frontend.py:96-98]().
- **Model**: The `speech_tokenizer_session` (a Whisper-based ONNX model) quantizes these features into discrete tokens [cosyvoice/cli/frontend.py:99-106]().

### 3. Fbank Features
Used as the conditional input for the Flow Matching decoder.
- **Process**: Audio is resampled to 24kHz [cosyvoice/cli/frontend.py:121]().
- **Extractor**: Uses the `feat_extractor` (typically a `LinearSpec` or `LogMel` wrapper) passed during initialization [cosyvoice/cli/frontend.py:40]().

**Sources:** [cosyvoice/cli/frontend.py:95-126]()

---

## Tokenization

CosyVoice utilizes different tokenizers depending on the model version:
- **CosyVoice1**: Uses a `tiktoken` based encoding (`multilingual_zh_ja_yue_char_del`) which includes special tokens for audio events like `[breath]` and `[laughter]` [cosyvoice/tokenizer/tokenizer.py:169-207]().
- **CosyVoice2/3**: Wraps the Qwen2 tokenizer via `AutoTokenizer` and adds custom special tokens for TTS control (e.g., `<|im_start|>`, `<|endofprompt|>`) [cosyvoice/tokenizer/tokenizer.py:242-259]().

### Tokenizer Class Association
**Diagram: Tokenizer Code Entities**
```mermaid
graph LR
    subgraph Factory ["cosyvoice/tokenizer/tokenizer.py"]
        GetTok["get_tokenizer()"]
    end

    subgraph Classes ["Code Entities"]
        CV2Tok["CosyVoice2Tokenizer"]
        TikTok["tiktoken.Encoding"]
        WhisTok["whisper.tokenizer.Tokenizer"]
    end

    GetTok -- "multilingual=True" --> TikTok
    GetTok -- "multilingual=False" --> CV2Tok
    CV2Tok -- "internal" --> QwenTok["transformers.AutoTokenizer"]
```
**Sources:** [cosyvoice/tokenizer/tokenizer.py:170-241](), [cosyvoice/tokenizer/tokenizer.py:242-259]()

---

## Configuration Builders

The frontend behavior is customized for different inference modes through specific "builder" methods in the `CosyVoiceModel` (see [cosyvoice/cli/cosyvoice.py]()). These builders prepare the `CosyVoiceFrontEnd` with the necessary parameters:

- **frontend_sft**: Standard SFT mode with pre-defined speaker IDs.
- **frontend_zero_shot**: Requires reference audio to extract `spk_embedding` and `prompt_speech_token`.
- **frontend_instruct**: Handles additional instruction text tokens.
- **frontend_vc**: Voice conversion mode where the source audio is tokenized and the target speaker embedding is extracted.

**Sources:** [cosyvoice/cli/frontend.py:182-262]() (implied by inference methods)

---

# Page: LLM: Speech Token Generation

# LLM: Speech Token Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosyvoice/llm/llm.py](cosyvoice/llm/llm.py)
- [cosyvoice/utils/common.py](cosyvoice/utils/common.py)
- [cosyvoice/vllm/cosyvoice2.py](cosyvoice/vllm/cosyvoice2.py)
- [runtime/triton_trtllm/run_cosyvoice3.sh](runtime/triton_trtllm/run_cosyvoice3.sh)
- [runtime/triton_trtllm/scripts/convert_cosyvoice3_to_hf.py](runtime/triton_trtllm/scripts/convert_cosyvoice3_to_hf.py)

</details>



The Speech Token Generation stage is the core autoregressive component of CosyVoice. It is responsible for modeling the transition from the "Natural Language Space" (text and instructions) to the "Acoustic Token Space" (discrete speech representations). Depending on the model version, this is achieved through a Transformer-based architecture that processes concatenated sequences of speaker embeddings, text tokens, and task identifiers to predict subsequent speech tokens.

## LLM Architectures

CosyVoice utilizes different LLM backends to balance performance and flexibility. The primary implementation is `TransformerLM`, while more recent versions (CosyVoice2/3) leverage `Qwen2LM` or `CosyVoice3LM` for enhanced multilingual and instruction-following capabilities.

### 1. TransformerLM
The base architecture used in CosyVoice1. It consists of a text encoder and an autoregressive decoder.
*   **Text Encoder**: Processes input text tokens into a hidden representation [cosyvoice/llm/llm.py:81-89]().
*   **Sequence Construction**: It constructs a unistream sequence for the decoder: `[SOS] + [Speaker Embedding] + [Text Tokens] + [Task ID] + [Speech Tokens]` [cosyvoice/llm/llm.py:94-95]().
*   **Training**: Optimized using Label Smoothing Loss [cosyvoice/llm/llm.py:67-72]() and Cross-Entropy.

### 2. Qwen2LM & CosyVoice3LM
Used in later versions to support advanced features like DPO and large-scale pre-training.
*   **Qwen2LM**: A wrapper around the `Qwen2ForCausalLM` architecture from the Transformers library [cosyvoice/llm/llm.py:24](). It supports Direct Preference Optimization (DPO) via `forward_dpo` [cosyvoice/llm/llm.py:586-630]().
*   **CosyVoice3LM**: Optimized for bistream/unistream flexibility. It includes specialized handling for special tokens like `[breath]` or `[laughter]` within the speech token vocabulary [runtime/triton_trtllm/scripts/convert_cosyvoice3_to_hf.py:150-160]().

### System to Code Mapping: LLM Components
The following diagram maps logical LLM components to their specific class implementations in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TEXT["Text Tokens"]
        INST["Instruction/Task ID"]
    end

    subgraph "Code Entity Space: LLM Layer"
        TLM["TransformerLM (cosyvoice/llm/llm.py)"]
        QWEN["Qwen2LM (cosyvoice/llm/llm.py)"]
        CV3["CosyVoice3LM (cosyvoice/llm/llm.py)"]
        
        S_EMB["spk_embed_affine_layer"]
        T_ENC["text_encoder"]
        L_DEC["llm_decoder"]
    end

    TEXT --> T_ENC
    INST --> TLM
    T_ENC --> TLM
    S_EMB --> TLM
    TLM --> L_DEC
    L_DEC --> TOK["Speech Tokens"]

    style TLM stroke-width:2px
    style QWEN stroke-width:2px
    style CV3 stroke-width:2px
```
**Sources:** [cosyvoice/llm/llm.py:34-80](), [cosyvoice/llm/llm.py:534-584](), [cosyvoice/llm/llm.py:734-780]()

---

## Sequence Construction & Data Flow

The LLM processes data as a single continuous sequence. The `pad_unpad_sequence` function is critical for assembling these components into the final input tensor for the decoder.

| Segment | Origin | Description |
| :--- | :--- | :--- |
| **SOS** | `self.sos` | Start of Sentence token (ID 0) [cosyvoice/llm/llm.py:61](). |
| **Speaker Embedding** | `embedding` | 192-dim vector projected via `spk_embed_affine_layer` [cosyvoice/llm/llm.py:76,129](). |
| **Text Tokens** | `text_token` | Phonetic or character tokens processed by `text_encoder` [cosyvoice/llm/llm.py:125](). |
| **Task ID** | `self.task_id` | Identifies the task (e.g., SFT, Zero-shot) [cosyvoice/llm/llm.py:62](). |
| **Speech Tokens** | `speech_token` | Autoregressively generated discrete audio tokens [cosyvoice/llm/llm.py:141](). |

**Sources:** [cosyvoice/llm/llm.py:91-98](), [cosyvoice/llm/llm.py:118-142]()

---

## Inference & Sampling Strategies

### 1. Repetition Aware Sampling (RAS)
To prevent the common LLM failure mode of infinite loops or repetitive "stuttering" in speech synthesis, CosyVoice implements RAS.
*   **Mechanism**: It monitors the `decoded_tokens` within a window (`win_size`). If the repetition ratio exceeds a threshold (`tau_r`), it penalizes the repetitive token by setting its score to `-inf` and triggers a fallback random sampling [cosyvoice/utils/common.py:138-144]().

### 2. inference_bistream Generator
For streaming applications, CosyVoice uses the `inference_bistream` generator. This allows the model to yield tokens as they are generated rather than waiting for the full sequence.
*   It manages a KV cache for efficiency during autoregressive steps [cosyvoice/llm/llm.py:270-300]().
*   It supports early stopping via the `eos_token` (End of Speech) [cosyvoice/llm/llm.py:63]().

### 3. vLLM Integration
CosyVoice2 supports high-throughput inference via `vLLM`.
*   **Class**: `CosyVoice2ForCausalLM` inherits from `nn.Module` and supports `PagedAttention` [cosyvoice/vllm/cosyvoice2.py:38-51]().
*   **Weight Loading**: Uses a custom `load_weights` logic to map standard CosyVoice weights to the vLLM optimized executor [cosyvoice/vllm/cosyvoice2.py:109-116]().

**Sources:** [cosyvoice/utils/common.py:138-167](), [cosyvoice/llm/llm.py:246-320](), [cosyvoice/vllm/cosyvoice2.py:38-116]()

---

## Reinforcement Learning: DPO Support

The LLM can be fine-tuned using Direct Preference Optimization (DPO) to improve speech quality or instruction following.
*   **Forward DPO**: The `forward_dpo` method in `Qwen2LM` calculates the log probabilities for both "chosen" and "rejected" token sequences [cosyvoice/llm/llm.py:586-630]().
*   **Loss Calculation**: It uses the standard DPO objective to increase the likelihood of the preferred speech tokens while decreasing the likelihood of the rejected ones [cosyvoice/llm/llm.py:628-630]().

**Sources:** [cosyvoice/llm/llm.py:586-630]()

---

## Deployment: TensorRT-LLM Conversion

For production environments, the CosyVoice3 LLM is often converted to TensorRT-LLM format. This involves merging the specialized speech embeddings into the standard Qwen2 vocabulary.

```mermaid
graph LR
    subgraph "Conversion Process (convert_cosyvoice3_to_hf.py)"
        A["Load llm.pt Weights"] --> B["Extend Tokenizer Vocab"]
        B --> C["Merge speech_embedding into embed_tokens"]
        C --> D["Replace lm_head with llm_decoder"]
        D --> E["Save as HF Model"]
    end
    
    subgraph "TRT-LLM Build (run_cosyvoice3.sh)"
        E --> F["trtllm-build"]
        F --> G["TRT Engine"]
    end
```

*   **Weight Merging**: The `embed_tokens` layer is extended: `[0:original_vocab]` contains text embeddings, while `[original_vocab:]` contains the merged `speech_embedding` [runtime/triton_trtllm/scripts/convert_cosyvoice3_to_hf.py:117-121]().
*   **Inference**: The engine is served via `trtllm-serve` and integrated into the Triton Inference Server [runtime/triton_trtllm/run_cosyvoice3.sh:93-94]().

**Sources:** [runtime/triton_trtllm/scripts/convert_cosyvoice3_to_hf.py:109-175](), [runtime/triton_trtllm/run_cosyvoice3.sh:44-62]()

---

# Page: Flow Matching: Acoustic Feature Generation

# Flow Matching: Acoustic Feature Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosyvoice/bin/average_model.py](cosyvoice/bin/average_model.py)
- [cosyvoice/flow/DiT/dit.py](cosyvoice/flow/DiT/dit.py)
- [cosyvoice/flow/DiT/modules.py](cosyvoice/flow/DiT/modules.py)
- [cosyvoice/flow/flow.py](cosyvoice/flow/flow.py)
- [cosyvoice/flow/flow_matching.py](cosyvoice/flow/flow_matching.py)
- [cosyvoice/flow/length_regulator.py](cosyvoice/flow/length_regulator.py)
- [cosyvoice/utils/executor.py](cosyvoice/utils/executor.py)
- [examples/libritts/cosyvoice/conf/cosyvoice.yaml](examples/libritts/cosyvoice/conf/cosyvoice.yaml)

</details>



The acoustic generation stage in CosyVoice transforms discrete speech tokens (from the LLM) or phonetic embeddings into high-fidelity Mel-spectrograms. This is achieved using **Conditional Flow Matching (CFM)**, a framework that models a vector field to transform a simple prior distribution (Gaussian noise) into a complex data distribution (Mel-spectrograms) through an Ordinary Differential Equation (ODE).

## Conditional Flow Matching (CFM) Framework

CosyVoice implements CFM by defining a probability path between a source distribution $p_0$ (noise) and a target distribution $p_1$ (Mel-spectrograms conditioned on LLM features).

### Core Components
*   **Estimator**: A neural network that predicts the velocity field $v_t$ at time $t$. CosyVoice supports multiple architectures: `ConditionalDecoder` (CNN-based) and `DiT` (Diffusion Transformer).
*   **ODE Solver**: An Euler solver that integrates the predicted velocity to generate samples.
*   **ConditionalCFM**: The base class managing the flow matching logic, including the time scheduler and Classifier-Free Guidance (CFG).

### System-to-Code Mapping: Flow Matching Entities
The following diagram maps the mathematical components of Flow Matching to their respective implementations in the codebase.

```mermaid
graph TD
    subgraph "Acoustic Feature Generation (Flow Matching)"
        CFM["ConditionalCFM (flow_matching.py)"]
        EST["Estimator (decoder.py / dit.py)"]
        SOLVER["solve_euler (flow_matching.py)"]
        
        CFM -->|uses| SOLVER
        SOLVER -->|calls| EST
        
        subgraph "Estimator Implementations"
            CD["ConditionalDecoder"]
            DIT["DiT (Diffusion Transformer)"]
        end
        
        EST --- CD
        EST --- DIT
    end

    subgraph "Data Flow"
        MU["mu (LLM/Encoder Output)"]
        SPK["spks (Speaker Embedding)"]
        COND["cond (Prompt Mel)"]
        Z["z (Gaussian Noise)"]
        
        MU --> CFM
        SPK --> CFM
        COND --> CFM
        Z --> CFM
        CFM -->|Output| MEL["Generated Mel-spectrogram"]
    end
```
**Sources:** [cosyvoice/flow/flow_matching.py:21-35](), [cosyvoice/flow/flow_matching.py:71-124](), [cosyvoice/flow/decoder.py:21-25](), [cosyvoice/flow/DiT/dit.py:104-123]()

---

## Model Architectures

CosyVoice provides three primary wrappers for the flow matching process, catering to different inference requirements (batch vs. streaming) and model versions.

### 1. MaskedDiffWithXvec
The standard non-causal flow matching model used in CosyVoice v1. It employs a `ConformerEncoder` to process speech tokens and an `InterpolateRegulator` to align token lengths to Mel-spectrogram lengths.
*   **Key Function**: `inference()` handles the concatenation of prompt features and new tokens before passing them to the decoder [cosyvoice/flow/flow.py:103-146]().

### 2. CausalMaskedDiffWithXvec
A causal variant designed for streaming. It replaces the length regulator with a fixed `token_mel_ratio` and utilizes causal convolution and masking to ensure that generated frames only depend on past information.
*   **Pre-lookahead**: Uses a `pre_lookahead_len` (default 3) to allow the model to see a few future tokens for better transition smoothness [cosyvoice/flow/flow.py:159-160]().

### 3. CausalMaskedDiffWithDiT
The architecture used in CosyVoice v2/v3, replacing the CNN-based decoder with a **Diffusion Transformer (DiT)**. 
*   **DiT Block**: Combines multi-head attention with `AdaLayerNormZero` for time-step conditioning [cosyvoice/flow/DiT/dit.py:134-143]().
*   **Streaming Consistency**: Uses `add_optional_chunk_mask` to maintain causal constraints during streaming inference [cosyvoice/flow/DiT/dit.py:163-166]().

| Feature | MaskedDiffWithXvec | CausalMaskedDiffWithXvec | CausalMaskedDiffWithDiT |
| :--- | :--- | :--- | :--- |
| **Backbone** | Conformer + CNN | Conformer + Causal CNN | Transformer (DiT) |
| **Alignment** | `InterpolateRegulator` | `token_mel_ratio` | `token_mel_ratio` |
| **Streaming** | No | Yes | Yes |
| **CFG Support** | Yes | Yes | Yes |

**Sources:** [cosyvoice/flow/flow.py:25-56](), [cosyvoice/flow/flow.py:149-195](), [cosyvoice/flow/flow.py:284-335](), [cosyvoice/flow/DiT/dit.py:104-177]()

---

## Inference Mechanics

### ODE Euler Solver & CFG
The `solve_euler` function implements the integration step: $x_{t+dt} = x_t + dt \cdot v(x_t, t, \text{cond})$.
CosyVoice applies **Classifier-Free Guidance (CFG)** during this process to enhance conditioning strength. The velocity is calculated as:
$v_{cfg} = (1 + \text{rate}) \cdot v(\text{cond}) - \text{rate} \cdot v(\emptyset)$
where $v(\emptyset)$ is the unconditional velocity predicted by passing zeroed tensors for speaker and text conditions [cosyvoice/flow/flow_matching.py:116-117]().

### Length Regulation vs. token_mel_ratio
*   **InterpolateRegulator**: Used in non-causal modes. It uses `F.interpolate` (linear mode) to resize the encoder output `mu` to the target Mel length [cosyvoice/flow/length_regulator.py:44-50]().
*   **token_mel_ratio**: In causal/streaming modes, a fixed ratio (e.g., 2) is used to determine the output length. For every 1 speech token, the model generates $N$ Mel frames [cosyvoice/flow/flow.py:216-218]().

### Streaming & Cache Management
To maintain consistency across streaming chunks, the `ConditionalCFM` forward pass accepts and returns a `cache` [cosyvoice/flow/flow_matching.py:37]().
*   **Cache Content**: Stores the noise $z$ and the encoder output $mu$ of the prompt and the overlap parts to ensure the ODE trajectory remains stable across chunk boundaries [cosyvoice/flow/flow_matching.py:59-64]().

**Sources:** [cosyvoice/flow/flow_matching.py:71-124](), [cosyvoice/flow/length_regulator.py:21-50](), [cosyvoice/flow/flow.py:211-225]()

---

## TensorRT Integration

For high-performance inference, the flow estimator can be offloaded to TensorRT. The `ConditionalCFM` class includes logic to detect if the `estimator` is a `TrtContextWrapper`.

### Data Flow for TensorRT Estimator
When using TensorRT, the code bypasses standard PyTorch execution and interacts directly with the CUDA engine:
1.  **Shape Setting**: Dynamic input shapes (specifically for the sequence length `x.size(2)`) are set using `estimator.set_input_shape` [cosyvoice/flow/flow_matching.py:134-139]().
2.  **Pointer Binding**: Input and output tensors are bound via `data_ptr()` to avoid redundant memory copies [cosyvoice/flow/flow_matching.py:140-148]().
3.  **Asynchronous Execution**: The engine runs on the current CUDA stream using `execute_async_v3` [cosyvoice/flow/flow_matching.py:150]().

```mermaid
sequenceDiagram
    participant CFM as ConditionalCFM
    participant TRT as TrtContextWrapper
    participant CUDA as CUDA Stream

    CFM->>TRT: acquire_estimator()
    CFM->>TRT: set_input_shape(x, mask, mu, t, ...)
    CFM->>TRT: set_tensor_address(pointers)
    CFM->>CUDA: execute_async_v3()
    CUDA-->>CFM: Synchronize
    CFM->>CFM: Update x = x + dt * dphi_dt
```
**Sources:** [cosyvoice/flow/flow_matching.py:126-151]()

---

## Training Objectives

The training loss is computed by the `decoder.compute_loss` method (which maps to `BASECFM.compute_loss` from the `matcha` library).
*   **Vector Field Regression**: The model is trained to minimize the $L_1$ or $L_2$ distance between the predicted velocity and the target flow: $v_t - (x_1 - x_0)$ [cosyvoice/flow/flow.py:93-99]().
*   **Masking**: Loss is typically only calculated on non-padding frames if `only_mask_loss` is enabled [cosyvoice/flow/flow.py:33]().
*   **CFG Training**: During training, conditions are randomly dropped (zeroed out) at a `training_cfg_rate` (default 0.2) to enable unconditional estimation capability [cosyvoice/flow/flow_matching.py:30]().

**Sources:** [cosyvoice/flow/flow.py:82-100](), [cosyvoice/flow/flow_matching.py:29-31]()

---

# Page: HiFiGAN Vocoder: Waveform Synthesis

# HiFiGAN Vocoder: Waveform Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [cosyvoice/hifigan/discriminator.py](cosyvoice/hifigan/discriminator.py)
- [cosyvoice/hifigan/f0_predictor.py](cosyvoice/hifigan/f0_predictor.py)
- [cosyvoice/hifigan/generator.py](cosyvoice/hifigan/generator.py)
- [cosyvoice/hifigan/hifigan.py](cosyvoice/hifigan/hifigan.py)
- [cosyvoice/transformer/convolution.py](cosyvoice/transformer/convolution.py)
- [cosyvoice/utils/losses.py](cosyvoice/utils/losses.py)

</details>



The HiFiGAN vocoder in CosyVoice is responsible for transforming acoustic features (mel-spectrograms) generated by the Flow Matching module into high-fidelity audio waveforms. It adopts a source-filter paradigm, utilizing an F0 predictor and a harmonic-plus-noise source module to ensure stable pitch reconstruction and natural voice quality. The architecture supports both standard batch inference and causal, streaming inference.

## Architecture Overview

The vocoder is implemented through two primary generator classes: `HiFTGenerator` for batch processing and `CausalHiFTGenerator` for streaming scenarios. Both follow the BigVGAN/HiFTNet lineage, incorporating periodic activation functions and a multi-scale residual structure.

### Source-Filter Paradigm
Unlike standard HiFiGAN which generates audio directly from mel-spectrograms, CosyVoice uses an explicit source-filter approach:
1.  **F0 Prediction**: An `F0Predictor` estimates the fundamental frequency from the input features [cosyvoice/hifigan/f0_predictor.py:23-60]().
2.  **Source Generation**: The `SourceModuleHnNSF` (Harmonic-plus-Noise Neural Source Filter) uses the predicted F0 to generate a source signal consisting of sine waves (harmonics) and Gaussian noise [cosyvoice/hifigan/generator.py:346-417]().
3.  **Neural Filter**: The source signal and acoustic features are combined and passed through a series of upsampling blocks and residual layers to produce the final waveform.

### Component Map: Code to System
The following diagram maps the high-level vocoder components to their respective classes in the codebase.

**Vocoder Component Mapping**
```mermaid
graph TD
    subgraph "Acoustic Input"
        MEL["Mel-Spectrogram / Acoustic Features"]
    end

    subgraph "Source Generation Path"
        F0P["F0Predictor / CausalConvRNNF0Predictor"]
        SM["SourceModuleHnNSF"]
        SINE["SineGen / SineGen2"]
    end

    subgraph "Filter / Synthesis Path"
        GEN["HiFTGenerator / CausalHiFTGenerator"]
        RB["ResBlock"]
        SNK["Snake Activation"]
        ISTFT["ISTFTNet Output Layer"]
    end

    MEL --> F0P
    F0P --> SM
    SM --> SINE
    SINE --> GEN
    MEL --> GEN
    GEN --> RB
    RB --> SNK
    GEN --> ISTFT
    ISTFT --> WAVE["Final Waveform"]

    style F0P fill:none,stroke-width:2px
    style SM fill:none,stroke-width:2px
    style GEN fill:none,stroke-width:2px
```
Sources: [cosyvoice/hifigan/generator.py:46-117](), [cosyvoice/hifigan/generator.py:346-417](), [cosyvoice/hifigan/f0_predictor.py:62-103]()

---

## Key Modules and Implementation

### 1. F0 Predictor
The `F0Predictor` is a convolutional network that maps input acoustic features to a continuous F0 contour.
*   **Standard**: `ConvRNNF0Predictor` uses symmetric convolutions [cosyvoice/hifigan/f0_predictor.py:23-60]().
*   **Causal**: `CausalConvRNNF0Predictor` uses `CausalConv1d` to ensure the prediction only depends on past frames, supporting real-time streaming [cosyvoice/hifigan/f0_predictor.py:62-103]().

### 2. ResBlock with Snake Activation
The core transformation unit is the `ResBlock`. It utilizes the **Snake activation function** (`Snake` class), which is designed to better model periodic signals like speech by providing a periodic inductive bias [cosyvoice/hifigan/generator.py:101-108]().
*   The block consists of two sequences of activations and convolutions (`convs1` and `convs2`) [cosyvoice/hifigan/generator.py:57-58]().
*   It supports `causal` mode, switching from standard `Conv1d` to `CausalConv1d` [cosyvoice/hifigan/generator.py:69-77]().

### 3. SourceModuleHnNSF
This module implements the "Harmonic-plus-Noise" mechanism. It generates a harmonic signal based on F0 and mixes it with a noise component to form the excitation signal for the neural filter [cosyvoice/hifigan/generator.py:346-352]().
*   **SineGen**: Generates the sine wave harmonics based on the sampling rate and fundamental frequency [cosyvoice/hifigan/generator.py:125-189]().

### 4. ISTFTNet Integration
For efficient synthesis, the vocoder can output audio via an Inverse Short-Time Fourier Transform (ISTFT) layer rather than purely time-domain upsampling. The `HiFTGenerator` calculates the magnitude and phase to reconstruct the waveform using `torch.istft` [cosyvoice/hifigan/generator.py:586-591]().

---

## Streaming and Causal Primitives

To achieve low-latency streaming, CosyVoice uses specialized causal primitives that maintain a state (cache) between chunks.

| Primitive | Class | Purpose |
| :--- | :--- | :--- |
| **Causal Conv** | `CausalConv1d` | Implements left-padded convolution to prevent look-ahead [cosyvoice/transformer/convolution.py:150-187](). |
| **Downsample** | `CausalConv1dDownSample` | Causal strided convolution for feature compression [cosyvoice/transformer/convolution.py:190-217](). |
| **Upsample** | `CausalConv1dUpsample` | Causal transposed convolution for waveform reconstruction [cosyvoice/transformer/convolution.py:220-249](). |

**Data Flow in CausalHiFTGenerator**
```mermaid
sequenceDiagram
    participant F as Flow Output (Mel)
    participant C as CausalF0Predictor
    participant S as SourceModule
    participant G as CausalHiFTGenerator
    participant W as Waveform Chunk

    F->>C: Current Mel Chunk
    C->>C: Apply CausalConv (using cache)
    C->>S: Predicted F0
    S->>G: Harmonic Source Signal
    F->>G: Current Mel Chunk
    G->>G: Upsampling + ResBlocks (Causal)
    G->>W: Generated Audio Samples
```
Sources: [cosyvoice/hifigan/generator.py:613-750](), [cosyvoice/transformer/convolution.py:150-187]()

---

## Training and Discriminators

The vocoder is trained using a Generative Adversarial Network (GAN) framework. The `HiFiGan` class coordinates the training logic between the generator and the discriminators [cosyvoice/hifigan/hifigan.py:9-20]().

### Discriminator Architecture
CosyVoice employs a `MultipleDiscriminator` strategy, combining:
1.  **Multi-Period Discriminator (MPD)**: Analyzes the signal at different periodic intervals.
2.  **Multi-Resolution Discriminator (MRD)**: Analyzes the magnitude spectrograms at multiple STFT resolutions [cosyvoice/hifigan/discriminator.py:38-57]().

### Loss Functions
The generator is optimized using a combination of several losses:
*   **Adversarial Loss**: `generator_loss` from the GAN framework [cosyvoice/hifigan/hifigan.py:40]().
*   **Feature Matching Loss**: `feature_loss` which compares intermediate discriminator features [cosyvoice/hifigan/hifigan.py:41]().
*   **Mel-Spectrogram Loss**: `mel_loss` ensuring acoustic consistency [cosyvoice/hifigan/hifigan.py:42]().
*   **TPR Loss**: `tpr_loss` (Total Polar Reconstruction) to improve phase modeling [cosyvoice/hifigan/hifigan.py:44]().
*   **F0 Loss**: L1 loss between predicted and ground-truth F0 [cosyvoice/hifigan/hifigan.py:47]().

Sources: [cosyvoice/hifigan/hifigan.py:32-51](), [cosyvoice/hifigan/discriminator.py:15-35](), [cosyvoice/utils/losses.py:6-22]()

---

# Page: Transformer Building Blocks

# Transformer Building Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cosyvoice/bin/export_jit.py](cosyvoice/bin/export_jit.py)
- [cosyvoice/bin/export_onnx.py](cosyvoice/bin/export_onnx.py)
- [cosyvoice/flow/decoder.py](cosyvoice/flow/decoder.py)
- [cosyvoice/tokenizer/tokenizer.py](cosyvoice/tokenizer/tokenizer.py)
- [cosyvoice/transformer/attention.py](cosyvoice/transformer/attention.py)
- [cosyvoice/transformer/decoder.py](cosyvoice/transformer/decoder.py)
- [cosyvoice/transformer/embedding.py](cosyvoice/transformer/embedding.py)
- [cosyvoice/transformer/encoder.py](cosyvoice/transformer/encoder.py)
- [cosyvoice/transformer/encoder_layer.py](cosyvoice/transformer/encoder_layer.py)
- [cosyvoice/transformer/upsample_encoder.py](cosyvoice/transformer/upsample_encoder.py)
- [cosyvoice/utils/common.py](cosyvoice/utils/common.py)
- [cosyvoice/utils/mask.py](cosyvoice/utils/mask.py)

</details>



This page serves as a technical reference for the shared transformer primitives and architectural components utilized across the CosyVoice ecosystem, including the LLM, Flow Matching encoder, and HiFTNet vocoder. These blocks provide the foundation for sequence modeling, acoustic feature processing, and streaming capabilities.

## Core Encoder Architectures

CosyVoice relies on two primary encoder variants: the `BaseEncoder` for standard sequence modeling and the `UpsampleConformerEncoder` for tasks requiring temporal resolution adjustments, such as mapping text tokens to acoustic frames.

### BaseEncoder
The `BaseEncoder` [cosyvoice/transformer/encoder.py:37-57]() implements a standard stack of Transformer or Conformer layers. It manages input embedding via subsampling layers, positional encoding, and handles the application of chunk-based masks for streaming inference.

*   **Subsampling**: Supports multiple strategies including `linear`, `conv2d`, `conv2d6`, and `conv2d8` [cosyvoice/transformer/encoder.py:93-99]().
*   **Gradient Checkpointing**: Optionally uses `torch.utils.checkpoint` to reduce memory usage during training [cosyvoice/transformer/encoder.py:153-157]().

### UpsampleConformerEncoder
Used primarily in the Flow Matching stage, the `UpsampleConformerEncoder` [cosyvoice/transformer/upsample_encoder.py:106-166]() extends the conformer architecture with upsampling capabilities to match target acoustic feature lengths.

| Component | Description |
| :--- | :--- |
| `Upsample1D` | A 1D upsampling layer that uses `F.interpolate` followed by a `Conv1d` to increase sequence length [cosyvoice/transformer/upsample_encoder.py:37-64](). |
| `PreLookaheadLayer` | A residual block that uses a lookahead convolution to capture future context during streaming [cosyvoice/transformer/upsample_encoder.py:66-103](). |

**Sources:** [cosyvoice/transformer/encoder.py](), [cosyvoice/transformer/upsample_encoder.py]()

## Attention Mechanisms

The codebase implements several attention variants to handle different positional encoding schemes and streaming requirements.

### MultiHeadedAttention
The standard `MultiHeadedAttention` [cosyvoice/transformer/attention.py:26-51]() provides the base implementation for scaled dot-product attention. It supports:
*   **Linear Transformations**: Separate projections for Q, K, and V [cosyvoice/transformer/attention.py:47-50]().
*   **KV Caching**: Maintains `att_cache` for efficient autoregressive or chunk-based decoding [cosyvoice/transformer/attention.py:156-165]().

### RelPositionMultiHeadedAttention
A specialized variant that incorporates relative positional information directly into the attention score calculation, following the Transformer-XL approach [cosyvoice/transformer/attention.py:193-219]().

**Sources:** [cosyvoice/transformer/attention.py]()

## Causal Primitives for Streaming

To support low-latency streaming, CosyVoice utilizes causal versions of standard neural layers to ensure that current outputs do not depend on future inputs.

### Causal Convolution
The `CausalConv1d` [cosyvoice/flow/decoder.py:36-63]() class inherits from `torch.nn.Conv1d` and implements causality by applying a left-padding of `kernel_size - 1` before the convolution operation.

### Causal Blocks
*   **CausalBlock1D**: A sequence of `CausalConv1d`, `LayerNorm`, and `Mish` activation [cosyvoice/flow/decoder.py:65-79]().
*   **CausalResnetBlock1D**: A residual block composed of two `CausalBlock1D` units [cosyvoice/flow/decoder.py:81-86]().

**Sources:** [cosyvoice/flow/decoder.py]()

## Masking and Utilities

Masking is critical for both training (padding) and inference (streaming/causality).

### Chunk Masking Logic
The `add_optional_chunk_mask` function [cosyvoice/utils/mask.py:161-210]() is the central utility for generating attention masks. It supports:
1.  **Full Context**: Standard bidirectional attention.
2.  **Static Chunk**: Fixed-size window attention.
3.  **Dynamic Chunk**: Randomly sized chunks during training to improve model robustness to different latency settings.

### Utility Functions
*   **pad_list**: Pads a list of variable-length tensors into a single batch tensor [cosyvoice/utils/common.py:56-102]().
*   **th_accuracy**: Computes prediction accuracy while ignoring specific label IDs (e.g., padding) [cosyvoice/utils/common.py:105-124]().

**Sources:** [cosyvoice/utils/mask.py](), [cosyvoice/utils/common.py]()

## System-to-Code Mapping

The following diagrams illustrate how high-level architectural concepts map to specific code entities within the building blocks.

### Encoder Data Flow
This diagram shows the relationship between the `BaseEncoder` and its internal layers.

```mermaid
graph TD
    subgraph "Encoder Architecture"
        Input["Input Tensors (xs, xs_lens)"]
        Embed["COSYVOICE_SUBSAMPLE_CLASSES (embed)"]
        PosEnc["COSYVOICE_EMB_CLASSES (pos_emb)"]
        Layers["Encoder Layers (forward_layers)"]
        Norm["after_norm (LayerNorm)"]
        
        Input --> Embed
        Embed --> PosEnc
        PosEnc --> Layers
        Layers --> Norm
    end

    subgraph "Code Entities"
        BaseEncoder["BaseEncoder (cosyvoice/transformer/encoder.py)"]
        LayerType["ConformerEncoderLayer / TransformerEncoderLayer"]
        MaskUtil["add_optional_chunk_mask (cosyvoice/utils/mask.py)"]
    end

    BaseEncoder --- Input
    Layers --- LayerType
    Layers --- MaskUtil
```

### Flow Matching Decoder Primitives
This diagram associates the Flow Matching components with their causal building blocks.

```mermaid
graph LR
    subgraph "Natural Language: Flow Decoder"
        "Causal Conv" 
        "Residual Block"
        "Upsampling"
    end

    subgraph "Code Entity Space"
        CausalConv1d["CausalConv1d (cosyvoice/flow/decoder.py)"]
        CausalResnetBlock1D["CausalResnetBlock1D (cosyvoice/flow/decoder.py)"]
        Upsample1D["Upsample1D (matcha/models/components/decoder.py)"]
    end

    "Causal Conv" --> CausalConv1d
    "Residual Block" --> CausalResnetBlock1D
    "Upsampling" --> Upsample1D
```

**Sources:** [cosyvoice/transformer/encoder.py](), [cosyvoice/flow/decoder.py](), [cosyvoice/utils/mask.py]()

Would you like the summary of the next section, **2.6. Tokenizer & Special Tokens**?

---

# Page: Tokenizer & Special Tokens

# Tokenizer & Special Tokens

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosyvoice/bin/export_jit.py](cosyvoice/bin/export_jit.py)
- [cosyvoice/bin/export_onnx.py](cosyvoice/bin/export_onnx.py)
- [cosyvoice/flow/decoder.py](cosyvoice/flow/decoder.py)
- [cosyvoice/tokenizer/assets/multilingual_zh_ja_yue_char_del.tiktoken](cosyvoice/tokenizer/assets/multilingual_zh_ja_yue_char_del.tiktoken)
- [cosyvoice/tokenizer/tokenizer.py](cosyvoice/tokenizer/tokenizer.py)
- [cosyvoice/transformer/upsample_encoder.py](cosyvoice/transformer/upsample_encoder.py)
- [cosyvoice/utils/mask.py](cosyvoice/utils/mask.py)

</details>



CosyVoice utilizes a hybrid tokenization strategy to bridge natural language text, phonetic representations, and specific audio control signals. The system transitions from a multilingual tiktoken-based vocabulary in CosyVoice1 to a Qwen2-based AutoTokenizer in CosyVoice2 and CosyVoice3, supplemented by a rich set of special tokens for audio events, emotions, and TTS-specific control sequences.

## Tokenizer Architecture

The `get_tokenizer` factory function [cosyvoice/tokenizer/tokenizer.py:210-238]() serves as the primary entry point for instantiating the appropriate tokenizer based on the model version and task requirements.

### CosyVoice1: Tiktoken Multilingual
CosyVoice1 relies on `tiktoken` for efficient byte-pair encoding. It uses a custom vocabulary `multilingual_zh_ja_yue_char_del.tiktoken` [cosyvoice/tokenizer/tokenizer.py:226]() which includes extensive support for Chinese, Japanese, and Cantonese characters.

### CosyVoice2 & CosyVoice3: Qwen2 Wrapper
`CosyVoice2Tokenizer` wraps the HuggingFace `AutoTokenizer` (specifically targeting Qwen2 models) to leverage large-scale language model pre-training. It extends the base Qwen2 vocabulary with audio-specific special tokens.

| Class | Base Implementation | Key Feature |
| :--- | :--- | :--- |
| `CosyVoice2Tokenizer` | `transformers.AutoTokenizer` | Qwen2-based, includes `[breath]`, `[laughter]` [cosyvoice/tokenizer/tokenizer.py:241-274]() |
| `CosyVoice3Tokenizer` | `transformers.AutoTokenizer` | Inherits CosyVoice2, adds phonetic/pinyin token support [cosyvoice/tokenizer/tokenizer.py:277-316]() |

### Tokenizer Factory Flow
The following diagram illustrates how the system selects and initializes tokenizers.

**Tokenizer Selection Logic**
```mermaid
graph TD
    A["get_tokenizer(multilingual, language, task)"] --> B{multilingual?}
    B -- "True" --> C["Load 'multilingual_zh_ja_yue_char_del.tiktoken'"]
    B -- "False" --> D["Load 'gpt2.tiktoken'"]
    C --> E["Initialize tiktoken.Encoding"]
    E --> F["Wrap in whisper.tokenizer.Tokenizer"]
    
    G["CosyVoice2Tokenizer(token_path)"] --> H["AutoTokenizer.from_pretrained(token_path)"]
    H --> I["Add Special Tokens: [breath], [laughter], etc."]
    
    J["CosyVoice3Tokenizer(token_path)"] --> G
    J --> K["Add Phonetic Tokens: TTS/B, TTS/O, TTS/SP*"]
```
**Sources:** [cosyvoice/tokenizer/tokenizer.py:170-206](), [cosyvoice/tokenizer/tokenizer.py:210-238](), [cosyvoice/tokenizer/tokenizer.py:241-316]()

---

## Special Audio Event Tokens

To enable expressive TTS and instruction-following, CosyVoice defines several categories of special tokens that represent non-speech audio events or emotional states.

### Audio Events & Emotions
These tokens are registered during encoding initialization in `get_encoding` [cosyvoice/tokenizer/tokenizer.py:183-184]().

*   **Events:** `<|ASR|>`, `<|AED|>`, `<|SER|>`, `<|Speech|>`, `<|Laughter|>`, `<|Applause|>`, `<|BGM|>`.
*   **Emotions:** `<|HAPPY|>`, `<|SAD|>`, `<|ANGRY|>`, `<|NEUTRAL|>`.

### Natural Language Tags (CosyVoice2/3)
In the Qwen2-based tokenizers, these are represented as bracketed tags in the `additional_special_tokens` list [cosyvoice/tokenizer/tokenizer.py:248-256]():
*   `[breath]`, `[laughter]`, `[noise]`, `[cough]`, `[lipsmack]`, `[sigh]`.
*   Formatting tags: `<strong>`, `</strong>`.

**Sources:** [cosyvoice/tokenizer/tokenizer.py:136-155](), [cosyvoice/tokenizer/tokenizer.py:245-257]()

---

## TTS Control & Phonetic Tokens

CosyVoice3 introduces specialized tokens for fine-grained control over the text-to-speech synthesis process, particularly for handling phonetic inputs (pinyin) and structural markers.

### TTS Vocal Tokens
Defined in the `TTS_Vocal_Token` dictionary [cosyvoice/tokenizer/tokenizer.py:157-166](), these tokens manage the flow and prosody of generated speech:

*   **Structural:** `<|TTS/B|>` (Beginning), `<|TTS/O|>` (Output/End).
*   **Phonetic/Speaker Markers:** `<|TTS/SP01|>` through `<|TTS/SP13|>`. These are used to delineate specific phonetic units or speaker-dependent features during the `inference_instruct` modes.

### Phonetic Support
`CosyVoice3Tokenizer` specifically adds tokens for pinyin-based synthesis, allowing the model to process raw phonetic strings alongside standard text. This is critical for the `inference_instruct2` mode where precise pronunciation control is required.

**Phonetic Token Processing**
```mermaid
graph LR
    subgraph "Natural Language Space"
        InputText["'Hello [laughter] [breath]'"]
        Pinyin["'ni3 hao3'"]
    end

    subgraph "Code Entity Space: CosyVoice3Tokenizer"
        Tkn["CosyVoice3Tokenizer"]
        Qwen2["Qwen2 AutoTokenizer"]
        SpecialTkn["TTS_Vocal_Token Map"]
    end

    InputText --> Tkn
    Pinyin --> Tkn
    Tkn --> Qwen2
    Tkn --> SpecialTkn
    SpecialTkn --> OutTokens["[151643, 151646, ...]"]
```
**Sources:** [cosyvoice/tokenizer/tokenizer.py:157-166](), [cosyvoice/tokenizer/tokenizer.py:277-316]()

---

## Implementation Details

### Tiktoken Encoding Factory
The `get_encoding` function [cosyvoice/tokenizer/tokenizer.py:169-206]() manually constructs the `tiktoken.Encoding` object. It:
1.  Loads base ranks from `.tiktoken` files [cosyvoice/tokenizer/tokenizer.py:171-175]().
2.  Appends special tokens starting from the end of the base vocabulary [cosyvoice/tokenizer/tokenizer.py:179-198]().
3.  Registers 1501 timestamp tokens (e.g., `<|0.02|>`) for alignment tasks [cosyvoice/tokenizer/tokenizer.py:193]().

### Tokenizer Usage in Inference
During inference, the tokenizer is called within the `CosyVoiceFrontEnd` to convert normalized text into a tensor of IDs. For example, in `CosyVoice2`, the tokenizer handles the `<|im_start|>` and `<|im_end|>` tokens used for chat-style instructions.

| Feature | File Path | Line Range |
| :--- | :--- | :--- |
| Tiktoken Vocabulary | `cosyvoice/tokenizer/assets/multilingual_zh_ja_yue_char_del.tiktoken` | [1-1242418]() |
| Language Code Mapping | `cosyvoice/tokenizer/tokenizer.py` | [11-134]() |
| Special Token Registration | `cosyvoice/tokenizer/tokenizer.py` | [179-194]() |
| CosyVoice3 Initialization | `cosyvoice/tokenizer/tokenizer.py` | [277-316]() |

**Sources:** [cosyvoice/tokenizer/tokenizer.py:11-134](), [cosyvoice/tokenizer/tokenizer.py:169-206](), [cosyvoice/tokenizer/tokenizer.py:277-316]()

---

# Page: Inference Orchestration & Streaming

# Inference Orchestration & Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosyvoice/cli/cosyvoice.py](cosyvoice/cli/cosyvoice.py)
- [cosyvoice/cli/model.py](cosyvoice/cli/model.py)

</details>



Inference orchestration in CosyVoice is managed by the `CosyVoiceModel` class and its specialized variants. This layer acts as the conductor for the multi-stage pipeline, coordinating the asynchronous generation of speech tokens by the LLM, the transformation of these tokens into acoustic features via Flow Matching, and the final synthesis into waveforms using the HiFTNet vocoder. The system is designed for high-throughput streaming, utilizing threaded execution and per-request state management to minimize first-chunk latency.

### Pipeline Orchestration Logic

The orchestration follows a producer-consumer pattern. When `tts()` is invoked, it spawns a dedicated thread (`llm_job`) to run the LLM. This thread populates a session-specific queue with speech tokens, while the main thread consumes these tokens in chunks to drive the Flow and HiFT modules.

#### System Orchestration Flow
The following diagram illustrates how the CLI-level `CosyVoice` class interacts with the `CosyVoiceModel` orchestration layer and the underlying neural components.

```mermaid
graph TD
    subgraph "CLI Layer (cosyvoice/cli/cosyvoice.py)"
        CV["CosyVoice"] -- "calls" --> TTS["CosyVoiceModel.tts()"]
    end

    subgraph "Orchestration Layer (cosyvoice/cli/model.py)"
        TTS -- "spawns" --> LLM_JOB["llm_job thread"]
        TTS -- "loops" --> T2W["token2wav processing"]
        
        LLM_JOB -- "populates" --> ST_DICT["tts_speech_token_dict[uuid]"]
        T2W -- "reads from" --> ST_DICT
    end

    subgraph "Neural Pipeline"
        LLM_JOB -- "executes" --> LLM_MOD["self.llm.inference()"]
        T2W -- "executes" --> FLOW["self.flow.inference()"]
        FLOW -- "executes" --> HIFT["self.hift.inference()"]
    end

    subgraph "State Management (UUID Caches)"
        FC["flow_cache_dict"]
        HC["hift_cache_dict"]
        MO["mel_overlap_dict"]
    end

    T2W -. "manages" .-> FC
    T2W -. "manages" .-> HC
    T2W -. "manages" .-> MO
```
**Sources:** [cosyvoice/cli/model.py:29-63](), [cosyvoice/cli/model.py:101-131](), [cosyvoice/cli/cosyvoice.py:85-88]()

---

### CosyVoiceModel: Threaded Pipeline & Cache Management

The `CosyVoiceModel` class maintains several internal dictionaries keyed by `uuid` to handle concurrent requests and streaming state. This includes caches for the Flow Matching ODE solver and the HiFTNet source-filter state, ensuring that audio chunks are generated with seamless transitions.

*   **Threaded Execution**: The `llm_job` function runs the LLM inference (either standard or `bistream` for CosyVoice2/3) and handles silent token filtering [cosyvoice/cli/model.py:101-125]().
*   **Token Accumulation**: The main `tts()` loop monitors `self.tts_speech_token_dict` and waits until enough tokens (defined by `token_min_hop_len`) are available to process a chunk [cosyvoice/cli/model.py:145-165]().
*   **Streaming Overlap**: To prevent artifacts between chunks, the system uses a Hamming window for fade-in/out transitions managed via `mel_overlap_dict` and `mel_window` [cosyvoice/cli/model.py:44-46]().

For a deep dive into the threading implementation, Hamming fade logic, and version-specific handling for FSQ tokens, see **[CosyVoiceModel: Threaded Pipeline & Cache Management](#3.1)**.

**Sources:** [cosyvoice/cli/model.py:29-63](), [cosyvoice/cli/model.py:145-180]()

---

### Optimization Backends: JIT, TensorRT & vLLM

To achieve production-grade Real-Time Factor (RTF), CosyVoice supports multiple hardware acceleration paths. These are integrated directly into the `CosyVoiceModel` initialization and loading routines.

| Backend | Component Target | Code Entity |
| :--- | :--- | :--- |
| **TorchScript JIT** | LLM & Flow Encoder | `load_jit()` [cosyvoice/cli/model.py:75-82]() |
| **TensorRT** | Flow Decoder Estimator | `load_trt()` [cosyvoice/cli/model.py:83-93]() |
| **vLLM** | CosyVoice2/3 LLM | `export_cosyvoice2_vllm` [cosyvoice/utils/file_utils.py:25]() |

#### Backend Integration Mapping
This diagram shows how different optimization flags in the CLI layer map to specific model loading logic and backend wrappers.

```mermaid
graph LR
    START["CosyVoice.__init__"] --> JIT_CHECK{"load_jit?"}
    START --> TRT_CHECK{"load_trt?"}

    JIT_CHECK -- "True" --> LJ["CosyVoiceModel.load_jit()"]
    LJ -- "loads" --> TS_ZIP["*.zip (TorchScript)"]

    TRT_CHECK -- "True" --> LT["CosyVoiceModel.load_trt()"]
    LT -- "wraps" --> TRT_WRAP["TrtContextWrapper"]
    TRT_WRAP -- "executes" --> TRT_PLAN["*.plan (TensorRT Engine)"]

    subgraph "Accelerated Entities"
        TS_ZIP --> LLM_ENC["llm.text_encoder"]
        TRT_PLAN --> FLOW_EST["flow.decoder.estimator"]
    end
```

For details on exporting models to these formats and the performance implications of PagedAttention via vLLM, see **[Optimization Backends: JIT, TensorRT & vLLM](#3.2)**.

**Sources:** [cosyvoice/cli/model.py:75-93](), [cosyvoice/cli/cosyvoice.py:54-62](), [cosyvoice/utils/common.py:26]()

---

### Request Lifecycle & UUID Management

Every inference request is assigned a unique `uuid` [cosyvoice/cli/model.py:136](). This identifier is used to isolate the state of the streaming pipeline across the following dictionaries:

*   `tts_speech_token_dict`: Stores generated tokens from the LLM [cosyvoice/cli/model.py:58]().
*   `llm_end_dict`: Boolean flag indicating if the LLM has finished for a specific request [cosyvoice/cli/model.py:59]().
*   `flow_cache_dict` / `hift_cache_dict`: Stores the internal hidden states required for causal (streaming) inference in the Flow and Vocoder modules [cosyvoice/cli/model.py:61-62]().

The system uses a `threading.Lock()` to ensure thread-safe access to these dictionaries during the concurrent execution of `llm_job` and the main synthesis loop [cosyvoice/cli/model.py:56]().

**Sources:** [cosyvoice/cli/model.py:56-62](), [cosyvoice/cli/model.py:136-140]()

---

# Page: CosyVoiceModel: Threaded Pipeline & Cache Management

# CosyVoiceModel: Threaded Pipeline & Cache Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosyvoice/cli/cosyvoice.py](cosyvoice/cli/cosyvoice.py)
- [cosyvoice/cli/model.py](cosyvoice/cli/model.py)
- [cosyvoice/utils/common.py](cosyvoice/utils/common.py)

</details>



The `CosyVoiceModel` class serves as the central orchestration layer for the CosyVoice inference pipeline. It manages the lifecycle of speech generation by coordinating three primary neural components: the LLM (Large Language Model) for token generation, the Flow Matching model for acoustic feature synthesis, and the HiFTNet vocoder for waveform reconstruction.

## Threaded Producer-Consumer Architecture

`CosyVoiceModel` implements a multi-threaded producer-consumer pattern to enable low-latency streaming. The pipeline is split into two main execution contexts: the `llm_job` thread (producer) and the `token2wav` processing loop (consumer).

### Data Flow Overview

The following diagram illustrates the relationship between the threading entities and the model components.

**Diagram: CosyVoice Inference Pipeline Threading**
```mermaid
graph TD
    subgraph "Producer Thread (llm_job)"
        A["llm_job()"] --> B["llm.inference() / inference_bistream()"]
        B --> C["tts_speech_token_dict[uuid]"]
        C --> D["llm_end_dict[uuid] = True"]
    end

    subgraph "Consumer Thread (tts)"
        E["tts() loop"] -- "Polls" --> C
        E --> F["token2wav()"]
        F --> G["flow.encoder"]
        G --> H["flow.decoder"]
        H --> I["hift.generator"]
        I --> J["Yield Audio Chunk"]
    end

    D -. "Signal Completion" .-> E
```
**Sources:** [cosyvoice/cli/model.py:101-127](), [cosyvoice/cli/model.py:165-212]()

### The llm_job Thread
When `tts()` is called, it spawns a background thread running `llm_job` [cosyvoice/cli/model.py:186](). This thread:
1.  Executes the LLM to generate speech tokens either in batch or via `inference_bistream` for CosyVoice2/3 [cosyvoice/cli/model.py:106-120]().
2.  Appends generated tokens to a shared list stored in `self.tts_speech_token_dict[uuid]` [cosyvoice/cli/model.py:127]().
3.  Implements **Silent Token Handling**: In CosyVoice3, if the LLM generates excessive silent/breath tokens (FSQ-based), the thread truncates them to a maximum of 5 to prevent unnatural pauses [cosyvoice/cli/model.py:122-125]().

## Token Accumulation & Windowing

The consumer loop in `tts()` waits for a minimum number of tokens before triggering the acoustic pipeline. This is governed by `token_min_hop_len` and `token_max_hop_len`.

| Parameter | Value (Formula) | Description |
| :--- | :--- | :--- |
| `token_min_hop_len` | $2 \times \text{input\_frame\_rate}$ | Minimum tokens required for a streaming chunk [cosyvoice/cli/model.py:41](). |
| `token_max_hop_len` | $4 \times \text{input\_frame\_rate}$ | Maximum tokens processed in one step [cosyvoice/cli/model.py:42](). |
| `token_overlap_len` | 20 | Number of tokens overlapped between consecutive chunks for context [cosyvoice/cli/model.py:43](). |

**Sources:** [cosyvoice/cli/model.py:41-43](), [cosyvoice/cli/model.py:189-204]()

## Cache Management & Smoothing

To ensure seamless transitions between audio chunks, `CosyVoiceModel` maintains several cache dictionaries keyed by request `uuid`.

### flow_cache_dict
Stores the internal states of the Flow Matching model. In streaming mode, the Flow Matching encoder (Conformer-based) requires historical context to maintain prosodic consistency.
*   **Location:** [cosyvoice/cli/model.py:61]()
*   **Usage:** Passed into `self.flow` during `token2wav` calls [cosyvoice/cli/model.py:149]().

### mel_overlap_dict & Hamming Fade
To prevent clicking sounds at chunk boundaries, the model performs a Hamming window fade-in/fade-out on the Mel-spectrograms.
1.  The `mel_overlap_len` is calculated based on the token overlap [cosyvoice/cli/model.py:45]().
2.  A `mel_window` (Hamming) is applied to the overlapping region between the current chunk and the previous chunk stored in `mel_overlap_dict` [cosyvoice/cli/model.py:46](), [cosyvoice/utils/common.py:170-184]().

### hift_cache_dict
The HiFTNet vocoder is causal. It maintains a cache of the last 20 Mel frames (`mel_cache_len`) and the corresponding source signal (`source_cache_len`) to ensure the convolution buffers are correctly primed for the next chunk [cosyvoice/cli/model.py:48-49]().

**Sources:** [cosyvoice/cli/model.py:45-51](), [cosyvoice/cli/model.py:155-159]()

## Model Variant Differences

The pipeline behavior adapts based on the model version (CosyVoice1 vs. CosyVoice2/3).

**Diagram: Model Logic Branching**
```mermaid
graph LR
    A["CosyVoiceModel.tts()"] --> B{"Model Version?"}
    B -- "CosyVoice1" --> C["Batch LLM Generation"]
    B -- "CosyVoice2/3" --> D["Bistream Streaming LLM"]
    D --> E{"CosyVoice3?"}
    E -- "Yes" --> F["FSQ Silent Token Filtering"]
    E -- "No" --> G["Standard Token Stream"]
    C --> H["token2wav()"]
    F --> H
    G --> H
```

| Feature | CosyVoice1 | CosyVoice2 | CosyVoice3 |
| :--- | :--- | :--- | :--- |
| **LLM Inference** | `inference` (Batch) | `inference_bistream` | `inference_bistream` |
| **Input Text** | Static | Streaming Generator | Streaming Generator |
| **Token Type** | Speech Tokens | Speech Tokens | FSQ (Vector Quantized) |
| **Special Handling** | None | None | `silent_tokens` filtering |

**Sources:** [cosyvoice/cli/model.py:104-125](), [cosyvoice/cli/model.py:228-232](), [cosyvoice/cli/model.py:270-275]()

## Hardware Acceleration: JIT & TensorRT

`CosyVoiceModel` supports dynamic loading of optimized backends to improve RTF (Real Time Factor).

*   **JIT (TorchScript):** `load_jit()` replaces the `text_encoder` and `llm` with serialized TorchScript modules for faster execution [cosyvoice/cli/model.py:75-81]().
*   **TensorRT:** `load_trt()` replaces the Flow Matching `estimator` (the most compute-intensive part) with a TensorRT engine. It uses `TrtContextWrapper` to manage concurrent execution contexts [cosyvoice/cli/model.py:83-93]().
*   **vLLM:** When using CosyVoice2/3, the LLM can be offloaded to vLLM via `load_vllm`, which bypasses the standard `llm_job` thread logic in favor of vLLM's internal scheduler [cosyvoice/cli/model.py:236-240]().

**Sources:** [cosyvoice/cli/model.py:75-93](), [cosyvoice/cli/model.py:236-240]()

---

# Page: Optimization Backends: JIT, TensorRT & vLLM

# Optimization Backends: JIT, TensorRT & vLLM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosyvoice/bin/export_jit.py](cosyvoice/bin/export_jit.py)
- [cosyvoice/bin/export_onnx.py](cosyvoice/bin/export_onnx.py)
- [cosyvoice/flow/decoder.py](cosyvoice/flow/decoder.py)
- [cosyvoice/tokenizer/tokenizer.py](cosyvoice/tokenizer/tokenizer.py)
- [cosyvoice/transformer/upsample_encoder.py](cosyvoice/transformer/upsample_encoder.py)
- [cosyvoice/utils/common.py](cosyvoice/utils/common.py)
- [cosyvoice/utils/file_utils.py](cosyvoice/utils/file_utils.py)
- [cosyvoice/utils/mask.py](cosyvoice/utils/mask.py)
- [cosyvoice/vllm/cosyvoice2.py](cosyvoice/vllm/cosyvoice2.py)
- [example.py](example.py)
- [runtime/triton_trtllm/run_cosyvoice3.sh](runtime/triton_trtllm/run_cosyvoice3.sh)
- [runtime/triton_trtllm/scripts/convert_cosyvoice3_to_hf.py](runtime/triton_trtllm/scripts/convert_cosyvoice3_to_hf.py)
- [vllm_example.py](vllm_example.py)

</details>



CosyVoice provides three primary hardware acceleration paths to optimize inference performance across different stages of the pipeline (LLM, Flow Matching, and Vocoder). These backends target specific hardware capabilities: **TorchScript JIT** for general PyTorch environment speedups, **TensorRT** for high-performance NVIDIA GPU inference via ONNX conversion, and **vLLM** for large-scale LLM serving using PagedAttention.

## 1. TorchScript JIT Optimization

The JIT (Just-In-Time) backend utilizes PyTorch's `torch.jit` to compile model components into a hardware-independent intermediate representation. This is primarily used for the LLM text encoder and the Flow Matching encoder.

### Implementation Details
The `export_jit.py` script automates the conversion process. It performs three key optimization steps:
1.  **Scripting**: `torch.jit.script(model)` converts the model to TorchScript [cosyvoice/bin/export_jit.py:42]().
2.  **Freezing**: `torch.jit.freeze(script)` simplifies the graph by inlining constants and removing training-only metadata [cosyvoice/bin/export_jit.py:44-46]().
3.  **Inference Optimization**: `torch.jit.optimize_for_inference(script)` applies hardware-specific optimizations like dropout removal and batchnorm folding [cosyvoice/bin/export_jit.py:47]().

### Exported Components
| Model Component | Preserved Attributes | File Path |
| :--- | :--- | :--- |
| **LLM Text Encoder** | None | `llm.text_encoder.fp[16/32].zip` |
| **LLM Main Decoder** | `forward_chunk` | `llm.llm.fp[16/32].zip` |
| **Flow Encoder** | None | `flow.encoder.fp[16/32].zip` |

Sources: [cosyvoice/bin/export_jit.py:41-48](), [cosyvoice/bin/export_jit.py:63-93]()

---

## 2. TensorRT Acceleration

TensorRT provides the highest performance for the **Flow Matching Estimator**, which is often the computational bottleneck during acoustic feature generation. The pipeline involves exporting the PyTorch estimator to ONNX and then compiling it to a serialized TensorRT engine.

### ONNX Export
The `export_onnx.py` script exports the `model.flow.decoder.estimator` with dynamic axes for `seq_len` to support variable-length speech generation [cosyvoice/bin/export_onnx.py:63-87]().

### Engine Conversion
The function `convert_onnx_to_trt` handles the engine building process:
*   **Precision**: Supports `fp16` mode by setting `trt.BuilderFlag.FP16` [cosyvoice/utils/file_utils.py:63-64]().
*   **Optimization Profiles**: Configures `min_shape`, `opt_shape`, and `max_shape` for dynamic inputs [cosyvoice/utils/file_utils.py:65-74]().
*   **Memory Management**: Sets a workspace limit (default 4GB) to facilitate complex graph optimizations [cosyvoice/utils/file_utils.py:62]().

### Data Flow: ONNX to TensorRT
```mermaid
graph TD
    subgraph "PyTorch Space"
        A["estimator = model.flow.decoder.estimator"] --> B["torch.onnx.export"]
    end
    subgraph "Optimization Space"
        B --> C["flow.decoder.estimator.fp32.onnx"]
        C --> D["trt.Builder.build_serialized_network"]
        D --> E["flow.decoder.estimator.fp16.trt"]
    end
    subgraph "Runtime Space"
        E --> F["TrtContextWrapper (Inference)"]
    end
```
Sources: [cosyvoice/bin/export_onnx.py:63-87](), [cosyvoice/utils/file_utils.py:53-89]()

---

## 3. vLLM Integration

For CosyVoice2 and CosyVoice3, the LLM is based on the Qwen2 architecture. The `vLLM` backend is used to accelerate the auto-regressive generation of speech tokens using PagedAttention.

### Model Registration & Architecture
To enable vLLM, the `CosyVoice2ForCausalLM` class is registered within the vLLM `ModelRegistry` [vllm_example.py:3-5](). This class inherits from `Qwen2ForCausalLM` but modifies the embedding and head logic to handle speech tokens.

### The `export_cosyvoice2_vllm` Workflow
This utility prepares the model weights for vLLM compatibility:
1.  **Embedding Swap**: The standard text `embed_tokens` are replaced with the model's `speech_embedding` [cosyvoice/utils/file_utils.py:102]().
2.  **Head Replacement**: The `lm_head` is replaced with the `llm_decoder` [cosyvoice/utils/file_utils.py:99]().
3.  **Config Patching**: The `vocab_size` is updated to match the speech token vocabulary, and `tie_word_embeddings` is set to `False` [cosyvoice/utils/file_utils.py:110-111]().
4.  **Metadata Injection**: If a bias is present, the model type in `config.json` is renamed to `CosyVoice2ForCausalLM` via `sed` to trigger the correct vLLM loader [cosyvoice/utils/file_utils.py:115]().

### System Mapping: vLLM Backend
```mermaid
graph LR
    subgraph "Code Entities"
        CV2["CosyVoice2LM / CosyVoice3LM"]
        CV2Causal["CosyVoice2ForCausalLM"]
        VReg["ModelRegistry.register_model"]
    end

    subgraph "vLLM Internal"
        PA["PagedAttention"]
        Logits["LogitsProcessor"]
        Embed["ParallelLMHead"]
    end

    CV2 -- "export_cosyvoice2_vllm" --> CV2Causal
    CV2Causal -- "registered via" --> VReg
    VReg -- "enables" --> PA
    CV2Causal -- "uses" --> Logits
    CV2Causal -- "manages" --> Embed
```
Sources: [cosyvoice/vllm/cosyvoice2.py:38-77](), [cosyvoice/utils/file_utils.py:92-118](), [vllm_example.py:1-5]()

---

## 4. Backend Configuration & Usage

The backends are toggled via boolean flags in the `AutoModel` constructor. In production environments (e.g., Triton Inference Server), these are often combined for maximum throughput.

### Flag Reference
| Flag | Target Backend | Component Affected |
| :--- | :--- | :--- |
| `load_jit` | TorchScript | LLM Text Encoder, Flow Encoder |
| `load_trt` | TensorRT | Flow Estimator |
| `load_vllm` | vLLM | LLM Speech Token Generator |
| `fp16` | Mixed Precision | All optimized backends |

### Triton Deployment Pipeline
In high-performance scenarios, the `run_cosyvoice3.sh` script coordinates a multi-stage deployment:
1.  **Stage 1**: Converts PyTorch checkpoints to TensorRT weights and builds engines using `trtllm-build` [runtime/triton_trtllm/run_cosyvoice3.sh:44-56]().
2.  **Stage 3**: Starts the `trtllm-serve` instance alongside the `tritonserver` [runtime/triton_trtllm/run_cosyvoice3.sh:91-96]().
3.  **Stage 5**: Executes inference using the `trtllm` backend [runtime/triton_trtllm/run_cosyvoice3.sh:115-140]().

Sources: [vllm_example.py:15](), [runtime/triton_trtllm/run_cosyvoice3.sh:44-140]()

---

# Page: Serving Runtimes

# Serving Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [runtime/python/fastapi/client.py](runtime/python/fastapi/client.py)
- [runtime/python/fastapi/server.py](runtime/python/fastapi/server.py)
- [runtime/python/grpc/client.py](runtime/python/grpc/client.py)
- [runtime/python/grpc/cosyvoice.proto](runtime/python/grpc/cosyvoice.proto)
- [runtime/python/grpc/server.py](runtime/python/grpc/server.py)
- [webui.py](webui.py)

</details>



CosyVoice provides multiple deployment interfaces to suit different use cases, ranging from interactive exploration to high-throughput production environments. These interfaces wrap the core `AutoModel` [cosyvoice/cli/cosyvoice.py:25-25]() to expose text-to-speech capabilities via Web, REST, and gRPC protocols.

### Runtime Architecture Overview

The codebase supports three primary entry points for inference:
1.  **Gradio WebUI**: A feature-rich interface for human evaluation and testing of all inference modes.
2.  **FastAPI REST Server**: A Python-based HTTP server supporting streaming responses for easy integration with web applications.
3.  **gRPC Server**: A high-performance RPC interface defined by Protobuf, suitable for microservices and low-latency internal communication.

For production workloads requiring maximum efficiency, CosyVoice also supports the **Triton Inference Server** with **TensorRT-LLM** acceleration.

#### Runtime Entity Mapping
The following diagram illustrates how external requests map to internal `AutoModel` methods and serving components.

```mermaid
graph TD
    subgraph "External Interface"
        A["Web Browser / Gradio"]
        B["HTTP Client (REST)"]
        C["gRPC Client"]
    end

    subgraph "Serving Components"
        D["webui.py"]
        E["fastapi/server.py"]
        F["grpc/server.py"]
    end

    subgraph "Natural Language Space to Code Entity Space"
        G["AutoModel.inference_sft"]
        H["AutoModel.inference_zero_shot"]
        I["AutoModel.inference_cross_lingual"]
        J["AutoModel.inference_instruct"]
    end

    A --> D
    B --> E
    C --> F

    D --> G
    D --> H
    D --> I
    D --> J

    E --> G
    E --> H
    E --> I
    E --> J

    F --> G
    F --> H
    F --> I
    F --> J
```
**Sources:** [webui.py:96-115](), [runtime/python/fastapi/server.py:46-81](), [runtime/python/grpc/server.py:39-60]()

---

### Gradio WebUI
The `webui.py` script provides a graphical interface for interacting with CosyVoice. It supports all four primary inference modes: `预训练音色` (SFT), `3s极速复刻` (Zero-shot), `跨语种复刻` (Cross-lingual), and `自然语言控制` (Instruct) [webui.py:29-29]().

Key features include:
*   **Mode Selection**: Dynamic instruction updates based on the selected mode [webui.py:46-47]().
*   **Audio Controls**: Support for both file uploads and direct microphone recording for prompt audio [webui.py:138-139]().
*   **Streaming**: Real-time audio playback using Gradio's streaming components [webui.py:145-145]().
*   **Seed Management**: Reproducibility control via manual seed input or random generation [webui.py:38-43]().

**Sources:** [webui.py:29-145]()

---

### Python Runtimes: FastAPI & gRPC
CosyVoice includes lightweight Python-based servers for programmatic access. These runtimes are ideal for rapid deployment and testing in Python-centric environments.

| Runtime | Protocol | Key Files | Capabilities |
| :--- | :--- | :--- | :--- |
| **FastAPI** | HTTP/REST | `runtime/python/fastapi/server.py` | Supports `StreamingResponse` with PCM `int16` audio chunks [runtime/python/fastapi/server.py:40-43](). |
| **gRPC** | Protobuf | `runtime/python/grpc/server.py`, `cosyvoice.proto` | Uses `stream Response` for efficient binary audio delivery [runtime/python/grpc/cosyvoice.proto:7-7](). |

For implementation details, endpoint definitions, and client examples, see **[Python Runtimes: FastAPI & gRPC](#4.1)**.

**Sources:** [runtime/python/fastapi/server.py:19-22](), [runtime/python/grpc/server.py:34-39](), [runtime/python/grpc/cosyvoice.proto:1-43]()

---

### Triton & TensorRT-LLM Runtime
For large-scale production deployments, CosyVoice provides a high-performance stack based on NVIDIA Triton Inference Server. This runtime optimizes the model pipeline using TensorRT-LLM for the LLM stage and TensorRT for the Flow Matching and Vocoder stages.

#### Production Pipeline Mapping
This diagram shows the disaggregated architecture used in the Triton runtime to achieve low latency.

```mermaid
graph LR
    subgraph "Triton Model Repository"
        LLM["LLM (TensorRT-LLM)"]
        FM["Flow Matching (TensorRT)"]
        VOC["Vocoder (TensorRT)"]
        ST["Speech Tokenizer (ONNX)"]
        SE["Speaker Embedding (ONNX)"]
    end

    Input["Text / Prompt Audio"] --> SE
    Input --> ST
    SE --> LLM
    ST --> LLM
    LLM --> FM
    FM --> VOC
    VOC --> Output["PCM Audio"]
```
**Sources:** [README.md:32-32](), [requirements.txt:33-35]()

For details on Docker deployment, engine building, and performance benchmarks, see **[Triton Inference Server & TensorRT-LLM Runtime](#4.2)**.

**Sources:** [README.md:32-32](), [requirements.txt:33-35]()

---

# Page: Python Runtimes: FastAPI & gRPC

# Python Runtimes: FastAPI & gRPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [runtime/python/Dockerfile](runtime/python/Dockerfile)
- [runtime/python/fastapi/client.py](runtime/python/fastapi/client.py)
- [runtime/python/fastapi/server.py](runtime/python/fastapi/server.py)
- [runtime/python/grpc/client.py](runtime/python/grpc/client.py)
- [runtime/python/grpc/cosyvoice.proto](runtime/python/grpc/cosyvoice.proto)
- [runtime/python/grpc/server.py](runtime/python/grpc/server.py)
- [webui.py](webui.py)

</details>



This page covers the Python-based serving infrastructure for CosyVoice. It details the RESTful implementation using **FastAPI** and the high-performance streaming implementation using **gRPC**. These runtimes provide a production-ready wrapper around the `AutoModel` inference engine, supporting all primary inference modes: SFT, Zero-Shot, Cross-Lingual, and Instruct.

## FastAPI Server Implementation

The FastAPI server provides a RESTful interface for web-based applications. It supports both `GET` and `POST` methods for its endpoints and utilizes `StreamingResponse` to deliver audio data as it is generated.

### Server Architecture and Endpoints
The server is initialized by loading an `AutoModel` instance from a specified directory [runtime/python/fastapi/server.py:94](). It exposes the following key endpoints:

| Endpoint | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `/inference_sft` | Synthesis using pre-trained speakers | `tts_text`, `spk_id` |
| `/inference_zero_shot` | 3s instant voice cloning | `tts_text`, `prompt_text`, `prompt_wav` |
| `/inference_cross_lingual` | Multilingual voice cloning | `tts_text`, `prompt_wav` |
| `/inference_instruct` | Natural language style control | `tts_text`, `spk_id`, `instruct_text` |
| `/inference_instruct2` | Advanced instruction control | `tts_text`, `instruct_text`, `prompt_wav` |

### Data Flow: REST to Inference
When a request is received, the server extracts parameters and files (like `prompt_wav`). Audio files are normalized to 16kHz using `load_wav` [runtime/python/fastapi/server.py:56,64,79](). The model output, which is a generator, is wrapped by `generate_data` to convert float tensors into **PCM int16** bytes before streaming [runtime/python/fastapi/server.py:40-43]().

### Client Reference
The reference client uses the `requests` library with `stream=True` [runtime/python/fastapi/client.py:29](). It iterates over the response content in chunks (default 16000 bytes) and reconstructs the audio for playback or storage [runtime/python/fastapi/client.py:51-55]().

**Sources:**
- [runtime/python/fastapi/server.py:19-95]()
- [runtime/python/fastapi/client.py:22-57]()

---

## gRPC Server Implementation

The gRPC runtime is designed for low-latency, bi-directional communication. It uses a Protocol Buffers (Protobuf) definition to strictly type the interface and supports server-side streaming for audio chunks.

### Service Definition
The service is defined in `cosyvoice.proto` [runtime/python/grpc/cosyvoice.proto:1-43](). It uses a `oneof` pattern in the `Request` message to handle different inference modes within a single RPC call `Inference` [runtime/python/grpc/cosyvoice.proto:6-17]().

### CosyVoiceServiceImpl
The `CosyVoiceServiceImpl` class implements the logic for routing gRPC requests to the underlying `AutoModel` methods.

- **Request Parsing:** It detects the request type (e.g., `sft_request`, `zero_shot_request`) and converts the byte-buffer audio back into float tensors scaled by $2^{15}$ [runtime/python/grpc/server.py:40-60]().
- **Streaming Response:** It iterates through the `model_output` generator, yielding `cosyvoice_pb2.Response` objects containing PCM int16 audio bytes [runtime/python/grpc/server.py:62-65]().

### Client Reference
The gRPC client initializes a `CosyVoiceStub` over an insecure channel [runtime/python/grpc/client.py:31-32](). It constructs the specific request object (e.g., `zeroshotRequest`), populates it with text and audio bytes, and calls `stub.Inference(request)` [runtime/python/grpc/client.py:33-63]().

**Sources:**
- [runtime/python/grpc/cosyvoice.proto:1-43]()
- [runtime/python/grpc/server.py:34-67]()
- [runtime/python/grpc/client.py:30-71]()

---

## Runtime Comparison and Data Flow

The following diagrams illustrate how the high-level request concepts map to specific code entities within the Python runtimes.

### FastAPI Request Mapping
This diagram shows the transition from a HTTP Request to the internal `AutoModel` execution.

```mermaid
graph TD
    subgraph "Natural Language Space (Client)"
        A["User Text/Audio"] 
    end

    subgraph "Code Entity Space (fastapi/server.py)"
        B["/inference_zero_shot"] --> C["load_wav()"]
        C --> D["cosyvoice.inference_zero_shot()"]
        D --> E["generate_data()"]
        E --> F["StreamingResponse (PCM int16)"]
    end

    A -- "POST multipart/form-data" --> B
```
**Sources:**
- [runtime/python/fastapi/server.py:55-58]()
- [runtime/python/fastapi/server.py:40-43]()

### gRPC Service Data Flow
This diagram maps the Protobuf definitions to the service implementation logic.

```mermaid
graph TD
    subgraph "Protobuf Definitions (cosyvoice.proto)"
        G["message Request"]
        H["sft_request"]
        I["zero_shot_request"]
    end

    subgraph "Service Logic (grpc/server.py)"
        J["CosyVoiceServiceImpl.Inference()"]
        K["AutoModel.inference_sft()"]
        L["AutoModel.inference_zero_shot()"]
        M["yield cosyvoice_pb2.Response"]
    end

    G --> J
    J -- "HasField('sft_request')" --> K
    J -- "HasField('zero_shot_request')" --> L
    K --> M
    L --> M
```
**Sources:**
- [runtime/python/grpc/cosyvoice.proto:10-17]()
- [runtime/python/grpc/server.py:39-65]()

---

## Deployment & Containerization

Both runtimes are supported by a dedicated Docker environment. The `runtime/python/Dockerfile` automates the generation of gRPC Python bindings using `grpc_tools.protoc` [runtime/python/Dockerfile:13]() and installs all necessary dependencies from `requirements.txt` [runtime/python/Dockerfile:12]().

### Server Startup Parameters
Both servers support similar command-line arguments for configuration:
- `--port`: The network port to listen on (default: 50000) [runtime/python/fastapi/server.py:88]().
- `--model_dir`: Path to the local model or ModelScope repo ID (default: `iic/CosyVoice2-0.5B`) [runtime/python/fastapi/server.py:91]().
- `--max_conc` (gRPC only): Maximum concurrent RPCs allowed [runtime/python/grpc/server.py:82]().

**Sources:**
- [runtime/python/fastapi/server.py:85-95]()
- [runtime/python/grpc/server.py:78-89]()
- [runtime/python/Dockerfile:1-13]()

---

# Page: Triton Inference Server & TensorRT-LLM Runtime

# Triton Inference Server & TensorRT-LLM Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/triton_trtllm/Dockerfile.server](runtime/triton_trtllm/Dockerfile.server)
- [runtime/triton_trtllm/README.Cosyvoice2.DiT.md](runtime/triton_trtllm/README.Cosyvoice2.DiT.md)
- [runtime/triton_trtllm/README.Cosyvoice2.Unet.md](runtime/triton_trtllm/README.Cosyvoice2.Unet.md)
- [runtime/triton_trtllm/README.Cosyvoice3.md](runtime/triton_trtllm/README.Cosyvoice3.md)
- [runtime/triton_trtllm/README.md](runtime/triton_trtllm/README.md)
- [runtime/triton_trtllm/client_grpc.py](runtime/triton_trtllm/client_grpc.py)
- [runtime/triton_trtllm/client_http.py](runtime/triton_trtllm/client_http.py)
- [runtime/triton_trtllm/docker-compose.cosyvoice2.dit.yml](runtime/triton_trtllm/docker-compose.cosyvoice2.dit.yml)
- [runtime/triton_trtllm/docker-compose.cosyvoice2.unet.yml](runtime/triton_trtllm/docker-compose.cosyvoice2.unet.yml)
- [runtime/triton_trtllm/docker-compose.cosyvoice3.yml](runtime/triton_trtllm/docker-compose.cosyvoice3.yml)
- [runtime/triton_trtllm/model_repo/cosyvoice2/1/model.py](runtime/triton_trtllm/model_repo/cosyvoice2/1/model.py)
- [runtime/triton_trtllm/model_repo/cosyvoice2_dit/config.pbtxt](runtime/triton_trtllm/model_repo/cosyvoice2_dit/config.pbtxt)
- [runtime/triton_trtllm/model_repo/speaker_embedding/1/model.py](runtime/triton_trtllm/model_repo/speaker_embedding/1/model.py)
- [runtime/triton_trtllm/model_repo/token2wav/1/model.py](runtime/triton_trtllm/model_repo/token2wav/1/model.py)
- [runtime/triton_trtllm/model_repo/token2wav_dit/1/token2wav_dit.py](runtime/triton_trtllm/model_repo/token2wav_dit/1/token2wav_dit.py)
- [runtime/triton_trtllm/model_repo/token2wav_dit/config.pbtxt](runtime/triton_trtllm/model_repo/token2wav_dit/config.pbtxt)
- [runtime/triton_trtllm/model_repo_cosyvoice3/speaker_embedding/1/model.py](runtime/triton_trtllm/model_repo_cosyvoice3/speaker_embedding/1/model.py)
- [runtime/triton_trtllm/model_repo_cosyvoice3/speaker_embedding/config.pbtxt](runtime/triton_trtllm/model_repo_cosyvoice3/speaker_embedding/config.pbtxt)
- [runtime/triton_trtllm/model_repo_cosyvoice3/token2wav/1/model.py](runtime/triton_trtllm/model_repo_cosyvoice3/token2wav/1/model.py)
- [runtime/triton_trtllm/model_repo_cosyvoice3/token2wav/config.pbtxt](runtime/triton_trtllm/model_repo_cosyvoice3/token2wav/config.pbtxt)
- [runtime/triton_trtllm/offline_inference.py](runtime/triton_trtllm/offline_inference.py)
- [runtime/triton_trtllm/run.sh](runtime/triton_trtllm/run.sh)
- [runtime/triton_trtllm/run_stepaudio2_dit_token2wav.sh](runtime/triton_trtllm/run_stepaudio2_dit_token2wav.sh)
- [runtime/triton_trtllm/streaming_inference.py](runtime/triton_trtllm/streaming_inference.py)
- [runtime/triton_trtllm/token2wav.py](runtime/triton_trtllm/token2wav.py)
- [runtime/triton_trtllm/token2wav_dit.py](runtime/triton_trtllm/token2wav_dit.py)

</details>



The CosyVoice high-performance production runtime leverages **NVIDIA Triton Inference Server** and **TensorRT-LLM** to provide low-latency, high-throughput speech synthesis. This stack optimizes the multi-stage pipeline (LLM → Flow Matching → Vocoder) by using specialized hardware acceleration for each component, supporting both streaming and offline batch inference.

## System Architecture

The runtime architecture is designed around a decoupled execution model. The LLM component is typically served via `trtllm-serve` or the Triton `tensorrt_llm` backend, while the acoustic and waveform generation modules are managed as separate models within the Triton repository.

### Data Flow & Component Interaction

The following diagram illustrates how a request flows through the Triton-based system, bridging high-level concepts to the specific code entities involved.

**Diagram: Request Flow in Triton Runtime**
```mermaid
graph TD
    Client["client_grpc.py"] -- "InferenceRequest (gRPC)" --> Triton["Triton Inference Server"]
    
    subgraph Triton_Repo [Model Repository]
        CV_Logic["TritonPythonModel (cosyvoice2/3)"]
        LLM_BE["tensorrt_llm backend"]
        T2W["token2wav / token2wav_dit"]
        SPK["speaker_embedding"]
        TOKN["audio_tokenizer"]
    end

    CV_Logic -- "pb_utils.InferenceRequest" --> SPK
    CV_Logic -- "pb_utils.InferenceRequest" --> TOKN
    CV_Logic -- "yield actual_output_ids" --> LLM_BE
    CV_Logic -- "pb_utils.InferenceRequest" --> T2W
    
    T2W -- "TrtContextWrapper" --> TRT_Engine["TensorRT Engine (.plan)"]
    T2W -- "HiFTGenerator" --> Vocoder["HIFT / Vocoder"]
```
Sources: `[runtime/triton_trtllm/model_repo/cosyvoice2/1/model.py:48-53]()`, `[runtime/triton_trtllm/model_repo/token2wav/1/model.py:108-117]()`, `[runtime/triton_trtllm/client_grpc.py:58-60]()`

## Model Repository Structure

The runtime supports multiple model variants, organized into distinct repository structures.

### Supported Variants
1.  **CosyVoice3**: The latest version using `audio_tokenizer`, `speaker_embedding`, `token2wav`, and `vocoder` modules `[runtime/triton_trtllm/README.md:9-11]()`.
2.  **CosyVoice2 + UNet**: Baseline acceleration using the original UNet-based flow-matching `[runtime/triton_trtllm/README.md:13-15]()`.
3.  **CosyVoice2 + DiT**: Replaces UNet with a DiT-based `token2wav_dit` module, supporting disaggregated deployment `[runtime/triton_trtllm/README.md:17-19]()`.

### Key Model Components
| Model Name | Type | Responsibility |
| :--- | :--- | :--- |
| `cosyvoice2` / `cosyvoice3` | Python Backend | Orchestrates the pipeline, manages state, and yields chunks `[runtime/triton_trtllm/model_repo/cosyvoice2/1/model.py:48-53]()`. |
| `tensorrt_llm` | TRT-LLM Backend | High-speed autoregressive generation of speech tokens `[runtime/triton_trtllm/model_repo/cosyvoice2/1/model.py:137-143]()`. |
| `token2wav` | Python/TRT | Converts speech tokens to mel-spectrograms and then to waveforms `[runtime/triton_trtllm/model_repo/token2wav/1/model.py:126-136]()`. |
| `speaker_embedding` | ONNX/TRT | Extracts speaker vectors from reference audio using CAM++ `[runtime/triton_trtllm/README.Cosyvoice3.md:41]()`. |

Sources: `[runtime/triton_trtllm/README.md:9-19]()`, `[runtime/triton_trtllm/model_repo/cosyvoice2/1/model.py:48-158]()`

## Deployment & Orchestration

### run_cosyvoice3.sh Stages
The deployment is automated through a staged script that handles everything from environment setup to benchmarking.

*   **Stage 1 (Conversion & Build)**: Converts HuggingFace checkpoints to TensorRT weights using `scripts/convert_checkpoint.py` and builds engines via `trtllm-build` `[runtime/triton_trtllm/run_cosyvoice3.sh:52-64]()`.
*   **Stage 2 (Repo Assembly)**: Populates the model repository and fills configuration templates (`config.pbtxt`) with environment-specific paths and batch sizes `[runtime/triton_trtllm/run_cosyvoice3.sh:72-99]()`.
*   **Stage 3 (Serve)**: Launches the `tritonserver` and `trtllm-serve` processes. In disaggregated mode, these can run on separate GPUs `[runtime/triton_trtllm/run_cosyvoice3.sh:101-105]()`.
*   **Stage 4 (Benchmark)**: Executes `client_grpc.py` to measure latency and RTF `[runtime/triton_trtllm/run_cosyvoice3.sh:123-138]()`.

### Disaggregated Deployment
For high-concurrency scenarios, the system supports running the LLM and the `token2wav` module on separate GPUs. This is enabled by the `cosyvoice2_dit` configuration, where the LLM is served via `trtllm-serve` on one device while Triton handles the acoustic modules on another `[runtime/triton_trtllm/README.md:17-19]()`.

Sources: `[runtime/triton_trtllm/run_cosyvoice3.sh:1-165]()`, `[runtime/triton_trtllm/README.Cosyvoice3.md:36-45]()`

## Implementation Details

### Triton Python Model Orchestration
The `TritonPythonModel` class in `model_repo/cosyvoice2/1/model.py` serves as the central controller.

1.  **Initialization**: Loads the tokenizer and default speaker information `[runtime/triton_trtllm/model_repo/cosyvoice2/1/model.py:55-87]()`.
2.  **LLM Interaction**: Uses `pb_utils.InferenceRequest` to call the `tensorrt_llm` model. It handles streaming responses by yielding token IDs as they are generated `[runtime/triton_trtllm/model_repo/cosyvoice2/1/model.py:89-158]()`.
3.  **Dynamic Chunking**: Implements strategies like `exponential` or `time_based` to determine the size of audio chunks sent to the client, balancing latency and consistency `[runtime/triton_trtllm/model_repo/cosyvoice2/1/model.py:67-68]()`.

### Token2Wav Acceleration
The `token2wav` component uses `TrtContextWrapper` to manage TensorRT execution contexts for the Flow Matching estimator.

**Diagram: Token2Wav Internal Pipeline**
```mermaid
graph LR
    Tokens["Input Tokens"] --> Flow_Inference["flow.inference()"]
    Flow_Inference --> Estimator["TRT Estimator (ODE Solver)"]
    Estimator --> Mel["Mel Spectrogram"]
    Mel --> Cache["mel_overlap_dict / hift_cache_dict"]
    Cache --> Vocoder["HiFTGenerator (HIFT)"]
    Vocoder --> Audio["Waveform (PCM16)"]
```
Sources: `[runtime/triton_trtllm/model_repo/token2wav/1/model.py:94-117]()`, `[runtime/triton_trtllm/model_repo/token2wav/1/model.py:126-155]()`

### Benchmarking and Latency
The `client_grpc.py` script measures performance using the `UserData` class to track timestamps for the first and second chunks.

*   **First-Chunk Latency**: Calculated as `_first_chunk_time - _start_time` `[runtime/triton_trtllm/client_grpc.py:73-76]()`.
*   **Real-Time Factor (RTF)**: Benchmarked in offline mode. For CosyVoice3 0.5B, RTF reaches ~0.05 on an L20 GPU with a batch size of 16 `[runtime/triton_trtllm/README.Cosyvoice3.md:79-88]()`.

Sources: `[runtime/triton_trtllm/client_grpc.py:63-82]()`, `[runtime/triton_trtllm/README.Cosyvoice3.md:64-88]()`

---

# Page: Training & Fine-Tuning

# Training & Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosyvoice/bin/train.py](cosyvoice/bin/train.py)
- [cosyvoice/dataset/dataset.py](cosyvoice/dataset/dataset.py)
- [cosyvoice/utils/train_utils.py](cosyvoice/utils/train_utils.py)
- [examples/libritts/cosyvoice/local/prepare_data.py](examples/libritts/cosyvoice/local/prepare_data.py)
- [examples/libritts/cosyvoice2/run.sh](examples/libritts/cosyvoice2/run.sh)
- [examples/libritts/cosyvoice2/run_dpo.sh](examples/libritts/cosyvoice2/run_dpo.sh)
- [examples/libritts/cosyvoice3/run.sh](examples/libritts/cosyvoice3/run.sh)
- [tools/make_parquet_list.py](tools/make_parquet_list.py)

</details>



This page provides a high-level overview of the CosyVoice training system. The pipeline is designed to support large-scale multi-stage training across different model architectures (LLM, Flow, and HiFiGAN) and includes advanced reinforcement learning techniques like DPO and GRPO for preference alignment.

## Training Pipeline Overview

The CosyVoice training workflow typically follows a multi-stage process where each component of the neural pipeline is trained or fine-tuned. The system supports three primary model targets:
*   **LLM**: Generates speech tokens from text and speaker embeddings.
*   **Flow**: Generates acoustic features (Mel-spectrograms) from speech tokens.
*   **HiFiGAN**: Synthesizes the final waveform from acoustic features.

Training is orchestrated via `cosyvoice/bin/train.py` [cosyvoice/bin/train.py:98-175](), which dynamically loads model configurations from YAML files (e.g., `cosyvoice2.yaml`) using `hyperpyyaml` [cosyvoice/bin/train.py:111-112]().

### Training Engine Architecture
The system supports two primary distributed training engines:
1.  **Native PyTorch DDP**: Standard `DistributedDataParallel` implementation [cosyvoice/utils/train_utils.py:97-100]().
2.  **DeepSpeed**: Supports ZeRO-2 optimization for memory-efficient training of larger models [cosyvoice/utils/train_utils.py:101-108]().

### Training Logic Flow
The following diagram illustrates the relationship between the training CLI and the underlying utility classes.

Title: Training System Entity Relationship
```mermaid
graph TD
    subgraph "CLI Layer"
        TRAIN_PY["cosyvoice/bin/train.py"]
    end

    subgraph "Execution & Utilities"
        EXECUTOR["Executor Class"]
        TRAIN_UTILS["train_utils.py"]
        DATASET["Dataset Class"]
    end

    subgraph "Models"
        LLM["TransformerLM / Qwen2LM"]
        FLOW["MaskedDiffWithXvec"]
        HIFT["HiFTGenerator"]
    end

    TRAIN_PY -->|"init_distributed()"| TRAIN_UTILS
    TRAIN_PY -->|"init_dataset_and_dataloader()"| DATASET
    TRAIN_PY -->|"wrap_cuda_model()"| TRAIN_UTILS
    TRAIN_PY -->|"execute training loop"| EXECUTOR
    EXECUTOR -->|"batch_forward()"| LLM
    EXECUTOR -->|"batch_forward()"| FLOW
    EXECUTOR -->|"batch_forward()"| HIFT
```
Sources: [cosyvoice/bin/train.py:31-37](), [cosyvoice/bin/train.py:118-122](), [cosyvoice/bin/train.py:173](), [cosyvoice/utils/train_utils.py:39-50]()

## Data Pipeline & Preparation

CosyVoice uses a sophisticated data pipeline centered around Parquet shards for efficient large-scale training. Data is first processed into Kaldi-style manifests (`wav.scp`, `text`, `utt2spk`) before being converted into Parquet files that store raw audio, text, speaker embeddings, and speech tokens.

Key components include:
*   **Feature Extraction**: Offline extraction of speaker embeddings (CAM++) and speech tokens (Whisper-based) via ONNX tools [examples/libritts/cosyvoice3/run.sh:29-43]().
*   **Parquet Sharding**: `make_parquet_list.py` packages processed features into `.tar` Parquet files for high-throughput I/O [tools/make_parquet_list.py:26-55]().
*   **Streaming Dataset**: The `Dataset` class implements an `IterableDataset` pattern with `Processor` chains to handle online augmentation and tokenization [cosyvoice/dataset/dataset.py:125-155]().

For details, see [Data Pipeline & Preparation](#5.1).

Sources: [examples/libritts/cosyvoice3/run.sh:19-54](), [tools/make_parquet_list.py:109-129](), [cosyvoice/dataset/dataset.py:26-50]()

## Training Execution & Configuration

Training is executed through `torchrun` and configured via hierarchical YAML files. The system manages complex scheduling, including WarmupLR and NoamHoldAnnealing, and supports Automatic Mixed Precision (AMP).

### Training Process Flow
Title: Training Execution Sequence
```mermaid
sequenceDiagram
    participant CLI as cosyvoice/bin/train.py
    participant UTILS as train_utils.py
    participant DS as Dataset/DataLoader
    participant MDL as Model (LLM/Flow/HiFT)
    participant OPT as Optimizer/Scheduler

    CLI->>UTILS: init_distributed()
    CLI->>DS: init_dataset_and_dataloader()
    CLI->>MDL: Load Checkpoint (strict=False)
    CLI->>UTILS: wrap_cuda_model (DDP/DeepSpeed)
    CLI->>OPT: init_optimizer_and_scheduler()
    loop Every Epoch
        CLI->>DS: set_epoch()
        loop Every Batch
            CLI->>MDL: forward()
            CLI->>OPT: step()
        end
        CLI->>UTILS: save_model()
    end
```
Sources: [cosyvoice/bin/train.py:118-159](), [cosyvoice/utils/train_utils.py:94-108](), [cosyvoice/utils/train_utils.py:111-150]()

For details, see [Training Execution & Configuration](#5.2).

## RL Fine-Tuning (DPO & GRPO)

CosyVoice supports advanced preference-based optimization to improve speech quality and instruction following.

*   **DPO (Direct Preference Optimization)**: Used primarily for the LLM stage. It requires a reference model and a dataset of "chosen" vs "rejected" speech tokens [cosyvoice/bin/train.py:162-170](). The `DPOLoss` is used to align the model with preferred speech patterns [cosyvoice/utils/losses.py:30]().
*   **GRPO (Group Relative Policy Optimization)**: A reinforcement learning loop used in CosyVoice3 to optimize for lower Phoneme Error Rates (PER) and better prosody using an ASR-based reward system.

For details, see [DPO & GRPO Reinforcement Learning Fine-Tuning](#5.3).

Sources: [cosyvoice/bin/train.py:79-82](), [examples/libritts/cosyvoice2/run_dpo.sh:27-34](), [examples/libritts/cosyvoice2/run_dpo.sh:79-103]()

---

# Page: Data Pipeline & Preparation

# Data Pipeline & Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosyvoice/dataset/dataset.py](cosyvoice/dataset/dataset.py)
- [cosyvoice/dataset/processor.py](cosyvoice/dataset/processor.py)
- [cosyvoice/utils/onnx.py](cosyvoice/utils/onnx.py)
- [cosyvoice/utils/scheduler.py](cosyvoice/utils/scheduler.py)
- [examples/libritts/cosyvoice/local/prepare_data.py](examples/libritts/cosyvoice/local/prepare_data.py)
- [examples/libritts/cosyvoice/local/prepare_reject_sample.py](examples/libritts/cosyvoice/local/prepare_reject_sample.py)
- [examples/libritts/cosyvoice/run.sh](examples/libritts/cosyvoice/run.sh)
- [examples/libritts/cosyvoice2/conf/cosyvoice2.yaml](examples/libritts/cosyvoice2/conf/cosyvoice2.yaml)
- [examples/libritts/cosyvoice2/run.sh](examples/libritts/cosyvoice2/run.sh)
- [examples/libritts/cosyvoice2/run_dpo.sh](examples/libritts/cosyvoice2/run_dpo.sh)
- [examples/libritts/cosyvoice3/conf/cosyvoice3.yaml](examples/libritts/cosyvoice3/conf/cosyvoice3.yaml)
- [examples/libritts/cosyvoice3/run.sh](examples/libritts/cosyvoice3/run.sh)
- [examples/magicdata-read/cosyvoice/local/download_and_untar.sh](examples/magicdata-read/cosyvoice/local/download_and_untar.sh)
- [examples/magicdata-read/cosyvoice/local/prepare_data.py](examples/magicdata-read/cosyvoice/local/prepare_data.py)
- [examples/magicdata-read/cosyvoice/run.sh](examples/magicdata-read/cosyvoice/run.sh)
- [examples/magicdata-read/cosyvoice/tts_text.json](examples/magicdata-read/cosyvoice/tts_text.json)
- [tools/extract_embedding.py](tools/extract_embedding.py)
- [tools/extract_speech_token.py](tools/extract_speech_token.py)
- [tools/make_parquet_list.py](tools/make_parquet_list.py)

</details>



The CosyVoice data pipeline is a multi-stage system designed to transform raw audio datasets into high-performance Parquet shards optimized for distributed training. It supports both offline feature extraction (for training speed) and online feature extraction (for flexibility), handling text normalization, speaker embeddings, and discrete speech tokens.

## 1. Data Preparation Lifecycle

The preparation process follows a structured sequence from raw files to Kaldi-style manifests, and finally to Parquet shards.

### 1.1 Manifest Generation
The initial step involves creating standard manifests (`wav.scp`, `text`, `utt2spk`, `spk2utt`) using dataset-specific scripts like `local/prepare_data.py`. For **CosyVoice3**, an additional `instruct` manifest is generated to support instruction-following capabilities `[examples/libritts/cosyvoice3/run.sh:20-26]()`.

### 1.2 Feature Extraction (Offline)
While CosyVoice supports online extraction, offline extraction is recommended to improve training throughput.

*   **Speaker Embeddings**: Extracted using the CAM++ model via ONNX. It produces `utt2embedding.pt` (per utterance) and `spk2embedding.pt` (speaker-averaged) `[tools/extract_embedding.py:37-51]()`.
*   **Speech Tokens**: Discrete tokens are extracted using a Whisper-based encoder via ONNX. This produces `utt2speech_token.pt` `[tools/extract_speech_token.py:43-50]()`.

### 1.3 Parquet Sharding
The `make_parquet_list.py` tool aggregates all manifests and extracted features into Parquet files. Each shard typically contains 1,000 utterances to facilitate efficient I/O and random access `[tools/make_parquet_list.py:109-116]()`.

**Data Flow: Raw to Parquet**
```mermaid
graph TD
    subgraph "Manifest Preparation"
        A["Raw Audio/Text"] --> B["local/prepare_data.py"]
        B --> C["wav.scp / text / utt2spk"]
    end

    subgraph "Feature Extraction (ONNX)"
        C --> D["tools/extract_embedding.py"]
        C --> E["tools/extract_speech_token.py"]
        D --> F["utt2embedding.pt"]
        E --> G["utt2speech_token.pt"]
    end

    subgraph "Serialization"
        C & F & G --> H["tools/make_parquet_list.py"]
        H --> I["data.list (Shard URLs)"]
        H --> J["parquet_0000.tar"]
    end
```
**Sources:** `[examples/libritts/cosyvoice3/run.sh:20-54]()`, `[tools/extract_embedding.py:24-51]()`, `[tools/extract_speech_token.py:26-50]()`, `[tools/make_parquet_list.py:26-56]()`.

---

## 2. Dataset Architecture

The training pipeline utilizes an `IterableDataset` pattern, where data flows through a series of `Processor` nodes defined in a configuration YAML.

### 2.1 Processor Chain
The `data_pipeline` is an ordered list of functions that transform the data stream in-place. A typical pipeline includes:
1.  `parquet_opener`: Opens shards and yields samples.
2.  `tokenize`: Converts text to IDs using the Qwen-based tokenizer.
3.  `filter`: Drops samples that are too short, too long, or have invalid ratios.
4.  `compute_fbank`: Generates Mel-spectrograms for the flow matching or GAN modules.
5.  `padding`: Dynamically pads sequences within a batch.

### 2.2 Key Classes
*   **`Processor`**: A wrapper for `IterableDataset` that applies a function `f` to the data stream `[cosyvoice/dataset/dataset.py:26-49]()`.
*   **`DistributedSampler`**: Handles data partitioning across multiple GPUs (rank/world_size) and workers `[cosyvoice/dataset/dataset.py:51-104]()`.
*   **`DataList`**: The source node that reads the `data.list` file and yields shard paths `[cosyvoice/dataset/dataset.py:107-123]()`.

**Code Entity Space: Dataset Pipeline**
```mermaid
graph LR
    subgraph "cosyvoice/dataset/dataset.py"
        DS["Dataset()"] -- "wraps" --> DL["DataList"]
        DL -- "iterates" --> P1["Processor (parquet_opener)"]
        P1 -- "iterates" --> P2["Processor (tokenize)"]
        P2 -- "..." --> Pn["Processor (padding)"]
    end

    subgraph "cosyvoice/dataset/processor.py"
        P1 -.-> func1["parquet_opener()"]
        P2 -.-> func2["tokenize()"]
        Pn -.-> funcn["padding()"]
    end
```
**Sources:** `[cosyvoice/dataset/dataset.py:125-155]()`, `[examples/libritts/cosyvoice3/conf/cosyvoice3.yaml:170-183]()`.

---

## 3. Processor Functions

The `cosyvoice/dataset/processor.py` file contains the logic for real-time data transformation.

### 3.1 Data Loading & Filtering
*   **`parquet_opener`**: Uses `pyarrow` to read Parquet batches and yield individual samples as dictionaries `[cosyvoice/dataset/processor.py:31-53]()`.
*   **`filter`**: Enforces constraints on `num_frames` (10ms units) and `token_length`. It also calculates the `output_input_ratio` to ensure text and audio lengths are aligned `[cosyvoice/dataset/processor.py:55-107]()`.

### 3.2 Feature Computation
*   **`compute_fbank`**: Extracts Mel-spectrograms using a provided `feat_extractor`. In CosyVoice2/3, it supports zero-padding to align speech to the 25Hz token rate `[cosyvoice/dataset/processor.py:158-180]()`.
*   **`compute_whisper_fbank`**: A specialized extractor for Whisper-style features, used when `online_feature` is enabled `[cosyvoice/dataset/processor.py:183-200]()`.
*   **`compute_f0`**: Uses `pyworld` (Harvest/Dio) to extract fundamental frequency, essential for GAN-based vocoder training `[cosyvoice/dataset/processor.py:203-228]()`.

### 3.3 Batching & Padding
*   **`batch`**: Supports both `static` and `dynamic` batching. Dynamic batching groups samples based on `max_frames_in_batch` to optimize GPU memory utilization `[cosyvoice/dataset/processor.py:302-348]()`.
*   **`padding`**: Final stage that converts lists of tensors into padded batch tensors. It handles `speech`, `speech_feat`, `text_token`, and `speech_token`, creating corresponding `_lengths` tensors `[cosyvoice/dataset/processor.py:351-408]()`.

### Summary Table: Processing Logic

| Function | Input | Output | Purpose |
| :--- | :--- | :--- | :--- |
| `resample` | `speech` | `speech` (target SR) | Normalizes sampling rate (e.g., 24kHz) `[cosyvoice/dataset/processor.py:109-134]()`. |
| `truncate` | `speech` | `speech` (fixed length) | Used for GAN training to ensure consistent chunk sizes `[cosyvoice/dataset/processor.py:137-155]()`. |
| `tokenize` | `text` | `text_token` | Converts strings to BPE IDs via `get_tokenizer` `[cosyvoice/dataset/processor.py:231-248]()`. |
| `shuffle` | `Iterable` | `Iterable` (shuffled) | Buffer-based shuffling of samples `[cosyvoice/dataset/processor.py:251-274]()`. |

**Sources:** `[cosyvoice/dataset/processor.py:31-408]()`.

---

# Page: Training Execution & Configuration

# Training Execution & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosyvoice/bin/average_model.py](cosyvoice/bin/average_model.py)
- [cosyvoice/bin/train.py](cosyvoice/bin/train.py)
- [cosyvoice/dataset/processor.py](cosyvoice/dataset/processor.py)
- [cosyvoice/flow/length_regulator.py](cosyvoice/flow/length_regulator.py)
- [cosyvoice/utils/executor.py](cosyvoice/utils/executor.py)
- [cosyvoice/utils/onnx.py](cosyvoice/utils/onnx.py)
- [cosyvoice/utils/train_utils.py](cosyvoice/utils/train_utils.py)
- [examples/libritts/cosyvoice/conf/cosyvoice.yaml](examples/libritts/cosyvoice/conf/cosyvoice.yaml)
- [examples/libritts/cosyvoice2/conf/cosyvoice2.yaml](examples/libritts/cosyvoice2/conf/cosyvoice2.yaml)
- [examples/libritts/cosyvoice3/conf/cosyvoice3.yaml](examples/libritts/cosyvoice3/conf/cosyvoice3.yaml)
- [examples/libritts/cosyvoice3/conf/ds_stage2.json](examples/libritts/cosyvoice3/conf/ds_stage2.json)
- [examples/libritts/cosyvoice3/path.sh](examples/libritts/cosyvoice3/path.sh)

</details>



This page details the training infrastructure of CosyVoice, covering the execution lifecycle from CLI entry points to low-level optimization utilities. The system supports multi-stage training for LLM, Flow Matching, and HiFiGAN components using either standard PyTorch DDP or DeepSpeed engines.

## Training Lifecycle & CLI

The primary entry point for training is `cosyvoice/bin/train.py` [cosyvoice/bin/train.py:1-180](). It orchestrates environment initialization, model instantiation via YAML configurations, and the execution loop.

### Execution Flow

The training process follows a structured sequence:
1.  **Argument Parsing**: Handles engine selection (`torch_ddp` vs `deepspeed`), model type (`llm`, `flow`, or `hifigan`), and data paths [cosyvoice/bin/train.py:40-94]().
2.  **Configuration Loading**: Uses `hyperpyyaml` to instantiate complex model objects and pipelines defined in `cosyvoice.yaml` or its variants [cosyvoice/bin/train.py:111-115]().
3.  **Distributed Setup**: Initializes the process group via `init_distributed` [cosyvoice/utils/train_utils.py:39-50]().
4.  **Data Preparation**: Sets up `DataLoader` instances with specific pipelines (e.g., `data_pipeline_gan` for vocoder training) [cosyvoice/utils/train_utils.py:53-69]().
5.  **Model Wrapping**: Moves the model to CUDA and wraps it in `DistributedDataParallel` or prepares it for DeepSpeed [cosyvoice/utils/train_utils.py:94-108]().
6.  **Executor Loop**: The `Executor` class manages the epoch loop, handling gradient accumulation, AMP (Automatic Mixed Precision), and logging [cosyvoice/utils/executor.py:26-150]().

### Training Execution Diagram

"Training Pipeline Architecture"
```mermaid
graph TD
    subgraph "CLI Layer"
        START["cosyvoice/bin/train.py"]
    end

    subgraph "Initialization Space"
        CONFIG["hyperpyyaml.load_hyperpyyaml"]
        DIST["init_distributed"]
        DATA["init_dataset_and_dataloader"]
        WRAP["wrap_cuda_model"]
    end

    subgraph "Execution Engine (Executor)"
        EP["train_one_epoc / train_one_epoc_gan"]
        FWD["batch_forward"]
        BWD["batch_backward"]
        OPT["update_parameter_and_lr"]
    end

    START --> CONFIG
    CONFIG --> DIST
    DIST --> DATA
    DATA --> WRAP
    WRAP --> EP
    EP --> FWD
    FWD --> BWD
    BWD --> OPT
    OPT -->|Step ++| EP
```
**Sources:** [cosyvoice/bin/train.py:98-178](), [cosyvoice/utils/executor.py:37-87](), [cosyvoice/utils/train_utils.py:39-108]()

## Configuration Management

CosyVoice uses hierarchical YAML files (e.g., `cosyvoice3.yaml`) to define the entire system architecture, including data processing, model hyperparameters, and optimizer settings.

### Key Configuration Sections
*   **Model Params**: Defines classes like `CosyVoice3LM` [examples/libritts/cosyvoice3/conf/cosyvoice3.yaml:23](), `CausalMaskedDiffWithDiT` [examples/libritts/cosyvoice3/conf/cosyvoice3.yaml:38](), and `CausalHiFTGenerator` [examples/libritts/cosyvoice3/conf/cosyvoice3.yaml:77]().
*   **Data Pipeline**: An ordered list of functions from `cosyvoice/dataset/processor.py` such as `parquet_opener`, `tokenize`, `filter`, and `padding` [examples/libritts/cosyvoice3/conf/cosyvoice3.yaml:171-183]().
*   **Train Conf**: Specifies the optimizer (e.g., `adam`), learning rate, and scheduler configurations [examples/libritts/cosyvoice3/conf/cosyvoice3.yaml:200-212]().

**Sources:** [examples/libritts/cosyvoice3/conf/cosyvoice3.yaml:1-220](), [examples/libritts/cosyvoice2/conf/cosyvoice2.yaml:1-215]()

## Core Training Utilities

The `cosyvoice/utils/train_utils.py` module provides the functional building blocks for the training loop.

| Function | Role | Code Reference |
| :--- | :--- | :--- |
| `init_distributed` | Sets up NCCL/Gloo backends for DDP or DeepSpeed. | [cosyvoice/utils/train_utils.py:39-50]() |
| `wrap_cuda_model` | Handles `DistributedDataParallel` wrapping and memory estimation. | [cosyvoice/utils/train_utils.py:94-108]() |
| `batch_forward` | Manages AMP `autocast` and model-specific forward passes (Standard vs GAN vs DPO). | [cosyvoice/utils/train_utils.py:175-225]() |
| `batch_backward` | Executes loss scaling and `backward()` calls. | [cosyvoice/utils/train_utils.py:228-237]() |
| `update_parameter_and_lr` | Performs gradient clipping, optimizer steps, and scheduler updates. | [cosyvoice/utils/train_utils.py:240-264]() |
| `save_model` | Serializes model state, epoch, and step info to `.pt` files. | [cosyvoice/utils/train_utils.py:297-333]() |

**Sources:** [cosyvoice/utils/train_utils.py:1-333]()

## Learning Rate Schedulers

CosyVoice implements custom schedulers in `cosyvoice/utils/scheduler.py` (referenced in `train_utils.py`) to manage training stability.

*   **WarmupLR**: Linearly increases the learning rate for a specified number of steps before following a decay schedule [cosyvoice/utils/train_utils.py:120-122]().
*   **NoamHoldAnnealing**: A multi-stage scheduler that includes warmup, a holding period at peak LR, and an exponential decay phase [cosyvoice/utils/train_utils.py:123-125]().
*   **ConstantLR**: Maintains a fixed learning rate, often used during SFT (Supervised Fine-Tuning) [cosyvoice/utils/train_utils.py:126-128]().

**Sources:** [cosyvoice/utils/train_utils.py:111-130](), [examples/libritts/cosyvoice3/conf/cosyvoice3.yaml:204-206]()

## Model Averaging

To improve generalization and reduce variance, `cosyvoice/bin/average_model.py` is used to aggregate multiple checkpoints.

The utility can:
1.  **Scan Validation Scores**: Parse YAML logs to find checkpoints with the lowest validation loss [cosyvoice/bin/average_model.py:46-65]().
2.  **Weight Averaging**: Perform a simple arithmetic mean of the state dictionaries across the top `N` models [cosyvoice/bin/average_model.py:74-89]().

**Sources:** [cosyvoice/bin/average_model.py:24-93]()

## Logging & Monitoring

Training progress is tracked via `SummaryWriter` for TensorBoard.
*   **Scalar Logging**: Losses (LLM loss, Flow loss, GAN discriminator/generator losses) and learning rates are logged per step [cosyvoice/utils/executor.py:76-77]().
*   **Validation**: The `Executor.cv()` method runs periodic evaluation on the development set, logging metrics to the same TensorBoard directory [cosyvoice/utils/executor.py:81-86]().

"Natural Language to Code Space Mapping"
```mermaid
graph LR
    subgraph "Training Concepts"
        DistTrain["Distributed Training"]
        GradAccum["Gradient Accumulation"]
        MixedPrec["Mixed Precision (AMP)"]
        Checkpointing["Model Checkpointing"]
    end

    subgraph "Code Entities"
        init_dist["train_utils.init_distributed"]
        accum["executor.accum_grad"]
        scaler["torch.cuda.amp.GradScaler"]
        save["train_utils.save_model"]
    end

    DistTrain --- init_dist
    GradAccum --- accum
    MixedPrec --- scaler
    Checkpointing --- save
```
**Sources:** [cosyvoice/utils/train_utils.py:39](), [cosyvoice/utils/executor.py:64](), [cosyvoice/utils/train_utils.py:175](), [cosyvoice/utils/train_utils.py:297]()

---

# Page: DPO & GRPO Reinforcement Learning Fine-Tuning

# DPO & GRPO Reinforcement Learning Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/grpo/cosyvoice2/Dockerfile](examples/grpo/cosyvoice2/Dockerfile)
- [examples/grpo/cosyvoice2/README.md](examples/grpo/cosyvoice2/README.md)
- [examples/grpo/cosyvoice2/huggingface_to_pretrained.py](examples/grpo/cosyvoice2/huggingface_to_pretrained.py)
- [examples/grpo/cosyvoice2/infer_dataset.py](examples/grpo/cosyvoice2/infer_dataset.py)
- [examples/grpo/cosyvoice2/prepare_data.py](examples/grpo/cosyvoice2/prepare_data.py)
- [examples/grpo/cosyvoice2/pretrained_to_huggingface.py](examples/grpo/cosyvoice2/pretrained_to_huggingface.py)
- [examples/grpo/cosyvoice2/requirements.txt](examples/grpo/cosyvoice2/requirements.txt)
- [examples/grpo/cosyvoice2/reward_tts.py](examples/grpo/cosyvoice2/reward_tts.py)
- [examples/grpo/cosyvoice2/run.sh](examples/grpo/cosyvoice2/run.sh)
- [examples/grpo/cosyvoice2/scripts/compute_wer.sh](examples/grpo/cosyvoice2/scripts/compute_wer.sh)
- [examples/grpo/cosyvoice2/scripts/offline-decode-files.py](examples/grpo/cosyvoice2/scripts/offline-decode-files.py)
- [examples/grpo/cosyvoice2/token2wav_asr_server.py](examples/grpo/cosyvoice2/token2wav_asr_server.py)

</details>



This page covers the advanced reinforcement learning (RL) and preference-based optimization techniques supported in CosyVoice, specifically focusing on **Direct Preference Optimization (DPO)** and **Group Relative Policy Optimization (GRPO)**. These methods are used to align the Large Language Model (LLM) stage of CosyVoice with human preferences and improve synthesis quality, specifically reducing the Character Error Rate (CER).

## Direct Preference Optimization (DPO)

DPO is used to fine-tune the LLM by providing pairs of "chosen" (higher quality) and "rejected" (lower quality) speech token sequences. In CosyVoice, this is typically applied to the `Qwen2LM` architecture.

### Implementation Details
The training process involves calculating the log-probabilities of both chosen and rejected sequences under the current model and a reference model.

*   **Data Preparation**: The script `prepare_reject_sample.py` is used to generate negative samples (rejected) by sampling from a base model, while the ground truth or a high-quality synthetic sample serves as the chosen sample.
*   **Forward Pass**: The `Qwen2LM` class implements a `forward_dpo` method to compute the necessary log-probs for the preference loss calculation.
*   **Loss Function**: The `preference_loss` is computed based on the difference between the log-likelihood ratios of the current model and the reference model.

## GRPO Reinforcement Learning Fine-Tuning

CosyVoice2 introduces a recipe for **Group Relative Policy Optimization (GRPO)** using the **veRL** framework. GRPO eliminates the need for a separate critic model by using group-relative rewards, making it highly efficient for Large Language Model RL.

### System Architecture and Data Flow
The GRPO pipeline involves an actor-rollout-ref loop where the model generates speech tokens, which are then evaluated by a remote reward server.

#### GRPO Fine-Tuning Pipeline
The following diagram illustrates the flow from text input to reward calculation during a GRPO training step.

```mermaid
graph TD
    subgraph "Training Environment (veRL)"
        A["prepare_data.py"] --> B["Parquet Shards"]
        B --> C["verl.trainer.main_ppo"]
        C --> D["Actor (Qwen2LM)"]
        D --> E["Rollout (Generated Tokens)"]
    end

    subgraph "Reward Loop (token2wav_asr_server.py)"
        E --> F["Triton Proxy"]
        F --> G["_Token2Wav_ASR.__call__"]
        G --> H["CosyVoice2.model.flow.inference"]
        H --> I["CosyVoice2.model.hift.inference"]
        I --> J["Waveform (16kHz)"]
        J --> K["SenseVoice ASR (OmniSenseVoiceSmall)"]
        K --> L["Transcript"]
    end

    subgraph "Reward Calculation (reward_tts.py)"
        L --> M["compute_score"]
        M --> N["Pinyin-level Error Rate"]
        N --> O["Final Reward [0, 1]"]
        O --> C
    end
```
**Sources:** [examples/grpo/cosyvoice2/run.sh:66-117](), [examples/grpo/cosyvoice2/token2wav_asr_server.py:142-183](), [examples/grpo/cosyvoice2/reward_tts.py:86-114]()

### Reward Function & ASR Server
The reward function is the core of RL fine-tuning. For TTS, the primary goal is intelligibility and accuracy.

1.  **Token to Waveform**: The server uses the `CosyVoice2` class to decode generated speech tokens into mel-spectrograms via the Flow model and then into waveforms via the HiFTNet vocoder [examples/grpo/cosyvoice2/token2wav_asr_server.py:79-113]().
2.  **ASR Transcription**: The generated 16kHz audio is passed to a `SenseVoiceSmall` model for transcription [examples/grpo/cosyvoice2/token2wav_asr_server.py:146-147]().
3.  **Pinyin-level Reward**: To focus on phonetic accuracy rather than specific character choices (especially for Chinese), the system calculates the error rate at the pinyin level [examples/grpo/cosyvoice2/README.md:52-56]().

### Model Conversion & Compatibility
To enable RL training, the standard CosyVoice model must be converted to a Hugging Face compatible format, and later converted back for inference.

| File | Purpose | Key Logic |
| :--- | :--- | :--- |
| `pretrained_to_huggingface.py` | Converts `llm.pt` to HF format. | Resizes embeddings and maps `speech_embedding` and `llm_decoder` to the transformer's `embed_tokens` and `lm_head` [examples/grpo/cosyvoice2/pretrained_to_huggingface.py:87-106](). |
| `huggingface_to_pretrained.py` | Converts RL-trained HF model back to `llm.pt`. | Extracts specific indices from `lm_head` to rebuild `llm_decoder.weight` and `llm_decoder.bias` [examples/grpo/cosyvoice2/huggingface_to_pretrained.py:60-65](). |
| `verl.model_merger` | Merges FSDP shards. | Used in Stage 3 of the training pipeline to consolidate distributed weights [examples/grpo/cosyvoice2/run.sh:122-128](). |

### Entity Mapping: Natural Language to Code
This diagram maps RL concepts to the specific code entities in the CosyVoice repository.

```mermaid
graph LR
    subgraph "RL Concepts"
        Policy["Policy (Actor)"]
        Reward["Reward Function"]
        Env["Environment/Data"]
        Rollout["Rollout Engine"]
    end

    subgraph "Code Entity Space"
        Policy --- Qwen2["AutoModelForCausalLM (HF-converted)"]
        Reward --- RTTS["reward_tts.py:compute_score"]
        Reward --- TAS["token2wav_asr_server.py:_Token2Wav_ASR"]
        Env --- PD["prepare_data.py"]
        Rollout --- VLLM["vLLM (via verl)"]
    end
```
**Sources:** [examples/grpo/cosyvoice2/run.sh:74-116](), [examples/grpo/cosyvoice2/reward_tts.py:31-33](), [examples/grpo/cosyvoice2/pretrained_to_huggingface.py:27-28]()

## Training Execution
The training is orchestrated via `run.sh`, which proceeds through several stages:
*   **Stage -1**: Download and convert the official CosyVoice2-0.5B model to Hugging Face format [examples/grpo/cosyvoice2/run.sh:34-45]().
*   **Stage 0**: Prepare training data (e.g., AISHELL-3) into Parquet format with appropriate chat templates [examples/grpo/cosyvoice2/run.sh:48-59]().
*   **Stage 1**: Start the `token2wav_asr_server.py` to handle remote reward requests [examples/grpo/cosyvoice2/run.sh:61-64]().
*   **Stage 2**: Execute the GRPO training using `verl.trainer.main_ppo` [examples/grpo/cosyvoice2/run.sh:67-117]().
*   **Stage 3**: Merge FSDP model weights for evaluation [examples/grpo/cosyvoice2/run.sh:122-128]().

### Key Training Hyperparameters
| Parameter | Value | Source |
| :--- | :--- | :--- |
| `algorithm.adv_estimator` | `grpo` | [run.sh:75]() |
| `actor_rollout_ref.actor.optim.lr` | `1e-6` | [run.sh:84]() |
| `actor_rollout_ref.rollout.n` | `4` (group size) | [run.sh:99]() |
| `actor_rollout_ref.rollout.temperature` | `0.8` | [run.sh:96]() |

**Sources:** [examples/grpo/cosyvoice2/run.sh:1-159](), [examples/grpo/cosyvoice2/token2wav_asr_server.py:1-183](), [examples/grpo/cosyvoice2/reward_tts.py:1-114](), [examples/grpo/cosyvoice2/pretrained_to_huggingface.py:1-134](), [examples/grpo/cosyvoice2/huggingface_to_pretrained.py:1-71]().

---

# Page: Infrastructure & DevOps

# Infrastructure & DevOps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.gitmodules](.gitmodules)
- [docker/Dockerfile](docker/Dockerfile)
- [runtime/python/Dockerfile](runtime/python/Dockerfile)

</details>



The CosyVoice repository includes a robust infrastructure for containerized development, production deployment, and automated maintenance. This section provides a high-level overview of the containerization strategy, the CI/CD environment, and the utility tooling that supports the core neural pipeline.

## Containerization & Environment Management

CosyVoice provides multiple Docker configurations tailored for different stages of the lifecycle, ranging from heavy-duty training environments to lightweight inference runtimes.

*   **Development & Training:** A comprehensive Dockerfile based on `nvidia/cuda:12.4.1` provides a full Conda-based environment. It includes essential build tools, `ffmpeg`, and `sox`, while configuring `PYTHONPATH` to include the project root and the `Matcha-TTS` submodule [docker/Dockerfile:1-43]().
*   **Python Runtime:** A specialized runtime image based on `pytorch/pytorch:2.0.1` is available for serving. This image automates the compilation of gRPC stubs using `grpc_tools.protoc` to enable high-performance remote procedure calls [runtime/python/Dockerfile:1-13]().
*   **Production Serving:** For high-throughput requirements, the infrastructure supports Triton Inference Server and TensorRT-LLM, often orchestrated via Docker Compose for multi-GPU or disaggregated deployments.

For detailed setup instructions and configuration parameters, see **[Docker & Container Setup](#6.1)**.

### Infrastructure Entity Mapping
The following diagram illustrates how infrastructure definitions map to system runtime components.

**Infrastructure-to-Code Mapping**
```mermaid
graph TD
    subgraph "Container Space"
        D_DEV["docker/Dockerfile"]
        D_RUN["runtime/python/Dockerfile"]
    end

    subgraph "System Entities"
        VENV["Conda Environment (VENV)"]
        GRPC_STUB["cosyvoice_pb2_grpc.py"]
        MATCHA["Matcha-TTS Submodule"]
    end

    D_DEV -- "installs" --> VENV
    D_DEV -- "clones --recursive" --> MATCHA
    D_RUN -- "runs protoc on" --> GRPC_STUB
    
    style D_DEV stroke-dasharray: 5 5
    style D_RUN stroke-dasharray: 5 5
```
**Sources:** [docker/Dockerfile:3-45](), [runtime/python/Dockerfile:10-13](), [.gitmodules:1-3]()

## CI/CD, Utilities & Dependencies

The project maintains code quality and automated lifecycle management through GitHub Actions and a suite of internal utility modules.

*   **Automated Workflows:** The repository utilizes GitHub Actions for linting and issue management, ensuring that contributions adhere to coding standards and that the issue tracker remains manageable via stale-issue automation.
*   **Third-Party Integration:** A critical dependency is the `Matcha-TTS` engine, integrated as a Git submodule to provide flow-matching capabilities [ .gitmodules:1-4]().
*   **Internal Tooling:** 
    *   **Dynamic Instantiation:** `cosyvoice/utils/class_utils.py` provides mechanisms for dynamically loading model components from configuration files.
    *   **Numerical Utilities:** Modules like `cosyvoice/utils/mask.py` provide masking logic essential for the transformer blocks, while `cosyvoice/utils/onnx.py` handles the extraction of speech tokens and speaker embeddings during preprocessing.
    *   **Training Helpers:** Specialized schedulers and loss functions (e.g., GAN losses for the vocoder) are housed in `cosyvoice/utils/scheduler.py` and `cosyvoice/utils/losses.py`.

For details on the utility library and CI workflows, see **[CI/CD, Utilities & Third-Party Dependencies](#6.2)**.

### Utility Logic Flow
This diagram shows how utility classes bridge the gap between raw data and model training/inference.

**Utility & Tooling Interaction**
```mermaid
graph LR
    subgraph "Utility Space"
        CU["class_utils.py"]
        ONNX["onnx.py"]
        MASK["mask.py"]
    end

    subgraph "Core Logic Space"
        FE["CosyVoiceFrontEnd"]
        TRANS["Transformer Blocks"]
        DYN["Dynamic Model Loading"]
    end

    ONNX -- "SpeechTokenExtractor" --> FE
    MASK -- "subsequent_chunk_mask" --> TRANS
    CU -- "dynamic_import" --> DYN

    style CU stroke-dasharray: 5 5
    style ONNX stroke-dasharray: 5 5
    style MASK stroke-dasharray: 5 5
```
**Sources:** [cosyvoice/utils/class_utils.py](), [cosyvoice/utils/onnx.py](), [cosyvoice/utils/mask.py]()

## Infrastructure Components Summary

| Component | File/Path | Purpose |
| :--- | :--- | :--- |
| **Base Docker** | `docker/Dockerfile` | Environment for training and full-stack development [docker/Dockerfile:1-51](). |
| **Runtime Docker** | `runtime/python/Dockerfile` | Optimized image for gRPC and FastAPI serving [runtime/python/Dockerfile:1-13](). |
| **External Modules** | `third_party/Matcha-TTS` | External flow-matching architecture integration [.gitmodules:1-4](). |
| **Issue Templates** | `.github/ISSUE_TEMPLATE/` | Standardized reporting for bugs and feature requests [.github/ISSUE_TEMPLATE/bug_report.md:1-39](). |

**Sources:** [docker/Dockerfile:1-51](), [runtime/python/Dockerfile:1-13](), [.gitmodules:1-4](), [.github/ISSUE_TEMPLATE/bug_report.md:1-39]()

---

# Page: Docker & Container Setup

# Docker & Container Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [runtime/python/Dockerfile](runtime/python/Dockerfile)
- [runtime/triton_trtllm/README.Cosyvoice3.md](runtime/triton_trtllm/README.Cosyvoice3.md)
- [runtime/triton_trtllm/README.md](runtime/triton_trtllm/README.md)
- [runtime/triton_trtllm/docker-compose.cosyvoice3.yml](runtime/triton_trtllm/docker-compose.cosyvoice3.yml)
- [runtime/triton_trtllm/requirements.txt](runtime/triton_trtllm/requirements.txt)

</details>



This page provides technical details for the containerization strategies used in the CosyVoice repository. It covers the base training/inference images, specialized Python runtimes, and the high-performance Triton/TensorRT-LLM deployment stack.

## Containerization Overview

CosyVoice utilizes Docker to provide reproducible environments for three primary use cases:
1.  **Development/Training**: A comprehensive image containing all dependencies, including `Matcha-TTS` submodules and `pynini` for text normalization.
2.  **Python Runtime**: A lightweight image for gRPC and FastAPI serving.
3.  **Production Triton/TRT-LLM**: A specialized environment for NVIDIA-optimized inference, supporting disaggregated deployment of LLM and Token2Wav modules.

### Shared Memory & Resource Requirements
Due to the heavy use of shared memory for inter-process communication in Triton and GPU buffer management, containers must be launched with increased `shm-size`.
*   **Minimum**: `1gb` [runtime/triton_trtllm/docker-compose.cosyvoice3.yml:4-4]()
*   **Recommended (Production)**: `2g` [runtime/triton_trtllm/README.Cosyvoice3.md:22-22]()

---

## 1. Base Development & Training Image

The main Dockerfile is designed for development and model training, using `nvidia/cuda:12.4.1-cudnn-devel-ubuntu22.04` as the base to support the latest CUDA features required by Flow Matching and LLM components [docker/Dockerfile:1-1]().

### Key Implementation Details
*   **Environment Management**: Uses `Miniforge` to create a virtual environment named `cosyvoice` with Python 3.10 [docker/Dockerfile:20-37]().
*   **Text Normalization**: Specifically installs `pynini==2.1.5` via `conda-forge`, which is a critical dependency for the `ttsfrd` frontend [docker/Dockerfile:47-47]().
*   **Path Configuration**: Automatically includes the `Matcha-TTS` third-party submodule in the `PYTHONPATH` [docker/Dockerfile:43-43]().

**Sources:** [docker/Dockerfile:1-52]()

---

## 2. Python Runtime Image

The Python runtime image is optimized for serving via FastAPI or gRPC. It uses a smaller base (`pytorch/pytorch:2.0.1-cuda11.7-cudnn8-runtime`) compared to the training image [runtime/python/Dockerfile:1-1]().

### Data Flow: gRPC Protobuf Compilation
Upon container build, the runtime automatically compiles the gRPC service definitions:
1.  Clones the repository [runtime/python/Dockerfile:10-10]().
2.  Runs `grpc_tools.protoc` on `cosyvoice.proto` to generate Python stubs for the gRPC server and client [runtime/python/Dockerfile:13-13]().

**Sources:** [runtime/python/Dockerfile:1-13]()

---

## 3. Triton & TensorRT-LLM Deployment

For production environments, CosyVoice supports NVIDIA Triton Inference Server. This setup decouples the LLM (Speech Token Generation) from the Token2Wav (Acoustic Feature Generation + Vocoder) pipeline.

### Deployment Architectures
| Solution | Token2Wav Architecture | Description |
| :--- | :--- | :--- |
| **CosyVoice3** | DiT / Flow | Uses `trtllm-serve` for LLM and Triton for `audio_tokenizer`, `speaker_embedding`, and `vocoder` [runtime/triton_trtllm/README.md:9-12](). |
| **CosyVoice2 (UNet)** | UNet | Baseline flow-matching acceleration [runtime/triton_trtllm/README.md:13-15](). |
| **CosyVoice2 (DiT)** | DiT | Supports disaggregated deployment where LLM and Token2Wav reside on separate GPUs [runtime/triton_trtllm/README.md:17-19](). |

### The `run_cosyvoice3.sh` Orchestration
The deployment process is managed via a staged shell script within the container:

```mermaid
graph TD
    S0["Stage 0: Download Model"] --> S1["Stage 1: TRT-LLM Engine Build"]
    S1 --> S2["Stage 2: Triton Repo Assembly"]
    S2 --> S3["Stage 3: Launch Triton & trtllm-serve"]
    S3 --> S4["Stage 4: gRPC Benchmark"]
    S3 --> S5["Stage 5: Offline TTS Test"]

    subgraph "Container Runtime"
    S1
    S2
    S3
    end
```
*   **Stage 1**: Converts HuggingFace checkpoints to TensorRT-LLM format [runtime/triton_trtllm/README.Cosyvoice3.md:40-40]().
*   **Stage 2**: Populates the Triton Model Repository with `token2wav`, `vocoder`, and `speaker_embedding` configs [runtime/triton_trtllm/README.Cosyvoice3.md:41-41]().

**Sources:** [runtime/triton_trtllm/README.md:1-36](), [runtime/triton_trtllm/README.Cosyvoice3.md:25-45]()

---

## 4. Docker Compose Configuration

CosyVoice provides pre-configured `docker-compose.yml` files to simplify multi-container orchestration.

### Port Mappings
The Triton server exposes three standard ports for different protocols:
*   **8000**: HTTP Inference Server [runtime/triton_trtllm/docker-compose.cosyvoice3.yml:6-6]()
*   **8001**: gRPC Inference Server [runtime/triton_trtllm/docker-compose.cosyvoice3.yml:7-7]()
*   **8002**: Metrics (Prometheus) [runtime/triton_trtllm/docker-compose.cosyvoice3.yml:8-8]()

### GPU Configuration
Device allocation is handled via the `deploy` key, requiring the `nvidia` driver and `gpu` capability [runtime/triton_trtllm/docker-compose.cosyvoice3.yml:12-18]().

### Service Initialization Flow
The `command` block in Docker Compose ensures the environment is ready before starting the server:
1.  Clones/Updates submodules [runtime/triton_trtllm/docker-compose.cosyvoice3.yml:20-20]().
2.  Executes `run_cosyvoice3.sh` stages 0 through 3 to prepare engines and serve [runtime/triton_trtllm/docker-compose.cosyvoice3.yml:20-20]().

**Sources:** [runtime/triton_trtllm/docker-compose.cosyvoice3.yml:1-20]()

---

# Page: CI/CD, Utilities & Third-Party Dependencies

# CI/CD, Utilities & Third-Party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/stale-issues.yml](.github/workflows/stale-issues.yml)
- [.gitmodules](.gitmodules)
- [cosyvoice/hifigan/f0_predictor.py](cosyvoice/hifigan/f0_predictor.py)
- [cosyvoice/hifigan/generator.py](cosyvoice/hifigan/generator.py)
- [cosyvoice/transformer/convolution.py](cosyvoice/transformer/convolution.py)
- [cosyvoice/utils/class_utils.py](cosyvoice/utils/class_utils.py)
- [cosyvoice/utils/scheduler.py](cosyvoice/utils/scheduler.py)
- [tools/extract_embedding.py](tools/extract_embedding.py)
- [tools/extract_speech_token.py](tools/extract_speech_token.py)

</details>



This section covers the infrastructure, utility modules, and external dependencies that support the CosyVoice ecosystem. It details the automation workflows for code quality, the dynamic model instantiation logic, specialized training schedulers, and the extraction of speech features via ONNX runtimes.

## CI/CD Workflows

CosyVoice utilizes GitHub Actions to maintain code quality and manage issue lifecycles.

### Linting and Quality Control
The `lint.yml` workflow performs automated checks on every push and pull request to ensure adherence to formatting standards.
*   **Quick Checks**: Ensures no tabs are used in the codebase (excluding specific file types like `.txt` or `.svg`) and removes trailing whitespaces `[.github/workflows/lint.yml:23-28]()`.
*   **Flake8**: Executes a comprehensive Python linting suite using `flake8` version 3.8.2, targeting Python 3.9 environments `[.github/workflows/lint.yml:30-56]()`.

### Issue Management
The `stale-issues.yml` workflow automates the maintenance of the repository's issue tracker.
*   **Stale Labeling**: Issues with no activity for 30 days are marked as "stale" `[.github/workflows/stale-issues.yml:15-17]()`.
*   **Auto-Closure**: Issues remaining inactive for 14 days after being marked stale are automatically closed `[.github/workflows/stale-issues.yml:19]()`.

**Sources:**
* `[.github/workflows/lint.yml:1-56]()`
* `[.github/workflows/stale-issues.yml:1-23]()`

---

## Dynamic Class Instantiation

The utility `cosyvoice/utils/class_utils.py` acts as a central registry for mapping configuration strings to specific neural network components. This allows the model to be constructed dynamically based on YAML configuration files.

### Model Type Resolution
The function `get_model_type` determines which top-level wrapper (`CosyVoiceModel`, `CosyVoice2Model`, or `CosyVoice3Model`) should be instantiated based on the specific combination of LLM, Flow, and HiFT components `[cosyvoice/utils/class_utils.py:77-86]()`.

| Registry | Purpose | Key Mappings |
| :--- | :--- | :--- |
| `COSYVOICE_ACTIVATION_CLASSES` | Activation functions | `swish`, `gelu`, `tanh`, `relu` `[cosyvoice/utils/class_utils.py:41-48]()` |
| `COSYVOICE_SUBSAMPLE_CLASSES` | Subsampling layers | `linear`, `conv1d2`, `conv2d4`, `conv2d8` `[cosyvoice/utils/class_utils.py:50-59]()` |
| `COSYVOICE_EMB_CLASSES` | Positional embeddings | `abs_pos`, `rel_pos`, `abs_pos_whisper` `[cosyvoice/utils/class_utils.py:61-69]()` |
| `COSYVOICE_ATTENTION_CLASSES` | Attention mechanisms | `selfattn`, `rel_selfattn` `[cosyvoice/utils/class_utils.py:71-74]()` |

**Sources:**
* `[cosyvoice/utils/class_utils.py:1-86]()`

---

## Learning Rate Schedulers

CosyVoice implements specialized schedulers in `cosyvoice/utils/scheduler.py` to handle the complex training requirements of large-scale TTS models.

### Scheduler Variants
*   **WarmupLR**: A variation of the Noam scheduler where the maximum learning rate is equal to the base learning rate defined in the optimizer `[cosyvoice/utils/scheduler.py:27-42]()`.
*   **WarmupHoldPolicy**: Extends the warmup logic by maintaining the peak learning rate for a fixed number of steps (`hold_steps`) before beginning decay `[cosyvoice/utils/scheduler.py:198-206]()`.
*   **SquareRootConstantPolicy**: A policy that sets the learning rate to a constant value based on the square root of the constant steps `[cosyvoice/utils/scheduler.py:137-173]()`.

**Sources:**
* `[cosyvoice/utils/scheduler.py:27-206]()`

---

## Feature Extraction & ONNX Utilities

CosyVoice relies on pre-trained models exported to ONNX for offline feature extraction during data preparation. These are utilized in the `tools/` directory to process large datasets efficiently.

### Entity Relationship: Feature Extraction
The following diagram illustrates how the `tools` scripts interact with `onnxruntime` and `torchaudio` to generate the embeddings and tokens required for training.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Dataset Directory"]
        B["wav.scp"]
        C["utt2spk"]
    end

    subgraph "Code Entity Space"
        D["extract_embedding.py"]
        E["extract_speech_token.py"]
        F["onnxruntime.InferenceSession"]
        G["torchaudio.compliance.kaldi.fbank"]
        H["whisper.log_mel_spectrogram"]
    end

    A --> D
    A --> E
    B --> D
    C --> D
    
    D --> G
    D --> F
    E --> H
    E --> F
    
    F --> I["utt2embedding.pt"]
    F --> J["utt2speech_token.pt"]
```

### Key Utilities
*   **Speaker Embedding Extraction**: `tools/extract_embedding.py` uses Kaldi-compatible Fbank features and an ONNX model (typically CAM++) to generate speaker vectors `[tools/extract_embedding.py:24-34]()`. It computes both per-utterance and per-speaker averaged embeddings `[tools/extract_embedding.py:39-50]()`.
*   **Speech Token Extraction**: `tools/extract_speech_token.py` utilizes the Whisper-based frontend to convert audio into discrete speech tokens. It uses `whisper.log_mel_spectrogram` for 128-bin Mel features `[tools/extract_speech_token.py:37-39]()`.

**Sources:**
* `[tools/extract_embedding.py:1-78]()`
* `[tools/extract_speech_token.py:1-73]()`

---

## Vocoder Utilities

The vocoder implementation in `cosyvoice/hifigan/` includes specialized modules for harmonic and pitch modeling.

### F0 Prediction
CosyVoice supports both standard and causal F0 prediction for streaming applications.
*   **ConvRNNF0Predictor**: A non-causal predictor using standard 1D convolutions and an ELU activation stack `[cosyvoice/hifigan/f0_predictor.py:23-54]()`.
*   **CausalConvRNNF0Predictor**: Uses `CausalConv1d` layers with `left` or `right` padding to ensure the prediction only depends on past or current frames, supporting real-time inference `[cosyvoice/hifigan/f0_predictor.py:62-92]()`.

### Harmonic Excitation
The `SineGen` and `SineGen2` classes in `cosyvoice/hifigan/generator.py` generate sine-wave excitations based on F0 values.
*   **SineGen**: Generates harmonic overtones and additive noise for unvoiced segments `[cosyvoice/hifigan/generator.py:125-189]()`.
*   **ResBlock**: A residual block utilizing `Snake` activations and `weight_norm`. It supports both standard `Conv1d` and `CausalConv1d` depending on the `causal` flag `[cosyvoice/hifigan/generator.py:46-108]()`.

### System Component Map: HiFTNet
This diagram bridges the conceptual "Source-Filter" synthesis to the specific code entities in the HiFiGAN implementation.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Source["Excitation (Source)"]
        Filter["Resonance (Filter)"]
        Pitch["Pitch Control"]
    end

    subgraph "Code Entity Space"
        S1["SineGen / SineGen2"]
        S2["SourceModuleHnNSF"]
        F1["ResBlock"]
        F2["HiFTGenerator"]
        P1["ConvRNNF0Predictor"]
        P2["CausalConvRNNF0Predictor"]
    end

    Source --> S1
    Source --> S2
    Filter --> F1
    Filter --> F2
    Pitch --> P1
    Pitch --> P2
    
    S1 -.-> F2
    P1 -.-> S1
```

**Sources:**
* `[cosyvoice/hifigan/generator.py:46-189]()`
* `[cosyvoice/hifigan/f0_predictor.py:23-103]()`
* `[cosyvoice/transformer/convolution.py:150-187]()`

---

## Third-Party Dependencies

CosyVoice integrates external logic via Git submodules and specific package requirements.

*   **Matcha-TTS**: Integrated as a submodule in `third_party/Matcha-TTS` `[.gitmodules:1-4]()`. It provides baseline implementations for flow-matching architectures.
*   **Whisper**: Used for speech tokenization features `[tools/extract_speech_token.py:23]()`.
*   **ONNX Runtime**: The primary engine for high-performance feature extraction and TensorRT execution `[tools/extract_embedding.py:17]()`.

**Sources:**
* `[.gitmodules:1-4]()`
* `[tools/extract_speech_token.py:23]()`
* `[tools/extract_embedding.py:17]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [README.md](README.md)
- [cosyvoice/cli/cosyvoice.py](cosyvoice/cli/cosyvoice.py)
- [cosyvoice/cli/frontend.py](cosyvoice/cli/frontend.py)
- [cosyvoice/cli/model.py](cosyvoice/cli/model.py)
- [cosyvoice/flow/flow_matching.py](cosyvoice/flow/flow_matching.py)
- [cosyvoice/hifigan/f0_predictor.py](cosyvoice/hifigan/f0_predictor.py)
- [cosyvoice/hifigan/generator.py](cosyvoice/hifigan/generator.py)
- [cosyvoice/llm/llm.py](cosyvoice/llm/llm.py)
- [cosyvoice/transformer/convolution.py](cosyvoice/transformer/convolution.py)
- [cosyvoice/utils/common.py](cosyvoice/utils/common.py)
- [examples/grpo/cosyvoice2/Dockerfile](examples/grpo/cosyvoice2/Dockerfile)
- [examples/grpo/cosyvoice2/README.md](examples/grpo/cosyvoice2/README.md)
- [examples/grpo/cosyvoice2/requirements.txt](examples/grpo/cosyvoice2/requirements.txt)
- [examples/grpo/cosyvoice2/run.sh](examples/grpo/cosyvoice2/run.sh)
- [examples/grpo/cosyvoice2/scripts/compute_wer.sh](examples/grpo/cosyvoice2/scripts/compute_wer.sh)
- [requirements.txt](requirements.txt)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used throughout the CosyVoice codebase. It serves as a reference for onboarding engineers to understand the implementation details and data flow of the multi-stage neural TTS pipeline.

## System Architecture Overview

The following diagram maps the high-level logical stages of CosyVoice to their respective code entities.

### Natural Language to Code Entity Map: Inference Pipeline

```mermaid
graph TD
    subgraph "Frontend (Preprocessing)"
        A["Text Input"] --> B["CosyVoiceFrontEnd"]
        C["Prompt Audio"] --> B
        B --> D["_extract_text_token"]
        B --> E["_extract_spk_embedding"]
        B --> F["_extract_speech_token"]
    end

    subgraph "Stage 1: LLM (Token Generation)"
        D & E & F --> G["TransformerLM / Qwen2LM"]
        G --> H["inference() / inference_bistream()"]
        H --> I["Speech Tokens"]
    end

    subgraph "Stage 2: Flow Matching (Mel Generation)"
        I --> J["ConditionalCFM"]
        J --> K["solve_euler()"]
        K --> L["Mel Spectrogram"]
    end

    subgraph "Stage 3: Vocoder (Waveform Synthesis)"
        L --> M["HiFTGenerator"]
        M --> N["Audio Waveform"]
    end

    style B fill:none,stroke-width:2px
    style G fill:none,stroke-width:2px
    style J fill:none,stroke-width:2px
    style M fill:none,stroke-width:2px
```
**Sources:** [cosyvoice/cli/frontend.py:30-38](), [cosyvoice/llm/llm.py:34-48](), [cosyvoice/flow/flow_matching.py:21-34](), [cosyvoice/cli/model.py:29-40]()

---

## Core Definitions

### A - C

*   **AMP (Automatic Mixed Precision)**: Used during inference and training to speed up computation. In `CosyVoiceModel`, it is toggled via the `fp16` flag [cosyvoice/cli/model.py:103-103]().
*   **CFM (Conditional Flow Matching)**: The framework used for acoustic feature generation. Implemented in `ConditionalCFM`, it uses an ODE solver to transform noise into mel-spectrograms [cosyvoice/flow/flow_matching.py:21-34]().
*   **Classifier-Free Guidance (CFG)**: A technique to improve synthesis quality by combining conditional and unconditional model outputs. Controlled by `inference_cfg_rate` [cosyvoice/flow/flow_matching.py:102-117]().

### F - H

*   **F0 Predictor**: A module within the vocoder pipeline that predicts the fundamental frequency (pitch) from mel-spectrograms. Classes include `ConvRNNF0Predictor` and `CausalConvRNNF0Predictor` for streaming [cosyvoice/hifigan/f0_predictor.py:23-28](), [cosyvoice/hifigan/f0_predictor.py:62-67]().
*   **Flow Matching**: See **CFM**.
*   **GRPO (Group Relative Policy Optimization)**: A reinforcement learning algorithm used for fine-tuning CosyVoice2/3 models to improve prosody and consistency [examples/grpo/cosyvoice2/run.sh:74-75]().
*   **HiFTNet**: The specific HiFiGAN-based vocoder architecture used in CosyVoice, which incorporates a source-filter mechanism [cosyvoice/cli/model.py:39-39]().

### L - R

*   **LLM (Large Language Model)**: The first stage of the pipeline that predicts speech tokens from text and speaker embeddings. It uses a `TransformerLM` or `Qwen2LM` backbone [cosyvoice/llm/llm.py:34-48]().
*   **Mel-Overlap**: During streaming, a segment of the mel-spectrogram is overlapped and faded using a Hamming window to ensure smooth transitions between chunks [cosyvoice/cli/model.py:44-46]().
*   **RAS (Repetition Aware Sampling)**: A sampling strategy used in the LLM to prevent infinite loops or repetitive speech patterns. Implemented in `ras_sampling` [cosyvoice/utils/common.py:138-144]().

### S - T

*   **SFT (Supervised Fine-Tuning)**: A mode of inference where the model uses a pre-defined speaker ID rather than a zero-shot prompt [cosyvoice/cli/cosyvoice.py:80-82]().
*   **Speech Token**: A discrete representation of audio. CosyVoice uses Whisper-based tokens extracted via `_extract_speech_token` [cosyvoice/cli/frontend.py:95-106]().
*   **TTSFRD**: A high-performance text normalization engine. If unavailable, the system falls back to `wetext` [cosyvoice/cli/frontend.py:56-74]().

---

## Data Flow & Implementation Details

### LLM Input Sequence Construction
The `TransformerLM` constructs a unistream sequence for the decoder. The sequence is composed as follows:
`[SOS] + [Speaker Embedding] + [Text Tokens] + [Task ID] + [Speech Tokens]`.

| Component | Code Implementation | Source |
| :--- | :--- | :--- |
| **SOS/Task ID** | `self.llm_embedding` weights | [cosyvoice/llm/llm.py:132-134]() |
| **Text Tokens** | `self.text_encoder` output | [cosyvoice/llm/llm.py:124-125]() |
| **Spk Embed** | `self.spk_embed_affine_layer` projection | [cosyvoice/llm/llm.py:128-130]() |
| **Speech Tokens**| `self.speech_embedding` lookup | [cosyvoice/llm/llm.py:137-137]() |

**Sources:** [cosyvoice/llm/llm.py:91-98](), [cosyvoice/llm/llm.py:118-142]()

### Flow Matching ODE Solver
The `solve_euler` function implements the Euler method for solving the Probability Flow ODE.

```mermaid
graph LR
    subgraph "solve_euler loop"
        direction TB
        Step1["Assign x_in = current_noise"]
        Step2["forward_estimator(x_in, mask, mu, t, spks, cond)"]
        Step3["Apply CFG: (1+rate)*dphi - rate*cfg_dphi"]
        Step4["Update x = x + dt * dphi"]
        Step1 --> Step2 --> Step3 --> Step4 --> Step1
    end
```
**Sources:** [cosyvoice/flow/flow_matching.py:71-124]()

### Streaming Cache Management
`CosyVoiceModel` maintains several dictionaries to handle stateful streaming across multiple requests identified by a `uuid`.

| Cache Dictionary | Purpose | Implementation Pointer |
| :--- | :--- | :--- |
| `flow_cache_dict` | Stores noise (`z`) and encoder output (`mu`) for Flow continuity. | [cosyvoice/cli/model.py:61]() |
| `hift_cache_dict` | Stores mel and source signal history for the vocoder. | [cosyvoice/cli/model.py:62]() |
| `mel_overlap_dict`| Stores the tail of the previous mel chunk for cross-fading. | [cosyvoice/cli/model.py:60]() |

**Sources:** [cosyvoice/cli/model.py:58-63](), [cosyvoice/cli/model.py:145-160]()