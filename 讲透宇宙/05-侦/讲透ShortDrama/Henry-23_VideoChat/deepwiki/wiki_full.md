# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app.py
- docs/README_en.md

</details>



## Purpose and Scope

This document describes the high-level architecture of the VideoChat system, detailing how its components interact to create an interactive digital human conversation experience. It covers the two main processing pipelines, their integration patterns, threading model, and performance characteristics.

For information about individual components like TTS or LLM, see [Core Components](#3). For setup and installation, refer to [Setup and Deployment](#5).

## High-Level System Overview

VideoChat implements a digital human conversation system with two distinct processing pathways:

1. **Cascaded Pipeline**: A modular chain of ASR (Automatic Speech Recognition) → LLM (Large Language Model) → TTS (Text-to-Speech) → THG (Talking Head Generation) components.

2. **End-to-End Pipeline**: A streamlined approach using GLM-4-Voice (Multimodal LLM) → THG, processing speech directly with fewer components.

Both pipelines connect to the same Gradio web interface, allowing users to interact through text or voice.

```mermaid
graph TD
    subgraph "User Interface"
        GradioUI["Gradio Web Interface<br>(app.py)"]
    end
    
    subgraph "Processing Pipelines"
        Cascade["Cascaded Pipeline<br>(src/pipeline_llm.py)"]
        E2E["End-to-End Pipeline<br>(src/pipeline_mllm.py)"]
    end
    
    subgraph "Core Components"
        ASR["ASR - FunASR"]
        LLM["LLM - Qwen<br>(src/llm.py)"]
        TTS["TTS - GPT-SoVITS/CosyVoice/edge-tts<br>(src/tts.py)"]
        THG["THG - MuseTalk<br>(src/thg.py)"]
        MLLM["MLLM - GLM-4-Voice<br>(src/glm.py)"]
    end
    
    User(["User"]) <--> GradioUI
    
    GradioUI --> Cascade
    GradioUI --> E2E
    
    Cascade --> ASR
    ASR --> LLM
    LLM --> TTS
    TTS --> THG
    
    E2E --> MLLM
    MLLM --> THG
    
    THG --> GradioUI
```

Sources: [app.py:46-47](), [README.md:22-27]()

## System Components and Implementation

The system uses a modular design pattern where components are implemented as separate Python modules and integrated through pipeline controllers:

```mermaid
graph TD
    subgraph "Entry Points"
        App["app.py<br>Main Application"]
        Server["server.py<br>Model Server"]
    end
    
    subgraph "Pipeline Controllers"
        PipelineLLM["src/pipeline_llm.py<br>Cascaded Pipeline Controller"]
        PipelineMLLM["src/pipeline_mllm.py<br>End-to-End Pipeline Controller"]
    end
    
    subgraph "Component Implementations"
        LLMModule["src/llm.py<br>LLM Classes:<br>Qwen, Qwen_API"]
        TTSModule["src/tts.py<br>TTS Classes:<br>GPT_SoVits_TTS, CosyVoice_API, Edge_TTS"]
        THGModule["src/thg.py<br>THG Class:<br>Muse_Talk"]
        GLMModule["src/glm.py<br>MLLM Class:<br>GLM_4_Voice"]
    end
    
    App --> PipelineLLM
    App --> PipelineMLLM
    App --> Server
    
    PipelineLLM --> LLMModule
    PipelineLLM --> TTSModule
    PipelineLLM --> THGModule
    
    PipelineMLLM --> GLMModule
    PipelineMLLM --> THGModule
    
    Server --> LLMModule
    Server --> TTSModule
    Server --> THGModule
    Server --> GLMModule
```

Sources: [app.py:46-47](), [app.py:209-212]()

The modular design allows for component swapping and different implementation choices:

| Component | Implementation Options | Configuration |
|-----------|------------------------|--------------|
| LLM | Local (Qwen) or API (Qwen_API) | API key or local model path |
| TTS | Local (GPT_SoVits_TTS), API (CosyVoice_API), or Edge (Edge_TTS) | Voice selection, chunk size |
| THG | MuseTalk | Avatar selection, bbox_shift parameters |
| MLLM | GLM-4-Voice | Model paths in weights directory |

Sources: [README.md:97-122](), [app.py:101-105]()

## Cascaded Pipeline Architecture

The Cascaded Pipeline (ASR-LLM-TTS-THG) implements a multi-threaded processing model for real-time response generation. This pipeline processes input in approximately 8GB of GPU memory with first-response latency of ~3s.

### Data Flow

```mermaid
sequenceDiagram
    actor User
    participant UI as "Gradio UI (app.py)"
    participant Pipeline as "LLM Pipeline (pipeline_llm.py)"
    participant ASR as "Speech Recognition (FunASR)"
    participant LLM as "Language Model (src/llm.py)"
    participant TTS as "Text-to-Speech (src/tts.py)"
    participant THG as "Talking Head Generator (src/thg.py)"
    
    User->>UI: Voice/Text Input
    UI->>Pipeline: run_pipeline() (app.py:135-137)
    
    alt Voice Input
        Pipeline->>ASR: Process Audio
        ASR->>Pipeline: Transcribed Text
    else Text Input
        Pipeline->>Pipeline: Use Text Directly
    end
    
    Pipeline->>LLM: Generate Response
    LLM->>Pipeline: Text Response
    
    Note over Pipeline: Split text into chunks
    
    loop For Each Text Chunk
        Pipeline->>TTS: Convert Chunk to Speech
        TTS->>Pipeline: Audio Segment
        Pipeline->>THG: Generate Animation
        THG->>UI: Video Segment via yield_results() (app.py:139-142)
    end
    
    UI->>User: Display Digital Human Video
```

Sources: [app.py:135-142](), [README.md:32-33]()

### Multi-Threading Architecture

The Cascaded Pipeline uses worker threads and queues to parallelize processing, enabling real-time streaming of incremental results:

```mermaid
graph TD
    subgraph "Main Thread (pipeline_llm.py:run_pipeline)"
        UserInput["Process User Input"]
        ASR["Transcribe Speech (if needed)"]
        LLM["Generate LLM Response"]
        TextSplitter["Split Response into Chunks"]
        LLMQueue["LLM Output Queue"]
    end
    
    subgraph "Worker Threads"
        TTSThread["TTS Worker Thread<br>(tts_worker)"]
        THGThread["THG Worker Thread<br>(thg_worker)"]
        FFMPEGThread["FFMPEG Worker Thread<br>(ffmpeg_worker)"]
    end
    
    subgraph "Output Queues"
        TTSQueue["TTS Output Queue"]
        THGQueue["THG Output Queue"]
        VideoQueue["Video Output Queue"]
    end
    
    UserInput --> ASR
    ASR --> LLM
    LLM --> TextSplitter
    TextSplitter --> LLMQueue
    
    LLMQueue --> TTSThread
    TTSThread --> TTSQueue
    TTSQueue --> THGThread
    THGThread --> THGQueue
    THGQueue --> FFMPEGThread
    FFMPEGThread --> VideoQueue
    
    VideoQueue --> GradioUI["yield_results (app.py:139-142)"]
```

This architecture enables:
- Simultaneous processing of different pipeline stages
- Early display of initial responses before the complete response is processed
- Efficient resource utilization across components

Sources: [app.py:135-142]()

## End-to-End Pipeline Architecture

The End-to-End Pipeline (MLLM-THG) uses GLM-4-Voice to directly process speech and generate audio responses. This pipeline requires approximately 20GB of GPU memory with first-response latency of ~7s.

```mermaid
sequenceDiagram
    actor User
    participant UI as "Gradio UI (app.py)"
    participant Pipeline as "MLLM Pipeline (pipeline_mllm.py)"
    participant MLLM as "GLM-4-Voice (src/glm.py)"
    participant THG as "Talking Head Generator (src/thg.py)"
    
    User->>UI: Voice/Text Input
    UI->>Pipeline: run_pipeline() (app.py:193-197)
    
    Pipeline->>MLLM: Process Input (Audio/Text)
    MLLM->>Pipeline: Generated Audio Response
    
    Pipeline->>THG: Generate Animation
    THG->>UI: Video Output via yield_results() (app.py:198-202)
    
    UI->>User: Display Digital Human Video
```

The simplified architecture removes intermediate processing steps but requires more powerful hardware:
- Direct processing of speech inputs
- Built-in ASR capabilities within GLM-4-Voice
- Integrated TTS generation within the model
- Single-step audio generation before visualization

Sources: [app.py:193-202](), [README.md:34-35]()

## System Initialization and Communication

The system uses a client-server architecture:

1. Server initialization:
   - `server.py` is launched as a separate process to handle model serving
   - Models are initialized and loaded into memory
   - Server exposes a port (10000) for communication

2. Client initialization:
   - `app.py` waits for server availability with `wait_for_port`
   - Gradio UI components are created and event handlers registered
   - Pipeline objects are instantiated and connected to UI elements

```mermaid
sequenceDiagram
    participant App as "app.py"
    participant Server as "server.py"
    participant Pipeline as "Pipeline Modules"
    participant UI as "Gradio UI"
    
    App->>Server: Launch subprocess (app.py:209-212)
    App->>App: wait_for_port(localhost, 10000) (app.py:215)
    Server->>Server: Initialize models
    Server-->>App: Port 10000 available
    
    App->>Pipeline: Warm up MLLM (app.py:219)
    App->>UI: Create Gradio interface (app.py:223)
    App->>App: Start FastAPI with Gradio (app.py:225)
    
    Note over App, UI: System ready for user interaction
```

Sources: [app.py:209-235]()

## Performance Characteristics and Customization

The two pipelines offer different trade-offs in performance and flexibility:

| Characteristic | Cascaded Pipeline | End-to-End Pipeline |
|----------------|-------------------|---------------------|
| GPU Memory | ~8GB | ~20GB |
| First-package Latency | ~3s | ~7s |
| Architecture | Modular chain | Integrated processing |
| Component Flexibility | Interchangeable components | Fixed MLLM component |
| Customization Options | Voice, TTS method, LLM provider | Avatar only |
| Ideal Use Case | Resource-constrained environments | Higher-end hardware |

```mermaid
graph TB
    subgraph "Customization Options"
        CustomAvatar["Avatar Customization<br>(src/thg.py:avatar_list)"]
        CustomVoice["Voice Customization<br>(GPT-SoVITS or CosyVoice)"]
        CustomLLM["LLM Options<br>(API or Local Inference)"]
        
        CustomAvatar --> VideoFile["Add Video to /data/video/"]
        CustomVoice --> RefAudio["Add Reference Audio to /data/audio/"]
        CustomLLM --> APIKey["Configure API Key<br>(app.py:26)"]
        CustomLLM --> LocalModel["Use Local Model"]
    end
```

Sources: [README.md:32-35](), [README.md:97-122](), [README.md:130-139](), [app.py:101-105]()

## Conclusion

The VideoChat system architecture provides two complementary approaches to digital human conversation:

1. The Cascaded Pipeline offers flexibility and lower resource requirements, making it suitable for more constrained environments while providing customization options.

2. The End-to-End Pipeline offers a more integrated experience with potentially higher quality at the cost of increased resource requirements.

Both pipelines share the same Talking Head Generation component and Gradio interface, providing a consistent user experience regardless of the chosen backend.

For detailed information about specific components, refer to [Core Components](#3) and their respective implementations.

Sources: [README.md:22-35](), [app.py:74-205]()

---

# Page: Cascaded Pipeline (ASR-LLM-TTS-THG)

# Cascaded Pipeline (ASR-LLM-TTS-THG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app.py
- src/pipeline_llm.py

</details>



## Purpose and Scope

The Cascaded Pipeline represents one of the two major processing paths in the VideoChat system, implementing a modular architecture that connects four specialized components to enable digital human conversations. This document details the Cascaded Pipeline's architecture, data flow, implementation details, and performance characteristics.

For information about the alternative End-to-End Pipeline using a multimodal language model, see [End-to-End Pipeline (MLLM-THG)](#2.2).

Sources: [README.md:17-18](), [README.md:31-36]()

## Architecture Overview

The Cascaded Pipeline consists of four components that process user input sequentially:

1. **ASR (Automatic Speech Recognition)** - Converts user speech to text using FunASR
2. **LLM (Large Language Model)** - Processes text and generates responses using Qwen
3. **TTS (Text-to-Speech)** - Converts text responses to speech using GPT-SoVITS, CosyVoice, or edge-tts
4. **THG (Talking Head Generation)** - Generates realistic facial animations from audio using MuseTalk

### Component Architecture Diagram

```mermaid
graph TD
    subgraph "User Interface"
        GradioUI["Gradio Web Interface"]
    end
    
    subgraph "Cascaded Pipeline Components"
        ASR["ASR (Fun_ASR)"]
        LLM["LLM (Qwen_API)"]
        TTS["TTS Module"]
        THG["THG (Muse_Talk)"]
    end
    
    subgraph "TTS Options"
        GPT_SoVits["GPT_SoVits_TTS"]
        CosyVoice["CosyVoice_API"]
        EdgeTTS["Edge-TTS"]
    end
    
    GradioUI -- "Audio/Text Input" --> ASR
    ASR -- "Transcribed Text" --> LLM
    LLM -- "Response Text Chunks" --> TTS
    TTS -- "Audio Files" --> THG
    THG -- "Video Frames" --> GradioUI
    
    TTS --> GPT_SoVits
    TTS --> CosyVoice
    TTS --> EdgeTTS
```

Sources: [src/pipeline_llm.py:30-46](), [README.md:22-27]()

## Multi-Threading Architecture

The Cascaded Pipeline uses a multi-threading architecture to process data in parallel, enabling real-time streaming of results:

```mermaid
graph TD
    subgraph "Main Thread"
        ASR["ASR Processing"]
        LLM["LLM Inference"]
        RunPipeline["run_pipeline() Method"]
        YieldResults["yield_results() Method"]
    end
    
    subgraph "Worker Threads"
        TTS_Thread["TTS Worker Thread (tts_worker)"]
        THG_Thread["THG Worker Thread (thg_worker)"]
        FFMPEG_Thread["FFMPEG Worker Thread (ffmpeg_worker)"]
    end
    
    subgraph "Queue System"
        llm_queue["llm_queue"]
        tts_queue["tts_queue"]
        thg_queue["thg_queue"]
        video_queue["video_queue"]
    end
    
    RunPipeline -- "Starts" --> ASR
    RunPipeline -- "Starts" --> LLM
    RunPipeline -- "Launches" --> TTS_Thread
    RunPipeline -- "Launches" --> THG_Thread
    RunPipeline -- "Launches" --> FFMPEG_Thread
    
    ASR --> LLM
    LLM --> llm_queue
    llm_queue --> TTS_Thread
    TTS_Thread --> tts_queue
    tts_queue --> THG_Thread
    THG_Thread --> thg_queue
    thg_queue --> FFMPEG_Thread
    FFMPEG_Thread --> video_queue
    video_queue --> YieldResults
```

Sources: [src/pipeline_llm.py:121-170](), [src/pipeline_llm.py:267-345]()

## Implementation Details

The Cascaded Pipeline is implemented in the `LLMPipeline` class within `src/pipeline_llm.py`. The class initializes all components, manages worker threads, and coordinates data flow through queues.

### Key Class Structure

```mermaid
classDiagram
    class LLMPipeline {
        +thg: Muse_Talk
        +asr: Fun_ASR
        +llm: Qwen_API
        +tts: GPT_SoVits_TTS
        +tts_api: CosyVoice_API
        +video_queue: Queue
        +llm_queue: Queue
        +tts_queue: Queue
        +thg_queue: Queue
        +chat_history: List
        +stop: Event
        +time_cost: List
        +load_voice()
        +flush_pipeline()
        +stop_pipeline()
        +run_pipeline()
        +get_time_cost()
        +yield_results()
        +tts_worker()
        +thg_worker()
        +ffmpeg_worker()
    }
```

Sources: [src/pipeline_llm.py:31-46]()

### Key Methods

| Method | Purpose |
|--------|---------|
| `load_voice()` | Initializes TTS voice based on selected parameters or reference audio |
| `run_pipeline()` | Coordinates ASR, LLM, and launches worker threads |
| `tts_worker()` | Processes text chunks from LLM and generates audio |
| `thg_worker()` | Generates facial animations from audio files |
| `ffmpeg_worker()` | Combines frames with audio into video segments |
| `yield_results()` | Streams video segments to the user interface |

Sources: [src/pipeline_llm.py:57-266]()

## Data Flow Sequence

The following sequence diagram illustrates how data flows through the Cascaded Pipeline:

```mermaid
sequenceDiagram
    actor User
    participant UI as "Gradio UI"
    participant Pipeline as "LLMPipeline"
    participant ASR as "Fun_ASR"
    participant LLM as "Qwen_API"
    participant TTS_Worker as "TTS Worker Thread"
    participant THG_Worker as "THG Worker Thread"
    participant FFMPEG_Worker as "FFMPEG Worker Thread"
    
    User->>UI: Voice/Text Input
    UI->>Pipeline: run_pipeline()
    
    activate Pipeline
    Pipeline->>ASR: Process audio input
    ASR-->>Pipeline: Transcribed text
    Pipeline->>LLM: Generate response
    
    par Parallel Processing
        LLM-->>LLM: Generate text chunk
        LLM->>+TTS_Worker: Text chunk via llm_queue
        TTS_Worker->>+THG_Worker: Audio file via tts_queue
        THG_Worker->>+FFMPEG_Worker: Video frames via thg_queue
        FFMPEG_Worker-->>Pipeline: Video segment via video_queue
        Pipeline-->>UI: Stream video segment
        UI-->>User: Display partial response
    end
    
    Pipeline-->>UI: Complete response with merged video
    UI-->>User: Display final response
    deactivate Pipeline
```

Sources: [src/pipeline_llm.py:121-170](), [src/pipeline_llm.py:191-266]()

## Worker Thread Implementation

Each worker thread in the Cascaded Pipeline continuously processes items from its input queue and places results in its output queue:

### TTS Worker

The TTS worker retrieves text chunks from the LLM queue, converts them to speech, and places the audio files in the TTS queue:

```mermaid
graph TD
    Start["Start tts_worker()"] --> Loop["While not stopped"]
    Loop -- "Get text chunk" --> Process["Generate audio with TTS"]
    Process --> PutInQueue["Put audio in tts_queue"]
    PutInQueue --> Loop
    Loop -- "Exit conditions met" --> End["End tts_worker()"]
```

Sources: [src/pipeline_llm.py:267-295]()

### THG Worker

The THG worker retrieves audio files from the TTS queue, generates facial animations, and places the results in the THG queue:

```mermaid
graph TD
    Start["Start thg_worker()"] --> WarmUp["Warm up THG module"]
    WarmUp --> Loop["While not stopped"]
    Loop -- "Get audio file" --> Process["Generate animations with MuseTalk"]
    Process --> PutInQueue["Put result in thg_queue"]
    PutInQueue --> Loop
    Loop -- "Exit conditions met" --> End["End thg_worker()"]
```

Sources: [src/pipeline_llm.py:296-321]()

### FFMPEG Worker

The FFMPEG worker retrieves frames from the THG queue, combines them with audio, and places the final video segments in the video queue:

```mermaid
graph TD
    Start["Start ffmpeg_worker()"] --> Loop["While not stopped"]
    Loop -- "Get frames and audio" --> Process["Merge frames with audio"]
    Process --> PutInQueue["Put video in video_queue"]
    PutInQueue --> Loop
    Loop -- "Exit conditions met" --> End["End ffmpeg_worker()"]
```

Sources: [src/pipeline_llm.py:323-345]()

## Performance Characteristics

The Cascaded Pipeline offers the following performance characteristics:

| Characteristic | Value | Notes |
|----------------|-------|-------|
| GPU Memory Requirement | ~8GB | Significantly lower than End-to-End Pipeline |
| First-package Latency | ~3s | Time until first video segment is displayed |
| Customization Flexibility | High | Supports multiple TTS options and voice customization |

Sources: [README.md:31-36]()

## Customization Options

The Cascaded Pipeline provides several customization options that can be configured through the Gradio interface:

### TTS Options

| TTS Module | Description | Voice Options |
|------------|-------------|---------------|
| GPT-SoVITS | Voice cloning capable TTS | Custom voice via reference audio |
| CosyVoice | API-based TTS service | Pre-defined voices (longxiaochun, longwan, etc.) |
| Edge-TTS | Browser-based TTS service | Various system voices |

### Other Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `avatar_name` | Digital human appearance (Avatar1, Avatar2, etc.) |
| `chat_mode` | Single-turn or interactive conversation |
| `chunk_size` | Minimum sentence length for processing |

Sources: [app.py:100-105](), [README.md:135-139]()

## Usage Flow

A typical usage flow of the Cascaded Pipeline involves:

1. User selects digital human appearance, TTS module, and voice in the Gradio interface
2. User inputs text or records audio
3. The pipeline processes the input through ASR (if audio)
4. The LLM generates a response in chunks
5. Each chunk is processed by TTS, THG, and FFMPEG in parallel
6. Video segments are streamed to the user interface in real-time
7. Finally, all video segments are merged into a complete response

Sources: [src/pipeline_llm.py:121-170](), [app.py:135-142]()

---

# Page: End-to-End Pipeline (MLLM-THG)

# End-to-End Pipeline (MLLM-THG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app.py
- src/glm.py
- src/pipeline_mllm.py

</details>



## Purpose and Scope

This document describes the End-to-End Pipeline in the VideoChat digital human conversation system, which uses a Multimodal Large Language Model (MLLM) directly connected to a Talking Head Generation (THG) component. Unlike the cascaded approach described in [Cascaded Pipeline (ASR-LLM-TTS-THG)](#2.1), this pipeline uses a single model (GLM-4-Voice) to directly process speech input and generate speech output, which is then visualized through the talking head generation system.

## Overview

The MLLM-THG pipeline provides a streamlined architecture for digital human conversations with reduced complexity but increased GPU memory requirements. This pipeline is particularly suitable for high-end hardware configurations where simplicity and reduced engineering complexity are priorities.

```mermaid
graph TD
    subgraph "MLLM-THG Pipeline"
        User[("User Input")] --> GradioUI["Gradio Interface"]
        GradioUI --> GLM["GLM-4-Voice Model"]
        GLM --> THG["MuseTalk THG System"]
        THG --> GradioVideo["Video Output to UI"]
        GradioVideo --> User
    end
```

Sources: [app.py:156-205](), [README.md:33-34]()

## System Requirements

The MLLM-THG pipeline has higher hardware requirements compared to the cascaded approach:

| Requirement | Specification |
| ----------- | ------------- |
| GPU Memory | ~20GB VRAM |
| First-package Latency | ~7s (on A100) |
| Model Weights | GLM-4-Voice, MuseTalk |

Sources: [README.md:32-34]()

## Architecture Components

The MLLM-THG pipeline consists of two primary components connected in sequence:

1. **GLM-4-Voice** - A multimodal large language model capable of processing both text and speech input, and generating speech output
2. **MuseTalk THG** - A talking head generation system that creates realistic facial animations synchronized with audio

```mermaid
graph TD
    subgraph "MLLMPipeline Class Structure"
        Pipeline["MLLMPipeline"]
        MLLM["GLM_4_Voice"]
        THGComponent["Muse_Talk"]
        
        Pipeline --> MLLM
        Pipeline --> THGComponent
        
        subgraph "Queues"
            MLLM_Queue["mllm_queue\nText + Audio"]
            THG_Queue["thg_queue\nAudio Path"]
            Video_Queue["video_queue\nVideo Path"]
        end
        
        Pipeline --> MLLM_Queue
        Pipeline --> THG_Queue
        Pipeline --> Video_Queue
    end
```

Sources: [src/pipeline_mllm.py:30-46](), [src/glm.py:24-38]()

## Multi-Threading Architecture

The MLLM-THG pipeline employs a multi-threading architecture to process data in parallel and improve responsiveness:

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant MLLM as "GLM-4-Voice"
    participant THG as "THG Worker Thread"
    participant FFMPEG as "FFMPEG Worker Thread"
    participant UI as "Gradio UI"
    
    Main->>THG: Start thread
    Main->>FFMPEG: Start thread
    Main->>MLLM: Process input
    
    loop Until completion
        MLLM->>Main: Generate text chunk
        MLLM->>THG: Send audio chunk
        Main->>UI: Update text response
        THG->>FFMPEG: Generate frames
        FFMPEG->>UI: Stream video chunk
    end
    
    Main->>UI: Merge final video
    Main->>UI: Display completion metrics
```

Sources: [src/pipeline_mllm.py:62-96](), [src/pipeline_mllm.py:187-216](), [src/pipeline_mllm.py:217-239]()

## Data Flow Through Components

The pipeline processes user input through several stages, passing data between components using queues:

```mermaid
graph LR
    subgraph "Input Processing"
        UserInput["User Input\n(Text/Speech)"] --> GLM["GLM_4_Voice.infer()"]
    end
    
    subgraph "Intermediate Queue Data"
        GLM --> MLLMQueue["MLLM Queue\n(Text + Audio Path)"]
        MLLMQueue --> THGWorker["THG Worker\nMuse_Talk.infer()"]
        THGWorker --> THGQueue["THG Queue\n(Audio Path)"]
        THGQueue --> FFMPEGWorker["FFMPEG Worker\nmerge_frames_with_audio()"]
        FFMPEGWorker --> VideoQueue["Video Queue\n(Video Path)"]
    end
    
    subgraph "Output Processing"
        VideoQueue --> UI["Gradio UI\n(Streaming Video)"]
        VideoQueue --> MergeVideo["merge_videos()\n(Final Combined Video)"]
    end
```

Sources: [src/pipeline_mllm.py:112-186](), [src/glm.py:72-194]()

## GLM-4-Voice Implementation

The GLM-4-Voice model serves as the core component of this pipeline, handling both input processing and response generation:

```mermaid
graph TD
    subgraph "GLM_4_Voice Class"
        Init["__init__\nInitialize model paths"]
        LoadWeights["load_weights()\nLoad model components"]
        WarmUp["warm_up()\nPerform initial inference"]
        Infer["infer()\nGenerate responses"]
        
        Init --> LoadWeights
        LoadWeights --> WarmUp
        WarmUp --> Infer
        
        subgraph "Model Components"
            Tokenizer["glm_tokenizer\nAutoTokenizer"]
            AudioDecoder["audio_decoder\nAudioDecoder"]
            WhisperModel["whisper_model\nWhisperVQEncoder"]
            FeatureExtractor["feature_extractor\nWhisperFeatureExtractor"]
        end
        
        LoadWeights --> Tokenizer
        LoadWeights --> AudioDecoder
        LoadWeights --> WhisperModel
        LoadWeights --> FeatureExtractor
    end
```

Sources: [src/glm.py:24-37](), [src/glm.py:39-60](), [src/glm.py:72-189]()

### Speech Token Processing

GLM-4-Voice processes input and generates output through token extraction and audio generation:

1. For speech input:
   - Audio is processed through the WhisperVQEncoder
   - Extracted tokens are formatted with special markers
   - System prompt guides response generation

2. For text input:
   - Text is formatted with appropriate system prompt
   - Model generates interleaved text and audio tokens

3. For output generation:
   - Tokens are sent to a model server for inference
   - Audio tokens are batched and processed
   - Text is extracted and sent alongside audio

Sources: [src/glm.py:86-105](), [src/glm.py:140-184]()

## Pipeline Execution Flow

The execution of the MLLM-THG pipeline follows these steps:

1. The pipeline is initialized in `app.py`
2. User provides input through the Gradio interface
3. The `run_pipeline` method starts worker threads and processes the input
4. GLM-4-Voice generates text and audio in chunks
5. Each chunk is processed by the THG module to create video frames
6. FFMPEG combines frames with audio to create video segments
7. Video segments are streamed to the user interface
8. After completion, segments are merged into a final video

```mermaid
flowchart TD
    Start["Pipeline Start"] --> Init["Initialize Components\nand Queues"]
    Init --> CreateThreads["Create Worker Threads\n(THG, FFMPEG)"]
    CreateThreads --> ProcessInput["Process User Input\nthrough GLM-4-Voice"]
    
    subgraph "Parallel Processing"
        ProcessInput --> |"Text + Audio"| THGProcess["THG Processing\nGenerate Frames"]
        THGProcess --> |"Frames + Audio"| FFMPEGProcess["FFMPEG Processing\nCreate Video Chunks"]
    end
    
    FFMPEGProcess --> StreamVideo["Stream Video\nto Interface"]
    StreamVideo --> CheckComplete{"Processing\nComplete?"}
    CheckComplete --> |"No"| ProcessInput
    CheckComplete --> |"Yes"| MergeVideos["Merge Video Segments"]
    MergeVideos --> End["End Pipeline"]
```

Sources: [src/pipeline_mllm.py:62-96](), [app.py:193-202]()

## Integration with Gradio UI

The MLLM-THG pipeline is integrated into the Gradio UI as a separate tab:

```mermaid
graph TD
    subgraph "Gradio Interface Components"
        TabbedInterface["Gradio TabbedInterface"]
        CascadeTab["Cascaded Pipeline Tab\n(ASR-LLM-TTS-THG)"]
        MLLMTab["MLLM-THG Pipeline Tab"]
        
        TabbedInterface --> CascadeTab
        TabbedInterface --> MLLMTab
        
        subgraph "MLLM-THG Tab Components"
            Chatbot["mgr.Chatbot\nChat History"]
            AvatarDropdown["gr.Dropdown\nAvatar Selection"]
            UserInput["mgr.MultimodalInput\nText/Audio Input"]
            VideoStream["gr.Video\nVideo Output Stream"]
        end
        
        MLLMTab --> Chatbot
        MLLMTab --> AvatarDropdown
        MLLMTab --> UserInput
        MLLMTab --> VideoStream
    end
```

Sources: [app.py:156-205]()

## Performance Characteristics

The MLLM-THG pipeline offers different performance characteristics compared to the cascaded approach:

| Characteristic | MLLM-THG | Cascaded Pipeline |
| -------------- | -------- | ----------------- |
| GPU Memory | ~20GB | ~8GB |
| First-package Latency | ~7s | ~3s |
| Architecture Complexity | Lower | Higher |
| Component Flexibility | Lower | Higher |
| End-to-end Integration | Higher | Lower |

Sources: [README.md:32-34]()

## Customization Options

The MLLM-THG pipeline supports customization of the avatar appearance:

1. Add custom video files to `/data/video/`
2. Update the `avatar_list` in `src/thg.py`
3. Add the avatar name to the dropdown in `app.py`

Unlike the cascaded pipeline, voice customization is handled internally by the GLM-4-Voice model through voice instructions rather than by switching TTS models or voices.

Sources: [README.md:130-139](), [app.py:182]()

## Limitations and Considerations

When implementing or using the MLLM-THG pipeline, consider the following:

1. Higher GPU memory requirements (~20GB) compared to the cascaded approach
2. Longer first-package latency (~7s) compared to the cascaded approach
3. Limited voice customization options compared to the modular TTS in the cascaded pipeline
4. Streaming performance may be affected by Gradio's video streaming capabilities

Sources: [README.md:32-34](), [README.md:142-146]()

## Conclusion

The MLLM-THG pipeline offers a streamlined approach to digital human conversations by using GLM-4-Voice as an end-to-end speech model connected directly to the talking head generation system. While requiring more GPU resources, it provides a simpler architecture with fewer components and integration points, making it suitable for high-end hardware setups where reduced engineering complexity is desired.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app.py
- docs/README_en.md

</details>



This document provides a detailed overview of the core components that power the VideoChat Digital Human Conversation System. These components serve as the foundational building blocks for both the cascaded pipeline (ASR-LLM-TTS-THG) and the end-to-end pipeline (MLLM-THG). For information about the overall system architecture, see [System Architecture](#2).

## Component Overview

The VideoChat system relies on several specialized components to convert user input into a responsive digital human:

```mermaid
graph TD
    subgraph "Core Components"
        ASR["ASR (FunASR)
        Speech Recognition"]
        
        LLM["LLM (Qwen)
        Text Response Generation"]
        
        TTS["TTS Module
        Text-to-Speech Synthesis"]
        
        THG["THG (MuseTalk)
        Talking Head Generation"]
        
        MLLM["MLLM (GLM-4-Voice)
        End-to-End Speech Processing"]
        
        subgraph "TTS Options"
            GPT_SOVITS["GPT-SoVITS
            Voice Cloning"]
            
            COSYVOICE["CosyVoice
            API-based TTS"]
            
            EDGE_TTS["Edge-TTS
            Browser-based TTS"]
        end
    end
    
    TTS --- GPT_SOVITS
    TTS --- COSYVOICE
    TTS --- EDGE_TTS
```

Sources: [README.md:22-27](), [docs/README_en.md:18-23]()

## Component Implementation Map

The following diagram maps the core components to their corresponding implementation files in the codebase:

```mermaid
graph TD
    subgraph "Core Component Files"
        llm_py["src/llm.py
        LLM Implementation"]
        
        tts_py["src/tts.py
        TTS Implementation"]
        
        thg_py["src/thg.py
        THG Implementation"]
        
        glm_py["src/glm.py
        GLM-4-Voice Implementation"]
    end
    
    subgraph "Pipeline Implementation"
        pipeline_llm["src/pipeline_llm.py
        Cascaded Pipeline"]
        
        pipeline_mllm["src/pipeline_mllm.py
        End-to-End Pipeline"]
    end
    
    llm_py --- pipeline_llm
    tts_py --- pipeline_llm
    thg_py --- pipeline_llm
    thg_py --- pipeline_mllm
    glm_py --- pipeline_mllm
```

Sources: [app.py:46-47]()

## Automatic Speech Recognition (ASR)

The ASR module transcribes user speech into text, serving as the first step in the cascaded pipeline. VideoChat utilizes FunASR for this purpose.

**Key Features:**
- Real-time speech-to-text conversion
- Integrated with the cascaded pipeline workflow
- Processes audio input from the Gradio UI

Sources: [README.md:23](), [docs/README_en.md:19]()

## Large Language Model (LLM)

The LLM component generates text responses based on user input. It supports both API-based and local inference modes.

**Implementation Options:**

| Class | Description | Inference Mode |
|-------|-------------|----------------|
| `Qwen` | Local inference implementation | Local with transformers library |
| `Qwen_API` | API-based implementation | Remote API or local vLLM server |

**Configuration Options:**
- API key configuration for DashScope
- Local inference with vLLM acceleration
- Chat mode selection (single-turn or interactive)

The LLM component can be configured in `app.py` by setting the DashScope API key:

```python
os.environ["DASHSCOPE_API_KEY"] = "INPUT YOUR API-KEY HERE"
```

Sources: [README.md:24](), [docs/README_en.md:20](), [README.md:98-120](), [docs/README_en.md:99-110]()

## Text-to-Speech (TTS)

The TTS module converts text responses into speech audio. VideoChat supports multiple TTS implementations to accommodate different use cases.

**Supported TTS Options:**

| Option | Description | Features |
|--------|-------------|----------|
| GPT-SoVITS | Local inference with voice cloning | Custom voice creation from reference audio |
| CosyVoice | API-based TTS service | High-quality voices via Alibaba Cloud |
| Edge-TTS | Browser-based TTS | Free alternative, no API key required |

**Voice Customization:**
- Voice cloning capabilities through GPT-SoVITS
- Reference audio upload (3-10s in length)
- Persistent voice profiles in `/data/audio`

Sources: [README.md:26](), [docs/README_en.md:22](), [README.md:121-123](), [docs/README_en.md:112-113](), [README.md:135-140](), [docs/README_en.md:124-128]()

## Talking Head Generation (THG)

The THG component animates a digital avatar using the generated speech audio. This is the final step in both pipelines and is implemented using MuseTalk.

**Key Features:**
- Real-time facial animation synchronized with audio
- Customizable avatars
- Video frame generation

**Avatar Customization:**
- Custom avatar videos can be added to `/data/video/`
- Avatar configuration in `src/thg.py` via the `avatar_list`
- `bbox_shift` parameter for adjusting animation results

Sources: [README.md:27](), [docs/README_en.md:23](), [README.md:130-134](), [docs/README_en.md:119-123]()

## GLM-4-Voice (Multimodal LLM)

GLM-4-Voice serves as the end-to-end solution, combining speech understanding and response generation in a single model. This component powers the MLLM-THG pipeline.

**Key Features:**
- Direct speech-to-speech processing
- Special capabilities like emotion control and dialect generation
- Higher GPU memory requirements (~20GB)

**Example Commands:**
- "Use a gentle voice to guide me to relax"
- "Describe how cold winter is with a northeastern accent"
- "Recite a tongue twister in a Beijing accent"

Sources: [README.md:25](), [docs/README_en.md:21](), [app.py:38-44](), [app.py:173]()

## Component Data Flow

The following diagram illustrates how data flows through the components in both pipelines:

```mermaid
sequenceDiagram
    participant UI as "Gradio UI"
    participant ASR as "ASR (FunASR)"
    participant LLM as "LLM (Qwen)"
    participant TTS as "TTS Module"
    participant THG as "THG (MuseTalk)"
    participant MLLM as "MLLM (GLM-4-Voice)"
    
    Note over UI,THG: Cascaded Pipeline Flow
    
    UI->>ASR: Audio Input
    ASR->>LLM: Transcribed Text
    LLM->>TTS: Response Text
    TTS->>THG: Synthesized Audio
    THG->>UI: Animated Video
    
    Note over UI,THG: End-to-End Pipeline Flow
    
    UI->>MLLM: Audio Input
    MLLM->>THG: Synthesized Audio Response
    THG->>UI: Animated Video
```

Sources: [app.py:135-142](), [app.py:193-202]()

## Multi-Threading Architecture

The cascaded pipeline implements a multi-threading architecture to process components in parallel for better performance:

```mermaid
graph TD
    subgraph "Main Thread"
        ASR["ASR Processing"]
        LLM["LLM Inference"]
        UI["Gradio UI"]
    end
    
    subgraph "Worker Threads"
        TTS_Thread["TTS Worker Thread"]
        THG_Thread["THG Worker Thread"]
        FFMPEG_Thread["FFMPEG Thread"]
    end
    
    UI --> ASR
    ASR --> LLM
    
    LLM --> LLM_Queue["LLM Output Queue"]
    LLM_Queue --> TTS_Thread
    
    TTS_Thread --> TTS_Queue["TTS Output Queue"]
    TTS_Queue --> THG_Thread
    
    THG_Thread --> THG_Queue["Video Frame Queue"]
    THG_Queue --> FFMPEG_Thread
    
    FFMPEG_Thread --> Video_Queue["Video Output Queue"]
    Video_Queue --> UI
```

Sources: [README.md:32](), [docs/README_en.md:27]()

## Performance Characteristics

The core components have different performance profiles depending on the pipeline:

| Characteristic | Cascaded Pipeline | End-to-End Pipeline |
|----------------|-------------------|---------------------|
| GPU Memory     | ~8GB              | ~20GB               |
| First-package Latency | ~3s        | ~7s                 |
| Flexibility    | High (modular components) | Limited (integrated model) |
| Customization  | Voice and avatar  | Avatar only         |

Sources: [README.md:31-35](), [docs/README_en.md:26-28]()

## Component Configuration

The core components can be configured through the Gradio UI in `app.py`:

```mermaid
graph TD
    subgraph "Gradio UI Configuration"
        avatar_name["avatar_name Dropdown
        Digital Human Selection"]
        
        chat_mode["chat_mode Dropdown
        Single/Interactive Mode"]
        
        chunk_size["chunk_size Slider
        Sentence Length Processing"]
        
        tts_module["tts_module Dropdown
        TTS Selection"]
        
        avatar_voice["avatar_voice Dropdown
        Voice Selection"]
        
        user_input_audio["user_input_audio
        Voice Cloning Reference"]
    end
    
    subgraph "Component Configuration"
        LLM_Config["LLM Configuration
        Chat Mode"]
        
        TTS_Config["TTS Configuration
        Module & Voice"]
        
        THG_Config["THG Configuration
        Avatar Selection"]
        
        Voice_Clone["Voice Cloning
        Reference Audio"]
    end
    
    chat_mode --> LLM_Config
    tts_module --> TTS_Config
    avatar_voice --> TTS_Config
    avatar_name --> THG_Config
    user_input_audio --> Voice_Clone
    Voice_Clone --> TTS_Config
```

Sources: [app.py:100-105](), [app.py:111](), [app.py:182]()

## Integration with UI and Pipelines

The core components integrate with the user interface through the pipeline implementations:

```mermaid
graph TD
    subgraph "User Interface"
        gradio["Gradio UI (app.py)"]
    end
    
    subgraph "Pipeline Implementations"
        pipeline_llm["llm_pipeline
        (src/pipeline_llm.py)"]
        
        pipeline_mllm["mllm_pipeline
        (src/pipeline_mllm.py)"]
    end
    
    subgraph "Core Components"
        ASR["ASR (FunASR)"]
        LLM["LLM (src/llm.py)"]
        TTS["TTS (src/tts.py)"]
        THG["THG (src/thg.py)"]
        MLLM["MLLM (src/glm.py)"]
    end
    
    gradio --> pipeline_llm
    gradio --> pipeline_mllm
    
    pipeline_llm --> ASR
    pipeline_llm --> LLM
    pipeline_llm --> TTS
    pipeline_llm --> THG
    
    pipeline_mllm --> MLLM
    pipeline_mllm --> THG
```

Sources: [app.py:46-47](), [app.py:135-142](), [app.py:193-202]()

---

# Page: Text-to-Speech (TTS)

# Text-to-Speech (TTS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/README_en.md
- src/tts.py

</details>



The Text-to-Speech (TTS) component in VideoChat converts text responses generated by the Language Model (LLM) into natural-sounding speech that is used by the Talking Head Generation (THG) module to produce the digital human's speech and expressions. For information about the entire system architecture, see [System Architecture](#2) and for how TTS fits into the cascaded pipeline, see [Cascaded Pipeline](#2.1).

## Overview

VideoChat provides three different TTS implementations that can be selected based on requirements, availability, and performance considerations:

1. **GPT-SoVITS** - A local inference model supporting voice cloning
2. **CosyVoice API** - A cloud-based TTS service from Alibaba Cloud
3. **Edge-TTS** - A lightweight TTS using Microsoft's Edge browser TTS engine

## TTS Architecture

**TTS Component Architecture**

```mermaid
graph TD
    subgraph "Pipeline System"
        Pipeline["LLM-TTS-THG Pipeline<br>src/pipeline_llm.py"]
        THG["Talking Head Generation<br>src/thg.py"]
    end
    
    subgraph "TTS Module (src/tts.py)"
        TTS_Module["TTS Interface"]
        GPT_SoVits_TTS["GPT_SoVits_TTS Class<br>(Local Inference)"]
        CosyVoice_API["CosyVoice_API Class<br>(Cloud Service)"]
        Edge_TTS["Edge_TTS Class<br>(Browser Service)"]
    end
    
    Pipeline --> TTS_Module
    TTS_Module --> THG
    
    TTS_Module --> GPT_SoVits_TTS
    TTS_Module --> CosyVoice_API
    TTS_Module --> Edge_TTS
    
    GPT_SoVits_TTS --> GPT_SoVITS_Model["GPT-SoVITS Model<br>src/GPT_SoVITS/"]
    CosyVoice_API --> DashScope["DashScope API<br>dashscope.audio.tts_v2"]
    Edge_TTS --> Microsoft["Microsoft Edge TTS<br>edge_tts library"]
```

Sources: [src/tts.py](), [README.md:22-26]()

## TTS Implementation Details

### Comparison of TTS Options

| TTS Option | Implementation | Advantages | Requirements | Voice Customization |
|------------|----------------|------------|--------------|---------------------|
| GPT-SoVITS | Local model inference | Voice cloning capability, high quality, full control | Higher GPU memory usage | Reference audio (3-10s) |
| CosyVoice API | Cloud API | No local resources needed, quick setup | API key, internet connection | Limited to available voices |
| Edge-TTS | Browser API | Simple, minimal requirements | Internet connection | Limited to predefined voices |

Sources: [README.md:15-16](), [README.md:22-26]()

### Common Interface

All TTS implementations share a common interface pattern:

**TTS Inference Flow**

```mermaid
sequenceDiagram
    participant Pipeline as "Pipeline (src/pipeline_llm.py)"
    participant TTS as "TTS Class (src/tts.py)"
    participant Storage as "Storage"
    
    Pipeline->>TTS: infer(project_path, text, index)
    Note over TTS: Processes text through selected TTS engine
    TTS->>Storage: Save audio file to project_path/audio/
    TTS->>Pipeline: Return audio file path
    Pipeline->>Pipeline: Pass audio to THG module
```

Sources: [src/tts.py:146-156](), [src/tts.py:164-179](), [src/tts.py:185-199]()

## GPT-SoVITS TTS

The `GPT_SoVits_TTS` class is the most feature-rich TTS implementation in VideoChat, supporting voice cloning and multiple languages.

### Initialization and Configuration

The `GPT_SoVits_TTS` class initializes with the following key components:

- Configuration from `tts_infer.yaml`
- Device selection (CUDA if available, otherwise CPU)
- Model paths (GPT path, SoVITS path, etc.)
- Language support and text processing methods

Sources: [src/tts.py:17-61]()

### GPT-SoVITS Inference Process

```mermaid
graph TD
    subgraph "GPT_SoVits_TTS.infer() Method"
        Start["Input: text, project_path, index"]
        CreateDir["Create audio directory"]
        Run["Run TTS pipeline on text"]
        Save["Save audio to file:<br>project_path/audio/llm_response_audio_{index}.wav"]
        Return["Return output_wav_path"]
    end
    
    Start --> CreateDir
    CreateDir --> Run
    Run --> Save
    Save --> Return
```

Sources: [src/tts.py:146-156]()

### Language Support

GPT-SoVITS supports multiple languages and language mixing options:

#### Version 1
- Chinese (`all_zh`)
- English (`en`)
- Japanese (`all_ja`)
- Chinese-English mixing (`zh`)
- Japanese-English mixing (`ja`)
- Multi-language mixing (`auto`)

#### Version 2 (Additional Languages)
- Cantonese (`all_yue`)
- Korean (`all_ko`)
- Cantonese-English mixing (`yue`)
- Korean-English mixing (`ko`)
- Multi-language mixing with Cantonese (`auto_yue`)

Sources: [src/tts.py:63-87]()

### Text Splitting Methods

Text can be split using various methods for better speech synthesis:

- No splitting (`cut0`)
- Group into four sentences (`cut1`)
- Group by 50 characters (`cut2`)
- Split by Chinese periods (`cut3`)
- Split by English periods (`cut4`)
- Split by all punctuation (`cut5`)

Sources: [src/tts.py:89-97]()

## CosyVoice API

The `CosyVoice_API` class provides a simpler interface that leverages Alibaba Cloud's DashScope service:

```python
def infer(self, project_path, text, index = 0):
    # Create directory
    audio_path = f"{project_path}/audio"
    os.makedirs(audio_path, exist_ok=True)
    output_wav_path = f"{audio_path}/llm_response_audio_{index}.wav"
    
    # API call
    audio = SpeechSynthesizer(model="cosyvoice-v1", voice=self.voice).call(text)
    
    # Save to file
    with open(output_wav_path, 'wb') as f:
        f.write(audio)
    
    return output_wav_path
```

Sources: [src/tts.py:159-179]()

## Edge-TTS

The `Edge_TTS` class uses Microsoft Edge's text-to-speech capabilities via the `edge_tts` library:

```python
def infer(self, project_path, text, index = 0):
    # Create directory
    audio_path = f"{project_path}/audio"
    os.makedirs(audio_path, exist_ok=True)
    output_wav_path = f"{audio_path}/llm_response_audio_{index}.wav"
    
    # Edge TTS call
    communicate = edge_tts.Communicate(text, self.voice)
    communicate.save(output_wav_path)
    
    return output_wav_path
```

Sources: [src/tts.py:181-199]()

## Voice Customization

VideoChat allows customizing the digital human's voice through two methods:

**Voice Customization Process**

```mermaid
graph TD
    subgraph "Permanent Voice Addition"
        RecordRef["Record reference audio (3-10s)"]
        SaveRef["Save as x.wav in /data/audio/"]
        UpdateConfig["Add voice to avatar_voice in app.py<br>Format: x (GPT-SoVits)"]
        RestartService["Restart service"]
        SelectVoice["Select voice in UI dropdown"]
    end
    
    subgraph "Temporary Voice Cloning"
        UploadRef["Upload reference audio via UI"]
        SelectGPT["Select GPT-SoVITS as TTS option"]
        StartDialog["Start conversation"]
    end
    
    RecordRef --> SaveRef
    SaveRef --> UpdateConfig
    UpdateConfig --> RestartService
    RestartService --> SelectVoice
    
    UploadRef --> SelectGPT
    SelectGPT --> StartDialog
```

Sources: [README.md:135-139](), [docs/README_en.md:125-128]()

### Voice Cloning Configuration

The GPT-SoVITS implementation includes parameters for voice cloning:

- `ref_audio_path`: Path to reference audio file
- `prompt_text`: Text that helps establish voice characteristics
- `aux_ref_audio_paths`: Additional reference audios (optional)
- Other parameters for controlling inference quality (temperature, top_k, top_p, etc.)

Sources: [src/tts.py:99-117]()

## Integration with Pipeline

In the cascaded pipeline (ASR-LLM-TTS-THG), the TTS module receives text from the LLM component and produces audio files that are then used by the THG module to generate the digital human's facial animations and speech. The TTS module is particularly important for customizing the voice characteristics of the digital human.

For more information on how TTS integrates with the entire system, see [Cascaded Pipeline](#2.1).

Sources: [README.md:30-32](), [docs/README_en.md:27-28]()

---

# Page: Language Models (LLM)

# Language Models (LLM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/README_en.md
- src/llm.py

</details>



This document describes the Language Models (LLM) component used in the VideoChat system's cascaded pipeline. The LLM is responsible for processing transcribed user speech and generating conversational responses that are then passed to the Text-to-Speech (TTS) component. For information about the end-to-end MLLM pipeline that uses GLM-4-Voice, see [GLM-4-Voice Integration](#3.4).

## Overview and Architecture

The LLM component serves as the conversational intelligence in the cascade pipeline, generating text responses based on user input. It supports two implementation approaches:

1. **Local Inference** - Using the Qwen model loaded directly on the local machine
2. **API-based Inference** - Using Alibaba Cloud's DashScope service or local vLLM server

```mermaid
flowchart TD
    subgraph "LLM Component"
        direction TB
        llmInput["Transcribed Text Input"] --> implChoice{"Implementation\nChoice"}
        
        implChoice -->|"Local Inference"| QwenLocal["Qwen Local"]
        implChoice -->|"API Inference"| QwenAPI["Qwen API"]
        
        QwenLocal --> tokenization["Tokenization"]
        tokenization --> localGeneration["Model Generation"]
        localGeneration --> streamer["Text Streamer"]
        
        QwenAPI --> apiClient["OpenAI Client"]
        apiClient --> apiRequest["API Request"]
        apiRequest -->|"DashScope or vLLM"| apiResponse["API Response Stream"]
        
        streamer --> textProcessing["Text Processing"]
        apiResponse --> textProcessing
        
        textProcessing --> chunkSplitting["Chunk Splitting"]
        chunkSplitting --> outputQueue["Response Chunks Queue"]
        
        outputQueue --> llmOutput["Text Output to TTS"]
    end
```

Sources: [src/llm.py](), [README.md:22-24](), [README.md:97-120]()

## Implementation Options

The system provides two main classes for LLM inference:

### Qwen Local

Uses HuggingFace's Transformers library to load and run the Qwen model directly on the local GPU. The default model is `Qwen/Qwen2.5-7B-Instruct`.

```mermaid
classDiagram
    class "Qwen" {
        +model: AutoModelForCausalLM
        +tokenizer: AutoTokenizer
        +__init__(model_name)
        +infer(user_input, user_messages, chat_mode)
        +infer_stream(user_input, user_messages, llm_queue, chunk_size, chat_mode)
    }
```

Sources: [src/llm.py:12-125]()

### Qwen API

Uses the OpenAI client library to connect to either:
- Alibaba Cloud's DashScope API service (default)
- A local vLLM server for accelerated inference

```mermaid
classDiagram
    class "Qwen_API" {
        +client: OpenAI
        +__init__(api_key, base_url)
        +infer(user_input, user_messages, chat_mode)
        +infer_stream(user_input, user_messages, llm_queue, chunk_size, chat_mode)
    }
```

Sources: [src/llm.py:128-224]()

## Streaming Inference Process

Both implementations support streaming inference, which is crucial for the real-time nature of the digital human conversation system. The streaming process works as follows:

```mermaid
sequenceDiagram
    participant User
    participant ASR as "ASR Component"
    participant LLM as "LLM Component"
    participant TTS as "TTS Component"
    participant Queue as "LLM Queue"
    
    User->>ASR: Voice Input
    ASR->>LLM: Transcribed Text
    Note over LLM: Initialize conversation context
    Note over LLM: Apply appropriate prompt template
    
    alt Local Inference
        LLM->>LLM: Start generation in separate thread
        LLM->>LLM: Stream tokens via TextIteratorStreamer
    else API Inference
        LLM->>LLM: Create streaming API request
        LLM->>LLM: Receive token stream from API
    end
    
    loop For each chunk of generated text
        LLM->>LLM: Accumulate tokens into buffer
        LLM->>LLM: Split at sentence boundaries
        LLM->>Queue: Put complete sentence in queue
        Queue->>TTS: Process sentence chunk
    end
    
    LLM->>Queue: Signal completion (None)
    LLM->>LLM: Update conversation history
```

Sources: [src/llm.py:57-124](), [src/llm.py:162-224]()

## Conversation Management

Both implementations manage conversation history to maintain context across multiple turns:

1. **Initialization**: System prompt is applied based on chat mode
2. **Turn Management**: User and assistant messages are tracked in a list
3. **Context Limitation**: History is limited to 10 messages to prevent context overflow

### Chat Modes

Two conversation modes are supported:

- **Single-turn dialogue**: Optimized for one-off questions with a concise, friendly response
- **Multi-turn dialogue**: Maintains conversation context with a more detailed system prompt

Sources: [src/llm.py:21-52](), [src/llm.py:136-159](), [src/prompt.txt]()

## Text Processing and Chunking

A key feature of the LLM component is its ability to process generated text in chunks for real-time response:

```mermaid
flowchart TD
    incomingTokens["Incoming Tokens"]-->buffer["Text Buffer"]
    buffer-->sentenceSplitter["Sentence Splitter\n(regex pattern)"]
    sentenceSplitter-->completeChunks["Complete Sentences"]
    sentenceSplitter-->remainingText["Remaining Text\n(back to buffer)"]
    
    completeChunks-->sentenceBuffer["Sentence Buffer"]
    sentenceBuffer-->chunkSizeCheck{"Buffer >= chunk_size\nor first package?"}
    chunkSizeCheck-->|"Yes"| queue["Add to LLM Queue"]
    chunkSizeCheck-->|"No"| continueBuffering["Continue Buffering"]
    
    queue-->ttsProcessing["To TTS Processing"]
```

Key aspects of the chunking mechanism:

1. **Sentence Boundaries**: Uses regex pattern `(?<=[,;.!?，；：。:！？》、"])` to split at natural sentence boundaries
2. **First Package Priority**: First chunk is sent immediately to reduce perceived latency
3. **Chunk Size Control**: Subsequent chunks are sent when they reach the configured chunk size
4. **Queue Integration**: Text chunks are placed in a queue for the TTS module to process

Sources: [src/llm.py:83-115](), [src/llm.py:182-215]()

## Configuration Options

### API Configuration

When using the API-based implementation, you can configure:

1. **API Key**: Set via environment variable `DASHSCOPE_API_KEY` or directly in constructor
2. **Base URL**: Default is DashScope's endpoint, but can be changed for vLLM local server:
   - DashScope API: `https://dashscope.aliyuncs.com/compatible-mode/v1`
   - Local vLLM server: `http://localhost:8000/v1`

### Model Configuration

For local inference, the model can be specified during initialization:
- Default model: `Qwen/Qwen2.5-7B-Instruct`
- Custom models can be specified by passing a different model name

### Streaming Parameters

- **Chunk Size**: Controls the minimum size of text chunks sent to the TTS module
- **Max Tokens**: Set to 512 for both implementations to limit response length

Sources: [src/llm.py:129-134](), [README.md:97-120]()

## Integration with Pipeline

The LLM component is integrated into the cascaded pipeline, sitting between ASR and TTS:

```mermaid
flowchart LR
    userInput["User Input"] --> ASR["ASR Module\n(FunASR)"]
    
    subgraph "Pipeline Components"
        ASR --> transcribedText["Transcribed Text"]
        transcribedText --> LLM["LLM Module\n(Qwen/Qwen_API)"]
        LLM --> responseChunks["Response Text Chunks"]
        responseChunks --> TTS["TTS Module"]
        TTS --> audioChunks["Audio Chunks"]
        audioChunks --> THG["THG Module\n(MuseTalk)"]
    end
    
    subgraph "Threading Model"
        mainThread["Main Thread\n(ASR + LLM)"]
        ttsThread["TTS Worker Thread"]
        thgThread["THG Worker Thread"]
        
        llmQueue["LLM Output Queue"]
        ttsQueue["TTS Output Queue"]
        
        mainThread --> llmQueue
        llmQueue --> ttsThread
        ttsThread --> ttsQueue
        ttsQueue --> thgThread
    end
    
    LLM --> llmQueue
```

Sources: [README.md:12-28]()

## Performance Considerations

1. **Memory Requirements**: The local Qwen implementation contributes to the ~8GB GPU memory requirement for the cascade pipeline
2. **Latency**: The LLM component affects the first-package latency, which is around 3 seconds for the cascade pipeline
3. **Streaming Performance**: The chunking mechanism enables real-time response generation, with the first chunk sent as soon as possible

Sources: [README.md:32-34]()

## Troubleshooting

Common issues and solutions:

1. **API Key Configuration**: Ensure the `DASHSCOPE_API_KEY` environment variable is set correctly or passed directly to the constructor
2. **vLLM Integration**: When using vLLM for acceleration, make sure the server is running and accessible via the specified base URL
3. **Model Loading Issues**: If experiencing problems with local model loading, check that model weights are downloaded completely

Sources: [README.md:97-120](), [README.md:143-146]()

---

# Page: Talking Head Generation (THG)

# Talking Head Generation (THG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/README_en.md
- src/thg.py

</details>



## Purpose and Scope

This document covers the Talking Head Generation (THG) component in the VideoChat system, which is responsible for animating digital human avatars to produce lip-synchronized videos based on speech audio. THG serves as the final stage in both the cascaded pipeline (ASR-LLM-TTS-THG) and the end-to-end pipeline (MLLM-THG), as described in [System Architecture](#2).

## Overview

The THG component implements MuseTalk technology to create realistic talking head animations. It processes audio inputs to generate appropriate facial movements, particularly focusing on lip synchronization, and blends these generated faces with reference avatar frames to produce natural-looking videos in real-time.

```mermaid
graph TD
    subgraph "THG Processing Flow"
        Audio["Audio Input"] --> AudioProc["Audio Feature Extraction"]
        AudioProc --> PosiEnc["Positional Encoding"]
        PosiEnc --> UNetModel["UNet Inference"]
        UNetModel --> VAEDec["VAE Decoding"]
        VAEDec --> Blending["Frame Blending"]
        
        AvatarFrame["Original Avatar Frame"] --> Blending
        AvatarMask["Frame Mask"] --> Blending
        
        Blending --> OutputVideo["Output Video Frames"]
    end
    
    AudioProc -.-> |"Uses whisper_feature"| WhisperModel["Whisper Model"]
    OutputVideo --> GradioUI["Gradio UI"]
```

Sources: src/thg.py

## Implementation Architecture

The THG component is implemented through the `Muse_Talk` class in the `src/thg.py` file. This class manages both the preprocessing of avatar materials and the real-time inference for generating talking head videos.

```mermaid
classDiagram
    class Muse_Talk {
        -avatar_list
        -batch_size
        -fps
        -device
        -audio_processor
        -vae
        -unet
        -pe
        -frame_list_cycle
        -coord_list_cycle
        -input_latent_list_cycle
        -mask_coords_list_cycle
        -mask_list_cycle
        +__init__(avatar_list, batch_size, fps, device)
        +preprocess()
        +prepare_material(avatar_name, bbox_shift)
        +load_material(avatar_name)
        +warm_up()
        +infer(project_path, audio_path, avatar_name)
        +process_frames(res_frame_queue, video_len, video_idx, frames_path, avatar_name)
    }
```

Sources: src/thg.py:34-252

## Avatar Preparation Process

Before inference, THG needs to preprocess avatar videos to extract all necessary information for animation. This one-time process per avatar creates the materials needed for real-time synthesis.

```mermaid
graph TD
    AvatarVideo["Avatar Video"] --> ExtractFrames["Extract Frames"]
    ExtractFrames --> DetectLandmarks["Detect Facial Landmarks"]
    DetectLandmarks --> CreateBoundingBoxes["Create Face Bounding Boxes"]
    CreateBoundingBoxes --> CropFaces["Crop Face Regions"]
    CropFaces --> CreateLatents["Generate Latent Representations"]
    CreateBoundingBoxes --> CreateMasks["Generate Blending Masks"]
    
    CreateLatents --> SaveMaterials["Save Preprocessed Materials"]
    CreateMasks --> SaveMaterials
    
    SaveMaterials --> MaterialStorage[("Material Storage:\n- frames\n- coordinates\n- latents\n- masks")]
```

Sources: src/thg.py:58-129

The avatar preparation involves several key steps:

1. **Frame Extraction**: The avatar video is converted into individual frames stored in the `full_imgs` directory
2. **Landmark Detection**: Facial landmarks are detected to precisely locate the face in each frame
3. **Bounding Box Creation**: Facial bounding boxes are created with optional adjustment via `bbox_shift` parameter
4. **Latent Generation**: Face regions are encoded into latent representations using VAE
5. **Mask Creation**: Blending masks are generated to smoothly integrate generated faces with original frames
6. **Material Storage**: All materials are saved in the `workspaces/materials/{avatar_name}` directory

## Inference Pipeline

During inference, THG processes audio to generate synchronized talking head videos:

```mermaid
graph TD
    subgraph "Audio Processing"
        Audio["Audio Input"] --> WhisperFeature["Extract Whisper Features"]
        WhisperFeature --> ChunkFeatures["Create Feature Chunks"]
    end
    
    subgraph "Frame Generation"
        ChunkFeatures --> BatchProcess["Process in Batches"]
        BatchProcess --> ApplyPE["Apply Positional Encoding"]
        ApplyPE --> UNetPredict["UNet Prediction"]
        UNetPredict --> VAEDecode["VAE Decoding"]
    end
    
    subgraph "Frame Processing Thread"
        VAEDecode -->|"Frame Queue"| GetFrame["Get Frame from Queue"]
        GetFrame --> GetAvatarData["Get Avatar Frame, Mask & Coords"]
        GetAvatarData --> BlendFrame["Blend Generated Face"]
        BlendFrame --> SaveFrame["Save Output Frame"]
    end
    
    SaveFrame --> VideoOutput["Video Output"]
```

Sources: src/thg.py:165-252

The inference pipeline consists of these major steps:

1. **Audio Feature Extraction**: The `audio_processor.audio2feat()` method extracts features from the input audio
2. **Feature Chunking**: Features are divided into chunks corresponding to video frames at the specified FPS
3. **Batch Processing**: Audio features and avatar latents are processed in batches for efficiency
4. **UNet Inference**: The UNet model predicts face movements based on audio features
5. **Parallel Processing**: Generated frames are passed to a worker thread via a queue for further processing
6. **Frame Blending**: Each generated face is blended with the corresponding avatar frame using the precomputed masks
7. **Frame Output**: The final frames are saved or streamed to the UI

## Multi-threading Architecture

THG implements multi-threading to improve performance and enable real-time streaming:

```mermaid
sequenceDiagram
    participant MT as Main Thread
    participant FQ as Frame Queue
    participant WT as Worker Thread
    
    MT->>MT: Extract audio features
    MT->>MT: Process features in batches
    loop For each batch
        MT->>MT: Apply positional encoding
        MT->>MT: Run UNet inference
        MT->>MT: Perform VAE decoding
        MT->>FQ: Put generated frame in queue
    end
    
    loop Until queue empty signal
        FQ->>WT: Get frame
        WT->>WT: Get avatar frame & mask
        WT->>WT: Blend generated face
        WT->>WT: Save or stream frame
    end
    
    MT->>FQ: Signal end of processing
    FQ->>WT: Receive end signal
    WT->>WT: Complete processing
```

Sources: src/thg.py:187-216

This multi-threading design allows the main thread to focus on compute-intensive model inference while the worker thread handles frame blending and output, creating an efficient pipeline that reduces latency.

## Configuration Parameters

The THG component can be configured with several parameters:

| Parameter | Description | Default | Impact |
|-----------|-------------|---------|--------|
| `avatar_list` | List of (name, bbox_shift) tuples for avatars | `[('Avatar1',6), ('Avatar2',6), ('Avatar3',-7)]` | Defines available avatars and their facial detection adjustments |
| `batch_size` | Frames to process in each batch | 8 | Higher values increase throughput but require more memory |
| `fps` | Frames per second of output video | 25 | Higher values create smoother animation but increase processing load |
| `device` | Processing device | "cuda" | "cuda" for GPU acceleration, "cpu" for systems without compatible GPUs |

Sources: src/thg.py:36

## Avatar Customization

The THG component supports custom avatars through the following process:

1. Add the avatar video file to `/data/video/` directory
2. Update the `avatar_list` in `src/thg.py` to include the new avatar and its `bbox_shift` value:
   ```python
   avatar_list = [('Avatar1',6), ('Avatar2',6), ('Avatar3',-7), ('YourNewAvatar', bbox_shift_value)]
   ```
3. Add the avatar name to the Gradio UI options in `app.py`
4. Restart the service and wait for the preprocessing to complete

The `bbox_shift` parameter controls the positioning of the facial bounding box and can be adjusted to achieve optimal results for different avatar videos. Positive values expand the bounding box, while negative values shrink it.

Sources: README.md:130-133

## Performance Considerations

The THG component contributes to the overall system performance metrics:

| Pipeline | GPU Memory | First-package Latency | Notes |
|----------|------------|----------------------|-------|
| Cascaded (ASR-LLM-TTS-THG) | ~8GB | ~3s | Lower latency option |
| End-to-End (MLLM-THG) | ~20GB | ~7s | Higher GPU memory requirement |

The animation quality and performance are affected by:
- The resolution and quality of the original avatar video
- The `bbox_shift` parameter adjustment for facial detection
- Batch size and other processing parameters
- Available GPU memory and computational power

Sources: README.md:31-34

## Integration with Pipelines

THG integrates with both pipeline options in the VideoChat system:

```mermaid
graph TD
    subgraph "Cascaded Pipeline"
        ASR["ASR (FunASR)"] --> LLM["LLM (Qwen)"]
        LLM --> TTS["TTS (GPT-SoVITS/CosyVoice/edge-tts)"]
        TTS -->|"Audio"| THG1["THG (MuseTalk)"]
    end
    
    subgraph "End-to-End Pipeline"
        MLLM["MLLM (GLM-4-Voice)"] -->|"Audio"| THG2["THG (MuseTalk)"]
    end
    
    THG1 --> UI1["Gradio UI"]
    THG2 --> UI2["Gradio UI"]
```

Sources: README.md:22-27

In both pipelines, THG serves as the final component that converts audio into visually synchronized talking head videos. The component interfaces are consistent, making THG compatible with both approaches.

## Troubleshooting

Common issues with the THG component include:

1. **Missing Model Weights**: Ensure all required weights are properly downloaded and placed in the correct directories following the directory structure outlined in the README
2. **CUDA Out of Memory Errors**: Reduce batch size or use a GPU with more memory
3. **Poor Lip Synchronization**: Adjust the `bbox_shift` parameter for the specific avatar to improve facial detection
4. **Preprocessing Errors**: Check that avatar videos are in a supported format and contain clear facial features

Sources: README.md:141-146

---

# Page: GLM-4-Voice Integration

# GLM-4-Voice Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/README_en.md
- src/glm.py

</details>



This document describes the GLM-4-Voice integration in the VideoChat system, which enables end-to-end audio processing in the digital human conversation pipeline. GLM-4-Voice is the multimodal language model that powers the MLLM-THG (Multimodal LLM to Talking Head Generation) pipeline. For information about the complete cascaded pipeline, see [Cascaded Pipeline (ASR-LLM-TTS-THG)](#2.1).

## 1. Overview

GLM-4-Voice is a multimodal large language model that can directly process speech input and generate speech output. In the VideoChat system, it provides an alternative to the traditional cascaded approach by combining the ASR, LLM, and TTS functionalities into a single model.

```mermaid
graph TD
    subgraph "End-to-End Pipeline (MLLM-THG)"
        direction LR
        UserInput["User Audio Input"] --> MLLM["GLM-4-Voice"]
        MLLM --> THG["Talking Head Generation<br>MuseTalk"]
        THG --> Output["Video Output"]
    end
    
    subgraph "Cascaded Pipeline (ASR-LLM-TTS-THG)"
        direction LR
        UserInputC["User Audio Input"] --> ASR["ASR<br>FunASR"]
        ASR --> LLM["LLM<br>Qwen"]
        LLM --> TTS["TTS<br>GPT-SoVITS/Edge-TTS/CosyVoice"]
        TTS --> THGC["Talking Head Generation<br>MuseTalk"]
        THGC --> OutputC["Video Output"]
    end
```

**Key Characteristics:**
- Requires approximately 20GB of GPU memory
- First-package latency of approximately 7 seconds (on a single A100 GPU)
- Provides a simpler architecture compared to the cascaded pipeline
- Handles direct speech-to-speech conversion

Sources: [README.md:25-33](), [docs/README_en.md:19-28]()

## 2. Architecture and Integration

The GLM-4-Voice model integrates into the VideoChat system as the core component of the end-to-end pipeline. It accepts audio or text input from the user interface and produces both text and audio responses, which are then passed to the Talking Head Generation (THG) component for creating the digital human's visual responses.

```mermaid
graph TD
    subgraph "System Components"
        GradioUI["Gradio UI<br>(app.py)"]
        PipelineMLLM["Pipeline_MLLM<br>(src/pipeline_mllm.py)"]
        GLM4Voice["GLM_4_Voice<br>(src/glm.py)"]
        THG["Muse_Talk<br>(src/thg.py)"]
    end
    
    GradioUI --> PipelineMLLM
    PipelineMLLM --> GLM4Voice
    GLM4Voice --> PipelineMLLM
    PipelineMLLM --> THG
    THG --> GradioUI
    
    subgraph "GLM-4-Voice Components"
        WhisperEncoder["WhisperVQEncoder<br>(Speech Tokenizer)"]
        GLMModel["GLM-4-Voice 9B<br>(Language Model)"]
        AudioDecoder["AudioDecoder<br>(Flow Inference)"]
    end
    
    GLM4Voice --> WhisperEncoder
    GLM4Voice --> GLMModel
    GLM4Voice --> AudioDecoder
```

Sources: [src/glm.py:17-18](), [src/glm.py:43-59]()

## 3. Implementation Details

### 3.1. GLM_4_Voice Class

The core implementation of GLM-4-Voice is in the `GLM_4_Voice` class in `src/glm.py`. This class handles:

1. Loading the necessary model components
2. Processing user inputs (audio or text)
3. Generating responses in both text and audio formats
4. Communicating with other components of the system

```mermaid
classDiagram
    class GLM_4_Voice {
        +flow_path: string
        +model_path: string
        +tokenizer_path: string
        +device: string
        +glm_tokenizer
        +audio_decoder
        +whisper_model
        +feature_extractor
        +load_weights()
        +warm_up()
        +infer(project_path, user_input, user_messages, mllm_queue, temperature, top_p, max_new_token)
    }
```

Sources: [src/glm.py:24-39](), [src/glm.py:72-189]()

### 3.2. Model Initialization

The GLM-4-Voice model is initialized with three main components:

1. **GLM Tokenizer & Model**: The core language model from `glm-4-voice-9b`
2. **Audio Decoder**: Converts audio tokens to waveforms using Flow and HIFT models
3. **Speech Tokenizer**: Uses Whisper for audio feature extraction and encoding

```python
# Model paths
self.flow_path = "./weights/ZhipuAI/glm-4-voice-decoder"
self.model_path = "./weights/ZhipuAI/glm-4-voice-9b"
self.tokenizer_path = "./weights/ZhipuAI/glm-4-voice-tokenizer"
```

Sources: [src/glm.py:27-29](), [src/glm.py:39-59]()

### 3.3. Inference Process

The inference process in GLM-4-Voice follows these steps:

```mermaid
sequenceDiagram
    participant UI as Gradio UI
    participant GLM as GLM_4_Voice
    participant Server as Local GLM Server
    participant Decoder as Audio Decoder
    participant Queue as MLLM Queue

    UI->>GLM: User input (audio/text)
    
    alt Audio Input
        GLM->>GLM: Extract audio tokens using Whisper
        GLM->>GLM: Format with audio token markers
    else Text Input
        GLM->>GLM: Use text directly
    end
    
    GLM->>GLM: Prepare prompt with system message and history
    GLM->>Server: Send to server for generation
    
    loop For response chunks
        Server->>GLM: Stream token IDs
        GLM->>GLM: Collect text and audio tokens
        
        alt Enough audio tokens or finalization
            GLM->>Decoder: Process audio tokens
            Decoder->>GLM: Return audio waveform
            GLM->>GLM: Save WAV file
            GLM->>GLM: Decode text tokens
            GLM->>Queue: Add (text, audio path) to queue
        end
    end
    
    GLM->>Queue: Signal completion (None, None)
    GLM->>UI: Return updated message history
```

Key points about the inference process:

1. The model communicates with a local GLM server running on port 10000
2. It processes the response in chunks, collecting audio tokens into blocks
3. Once enough audio tokens are collected (or on finalization), it generates audio output
4. Both text and audio outputs are added to a queue for processing by the THG component
5. The process continues until all tokens are processed

Sources: [src/glm.py:72-189]()

## 4. Model Components and Resources

### 4.1. Required Model Weights

To use GLM-4-Voice, three model components must be downloaded:

| Component | ModelScope Path | Local Path |
|-----------|----------------|------------|
| Tokenizer | `ZhipuAI/glm-4-voice-tokenizer` | `./weights/ZhipuAI/glm-4-voice-tokenizer` |
| Decoder | `ZhipuAI/glm-4-voice-decoder` | `./weights/ZhipuAI/glm-4-voice-decoder` |
| GLM Model | `ZhipuAI/glm-4-voice-9b` | `./weights/ZhipuAI/glm-4-voice-9b` |

These can be downloaded using ModelScope:

```python
from modelscope import snapshot_download
snapshot_download('ZhipuAI/glm-4-voice-tokenizer', cache_dir='./weights')
snapshot_download('ZhipuAI/glm-4-voice-decoder', cache_dir='./weights')
snapshot_download('ZhipuAI/glm-4-voice-9b', cache_dir='./weights')
```

Sources: [README.md:79-94](), [docs/README_en.md:78-85]()

### 4.2. System Requirements

GLM-4-Voice has higher resource requirements than the cascaded pipeline:

- **GPU Memory**: Approximately 20GB (vs. 8GB for the cascaded pipeline)
- **First-package Latency**: Approximately 7 seconds (vs. 3 seconds for the cascaded pipeline)
- **Branch Option**: For resource-constrained systems, a `cascade_only` branch is available that excludes the GLM-4-Voice functionality

Sources: [README.md:31-36](), [docs/README_en.md:26-32]()

## 5. Audio Processing and Token Management

The GLM-4-Voice model uses a specialized approach for handling audio in both input and output:

### 5.1. Audio Token Format

Audio is represented using special tokens in the format `<|audio_X|>`, where X is a token ID:

```
<|begin_of_audio|><|audio_0|><|audio_1|>...<|audio_n|><|end_of_audio|>
```

The model is prompted to generate responses with interleaved text and audio tokens:

```python
system_prompt = "User will provide you with a speech instruction. Do it step by step. First, think about the instruction and respond in a interleaved manner, with 13 text token followed by 26 audio tokens."
```

Sources: [src/glm.py:20-21](), [src/glm.py:97-104]()

### 5.2. Audio Decoding Process

The audio tokens generated by the model are processed in blocks and converted to audio waveforms:

1. Tokens are collected until a block size is reached (initially 15, then 30)
2. The `AudioDecoder` converts these tokens to audio waveforms
3. The waveforms are saved as WAV files
4. Paths to these files are added to a queue for processing by the THG component

```mermaid
graph TD
    ResponseStream["Response Token Stream"] --> CollectTokens["Collect Tokens<br>text_tokens, audio_tokens"]
    CollectTokens --> CheckBlock{"Block Complete<br>or Final?"}
    
    CheckBlock -->|"No"| ContinueCollecting["Continue Collecting"]
    CheckBlock -->|"Yes"| ProcessAudio["Process Audio Tokens<br>audio_decoder.token2wav()"]
    
    ProcessAudio --> SaveWAV["Save WAV File<br>torchaudio.save()"]
    ProcessAudio --> UpdatePrompt["Update Prompt Context<br>for Continuity"]
    
    SaveWAV --> QueueOutput["Add to MLLM Queue<br>(text, audio_path)"]
    QueueOutput --> ClearTokens["Clear Audio Tokens<br>Continue Processing"]
```

Sources: [src/glm.py:137-177]()

## 6. Integration with Other Components

### 6.1. Communication with Pipeline

The GLM-4-Voice component communicates with the rest of the system primarily through a queue system:

1. The `infer` method receives a queue object (`mllm_queue`) as a parameter
2. As audio and text are generated, they are added to this queue as tuples: `(text, audio_path)`
3. When processing is complete, a termination signal `(None, None)` is added to the queue
4. The pipeline component listens to this queue and passes the outputs to the THG component

Sources: [src/glm.py:169](), [src/glm.py:186]()

### 6.2. Text and Audio Synchronization

A key feature of GLM-4-Voice is the synchronization of text and audio outputs:

1. The model generates interleaved text and audio tokens
2. These are processed together to maintain alignment between spoken and displayed content
3. Partial outputs are made available as they are generated, enabling real-time streaming
4. This approach allows for a more natural conversational experience with the digital human

Sources: [src/glm.py:163-169]()

## 7. System Integration Diagram

The following diagram illustrates how GLM-4-Voice fits into the overall VideoChat system architecture:

```mermaid
graph TD
    subgraph "User Interface Layer"
        GradioUI["Gradio Web Interface<br>(app.py)"]
    end
    
    subgraph "Pipeline Layer"
        PipelineMLLM["MLLM-THG Pipeline<br>(pipeline_mllm.py)"]
        PipelineLLM["ASR-LLM-TTS-THG Pipeline<br>(pipeline_llm.py)"]
    end
    
    subgraph "Core Components Layer"
        GLM4Voice["GLM_4_Voice<br>(src/glm.py)"]
        ASR["ASR<br>(FunASR)"]
        LLM["LLM<br>(Qwen)"]
        TTS["TTS<br>(GPT-SoVITS/Edge-TTS/CosyVoice)"]
        THG["THG<br>(Muse_Talk)"]
    end
    
    User(["User"]) <--> GradioUI
    
    GradioUI --> PipelineMLLM
    GradioUI --> PipelineLLM
    
    PipelineMLLM --> GLM4Voice
    GLM4Voice --> PipelineMLLM
    
    PipelineLLM --> ASR
    ASR --> LLM
    LLM --> TTS
    
    PipelineMLLM --> THG
    PipelineLLM --> THG
    
    THG --> GradioUI
```

Sources: [README.md:13-19](), [docs/README_en.md:18-23]()

## 8. Potential Future Improvements

The README indicates some planned improvements for the GLM-4-Voice integration:

1. **vLLM Integration**: Adding vLLM inference acceleration for better performance
2. **Architecture Enhancements**: Further optimizations to reduce latency and memory requirements

Sources: [README.md:14-20]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app.py
- docs/README_en.md

</details>



This page documents the web-based user interface of the VideoChat system. It covers the interface components, interaction patterns, and configuration options available to users for communicating with digital humans. For information about the underlying pipeline architecture, see [System Architecture](#2), and for customization options, see [Customization](#6).

## Overview

The VideoChat system provides a Gradio-based web interface that allows users to interact with digital humans through two distinct processing pipelines. The interface is implemented as a tabbed interface in [app.py:204-205](), with each tab representing a different pipeline.

```mermaid
graph TD
    subgraph "GradioUI"
        TabbedInterface["gr.TabbedInterface"]
        CascadeTab["cascade_demo (ASR-LLM-TTS-THG)"]
        MLLMTab["mllm_demo (MLLM-THG)"]
    end
    
    TabbedInterface --> CascadeTab
    TabbedInterface --> MLLMTab
    
    subgraph "CommonComponents"
        ChatHistory["user_chatbot (Chat History)"]
        AvatarSelector["avatar_name (Avatar Selection)"]
        InputField["user_input (Multimodal Input)"]
        VideoStream["video_stream (Video Output)"]
    end
    
    subgraph "CascadePipelineComponents"
        ChatMode["chat_mode (Single/Interactive)"]
        ChunkSize["chunk_size (Sentence Length)"]
        TTSModule["tts_module (TTS Selection)"]
        VoiceType["avatar_voice (Voice Selection)"]
        VoiceCloning["user_input_audio (Voice Cloning)"]
        StopButton["stop_button (Stop Generation)"]
    end
    
    CascadeTab --> CommonComponents
    CascadeTab --> CascadePipelineComponents
    MLLMTab --> CommonComponents
```

Sources: [app.py:73-205]()

## Interface Components

The interface consists of two main tabs, each with specific components tailored to their respective pipelines.

### Common Components

Both pipeline interfaces include these fundamental components:

| Component | Type | Description |
|-----------|------|-------------|
| Chat History | `mgr.Chatbot` | Displays conversation history between user and digital human |
| Avatar Selection | `gr.Dropdown` | Allows selection of different digital human appearances |
| Input Field | `mgr.MultimodalInput` | Text input with microphone support for voice input |
| Video Stream | `gr.Video` | Displays the animated digital human response |

Sources: [app.py:90-97](), [app.py:101-102](), [app.py:107](), [app.py:110](), [app.py:171-178](), [app.py:182](), [app.py:185](), [app.py:188]()

### Cascaded Pipeline Interface

The cascaded pipeline interface (ASR-LLM-TTS-THG) provides more granular control with additional configuration options:

| Component | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| Chat Mode | `gr.Dropdown` | Conversation mode (single-turn or interactive) | "单轮对话 (一次性回答问题)" |
| Chunk Size | `gr.Slider` | Minimum sentence length processed at once (0-30) | 5 |
| TTS Module | `gr.Dropdown` | Text-to-speech engine selection | "CosyVoice" |
| Voice Selection | `gr.Dropdown` | Voice options for the selected TTS | "longwan (CosyVoice)" |
| Voice Cloning | `gr.Audio` | Audio upload/recording for voice cloning | None |
| Stop Button | `gr.Button` | Halts current generation process | N/A |

The interface layout is divided into two columns: the left column (scale 2) contains the chat history and configuration options, while the right column (scale 1) shows the video stream and voice cloning controls.

Sources: [app.py:88-113](), [app.py:102-105]()

### End-to-End Pipeline Interface

The end-to-end pipeline (MLLM-THG) offers a simpler interface with fewer options:

| Component | Type | Description |
|-----------|------|-------------|
| Chat History | `mgr.Chatbot` | Displays conversation with enhanced capabilities description |
| Avatar Selection | `gr.Dropdown` | Digital human appearance options |
| Input Field | `mgr.MultimodalInput` | Text/voice input |
| Video Stream | `gr.Video` | Digital human animation |

This interface uses the same two-column layout but with fewer controls, focusing on simplicity.

Sources: [app.py:156-202]()

## User Interaction Flow

The following diagram illustrates how users interact with the VideoChat interface:

```mermaid
sequenceDiagram
    actor User
    participant UI as "Gradio Interface"
    participant Pipeline as "Selected Pipeline"
    participant State as "User State"
    
    User->>UI: Select pipeline tab
    
    alt Cascaded Pipeline
        User->>UI: Configure settings (avatar, voice, chat mode)
        opt Voice Cloning
            User->>UI: Upload/record reference audio (3-10s)
            UI->>Pipeline: llm_pipeline.load_voice()
        end
        User->>UI: Enter text or speak into microphone
        UI->>State: Store input in user_messages
        UI->>Pipeline: llm_pipeline.run_pipeline()
        activate Pipeline
        Pipeline->>State: Process input and update state
        deactivate Pipeline
        UI->>Pipeline: llm_pipeline.yield_results()
        activate Pipeline
        Pipeline-->>UI: Stream video chunks
        deactivate Pipeline
        UI-->>User: Display response in chat history
        UI-->>User: Stream video in video player
        opt Stop Generation
            User->>UI: Click stop button
            UI->>Pipeline: llm_pipeline.stop_pipeline()
        end
    else End-to-End Pipeline
        User->>UI: Select avatar
        User->>UI: Enter text or speak into microphone
        UI->>State: Store input in user_messages
        UI->>Pipeline: mllm_pipeline.run_pipeline()
        activate Pipeline
        Pipeline->>State: Process input and update state
        deactivate Pipeline
        UI->>Pipeline: mllm_pipeline.yield_results()
        activate Pipeline
        Pipeline-->>UI: Stream video chunks
        deactivate Pipeline
        UI-->>User: Display response in chat history
        UI-->>User: Stream video in video player
    end
```

Sources: [app.py:135-143](), [app.py:151-154](), [app.py:193-202]()

## Event Handlers

The UI uses several event handlers to manage user interactions and pipeline processes:

### Cascaded Pipeline Handlers

| Event | Handler Function | Triggered By | Purpose |
|-------|-----------------|--------------|---------|
| Voice Clone | `llm_pipeline.load_voice` | Recording stop or voice selection | Loads/clones voice based on reference audio |
| Submit Input | `llm_pipeline.run_pipeline` | Input submission | Processes user input through pipeline |
| Stream Results | `llm_pipeline.yield_results` | Input submission | Streams generation results to UI |
| Stop Generation | `llm_pipeline.stop_pipeline` | Stop button click | Halts current generation process |

Sources: [app.py:120-132](), [app.py:135-142](), [app.py:151-154]()

### End-to-End Pipeline Handlers

| Event | Handler Function | Triggered By | Purpose |
|-------|-----------------|--------------|---------|
| Submit Input | `mllm_pipeline.run_pipeline` | Input submission | Processes user input through GLM-4-Voice |
| Stream Results | `mllm_pipeline.yield_results` | Input submission | Streams generation results to UI |

Sources: [app.py:193-202]()

## Code to UI Component Mapping

The following diagram maps the UI components to their implementation in the codebase:

```mermaid
graph TD
    subgraph "app.py"
        create_gradio["create_gradio()"]
        cascade_demo["cascade_demo (gr.Blocks)"]
        mllm_demo["mllm_demo (gr.Blocks)"]
    end
    
    create_gradio --> cascade_demo
    create_gradio --> mllm_demo
    
    subgraph "EventHandlers"
        run_pipeline_cascade["llm_pipeline.run_pipeline()"]
        yield_results_cascade["llm_pipeline.yield_results()"]
        load_voice["llm_pipeline.load_voice()"]
        stop_pipeline["llm_pipeline.stop_pipeline()"]
        
        run_pipeline_mllm["mllm_pipeline.run_pipeline()"]
        yield_results_mllm["mllm_pipeline.yield_results()"]
    end
    
    subgraph "StateManagement"
        user_messages["user_messages (gr.State)"]
        user_processing_flag["user_processing_flag (gr.State)"]
    end
    
    subgraph "CascadeComponents"
        c_chatbot["user_chatbot (mgr.Chatbot)"]
        c_avatar["avatar_name (gr.Dropdown)"]
        c_mode["chat_mode (gr.Dropdown)"]
        c_chunk["chunk_size (gr.Slider)"]
        c_tts["tts_module (gr.Dropdown)"]
        c_voice["avatar_voice (gr.Dropdown)"]
        c_input["user_input (mgr.MultimodalInput)"]
        c_video["video_stream (gr.Video)"]
        c_audio["user_input_audio (gr.Audio)"]
        c_stop["stop_button (gr.Button)"]
    end
    
    subgraph "MLLMComponents"
        m_chatbot["user_chatbot (mgr.Chatbot)"]
        m_avatar["avatar_name (gr.Dropdown)"]
        m_input["user_input (mgr.MultimodalInput)"]
        m_video["video_stream (gr.Video)"]
    end
    
    cascade_demo --> CascadeComponents
    mllm_demo --> MLLMComponents
    
    c_input -->|"submit()"| run_pipeline_cascade
    c_input -->|"submit()"| yield_results_cascade
    c_audio -->|"stop_recording()"| load_voice
    c_voice -->|"change()"| load_voice
    c_stop -->|"click()"| stop_pipeline
    
    m_input -->|"submit()"| run_pipeline_mllm
    m_input -->|"submit()"| yield_results_mllm
```

Sources: [app.py:120-154](), [app.py:193-202]()

## Configuration and Customization Options

Users can customize their experience through various interface options:

### Avatar Selection

The interface provides three default avatars in both pipeline tabs:
- "Avatar1 (通义万相)"
- "Avatar2 (通义万相)"
- "Avatar3 (MuseV)"

To add custom avatars, see [Avatar Customization](#6.1).

Sources: [app.py:101-102](), [app.py:182]()

### Voice Selection

In the cascaded pipeline, users can select from eight voice options:
- CosyVoice options: "longxiaochun", "longwan", "longcheng", "longhua"
- GPT-SoVits options: "少女", "女性", "青年", "男性"

Users can also clone voices by uploading or recording reference audio (3-10 seconds).

To add custom voices, see [Voice Customization](#6.2).

Sources: [app.py:105](), [app.py:111]()

### Chat Mode and Processing Settings

The cascaded pipeline offers two conversation modes:
- "单轮对话 (一次性回答问题)" - Single-turn (answers questions in one go)
- "互动对话 (分多次回答问题)" - Interactive (answers in multiple parts)

The chunk size slider (0-30) controls the minimum sentence length processed at once, affecting response granularity.

Sources: [app.py:102-103]()

## Known Limitations

The UI has several known limitations:

1. **Video streaming stability**: The Gradio 5 video streaming implementation may cause stuttering or lag in the video display. This is noted in the interface with the label "基于Gradio 5，可能卡顿，可参考左侧对话框生成的完整视频."

2. **Voice cloning requirements**: Voice cloning requires audio samples between 3-10 seconds in length. Samples outside this range may not work effectively.

3. **Pipeline-specific options**: Many configuration options are only available in the cascaded pipeline, not in the end-to-end pipeline.

4. **Memory requirements**: The end-to-end pipeline requires significantly more GPU memory (~20GB) compared to the cascaded pipeline (~8GB).

Sources: [README.md:31-36](), [app.py:110](), [app.py:111](), [app.py:188]()

---

# Page: Setup and Deployment

# Setup and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/README_en.md
- requirements.txt

</details>



This document provides comprehensive instructions for setting up and deploying the VideoChat digital human conversation system. It covers hardware and software requirements, installation steps, model weight downloading, configuration options, and service deployment procedures. For information about system architecture, please see [System Architecture](#2), and for customization options, refer to [Customization](#6).

## System Requirements

The VideoChat system offers two pipeline options with different hardware requirements:

```mermaid
graph TD
    subgraph "Hardware Requirements"
        CascadePipeline["Cascaded Pipeline<br>ASR-LLM-TTS-THG"]
        EndToEndPipeline["End-to-End Pipeline<br>MLLM-THG"]
        
        CascadePipeline --> CascadeReq["~8GB GPU Memory<br>First package latency: ~3s"]
        EndToEndPipeline --> E2EReq["~20GB GPU Memory<br>First package latency: ~7s"]
        
        Branch["cascade_only branch<br>(git checkout cascade_only)"] --> CascadePipeline
    end
    
    subgraph "Software Requirements"
        OS["Ubuntu 22.04"]
        Python["Python 3.10"]
        CUDA["CUDA 12.2"]
        PyTorch["PyTorch 2.3.0"]
    end
```

Sources: [README.md:30-40](), [docs/README_en.md:25-33](), [requirements.txt:7-10]()

## Installation Process

### 1. Environment Setup

Follow these steps to set up the required environment:

```bash
# Install Git LFS for handling large files
git lfs install

# Clone the repository
git clone https://www.modelscope.cn/studios/AI-ModelScope/video_chat.git

# Create and activate conda environment
conda create -n metahuman python=3.10
conda activate metahuman

# Navigate to project directory
cd video_chat

# Install dependencies
pip install -r requirements.txt
```

Sources: [README.md:41-55](), [docs/README_en.md:34-46]()

### 2. Model Weights Download

The system requires several model weights to function properly:

```mermaid
graph TD
    subgraph "Weight Download Options"
        CreativeSpace["Option 1: Creative Space Download<br>(Recommended)"]
        Manual["Option 2: Manual Download"]
    end
    
    subgraph "Required Model Weights"
        MuseTalk["MuseTalk<br>(Talking Head Generation)"]
        GPTSoVITS["GPT-SoVITS<br>(Voice Synthesis)"]
        GLM4Voice["GLM-4-Voice<br>(End-to-End Voice Model)"]
    end
    
    Manual --> MuseTalk
    Manual --> GPTSoVITS
    Manual --> GLM4Voice
    
    CreativeSpace --> AutoDownload["Automatic download<br>with git lfs"]
    
    MuseTalk --> MuseTalkFiles["weights/dwpose<br>weights/face-parse-bisent<br>weights/musetalk<br>weights/sd-vae-ft-mse<br>weights/whisper"]
    
    GLM4Voice --> GLM4VoiceCode["Add to app.py:<br>from modelscope import snapshot_download<br>snapshot_download('ZhipuAI/glm-4-voice-tokenizer',cache_dir='./weights')<br>snapshot_download('ZhipuAI/glm-4-voice-decoder',cache_dir='./weights')<br>snapshot_download('ZhipuAI/glm-4-voice-9b',cache_dir='./weights')"]
```

Sources: [README.md:56-94](), [docs/README_en.md:48-85]()

#### 2.1 Creative Space Download (Recommended)

If you clone the repository using the command mentioned in the installation step with Git LFS installed, the model weights will be downloaded automatically.

#### 2.2 Manual Downloads

If automatic download is not working or you prefer manual installation:

##### 2.2.1 MuseTalk Weights

Download the required weights following the instructions at the [MuseTalk repository](https://github.com/TMElyralab/MuseTalk/blob/main/README.md#download-weights). The weights should be organized in the following directory structure:

```
./weights/
├── dwpose
│   └── dw-ll_ucoco_384.pth
├── face-parse-bisent
│   ├── 79999_iter.pth
│   └── resnet18-5c106cde.pth
├── musetalk
│   ├── musetalk.json
│   └── pytorch_model.bin
├── sd-vae-ft-mse
│   ├── config.json
│   └── diffusion_pytorch_model.bin
└── whisper
    └── tiny.pt
```

##### 2.2.2 GPT-SoVITS Weights

Download the required weights for GPT-SoVITS following the instructions at their [repository](https://github.com/RVC-Boss/GPT-SoVITS/blob/main/docs/cn/README.md#%E9%A2%84%E8%AE%AD%E7%BB%83%E6%A8%A1%E5%9E%8B).

##### 2.2.3 GLM-4-Voice Weights

Add the following code to `app.py` to download the GLM-4-Voice model weights:

```python
from modelscope import snapshot_download
snapshot_download('ZhipuAI/glm-4-voice-tokenizer', cache_dir='./weights')
snapshot_download('ZhipuAI/glm-4-voice-decoder', cache_dir='./weights')
snapshot_download('ZhipuAI/glm-4-voice-9b', cache_dir='./weights')
```

Sources: [README.md:87-94](), [docs/README_en.md:78-85]()

## Configuration Options

VideoChat offers several configuration options for the LLM and TTS modules, allowing you to choose between API-based or local inference.

```mermaid
graph TD
    subgraph "Configuration Options"
        API["API-Based Inference<br>(Default)"]
        Local["Local Inference"]
    end
    
    subgraph "src/llm.py Components"
        QwenAPI["Qwen_API Class<br>(API-based or vLLM)"]
        QwenLocal["Qwen Class<br>(Local inference)"]
    end
    
    subgraph "src/tts.py Components"
        CosyVoiceAPI["CosyVoice_API Class<br>(API-based)"]
        GPTSoVitsTTS["GPT_SoVits_TTS Class<br>(Local inference)"]
        EdgeTTS["Edge_TTS Class<br>(Free Microsoft service)"]
    end
    
    API --> APIKEY["Configure in app.py:<br>os.environ[\"DASHSCOPE_API_KEY\"] = \"YOUR_API_KEY\""]
    API --> QwenAPI
    API --> CosyVoiceAPI
    
    Local --> QwenLocal
    Local --> GPTSoVitsTTS
    Local --> EdgeTTS
    Local --> VLLM["vLLM Accelerated Inference<br>(Optional)"]
    
    VLLM --> VLLMSetup["Setup vLLM:<br>1. Clone and install vLLM<br>2. Deploy local endpoint<br>3. Initialize with<br>Qwen_API(api_key=\"EMPTY\",<br>base_url=\"http://localhost:8000/v1\")"]
```

Sources: [README.md:96-123](), [docs/README_en.md:87-113]()

### 3.1 API Key Configuration (Default)

By default, the system is configured to use Alibaba Cloud's DashScope platform for LLM (Qwen) and TTS (CosyVoice) services. To use these services:

1. Obtain an API key from [DashScope](https://help.aliyun.com/zh/dashscope/developer-reference/acquisition-and-configuration-of-api-key)
2. Configure the API key in `app.py` (around line 14):

```python
os.environ["DASHSCOPE_API_KEY"] = "INPUT YOUR API-KEY HERE"
```

Sources: [README.md:98-101](), [docs/README_en.md:90-94]()

### 3.2 Local Inference Configuration

If you prefer not to use API services, you can configure the system for local inference:

#### 3.2.1 LLM Module Options

The `src/llm.py` file provides two main classes:
- `Qwen`: For local inference without API
- `Qwen_API`: For API-based inference

For local inference, you have two options:

1. Use the `Qwen` class directly for local inference
2. Use vLLM to accelerate local inference:
   ```bash
   # Install vLLM
   git clone https://github.com/vllm-project/vllm.git
   cd vllm
   python use_existing_torch.py
   pip install -r requirements-build.txt
   pip install -e . --no-build-isolation
   ```
   
   Then deploy a local vLLM server and configure the LLM module to use it:
   ```python
   # Initialize with local vLLM server
   Qwen_API(api_key="EMPTY", base_url="http://localhost:8000/v1")
   ```

Sources: [README.md:107-120](), [docs/README_en.md:98-110]()

#### 3.2.2 TTS Module Options

The `src/tts.py` file provides multiple text-to-speech options:
- `GPT_SoVits_TTS`: For local voice synthesis with GPT-SoVITS
- `CosyVoice_API`: For API-based voice synthesis
- `Edge_TTS`: For free TTS using Microsoft Edge's service

If not using the API, you can use either `GPT_SoVits_TTS` for high-quality local voice synthesis or `Edge_TTS` as a lightweight alternative.

Sources: [README.md:121-122](), [docs/README_en.md:112-113]()

## Starting the Service

Once you've completed the installation, download, and configuration steps, start the service with:

```bash
python app.py
```

The application will load the necessary models and start the Gradio web interface for interaction with the digital human.

Sources: [README.md:124-128](), [docs/README_en.md:115-116]()

## Troubleshooting Common Issues

The following issues are commonly encountered during setup:

| Issue | Solution |
|-------|----------|
| Missing resources error | Download the specific missing resources as indicated in the error message |
| Video stream playback stuttering | This is a known issue with Gradio's video streaming capabilities and will be improved in future updates |
| Model loading issues | Check that all model weights are downloaded completely. Verify the directory structure matches the expected paths |

Sources: [README.md:141-146](), [docs/README_en.md:130-133]()

## Pipeline Selection Guide

```mermaid
flowchart TD
    Start["Start Setup"] --> HardwareCheck{"Available GPU Memory?"}
    
    HardwareCheck -->|"< 8GB"| LimitedHW["Consider Using<br>API Services"]
    HardwareCheck -->|"8-20GB"| MediumHW["Use Cascaded Pipeline<br>(git checkout cascade_only)"]
    HardwareCheck -->|"> 20GB"| FullHW["Use Full System<br>(Both Pipelines)"]
    
    MediumHW --> ConfigureLLM["Configure LLM<br>(Local or API)"]
    FullHW --> SelectPipeline["Configure Both Pipelines<br>(in app.py)"]
    
    ConfigureLLM --> ConfigureTTS["Configure TTS<br>(GPT-SoVITS, CosyVoice, or edge-tts)"]
    ConfigureTTS --> StartService["python app.py"]
    SelectPipeline --> StartService
    LimitedHW --> ConfigureAPI["Configure API Keys<br>in app.py"]
    ConfigureAPI --> StartService
    
    StartService --> CheckUI["Verify Gradio UI<br>is Running Correctly"]
```

For detailed information on customizing the digital human's appearance and voice, please see [Customization](#6).

Sources: [README.md:30-40](), [docs/README_en.md:25-33]()

---

# Page: Environment Requirements

# Environment Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/README_en.md
- requirements.txt

</details>



This page outlines the necessary hardware and software requirements for deploying and running the VideoChat digital human conversation system. It covers system prerequisites, package dependencies, and installation steps. For information about obtaining model weights and resources, see [Model Weights and Resources](#5.2).

## Hardware Requirements

VideoChat offers two pipeline options with different hardware requirements:

| Pipeline Type | GPU Memory | First Response Latency | Notes |
|---------------|------------|------------------------|-------|
| Cascaded Pipeline (ASR-LLM-TTS-THG) | ~8GB | ~3s | Suitable for consumer-grade GPUs |
| End-to-end Pipeline (MLLM-THG) | ~20GB | ~7s | Requires high-end GPUs (e.g., A100) |

If you don't need the end-to-end MLLM pipeline, you can use the `cascade_only` branch which has lower hardware requirements.

```mermaid
graph TD
    subgraph "Hardware Requirements by Pipeline"
        subgraph "Cascaded Pipeline"
            CP["ASR-LLM-TTS-THG"] --> CP_Req["~8GB GPU Memory<br>First package latency: ~3s"]
        end
        
        subgraph "End-to-End Pipeline"
            EP["MLLM-THG"] --> EP_Req["~20GB GPU Memory<br>First package latency: ~7s"]
        end
    end
    
    subgraph "Optimized Branch"
        LowReq["cascade_only Branch"] --> CP
    end
```

Sources: [README.md:31-36](), [docs/README_en.md:26-32]()

## Software Requirements

### Core System Requirements

| Component | Requirement |
|-----------|-------------|
| Operating System | Ubuntu 22.04 (recommended) |
| Python | 3.10 |
| CUDA | 12.2 |
| PyTorch | 2.3.0 |

### Component Architecture and Dependencies

```mermaid
graph TD
    subgraph "Components and Dependencies"
        App["app.py<br>Main Application"] --> MLLM_P["src/pipeline_mllm.py<br>MLLM Pipeline"]
        App --> LLM_P["src/pipeline_llm.py<br>Cascaded Pipeline"]
        
        MLLM_P --> GLM["src/glm.py<br>GLM-4-Voice Module"]
        MLLM_P --> THG["src/thg.py<br>Talking Head Generator"]
        
        LLM_P --> ASR["FunASR<br>(from modelscope)"]
        LLM_P --> LLM["src/llm.py<br>Language Model"]
        LLM_P --> TTS["src/tts.py<br>Text-to-Speech"]
        LLM_P --> THG
        
        subgraph "Core Dependencies"
            PyTorch["torch==2.3.0<br>torchvision==0.18.0<br>torchaudio==2.3.0"]
            Transformers["transformers==4.44.1"]
            ModelScope["modelscope==1.18.0"]
            Gradio["gradio==5.4.0"]
            FFmpeg["ffmpeg-python==0.2.0"]
            DashScope["dashscope"]
        end
        
        GLM --> PyTorch
        GLM --> Transformers
        THG --> PyTorch
        THG --> FFmpeg
        LLM --> Transformers
        LLM --> DashScope
        TTS --> PyTorch
        TTS --> DashScope
        ASR --> ModelScope
        App --> Gradio
    end
```

Sources: [requirements.txt](), [README.md:22-27](), [docs/README_en.md:18-23]()

## Dependencies Breakdown

The system requires numerous Python packages, which can be categorized as follows:

### Core Framework Dependencies
- PyTorch (2.3.0) and related libraries (torchvision, torchaudio)
- Transformers (4.44.1)
- Diffusers (0.27.2)
- Accelerate (0.28.0)

### UI and Interface
- Gradio (5.4.0)
- ModelScope Studio (0.5.2)

### ASR Dependencies
- FunASR (1.1.6)
- Faster_Whisper (1.0.3)
- OpenAI Whisper (20231117)

### TTS and Audio Processing
- SoundFile (0.12.1)
- Librosa (0.9.2)
- Edge-TTS
- DashScope (for CosyVoice API)

### Video Processing
- OpenCV Python (4.9.0.80)
- FFmpeg Python (0.2.0)
- ImageIO (2.35.1)
- MoviePy (1.0.3)

### Language Processing
- NLTK
- jieba/jieba_fast
- LangSegment (0.3.5)
- Various language-specific packages (g2p-en, pyopenjtalk, etc.)

### GLM-4-Voice Specific
- DeepSpeed (0.14.2) - Linux only
- HuggingFace Hub (0.25.2)
- Lightning (2.2.4)
- Conformer (0.3.2)

Sources: [requirements.txt]()

## Installation Process

Follow these steps to set up the environment for VideoChat:

### 1. Install Git LFS
Git LFS is required to handle large files in the repository:

```bash
git lfs install
```

### 2. Clone the Repository

```bash
git clone https://www.modelscope.cn/studios/AI-ModelScope/video_chat.git
```

For lower hardware requirements, you can switch to the `cascade_only` branch:

```bash
cd video_chat
git checkout cascade_only
```

### 3. Create and Activate Conda Environment

```bash
conda create -n metahuman python=3.10
conda activate metahuman
```

### 4. Install Dependencies

```bash
cd video_chat
pip install -r requirements.txt
```

```mermaid
flowchart TD
    A["Install Git LFS<br>git lfs install"] --> B["Clone Repository<br>git clone https://www.modelscope.cn/studios/AI-ModelScope/video_chat.git"]
    B --> C["Create Conda Environment<br>conda create -n metahuman python=3.10"]
    C --> D["Activate Environment<br>conda activate metahuman"]
    D --> E["Navigate to Project<br>cd video_chat"]
    E --> F["Install Dependencies<br>pip install -r requirements.txt"]
    E --> G["(Optional) Use Cascade-Only<br>git checkout cascade_only"]
```

Sources: [README.md:48-55](), [docs/README_en.md:39-46]()

## API Configuration (Optional)

VideoChat supports using cloud APIs for some components to reduce local hardware requirements:

### DashScope API Key Setup
If you want to use Alibaba Cloud's DashScope API for the Qwen language model and CosyVoice TTS:

1. Obtain an API key from [Alibaba Cloud DashScope](https://help.aliyun.com/zh/dashscope/developer-reference/acquisition-and-configuration-of-api-key)
2. Configure the API key in `app.py` (line 14):

```python
os.environ["DASHSCOPE_API_KEY"] = "YOUR_API_KEY_HERE"
```

### Local LLM Inference Options
If not using API, you can:
1. Use the `Qwen` class in `src/llm.py` for direct local inference
2. Set up vLLM for accelerated local inference:
   ```bash
   git clone https://github.com/vllm-project/vllm.git
   cd vllm
   python use_existing_torch.py
   pip install -r requirements-build.txt
   pip install -e . --no-build-isolation
   ```
   Then initialize with `Qwen_API(api_key="EMPTY", base_url="http://localhost:8000/v1")`

Sources: [README.md:96-122](), [docs/README_en.md:87-113]()

## System Architecture and Requirements Mapping

```mermaid
graph TD
    User(["User"]) <--> UI["Gradio UI<br>(gradio==5.4.0)"]
    
    subgraph "Cascaded Pipeline (~8GB GPU)"
        ASR["FunASR<br>(funasr==1.1.6)"] --> LLMProc["LLM<br>(Qwen/Transformers)"]
        LLMProc --> TTSProc["TTS<br>(GPT-SoVITS/edge-tts/CosyVoice)"]
        TTSProc --> THGProc["THG<br>(MuseTalk)"]
    end
    
    subgraph "End-to-End Pipeline (~20GB GPU)"
        MLLM["GLM-4-Voice<br>(transformers==4.44.1)"] --> THGProc
    end
    
    UI --> ASR
    UI --> MLLM
    THGProc --> UI
    
    subgraph "Hardware Requirements"
        CPU["OS: Ubuntu 22.04<br>Python: 3.10"] --> UI
        GPU["CUDA: 12.2<br>PyTorch: 2.3.0"] --> ASR
        GPU --> LLMProc
        GPU --> TTSProc 
        GPU --> THGProc
        GPU --> MLLM
    end
```

Sources: [README.md:22-36](), [requirements.txt]()

## Known Issues and Troubleshooting

1. **Missing Resources**: If you encounter errors about missing resources, download the specific resource mentioned in the error message.

2. **Model Loading Issues**: Check if model weights are downloaded completely. Refer to [Model Weights and Resources](#5.2) for details.

3. **CUDA Compatibility**: Ensure your CUDA drivers are compatible with CUDA 12.2 required by the system.

4. **Package Conflicts**: If you experience package conflicts during installation, consider creating a fresh conda environment.

5. **Video Stream Stuttering**: This is a known issue with Gradio's video streaming capabilities and will be resolved in future Gradio updates.

Sources: [README.md:141-146](), [docs/README_en.md:130-133]()

---

# Page: Model Weights and Resources

# Model Weights and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app.py
- docs/README_en.md

</details>



This document provides detailed information about model weights and resources required by the VideoChat system, how to obtain them, and how they are organized within the repository. It covers both the cascaded pipeline (ASR-LLM-TTS-THG) and the end-to-end pipeline (MLLM-THG).

For information about environment setup requirements, see [Environment Requirements](#5.1).

## 1. Overview of Required Model Weights

The VideoChat system requires several model weights to function properly. These are organized by component and pipeline:

```mermaid
graph TD
    subgraph "Required Model Weights"
        MuseTalk["MuseTalk (THG)<br>Required for both pipelines"]
        GPTSoVITS["GPT-SoVITS (TTS)<br>Required for cascaded pipeline"]
        GLM4Voice["GLM-4-Voice (MLLM)<br>Required for end-to-end pipeline"]
        FunASR["FunASR (ASR)<br>Required for cascaded pipeline"]
        Qwen["Qwen (LLM)<br>Required for cascaded pipeline"]
    end

    subgraph "Resource Types"
        ModelWeights["Pre-trained model weights (.pth, .bin files)"]
        ConfigFiles["Configuration files (.json)"]
        CustomResources["Custom resources<br>(Reference audio, avatar videos)"]
    end

    MuseTalk --> ModelWeights
    MuseTalk --> ConfigFiles
    GPTSoVITS --> ModelWeights
    GPTSoVITS --> ConfigFiles
    GLM4Voice --> ModelWeights
    GLM4Voice --> ConfigFiles
    FunASR --> ModelWeights
    Qwen --> ModelWeights
    Qwen --> ConfigFiles
    
    CustomResources --> GPTSoVITS
    CustomResources --> MuseTalk
```

Sources: [README.md:56-95](), [docs/README_en.md:46-85](), [app.py:42-44]()

## 2. Weight Storage Location and Directory Structure

All model weights are stored in the `./weights/` directory with specific subdirectories for each component.

### 2.1 Directory Structure

The primary structure for the required weights:

```mermaid
graph TD
    weights["./weights/"]
    
    weights --> dwpose["dwpose/"]
    weights --> face_parse["face-parse-bisent/"]
    weights --> musetalk["musetalk/"]
    weights --> sd_vae["sd-vae-ft-mse/"]
    weights --> whisper["whisper/"]
    weights --> glm4voice_tokenizer["ZhipuAI/glm-4-voice-tokenizer/"]
    weights --> glm4voice_decoder["ZhipuAI/glm-4-voice-decoder/"]
    weights --> glm4voice_9b["ZhipuAI/glm-4-voice-9b/"]
    
    dwpose --> dw_ll["dw-ll_ucoco_384.pth"]
    
    face_parse --> iter_pth["79999_iter.pth"]
    face_parse --> resnet18["resnet18-5c106cde.pth"]
    
    musetalk --> musetalk_json["musetalk.json"]
    musetalk --> pytorch_model["pytorch_model.bin"]
    
    sd_vae --> config_json["config.json"]
    sd_vae --> diffusion_model["diffusion_pytorch_model.bin"]
    
    whisper --> tiny_pt["tiny.pt"]
```

Sources: [README.md:62-82](), [docs/README_en.md:58-73]()

## 3. How to Obtain Model Weights

The VideoChat repository provides two methods to obtain the required model weights:

### 3.1 Creative Space Download (Recommended Method)

This is the simplest method as it automatically downloads all required weights when cloning the repository.

```mermaid
sequenceDiagram
    participant User
    participant Git as Git with LFS
    participant ModelScope as ModelScope Repository
    
    User->>Git: "git lfs install"
    User->>Git: "git clone https://www.modelscope.cn/studios/AI-ModelScope/video_chat.git"
    Git->>ModelScope: Request repository with LFS tracking
    ModelScope->>Git: Repository code + LFS pointers
    Git->>ModelScope: Request LFS objects (weight files)
    ModelScope->>Git: Large weight files
    Git->>User: Complete repository with all weights
```

Sources: [README.md:57-59](), [docs/README_en.md:49-52]()

### 3.2 Manual Download

For users who prefer to download weights manually or encounter issues with Git LFS:

#### 3.2.1 MuseTalk Weights

Manual download instructions are provided in the MuseTalk repository.

```mermaid
flowchart TD
    A["Access MuseTalk Repository<br>https://github.com/TMElyralab/MuseTalk"]
    B["Follow download instructions<br>in README.md#download-weights"]
    C["Place weights in ./weights/<br>according to required structure"]
    
    A --> B
    B --> C
```

Sources: [README.md:62-82](), [docs/README_en.md:55-73]()

#### 3.2.2 GPT-SoVITS Weights

Manual download instructions are provided in the GPT-SoVITS repository.

```mermaid
flowchart TD
    A["Access GPT-SoVITS Repository<br>https://github.com/RVC-Boss/GPT-SoVITS"]
    B["Follow download instructions<br>in docs/cn/README.md#预训练模型"]
    C["Place weights in appropriate directory"]
    
    A --> B
    B --> C
```

Sources: [README.md:84-85](), [docs/README_en.md:75-76]()

#### 3.2.3 GLM-4-Voice Weights

The GLM-4-Voice weights can be downloaded using ModelScope's `snapshot_download` function. This is already implemented in the `app.py` file.

```mermaid
flowchart TD
    A["Run the following code in app.py:"]
    B["from modelscope import snapshot_download<br>snapshot_download('ZhipuAI/glm-4-voice-tokenizer', cache_dir='./weights')<br>snapshot_download('ZhipuAI/glm-4-voice-decoder', cache_dir='./weights')<br>snapshot_download('ZhipuAI/glm-4-voice-9b', cache_dir='./weights')"]
    C["Weights automatically downloaded<br>to ./weights/ directory"]
    
    A --> B
    B --> C
```

Sources: [README.md:87-94](), [docs/README_en.md:78-85](), [app.py:42-44]()

## 4. Memory Requirements and Performance Considerations

Different pipelines have different GPU memory requirements and performance characteristics:

| Pipeline | Components | GPU Memory Requirement | First-package Latency |
|----------|------------|------------------------|----------------------|
| Cascaded (ASR-LLM-TTS-THG) | FunASR, Qwen, TTS, MuseTalk | ~8GB | ~3s |
| End-to-End (MLLM-THG) | GLM-4-Voice, MuseTalk | ~20GB | ~7s |

Users with limited GPU resources may choose to use only the cascaded pipeline by checking out the `cascade_only` branch:

```bash
git checkout cascade_only
```

Sources: [README.md:30-39](), [docs/README_en.md:25-32]()

## 5. Custom Resources

In addition to the model weights, the system supports custom resources for avatar appearance and voice:

### 5.1 Avatar Customization Resources

Custom avatar videos should be placed in the `/data/video/` directory. The system needs to be updated to use these videos by:

1. Adding the video file to `/data/video/`
2. Updating the `avatar_list` in the `Muse_Talk` class in `/src/thg.py`
3. Adding the avatar name to the `avatar_name` dropdown in `app.py`

```mermaid
graph TD
    subgraph "Avatar Customization Flow"
        A["Record/Create avatar video"]
        B["Add video to /data/video/"]
        C["Update avatar_list in /src/thg.py"]
        D["Add name to avatar_name in app.py"]
        E["Restart service"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: [README.md:130-134](), [docs/README_en.md:119-122]()

### 5.2 Voice Customization Resources

Custom voice resources should be placed in the `/data/audio/` directory. The system supports voice cloning with GPT-SoVITS:

1. Add reference audio (3-10s length) to `/data/audio/` with filename format `x.wav`
2. Add the voice name to the `avatar_voice` dropdown in `app.py` (format: `x (GPT-SoVits)`)
3. Select "GPT-SoVits" as the TTS option

```mermaid
graph TD
    subgraph "Voice Customization Flow"
        A["Record reference audio (3-10s)"]
        B["Add audio file to /data/audio/x.wav"]
        C["Add voice to avatar_voice in app.py"]
        D["Select GPT-SoVits as TTS option"]
        E["Start conversation with cloned voice"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: [README.md:136-139](), [docs/README_en.md:124-128]()

## 6. API Key Alternative

For users who don't want to download all weights locally, the system supports using API-based services:

| Component | API Service | Configuration |
|-----------|-------------|--------------|
| LLM | Qwen API (Alibaba Cloud) | Set `DASHSCOPE_API_KEY` in `app.py` |
| TTS | CosyVoice API (Alibaba Cloud) | Set `DASHSCOPE_API_KEY` in `app.py` |

```mermaid
graph TD
    subgraph "API-based Resources"
        API["Set DASHSCOPE_API_KEY in app.py"]
        QwenAPI["Qwen API for LLM"]
        CosyVoiceAPI["CosyVoice API for TTS"]
        
        API --> QwenAPI
        API --> CosyVoiceAPI
    end
    
    subgraph "Local Weight Alternatives"
        Qwen["Local Qwen weights"]
        GPTSoVITS["Local GPT-SoVITS weights"]
        EdgeTTS["Edge-TTS (free alternative)"]
        
        QwenAPI -.Alternative.-> Qwen
        CosyVoiceAPI -.Alternative.-> GPTSoVITS
        CosyVoiceAPI -.Alternative.-> EdgeTTS
    end
```

Sources: [README.md:98-123](), [docs/README_en.md:90-113]()

## 7. Troubleshooting Weight Issues

Common issues related to model weights include:

1. **Missing Resources Error**: If you encounter an error about missing resources, follow the error message to download the specific required resource.

2. **Model Loading Issues**: Ensure all weights are downloaded completely. Incomplete downloads can cause loading failures.

3. **GPU Memory Issues**: If you encounter CUDA out of memory errors, consider using the `cascade_only` branch which requires less GPU memory.

4. **Weight Verification**: The repository doesn't provide checksums or verification methods for downloaded weights. Ensure you're downloading from official sources.

Sources: [README.md:141-147](), [docs/README_en.md:130-133]()

---

# Page: Customization

# Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/README_en.md

</details>



This document provides technical details for customizing the VideoChat digital human system. It covers two primary customization areas: avatar appearances and voice characteristics. For information about system setup and initial deployment, see [Setup and Deployment](#5).

The VideoChat system is designed to allow flexible customization of both the digital human's appearance and voice, which can be configured independently to create various avatar-voice combinations.

## Avatar Customization

The system uses MuseTalk for talking head generation (THG), which animates pre-recorded videos based on generated audio responses. Custom avatars can be added through a straightforward process.

### Avatar Customization Workflow

```mermaid
graph TD
    RecordVideo["Record Video"] --> AddToDirectory["Add to /data/video/"]
    AddToDirectory --> UpdateTHG["Update avatar_list in src/thg.py"]
    UpdateTHG --> UpdateGradio["Add to avatar_name in app.py"]
    UpdateGradio --> Restart["Restart Service"]
    Restart --> UseAvatar["Select Avatar in UI"]
```

### Steps to Add a Custom Avatar

1. **Prepare a video file** of your digital human avatar:
   - Record with good lighting and a neutral expression
   - Clear frontal view of the face is recommended
   - Consistent background (preferably plain)

2. **Add the video file** to the `/data/video/` directory

3. **Update the avatar configuration** in the `Muse_Talk` class in `src/thg.py`:
   ```python
   avatar_list = [
       ("original", 0),
       ("yourNewAvatar", [x1, y1, x2, y2])  # Add your avatar with bbox_shift
   ]
   ```

4. **Add the avatar to the Gradio interface** in `app.py`:
   ```python
   avatar_name = gr.Dropdown(
       ["original", "yourNewAvatar"],  # Add your avatar name here
       value="original",
       label="Avatar"
   )
   ```

5. **Restart the service** and wait for initialization to complete

Sources: [README.md:131-133]()

### Understanding the bbox_shift Parameter

The `bbox_shift` parameter is crucial for adjusting how MuseTalk crops and positions the face:
- Format: `[x1, y1, x2, y2]` - adjusts bounding box coordinates
- Positive values move the bounding box right/down, negative values move left/up
- Default value is `0` (no adjustment)
- Proper tuning improves visual quality and reduces artifacts

Sources: [README.md:132]()

### Avatar Integration in the System

```mermaid
graph TB
    subgraph "THG Module (src/thg.py)"
        MuseTalk["Muse_Talk class"]
        AvatarList["avatar_list parameter"]
        BboxShift["bbox_shift parameter"]
        ProcessVideo["process_video() method"]
    end
    
    subgraph "Data Storage"
        VideoDir["/data/video/"]
        VideoFiles["Avatar Video Files"]
    end
    
    subgraph "Gradio Interface (app.py)"
        AvatarDropdown["avatar_name dropdown"]
        UserSelection["User Selection"]
    end
    
    VideoDir --> VideoFiles
    VideoFiles --> MuseTalk
    MuseTalk --> AvatarList
    AvatarList --> BboxShift
    AvatarDropdown --> UserSelection
    UserSelection --> ProcessVideo
    ProcessVideo --> AnimatedVideo["Animated Avatar"]
```

Sources: [README.md:131-133](), [docs/README_en.md:119-122]()

## Voice Customization

VideoChat supports multiple Text-to-Speech (TTS) options with different capabilities, including voice cloning through GPT-SoVITS.

### Voice Options Overview

| TTS System | Type | Voice Cloning? | Requirements | Best For |
|------------|------|----------------|--------------|----------|
| GPT-SoVITS | Local | Yes | Reference audio (3-10s) | Custom voices, cloning |
| CosyVoice | API | Limited | DashScope API key | Production quality |
| Edge-TTS | API | No | Internet connection | Quick testing |

Sources: [README.md:26-27](), [README.md:136-139](), [README.md:121-122]()

### Voice Customization Workflow

```mermaid
graph TD
    subgraph "Temporary Voice Cloning"
        RecordAudio["Record Reference Audio (3-10s)"] --> UploadUI["Upload in Gradio UI"]
        UploadUI --> UseTemp["Use For Current Session"]
    end
    
    subgraph "Permanent Voice Addition"
        RecordRefAudio["Record Reference Audio (3-10s)"] --> AddToAudioDir["Add to /data/audio/ as x.wav"]
        AddToAudioDir --> UpdateGradioVoice["Add 'x (GPT-SoVits)' to avatar_voice in app.py"]
        UpdateGradioVoice --> RestartService["Restart Service"]
        RestartService --> SelectVoice["Select Voice in UI"]
    end
```

Sources: [README.md:136-139](), [docs/README_en.md:124-128]()

### Steps to Add a Permanent Custom Voice

1. **Prepare a reference audio file**:
   - 3-10 seconds of clear speech in WAV format
   - Save as `x.wav` (where "x" is your desired voice name)

2. **Add the audio file** to the `/data/audio/` directory

3. **Update the voice options** in the Gradio interface in `app.py`:
   ```python
   avatar_voice = gr.Dropdown(
       [...existing voices..., "x (GPT-SoVits)"],  # Add your new voice here
       value="default",
       label="Voice"
   )
   ```

4. **Restart the service** and select the voice in the UI

Sources: [README.md:137-139](), [docs/README_en.md:125-128]()

### Using Temporary Voice Cloning

For temporary voice cloning during a session:

1. Select `GPT-SoVITS` as the TTS system in the Gradio interface
2. Upload a reference audio file (3-10s) using the reference audio upload component
3. Begin the conversation - the system will use the cloned voice for this session

Sources: [README.md:136](), [docs/README_en.md:124-128]()

### TTS Component Integration

```mermaid
graph TB
    subgraph "TTS Module (src/tts.py)"
        GptSovits["GPT_SoVits_TTS class"]
        EdgeTts["Edge_TTS class"]
        CosyVoice["CosyVoice_API class"]
        VoiceCloning["voice_clone() method"]
    end
    
    subgraph "Data Storage"
        AudioDir["/data/audio/"]
        RefAudio["Reference Audio Files"]
    end
    
    subgraph "Gradio Interface (app.py)"
        VoiceDropdown["avatar_voice dropdown"]
        TTSSelection["tts_method selection"]
        RefUpload["reference_audio upload"]
    end
    
    AudioDir --> RefAudio
    RefAudio --> GptSovits
    GptSovits --> VoiceCloning
    RefUpload --> VoiceCloning
    
    VoiceDropdown --> SelectedVoice["Selected Voice"]
    TTSSelection --> SelectedTTS["Selected TTS System"]
    
    SelectedVoice --> SelectedTTS
    SelectedTTS --> GeneratedAudio["Generated Audio"]
    GeneratedAudio --> THG["Talking Head Generation"]
```

Sources: [README.md:26-27](), [README.md:136-139](), [README.md:121-122]()

## TTS Configuration Options

Beyond voice selection, the TTS component can be configured in several ways:

### API-based TTS (CosyVoice)

If using the DashScope API-based TTS:

1. Set your API key in `app.py`:
   ```python
   os.environ["DASHSCOPE_API_KEY"] = "YOUR_API_KEY_HERE"
   ```

2. Select "CosyVoice" as the TTS method in the UI

Sources: [README.md:98-105](), [docs/README_en.md:90-94]()

### Edge-TTS Configuration

For using Microsoft Edge TTS service (free, but requires internet):

1. No API key required
2. Select "Edge-TTS" as the TTS method in the UI
3. Choose from available Edge-TTS voices

Sources: [README.md:122](), [docs/README_en.md:113]()

### Local TTS with GPT-SoVITS

For fully local voice generation with voice cloning:

1. Ensure GPT-SoVITS weights are properly downloaded (see [Model Weights and Resources](#5.2))
2. Select "GPT-SoVITS" as the TTS method in the UI
3. Either select a preconfigured voice or upload a reference audio file

Sources: [README.md:84-85](), [docs/README_en.md:75-76]()

## System Integration

The customization options integrate with both available pipelines in the VideoChat system:

```mermaid
graph TD
    subgraph "Customization Options"
        AvatarCust["Avatar Customization"]
        VoiceCust["Voice Customization"]
    end
    
    subgraph "Processing Pipelines"
        CascadePipeline["Cascaded Pipeline (ASR-LLM-TTS-THG)"]
        E2EPipeline["End-to-End Pipeline (MLLM-THG)"]
    end
    
    subgraph "Component Configuration"
        AvatarVideo["/data/video/ files"]
        VoiceAudio["/data/audio/ files"]
        AvatarConfig["avatar_list in src/thg.py"]
        VoiceConfig["TTS selection in src/tts.py"]
    end
    
    AvatarCust --> AvatarVideo
    AvatarCust --> AvatarConfig
    VoiceCust --> VoiceAudio
    VoiceCust --> VoiceConfig
    
    AvatarConfig --> THG["MuseTalk THG Component"]
    VoiceConfig --> TTS["TTS Component"]
    
    TTS --> CascadePipeline
    THG --> CascadePipeline
    THG --> E2EPipeline
    
    CascadePipeline --> DigitalHuman["Generated Digital Human"]
    E2EPipeline --> DigitalHuman
```

Sources: [README.md:22-27](), [README.md:130-139]()

## Example Customization Configurations

| Use Case | Avatar | Voice | TTS Method | Notes |
|----------|--------|-------|------------|-------|
| Default setup | original | default | GPT-SoVITS | Basic configuration |
| Custom avatar | yourNewAvatar | default | GPT-SoVITS | Custom appearance only |
| Custom voice | original | x (GPT-SoVITS) | GPT-SoVITS | Custom voice only |
| Temporary voice clone | original | N/A | GPT-SoVITS | Upload reference audio |
| API-based voice | original | Any | CosyVoice | Requires API key |
| Low-resource setup | original | Any | Edge-TTS | Minimal local resources |

Sources: [README.md:130-139](), [docs/README_en.md:119-128]()

By following these customization procedures, you can create a wide variety of digital human configurations with different appearances and voices to suit your specific needs.

---

# Page: Avatar Customization

# Avatar Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/README_en.md
- src/thg.py

</details>



This page documents the process of customizing avatars in the VideoChat system. It explains how to add and configure custom digital human appearances to be used with the Talking Head Generation (THG) module. For voice customization information, see [Voice Customization](#6.2).

## Overview

The VideoChat system uses MuseTalk for generating talking head animations. It supports customizable avatars through a preprocessing pipeline that creates the necessary materials for real-time animation. Custom avatars can be added by providing video files and updating configuration settings.

```mermaid
graph TD
    subgraph "Avatar Customization Process"
        RecordVideo["Record Avatar Video"]
        AddVideo["Add Video to /data/video/"]
        UpdateList["Update avatar_list in Muse_Talk class"]
        AddToGradio["Add avatar to Gradio interface"]
        Restart["Restart Service"]
        Processing["Preprocessing on First Run"]
        Ready["Avatar Ready for Use"]
    end
    
    RecordVideo --> AddVideo
    AddVideo --> UpdateList
    UpdateList --> AddToGradio
    AddToGradio --> Restart
    Restart --> Processing
    Processing --> Ready
```

Sources: [README.md:130-133](), [docs/README_en.md:119-122]()

## Avatar Configuration Components

The avatar customization system consists of three main components that need to be modified to add a new avatar:

1. **Avatar Video File**: Source video recording of the digital human
2. **THG Configuration**: Settings in the Muse_Talk class that define avatar parameters
3. **Gradio UI Configuration**: Updates to the interface to make the avatar selectable

```mermaid
graph LR
    subgraph "Components Requiring Modification"
        SourceVideo["Source Video File
        /data/video/{avatar_name}.mp4"]
        
        MuseTalkConfig["Muse_Talk Configuration
        avatar_list parameter in src/thg.py"]
        
        GradioConfig["Gradio UI Configuration
        avatar_name list in app.py"]
    end
    
    SourceVideo --> MuseTalkConfig
    MuseTalkConfig --> GradioConfig
```

Sources: [src/thg.py:35-37](), [README.md:130-133]()

## Step-by-Step Customization Process

### 1. Prepare Avatar Video

Record or acquire a video file of the digital human you want to use as an avatar. The video should:
- Show a frontal face view
- Have neutral expressions
- Be well-lit with clear visibility of facial features
- Be saved as an MP4 file

### 2. Add Video to Data Directory

Place your avatar video file in the `/data/video/` directory with the desired avatar name:

```
/data/video/{avatar_name}.mp4
```

Alternatively, you can use a directory of sequentially numbered PNG images with the same name:

```
/data/video/{avatar_name}/00000001.png, 00000002.png, ...
```

Sources: [src/thg.py:69-70](), [src/thg.py:80-88]()

### 3. Update Avatar List Configuration

Modify the `avatar_list` parameter in the `Muse_Talk` class in `/src/thg.py`. The list contains tuples of `(avatar_name, bbox_shift)`:

```python
avatar_list = [('Avatar1', 6), ('Avatar2', 6), ('Avatar3', -7), ('YourNewAvatar', 0)]
```

The `bbox_shift` parameter adjusts the bounding box position for face detection and has a significant impact on the quality of the generated animations. Positive values move the box downward, negative values move it upward.

Sources: [src/thg.py:35-37](), [src/thg.py:91-106]()

### 4. Add Avatar to Gradio Interface

Update the `avatar_name` dropdown list in the Gradio interface configuration in `app.py` to include your new avatar name.

### 5. Restart the Service

Restart the VideoChat application:

```bash
python app.py
```

During the first startup after adding a new avatar, the system will run the preprocessing pipeline automatically.

## Preprocessing Pipeline

When a new avatar is added to the system, the following preprocessing steps occur automatically on first run:

```mermaid
graph TD
    subgraph "Avatar Preprocessing Pipeline"
        VideoFile["Input Video File
        /data/video/{avatar_name}.mp4"]
        
        ExtractFrames["Extract Frames
        video2imgs function"]
        
        ExtractLandmarks["Extract Facial Landmarks
        get_landmark_and_bbox function"]
        
        GenerateLatents["Generate Latent Representations
        vae.get_latents_for_unet"]
        
        CreateMasks["Create Facial Masks
        get_image_prepare_material"]
        
        SaveMaterials["Save Processed Materials
        to workspaces/materials/{avatar_name}"]
    end
    
    VideoFile --> ExtractFrames
    ExtractFrames --> ExtractLandmarks
    ExtractLandmarks --> GenerateLatents
    ExtractLandmarks --> CreateMasks
    GenerateLatents --> SaveMaterials
    CreateMasks --> SaveMaterials
```

Sources: [src/thg.py:68-128]()

### Generated Material Files

The preprocessing pipeline generates several files in the `workspaces/materials/{avatar_name}/` directory:

| File/Directory | Description |
|----------------|-------------|
| `full_imgs/`   | Extracted frames from the source video |
| `coords.pkl`   | Facial bounding box coordinates for each frame |
| `latents.pt`   | Latent representations of face crops for the VAE model |
| `mask/`        | Generated facial masks for blending |
| `mask_coords.pkl` | Coordinates for facial mask positioning |

These preprocessed files are loaded during initialization and used during inference to generate realistic talking head animations.

Sources: [src/thg.py:130-156]()

## Inference Process

During inference, the system uses the preprocessed materials to generate animated avatars with synchronized lip movements:

```mermaid
graph TD
    subgraph "Avatar Animation Inference Process"
        AudioInput["Audio Input File"]
        ExtractFeatures["Extract Audio Features
        audio_processor.audio2feat"]
        
        CreateChunks["Create Feature Chunks
        feature2chunks"]
        
        LoadLatents["Load Latent Representations"]
        
        ProcessBatch["Process Data in Batches
        datagen function"]
        
        GeneratePred["Generate Predicted Latents
        unet.model inference"]
        
        DecodeLatents["Decode Latents to Frames
        vae.decode_latents"]
        
        BlendFrames["Blend Generated Face with Original Frame
        get_image_blending"]
        
        OutputVideo["Output Animated Video Frames"]
    end
    
    AudioInput --> ExtractFeatures
    ExtractFeatures --> CreateChunks
    CreateChunks --> ProcessBatch
    LoadLatents --> ProcessBatch
    ProcessBatch --> GeneratePred
    GeneratePred --> DecodeLatents
    DecodeLatents --> BlendFrames
    BlendFrames --> OutputVideo
```

Sources: [src/thg.py:166-252]()

## Troubleshooting

### Common Issues and Solutions

1. **Poor animation quality or misaligned face**:
   - Adjust the `bbox_shift` parameter in the avatar_list configuration
   - Try different values (positive or negative) to find the optimal alignment

2. **Preprocessing fails or produces errors**:
   - Ensure the video file is properly formatted and has clear facial visibility
   - Check if the video path is correct

3. **Animation appears jerky or unnatural**:
   - Use a higher quality source video with more stable framing
   - Ensure the face is well-lit and clearly visible throughout the video

Sources: [README.md:141-147]()

## Technical Implementation Details

The avatar customization is implemented in the `Muse_Talk` class in `src/thg.py`. This class handles the preprocessing, material generation, and animation inference for all avatars.

Key methods involved in avatar processing:

| Method | Purpose |
|--------|---------|
| `__init__` | Initializes the THG models and avatar list |
| `preprocess` | Processes all avatars in the avatar_list |
| `prepare_material` | Generates all necessary files for a new avatar |
| `load_material` | Loads preprocessed materials for an existing avatar |
| `infer` | Generates animated video frames from audio input |
| `process_frames` | Processes and blends the generated frames with original frames |

Sources: [src/thg.py:35-252]()

---

# Page: Voice Customization

# Voice Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/README_en.md
- src/tts.py

</details>



This page details how to customize voice characteristics for digital humans in the VideoChat system. The system provides multiple Text-to-Speech (TTS) options with different voice customization capabilities. For information about customizing the digital human's appearance, see [Avatar Customization](#6.1).

## Voice Customization Options

The VideoChat system supports three different TTS engines, each offering different levels of voice customization:

```mermaid
graph TD
    subgraph "TTS_Options"
        GPTSoVITS["GPT-SoVITS TTS<br>Voice Cloning"]
        CosyVoice["CosyVoice API<br>Cloud-based TTS"]
        EdgeTTS["Edge-TTS<br>Free Microsoft TTS"]
    end
    
    subgraph "CustomizationMethods"
        RefAudio["Reference Audio"]
        APIVoices["Predefined API Voices"]
        EdgeVoices["Edge TTS Voices"]
    end
    
    subgraph "Implementation"
        GPTSoVitsTTS["GPT_SoVits_TTS Class"]
        CosyVoiceAPI["CosyVoice_API Class"]
        EdgeTTSClass["Edge_TTS Class"]
    end
    
    RefAudio -->|"Voice Cloning"| GPTSoVITS
    APIVoices -->|"Select Voice"| CosyVoice
    EdgeVoices -->|"Select Voice"| EdgeTTS
    
    GPTSoVITS --> GPTSoVitsTTS
    CosyVoice --> CosyVoiceAPI
    EdgeTTS --> EdgeTTSClass
    
    GPTSoVitsTTS --> TTSModule["TTS Module"]
    CosyVoiceAPI --> TTSModule
    EdgeTTSClass --> TTSModule
    
    TTSModule --> Pipeline["Pipeline Integration"]
```

Sources: [src/tts.py:1-201](), [README.md:24-26]()

## Voice Customization Workflow

The following diagram illustrates how voice customization integrates with the larger system workflow:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Gradio Interface"
    participant LLM as "Language Model"
    participant TTS as "TTS Module"
    participant THG as "Talking Head Generation"
    
    User->>UI: Select TTS option
    User->>UI: Optionally upload reference audio
    User->>UI: Send input (text/voice)
    UI->>LLM: Process input
    LLM->>TTS: Send response text
    
    alt GPT-SoVITS
        TTS->>TTS: Load reference audio
        TTS->>TTS: Clone voice
        TTS->>TTS: Generate audio with cloned voice
    else CosyVoice API
        TTS->>TTS: Call DashScope API
    else Edge-TTS
        TTS->>TTS: Generate with selected voice
    end
    
    TTS->>THG: Pass audio for lip sync
    THG->>UI: Return animated video
    UI->>User: Display digital human response
```

Sources: [README.md:20-27](), [src/tts.py:16-201]()

## TTS Options Comparison

| TTS Option | Voice Cloning | API Key Required | Processing Location | Customization Level | Implementation Class |
|------------|---------------|------------------|---------------------|---------------------|---------------------|
| GPT-SoVITS | Yes           | No               | Local               | High                | `GPT_SoVits_TTS`    |
| CosyVoice  | No            | Yes (DashScope)  | Remote (Cloud)      | Medium              | `CosyVoice_API`     |
| Edge-TTS   | No            | No               | Remote              | Low                 | `Edge_TTS`          |

Sources: [src/tts.py:17-201](), [README.md:96-122]()

## Voice Cloning with GPT-SoVITS

GPT-SoVITS provides the most advanced voice customization through voice cloning. This allows you to create a unique voice for your digital human based on a short reference audio clip.

### Adding a Custom Voice

There are two methods to use voice cloning:

#### Temporary Voice Cloning (During Conversation)

```mermaid
graph TD
    subgraph "TemporaryVoiceCloning"
        Upload["Upload Reference Audio"]
        Select["Select GPT-SoVITS TTS"]
        Start["Begin Conversation"]
    end
    
    Upload --> Select
    Select --> Start
```

1. Select "GPT-SoVITS" as the TTS option in the Gradio interface
2. Upload a reference audio file (3-10 seconds in length)
3. Start or continue the conversation

#### Permanent Voice Addition

```mermaid
graph TD
    subgraph "PermanentVoiceAddition"
        AddAudio["Add audio file to /data/audio<br>(filename: x.wav)"]
        ModifyApp["Add to avatar_voice in app.py<br>Format: x (GPT-SoVits)"]
        Restart["Restart Service"]
        Select["Select Voice in UI"]
    end
    
    AddAudio --> ModifyApp
    ModifyApp --> Restart
    Restart --> Select
```

1. Add the reference audio file to `/data/audio/` (name it as `x.wav` where x is your voice name)
2. Add the voice name in the format `x (GPT-SoVits)` to the `avatar_voice` option in the Gradio interface
3. Restart the service
4. Select the custom voice and TTS option in the UI

Sources: [README.md:135-139](), [docs/README_en.md:124-128]()

### GPT-SoVITS Configuration

The `GPT_SoVits_TTS` class in [src/tts.py:17-157]() provides extensive customization options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `text_lang` | Language of the input text | "中英混合" (Chinese-English mixed) |
| `ref_audio_path` | Path to reference audio file | "data/audio/少女.wav" |
| `prompt_text` | Example text for voice analysis | Emotional expressions in Chinese |
| `top_k` | Top-k sampling parameter | 5 |
| `top_p` | Top-p sampling parameter | 1 |
| `temperature` | Controls randomness | 1 |
| `speed_factor` | Speech rate | 1.0 |
| `repetition_penalty` | Reduces repetition | 1.35 |

The system supports multiple languages including Chinese, English, Japanese, Cantonese, Korean, and mixed language modes.

Sources: [src/tts.py:63-87](), [src/tts.py:99-142]()

## Using API-Based TTS Services

### CosyVoice API

The `CosyVoice_API` class implements Alibaba Cloud's DashScope TTS service:

```mermaid
graph TD
    subgraph "CosyVoiceAPISetup"
        APIKEY["Set DASHSCOPE_API_KEY<br>in app.py"]
        Select["Select CosyVoice in UI"]
        Voice["Default voice: longwan"]
    end
    
    APIKEY --> Select
    Select --> Voice
```

Configuration:
1. You need to obtain an API key from Alibaba Cloud DashScope
2. Set the API key in `app.py` using `os.environ["DASHSCOPE_API_KEY"] = "YOUR_API_KEY"`
3. Select "CosyVoice" as the TTS option in the Gradio interface

Sources: [src/tts.py:159-179](), [README.md:98-105]()

### Edge-TTS

The `Edge_TTS` class uses Microsoft Edge's free TTS service:

```mermaid
graph TD
    subgraph "EdgeTTSSetup"
        Default["Default voice:<br>en-GB-SoniaNeural"]
        Modify["Modify Edge_TTS class<br>to change voice"]
        Select["Select Edge-TTS in UI"]
    end
    
    Default --> Modify
    Modify --> Select
```

Configuration:
1. Select "Edge-TTS" as the TTS option in the Gradio interface
2. To change the voice, modify the `voice` parameter in the `Edge_TTS` class in [src/tts.py:182-184]()
3. Available voices can be discovered by running `edge-tts --list-voices` in command line

Sources: [src/tts.py:181-199](), [README.md:122]()

## Integration with Digital Human Pipeline

The TTS module is integrated into the digital human pipeline as follows:

```mermaid
graph TB
    subgraph "UserInteraction"
        GradioUI["Gradio UI<br>(app.py)"]
    end
    
    subgraph "TTSSystem"
        TTSModule["TTS Module<br>(src/tts.py)"]
        GPTSoVITS["GPT_SoVits_TTS"]
        CosyVoice["CosyVoice_API"] 
        EdgeTTS["Edge_TTS"]
    end
    
    subgraph "Pipeline"
        LLM["Language Model"]
        THG["Talking Head Generation"]
    end
    
    GradioUI -->|"1. User selects<br>voice option"| TTSModule
    LLM -->|"2. Text response"| TTSModule
    TTSModule -->|"3. Selects TTS<br>implementation"| TTSSelect{"TTS Selection"}
    
    TTSSelect -->|"Option 1"| GPTSoVITS
    TTSSelect -->|"Option 2"| CosyVoice
    TTSSelect -->|"Option 3"| EdgeTTS
    
    GPTSoVITS -->|"4. Audio file<br>(project_path/audio/llm_response_audio_*.wav)"| THG
    CosyVoice -->|"4. Audio file"| THG
    EdgeTTS -->|"4. Audio file"| THG
    
    THG -->|"5. Animated<br>video"| GradioUI
```

Sources: [src/tts.py:16-201](), [README.md:20-27]()

## Voice Customization Examples

### Example 1: Adding a permanent custom voice with GPT-SoVITS

1. Record or obtain a high-quality audio sample (3-10 seconds) with the desired voice
2. Save it to `/data/audio/custom_voice.wav`
3. Add `custom_voice (GPT-SoVits)` to the voice options in the app.py file
4. Restart the service
5. In the Gradio UI, select "custom_voice (GPT-SoVits)" and set TTS to "GPT-SoVits"
6. Begin conversation to hear the digital human speak with the custom voice

### Example 2: Using CosyVoice API

1. Obtain a DashScope API key from Alibaba Cloud
2. Configure the API key in app.py: `os.environ["DASHSCOPE_API_KEY"] = "YOUR_API_KEY"`
3. In the Gradio UI, select "CosyVoice" as the TTS option
4. Begin conversation with the default "longwan" voice

### Example 3: Using Edge-TTS with a different voice

1. Run `edge-tts --list-voices` to see available voices
2. Modify the `voice` parameter in `Edge_TTS` class [src/tts.py:183]() to your preferred voice
3. In the Gradio UI, select "Edge-TTS" as the TTS option
4. Begin conversation with the selected voice

Sources: [README.md:135-139](), [src/tts.py:181-199]()

## Troubleshooting

- If voice cloning produces poor quality results, try using a clearer reference audio with less background noise
- For better voice cloning results, ensure the reference audio is 3-10 seconds in length
- If CosyVoice API fails, verify your API key is correctly set in the environment variables
- If Edge-TTS fails, check your internet connection as it requires online access

Sources: [README.md:142-146]()

---

# Page: API Integration

# API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app.py
- server.py

</details>



This page provides documentation on the API integration capabilities of the VideoChat system. It covers both the internal API server used for model serving and external API services that can be integrated with the system. For information about setting up the system environment, see [Setup and Deployment](#5).

## Overview

The VideoChat system utilizes a combination of internal and external APIs to provide its digital human conversation capabilities. The system architecture includes a dedicated model server for GLM-4-Voice inference and supports integration with external API services like DashScope for LLM and TTS services.

```mermaid
graph TD
    subgraph "Client"
        GradioUI["Gradio Web Interface<br>(app.py)"]
    end

    subgraph "Internal API"
        ModelServer["Model Server<br>(server.py)"]
        FastAPI["FastAPI Routes"]
    end

    subgraph "External APIs"
        DashScope["DashScope API<br>(Qwen/CosyVoice)"]
    end

    subgraph "Local Inference"
        VLLM["vLLM Server<br>(Optional)"]
        EdgeTTS["Edge TTS<br>(Optional)"]
    end

    GradioUI <--> ModelServer
    GradioUI <--> DashScope
    GradioUI <--> VLLM
    GradioUI <--> EdgeTTS
    
    ModelServer --> FastAPI
    FastAPI --> MLLM["GLM-4-Voice<br>Inference"]
```

Sources: [app.py:208-225](), [server.py:104-113](), [README.md:97-112]()

## Internal Model Server

The VideoChat system uses a dedicated FastAPI server for GLM-4-Voice model serving, which runs as a separate process and communicates with the main Gradio application.

### Server Architecture

```mermaid
sequenceDiagram
    participant Client as "Main App (app.py)"
    participant Server as "Model Server (server.py)"
    participant Model as "GLM-4-Voice Model"
    
    Client->>Server: Start server process
    Client->>Server: Wait for port 10000
    Note over Client,Server: Initialization complete
    
    Client->>Server: POST /generate_stream (JSON params)
    activate Server
    Server->>Model: Generate response with streamer
    activate Model
    loop Token Generation
        Model-->>Server: Yield token_id
        Server-->>Client: Stream JSON response
    end
    deactivate Model
    deactivate Server
```

Sources: [server.py:107-112](), [app.py:208-215]()

### Server Components

The model server is implemented in `server.py` and consists of the following components:

1. **MllmWorker**: Handles GLM-4-Voice model loading and inference
   - Initializes the model and tokenizer
   - Provides streaming generation capabilities
   - Manages token processing during generation

2. **TokenStreamer**: A custom streamer for token-by-token generation
   - Extends BaseStreamer from the transformers library
   - Supports token queuing and streaming

3. **FastAPI Application**: Exposes API endpoints for model generation
   - `/generate_stream`: Accepts generation parameters and returns a streaming response

### Server Initialization

The server is started as a subprocess when the main application runs:

```python
# From app.py
model_server_process = subprocess.Popen(
    ['python', 'server.py'],
    cwd="./",
)

# Wait for server to be ready
wait_for_port('localhost', 10000)
```

Sources: [app.py:208-215](), [server.py:114-122]()

## External API Integration

The VideoChat system supports integration with external API services for language model and speech synthesis capabilities.

### DashScope API Integration

The system uses Alibaba Cloud's DashScope API platform to access powerful language and speech models:

1. **Qwen API**: For LLM inference when not using local models
2. **CosyVoice API**: For high-quality text-to-speech synthesis

#### API Configuration

To use the DashScope API services, an API key must be configured in the application:

```python
os.environ["DASHSCOPE_API_KEY"] = "INPUT YOUR API KEY HERE"
```

The API key can be obtained from the [DashScope platform](https://help.aliyun.com/zh/dashscope/developer-reference/acquisition-and-configuration-of-api-key).

Sources: [app.py:26](), [README.md:97-101]()

### API Usage in Components

```mermaid
graph TD
    subgraph "LLM Module (src/llm.py)"
        QwenAPI["Qwen_API"]
        QwenLocal["Qwen"]
    end

    subgraph "TTS Module (src/tts.py)"
        CosyVoiceAPI["CosyVoice_API"]
        GPTSoVits["GPT_SoVits_TTS"]
        EdgeTTSService["Edge_TTS"]
    end

    DashScope["DashScope API"] --> QwenAPI
    DashScope --> CosyVoiceAPI
    
    vLLMServer["Local vLLM Server"] --> QwenAPI
    
    QwenAPI -.Alternative.-> QwenLocal
    CosyVoiceAPI -.Alternative.-> GPTSoVits
    CosyVoiceAPI -.Alternative.-> EdgeTTSService
    
    APIKey["DASHSCOPE_API_KEY"] --> DashScope
```

Sources: [README.md:108-122]()

## Local API Alternatives

For users who prefer not to use external APIs, VideoChat provides local inference alternatives:

### Local LLM Inference

There are two main options for local LLM inference:

1. **Direct Local Inference**: Using the `Qwen` class in `src/llm.py` for local model loading and inference.

2. **vLLM Server**: For optimized inference with the following setup:
   - Install vLLM following the instructions in the README
   - Deploy a local vLLM server with Qwen model
   - Configure the `Qwen_API` class to use the local server:
     ```python
     Qwen_API(api_key="EMPTY", base_url="http://localhost:8000/v1")
     ```

### Local TTS Services

When not using the CosyVoice API, the system can use:

1. **GPT-SoVITS**: Local voice synthesis with voice cloning capabilities
2. **Edge-TTS**: Microsoft Edge browser's TTS service, which doesn't require an API key

Sources: [README.md:108-122]()

## API Server Endpoints

The model server currently exposes the following API endpoint:

| Endpoint | Method | Description | Parameters |
|----------|--------|-------------|------------|
| `/generate_stream` | POST | Generates a streaming response from GLM-4-Voice | JSON with "prompt", "temperature", "top_p", "max_new_tokens" |

Future endpoints for THG (Talking Head Generation) are commented out in the code but not currently implemented:

```python
# class ThgWorker:
#     def init(self):
#         self.thg = Muse_Talk()
#         self.thg.warm_up()
    
#     def generate_frames(self, project_path, audio_path, avatar_name):
#         self.thg.infer(project_path=project_path, audio_path=llm_response_audio, avatar_name=avatar_name)
```

Sources: [server.py:94-100](), [server.py:107-112]()

## API Performance Considerations

When using API services, consider the following performance aspects:

1. **Latency**: 
   - External APIs may introduce additional network latency
   - The cascaded pipeline has a first-package latency of ~3s
   - The end-to-end pipeline has a first-package latency of ~7s

2. **Resource Usage**:
   - Using external APIs reduces local GPU memory requirements
   - The cascaded pipeline requires ~8GB GPU memory
   - The end-to-end pipeline requires ~20GB GPU memory

3. **Reliability**:
   - External API availability depends on the service provider
   - Local inference avoids external service dependencies but requires adequate hardware

Sources: [README.md:31-35]()

## Integration Flow

The following diagram illustrates how the different API components are integrated into the overall system flow:

```mermaid
sequenceDiagram
    participant User
    participant Gradio as "Gradio UI"
    participant Server as "Model Server"
    participant DashScope as "DashScope API"
    participant Local as "Local Models"
    
    User->>Gradio: Start interaction
    
    alt End-to-End Pipeline
        Gradio->>Server: POST /generate_stream
        activate Server
        Server->>Server: Process with GLM-4-Voice
        loop Token Streaming
            Server-->>Gradio: Stream tokens
        end
        deactivate Server
        Gradio->>Gradio: Process with THG
    else Cascaded Pipeline
        alt External API
            Gradio->>DashScope: ASR Request
            DashScope-->>Gradio: Text transcription
            Gradio->>DashScope: LLM Request
            DashScope-->>Gradio: Generated text
            Gradio->>DashScope: TTS Request
            DashScope-->>Gradio: Audio synthesis
        else Local Inference
            Gradio->>Local: ASR Request
            Local-->>Gradio: Text transcription
            Gradio->>Local: LLM Request
            Local-->>Gradio: Generated text
            Gradio->>Local: TTS Request
            Local-->>Gradio: Audio synthesis
        end
        Gradio->>Gradio: Process with THG
    end
    
    Gradio-->>User: Display result
```

Sources: [app.py:135-142](), [app.py:193-202](), [server.py:60-90]()

## API Implementation Details

### GLM-4-Voice Streaming API

The GLM-4-Voice streaming API implementation in `server.py` uses a token-by-token generation approach:

1. The `TokenStreamer` class extends `BaseStreamer` from transformers to handle streaming
2. The `generate_stream` method creates a separate thread for model generation
3. Each generated token is yielded as a JSON-encoded response
4. Error handling is implemented to catch and report exceptions

### Application-Server Communication

The main application initializes and communicates with the server as follows:

1. Start the server process with subprocess.Popen
2. Wait for the server port to be accessible using socket checks
3. Warm up the MLLM model before starting the Gradio interface
4. Gracefully terminate the server process when the application exits

Sources: [app.py:207-234](), [server.py:51-90]()

## Conclusion

The API integration in VideoChat provides flexibility in deployment options, allowing users to choose between external cloud APIs and local inference based on their requirements. The internal model server architecture enables efficient streaming of responses, while the modular design allows for easy substitution of components.

For more information on customizing components, see [Customization](#6). For environment setup details, see [Setup and Deployment](#5).