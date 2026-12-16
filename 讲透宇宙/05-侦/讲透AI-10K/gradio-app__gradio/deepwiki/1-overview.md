<!-- source: DeepWiki mcp.deepwiki.com · repo gradio-app/gradio · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/python/README.md](client/python/README.md)
- [gradio/interface.py](gradio/interface.py)
- [gradio/networking.py](gradio/networking.py)
- [gradio/tunneling.py](gradio/tunneling.py)
- [guides/01_getting-started/01_quickstart.md](guides/01_getting-started/01_quickstart.md)
- [readme_files/zh-cn/README.md](readme_files/zh-cn/README.md)
- [readme_template.md](readme_template.md)
- [render_readme.py](render_readme.py)
- [test/test_networking.py](test/test_networking.py)
- [test/test_tunneling.py](test/test_tunneling.py)

</details>



Gradio is an open-source Python library for building web-based machine learning applications. It allows developers to create interactive demos and web UIs by wrapping Python functions without writing JavaScript, HTML, or CSS. This page provides a high-level introduction to the Gradio codebase and system architecture.

## What is Gradio?

Gradio enables developers to quickly build and share web interfaces for machine learning models, APIs, or arbitrary Python functions. The library provides:

- **Python-first API**: Define UIs entirely in Python
- **Automatic UI generation**: Components render automatically from function signatures and return types
- **Built-in sharing**: Generate public URLs via `share=True` in `launch()` using tunneling
- **Dual architecture**: Python backend (FastAPI) + JavaScript frontend (Svelte)
- **Client libraries**: Programmatic access via `gradio_client` (Python) and `@gradio/client` (JavaScript)
- **Multiple deployment options**: Local server, Hugging Face Spaces, custom hosting

The framework provides three main high-level APIs:

| API Class | Purpose | Use Case | Implementation |
|-----------|---------|----------|----------------|
| `gr.Interface` | Simple input→function→output flows | ML model demos, quick prototypes | [gradio/interface.py:42-543]() |
| `gr.Blocks` | Custom layouts and complex interactions | Multi-step workflows, custom UIs | [gradio/blocks.py:689-2038]() |
| `gr.ChatInterface` | Conversational AI applications | Chatbots, Q&A systems | [gradio/chat_interface.py]() |

**Minimal Example:**
```python
import gradio as gr

def greet(name):
    return "Hello " + name + "!"

demo = gr.Interface(fn=greet, inputs="text", outputs="text")
demo.launch()
```

This creates a web app at `http://localhost:7860` with automatic UI generation from the function signature.

Sources: [README.md:36-119](), [gradio/interface.py:42-82](), [guides/01_getting-started/01_quickstart.md:1-64]()
</old_str>

<old_str>
## High-Level Architecture

Gradio's architecture is organized into distinct layers that handle different aspects of the web application framework:

**System Architecture Overview**
```mermaid
graph TB
    subgraph "Python Backend Core"
        Interface["Interface<br/>gradio/interface.py"]
        Blocks["Blocks<br/>gradio/blocks.py"]
        BlockFunction["BlockFunction<br/>gradio/blocks.py:543-656"]
        Component["Component<br/>gradio/components/base.py"]
    end
    
    subgraph "Web Server Layer"
        App["App<br/>gradio/routes.py:211-385"] 
        FastAPIRoutes["FastAPI Routes<br/>gradio/routes.py:452-600"]
        Networking["networking.py<br/>Tunnel Management"]
        StateHolder["StateHolder<br/>gradio/state_holder.py"]
    end
    
    subgraph "Frontend System"
        Templates["Jinja2 Templates<br/>gradio/templates/"]
        StaticAssets["Static Assets<br/>gradio/templates/frontend/"]
        JSComponents["Svelte Components<br/>js/packages"]
    end
    
    subgraph "Processing Layer"
        Queue["queueing.py<br/>Event Processing"]
        ProcessingUtils["processing_utils.py<br/>File Handling"]
        RouteUtils["route_utils.py<br/>Request Processing"]
    end
    
    subgraph "Client Libraries"
        PythonClient["gradio_client<br/>Python API Client"]
        JSClient["@gradio/client<br/>JavaScript Client"]
    end
    
    Interface --> Blocks
    Blocks --> Component
    Blocks --> BlockFunction
    Blocks --> App
    App --> FastAPIRoutes
    App --> StateHolder
    FastAPIRoutes --> Queue
    FastAPIRoutes --> ProcessingUtils
    FastAPIRoutes --> Templates
    Templates --> StaticAssets
    StaticAssets --> JSComponents
    Queue --> RouteUtils
    PythonClient --> FastAPIRoutes
    JSClient --> FastAPIRoutes
    App --> Networking
```

**Data Flow Architecture**
```mermaid
sequenceDiagram
    participant User
    participant routes.py as "routes.py<br/>FastAPI Server"
    participant blocks.py as "Blocks.process_api()<br/>gradio/blocks.py:1642"
    participant queueing.py as "queueing.py<br/>Event Queue"
    participant BlockFunction as "BlockFunction.fn<br/>User Function"
    
    User->>routes.py: "POST /api/predict/"
    routes.py->>blocks.py: "process_api(inputs, fn_index)"
    blocks.py->>queueing.py: "Queue event with BlockFunction"
    queueing.py->>BlockFunction: "Execute user function"
    BlockFunction->>queueing.py: "Return processed outputs"
    queueing.py->>blocks.py: "Send results"
    blocks.py->>routes.py: "Format API response"
    routes.py->>User: "JSON response with outputs"
```

Sources: [gradio/blocks.py:689-738](), [gradio/routes.py:211-385](), [gradio/interface.py:44-62](), [gradio/queueing.py:46-150]()
</old_str>
<new_str>
## System Architecture

Gradio is architecturally split into distinct layers: Python backend, JavaScript frontend, and client libraries. These communicate via HTTP and Server-Sent Events (SSE).

**Overall System Architecture**
```mermaid
graph TB
    subgraph PythonBackend["Python Backend (gradio/)"]
        Interface["Interface<br/>gradio/interface.py:42"]
        Blocks["Blocks<br/>gradio/blocks.py:689"]
        Components["Components<br/>gradio/components/base.py"]
        Routes["App + FastAPI Routes<br/>gradio/routes.py"]
        Queue["Queue<br/>gradio/queueing.py"]
        Events["Event System<br/>gradio/events.py"]
        Networking["Tunneling<br/>gradio/networking.py<br/>gradio/tunneling.py"]
    end
    
    subgraph JavaScriptFrontend["JavaScript Frontend (js/)"]
        AppPackage["@self/app<br/>Main SvelteKit App<br/>js/app/"]
        UIComponents["@gradio/* Components<br/>Svelte UI Components<br/>js/chatbot, js/dataframe, etc."]
        Theme["@gradio/theme<br/>CSS Framework<br/>js/theme/"]
        ClientJS["@gradio/client<br/>JS API Client<br/>js/client/"]
    end
    
    subgraph ClientLibraries["Client Libraries"]
        PythonClient["gradio_client<br/>Python API Client<br/>client/python/"]
        JSClientLib["@gradio/client<br/>JavaScript Client<br/>js/client/"]
    end
    
    subgraph ExternalServices["External Services"]
        HFSpaces["Hugging Face Spaces<br/>Hosting Platform"]
    end
    
    Interface --> Blocks
    Blocks --> Components
    Blocks --> Events
    Routes --> Queue
    Routes --> Blocks
    Networking --> HFSpaces
    
    AppPackage --> UIComponents
    AppPackage --> Theme
    AppPackage --> ClientJS
    
    Routes -->|"HTTP POST /api/predict"| ClientJS
    Routes -->|"SSE /queue/data"| ClientJS
    
    PythonClient -->|"HTTP API Calls"| Routes
    JSClientLib -->|"HTTP API Calls"| Routes
```

### Python Backend

The Python backend is the core of Gradio, built on FastAPI. Key modules:

| Module | Purpose | File Path |
|--------|---------|-----------|
| `gradio.Interface` | High-level API for wrapping functions | [gradio/interface.py:42-543]() |
| `gradio.Blocks` | Low-level API for custom layouts | [gradio/blocks.py:689-2038]() |
| `gradio.routes.App` | FastAPI server and endpoint routing | [gradio/routes.py]() |
| `gradio.queueing` | Async event queue with concurrency control | [gradio/queueing.py]() |
| `gradio.components` | 30+ UI components (Textbox, Image, Chatbot, etc.) | [gradio/components/]() |
| `gradio.events` | Event listener system | [gradio/events.py]() |
| `gradio.networking` | Tunneling for public share links | [gradio/networking.py:22-60]() |

### JavaScript Frontend

The frontend is a monorepo of Svelte components built with Vite and pnpm:

| Package | Purpose | Directory |
|---------|---------|-----------|
| `@self/app` | Main SvelteKit application | [js/app/]() |
| `@gradio/client` | JavaScript client library | [js/client/]() |
| `@gradio/chatbot` | Chatbot UI component | [js/chatbot/]() |
| `@gradio/dataframe` | Dataframe/table component | [js/dataframe/]() |
| `@gradio/theme` | CSS theming system | [js/theme/]() |

The frontend dynamically loads component implementations based on the configuration JSON generated by `Blocks.get_config_file()`.

### Client Libraries

Gradio provides client libraries for programmatic API access:

- **`gradio_client`** (Python): Connect to any Gradio app via `Client(url)` and call `.predict()` or `.submit()` [client/python/]()
- **`@gradio/client`** (JavaScript): Browser and Node.js client with similar API [js/client/]()

Both clients support file uploads, authentication, streaming responses, and HuggingFace Spaces integration.

Sources: [gradio/interface.py:1-42](), [gradio/blocks.py:689-738](), [gradio/routes.py](), [gradio/networking.py:1-77](), [client/python/README.md:1-144]()

## Request Processing Flow

Understanding how data flows through Gradio is essential to understanding the codebase. A typical request goes through the following lifecycle:

**End-to-End Request Flow**
```mermaid
sequenceDiagram
    participant User
    participant SvelteComponent["Svelte Component<br/>(js/*)"]
    participant GradioClient["@gradio/client<br/>(js/client/)"]
    participant FastAPIRoutes["FastAPI Routes<br/>(gradio/routes.py)"]
    participant BlocksAPI["Blocks.process_api()<br/>(gradio/blocks.py)"]
    participant ComponentPre["Component.preprocess()<br/>(gradio/components/)"]
    participant Queue["Queue<br/>(gradio/queueing.py)"]
    participant UserFunction["User's Python Function"]
    participant ComponentPost["Component.postprocess()<br/>(gradio/components/)"]
    
    User->>SvelteComponent: "Click Submit / Change Input"
    SvelteComponent->>GradioClient: "component.change() or click() event"
    GradioClient->>FastAPIRoutes: "POST /api/predict/<fn_index>"
    FastAPIRoutes->>BlocksAPI: "process_api(inputs, fn_index)"
    BlocksAPI->>ComponentPre: "preprocess(frontend_data)"
    ComponentPre-->>BlocksAPI: "python_objects"
    BlocksAPI->>Queue: "Add event to queue"
    Queue->>UserFunction: "Execute fn(*python_objects)"
    UserFunction-->>Queue: "return results"
    Queue->>ComponentPost: "postprocess(results)"
    ComponentPost-->>Queue: "frontend_data"
    Queue-->>FastAPIRoutes: "Stream via SSE"
    FastAPIRoutes-->>GradioClient: "Server-Sent Events"
    GradioClient-->>SvelteComponent: "Update component state"
    SvelteComponent-->>User: "Display results"
```

### Processing Stages

**1. Event Triggering**
- User interaction in Svelte component (click, change, upload, etc.)
- Component dispatches event to `@gradio/client`

**2. HTTP Request**
- `@gradio/client` serializes data to JSON/FormData
- Sends `POST /api/predict/<fn_index>` to FastAPI server
- Files uploaded separately to `/api/upload`

**3. Server-Side Routing**
- FastAPI routes request to appropriate handler in [gradio/routes.py]()
- Request validated and passed to `Blocks.process_api()` [gradio/blocks.py]()

**4. Component Preprocessing**
- Each input component's `preprocess()` method transforms frontend data to Python types
- Example: `Image.preprocess()` converts base64 string to NumPy array [gradio/components/base.py]()

**5. Queue Management**
- Event added to queue with concurrency limits [gradio/queueing.py]()
- Queue ensures proper ordering and resource management

**6. Function Execution**
- User's Python function executes with processed inputs
- Supports both regular functions and generators (for streaming)

**7. Component Postprocessing**
- Each output component's `postprocess()` method transforms Python types to frontend format
- Example: `Image.postprocess()` converts NumPy array to base64 string [gradio/components/base.py]()

**8. Response Streaming**
- Results sent back via Server-Sent Events (SSE) for real-time updates
- Supports progressive rendering for generator functions

**9. UI Update**
- Frontend receives data and updates component state
- Svelte reactivity triggers re-render

Sources: [gradio/routes.py](), [gradio/blocks.py](), [gradio/queueing.py](), [gradio/components/base.py]()

## Core Abstractions

Gradio provides two main abstractions for building applications:

### Interface vs Blocks

**`gradio.Interface`** [gradio/interface.py:42-543]()
- High-level API for simple input→function→output flows
- Automatically generates UI from function signature
- Built on top of `Blocks` internally
- Best for: ML model demos, quick prototypes

**`gradio.Blocks`** [gradio/blocks.py:689-2038]()
- Low-level API for custom layouts and complex interactions
- Provides full control over component placement, event handling, and data flow
- Uses context manager syntax: `with gr.Blocks():`
- Best for: Multi-step workflows, custom dashboards

**Relationship Diagram**
```mermaid
graph TB
    Interface["gr.Interface<br/>(gradio/interface.py:42)"]
    Blocks["gr.Blocks<br/>(gradio/blocks.py:689)"]
    Component["Component<br/>(gradio/components/base.py)"]
    Dependency["Dependency<br/>(gradio/events.py)"]
    BlockFunction["BlockFunction<br/>(internal)"]
    
    Interface -->|"inherits from"| Blocks
    Blocks -->|"contains"| Component
    Blocks -->|"manages"| Dependency
    Dependency -->|"wraps"| BlockFunction
    BlockFunction -->|"calls"| UserFunction["User's Python Function"]
    
    Component -->|"has methods"| Preprocess["preprocess()"]
    Component -->|"has methods"| Postprocess["postprocess()"]
```

### Component System

Components are the building blocks of Gradio UIs. Each component has dual implementation:

**Python Side** [gradio/components/]()
- Defines data types and validation
- Implements `preprocess()`: frontend → Python
- Implements `postprocess()`: Python → frontend
- Generates configuration via `get_config()`

**JavaScript Side** [js/]()
- Implements UI rendering in Svelte
- Handles user interactions
- Dispatches events to backend

Example components:
- `gr.Textbox`: Text input/output [gradio/components/textbox.py]()
- `gr.Image`: Image upload/display [gradio/components/image.py]()
- `gr.Chatbot`: Chat interface [gradio/components/chatbot.py](), [js/chatbot/]()
- `gr.Dataframe`: Tabular data [gradio/components/dataframe.py](), [js/dataframe/]()

Sources: [gradio/interface.py:42-543](), [gradio/blocks.py:689-2038](), [gradio/components/base.py]()

## Sharing and Deployment

### Local Development

Running `demo.launch()` starts a FastAPI server on `http://localhost:7860`:
- Serves the Svelte frontend as static assets
- Exposes API endpoints for predictions
- Hot reload supported via `gradio app.py` command

Sources: [gradio/blocks.py]()

### Public Sharing

Setting `share=True` in `launch()` creates a public URL via tunneling:
1. Requests tunnel info from `https://api.gradio.app/v3/tunnel-request` [gradio/networking.py:18-60]()
2. Downloads `frpc` binary for the platform [gradio/tunneling.py:83-111]()
3. Establishes tunnel to share server [gradio/tunneling.py:112-193]()
4. Returns public URL (e.g., `https://abc123.gradio.live`)

The tunnel forwards requests from the public URL to the local server, allowing global access without deploying.

Sources: [gradio/networking.py:22-60](), [gradio/tunneling.py:63-194]()

### Deployment Options

| Option | Description | Setup |
|--------|-------------|-------|
| Local | Run on your machine | `python app.py` |
| Hugging Face Spaces | Free hosting on HF infrastructure | Push code to HF Space repo |
| Custom server | Deploy with Docker/systemd | Package with `gradio.mount_gradio_app()` |

Sources: [README.md:122-142]()

## Entry Points

### For Application Developers

- **`gradio.Interface`** - Start here for simple ML model demos [gradio/interface.py]()
- **`gradio.Blocks`** - Use for custom layouts and complex interactions [gradio/blocks.py:689-2038]()
- **`gradio.ChatInterface`** - Use for conversational AI applications [gradio/chat_interface.py]()

### For Framework Contributors

- **`gradio/blocks.py`** - Core application logic and component system
- **`gradio/routes.py`** - HTTP server, API endpoints, and request handling  
- **`gradio/components/`** - Individual UI component implementations
- **`gradio/queueing.py`** - Asynchronous job processing and concurrency

### For Client Library Users

- **`gradio_client`** - Python client for programmatic API access [client/python/]()
- **`@gradio/client`** - JavaScript client for browser/Node.js integration [js/client/]()

Sources: [gradio/__init__.py:96-113](), [gradio/blocks.py:689-2038](), [gradio/routes.py:1-100]()

---

