<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind-o · page 4 Inference and Evaluation · fetched 2026-11-26 -->

# Inference and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_omni.py](eval_omni.py)
- [images/image2audio_qualitative.jpg](images/image2audio_qualitative.jpg)
- [images/qual_a2a.jpg](images/qual_a2a.jpg)
- [images/realtime_interaction.jpg](images/realtime_interaction.jpg)
- [requirements.txt](requirements.txt)
- [scripts/web_demo_omni.py](scripts/web_demo_omni.py)
- [webui/web_demo.py](webui/web_demo.py)

</details>



This section provides an overview of the inference and evaluation ecosystem for MiniMind-O. The project supports multimodal interaction through a Command Line Interface (CLI) for batch evaluation and two distinct web-based demonstration interfaces for real-time interaction.

MiniMind-O is designed to process text, audio, and vision signals simultaneously, producing both text and streaming audio outputs. The inference pipeline bridges the **Thinker** (LLM backbone) and the **Talker** (audio generation head) to provide a unified "Omni" experience [eval_omni.py:50-54]().

### Inference Workflow Overview

The following diagram illustrates the data flow from multimodal inputs through the code entities that manage the inference process.

**MiniMind-O Inference Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["Text Prompt"]
        B["Audio File (.mp3/.wav)"]
        C["Image File (.jpg)"]
    end

    subgraph "Inference Logic (eval_omni.py)"
        D["init_model()"]
        E["eval_sample()"]
        F["MiniMindOmni.generate()"]
    end

    subgraph "Output Space"
        G["Thinker Text Output"]
        H["Talker Mimi Codes"]
        I["MimiModel.decode()"]
        J["Final Audio (.mp3)"]
    end

    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    F --> H
    H --> I
    I --> J
```
**Sources:** [eval_omni.py:17-88](), [eval_omni.py:43-54]()

---

### 4.1 CLI Inference (`eval_omni.py`)
The primary tool for quantitative and qualitative evaluation is `eval_omni.py`. It supports loading models in both native PyTorch `.pth` format (from a local directory) and the HuggingFace `transformers` format via `AutoModelForCausalLM` [eval_omni.py:17-33]().

*   **Capabilities**: It performs streaming generation where text tokens and audio frames (Mimi codes) are collected concurrently in a loop [eval_omni.py:57-64]().
*   **Voice Conditioning**: Users can specify speaker embeddings (`spk_emb`) or reference audio codes (`ref_codes`) to control the output voice identity [eval_omni.py:43-54]().
*   **Audio Decoding**: The script utilizes the `MimiModel` to convert 8-layer codebook frames into 24 kHz audio signals, which are then exported as MP3 files [eval_omni.py:75-81]().
*   **CLI Arguments**: Supports extensive configuration including `--temperature`, `--top_p`, `--open_thinking` (thinking mode), and `--decode_audio` [eval_omni.py:91-109]().

For details, see [CLI Inference (eval_omni.py)](#4.1).

**Sources:** [eval_omni.py:17-88](), [eval_omni.py:92-108]()

---

### 4.2 Evaluation Dataset (`dataset/eval_omni/`)
To ensure consistent testing, the project includes a standardized evaluation directory containing assets for various modalities.

| Asset Type | Naming Convention | Content Description |
|:---|:---|:---|
| **Audio Prompts** | `audio-{lang}-{id}_{slug}.mp3` | 28 prompts (14 EN, 14 ZH) for speech-to-speech testing [eval_omni.py:103](). |
| **Test Images** | `image-{id}-{desc}.jpg` | Images for vision-language tasks [eval_omni.py:104](). |
| **Multimodal** | `img-{id}_{slug}.mp3` | Audio questions specifically paired with visual inputs. |

The `eval_omni.py` script iterates through these assets based on the selected `--mode` (e.g., text, audio, image, or clone) [eval_omni.py:107-110]().

For details, see [Evaluation Dataset (dataset/eval_omni/)](#4.2).

**Sources:** [eval_omni.py:103-104](), [eval_omni.py:116-140]()

---

### 4.3 Web Demo Interfaces
MiniMind-O provides two distinct web interfaces to demonstrate real-time capabilities, including "barge-in" (the ability to interrupt the model) and voice cloning [scripts/web_demo_omni.py:17-18](), [webui/web_demo.py:4-6]().

1.  **Gradio Demo (`scripts/web_demo_omni.py`)**: A mobile-optimized interface supporting streaming playback, voice selection, and on-the-fly ASR using `funasr` [scripts/web_demo_omni.py:128-133]().
2.  **Flask + WebSocket Demo (`webui/web_demo.py`)**: A high-performance web interface using Server-Sent Events (SSE) for text and WebSockets for audio [webui/web_demo.py:4-20](). It utilizes a `RealtimeSession` [webui/web_demo.py:11]() to manage the state of the conversation and includes a dedicated VAD loop for user input detection.

Both interfaces support a voice cloning workflow where a short recording is processed to extract `spk_emb` and `ref_codes` [webui/web_demo.py:164-180]().

For details, see [Web Demo Interfaces](#4.3).

**Sources:** [scripts/web_demo_omni.py:107-160](), [webui/web_demo.py:11-28]()

---

### System Component Interaction

This diagram bridges the high-level inference modes to the underlying code entities and model components.

**Multimodal Entity Mapping**
```mermaid
graph LR
    subgraph "Inference Modes"
        M1["Text-to-Audio"]
        M2["Audio-to-Audio"]
        M3["Vision-to-Text"]
    end

    subgraph "Core Components (model_omni.py)"
        C1["MiniMindOmni"]
        C2["MMAudioProjector"]
        C3["MMVisionProjector"]
        C4["TalkerHead"]
    end

    subgraph "External Encoders"
        E1["SenseVoiceSmall"]
        E2["SigLIP2"]
        E3["MimiModel"]
    end

    M1 --> C1
    M2 --> E1
    E1 --> C2
    C2 --> C1
    M3 --> E2
    E2 --> C3
    C3 --> C1
    C1 --> C4
    C4 --> E3
```
**Sources:** [eval_omni.py:22-39](), [scripts/web_demo_omni.py:76-81]()

---

