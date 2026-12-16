<!-- source: DeepWiki mcp.deepwiki.com · repo SparkAudio/Spark-TTS · page 4 Usage Interfaces · fetched 2026-11-19 -->

# Usage Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cli/inference.py](cli/inference.py)
- [sparktts/utils/token_parser.py](sparktts/utils/token_parser.py)
- [webui.py](webui.py)

</details>



This page provides an overview of the different ways to interact with Spark-TTS. The system offers multiple interfaces designed for different use cases and user requirements, ranging from simple command-line tools to web-based UIs and programmatic APIs.

For detailed deployment instructions, see [Deployment Options](#6), and for specifics about features like voice cloning and voice creation, see [Core Features](#5).

## Interface Types

Spark-TTS provides three primary methods for interacting with the system:

```mermaid
flowchart TD
    User(["User"])
    
    subgraph "Interface Options"
        CLI["Command Line Interface<br>(cli/inference.py)"]
        WebUI["Web UI<br>(webui.py)"]
        API["Programmatic APIs<br>(HTTP/gRPC)"]
    end
    
    subgraph "Core System"
        SparkTTS["SparkTTS Model"]
        Local["Local Inference"]
        Triton["Triton Inference Server"]
    end
    
    User --> CLI
    User --> WebUI
    User --> API
    
    CLI --> Local
    WebUI --> Local
    API --> Triton
    
    Local --> SparkTTS
    Triton --> SparkTTS
```

Sources: [README.md:109-137](), [webui.py:1-269](), [cli/inference.py:1-117]()

### 1. Command Line Interface (CLI)

The CLI provides a straightforward way to interact with Spark-TTS through terminal commands. It's ideal for:
- Batch processing
- Script integration
- Server-side automation
- Testing and development

Basic usage involves running the inference script with appropriate parameters:

```
python -m cli.inference \
    --text "Text to synthesize." \
    --device 0 \
    --save_dir "path/to/save/audio" \
    --model_dir "pretrained_models/Spark-TTS-0.5B" \
    --prompt_text "Transcript of the prompt audio" \
    --prompt_speech_path "path/to/prompt_audio"
```

For detailed CLI usage, refer to [Command Line Interface](#4.1).

Sources: [README.md:109-127](), [cli/inference.py:16-117]()

### 2. Web UI

The Web UI provides a user-friendly graphical interface for Spark-TTS, built with Gradio. It offers:
- Interactive voice cloning
- Voice creation with parameter adjustment
- Real-time audio playback
- Audio recording for reference samples

The interface can be launched with:

```
python webui.py --device 0
```

The Web UI consists of two main tabs:
1. **Voice Clone**: Upload or record reference audio to clone a voice
2. **Voice Creation**: Create synthesized voices by adjusting parameters like gender, pitch, and speed

For detailed Web UI usage, refer to [Web UI](#4.2).

Sources: [README.md:129-137](), [webui.py:16-269]()

### 3. Programmatic APIs (Triton Inference Server)

For production environments and high-throughput applications, Spark-TTS can be deployed with NVIDIA Triton Inference Server, which provides:
- HTTP and gRPC endpoints
- Optimized performance with TensorRT-LLM
- Scalable concurrent processing
- Integration with other systems

```mermaid
flowchart LR
    subgraph "Client Applications"
        HTTPClient["HTTP Client"]
        gRPCClient["gRPC Client"]
    end
    
    subgraph "Triton Server Deployment"
        TritonServer["Triton Inference Server"]
        SparkTTSModel["spark_tts Model"]
        
        subgraph "Component Models"
            AudioTokenizer["Audio Tokenizer"]
            TensorRTLLM["TensorRT-LLM Model"]
            Vocoder["Vocoder"]
        end
    end
    
    HTTPClient --> TritonServer
    gRPCClient --> TritonServer
    TritonServer --> SparkTTSModel
    SparkTTSModel --> AudioTokenizer
    SparkTTSModel --> TensorRTLLM
    SparkTTSModel --> Vocoder
```

Sources: [README.md:146-159]()

## Interface Comparison

The following table compares the features and capabilities of each interface:

| Feature | Command Line Interface | Web UI | Triton API |
|---------|------------------------|--------|------------|
| **Use Case** | Scripts, batch processing, automation | Interactive exploration, demonstration | Production deployment, service integration |
| **Voice Cloning** | ✓ | ✓ | ✓ |
| **Voice Creation** | ✓ | ✓ | ✓ |
| **Real-time Interaction** | Limited | ✓ | ✓ |
| **Concurrency** | Single process | Single process | Multiple concurrent requests |
| **Performance Optimization** | Basic | Basic | TensorRT-LLM acceleration |
| **Implementation** | [cli/inference.py]() | [webui.py]() | [runtime/triton_trtllm]() |

Sources: [README.md:109-159](), [webui.py:1-269](), [cli/inference.py:1-117]()

## Interface Code Structure

```mermaid
classDiagram
    class SparkTTS {
        +inference(text, prompt_speech, prompt_text, gender, pitch, speed)
    }
    
    class CLI {
        +parse_args()
        +run_tts(args)
    }
    
    class WebUI {
        +build_ui(model_dir, device)
        +voice_clone(text, prompt_text, prompt_wav_upload, prompt_wav_record)
        +voice_creation(text, gender, pitch, speed)
    }
    
    class TokenParser {
        +static gender(gender)
        +static mel_level(level)
        +static speed_level(level)
    }
    
    CLI --> SparkTTS : uses
    WebUI --> SparkTTS : uses
    SparkTTS --> TokenParser : uses
```

Sources: [cli/inference.py:16-117](), [webui.py:16-269](), [sparktts/utils/token_parser.py:1-188]()

## Interface Parameters

All interfaces support the following core parameters:

1. **Text Input**
   - The text to be synthesized into speech

2. **Voice Cloning Parameters**
   - `prompt_speech`: Reference audio for voice cloning
   - `prompt_text`: Transcript of the reference audio (optional)

3. **Voice Creation Parameters**
   - `gender`: "male" or "female"
   - `pitch`: Voice pitch level ("very_low" to "very_high")
   - `speed`: Speaking rate ("very_low" to "very_high")

In the Web UI, pitch and speed parameters are presented as sliders with values 1-5, which are mapped to text values internally.

Sources: [cli/inference.py:28-61](), [webui.py:51-65](), [webui.py:99-135](), [sparktts/utils/token_parser.py:22-28]()

## Hardware and Platform Compatibility

All interfaces support multiple hardware configurations:

- CUDA-capable GPUs (recommended)
- Apple Silicon with MPS (Metal Performance Shaders)
- CPU (for development and testing, with reduced performance)

The interfaces automatically detect the available hardware and configure themselves appropriately.

Sources: [cli/inference.py:72-84](), [webui.py:34-45]()

---

