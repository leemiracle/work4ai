<!-- source: DeepWiki mcp.deepwiki.com · repo IAHispano/Applio · page 5 Inference System · fetched 2026-12-09 -->

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/infer/infer.py](rvc/infer/infer.py)
- [rvc/infer/pipeline.py](rvc/infer/pipeline.py)
- [rvc/lib/predictors/f0.py](rvc/lib/predictors/f0.py)
- [tabs/inference/inference.py](tabs/inference/inference.py)
- [tabs/tts/tts.py](tabs/tts/tts.py)

</details>



The Inference System is responsible for performing voice conversion using trained RVC models. It handles model loading, audio processing, F0 extraction, voice conversion, and post-processing effects. This system supports both single-file and batch processing modes, as well as integration with Text-to-Speech (TTS) engines.

For detailed technical breakdowns, see the following child pages:
- [Voice Conversion Process](#5.1) — Step-by-step pipeline execution.
- [Model Loading and Management](#5.2) — Caching and checkpoint handling.
- [F0 Prediction and Audio Processing](#5.3) — Pitch extraction algorithms.
- [Post-processing Effects](#5.4) — Pedalboard enhancements and RMS blending.

## System Architecture Overview

The inference system transforms input audio through trained voice models using a layered architecture of specialized components:

```mermaid
graph TB
    subgraph "User Interfaces"
        UI["tabs/inference/inference.py<br/>inference_tab()"]
        TTS_UI["tabs/tts/tts.py<br/>tts_tab()"]
        CLI["core.py<br/>parse_arguments()"]
    end
    
    subgraph "Core Orchestration"
        IMPORT_VC["core.py<br/>import_voice_converter()"]
        RUN_INFER["core.py<br/>run_infer_script()"]
        RUN_BATCH["core.py<br/>run_batch_infer_script()"]
        RUN_TTS["core.py<br/>run_tts_script()"]
    end
    
    subgraph "VoiceConverter Engine"
        VC_CLASS["VoiceConverter<br/>rvc/infer/infer.py"]
        CONVERT_AUDIO["convert_audio()"]
        CONVERT_BATCH["convert_audio_batch()"]
        GET_VC["get_vc()"]
    end
    
    subgraph "Pipeline Processing"
        PIPELINE_CLASS["Pipeline<br/>rvc/infer/pipeline.py"]
        PIPELINE_METHOD["pipeline()"]
        GET_F0["get_f0()"]
        VOICE_CONV["voice_conversion()"]
    end
    
    subgraph "Model Components"
        LOAD_MODEL["load_model()"]
        SETUP_NETWORK["setup_network()"]
        LOAD_HUBERT["load_hubert()"]
        SYNTHESIZER["Synthesizer<br/>rvc/lib/algorithm/synthesizers"]
    end
    
    subgraph "F0 Predictors"
        CREPE_CLASS["CREPE<br/>rvc/lib/predictors/f0.py"]
        RMVPE_CLASS["RMVPE<br/>rvc/lib/predictors/f0.py"]
        FCPE_CLASS["FCPE<br/>rvc/lib/predictors/f0.py"]
    end
    
    UI --> RUN_INFER
    TTS_UI --> RUN_TTS
    CLI --> RUN_INFER
    CLI --> RUN_BATCH
    
    RUN_INFER --> IMPORT_VC
    RUN_BATCH --> IMPORT_VC
    RUN_TTS --> IMPORT_VC
    IMPORT_VC --> VC_CLASS
    
    VC_CLASS --> CONVERT_AUDIO
    VC_CLASS --> CONVERT_BATCH
    VC_CLASS --> GET_VC
    
    GET_VC --> LOAD_MODEL
    GET_VC --> SETUP_NETWORK
    GET_VC --> LOAD_HUBERT
    
    CONVERT_AUDIO --> PIPELINE_CLASS
    PIPELINE_CLASS --> PIPELINE_METHOD
    PIPELINE_METHOD --> GET_F0
    PIPELINE_METHOD --> VOICE_CONV
    
    GET_F0 --> CREPE_CLASS
    GET_F0 --> RMVPE_CLASS
    GET_F0 --> FCPE_CLASS
    
    SETUP_NETWORK --> SYNTHESIZER
    VOICE_CONV --> SYNTHESIZER
```

**Sources:** [rvc/infer/infer.py:40-62](), [rvc/infer/pipeline.py:165-171](), [tabs/inference/inference.py:13-16](), [rvc/lib/predictors/f0.py:10-89]()

## Core Components

### VoiceConverter Class
The `VoiceConverter` class in [rvc/infer/infer.py:40-62]() serves as the primary entry point for inference. It manages the lifecycle of the `Synthesizer` network and the `HuBERT` embedder. For a deep dive into how these models are cached and swapped, see [Model Loading and Management](#5.2).

### Pipeline Class
The `Pipeline` class in [rvc/infer/pipeline.py:165-171]() contains the logic for the actual conversion process. It coordinates feature extraction, F0 estimation, and the generator forward pass. Detailed execution steps are documented in [Voice Conversion Process](#5.1).

### F0 Predictors
Pitch extraction is handled by specialized classes in [rvc/lib/predictors/f0.py]().
- **RMVPE**: A robust, default predictor [rvc/lib/predictors/f0.py:10-23]().
- **CREPE**: High-accuracy pitch tracking [rvc/lib/predictors/f0.py:25-57]().
- **FCPE**: Fast, low-latency predictor [rvc/lib/predictors/f0.py:59-89]().

For more information on pitch quantization and autotune, see [F0 Prediction and Audio Processing](#5.3).

## Inference Workflows

### Conversion Lifecycle
The system follows a linear progression from audio ingestion to final output. This includes optional pre-processing (like noise reduction) and mandatory feature extraction.

```mermaid
sequenceDiagram
    participant UI as Inference Tab
    participant VC as VoiceConverter
    participant PL as Pipeline
    participant SYN as Synthesizer
    
    UI->>VC: convert_audio(params)
    VC->>VC: load_hubert()
    VC->>VC: get_vc()
    VC->>PL: pipeline(audio)
    PL->>PL: get_f0()
    PL->>PL: voice_conversion()
    PL->>SYN: net_g.infer()
    SYN-->>PL: raw_audio
    PL-->>VC: converted_audio
    VC->>VC: post_process_audio()
    VC-->>UI: output_path
```

**Sources:** [rvc/infer/infer.py:193-348](), [rvc/infer/pipeline.py:301-384]()

### TTS Integration
Applio integrates with `edge-tts` to provide text-to-speech capabilities. The resulting audio is automatically routed through the RVC inference pipeline to apply a custom voice model.
- **Voice Selection:** Users can choose from a variety of voices defined in `tts_voices.json` [tabs/tts/tts.py:31-37]().
- **Workflow:** Text is synthesized to a temporary file, which is then passed to `VoiceConverter.convert_audio()` [tabs/tts/tts.py:157-168]().

## Audio Processing & Post-Processing

### Fundamental Frequency (F0)
The system adjusts pitch using `Autotune` and `proposed_pitch` logic. The `Autotune` class snaps frequencies to the nearest musical note based on a reference frequency dictionary [rvc/infer/pipeline.py:85-162]().

### Pedalboard Chain
After conversion, the audio can be enhanced using a chain of effects in `post_process_audio` [rvc/infer/infer.py:129-192](). This includes:
- **Dynamics:** Limiter, Compressor, Gain.
- **Modulation:** Chorus, Distortion, Bitcrush.
- **Space:** Reverb, Delay.

For details on effect parameters, see [Post-processing Effects](#5.4).

### Format Management
The system handles conversion between various audio formats (WAV, MP3, FLAC, etc.) and ensures sample rate consistency using `librosa` and `soxr` [rvc/infer/infer.py:94-128]().

**Sources:** [rvc/infer/infer.py:76-92](), [rvc/infer/pipeline.py:35-82](), [tabs/inference/inference.py:38-52]()

---

