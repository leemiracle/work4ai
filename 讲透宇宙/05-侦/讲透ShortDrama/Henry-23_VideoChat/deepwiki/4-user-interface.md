<!-- source: DeepWiki mcp.deepwiki.com · repo Henry-23/VideoChat · page 4 User Interface · fetched 2026-11-12 -->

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

