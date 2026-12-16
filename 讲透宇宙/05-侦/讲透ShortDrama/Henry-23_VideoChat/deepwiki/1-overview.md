<!-- source: DeepWiki mcp.deepwiki.com · repo Henry-23/VideoChat · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/README_en.md

</details>



This document provides an introduction to the VideoChat repository, a digital human conversation system that enables real-time voice interactions with animated avatars. The system supports both cascaded (ASR-LLM-TTS-THG) and end-to-end (MLLM-THG) processing pipelines for generating responsive digital humans.

For detailed setup and deployment instructions, see [Setup and Deployment](#5). For information about customizing the digital human's appearance and voice, see [Customization](#6).

## Purpose and Features

VideoChat is a comprehensive framework that creates interactive digital humans with the following capabilities:

- Real-time voice conversations with animated digital avatars
- Text-based chat with animated responses
- Customizable avatar appearances and voices
- Voice cloning capabilities
- Low-latency response generation (as low as 3 seconds)
- Flexible deployment options (local inference and API-based services)

## System Architecture

### High-Level System Architecture Diagram
```mermaid
graph TD
    User(["User"]) <--> GradioUI["app.py: Gradio Web Interface"]
    
    subgraph "Processing Pipelines"
        CascadedPL["src/pipeline_llm.py: Cascaded Pipeline"]
        E2EPL["src/pipeline_mllm.py: End-to-End Pipeline"]
    end
    
    subgraph "Core Components"
        ASR["FunASR Speech Recognition"]
        LLM["src/llm.py: Qwen LLM"]
        TTS["src/tts.py: Text-to-Speech"]
        THG["src/thg.py: MuseTalk THG"]
        MLLM["src/glm.py: GLM-4-Voice"]
    end
    
    GradioUI --> CascadedPL
    GradioUI --> E2EPL
    
    CascadedPL --> ASR
    ASR --> LLM
    LLM --> TTS
    TTS --> THG
    
    E2EPL --> MLLM
    MLLM --> THG
    
    THG --> GradioUI
```

Sources: [README.md:22-27]()

The system integrates the following core technologies:

- **ASR (Automatic Speech Recognition)**: [FunASR](https://github.com/modelscope/FunASR) for converting user speech to text
- **LLM (Large Language Model)**: [Qwen](https://github.com/QwenLM/Qwen) for text processing and response generation
- **MLLM (Multimodal LLM)**: [GLM-4-Voice](https://github.com/THUDM/GLM-4-Voice) for end-to-end speech processing
- **TTS (Text-to-Speech)**: Multiple options including [GPT-SoVITS](https://github.com/RVC-Boss/GPT-SoVITS), [CosyVoice](https://github.com/FunAudioLLM/CosyVoice), and [edge-tts](https://github.com/rany2/edge-tts)
- **THG (Talking Head Generation)**: [MuseTalk](https://github.com/TMElyralab/MuseTalk) for creating realistic facial animations

## Processing Pipelines

VideoChat offers two distinct processing pipelines, each with different characteristics and requirements.

### Cascaded Pipeline (ASR-LLM-TTS-THG)

The cascaded pipeline processes user input through separate modular components:

### Cascaded Pipeline Data Flow Diagram
```mermaid
sequenceDiagram
    actor User
    participant UI as "app.py (Gradio UI)"
    participant Pipeline as "src/pipeline_llm.py"
    participant ASR as "FunASR"
    participant LLM as "src/llm.py (Qwen)"
    participant TTS as "src/tts.py"
    participant THG as "src/thg.py (MuseTalk)"
    
    User->>UI: Voice/Text Input
    UI->>Pipeline: Process Input
    
    alt Voice Input
        Pipeline->>ASR: Process Audio
        ASR->>Pipeline: Transcribed Text
    end
    
    Pipeline->>LLM: Send Text for Processing
    LLM->>Pipeline: Generated Response
    Pipeline->>TTS: Generate Speech
    TTS->>Pipeline: Audio Output
    Pipeline->>THG: Generate Animation
    THG->>Pipeline: Video Frames
    Pipeline->>UI: Streaming Video Output
    UI->>User: Display Digital Human
```

Sources: [README.md:32]()

The cascaded pipeline offers:
- Lower GPU memory requirements (~8GB)
- Faster first-package latency (~3 seconds)
- Greater flexibility in component selection
- Interchangeable TTS and LLM implementations

For detailed information about this pipeline, see [Cascaded Pipeline (ASR-LLM-TTS-THG)](#2.1).

### End-to-End Pipeline (MLLM-THG)

The end-to-end pipeline uses GLM-4-Voice to directly process speech and generate responses:

### End-to-End Pipeline Data Flow Diagram
```mermaid
sequenceDiagram
    actor User
    participant UI as "app.py (Gradio UI)"
    participant Pipeline as "src/pipeline_mllm.py" 
    participant MLLM as "src/glm.py (GLM-4-Voice)"
    participant THG as "src/thg.py (MuseTalk)"
    
    User->>UI: Voice Input
    UI->>Pipeline: Process Input
    Pipeline->>MLLM: Process Audio
    MLLM->>Pipeline: Generated Audio
    Pipeline->>THG: Generate Animation
    THG->>Pipeline: Video Frames
    Pipeline->>UI: Streaming Video Output
    UI->>User: Display Digital Human
```

Sources: [README.md:34]()

The end-to-end pipeline offers:
- Simpler architecture with fewer components
- End-to-end speech processing
- Higher GPU memory requirements (~20GB)
- Longer first-package latency (~7 seconds)

For detailed information about this pipeline, see [End-to-End Pipeline (MLLM-THG)](#2.2).

## Code Structure

The codebase is organized into modular components that interact through well-defined interfaces:

### Code Entity Relationships Diagram
```mermaid
graph TD
    App["app.py (Main Application)"] --> PipelineLLM["src/pipeline_llm.py (Cascaded Pipeline)"]
    App --> PipelineMLLM["src/pipeline_mllm.py (End-to-End Pipeline)"]
    
    PipelineLLM --> LLMModule["src/llm.py (LLM Module)"]
    PipelineLLM --> TTSModule["src/tts.py (TTS Module)"]
    PipelineLLM --> THGModule["src/thg.py (THG Module)"]
    
    PipelineMLLM --> GLMModule["src/glm.py (GLM-4-Voice Module)"]
    PipelineMLLM --> THGModule
    
    LLMModule --> QwenClass["Qwen Class (Local Inference)"]
    LLMModule --> QwenAPIClass["Qwen_API Class (API Calls)"]
    
    TTSModule --> GPTSoVITSClass["GPT_SoVits_TTS Class (Local Inference)"]
    TTSModule --> CosyVoiceClass["CosyVoice_API Class (API Calls)"]
    TTSModule --> EdgeTTSClass["Edge_TTS Class (Browser TTS)"]
    
    THGModule --> MuseTalkClass["Muse_Talk Class (THG Engine)"]
    
    GLMModule --> GLM4VoiceClass["GLM_4_voice Class (MLLM Engine)"]
```

Sources: [README.md:107-122]()

## Multi-Threading Architecture

To ensure responsive performance, the cascaded pipeline implements a multi-threading architecture:

### Multi-Threading Architecture Diagram
```mermaid
graph TD
    subgraph "Main Thread"
        ASR["ASR Processing"]
        LLM["LLM Inference"]
    end
    
    subgraph "Worker Threads"
        TTS_Thread["TTS Worker Thread"]
        THG_Thread["THG Worker Thread"]
        FFMPEG_Thread["FFMPEG Worker Thread"]
    end
    
    ASR --> TranscribedText["Transcribed Text"]
    TranscribedText --> LLM
    
    LLM --> LLMQueue["LLM Output Queue"]
    LLMQueue --> TTS_Thread
    
    TTS_Thread --> TTSQueue["TTS Output Queue"]
    TTSQueue --> THG_Thread
    
    THG_Thread --> THGQueue["THG Output Queue"]
    THGQueue --> FFMPEG_Thread
    
    FFMPEG_Thread --> VideoQueue["Video Output Queue"]
    VideoQueue --> UI["Gradio UI (app.py)"]
```

Sources: [README.md]()

This architecture enables parallel processing with each component passing data to the next through queues, reducing end-to-end latency and providing a smoother user experience.

## System Requirements and Performance

The VideoChat system has specific hardware and software requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Ubuntu 22.04 |
| Python | Version 3.10 |
| CUDA | Version 12.2 |
| PyTorch | Version 2.3.0 |
| GPU Memory (Cascaded Pipeline) | ~8GB |
| GPU Memory (End-to-End Pipeline) | ~20GB |

Sources: [README.md:41-47](), [docs/README_en.md:35-38]()

Performance characteristics of both pipelines:

| Characteristic | Cascaded Pipeline (ASR-LLM-TTS-THG) | End-to-End Pipeline (MLLM-THG) |
|----------------|-------------------------------------|--------------------------------|
| First-package Latency | ~3 seconds | ~7 seconds |
| GPU Memory Requirement | ~8GB | ~20GB |
| Architecture Complexity | Higher (multiple components) | Lower (fewer components) |
| Customization Flexibility | Higher (interchangeable components) | Lower (fixed components) |
| Voice Cloning Support | Yes (via GPT-SoVITS) | Limited |

Sources: [README.md:31-36](), [docs/README_en.md:26-29]()

## Customization Features

VideoChat provides extensive customization options:

### Avatar Customization
- Add custom avatar videos to `/data/video/`
- Configure the avatar in `src/thg.py` by updating the `avatar_list` in the `Muse_Talk` class
- Add the avatar name to the Gradio UI in `app.py`

Sources: [README.md:130-133](), [docs/README_en.md:119-122]()

### Voice Customization
- Use built-in voice cloning with GPT-SoVITS
- Add reference audio files (3-10s) to `/data/audio/`
- Configure the voice in `app.py` by updating the `avatar_voice` list

Sources: [README.md:135-139](), [docs/README_en.md:124-128]()

## Configuration Options

### LLM Configuration
- Use DashScope API key for cloud inference [README.md:98-105]()
- Use local Qwen model for inference [README.md:110]()
- Use vLLM for accelerated inference [README.md:111-120]()

### TTS Configuration  
- GPT-SoVITS for voice cloning [README.md:135-139]()
- CosyVoice API for cloud-based TTS [README.md:99]()
- Edge-TTS for browser-based free TTS [README.md:122]()

## Summary

VideoChat is a versatile digital human conversation system that offers two main processing pipelines:

1. The cascaded pipeline (ASR-LLM-TTS-THG) provides greater flexibility, lower resource requirements, and faster response times.
2. The end-to-end pipeline (MLLM-THG) offers simpler architecture but requires more computational resources.

Both pipelines support customizable avatars and voices, enabling developers to create personalized digital human experiences. The system is designed for real-time interaction with optimized multi-threading to minimize latency.

Sources: [README.md:1-2](), [docs/README_en.md:1-2]()

---

