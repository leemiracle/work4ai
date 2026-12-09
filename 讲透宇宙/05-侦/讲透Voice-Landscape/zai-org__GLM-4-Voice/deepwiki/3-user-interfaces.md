<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/GLM-4-Voice · page 3 User Interfaces · fetched 2026-12-09 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [audio_process.py](audio_process.py)
- [web_demo.py](web_demo.py)

</details>



This document covers the different ways users can interact with the GLM-4-Voice system. GLM-4-Voice provides multiple interfaces to accommodate different use cases and technical requirements, from simple web-based interactions to programmatic API access.

For detailed information about the underlying core components that power these interfaces, see [Core Components](#2). For deployment and server infrastructure details, see [Infrastructure & Deployment](#4).

## Interface Architecture Overview

GLM-4-Voice provides three primary user interface options:

```mermaid
graph TB
    subgraph "User Interface Layer"
        WEB["Web Demo<br/>web_demo.py<br/>Gradio Interface"]
        CLI["CLI Interface<br/>cosyvoice.cli<br/>Command Line"]
        API["External API Clients<br/>HTTP Requests"]
    end
    
    subgraph "Service Layer"
        MS["Model Server<br/>model_server.py<br/>FastAPI Server<br/>Port 10000"]
        ASP["AudioStreamProcessor<br/>audio_process.py<br/>Streaming Audio Processing"]
    end
    
    subgraph "Core Components"
        TOK["GLM-4-Voice-Tokenizer<br/>WhisperVQEncoder"]
        LLM["GLM-4-Voice-9B<br/>Chat Model"]
        DEC["AudioDecoder<br/>flow_inference.py<br/>CosyVoice Pipeline"]
    end
    
    WEB --> |"HTTP POST /generate_stream"| MS
    WEB --> ASP
    WEB --> TOK
    WEB --> DEC
    
    CLI --> TOK
    CLI --> LLM  
    CLI --> DEC
    
    API --> |"HTTP localhost:10000"| MS
    
    MS --> LLM
    ASP --> |"Streaming Audio Bytes"| WEB
    
    classDef interface fill:#f0f0f0,stroke:#333,stroke-width:2px
    classDef service fill:#e6f3ff,stroke:#0066cc,stroke-width:2px
    classDef core fill:#fff2e6,stroke:#cc6600,stroke-width:2px
    
    class WEB,CLI,API interface
    class MS,ASP service
    class TOK,LLM,DEC core
```

**Interface Comparison**

| Interface | Use Case | Setup Complexity | Features | Streaming Support |
|-----------|----------|------------------|----------|-------------------|
| Web Demo | Interactive testing, demos | Medium | Full UI, audio/text input | Yes (Gradio streaming) |
| CLI | Development, scripting | Low | Direct model access | Limited |
| Model Server API | Integration, production | High | HTTP endpoints | Yes (SSE streaming) |

Sources: [README.md:30-81](), [web_demo.py:1-268]()

## Web Demo Interface

The web demo provides a user-friendly Gradio interface for interacting with GLM-4-Voice. It supports both audio and text input with real-time streaming responses.

### Architecture and Components

```mermaid
graph TB
    subgraph "Gradio Interface Components"
        UI_RADIO["input_mode<br/>Radio[audio, text]"]
        UI_AUDIO["audio<br/>gr.Audio(type='filepath')"]
        UI_TEXT["text_input<br/>gr.Textbox"]
        UI_CHATBOT["chatbot<br/>gr.Chatbot(type='messages')"]
        UI_OUTPUT["output_audio<br/>gr.Audio(streaming=True)"]
        UI_COMPLETE["complete_audio<br/>gr.Audio"]
    end
    
    subgraph "Processing Functions"
        INIT["initialize_fn()<br/>Load Models"]
        INFER["inference_fn()<br/>Main Processing Logic"]
        CLEAR["clear_fn()<br/>Reset Interface"]
        UPDATE["update_input_interface()<br/>Toggle Input Mode"]
    end
    
    subgraph "Model Components"
        WHISPER["whisper_model<br/>WhisperVQEncoder"]
        FE["feature_extractor<br/>WhisperFeatureExtractor"]
        GLM_TOK["glm_tokenizer<br/>AutoTokenizer"]
        AUDIO_DEC["audio_decoder<br/>AudioDecoder"]
        AUDIO_PROC["audio_processor<br/>AudioStreamProcessor"]
    end
    
    subgraph "External Services"
        MS_REQ["Model Server Request<br/>POST localhost:10000/generate_stream"]
    end
    
    UI_RADIO --> UPDATE
    UI_AUDIO --> INFER
    UI_TEXT --> INFER
    
    INFER --> WHISPER
    INFER --> GLM_TOK
    INFER --> AUDIO_DEC
    INFER --> AUDIO_PROC
    INFER --> MS_REQ
    
    INIT --> WHISPER
    INIT --> FE
    INIT --> GLM_TOK
    INIT --> AUDIO_DEC
    
    AUDIO_PROC --> UI_OUTPUT
    INFER --> UI_CHATBOT
    INFER --> UI_COMPLETE
    
    classDef ui fill:#e8f4f8,stroke:#2980b9,stroke-width:2px
    classDef func fill:#f0f8e8,stroke:#27ae60,stroke-width:2px
    classDef model fill:#fff2e6,stroke:#e67e22,stroke-width:2px
    classDef external fill:#fdf2e9,stroke:#e74c3c,stroke-width:2px
    
    class UI_RADIO,UI_AUDIO,UI_TEXT,UI_CHATBOT,UI_OUTPUT,UI_COMPLETE ui
    class INIT,INFER,CLEAR,UPDATE func
    class WHISPER,FE,GLM_TOK,AUDIO_DEC,AUDIO_PROC model
    class MS_REQ external
```

Sources: [web_demo.py:28-35](), [web_demo.py:46-62](), [web_demo.py:68-173]()

### Key Features

**Input Modes**
- **Audio Input**: Records user speech, converts to speech tokens using `extract_speech_token()` [web_demo.py:83-89]()
- **Text Input**: Direct text input for text-based interactions [web_demo.py:94-97]()

**Streaming Response Generation**
The `inference_fn()` implements streaming response generation:
- Sends requests to model server at `localhost:10000/generate_stream` [web_demo.py:108-117]()
- Processes streaming token responses in real-time [web_demo.py:133-165]()
- Generates audio in blocks using adaptive block sizes: `[25,50,100,150,200]` tokens [web_demo.py:129-141]()

**Audio Processing Pipeline**
```mermaid
sequenceDiagram
    participant U as "User"
    participant WD as "web_demo.py"
    participant AP as "AudioStreamProcessor"
    participant AD as "AudioDecoder"
    participant MS as "Model Server"
    
    U->>WD: "Upload Audio/Enter Text"
    WD->>WD: "extract_speech_token()"
    WD->>MS: "POST /generate_stream"
    
    loop "Streaming Response"
        MS->>WD: "Token ID"
        WD->>WD: "Accumulate audio_tokens"
        alt "Block Size Reached"
            WD->>AD: "token2wav(tts_token)"
            AD->>WD: "tts_speech, tts_mel"
            WD->>AP: "process(tts_speech)"
            AP->>WD: "audio_bytes"
            WD->>U: "Stream Audio"
        end
    end
    
    WD->>U: "Complete Audio File"
```

Sources: [web_demo.py:132-172](), [audio_process.py:18-46]()

### Configuration and Startup

The web demo accepts several command-line arguments:
- `--host`: Server host (default: "0.0.0.0") [web_demo.py:30]()
- `--port`: Server port (default: 8888) [web_demo.py:31]()
- `--flow-path`: Path to GLM-4-Voice-Decoder (default: "./glm-4-voice-decoder") [web_demo.py:32]()
- `--model-path`: GLM model path (default: "THUDM/glm-4-voice-9b") [web_demo.py:33]()
- `--tokenizer-path`: Tokenizer path (default: "THUDM/glm-4-voice-tokenizer") [web_demo.py:34]()

**Startup Command:**
```bash
python web_demo.py --tokenizer-path THUDM/glm-4-voice-tokenizer --model-path THUDM/glm-4-voice-9b --flow-path ./glm-4-voice-decoder
```

Sources: [web_demo.py:29-35](), [README.md:72-74]()

## CLI Interface

The CLI interface provides direct programmatic access to GLM-4-Voice components through the CosyVoice framework.

### CosyVoice CLI Structure

```mermaid
graph TB
    subgraph "CLI Entry Points"
        COSY_CLI["cosyvoice.cli<br/>Command Line Interface"]
        COSY_BIN["cosyvoice/bin/<br/>Training Scripts"]
    end
    
    subgraph "Core CLI Components"  
        INFER_CLI["Inference CLI<br/>Direct Model Loading"]
        TRAIN_CLI["Training CLI<br/>Model Training Pipeline"]
        EVAL_CLI["Evaluation CLI<br/>Model Evaluation"]
    end
    
    subgraph "Model Access"
        TOKENIZER_CLI["Speech Tokenizer<br/>Direct Access"]
        LLM_CLI["GLM-4-Voice-9B<br/>Direct Access"] 
        DECODER_CLI["Audio Decoder<br/>Direct Access"]
    end
    
    COSY_CLI --> INFER_CLI
    COSY_CLI --> TRAIN_CLI
    COSY_CLI --> EVAL_CLI
    
    INFER_CLI --> TOKENIZER_CLI
    INFER_CLI --> LLM_CLI
    INFER_CLI --> DECODER_CLI
    
    classDef cli fill:#f4f4f4,stroke:#333,stroke-width:2px
    classDef core fill:#e6f3ff,stroke:#0066cc,stroke-width:2px
    classDef model fill:#fff2e6,stroke:#cc6600,stroke-width:2px
    
    class COSY_CLI,COSY_BIN cli
    class INFER_CLI,TRAIN_CLI,EVAL_CLI core
    class TOKENIZER_CLI,LLM_CLI,DECODER_CLI model
```

The CLI interface provides lower-level access compared to the web demo, allowing developers to:
- Load models directly without server intermediation
- Access individual pipeline components
- Integrate GLM-4-Voice into custom applications
- Perform batch processing operations

Sources: [README.md:15](), path reference to cosyvoice submodule

## Model Server API

The model server provides HTTP API endpoints for production integration and external application access.

### Server Architecture

The model server is implemented in `model_server.py` using FastAPI and Uvicorn:

**Startup Configuration:**
```bash
python model_server.py --host localhost --model-path THUDM/glm-4-voice-9b --port 10000 --dtype bfloat16 --device cuda:0
```

**Key Endpoints:**
- `POST /generate_stream`: Primary streaming generation endpoint [web_demo.py:109]()
- Supports real-time token streaming via Server-Sent Events
- Accepts JSON payload with prompt, temperature, top_p, and max_new_tokens

### API Integration Pattern

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant MS as "model_server.py<br/>FastAPI"
    participant GLM as "GLM-4-Voice-9B"
    
    Client->>MS: "POST /generate_stream"
    Note over Client,MS: "JSON payload:<br/>{prompt, temperature, top_p, max_new_tokens}"
    
    MS->>GLM: "Load Model & Generate"
    
    loop "Streaming Response"
        GLM->>MS: "Token ID"
        MS->>Client: "JSON chunk: {token_id: X}"
        Note over Client: "Process token_id<br/>Build response incrementally"
    end
    
    MS->>Client: "End token (completion)"
```

**Request Format:**
```json
{
  "prompt": "<|system|>\nSystem prompt<|user|>\nUser input<|assistant|>streaming_transcription\n",
  "temperature": 0.2,
  "top_p": 0.8,
  "max_new_tokens": 2000
}
```

**Response Format:**
```json
{"token_id": 12345}
```

Sources: [web_demo.py:108-117](), [README.md:56-66]()

## Audio Processing Pipeline

The audio processing system handles real-time streaming audio to prevent playback issues common in web-based audio streaming.

### AudioStreamProcessor Implementation

```mermaid
graph TB
    subgraph "AudioStreamProcessor Class"
        INIT["__init__()<br/>sr=22050<br/>min_silence_duration=0.1<br/>threshold_db=-40"]
        PROCESS["process(audio_data, last=False)<br/>Main Processing Method"]
        BUFFER["self.buffer<br/>np.array Audio Buffer"]
    end
    
    subgraph "Processing Logic"
        FIND_SIL["_find_silence_boundary()<br/>Detect Silence Points"]
        FIND_END["_find_silence_end()<br/>Find Silence End"]
        TO_WAV["_to_wav_bytes()<br/>Convert to WAV Format"]
    end
    
    subgraph "Audio Analysis"
        AMP_DB["librosa.amplitude_to_db()<br/>Convert to Decibels"]
        THRESH["threshold_db Comparison<br/>Identify Silent Regions"]
        MIN_DUR["min_silence_duration<br/>Validate Silence Length"]
    end
    
    PROCESS --> BUFFER
    PROCESS --> FIND_SIL
    FIND_SIL --> FIND_END
    FIND_END --> TO_WAV
    
    FIND_SIL --> AMP_DB
    AMP_DB --> THRESH
    THRESH --> MIN_DUR
    
    classDef processor fill:#e8f5e8,stroke:#27ae60,stroke-width:2px
    classDef logic fill:#fff2e6,stroke:#e67e22,stroke-width:2px
    classDef analysis fill:#f0f8ff,stroke:#4169e1,stroke-width:2px
    
    class INIT,PROCESS,BUFFER processor
    class FIND_SIL,FIND_END,TO_WAV logic
    class AMP_DB,THRESH,MIN_DUR analysis
```

**Key Processing Features:**
- **Silence Detection**: Uses librosa to detect silence boundaries at -40dB threshold [audio_process.py:48-71]()
- **Buffer Management**: Maintains audio buffer to accumulate data until silence boundaries [audio_process.py:28-33]()
- **Streaming Output**: Converts processed audio segments to WAV bytes for web streaming [audio_process.py:85-91]()

**Integration with Web Demo:**
The `AudioStreamProcessor` is instantiated in `inference_fn()` and processes each audio block generated by the decoder [web_demo.py:132](), [web_demo.py:152]().

Sources: [audio_process.py:10-94](), [web_demo.py:132](), [web_demo.py:152-157]()

---

