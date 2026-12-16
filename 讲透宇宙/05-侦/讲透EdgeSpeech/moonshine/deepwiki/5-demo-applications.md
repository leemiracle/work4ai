<!-- source: DeepWiki mcp.deepwiki.com · repo usefulsensors/moonshine · page 5 Demo Applications · fetched 2026-11-25 -->

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/README.md](demo/README.md)

</details>



## Introduction and Purpose

This page documents the demonstration applications provided within the Moonshine repository. These demos showcase the capabilities of the Moonshine speech recognition models in different deployment scenarios and provide practical examples for integrating Moonshine into various applications. The demos illustrate how to use Moonshine for live speech transcription in different environments, from browser-based applications to microphone input processing and WebRTC streams.

For information about the core system architecture, see [Core Architecture](#2). For API reference details, see [API Reference](#4).

## Overview of Available Demos

Moonshine provides three main demo applications, each targeting a different use case:

```mermaid
graph TD
    subgraph "Moonshine Demo Applications"
        WBD["Web Browser Demo<br>(JavaScript/ONNX)"]
        LCD["Live Captioning Demo<br>(Python/Microphone)"]
        WRD["WebRTC Demo<br>(Python/FastRTC)"]
    end
    
    subgraph "Core Components"
        OM["Moonshine ONNX Models"]
        VAD["Voice Activity Detection<br>(silero-vad)"]
        TOK["Tokenization"]
    end
    
    WBD -->|"Uses"| OM
    WBD -->|"Uses custom JS"| TOK
    
    LCD -->|"Uses"| OM
    LCD -->|"Uses"| VAD
    LCD -->|"Uses"| TOK
    
    WRD -->|"Uses"| OM
    WRD -->|"Uses"| VAD
    WRD -->|"Uses"| TOK
    WRD -->|"Uses FastRTC"| WRTC["WebRTC<br>Audio Streaming"]
    
    AUDIO["Audio Input Sources"] -->|"Browser Mic"| WBD
    AUDIO -->|"System Mic"| LCD
    AUDIO -->|"WebRTC Stream"| WRD
```

The following table summarizes the key characteristics of each demo:

| Demo | Implementation | Dependencies | Use Case | File Location |
|------|---------------|-------------|----------|---------------|
| Web Browser Demo | JavaScript | onnxruntime-web, llama-tokenizer-js | Client-side transcription in web browsers | `demo/moonshine-web/` |
| Live Captioning Demo | Python | useful-moonshine-onnx, silero-vad | Real-time captioning from microphone input | `demo/moonshine-onnx/live_captions.py` |
| WebRTC Demo | Python | useful-moonshine-onnx, FastRTC, Gradio | Live captioning of WebRTC audio streams | `demo/moonshine-onnx/live_captions_web.py` |

Sources: [demo/README.md:1-21]()

## Web Browser Demo

The Web Browser Demo showcases how to run Moonshine models directly in a web browser using WebAssembly through the ONNX Runtime Web package.

### Installation and Setup

The web demo is implemented as a Node.js project located in the `moonshine-web` directory. To set up the demo:

1. Install Node.js if not already installed
2. Clone the repository and navigate to the demo directory
3. Install dependencies using npm
4. Download the ONNX models

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Navigate to demo/moonshine-web"]
    B --> C["Install Dependencies<br>(npm install)"]
    C --> D["Download Models<br>(npm run get-models)"]
    D --> E["Run Development Server<br>(npm run dev)"]
```

Sources: [demo/README.md:22-54]()

### Key Components

The web demo consists of several key components working together to provide in-browser speech recognition:

```mermaid
graph TD
    subgraph "Web Demo Architecture"
        MS["moonshine.js<br>Core Implementation"]
        ONNX["onnxruntime-web<br>WebAssembly Engine"]
        TOK["llama-tokenizer-js<br>Text Tokenization"]
        UI["Web UI<br>User Interface"]
        
        AUDIO["Browser Audio API"] -->|"Audio Data"| MS
        MS -->|"Uses"| ONNX
        MS -->|"Uses"| TOK
        MS -->|"Text Output"| UI
    end
    
    subgraph "Model Files"
        TINY["Moonshine Tiny<br>(ONNX Format)"]
        BASE["Moonshine Base<br>(ONNX Format)"]
    end
    
    MS -->|"Loads"| TINY
    MS -->|"Loads"| BASE
```

The core functionality is implemented in `moonshine.js`, which handles loading the models, processing audio input, and generating text transcriptions. The demo allows users to select between the Tiny and Base models.

Sources: [demo/README.md:22-54]()

## Live Captioning Demo

The Live Captioning Demo demonstrates real-time speech recognition from microphone input using Moonshine's ONNX models with voice activity detection.

### Installation and Requirements

This demo requires additional dependencies beyond the core Moonshine ONNX package:

1. Python environment with `numba` installed
2. Additional dependencies from `demo/moonshine-onnx/requirements.txt`
3. On Ubuntu systems, PortAudio is required for microphone access

```mermaid
flowchart TD
    A["Setup Python Environment"] --> B["Install numba<br>(uv pip install numba)"]
    B --> C["Install Dependencies<br>(uv pip install -r moonshine/demo/moonshine-onnx/requirements.txt)"]
    
    subgraph "Platform-Specific Setup"
        D["Ubuntu: Install PortAudio<br>(sudo apt install portaudio19-dev)"]
    end
    
    C --> E["Check Microphone<br>Connection and Volume"]
    E --> F["Run Demo Script<br>(python3 moonshine/demo/moonshine-onnx/live_captions.py)"]
```

Sources: [demo/README.md:56-104]()

### Implementation Details

The Live Captioning Demo works by capturing audio from the microphone, detecting speech segments using Silero VAD (Voice Activity Detection), and then processing these segments using Moonshine ONNX models:

```mermaid
graph LR
    subgraph "Live Captioning Pipeline"
        MIC["Microphone Input"] --> VAD["silero-vad<br>Voice Activity Detection"]
        VAD -->|"Speech Detected"| BUF["Audio Buffer"]
        BUF --> ONNX["MoonshineOnnxModel<br>Speech Processing"]
        ONNX --> TXT["Text Output<br>Terminal Display"]
    end
    
    subgraph "Configuration Parameters"
        P1["MIN_REFRESH_SECS<br>Caption Update Frequency"]
        P2["MAX_SPEECH_SECS<br>Maximum Speech Segment"]
    end
    
    P1 -->|"Controls"| ONNX
    P2 -->|"Controls"| BUF
```

The script provides real-time feedback by continuously updating captions in the terminal as speech is detected and processed.

Sources: [demo/README.md:105-137]()

### Performance Considerations

Several factors affect the performance of the Live Captioning Demo:

1. **Processing Speed**: On slower processors, the Tiny model is recommended over the Base model
2. **Refresh Rate**: The `MIN_REFRESH_SECS` parameter controls how frequently captions are updated
3. **Speech Segment Size**: The `MAX_SPEECH_SECS` parameter limits the maximum length of speech segments
4. **Speech Patterns**: Speech with more frequent pauses results in shorter segments and faster inference times

Performance metrics are displayed when exiting the demo, showing:
- Number of inferences performed
- Mean inference time
- Model real-time factor (how much faster than real-time the model processes speech)

Sources: [demo/README.md:165-186]()

## WebRTC Demo

The WebRTC Demo showcases how to integrate Moonshine with real-time audio streaming via WebRTC, providing a web interface for live captioning of streamed audio.

### Implementation and Setup

This demo combines Moonshine ONNX models with FastRTC for WebRTC communication and Gradio for creating the web interface:

```mermaid
graph TD
    subgraph "WebRTC Demo Architecture"
        FRTC["FastRTC<br>WebRTC Communication"]
        GRAD["Gradio<br>Web UI Framework"]
        ONNX["MoonshineOnnxModel<br>Speech Recognition"]
        VAD["Voice Activity Detection"]
        
        FRTC -->|"Audio Stream"| VAD
        VAD -->|"Speech Segments"| ONNX
        ONNX -->|"Text Transcription"| GRAD
    end
    
    CLIENT["Web Browser Client"] -->|"WebRTC Audio"| FRTC
    GRAD -->|"UI Updates"| CLIENT
```

To set up and run the WebRTC demo:

1. Install the required dependencies: `uv pip install -r moonshine/demo/moonshine-onnx/requirements.txt`
2. Run the script: `python moonshine/demo/moonshine-onnx/live_captions_web.py`
3. Open the Gradio interface URL displayed in the terminal

The demo provides a web interface where users can start/stop audio streaming and see live transcriptions of their speech.

Sources: [demo/README.md:188-204]()

## Comparing Demo Performance

The demos demonstrate significant performance advantages of Moonshine over comparable models. For example, when running the Live Captioning Demo on an Ubuntu 24.04 VM:

| Model | Mean Inference Time | Real-time Factor |
|-------|---------------------|------------------|
| Moonshine Base | 0.14s | 27.82x |
| Faster-Whisper Base | 1.02s | 4.82x |

This comparison shows that Moonshine models can run approximately 7 times faster than comparable models, making them more suitable for real-time applications.

Sources: [demo/README.md:138-162]()

## Common Features and Limitations

### Features
- All demos use the ONNX implementations of Moonshine models
- Voice activity detection is used to identify speech segments
- Real-time transcription with configurable update frequencies
- Support for both Tiny and Base model variants

### Limitations
- Speech truncation can lead to occasional hallucinations in live captioning
- Performance varies based on hardware capabilities
- Accuracy may be affected by background noise and microphone quality

Sources: [demo/README.md:165-186]()

---

