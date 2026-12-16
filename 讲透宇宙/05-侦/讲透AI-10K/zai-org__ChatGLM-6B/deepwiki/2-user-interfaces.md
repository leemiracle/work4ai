<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM-6B · page 2 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli_demo.py](cli_demo.py)
- [resources/cli-demo.png](resources/cli-demo.png)
- [resources/web-demo.png](resources/web-demo.png)

</details>



This document covers all available user interfaces for interacting with ChatGLM-6B models, including command-line, web-based, and programmatic interfaces. These interfaces provide different interaction modalities for various use cases, from development and testing to production deployment.

For information about model deployment and hardware configuration, see [Model Deployment](#3). For details about the core model implementation and loading strategies, see [Overview](#1).

## Interface Architecture Overview

ChatGLM-6B provides multiple interface layers that allow users to interact with the model through different channels. All interfaces share common underlying components while providing distinct user experiences.

### Core Interface Components

```mermaid
graph TB
    subgraph "Model Layer"
        TOKENIZER["AutoTokenizer.from_pretrained()"]
        MODEL["AutoModel.from_pretrained()"]
        STREAM_CHAT["model.stream_chat()"]
    end
    
    subgraph "Interface Layer"
        CLI["cli_demo.py"]
        WEB_GRADIO["web_demo.py"]
        WEB_STREAMLIT["web_demo2.py"]
        WEB_OLD["web_demo_old.py"]
        API["api.py"]
        VISION_CLI["cli_demo_vision.py"]
        VISION_WEB["web_demo_vision.py"]
    end
    
    subgraph "User Input"
        TERMINAL["Terminal Input"]
        BROWSER["Browser Interface"]
        HTTP["HTTP Requests"]
        IMAGES["Image + Text Input"]
    end
    
    TOKENIZER --> CLI
    TOKENIZER --> WEB_GRADIO
    TOKENIZER --> WEB_STREAMLIT
    TOKENIZER --> API
    TOKENIZER --> VISION_CLI
    TOKENIZER --> VISION_WEB
    
    MODEL --> CLI
    MODEL --> WEB_GRADIO
    MODEL --> WEB_STREAMLIT
    MODEL --> API
    MODEL --> VISION_CLI
    MODEL --> VISION_WEB
    
    STREAM_CHAT --> CLI
    STREAM_CHAT --> WEB_GRADIO
    STREAM_CHAT --> WEB_STREAMLIT
    STREAM_CHAT --> API
    
    TERMINAL --> CLI
    BROWSER --> WEB_GRADIO
    BROWSER --> WEB_STREAMLIT
    BROWSER --> WEB_OLD
    HTTP --> API
    IMAGES --> VISION_CLI
    IMAGES --> VISION_WEB
```

**Sources:** [README.md:185-240](), [cli_demo.py:1-59]()

### Interface Types and Use Cases

| Interface Type | File | Framework | Primary Use Case |
|---------------|------|-----------|------------------|
| Command Line | `cli_demo.py` | Native Python | Development, testing, terminal environments |
| Web (Primary) | `web_demo.py` | Gradio | Interactive web demonstrations |
| Web (Alternative) | `web_demo2.py` | Streamlit | Alternative web interface |
| Web (Legacy) | `web_demo_old.py` | Gradio | Backward compatibility |
| REST API | `api.py` | FastAPI | Programmatic integration |
| Vision CLI | `cli_demo_vision.py` | Native Python | Multimodal terminal interaction |
| Vision Web | `web_demo_vision.py` | Gradio | Multimodal web interface |

**Sources:** [README.md:185-240]()

## Command Line Interface

The CLI interface provides terminal-based interaction through [cli_demo.py:1-59](). It implements a continuous conversation loop with streaming response display and conversation history management.

### CLI Core Components

```mermaid
graph LR
    subgraph "CLI Flow"
        MAIN["main()"]
        INPUT["input() loop"]
        COMMANDS["Command Processing"]
        STREAM["Stream Response"]
        HISTORY["History Management"]
    end
    
    subgraph "Model Integration"
        TOKENIZER_LOAD["AutoTokenizer.from_pretrained()"]
        MODEL_LOAD["AutoModel.from_pretrained().half().cuda()"]
        STREAM_CHAT["model.stream_chat()"]
    end
    
    subgraph "User Commands"
        CLEAR_CMD["'clear' command"]
        STOP_CMD["'stop' command"]
        QUERY["Text queries"]
    end
    
    MAIN --> INPUT
    INPUT --> COMMANDS
    COMMANDS --> CLEAR_CMD
    COMMANDS --> STOP_CMD
    COMMANDS --> QUERY
    
    QUERY --> STREAM_CHAT
    STREAM_CHAT --> STREAM
    STREAM --> HISTORY
    
    TOKENIZER_LOAD --> STREAM_CHAT
    MODEL_LOAD --> STREAM_CHAT
    
    CLEAR_CMD --> HISTORY
```

**Sources:** [cli_demo.py:29-58]()

### CLI Implementation Details

The CLI interface loads the model components at startup:

```python
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).half().cuda()
```

The main interaction loop in [cli_demo.py:33-54]() handles:

- **User Input Processing**: Accepts text queries through `input()` 
- **Command Recognition**: Processes `clear` and `stop` commands
- **Streaming Response**: Uses `model.stream_chat()` for real-time output
- **History Management**: Maintains conversation context across turns
- **Signal Handling**: Supports interruption via SIGINT

### CLI Commands

| Command | Function | Implementation |
|---------|----------|----------------|
| `clear` | Reset conversation history | `history = []` and screen clear |
| `stop` | Exit program | Break from main loop |
| Text input | Generate response | Pass to `model.stream_chat()` |

**Sources:** [cli_demo.py:35-41]()

### CLI Display Management

The interface includes a display management system in [cli_demo.py:42-54]() that:

- Clears screen periodically during streaming (every 8 tokens)
- Uses `build_prompt()` to format conversation history
- Handles cross-platform screen clearing (`cls` for Windows, `clear` for Unix)
- Provides visual feedback through `flush=True` output

**Sources:** [cli_demo.py:16-21](), [cli_demo.py:48-54]()

## Web Interfaces

ChatGLM-6B provides multiple web-based interfaces for browser interaction, each using different web frameworks and offering distinct user experiences.

### Web Interface Architecture

```mermaid
graph TB
    subgraph "Web Frameworks"
        GRADIO["Gradio Framework"]
        STREAMLIT["Streamlit Framework"]
        GRADIO_OLD["Gradio (Legacy)"]
    end
    
    subgraph "Web Demo Files"
        WEB_DEMO["web_demo.py"]
        WEB_DEMO2["web_demo2.py"]
        WEB_OLD["web_demo_old.py"]
    end
    
    subgraph "Features"
        TYPEWRITER["Typewriter Effect"]
        PARAMS["Parameter Controls"]
        HISTORY_UI["Chat History UI"]
        SHARE["Public Sharing"]
    end
    
    subgraph "Deployment"
        LOCAL["Local Server"]
        PUBLIC["Public Access"]
        BROWSER["Browser Interface"]
    end
    
    GRADIO --> WEB_DEMO
    STREAMLIT --> WEB_DEMO2
    GRADIO_OLD --> WEB_OLD
    
    WEB_DEMO --> TYPEWRITER
    WEB_DEMO --> PARAMS
    WEB_DEMO --> HISTORY_UI
    
    WEB_DEMO --> LOCAL
    WEB_DEMO2 --> LOCAL
    WEB_OLD --> LOCAL
    
    LOCAL --> BROWSER
    PUBLIC --> BROWSER
    
    WEB_DEMO --> SHARE
```

**Sources:** [README.md:194-207]()

### Primary Web Demo (Gradio)

The main web interface [web_demo.py]() uses the Gradio framework and provides:

- **Typewriter Effect**: Real-time streaming response display
- **Parameter Configuration**: Adjustable generation parameters
- **Chat History**: Multi-turn conversation management
- **Public Sharing**: Optional public URL generation

Launch command:
```bash
python web_demo.py
```

The interface runs a web server accessible through browsers, with default configuration using `share=False` for better performance. The README notes that enabling `share=True` routes traffic through Gradio servers, which degrades the typewriter experience.

**Sources:** [README.md:198-204]()

### Alternative Web Demo (Streamlit)

The Streamlit-based interface [web_demo2.py]() provides an alternative web framework implementation. This was contributed by the community and offers a different user experience paradigm.

**Sources:** [README.md:206]()

### Legacy Web Demo

The legacy interface [web_demo_old.py]() maintains backward compatibility for older deployment scenarios or different feature requirements.

**Sources:** File reference from architecture diagrams

### Web Interface Features

| Feature | Primary Demo | Streamlit Demo | Legacy Demo |
|---------|-------------|----------------|-------------|
| Framework | Gradio | Streamlit | Gradio (old) |
| Typewriter Effect | ✓ | - | - |
| Parameter Controls | ✓ | ✓ | ✓ |
| Public Sharing | ✓ | - | ✓ |
| Multi-turn Chat | ✓ | ✓ | ✓ |

**Sources:** [README.md:194-207]()

## Vision Capabilities

ChatGLM-6B includes multimodal interfaces that support image understanding through VisualGLM-6B integration. These interfaces extend the base functionality to handle both text and image inputs.

### Vision Interface Components

```mermaid
graph TB
    subgraph "Vision Models"
        VISUAL_GLM["VisualGLM-6B"]
        SWISS_ARMY["SwissArmyTransformer"]
        TORCHVISION["torchvision"]
    end
    
    subgraph "Vision Interfaces"
        CLI_VISION["cli_demo_vision.py"]
        WEB_VISION["web_demo_vision.py"]
    end
    
    subgraph "Input Types"
        TEXT_INPUT["Text Queries"]
        IMAGE_INPUT["Image Files"]
        MULTIMODAL["Text + Image"]
    end
    
    subgraph "Processing"
        IMAGE_PROC["Image Processing"]
        TEXT_PROC["Text Processing"]
        FUSION["Multimodal Fusion"]
    end
    
    VISUAL_GLM --> CLI_VISION
    VISUAL_GLM --> WEB_VISION
    SWISS_ARMY --> VISUAL_GLM
    TORCHVISION --> VISUAL_GLM
    
    TEXT_INPUT --> CLI_VISION
    IMAGE_INPUT --> CLI_VISION
    MULTIMODAL --> CLI_VISION
    
    TEXT_INPUT --> WEB_VISION
    IMAGE_INPUT --> WEB_VISION
    MULTIMODAL --> WEB_VISION
    
    CLI_VISION --> IMAGE_PROC
    CLI_VISION --> TEXT_PROC
    WEB_VISION --> IMAGE_PROC
    WEB_VISION --> TEXT_PROC
    
    IMAGE_PROC --> FUSION
    TEXT_PROC --> FUSION
```

**Sources:** [README.md:66-70]()

### Vision Interface Requirements

The vision interfaces require additional dependencies beyond the base ChatGLM-6B installation:

- **SwissArmyTransformer**: Core framework for VisualGLM-6B
- **torchvision**: Image processing capabilities

These dependencies must be installed separately before using the vision demos.

**Sources:** [README.md:70]()

### Vision Demo Usage

The vision capabilities are accessible through two interfaces:

1. **CLI Vision Demo**: [cli_demo_vision.py]() for terminal-based multimodal interaction
2. **Web Vision Demo**: [web_demo_vision.py]() for browser-based multimodal interaction

Both interfaces support image understanding tasks combined with conversational capabilities, extending the base ChatGLM-6B functionality to multimodal scenarios.

**Sources:** [README.md:70]()

## REST API Service

The REST API provides programmatic access to ChatGLM-6B through HTTP endpoints, enabling integration with external applications and services.

### API Architecture

```mermaid
graph LR
    subgraph "API Stack"
        FASTAPI["FastAPI Framework"]
        UVICORN["Uvicorn Server"]
        API_PY["api.py"]
    end
    
    subgraph "HTTP Interface"
        POST_ENDPOINT["POST /"]
        JSON_REQUEST["JSON Request"]
        JSON_RESPONSE["JSON Response"]
    end
    
    subgraph "Request Processing"
        PROMPT_PROC["Prompt Processing"]
        HISTORY_PROC["History Processing"]
        MODEL_CALL["Model Inference"]
        RESPONSE_FORMAT["Response Formatting"]
    end
    
    subgraph "Model Integration"
        TOKENIZER_API["AutoTokenizer"]
        MODEL_API["AutoModel"]
        CHAT_API["model.chat()"]
    end
    
    FASTAPI --> API_PY
    UVICORN --> FASTAPI
    
    API_PY --> POST_ENDPOINT
    POST_ENDPOINT --> JSON_REQUEST
    JSON_REQUEST --> PROMPT_PROC
    JSON_REQUEST --> HISTORY_PROC
    
    PROMPT_PROC --> MODEL_CALL
    HISTORY_PROC --> MODEL_CALL
    MODEL_CALL --> CHAT_API
    
    TOKENIZER_API --> CHAT_API
    MODEL_API --> CHAT_API
    
    CHAT_API --> RESPONSE_FORMAT
    RESPONSE_FORMAT --> JSON_RESPONSE
```

**Sources:** [README.md:220-239]()

### API Deployment

The API service requires additional dependencies:
```bash
pip install fastapi uvicorn
```

Launch the service:
```bash
python api.py
```

The service deploys on localhost port 8000 by default.

**Sources:** [README.md:221-224]()

### API Request Format

The API accepts POST requests to the root endpoint with JSON payload:

```bash
curl -X POST "http://127.0.0.1:8000" \
     -H 'Content-Type: application/json' \
     -d '{"prompt": "你好", "history": []}'
```

**Request Fields:**
- `prompt`: String containing the user query
- `history`: Array of previous conversation turns

**Sources:** [README.md:225-230]()

### API Response Format

The API returns structured JSON responses:

```json
{
  "response": "你好👋！我是人工智能助手 ChatGLM-6B，很高兴见到你，欢迎问我任何问题。",
  "history": [["你好", "你好👋！我是人工智能助手 ChatGLM-6B，很高兴见到你，欢迎问我任何问题。"]],
  "status": 200,
  "time": "2023-03-23 21:38:40"
}
```

**Response Fields:**
- `response`: Generated model response string
- `history`: Updated conversation history array
- `status`: HTTP status code
- `time`: Response timestamp

**Sources:** [README.md:231-239]()

### API Integration Patterns

The REST API enables various integration patterns:

- **Microservice Architecture**: Embed ChatGLM-6B as a service component
- **Application Integration**: Add conversational AI to existing applications
- **Batch Processing**: Process multiple queries programmatically
- **Cross-Platform Access**: Access from any HTTP-capable environment

**Sources:** [README.md:220-239]()

---

