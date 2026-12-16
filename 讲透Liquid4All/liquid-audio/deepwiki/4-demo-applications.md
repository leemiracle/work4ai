<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/liquid-audio · page 4 Demo Applications · fetched 2026-11-26 -->

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/demo/__init__.py](src/liquid_audio/demo/__init__.py)
- [src/liquid_audio/demo/chat.py](src/liquid_audio/demo/chat.py)
- [src/liquid_audio/demo/model.py](src/liquid_audio/demo/model.py)

</details>



This page covers the demonstration interfaces provided for interacting with the LFM2-Audio model. The demo applications showcase the model's speech-to-speech capabilities through web-based interfaces and provide examples of how to integrate the core LFM2 components into interactive applications.

For detailed documentation of the underlying LFM2 model architecture, see [Core LFM2 Audio Architecture](#2). For information about the Moshi inference system used in advanced demos, see [Moshi Inference System](#5).

## Overview

The demo applications provide user-friendly interfaces for experiencing the LFM2-Audio model's speech-to-speech capabilities. The primary demo is a web-based chat interface that enables real-time conversation with the model using voice input and output.

| Demo Type | Interface | Primary Use Case |
|-----------|-----------|------------------|
| Gradio Web Chat | Browser-based WebRTC | Real-time speech-to-speech conversation |
| Command Line | Terminal interface | Development and testing |
| WebSocket Client | Network-based | Integration with Moshi servers |

For details, see [Gradio Web Interface](#4.1).

## Demo System Architecture

The demo applications are built around a modular architecture that integrates core LFM2 components with web technologies for real-time audio processing.

### Demo Application Flow

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI["Gradio Web Interface"]
        WebRTC["WebRTC Audio Component"]
        TextBox["Text Output Display"] 
        ClearBtn["Reset Button"]
    end
    
    subgraph "Audio Processing Pipeline"
        AudioIn["User Audio Input"]
        AudioOut["Generated Audio Output"]
        ReplyOnPause["ReplyOnPause Handler"]
        AdditionalOutputs["AdditionalOutputs Handler"]
    end
    
    subgraph "Chat Management"
        ChatState["ChatState Instance"]
        ChatResponse["chat_response Function"]
        ChatProducer["chat_producer Function"]
        Queue["Threading Queue"]
    end
    
    subgraph "Model Integration"
        LFM2Audio["lfm2_audio Model"]
        Mimi["mimi Codec"]
        Processor["proc Text Processor"]
    end
    
    subgraph "Generation Threading"
        MainThread["Main UI Thread"]
        GenThread["Generation Thread"]
        TokenQueue["Token Queue"]
    end
    
    %% User interaction flow
    AudioIn --> WebRTC
    WebRTC --> ReplyOnPause
    ReplyOnPause --> ChatResponse
    
    %% Chat state management
    ChatResponse --> ChatState
    ChatState --> ChatProducer
    ChatProducer --> GenThread
    
    %% Model execution
    GenThread --> LFM2Audio
    LFM2Audio --> TokenQueue
    TokenQueue --> Mimi
    TokenQueue --> Processor
    
    %% Output generation
    Mimi --> AudioOut
    Processor --> AdditionalOutputs
    AdditionalOutputs --> TextBox
    AudioOut --> WebRTC
    
    %% UI controls
    ClearBtn --> ChatState
    UI --> WebRTC
    UI --> TextBox
    UI --> ClearBtn
```

Sources: [src/liquid_audio/demo/chat.py:14-137]()

## Core Demo Components

### Chat Response Handler

The `chat_response` function serves as the primary entry point for processing user audio input and coordinating the generation of responses. It manages the conversation state and orchestrates the threaded generation process.

```mermaid
graph LR
    subgraph "Input Processing"
        AudioInput["Audio Input (rate, wav)"]
        StateManagement["Chat State Updates"]
        ParameterValidation["Temperature/TopK Validation"]
    end
    
    subgraph "Generation Coordination"
        ThreadCreation["Generation Thread Creation"]
        QueueManagement["Token Queue Management"]
        OutputCollection["Response Collection"]
    end
    
    subgraph "Response Streaming"
        TextDecoding["Text Token Decoding"]
        AudioDecoding["Audio Decoding via mimi.decode"]
        YieldOutputs["Yield Streaming Results"]
    end
    
    AudioInput --> StateManagement
    StateManagement --> ParameterValidation
    ParameterValidation --> ThreadCreation
    ThreadCreation --> QueueManagement
    QueueManagement --> OutputCollection
    OutputCollection --> TextDecoding
    OutputCollection --> AudioDecoding
    TextDecoding --> YieldOutputs
    AudioDecoding --> YieldOutputs
```

Sources: [src/liquid_audio/demo/chat.py:40-99]()

### Generation Producer

The `chat_producer` function runs in a separate thread to perform the actual model generation without blocking the user interface. It uses the LFM2 model's interleaved generation capability to produce mixed text and audio responses.

| Generation Parameter | Type | Purpose |
|---------------------|------|---------|
| `chat` | `ChatState` | Conversation context and history |
| `temp` | `float \| None` | Audio generation temperature |
| `topk` | `int \| None` | Top-k sampling for audio tokens |
| `max_new_tokens` | `int` | Maximum tokens to generate (1024) |

Sources: [src/liquid_audio/demo/chat.py:14-38]()

## Model Loading and Setup

The demo applications rely on a centralized initialization script that loads the LFM2-Audio model and its associated processors from Hugging Face. This ensures consistency across different demo interfaces.

For details, see [Model Loading and Setup](#4.2).

### Component Integration Map

```mermaid
graph TB
    subgraph "Demo Layer"
        GradioBlocks["gr.Blocks Demo Interface"]
        WebRTCComponent["WebRTC Audio Stream"]
        ChatStateInstance["ChatState Instance"]
    end
    
    subgraph "Imported Model Components"
        ModelImports["from .model import"]
        LFM2AudioModel["lfm2_audio"]
        MimiCodec["mimi"] 
        TextProcessor["proc"]
    end
    
    subgraph "Core LFM2 System"
        GenerateInterleaved["lfm2_audio.generate_interleaved"]
        StreamingContext["mimi.streaming Context"]
        TextDecode["proc.text.decode"]
        MimiDecode["mimi.decode"]
    end
    
    subgraph "Liquid Audio Imports"
        ChatStateClass["ChatState"]
        LFMModalityEnum["LFMModality"]
    end
    
    %% Integration connections
    GradioBlocks --> WebRTCComponent
    WebRTCComponent --> ChatStateInstance
    ChatStateInstance --> ChatStateClass
    
    ModelImports --> LFM2AudioModel
    ModelImports --> MimiCodec
    ModelImports --> TextProcessor
    
    LFM2AudioModel --> GenerateInterleaved
    MimiCodec --> StreamingContext
    MimiCodec --> MimiDecode
    TextProcessor --> TextDecode
    
    ChatStateInstance --> GenerateInterleaved
    GenerateInterleaved --> MimiDecode
    GenerateInterleaved --> TextDecode
```

Sources: [src/liquid_audio/demo/model.py:13-20](), [src/liquid_audio/demo/chat.py:8-11]()

## Real-time Audio Processing

The demo implements sophisticated real-time audio processing using WebRTC for low-latency communication and threading for non-blocking generation.

### Audio Processing Pipeline

| Processing Stage | Component | Function |
|-----------------|-----------|----------|
| Input Capture | `WebRTC` | Browser microphone access |
| Voice Activity | `ReplyOnPause` | Automatic turn-taking detection |
| Format Conversion | NumPy processing | Convert to tensor format (wav / 32,768) |
| Model Processing | `generate_interleaved` | Text/audio generation |
| Audio Decoding | `mimi.decode` | Convert tokens to waveform |
| Output Streaming | `WebRTC` | Browser speaker output (24,000 Hz) |

The audio processing uses specific sample rates and formats:
- Input sample rate: 24,000 Hz [src/liquid_audio/demo/chat.py:125]()
- Output sample rate: 24,000 Hz [src/liquid_audio/demo/chat.py:126]()
- Audio format: 16-bit integer conversion from float tensors [src/liquid_audio/demo/chat.py:86]()
- Chunk size: 1920 samples per audio token [src/liquid_audio/demo/chat.py:85]()

Sources: [src/liquid_audio/demo/chat.py:58-87](), [src/liquid_audio/demo/chat.py:122-131]()

## Conversation State Management

The demo applications use the `ChatState` class to maintain conversation context across multiple turns, enabling coherent multi-turn speech-to-speech interactions.

### Chat State Workflow

```mermaid
graph TD
    subgraph "Initialization"
        CreateState["ChatState(proc)"]
        SystemTurn["Add System Message"]
        UserTurnStart["Start User Turn"]
    end
    
    subgraph "User Input Processing"
        AddAudio["chat.add_audio(tensor, rate)"]
        EndUserTurn["chat.end_turn()"]
        StartAssistantTurn["chat.new_turn('assistant')"]
    end
    
    subgraph "Response Generation"
        GenerateTokens["Generate Text/Audio Tokens"]
        AppendResponse["chat.append(text, audio_out, modality)"]
        EndAssistantTurn["chat.end_turn()"]
    end
    
    subgraph "Next Turn Preparation"
        NewUserTurn["chat.new_turn('user')"]
        StateReady["Ready for Next Input"]
    end
    
    CreateState --> SystemTurn
    SystemTurn --> UserTurnStart
    UserTurnStart --> AddAudio
    AddAudio --> EndUserTurn
    EndUserTurn --> StartAssistantTurn
    StartAssistantTurn --> GenerateTokens
    GenerateTokens --> AppendResponse
    AppendResponse --> EndAssistantTurn
    EndAssistantTurn --> NewUserTurn
    NewUserTurn --> StateReady
```

Sources: [src/liquid_audio/demo/chat.py:51-98](), [src/liquid_audio/demo/chat.py:101-103]()

## Audio Assets and Examples

The demo environment includes pre-configured audio assets and example prompts to help users get started with the model's capabilities.

For details, see [Audio Assets and Examples](#4.3).

## Demo Interface Features

The Gradio-based demo provides several key features for interactive speech-to-speech communication:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Real-time Audio | WebRTC streaming | Low-latency voice interaction |
| Text Display | Gradio Textbox | Show generated text in real-time |
| Chat Reset | `clear` function | Start new conversations |
| Parameter Control | `temp`/`topk` settings | Adjust generation behavior |
| Turn Management | `ReplyOnPause` | Natural conversation flow |

Sources: [src/liquid_audio/demo/chat.py:101-137]()

---

