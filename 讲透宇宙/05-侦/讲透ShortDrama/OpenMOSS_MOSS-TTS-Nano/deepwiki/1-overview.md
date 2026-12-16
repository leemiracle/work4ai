<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS-Nano · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_zh.md
- assets/images/concept.png

</details>



MOSS-TTS-Nano is an open-source, multilingual, "tiny" speech generation model developed by [MOSI.AI](https://mosi.cn/#hero) and the [OpenMOSS team](https://www.open-moss.com/) [README.md:29-29](). With only **0.1 billion parameters**, it is specifically engineered for real-time performance on commodity hardware, including 4-core CPUs, without requiring a GPU [README.md:29-30, 89-89, 94-94]().

The system employs a pure autoregressive pipeline consisting of a discrete **Audio Tokenizer** and a **Large Language Model (LLM)** to produce high-fidelity, 48 kHz stereo audio [README.md:85-92]().

## Key Capabilities

*   **Efficiency**: 0.1B parameter LLM footprint designed for low-latency streaming [README.md:89-93]().
*   **High Fidelity**: Native support for **48 kHz, 2-channel (stereo)** output [README.md:90-90]().
*   **Multilingual**: Supports 20 languages, including Chinese, English, Japanese, and several European languages [README.md:104-113]().
*   **Zero-Shot Voice Cloning**: Capability to mimic a speaker's voice using a short reference audio clip (Voice Clone mode) [README.md:146-154]().
*   **Long-form Synthesis**: Automatic chunking logic to handle extended text inputs [README.md:95-95]().
*   **ONNX Support**: A standalone ONNX CPU version is available, delivering nearly **2x** the processing efficiency of the PyTorch original [README.md:47-47, 170-171]().

## System Components

The MOSS-TTS-Nano ecosystem is divided into three primary functional layers: the neural architecture, the runtime service, and the application interfaces.

### 1. Neural Pipeline
The core of the system is a two-stage process. First, the **MOSS-Audio-Tokenizer-Nano** (based on the **Cat** architecture) converts audio into discrete tokens using 16-codebook **RVQ** (Residual Vector Quantization) [README.md:46-46, 92-92](). Second, a transformer-based LLM predicts these audio tokens based on text input.

### 2. Runtime Orchestration
The `NanoTTSService` class acts as the central controller in the PyTorch stack, managing model loading, hardware device selection (CPU/CUDA), and synthesis modes [README.md:158-163](). For ONNX-based deployments, the `OnnxTtsRuntime` provides a high-performance alternative [README.md:47-47]().

### 3. Text Processing
Input text undergoes a "sandwich" normalization pipeline (Robust Pre-processing → WeTextProcessing → Robust Post-processing) to ensure that URLs, abbreviations, and mixed-language scripts are correctly formatted for the TTS engine [README_zh.md:130-144]().

For a deeper dive into these components, see [System Architecture](#1.1) and [Key Concepts & Terminology](#1.2).

## High-Level Data Flow

The following diagram illustrates the path from raw text input to the final audio waveform, mapping conceptual stages to specific code entities.

### Text-to-Audio Pipeline
```mermaid
graph LR
    subgraph ["Input_Space"]
        A["Raw_Text"]
        B["Reference_Audio_wav"]
    end

    subgraph ["Processing_Space"]
        C["prepare_tts_request_texts"]
        D["NanoTTSService_synthesize"]
        E["MOSS_Audio_Tokenizer_Nano"]
    end

    subgraph ["Output_Space"]
        F["48kHz_Stereo_Waveform"]
    end

    A --> C
    C --> D
    B --> E
    E --> D
    D --> F
```
Sources: [README.md:85-102](), [README.md:150-154]()

### System Entity Map
This diagram bridges the high-level functional blocks with the primary entry points and classes found in the codebase.

```mermaid
graph TD
    subgraph ["User_Interfaces"]
        CLI["moss_tts_nano_cli_py"]
        WEB["app_py_FastAPI"]
        SCR["infer_py"]
        ONX["infer_onnx_py"]
    end

    subgraph ["Core_Runtime"]
        SVC["NanoTTSService"]
        ORT["OnnxTtsRuntime"]
        WUP["WarmupManager"]
    end

    subgraph ["Neural_Models"]
        LLM["AutoModelForCausalLM"]
        TOK["MOSS_Audio_Tokenizer_Nano"]
        G_DATA["moss_tts_global_shared_data"]
    end

    CLI --> SVC
    WEB --> SVC
    SCR --> SVC
    ONX --> ORT
    
    SVC --> LLM
    SVC --> TOK
    ORT --> G_DATA
    WEB --> WUP
```
Sources: [README.md:47-47](), [README.md:66-72](), [README.md:158-163]()

## Related Pages
*   **[System Architecture](#1.1)**: Details on the Cat/RVQ tokenizer and the autoregressive LLM logic.
*   **[Key Concepts & Terminology](#1.2)**: Definitions for streaming budgets, chunked cloning, and normalization rules.

Sources: [README.md:29-102](), [README.md:170-171]()

---

