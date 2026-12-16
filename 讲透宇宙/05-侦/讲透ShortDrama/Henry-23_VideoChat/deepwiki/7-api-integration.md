<!-- source: DeepWiki mcp.deepwiki.com · repo Henry-23/VideoChat · page 7 API Integration · fetched 2026-11-12 -->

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