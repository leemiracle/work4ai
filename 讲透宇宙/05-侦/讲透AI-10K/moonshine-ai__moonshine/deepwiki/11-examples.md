<!-- source: DeepWiki mcp.deepwiki.com · repo moonshine-ai/moonshine · page 11 Examples · fetched 2026-11-19 -->

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



**Purpose and Scope**: This document provides an overview of the three demonstration applications included with Moonshine that showcase different deployment scenarios: browser-based inference, command-line live captioning, and web-based real-time streaming. Each demo implements real-time speech recognition using different technologies and is optimized for specific use cases.

For details on the underlying ONNX models used by these demos, see [ONNX Package (useful-moonshine-onnx)](#6). For information about model selection and performance characteristics, see [Model Variants](#3) and [Performance Characteristics](#8.3).

## Overview of Demo Applications

The Moonshine repository includes three demonstration applications that illustrate how to integrate Moonshine ASR into different deployment contexts. All three demos use the ONNX Runtime backend for efficient inference.

| Demo Application | Primary Technologies | Deployment Target | Key Features |
|-----------------|---------------------|-------------------|--------------|
| **moonshine-web** | `onnxruntime-web`, Vite, JavaScript | Web Browser (client-side) | Client-side inference, no server required, cross-platform |
| **live_captions.py** | `silero-vad`, `sounddevice`, Python | Command-line (local machine) | Real-time microphone capture, console output, minimal dependencies |
| **live_captions_web.py** | FastRTC, Gradio, Python | Web Server (WebRTC streaming) | Real-time web UI, Python-based server, WebRTC streaming |

Sources: [demo/README.md:1-220]()

### Demo Application Architecture

```mermaid
graph TB
    subgraph WebBrowserDemo["moonshine-web (Browser Demo)"]
        Browser["Web Browser"]
        MoonshineJS["moonshine.js"]
        OnnxWeb["onnxruntime-web"]
        Vite["Vite Build System"]
    end
    
    subgraph CLIDemo["live_captions.py (CLI Demo)"]
        CLI["Command Line Interface"]
        SoundDevice["sounddevice<br/>(Audio Capture)"]
        SileroVAD["silero-vad<br/>(Voice Activity Detection)"]
        MoonshineOnnxCLI["MoonshineOnnxModel"]
    end
    
    subgraph WebRTCDemo["live_captions_web.py (WebRTC Demo)"]
        GradioUI["Gradio Interface"]
        FastRTC["FastRTC<br/>(WebRTC Handler)"]
        MoonshineOnnxWeb["MoonshineOnnxModel"]
    end
    
    subgraph SharedBackend["Shared ONNX Backend"]
        PreprocessONNX["preprocess.onnx"]
        EncodeONNX["encode.onnx"]
        DecodeUncached["uncached_decode.onnx"]
        DecodeCached["cached_decode.onnx"]
        Tokenizer["tokenizer.json"]
    end
    
    Browser --> MoonshineJS
    MoonshineJS --> OnnxWeb
    OnnxWeb --> PreprocessONNX
    OnnxWeb --> EncodeONNX
    OnnxWeb --> DecodeUncached
    
    CLI --> SoundDevice
    SoundDevice --> SileroVAD
    SileroVAD --> MoonshineOnnxCLI
    MoonshineOnnxCLI --> PreprocessONNX
    MoonshineOnnxCLI --> EncodeONNX
    MoonshineOnnxCLI --> DecodeCached
    
    GradioUI --> FastRTC
    FastRTC --> MoonshineOnnxWeb
    MoonshineOnnxWeb --> PreprocessONNX
    MoonshineOnnxWeb --> EncodeONNX
    MoonshineOnnxWeb --> DecodeCached
    
    DecodeUncached --> Tokenizer
    DecodeCached --> Tokenizer
```

Sources: [demo/README.md:22-220](), [demo/moonshine-web/](), [demo/moonshine-onnx/live_captions.py](), [demo/moonshine-onnx/live_captions_web.py]()

## Real-Time Processing Architecture

All three demos implement a common real-time processing pattern, though with different implementations based on their deployment context. The architecture balances responsiveness with accuracy through dual-path transcription: fast partial updates for live feedback and complete segment processing for final results.

### Real-Time Processing Flow with Code Entities

```mermaid
sequenceDiagram
    participant AudioInput["Audio Input<br/>(Microphone/WebRTC)"]
    participant VAD["Voice Activity Detector<br/>(silero-vad/client-side)"]
    participant Buffer["Audio Buffer<br/>(16kHz samples)"]
    participant Model["MoonshineOnnxModel<br/>.generate()"]
    participant Tokenizer["Tokenizer<br/>(tokenizer.json)"]
    participant UI["Output Interface<br/>(Console/Gradio/Browser)"]
    
    Note over AudioInput,UI: Continuous Audio Stream Processing
    
    loop Continuous Capture
        AudioInput->>Buffer: Audio chunks (16kHz)
        Buffer->>VAD: Check for speech activity
        
        alt Speech Detected
            VAD->>Buffer: Mark speech segment
            
            alt Elapsed Time >= MIN_REFRESH_SECS
                Note over Buffer: Fast Refresh Path (Truncated)
                Buffer->>Model: Truncated audio segment<br/>load_audio() -> generate()
                Model->>Tokenizer: Token sequence
                Tokenizer->>UI: Partial transcription<br/>(may have errors)
            end
            
            alt Pause Detected OR Segment > MAX_SPEECH_SECS
                Note over Buffer: Complete Segment Path
                Buffer->>Model: Complete speech segment<br/>load_audio() -> generate()
                Model->>Tokenizer: Token sequence
                Tokenizer->>UI: Complete transcription<br/>(cached for final output)
            end
        else No Speech
            Note over VAD,Buffer: Continue buffering
        end
    end
    
    Note over Model: Model processes at 5x-15x<br/>faster than audio duration
```

Sources: [demo/moonshine-onnx/live_captions.py](), [demo/README.md:164-186]()

### Configuration Parameters

The demos expose several configuration parameters that control the real-time processing behavior:

| Parameter | Purpose | Default Value | Adjustment Guidelines |
|-----------|---------|---------------|---------------------|
| `MIN_REFRESH_SECS` | Minimum time between partial transcriptions | 0.2s | Increase on slower processors; decrease for more responsive updates |
| `MAX_SPEECH_SECS` | Maximum speech segment duration before forced transcription | Varies by demo | Decrease on slower processors to avoid long inference times |
| `model_name` | Model variant to use | `moonshine/base` | Use `moonshine/tiny` (27M params) for faster processing on resource-constrained devices |

Sources: [demo/README.md:174-182]()

## Model Selection for Demos

The demos support both `moonshine/tiny` and `moonshine/base` models. Selection depends on the target hardware and latency requirements:

**Moonshine Tiny (27M parameters)**:
- Use for: Raspberry Pi, slower processors, browser deployment with limited resources
- Real-time factor: Higher (15x+ on many devices)
- Trade-off: Slightly higher WER (12.66% vs 10.07%)

**Moonshine Base (62M parameters)**:
- Use for: Desktop/laptop computers, server deployments
- Real-time factor: Still high (5x-10x on typical hardware)
- Trade-off: Better accuracy but requires more compute

Example command to select model in CLI demo:

```bash
python3 moonshine/demo/moonshine-onnx/live_captions.py --model_name moonshine/tiny
```

Sources: [demo/README.md:112-180]()

## Performance Characteristics

The demos report several performance metrics on exit that help assess system performance:

```
             model_name :  moonshine/base
       MIN_REFRESH_SECS :  0.2s

      number inferences :  25
    mean inference time :  0.14s
  model realtime factor :  27.82x
```

**Key Metrics**:
- **Number of inferences**: Total transcription operations performed
- **Mean inference time**: Average time per transcription (varies with speech segment length)
- **Model realtime factor**: How many times faster than real-time the model processes audio

The real-time factor directly enables the dual-path transcription strategy. With factors of 5x-15x, the model can transcribe speech segments multiple times (partial + final) while still maintaining real-time responsiveness.

Sources: [demo/README.md:119-162]()

## Speech Truncation and Hallucination

An important consideration for real-time demos is that partial transcriptions (from the fast refresh path) involve truncated speech segments. These truncations occur by design to provide responsive live feedback, but come with a trade-off:

**Truncated Speech Behavior**:
- Partial words or incomplete phrases may produce unpredictable transcriptions
- The model may exhibit hallucination on these truncated segments
- Final transcriptions (from complete segments with pauses) provide the best accuracy

**Cached Captions**: The demos maintain a cache of complete segment transcriptions. On exit (Ctrl+C), the cached captions are printed, showing the highest-quality output without truncation artifacts.

Sources: [demo/README.md:170-172]()

## Demo Application Pages

Detailed documentation for each demo application is available in the following pages:

- [Web Browser Demo (moonshine-web)](#9.1) - Client-side inference using `onnxruntime-web`
- [Command-Line Live Captions (live_captions.py)](#9.2) - CLI demo with `silero-vad` and `sounddevice`
- [WebRTC Live Captions (live_captions_web.py)](#9.3) - Web UI using FastRTC and Gradio
- [Voice Activity Detection](#9.4) - Role of `silero-vad` in speech segmentation
- [Performance Tuning for Demos](#9.5) - Adjusting parameters for different hardware

---

