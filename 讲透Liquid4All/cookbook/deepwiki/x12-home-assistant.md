<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Home Assistant · fetched 2026-11-26 -->

# Home Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/home-assistant/.env.example](examples/home-assistant/.env.example)
- [examples/home-assistant/.gitignore](examples/home-assistant/.gitignore)
- [examples/home-assistant/CLAUDE.md](examples/home-assistant/CLAUDE.md)
- [examples/home-assistant/README.md](examples/home-assistant/README.md)
- [examples/home-assistant/app/agent.py](examples/home-assistant/app/agent.py)
- [examples/home-assistant/app/server.py](examples/home-assistant/app/server.py)
- [examples/home-assistant/app/state.py](examples/home-assistant/app/state.py)
- [examples/home-assistant/app/tools/__init__.py](examples/home-assistant/app/tools/__init__.py)
- [examples/home-assistant/app/tools/handlers.py](examples/home-assistant/app/tools/handlers.py)
- [examples/home-assistant/app/tools/schemas.py](examples/home-assistant/app/tools/schemas.py)
- [examples/home-assistant/assets/Demo.gif](examples/home-assistant/assets/Demo.gif)

</details>



The Home Assistant project demonstrates an end-to-end workflow for building a local-first, privacy-preserving AI agent using Liquid Foundation Models (LFM) [examples/home-assistant/README.md:3-5](). It covers the full lifecycle from a FastAPI-based proof-of-concept to systematic benchmarking, synthetic data generation, and serverless fine-tuning with Modal to optimize tool-calling performance on consumer hardware [examples/home-assistant/CLAUDE.md:3-6]().

## System Architecture

The application follows a local-first architecture where the LFM runs via `llama-server` and communicates with a Python-based agent loop [examples/home-assistant/README.md:43-48](). The browser acts as a thin client for interaction and state visualization [examples/home-assistant/README.md:43]().

### Component Map
| Component | Responsibility | Code Entity |
|-----------|----------------|-------------|
| **Web UI** | Renders home state and chat interface | `index.html` [examples/home-assistant/app/server.py:129-130]() |
| **App Server** | Manages `llama-server` lifecycle and state | `app.server` [examples/home-assistant/app/server.py:122-123]() |
| **Agent Loop** | Orchestrates inference and tool execution | `run_agent()` [examples/home-assistant/app/agent.py:94-104]() |
| **Home State** | In-memory representation of devices | `home_state` [examples/home-assistant/app/state.py:3-20]() |
| **Inference Engine** | Local GGUF execution | `llama-server` [examples/home-assistant/app/server.py:76-86]() |

### Logical Flow
The following diagram illustrates the interaction between the user interface, server lifecycle, and agent execution.

**User Interaction to State Mutation**
```mermaid
graph TD
    User["User: 'Turn off the kitchen lights'"] -- "POST /chat" --> Server["app/server.py:chat()"]
    Server -- "calls" --> Agent["app/agent.py:run_agent()"]
    Agent -- "Inference" --> LFM["llama-server"]
    LFM -- "returns tool call" --> Agent
    Agent -- "dispatch" --> Handlers["app/tools/handlers.py"]
    Handlers -- "mutate" --> State["app/state.py:home_state"]
    State -- "update UI" --> User
```
Sources: [examples/home-assistant/app/server.py:227-241](), [examples/home-assistant/app/agent.py:94-131](), [examples/home-assistant/app/state.py:3-20](), [examples/home-assistant/README.md:49-56]()

## Tool Calling Implementation

The assistant relies on a set of predefined tools to interact with the simulated environment. A critical component is the `intent_unclear` tool, which acts as a safety valve for out-of-domain or ambiguous requests [examples/home-assistant/README.md:68-69]().

### Tool Definitions
Tools are defined using OpenAI-compatible JSON schemas in [examples/home-assistant/app/tools/schemas.py:1-96]().

*   `toggle_lights`: Controls room-specific lighting [examples/home-assistant/app/tools/handlers.py:4-6]().
*   `set_thermostat`: Adjusts temperature (60-80°F) and mode [examples/home-assistant/app/tools/handlers.py:9-12]().
*   `lock_door`: Manages security for front, back, garage, and side doors [examples/home-assistant/app/tools/handlers.py:15-17]().
*   `get_device_status`: Read-only tool for querying state [examples/home-assistant/app/tools/handlers.py:20-37]().
*   `set_scene`: Macro-style tool for multiple device adjustments (e.g., `movie_night`, `bedtime`) [examples/home-assistant/app/tools/handlers.py:40-75]().
*   `intent_unclear`: Rejection tool for ambiguous or unsupported requests [examples/home-assistant/app/tools/handlers.py:78-79]().

### The Agent Loop
The `run_agent` function in [examples/home-assistant/app/agent.py:94-104]() manages conversation state and handles tool execution. It includes a fallback parser, `_extract_lfm2_tool_calls` [examples/home-assistant/app/agent.py:35-79](), which extracts tool calls from raw text if the model fails to produce structured JSON. This handles both JSON array/object structures and Python-style function notation [examples/home-assistant/app/agent.py:51-75]().

Sources: [examples/home-assistant/app/tools/schemas.py:1-96](), [examples/home-assistant/app/tools/handlers.py:1-89](), [examples/home-assistant/app/agent.py:35-131]()

## Benchmarking and Evaluation

The project includes a systematic benchmark suite of 100+ tasks to track capability changes [examples/home-assistant/README.md:121-123]().

### Taxonomy-Based Testing
The benchmark evaluates models across three dimensions defined in [examples/home-assistant/README.md:129-136]():
1.  **Capability**: Targeted device (e.g., `lights`, `thermostat`, `rejection`).
2.  **Phrasing**: Framing of the request (`imperative`, `colloquial`, `implicit`, `question`).
3.  **Inference Depth**: Complexity of mapping (`literal`, `semantic`, `boundary`).

### Performance Baseline
| Model | Score | Notes |
|-------|-------|-------|
| gpt-4o-mini | 93/100 | Reference Ceiling [examples/home-assistant/CLAUDE.md:75]() |
| LFM2.5-1.2B-Instruct Q4_0 | 71/100 | Strong local baseline [examples/home-assistant/CLAUDE.md:76]() |
| LFM2-350M Q8_0 | 28/100 | Baseline for fine-tuning [examples/home-assistant/CLAUDE.md:77]() |
| **LFM2-350M fine-tuned** | **47/100** | +19 point improvement [examples/home-assistant/CLAUDE.md:78]() |

Sources: [examples/home-assistant/CLAUDE.md:71-79](), [examples/home-assistant/README.md:121-151]()

## Fine-Tuning Pipeline

When baseline performance is insufficient, the project provides a pipeline to generate synthetic data and fine-tune models using Modal [examples/home-assistant/README.md:10-12]().

### Data Generation Flow
The script `benchmark/datasets/generate.py` uses `gpt-4o-mini` to generate diverse Supervised Fine-Tuning (SFT) examples [examples/home-assistant/CLAUDE.md:17-18](). It utilizes **Automatic Weighting**: passing `--from-results` makes the generator prioritize taxonomy cells where the baseline model failed [examples/home-assistant/CLAUDE.md:111-116]().

### Fine-Tuning with Modal
1.  **Data Preparation**: `prepare_data.py` converts OpenAI-formatted synthetic data into the LFM-specific tool-calling format [examples/home-assistant/CLAUDE.md:19]().
2.  **Training**: Runs via `leap-finetune` on Modal with a configuration defined in [examples/home-assistant/finetune/configs/LFM2-350M.yaml:1-25]().
3.  **Export**: `export.py` merges LoRA adapters, converts the model to GGUF, and pushes it to the Hugging Face Hub [examples/home-assistant/CLAUDE.md:20]().

**Fine-Tuning Data Flow**
```mermaid
sequenceDiagram
    participant B as "Benchmark Results"
    participant G as "generate.py"
    participant P as "prepare_data.py"
    participant M as "Modal leap-finetune"
    participant E as "export.py"
    
    B ->> G: "Provide error distribution"
    G ->> G: "Weighted synthetic generation"
    G ->> P: "data.jsonl"
    P ->> P: "Convert to lfm2 format"
    P ->> M: "Upload to HF Dataset"
    M ->> M: "Train LoRA Adapter"
    M ->> E: "Download Adapter"
    E ->> E: "Merge & Quantize GGUF"
    E ->> B: "Ready for Evaluation"
```
Sources: [examples/home-assistant/CLAUDE.md:80-188](), [examples/home-assistant/README.md:200-240]()

## Deployment

The fine-tuned model is integrated directly into the FastAPI application server, which manages `llama-server` subproceses dynamically [examples/home-assistant/app/server.py:61-104]().

**Model Lifecycle Management**
1.  **Model Selection**: User triggers `start_local_model` via `POST /local-model` [examples/home-assistant/app/server.py:197-203]().
2.  **Process Management**: The server terminates any existing `llama_proc` instance [examples/home-assistant/app/server.py:68-74]().
3.  **Background Start**: `_start_llama_server_bg()` launches `llama-server` with `--hf-repo` and `--hf-file` arguments [examples/home-assistant/app/server.py:76-86]().
4.  **Health Check**: The server polls `http://localhost:8080/v1/models` until ready [examples/home-assistant/app/server.py:92-98]().

Sources: [examples/home-assistant/app/server.py:15-104](), [examples/home-assistant/app/server.py:197-203]()

---

