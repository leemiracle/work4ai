<!-- source: DeepWiki mcp.deepwiki.com · repo lm-sys/FastChat · page 4 Web Interface · fetched 2026-11-19 -->

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/arena.md](docs/arena.md)
- [fastchat/serve/gradio_block_arena_vision.py](fastchat/serve/gradio_block_arena_vision.py)
- [fastchat/serve/gradio_block_arena_vision_anony.py](fastchat/serve/gradio_block_arena_vision_anony.py)
- [fastchat/serve/gradio_block_arena_vision_named.py](fastchat/serve/gradio_block_arena_vision_named.py)
- [fastchat/serve/gradio_web_server.py](fastchat/serve/gradio_web_server.py)
- [fastchat/serve/gradio_web_server_multi.py](fastchat/serve/gradio_web_server_multi.py)

</details>



The Web Interface in FastChat provides the user-facing components for interacting with large language models through browser-based interfaces. This document covers the web UI implementation built using Gradio, a Python library for creating interactive interfaces for machine learning models.

For information about the controller and model workers that the web interface communicates with, see [Controller](#3.1) and [Model Workers](#3.2).

## Architecture Overview

The Web Interface is part of FastChat's serving system, following a controller-worker architecture where the UI layer communicates with language models through a central controller or external API providers.

### Web Interface Architecture Diagram

```mermaid
graph TD
    User(("User")) --> WebUI["Web Interface (Gradio)"]
    WebUI --> Controller["Controller\n(/get_worker_address)"]
    Controller --> MW1["Model Worker 1"]
    Controller --> MW2["Model Worker 2"]
    
    WebUI --> APIProv["API Providers\n(api_provider.py)"]
    APIProv --> OAI["OpenAI API"]
    APIProv --> ANT["Anthropic API"]
    APIProv --> GEM["Gemini API"]
    
    MW1 --> Model1["LLM 1"]
    MW2 --> Model2["LLM 2"]
    
    WebUI --> State["State Class"]
    WebUI --> ConvTemp["Conversation Templates"]
    WebUI --> Logger["Remote Logger"]
```

Sources: [fastchat/serve/gradio_web_server.py:1-123](), [fastchat/serve/api_provider.py:1-30]()

## Web Interface Types

FastChat provides multiple types of web interfaces to serve different needs:

### Single Model Interface
The single model interface (`gradio_web_server.py`) provides a straightforward chat experience with one language model. It handles the lifecycle of a single conversation, including model discovery via the controller and response streaming.

For details, see [Gradio Web Server](#4.1).

### Chatbot Arena
The multi-tab arena interface (`gradio_web_server_multi.py`) facilitates model comparison and benchmarking through several modes:

```mermaid
graph TD
    MultiUI["Multi-Tab UI\n(gradio_web_server_multi.py)"] --> AnonArena["Anonymous Arena\n(arena_anony.py)"]
    MultiUI --> NamedArena["Named Arena\n(arena_named.py)"]
    MultiUI --> DirectChat["Direct Chat Mode"]
    MultiUI --> VisionArena["Vision Model Interface"]
    MultiUI --> Leaderboard["Leaderboard"]
    MultiUI --> Visualizer["Data Visualizer"]
    
    AnonArena --> BattleMode["Battle Mode\n(Model A vs B, anonymous)"]
    NamedArena --> SideBySide["Side-by-Side Mode\n(user selected models)"]
```

For details, see [Chatbot Arena](#4.2).

### Vision Model Support
FastChat extends its web interface to support multimodal models. This includes handling image uploads, visual question answering (VQA) samples, and side-by-side vision model battles.

For details, see [Vision Models Support](#4.3).

## State Management

The conversation state is managed by the `State` class in `gradio_web_server.py`. This class is responsible for maintaining the `Conversation` object, tracking vision capabilities, and managing metadata for logging and voting.

```mermaid
classDiagram
    class State {
        +conv: Conversation
        +conv_id: str
        +skip_next: bool
        +model_name: str
        +oai_thread_id: str
        +is_vision: bool
        +has_csam_image: bool
        +regen_support: bool
        +ans_models: list
        +router_outputs: list
        +__init__(model_name, is_vision)
        +update_ans_models(ans)
        +update_router_outputs(outputs)
        +init_system_prompt(conv, is_vision)
        +to_gradio_chatbot()
        +dict()
    }
```

Sources: [fastchat/serve/gradio_web_server.py:114-181]()

## Request Processing Flow

The following diagram shows how a user request flows through the system:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio UI"
    participant State as "State Object"
    participant Controller
    participant Worker as "Model Worker"
    participant Model as "LLM"
    
    User->>GradioUI: Enter prompt
    GradioUI->>State: add_text()
    State->>State: Update conversation
    State->>State: Apply moderation
    GradioUI->>Controller: /get_worker_address
    Controller->>GradioUI: Return worker address
    
    alt Direct Worker Connection
        GradioUI->>Worker: /worker_generate_stream
        Worker->>Model: Generate response
        loop Token Streaming
            Model->>Worker: Generate token
            Worker->>GradioUI: Stream token
            GradioUI->>User: Update UI
        end
    else API Provider
        GradioUI->>API: Call external API (api_provider.py)
        API->>GradioUI: Stream response
        GradioUI->>User: Update UI
    end
    
    User->>GradioUI: Vote/feedback
    GradioUI->>Logger: Log conversation and feedback
```

Key functions in this flow:
- `add_text()`: Processes user input and updates state [fastchat/serve/gradio_web_server.py:355-385]().
- `bot_response()`: Handles the response generation process [fastchat/serve/gradio_web_server.py:444-646]().
- `get_api_provider_stream_iter()`: Interfaces with external API providers [fastchat/serve/api_provider.py:18-265]().

## UI Components and Features

The web interface is built using Gradio components and incorporates safety and analytical tools.

### Component Mapping
| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `gr.Chatbot` | Displays conversation history | [fastchat/serve/gradio_web_server.py:926-936]() |
| `gr.Textbox` | Text input for user prompts | [fastchat/serve/gradio_web_server.py:938-942]() |
| `gr.MultimodalTextbox` | Combined text/image input | [fastchat/serve/gradio_block_arena_vision.py:57-59]() |
| `gr.Tabs` | Navigation in multi-model UI | [fastchat/serve/gradio_web_server_multi.py:59-60]() |

### Content Moderation and Logging
FastChat implements content moderation to filter inappropriate content and records user interactions for evaluation:
- **Text Moderation**: Uses `moderation_filter()` to screen prompts [fastchat/utils.py:177-205]().
- **Image Moderation**: Implements NSFW and CSAM detection for vision models [fastchat/serve/gradio_block_arena_vision.py:194-217]().
- **Logging**: Saves conversation JSONs and user votes to `LOGDIR` for ELO calculation [fastchat/serve/gradio_web_server.py:630-646]().

Sources: [fastchat/serve/gradio_web_server.py:910-976](), [fastchat/serve/gradio_block_arena_vision.py:194-217](), [fastchat/utils.py:177-205]()

---

