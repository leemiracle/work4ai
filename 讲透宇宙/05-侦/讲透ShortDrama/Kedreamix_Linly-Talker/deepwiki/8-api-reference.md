<!-- source: DeepWiki mcp.deepwiki.com · repo Kedreamix/Linly-Talker · page 8 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_zh.md
- api/README.md
- api/llm_api.py
- api/llm_client.py
- api/requirements.txt
- api/talker_api.py
- api/talker_client.py
- api/tts_api.py
- api/tts_client.py
- docs/Alipay.jpg
- docs/WeChatpay.jpg

</details>



This document provides comprehensive information on the API interfaces available in the Linly-Talker system. These APIs enable programmatic access to the core functionalities of Linly-Talker, including large language model text generation (LLM), text-to-speech conversion (TTS), and talking face generation (Talker). For general information about the Linly-Talker system, see [System Architecture](#2).

## API Architecture Overview

The Linly-Talker system exposes three independent API services, each responsible for different aspects of the digital human dialogue system. These APIs are implemented using FastAPI and can be accessed via HTTP requests.

```mermaid
graph TD
    subgraph "Client Applications"
        client["Client Application"]
    end
    
    subgraph "Linly-Talker API Services"
        llm_api["LLM API\n(Port 8002)"]
        tts_api["TTS API\n(Port 8001)"]
        talker_api["Talker API\n(Port 8003)"]
    end
    
    subgraph "Processing Components"
        llm["LLM Models\n(Linly, Qwen, ChatGPT, etc.)"]
        tts["TTS Models\n(EdgeTTS, PaddleTTS, etc.)"]
        talker["Talker Models\n(SadTalker, Wav2Lip, etc.)"]
    end
    
    client --> llm_api
    client --> tts_api
    client --> talker_api
    
    llm_api --> llm
    tts_api --> tts
    talker_api --> talker
```

Sources: [api/README.md:12-143](). [api/llm_api.py:1-109](), [api/tts_api.py:1-100](), [api/talker_api.py:1-75]()

## API Services

Each API service has two main endpoints:
1. **Model Change Endpoint**: To switch between different models for the specific service
2. **Generation Endpoint**: To process requests and generate outputs (text, speech, or video)

### Common API Workflow

```mermaid
sequenceDiagram
    participant Client
    participant API as "API Service"
    participant Model as "Model Processor"
    
    Client->>API: POST /change_model (model_name)
    API->>Model: Load Selected Model
    Model-->>API: Model Loaded
    API-->>Client: Model Change Confirmation
    
    Client->>API: POST /response (with parameters)
    API->>Model: Process Request
    Model-->>API: Generated Output
    API-->>Client: Return Output (text/audio/video)
```

Sources: [api/llm_api.py:29-97](), [api/tts_api.py:42-193](), [api/talker_api.py:46-146]()

## 1. LLM API

The LLM API provides access to various large language models for text generation. It enables the selection of different models and processing of text generation requests.

### Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/llm_change_model/` | POST | Change the active LLM model |
| `/llm_response/` | POST | Generate text responses using the active model |

### Supported Models

| Model Name | Description | API Key Required |
|------------|-------------|------------------|
| `Linly` | Linly-AI model (Chinese-LLaMA-2-7B) | No |
| `Qwen` | Qwen 1.8B Chat model | No |
| `Qwen2` | Qwen 1.5 0.5B Chat model | No |
| `Gemini` | Google's Gemini Pro model | Yes (Gemini API Key) |
| `ChatGLM` | THUDM's ChatGLM3-6B model | No |
| `ChatGPT` | OpenAI's GPT models | Yes (OpenAI API Key) |
| `GPT4Free` | Free GPT4 alternative | No |
| `Direct Reply` | No LLM, directly replies with input | No |

### LLM API Request Parameters

For the `/llm_response/` endpoint:

```json
{
    "question": "请问什么是FastAPI？",
    "model_name": "Linly",
    "gemini_apikey": "",
    "openai_apikey": "",
    "proxy_url": null
}
```

### Example Usage

```mermaid
graph TD
    subgraph "LLM API Workflow"
        client["Client"]
        change_model["POST /llm_change_model/\nModel: Qwen"]
        llm_response["POST /llm_response/\nQuestion: 'What is FastAPI?'"]
        response["Response:\n'FastAPI is a modern Python web framework...'"]
    end
    
    client --> change_model
    change_model --> llm_response
    llm_response --> response
    response --> client
```

Sources: [api/llm_api.py:8-97](), [api/llm_client.py:1-55]()

## 2. TTS API

The TTS API provides access to various text-to-speech models for converting text to audio. It supports multiple TTS models with different voice styles and capabilities, including voice cloning.

### Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/tts_change_model/` | POST | Change the active TTS model |
| `/tts_response/` | POST | Generate speech from text using the active model |

### Supported Models

| Model Name | Description | Voice Cloning Support |
|------------|-------------|----------------------|
| `EdgeTTS` | Microsoft Edge TTS (online) | No |
| `PaddleTTS` | PaddleSpeech TTS (offline) | No |
| `GPT-SoVITS克隆声音` | GPT-SoVITS voice cloning | Yes |
| `CosyVoice-SFT模式` | CosyVoice SFT mode | No |
| `CosyVoice-克隆翻译模式` | CosyVoice cloning and translation | Yes |

### TTS API Request Format

The TTS API accepts both form data (for file uploads) and JSON parameters. Key parameters include:

| Parameter | Description | Applicable Models |
|-----------|-------------|------------------|
| `text` | Text to convert to speech | All models |
| `voice` | Voice ID (for EdgeTTS) | EdgeTTS |
| `rate`, `volume`, `pitch` | Voice properties | EdgeTTS |
| `am`, `voc`, `lang` | Model parameters | PaddleTTS |
| `prompt_text`, `ref_audio` | Reference for voice cloning | GPT-SoVITS, CosyVoice |
| `cosyvoice_mode` | Mode for CosyVoice | CosyVoice models |

### Example Usage

```mermaid
graph TD
    subgraph "TTS API Workflow"
        client["Client"]
        change_model["POST /tts_change_model/\nModel: EdgeTTS"]
        tts_response["POST /tts_response/\nText: 'Hello, I am Linly-Talker'"]
        audio_file["Response: Audio File (.wav)"]
    end
    
    client --> change_model
    change_model --> tts_response
    tts_response --> audio_file
    audio_file --> client
```

Sources: [api/tts_api.py:1-193](), [api/tts_client.py:1-98]()

## 3. Talker API

The Talker API provides access to models that generate talking face videos from images and audio. It supports multiple talking face generation models with different capabilities and quality levels.

### Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/talker_change_model/` | POST | Change the active Talker model |
| `/talker_response/` | POST | Generate talking face videos using the active model |

### Supported Models

| Model Name | Description | Features |
|------------|-------------|----------|
| `SadTalker` | Single image animation | High quality, flexible |
| `Wav2Lip` | Lip sync model | Standard quality |
| `Wav2Lipv2` | Enhanced Wav2Lip | Higher resolution (288×288) |
| `NeRFTalk` | NeRF-based animation | Person-specific, high quality |

### Talker API Request Format

The Talker API accepts multipart form data with files and parameters:

#### Required Files:
- `source_image`: Image file containing the face to animate
- `driven_audio`: Audio file that will drive the animation

#### Key Parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `preprocess_type` | Face preprocessing method | `crop` |
| `is_still_mode` | Enable still mode | `False` |
| `enhancer` | Use face enhancer | `False` |
| `size_of_image` | Output image size | `256` |
| `pose_style` | Head pose style | `0` |
| `facerender` | Face rendering method | `facevid2vid` |
| `exp_weight` | Expression weight | `1.0` |
| `blink_every` | Enable eye blinking | `True` |
| `fps` | Frames per second | `30` |

### Example Usage

```mermaid
graph TD
    subgraph "Talker API Workflow"
        client["Client"]
        change_model["POST /talker_change_model/\nModel: SadTalker"]
        prepare_files["Prepare Files:\n- source_image.jpg\n- driven_audio.wav"]
        talker_response["POST /talker_response/\n(with files and parameters)"]
        video_file["Response: Video File (.mp4)"]
    end
    
    client --> change_model
    client --> prepare_files
    prepare_files --> talker_response
    change_model --> talker_response
    talker_response --> video_file
    video_file --> client
```

Sources: [api/talker_api.py:1-146](), [api/talker_client.py:1-85]()

## 4. Complete Pipeline Example

The following sequence diagram illustrates how all three APIs can be used together to create a complete digital human dialogue system:

```mermaid
sequenceDiagram
    participant Client
    participant LLM_API
    participant TTS_API
    participant Talker_API
    
    Note over Client: Setup phase
    Client->>LLM_API: POST /llm_change_model/ (model: "Qwen")
    Client->>TTS_API: POST /tts_change_model/ (model: "EdgeTTS")
    Client->>Talker_API: POST /talker_change_model/ (model: "SadTalker")
    
    Note over Client: Processing phase
    Client->>LLM_API: POST /llm_response/ (question: "What is AI?")
    LLM_API->>Client: Return text response
    
    Client->>TTS_API: POST /tts_response/ (text: LLM response)
    TTS_API->>Client: Return audio file
    
    Client->>Talker_API: POST /talker_response/ (source_image + audio file)
    Talker_API->>Client: Return talking face video
    
    Note over Client: Display video to user
```

Sources: [api/README.md:14-143](), [api/llm_client.py:1-55](), [api/tts_client.py:1-98](), [api/talker_client.py:1-85]()

## 5. API Implementation Details

### API Server Implementation Structure

```mermaid
graph TD
    subgraph "API Implementation"
        api_file["API Python File\n(e.g., llm_api.py)"]
        model_load["Model Loading Logic"]
        request_handler["Request Processing Logic"]
        response_generator["Response Generation Logic"]
        memory_mgmt["Memory Management"]
    end
    
    api_file --> model_load
    api_file --> request_handler
    api_file --> response_generator
    api_file --> memory_mgmt
    
    model_load -.- |"clear_memory()"| memory_mgmt
    request_handler -.- |"Process input parameters"| response_generator
```

Each API server is implemented as a FastAPI application with:
- Model management (loading, changing, clearing)
- Request handling and parameter validation
- Response generation and formatting
- Memory management to prevent resource leaks

Sources: [api/llm_api.py:1-109](), [api/tts_api.py:1-193](), [api/talker_api.py:1-146]()

### Client Implementation Structure

Each API has a corresponding client implementation demonstrating how to:
1. Connect to the API endpoint
2. Change models
3. Format and send requests
4. Process responses

For example, the LLM client ([api/llm_client.py:1-55]()) shows how to:
- Change the LLM model: `change_model(model_name, gemini_apikey, openai_apikey, proxy_url)`
- Request text generation: `request_llm_response(payload)`

Similar patterns are implemented in the TTS client ([api/tts_client.py:1-98]()) and Talker client ([api/talker_client.py:1-85]()).

## 6. Installation and Setup

To use the Linly-Talker APIs, you need to:

1. Install required dependencies:
   ```bash
   pip install -r api/requirements.txt
   ```

2. Start each API service separately:

   ```bash
   # Start LLM API
   python api/llm_api.py
   # Or: fastapi dev api/llm_api.py --host 0.0.0.0 --port 8002
   
   # Start TTS API
   python api/tts_api.py
   # Or: fastapi dev api/tts_api.py --host 0.0.0.0 --port 8001
   
   # Start Talker API
   python api/talker_api.py
   # Or: fastapi dev api/talker_api.py --host 0.0.0.0 --port 8003
   ```

3. Access API documentation:
   - LLM API: [http://localhost:8002/docs](http://localhost:8002/docs)
   - TTS API: [http://localhost:8001/docs](http://localhost:8001/docs)
   - Talker API: [http://localhost:8003/docs](http://localhost:8003/docs)

Sources: [api/README.md:3-10](), [api/README.md:16-151]()

## 7. Error Handling and Troubleshooting

The Linly-Talker APIs implement consistent error handling patterns:

1. **HTTP Status Codes**:
   - `200`: Successful operation
   - `400`: Bad request (invalid parameters)
   - `500`: Server error (model loading or processing failure)

2. **Error Responses**: JSON formatted with `detail` field describing the error

3. **Common Errors**:
   - Model loading failures (missing files or dependencies)
   - Invalid request parameters
   - API key validation issues (for models requiring keys)
   - Resource allocation issues (out of memory)

Each API implements memory management to prevent resource leaks, particularly for GPU memory:

```python
async def clear_memory():
    """Asynchronous function to clear GPU memory."""
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()
```

Sources: [api/llm_api.py:98-105](), [api/tts_api.py:37-44](), [api/talker_api.py:37-44]()

## 8. API Response Formats

### LLM API Response
```json
{
    "answer": "FastAPI is a modern, fast web framework for building APIs with Python..."
}
```

### TTS API Response
Binary audio data (WAV format) with appropriate Content-Type header.

### Talker API Response
Binary video data (MP4 format) with appropriate Content-Type header.

Sources: [api/llm_api.py:79-96](), [api/tts_api.py:176-193](), [api/talker_api.py:123-146]()

## 9. Security Considerations

The current API implementation provides basic functionality without authentication. For production use, consider implementing:

1. API authentication (API keys, OAuth, etc.)
2. Rate limiting to prevent abuse
3. Input validation and sanitization
4. HTTPS encryption for secure communication
5. Access control for sensitive operations

Sources: [api/README.md:142-143]()

---

