<!-- source: DeepWiki mcp.deepwiki.com · repo Henry-23/VideoChat · page 2 System Architecture · fetched 2026-11-12 -->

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

