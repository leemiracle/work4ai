<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page Experimental Server · fetched 2026-11-22 -->

# Experimental Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Experimental Server is a high-level Python-based component designed to provide a vLLM-style API and an OpenAI-compatible HTTP interface for TensorRT-Edge-LLM. Located under `experimental/server`, it leverages the `llm_loader` infrastructure to manage model loading, engine building, and inference execution, abstracting the underlying C++ runtime for ease of use in web services, rapid prototyping, and agentic integrations [README.md:34-42]().

## Overview and Purpose

The primary goal of the experimental server is to bridge the gap between the high-performance C++ core and standard web protocols. It allows developers to interact with models deployed on NVIDIA edge platforms using familiar tools and libraries that support the OpenAI Chat Completions API, audio endpoints, and structured tool-calling.

### Key Features
*   **OpenAI-Compatible Endpoint**: Implements the `/v1/chat/completions` REST API for text and multimodal interactions [README.md:20-21]().
*   **Audio Endpoints**: Provides `/v1/audio/speech` (TTS) and `/v1/audio/transcriptions` (ASR) endpoints supporting streaming and offline execution [README.md:23-24]().
*   **Media Handling**: Supports image and video inputs for vision-language models [README.md:23-24]().
*   **Tool-Calling and Structured Output**: Supports advanced LLM features including function calling and guided decoding via xgrammar [README.md:20-21]().
*   **High-Level Python LLM API**: Provides a simplified programmatic interface (`LLM` class) for model interaction within Python scripts [README.md:37-40]().
*   **Automated Pipeline**: Handles the transition from HuggingFace checkpoints to optimized TensorRT engines via `llm_loader` and `AutoModel` [README.md:34-34]().

**Sources:** [README.md:16-24](), [README.md:34-42]()

---

## System Architecture

The server acts as a FastAPI-based wrapper around the `llm_loader` frontend and the C++ `llm_inference` execution binary. It orchestrates the data flow from HTTP requests down to hardware-accelerated TensorRT inference kernels.

### Request Data Flow and Code Mapping

The following diagram illustrates how a natural language request maps to code entities across the Python and C++ layers:

**Title: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserChatRequest"]
    end

    subgraph "CodeEntitySpace"
        B["FastAPI:/v1/chat/completions"]
        C["LLM:generate()"]
        D["llm_loader:AutoModel"]
        E["llm_inference:Binary"]
        F["edgellmCore:EngineExecutor"]
        G["TensorRT:Engine"]
    end

    A -->|POST| B
    B -->|Calls| C
    C -->|Uses| D
    D -->|Spawns| E
    E -->|Loads| F
    F -->|Executes| G
```
**Sources:** [README.md:34-44](), [README.md:53-55]()

---

## Key Components

### 1. OpenAI-Compatible HTTP Server
The server implementation uses FastAPI to expose endpoints that mirror the OpenAI specification, facilitating seamless integration with existing orchestration frameworks.

*   **Chat Completions**: `/v1/chat/completions` handles text, image, and video payloads.
*   **Audio Processing**: `/v1/audio/speech` and `/v1/audio/transcriptions` handle speech synthesis and transcription tasks.
*   **Request Validation**: Parses JSON payloads containing messages, model identifiers, sampling parameters (`temperature`, `top_p`), `logit_bias`, and tool definitions.
*   **Streaming**: Delivers token chunks in real-time via Server-Sent Events (SSE).

### 2. High-Level Python LLM API
The `LLM` class provides a programmatic interface for Python applications, removing the need to manage C++ subprocesses or JSON files manually.

*   **Initialization**: `LLM(model_path, ...)` resolves the model configuration, triggers engine building if necessary, and initializes runtime resources [README.md:34-42]().
*   **Generation**: `LLM.generate(prompts, sampling_params)` executes synchronous or asynchronous inference runs.

### 3. Integration with `llm_loader`
The server delegates checkpoint parsing and engine generation to `llm_loader`. It dispatches execution paths using `AutoModel.from_pretrained` across supported architectures [README.md:34-34]().

**Title: Server Component Interaction Sequence**
```mermaid
sequenceDiagram
    participant Client as "Client"
    participant FastAPI as "FastAPI:/v1/chat/completions"
    participant LLMAPI as "LLM:generate()"
    participant Loader as "llm_loader:AutoModel"
    participant Runtime as "llm_inference:Process"

    Client->>FastAPI: POST /v1/chat/completions
    FastAPI->>LLMAPI: generate(request_data)
    Note over LLMAPI, Loader: Check existing TensorRT engine
    LLMAPI->>Loader: load_and_build()
    Loader-->>LLMAPI: Engine Artifact Path
    LLMAPI->>Runtime: Start Subprocess (stdin/stdout)
    Runtime->>LLMAPI: Initialization Ready Signal
    LLMAPI->>Runtime: Write JSON I/O Payload
    Runtime-->>LLMAPI: Streamed Token Output
    LLMAPI-->>FastAPI: Yield Chunks
    FastAPI-->>Client: Server-Sent Events (SSE)
```
**Sources:** [README.md:34-44](), [README.md:53-55]()

---

## Utilities and Formatting

The server and underlying runtime use shared utilities for string formatting and error reporting. The `trt_edgellm::format::fmtstr` function provides a safe formatting wrapper utilized across C++ components to generate status logs for the Python server bridge [cpp/common/stringUtils.h:35-35](), [cpp/common/stringUtils.cpp:60-75]().

### String Formatting Logic
The string construction utility `vformat` performs safe memory allocation [cpp/common/stringUtils.cpp:38-58]():
1.  Calculates required buffer length via `vsnprintf` using `va_copy` [cpp/common/stringUtils.cpp:40-42]().
2.  Allocates a `std::string` buffer matching the calculated size plus null terminator [cpp/common/stringUtils.cpp:51-51]().
3.  Writes formatted text using `std::vsnprintf` [cpp/common/stringUtils.cpp:52-54]().
4.  Resizes the string to match the final output length [cpp/common/stringUtils.cpp:55-55]().

**Sources:** [cpp/common/stringUtils.h:35-35](), [cpp/common/stringUtils.cpp:38-75]()

---

## Configuration and Deployment

The server is configurable via CLI arguments or environment variables:
*   **Model Path**: Target directory containing model checkpoints or engines.
*   **Host/Port**: Network binding parameters for the HTTP server.
*   **Precision**: Target quantization mode (`FP8`, `NVFP4`, `INT4`) passed down to `llm_loader` [README.md:41-41]().

### Example Server Launch
Launch the experimental server using the module interface:
```bash
python3 -m tensorrt_edgellm.experimental.server --model_dir <path_to_model> --port 8000
```

## Implementation Summary

| Component | Responsibility |
| :--- | :--- |
| **FastAPI App** | Manages HTTP routing, request validation, and CORS policies. |
| **Streaming Handler** | Orchestrates Server-Sent Events (SSE) for low-latency token delivery. |
| **Process Manager** | Controls the lifecycle of the underlying C++ `llm_inference` subprocess. |
| **JSON Bridge** | Maps OpenAI-compliant JSON structures into the internal JSON schema expected by `llm_inference` [README.md:43-43](). |
| **StringUtils** | Provides `fmtstr` for safe formatting and logging across the C++ bridge [cpp/common/stringUtils.h:35-35](). |

**Sources:** [README.md:16-43](), [cpp/common/stringUtils.h:35-35](), [cpp/common/stringUtils.cpp:60-75]()

---

