# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/python/README.md](client/python/README.md)
- [guides/01_getting-started/01_quickstart.md](guides/01_getting-started/01_quickstart.md)
- [readme_files/zh-cn/README.md](readme_files/zh-cn/README.md)
- [readme_template.md](readme_template.md)
- [render_readme.py](render_readme.py)

</details>



This page explains how to install Gradio, create your first application using `gr.Interface`, and understand the basic workflow from a Python function to a deployed web UI. This covers the essential steps to go from zero to a running Gradio application.

For information about the advanced `gr.Blocks` API, see [Blocks System](#2.2). For client libraries to programmatically interact with Gradio apps, see [Client Libraries](#4).

---

## Installation Requirements

Gradio requires **Python 3.10 or higher**. The framework is distributed via PyPI and can be installed using pip:

```bash
pip install --upgrade gradio
```

**Best Practice**: Install Gradio in a virtual environment to avoid dependency conflicts. The installation includes both the Python backend (`gradio` package) and the pre-built JavaScript frontend assets.

**What Gets Installed**:
- `gradio` - Main Python package with Interface, Blocks, Components
- `gradio_client` - Python client library (included as dependency)
- Frontend assets - Pre-compiled JavaScript/Svelte application
- Dependencies - FastAPI, Uvicorn, httpx, and other required libraries

Sources: [README.md:47-56](), [guides/01_getting-started/01_quickstart.md:10-22]()

---

## Creating Your First Application

### The Basic Pattern

A minimal Gradio application requires three elements:

1. A Python function to wrap
2. An `Interface` object that defines inputs and outputs
3. A call to `launch()` to start the server

**Example**:

```python
import gradio as gr

def greet(name, intensity):
    return "Hello, " + name + "!" * int(intensity)

demo = gr.Interface(
    fn=greet,
    inputs=["text", "slider"],
    outputs=["text"],
)

demo.launch()
```

This creates a web interface with a textbox and slider as inputs, and displays the output in a textbox.

Sources: [README.md:67-80](), [guides/01_getting-started/01_quickstart.md:29-38]()

---

## The Interface Class

### Three Core Arguments

The `gr.Interface` class is initialized with three required parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `fn` | `Callable` | The Python function to wrap with a UI. Each parameter becomes an input component. |
| `inputs` | `str \| Component \| Sequence` | Component(s) for input. Can be strings like `"text"` or instances like `gr.Textbox()`. |
| `outputs` | `str \| Component \| Sequence` | Component(s) for output. Number must match function return values. |

### How It Works

The `Interface` class handles the entire lifecycle:

1. **Component Resolution**: Converts string shortcuts (like `"text"`) to actual component instances using `get_component_instance()` [gradio/interface.py:230-238]()
2. **UI Rendering**: Automatically creates a layout with input components, submit button, and output components [gradio/interface.py:478-540]()
3. **Event Binding**: Connects the submit button click to your function [gradio/interface.py:678-729]()
4. **Server Launch**: Starts a FastAPI server to handle requests [gradio/interface.py:541]()

### Component Flexibility

Components can be specified as:
- **Strings**: `"text"`, `"image"`, `"audio"` - simple shortcuts
- **Instances**: `gr.Textbox(lines=5)` - full control over properties

Multiple inputs/outputs are handled by passing lists. The order matches function parameters and return values.

Sources: [gradio/interface.py:84-170](), [README.md:99-117](), [guides/01_getting-started/01_quickstart.md:45-62]()

---

## Workflow: From Function to Web Interface

### Data Flow Diagram

```mermaid
graph TD
    PyFunc["Python Function<br/>def greet(name)"]
    Interface["gr.Interface()<br/>gradio/interface.py:84"]
    Components["Component Creation<br/>get_component_instance()"]
    Render["UI Rendering<br/>render_input_column()<br/>render_output_column()"]
    Events["Event Binding<br/>attach_submit_events()"]
    Launch["demo.launch()<br/>Blocks.launch()"]
    
    Server["FastAPI Server<br/>App class<br/>gradio/routes.py"]
    Routes["HTTP Routes<br/>/api/predict<br/>/config"]
    Frontend["Svelte Frontend<br/>@self/app"]
    
    PyFunc --> Interface
    Interface --> Components
    Components --> Render
    Render --> Events
    Events --> Launch
    Launch --> Server
    Server --> Routes
    Routes --> Frontend
    
    User["User Browser"] --> Frontend
    Frontend --> Routes
    Routes --> PyFunc
    PyFunc --> Routes
    Routes --> Frontend
    Frontend --> User
```

**Initialization Phase** (lines 84-541 in interface.py):
1. Interface object created with function and component specifications
2. Components instantiated from strings or objects [gradio/interface.py:229-238]()
3. Layout rendered with input column and output column [gradio/interface.py:492-519]()
4. Submit button event attached to function [gradio/interface.py:524]()
5. Configuration generated for frontend [gradio/interface.py:541]()

**Runtime Phase**:
1. User interacts with components in browser
2. Frontend sends request to `/api/predict` endpoint
3. Components preprocess input data
4. Function executes with processed inputs
5. Components postprocess output data
6. Results sent back to frontend and displayed

Sources: [gradio/interface.py:84-541](), [gradio/interface.py:678-729]()

---

## Running Your Application

### Standard Execution

If your code is in a file named `app.py`:

```bash
python app.py
```

The server starts on `http://localhost:7860` by default. The interface automatically opens in your browser or displays inline if running in a Jupyter notebook.

### Hot Reload Mode

For faster development, use the `gradio` command instead of `python`:

```bash
gradio app.py
```

This enables **hot reload** - the application automatically restarts when you save changes to the file. This mode significantly speeds up development iteration.

**Advanced**: Add `--vibe` flag for AI-assisted development:
```bash
gradio --vibe app.py
```

This enables an in-browser chat interface that can write or edit your Gradio app using natural language.

### Launch Parameters

The `launch()` method accepts several parameters to control server behavior:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `server_name` | `"127.0.0.1"` | Host to bind to. Use `"0.0.0.0"` for external access. |
| `server_port` | `7860` | Port number. Auto-increments if busy. |
| `share` | `False` | Creates public URL via tunneling. |
| `prevent_thread_lock` | `False` | Returns immediately without blocking. |
| `show_error` | `False` | Displays detailed errors in UI. |

Sources: [README.md:87-96](), [guides/01_getting-started/01_quickstart.md:34-42]()

---

## Sharing Your Demo

### Creating Public URLs

Set `share=True` in `launch()` to create a publicly accessible URL:

```python
demo.launch(share=True)
```

This generates a temporary public URL like `https://a23dsf231adb.gradio.live` that anyone can access. The server continues running locally while the tunnel forwards requests.

### Tunneling Architecture

```mermaid
graph LR
    Local["Local Gradio Server<br/>localhost:7860"]
    Tunnel["Tunnel Process<br/>frpc binary<br/>tunneling.py:63"]
    ShareServer["Gradio Share Server<br/>api.gradio.app"]
    Public["Public URL<br/>*.gradio.live"]
    
    Local --> Tunnel
    Tunnel -->|"TLS Connection"| ShareServer
    ShareServer --> Public
    Public -->|"HTTP Requests"| ShareServer
    ShareServer -->|"Forwarded"| Tunnel
    Tunnel --> Local
```

**Implementation Details**:

1. **Tunnel Setup** [gradio/networking.py:22-60]():
   - Client requests tunnel from `https://api.gradio.app/v3/tunnel-request`
   - Server responds with remote host, port, and TLS certificate
   - Certificate saved to `.gradio/certificate.pem` [gradio/tunneling.py:60]()

2. **Binary Download** [gradio/tunneling.py:83-110]():
   - Downloads platform-specific `frpc` binary from CDN
   - Saved to `HF_HOME/gradio/frpc/` directory
   - SHA256 checksum verified against known hashes [gradio/tunneling.py:30-46]()

3. **Process Launch** [gradio/tunneling.py:123-154]():
   - Spawns `frpc` subprocess with connection parameters
   - Reads stdout to extract assigned public URL
   - Process remains running for tunnel duration
   - `atexit` handler ensures cleanup [gradio/tunneling.py:153]()

**Tunnel Command Structure** [gradio/tunneling.py:125-149]():
```python
[binary, "http", "-n", share_token, "-l", local_port, 
 "-i", local_host, "--uc", "--sd", "random", "--ue",
 "--server_addr", f"{remote_host}:{remote_port}",
 "--disable_log_color"]
```

### Timeouts and Errors

- Tunnel establishment timeout: 30 seconds [gradio/tunneling.py:54]()
- Failed connections raise `ValueError` with frpc logs [gradio/tunneling.py:165]()
- URL format validated via regex: `start proxy success: (.+)` [gradio/tunneling.py:185]()

Sources: [README.md:120-142](), [guides/01_getting-started/01_quickstart.md:66-86](), [gradio/networking.py:22-60](), [gradio/tunneling.py:63-193]()

---

## Understanding Component Types

### Built-in Components

Gradio includes 30+ components for different data types. Common examples:

| Component | String Shortcut | Use Case | Python Type |
|-----------|----------------|----------|-------------|
| `gr.Textbox` | `"text"` or `"textbox"` | Single/multi-line text | `str` |
| `gr.Number` | `"number"` | Numeric input | `int` or `float` |
| `gr.Image` | `"image"` | Image upload/display | `np.ndarray` or filepath |
| `gr.Audio` | `"audio"` | Audio recording/playback | `tuple` or filepath |
| `gr.Dataframe` | `"dataframe"` | Tabular data | `pd.DataFrame` |
| `gr.Chatbot` | `"chatbot"` | Chat message history | `list[list]` |
| `gr.Slider` | `"slider"` | Numeric slider | `float` |

### Component Resolution Process

```mermaid
graph TD
    Input["inputs parameter<br/>str | Component | list"]
    Check{"Is string?"}
    Lookup["get_component_instance()<br/>components.py"]
    Create["Component.__init__()"]
    Store["self.input_components<br/>list[Component]"]
    
    Input --> Check
    Check -->|"Yes 'text'"| Lookup
    Check -->|"No gr.Textbox()"| Create
    Lookup --> Create
    Create --> Store
    
    Preprocess["component.preprocess()<br/>User input → Python"]
    Function["fn(*inputs)"]
    Postprocess["component.postprocess()<br/>Python → JSON"]
    
    Store --> Preprocess
    Preprocess --> Function
    Function --> Postprocess
```

**String Shortcuts**: When you pass `"text"`, Gradio looks up the default component class and instantiates it with default parameters [gradio/interface.py:230]().

**Preprocessing**: Each component has a `preprocess()` method that converts browser data (JSON, base64, etc.) to Python types your function expects [gradio/components.py].

**Postprocessing**: The `postprocess()` method converts Python return values back to formats the frontend can display [gradio/components.py].

Sources: [gradio/interface.py:229-238](), [README.md:111-117]()

---

## Server Launch Internals

### Launch Sequence Diagram

```mermaid
sequenceDiagram
    participant Code as "Your Code"
    participant Interface as "Interface"
    participant Blocks as "Blocks"
    participant App as "App (FastAPI)"
    participant Uvicorn as "Uvicorn Server"
    participant Tunnel as "Tunnel (optional)"
    
    Code->>Interface: demo.launch(share=True)
    Interface->>Blocks: Inherits launch()
    Blocks->>App: create_app()
    App->>App: Mount routes
    Blocks->>Uvicorn: uvicorn.run(app, port=7860)
    Uvicorn-->>Code: Server running
    
    alt share=True
        Blocks->>Tunnel: setup_tunnel()
        Tunnel->>Tunnel: Download frpc binary
        Tunnel->>Tunnel: Start subprocess
        Tunnel-->>Blocks: Public URL
        Blocks-->>Code: Print share URL
    end
    
    Code-->>Code: Block or return
```

**Key Classes**:

- `Interface` - High-level API, inherits from `Blocks` [gradio/interface.py:42]()
- `Blocks` - Base class with `launch()` method
- `App` - FastAPI application class from `gradio.routes`
- `Tunnel` - Manages frpc subprocess [gradio/tunneling.py:63]()

**Configuration Generation**: Before launch, `Interface` calls `get_config_file()` which generates a JSON configuration describing all components, their layout, and event handlers. This config is served at `/config` and consumed by the frontend [gradio/interface.py:541]().

Sources: [gradio/interface.py:42-541](), [gradio/networking.py:22-60](), [gradio/tunneling.py:63-193]()

---

## Key Concepts Summary

### Interface Types

The `Interface` class detects four interface types based on inputs/outputs [gradio/interface.py:193-310]():

| Type | Condition | Behavior |
|------|-----------|----------|
| `STANDARD` | Has both inputs and outputs | Normal flow: inputs → function → outputs |
| `INPUT_ONLY` | Only inputs, no outputs | Function runs but returns nothing displayed |
| `OUTPUT_ONLY` | Only outputs, no inputs | Function takes no arguments, button says "Generate" |
| `UNIFIED` | Same components as both input and output | In-place editing mode |

### Naming Convention

Throughout Gradio codebase, `gr` is used as shorthand for `gradio`:
```python
import gradio as gr
```

This convention appears in all documentation, examples, and is the recommended import style [README.md:85]().

### Component State

Components can be:
- **Interactive** - User can modify (default for inputs)
- **Non-interactive** - Display only (default for outputs) [gradio/interface.py:321-324]()

This is controlled by the `interactive` parameter on each component.

Sources: [gradio/interface.py:193-324](), [README.md:67-97]()

---

## What's Next

After creating your first application, you can:

1. **Learn the Interface class in depth** - See [Interface System](#2.1) for advanced parameters, flagging, examples, and layout options
2. **Build complex applications** - See [Blocks System](#2.2) for custom layouts and data flows
3. **Understand components** - See [Component System](#2.3) for all 30+ available components
4. **Deploy your app** - See [Deployment Options](#6.3) for hosting on HuggingFace Spaces, custom servers, or static sites

The basic pattern of function → Interface → launch() scales from simple demos to production applications.

Sources: [README.md:144-170](), [guides/01_getting-started/01_quickstart.md:111-120]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [client/js/CHANGELOG.md](client/js/CHANGELOG.md)
- [client/js/package.json](client/js/package.json)
- [gradio/CHANGELOG.md](gradio/CHANGELOG.md)
- [gradio/__init__.py](gradio/__init__.py)
- [gradio/blocks.py](gradio/blocks.py)
- [gradio/chat_interface.py](gradio/chat_interface.py)
- [gradio/data_classes.py](gradio/data_classes.py)
- [gradio/events.py](gradio/events.py)
- [gradio/external.py](gradio/external.py)
- [gradio/helpers.py](gradio/helpers.py)
- [gradio/interface.py](gradio/interface.py)
- [gradio/networking.py](gradio/networking.py)
- [gradio/package.json](gradio/package.json)
- [gradio/processing_utils.py](gradio/processing_utils.py)
- [gradio/queueing.py](gradio/queueing.py)
- [gradio/route_utils.py](gradio/route_utils.py)
- [gradio/routes.py](gradio/routes.py)
- [gradio/test_data/blocks_configs.py](gradio/test_data/blocks_configs.py)
- [gradio/tunneling.py](gradio/tunneling.py)
- [gradio/utils.py](gradio/utils.py)
- [js/_website/CHANGELOG.md](js/_website/CHANGELOG.md)
- [js/_website/package.json](js/_website/package.json)
- [js/app/CHANGELOG.md](js/app/CHANGELOG.md)
- [js/app/package.json](js/app/package.json)
- [js/audio/CHANGELOG.md](js/audio/CHANGELOG.md)
- [js/audio/package.json](js/audio/package.json)
- [js/chatbot/CHANGELOG.md](js/chatbot/CHANGELOG.md)
- [js/chatbot/package.json](js/chatbot/package.json)
- [js/dataframe/CHANGELOG.md](js/dataframe/CHANGELOG.md)
- [js/dataframe/package.json](js/dataframe/package.json)
- [js/gallery/CHANGELOG.md](js/gallery/CHANGELOG.md)
- [js/gallery/package.json](js/gallery/package.json)
- [js/image/CHANGELOG.md](js/image/CHANGELOG.md)
- [js/image/package.json](js/image/package.json)
- [js/markdown/package.json](js/markdown/package.json)
- [js/preview/CHANGELOG.md](js/preview/CHANGELOG.md)
- [js/preview/package.json](js/preview/package.json)
- [js/spa/test/test_chatinterface_streaming_echo.spec.ts](js/spa/test/test_chatinterface_streaming_echo.spec.ts)
- [js/video/CHANGELOG.md](js/video/CHANGELOG.md)
- [js/video/package.json](js/video/package.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [test/test_blocks.py](test/test_blocks.py)
- [test/test_chat_interface.py](test/test_chat_interface.py)
- [test/test_components.py](test/test_components.py)
- [test/test_external.py](test/test_external.py)
- [test/test_helpers.py](test/test_helpers.py)
- [test/test_interfaces.py](test/test_interfaces.py)
- [test/test_networking.py](test/test_networking.py)
- [test/test_processing_utils.py](test/test_processing_utils.py)
- [test/test_queueing.py](test/test_queueing.py)
- [test/test_routes.py](test/test_routes.py)
- [test/test_tunneling.py](test/test_tunneling.py)
- [test/test_utils.py](test/test_utils.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the Gradio system architecture, explaining how the major subsystems interact to enable building and running machine learning web applications. It covers the Python backend (Interface, Blocks, Components, Routes, Queue), JavaScript frontend, and client libraries.

For detailed information about specific subsystems:
- Python backend details: see [Core Python Architecture](#2)
- Frontend implementation: see [Frontend System](#3)
- Client library usage: see [Client Libraries](#4)
- Getting started with Gradio: see [Getting Started](#1.1)

## System Overview

Gradio is organized into several major architectural layers:

### High-Level Architecture

```mermaid
graph TB
    subgraph "Python Backend"
        Interface["Interface<br/>(gradio/interface.py)"]
        Blocks["Blocks<br/>(gradio/blocks.py)"]
        Components["Component System<br/>(gradio/components/)"]
        Routes["FastAPI Routes<br/>(gradio/routes.py:App)"]
        Queue["Queue Manager<br/>(gradio/queueing.py)"]
        Events["Event System<br/>(gradio/events.py)"]
    end
    
    subgraph "Frontend (Svelte)"
        App["@self/app"]
        UIComponents["@gradio/* packages"]
        Theme["@gradio/theme"]
    end
    
    subgraph "Client Libraries"
        PyClient["gradio_client<br/>(Python)"]
        JSClient["@gradio/client<br/>(JavaScript)"]
    end
    
    Interface --> Blocks
    Blocks --> Components
    Blocks --> Events
    Routes --> Queue
    Routes --> Blocks
    
    App --> UIComponents
    UIComponents --> Theme
    
    PyClient -.HTTP/SSE.-> Routes
    JSClient -.HTTP/SSE.-> Routes
    App -.HTTP/SSE.-> Routes
```

**Sources:** [gradio/interface.py:1-1000](), [gradio/blocks.py:1-500](), [gradio/routes.py:1-300](), [gradio/queueing.py:1-100]()

## Core Python Backend Architecture

The Python backend is structured around two main abstractions for building UIs, supported by a component system, routing layer, and event processing.

### Interface and Blocks System

```mermaid
graph LR
    User["User Code"]
    
    Interface["gr.Interface<br/>(interface.py:42)"]
    Blocks["gr.Blocks<br/>(blocks.py:818)"]
    
    BlockFunction["BlockFunction<br/>(block_function.py)"]
    Dependency["Dependency<br/>(events.py)"]
    
    User --> Interface
    User --> Blocks
    Interface --> Blocks
    Blocks --> BlockFunction
    BlockFunction --> Dependency
```

**Key Classes:**
- `Interface` [gradio/interface.py:42](): High-level API wrapping a single function with inputs/outputs
- `Blocks` [gradio/blocks.py:818](): Low-level API for custom UI composition with context managers
- `Block` [gradio/blocks.py:108](): Base class for all UI elements

The `Interface` class is a convenience wrapper that internally creates a `Blocks` instance. Both support launching web servers, handling events, and managing state.

**Sources:** [gradio/interface.py:42-543](), [gradio/blocks.py:108-816]()

### Component Architecture

Components have a dual implementation: Python classes for backend processing and Svelte components for frontend rendering.

```mermaid
graph TB
    subgraph "Python Side (gradio/components/)"
        ComponentBase["Component<br/>(base.py)"]
        Textbox["Textbox"]
        Chatbot["Chatbot"]
        Dataframe["Dataframe"]
        
        ComponentBase --> Textbox
        ComponentBase --> Chatbot
        ComponentBase --> Dataframe
    end
    
    subgraph "Component Lifecycle Methods"
        preprocess["preprocess()<br/>Frontend → Python"]
        postprocess["postprocess()<br/>Python → Frontend"]
        get_config["get_config()<br/>Serialize config"]
    end
    
    subgraph "Svelte Side (js/)"
        SvelteTextbox["@gradio/textbox"]
        SvelteChatbot["@gradio/chatbot"]
        SvelteDataframe["@gradio/dataframe"]
    end
    
    Textbox --> preprocess
    Textbox --> postprocess
    Textbox --> get_config
    
    get_config -.Config JSON.-> SvelteTextbox
```

**Component Lifecycle:**

| Method | Purpose | Example |
|--------|---------|---------|
| `preprocess()` | Convert frontend data to Python types | [gradio/components/base.py:350-400]() |
| `postprocess()` | Convert Python output to frontend format | [gradio/components/base.py:400-450]() |
| `get_config()` | Serialize component state to JSON | [gradio/blocks.py:273-311]() |

**Sources:** [gradio/components/base.py:1-500](), [gradio/blocks.py:273-311]()

### Routes and Server

The backend runs on FastAPI and provides REST and SSE endpoints.

```mermaid
graph LR
    App["App<br/>(routes.py:241)<br/>FastAPI instance"]
    
    subgraph "API Routes (routes.py)"
        config["/config"]
        predict["/api/predict"]
        queue_data["/queue/data"]
        upload["/api/upload"]
    end
    
    subgraph "Handlers"
        predict_route["predict_route()<br/>(routes.py:900-1000)"]
        queue_join["queue/join<br/>(routes.py:1200-1300)"]
        upload_handler["upload_file()<br/>(routes.py:700-800)"]
    end
    
    App --> config
    App --> predict
    App --> queue_data
    App --> upload
    
    predict --> predict_route
    queue_data --> queue_join
    upload --> upload_handler
```

**Key API Endpoints:**

| Endpoint | Purpose | Implementation |
|----------|---------|----------------|
| `/config` | Returns app configuration JSON | [gradio/routes.py:640-680]() |
| `/api/predict/<fn_index>` | Executes a function directly | [gradio/routes.py:900-1000]() |
| `/queue/join` | Joins request queue | [gradio/routes.py:1200-1300]() |
| `/queue/data` | SSE stream for queue updates | [gradio/routes.py:1300-1400]() |
| `/api/upload` | Uploads files to cache | [gradio/routes.py:700-800]() |

**Sources:** [gradio/routes.py:241-450](), [gradio/routes.py:640-1400]()

## Request Processing Flow

This diagram shows the complete lifecycle of a user interaction from frontend to backend and back.

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Svelte Frontend"
    participant Routes as "FastAPI App"
    participant Queue as "Queue<br/>(queueing.py)"
    participant BlockFn as "BlockFunction"
    participant Component as "Component"
    participant UserFn as "User Function"
    
    User->>Frontend: Click button/submit
    Frontend->>Routes: POST /api/predict/<fn_index>
    
    alt Queue Enabled
        Routes->>Queue: enqueue_request()
        Queue->>Queue: Check concurrency_limit
        Queue->>BlockFn: Execute when slot available
    else Direct Execution
        Routes->>BlockFn: Execute immediately
    end
    
    BlockFn->>Component: preprocess(raw_data)
    Component-->>BlockFn: Python object
    BlockFn->>UserFn: fn(*inputs)
    
    alt Generator Function
        loop Streaming
            UserFn-->>BlockFn: yield result
            BlockFn->>Component: postprocess(result)
            Component-->>Routes: JSON chunk
            Routes-->>Frontend: SSE event
        end
    else Regular Function
        UserFn-->>BlockFn: return result
        BlockFn->>Component: postprocess(result)
        Component-->>Routes: JSON response
        Routes-->>Frontend: JSON
    end
    
    Frontend-->>User: Display result
```

**Process Steps:**

1. **Event Trigger**: User interaction generates an event (e.g., button click, text input change)
2. **API Call**: Frontend calls `/api/predict/<fn_index>` with input data
3. **Queue Management** (optional): Request enters queue with concurrency controls [gradio/queueing.py:100-300]()
4. **Preprocessing**: Components transform frontend data to Python types [gradio/components/base.py:350-400]()
5. **Execution**: User's Python function runs with processed inputs [gradio/block_function.py:1-200]()
6. **Postprocessing**: Components transform Python output to frontend format [gradio/components/base.py:400-450]()
7. **Response**: Data sent back as JSON or SSE stream [gradio/routes.py:900-1000]()

**Sources:** [gradio/routes.py:900-1400](), [gradio/queueing.py:100-500](), [gradio/block_function.py:1-200]()

## Frontend Architecture

The frontend is built with Svelte 5 and organized as a pnpm monorepo.

```mermaid
graph TB
    subgraph "Main Application (js/app/)"
        MainApp["App.svelte<br/>Main entry point"]
        Render["render() system"]
        APIClient["api.ts<br/>Backend communication"]
    end
    
    subgraph "Component Packages (js/)"
        Textbox["@gradio/textbox"]
        Chatbot["@gradio/chatbot"]
        Dataframe["@gradio/dataframe"]
        Button["@gradio/button"]
        Theme["@gradio/theme"]
    end
    
    subgraph "Shared Utilities"
        Client["@gradio/client<br/>JS client library"]
        Core["@gradio/core<br/>Shared utilities"]
    end
    
    MainApp --> Render
    MainApp --> APIClient
    
    Render --> Textbox
    Render --> Chatbot
    Render --> Dataframe
    Render --> Button
    
    Textbox --> Core
    Chatbot --> Core
    Dataframe --> Core
    
    APIClient --> Client
```

**Key Frontend Components:**

| Package | Purpose | Location |
|---------|---------|----------|
| `@self/app` | Main application shell | [js/app/]() |
| `@gradio/*` | Individual component packages | [js/]() |
| `@gradio/client` | JS client for API communication | [client/js/]() |
| `@gradio/theme` | Theming system | [js/theme/]() |

**Sources:** [js/app/package.json:1-20](), [package.json:1-100]()

## Client Libraries

Gradio provides Python and JavaScript client libraries for programmatic access to Gradio apps.

```mermaid
graph TB
    RemoteApp["Running Gradio App<br/>(Interface or Blocks)"]
    
    subgraph "Python Client (client/python/)"
        PyClient["Client(src, token)<br/>gradio_client/client.py"]
        PyPredict["predict()<br/>Blocking call"]
        PySubmit["submit()<br/>Returns Job"]
        PyViewAPI["view_api()<br/>Introspection"]
    end
    
    subgraph "JavaScript Client (client/js/)"
        JSClient["client.connect(src)<br/>@gradio/client"]
        JSSubmit["submit()<br/>Returns iterator"]
        JSPredict["predict()<br/>Promise"]
    end
    
    subgraph "API Communication"
        HTTP["HTTP POST<br/>/api/predict"]
        SSE["SSE Stream<br/>/queue/data"]
        Upload["File Upload<br/>/api/upload"]
    end
    
    PyClient --> PyPredict
    PyClient --> PySubmit
    PyClient --> PyViewAPI
    
    JSClient --> JSSubmit
    JSClient --> JSPredict
    
    PyPredict --> HTTP
    PySubmit --> SSE
    JSSubmit --> SSE
    
    HTTP --> RemoteApp
    SSE --> RemoteApp
    Upload --> RemoteApp
```

**Client Features:**

| Feature | Python | JavaScript |
|---------|--------|------------|
| Blocking calls | `predict()` | `predict()` (Promise) |
| Async calls | `submit()` returns `Job` | `submit()` returns iterator |
| Streaming | Iterator from `Job` | Async iterator |
| File upload | Automatic | Automatic |
| Authentication | Token support | Token support |

**Sources:** [gradio/external.py:1-200](), [README mentions client libraries]()

## Configuration and State Management

```mermaid
graph TB
    subgraph "Configuration Generation"
        Blocks["Blocks instance"]
        GetConfig["get_config_file()<br/>(blocks.py:1400-1500)"]
        ConfigDict["BlocksConfigDict<br/>JSON configuration"]
    end
    
    subgraph "State Management (routes.py:241)"
        StateHolder["StateHolder<br/>(state_holder.py)"]
        SessionState["SessionState<br/>Per-user state"]
        StateComponent["gr.State<br/>Component"]
    end
    
    subgraph "Frontend State"
        FrontendConfig["Config JSON<br/>from /config"]
        ComponentState["Component state"]
    end
    
    Blocks --> GetConfig
    GetConfig --> ConfigDict
    ConfigDict --> FrontendConfig
    
    StateHolder --> SessionState
    StateComponent --> SessionState
    SessionState --> ComponentState
```

**State Management:**
- **Server-side state**: `StateHolder` [gradio/state_holder.py:1-100]() maintains per-session state
- **Component state**: `gr.State` [gradio/components/state.py:1-50]() stores stateful data
- **Configuration**: `get_config_file()` [gradio/blocks.py:1400-1500]() serializes app to JSON

**Sources:** [gradio/blocks.py:1400-1600](), [gradio/state_holder.py:1-100](), [gradio/routes.py:241-280]()

## Networking and Deployment

```mermaid
graph TB
    subgraph "Launch Process (blocks.py:1800-2000)"
        Launch["launch()"]
        SetupServer["Setup FastAPI app"]
        StartServer["Start uvicorn"]
        SetupTunnel["setup_tunnel()<br/>(networking.py:22-60)"]
    end
    
    subgraph "Local Server"
        Uvicorn["Uvicorn<br/>ASGI server"]
        LocalURL["http://localhost:7860"]
    end
    
    subgraph "Share Link (Optional)"
        Tunnel["Tunnel<br/>(tunneling.py)"]
        ShareServer["Gradio Share Server"]
        PublicURL["https://*.gradio.live"]
    end
    
    subgraph "Spaces Deployment"
        HFSpaces["Hugging Face Spaces"]
        SpacesURL["https://huggingface.co/spaces/..."]
    end
    
    Launch --> SetupServer
    SetupServer --> StartServer
    StartServer --> Uvicorn
    Uvicorn --> LocalURL
    
    Launch --> SetupTunnel
    SetupTunnel --> Tunnel
    Tunnel --> ShareServer
    ShareServer --> PublicURL
    
    Launch -.Optional.-> HFSpaces
    HFSpaces --> SpacesURL
```

**Deployment Options:**

| Mode | Configuration | Use Case |
|------|---------------|----------|
| Local | `demo.launch()` | Development |
| Share link | `demo.launch(share=True)` | Quick sharing [gradio/networking.py:22-60]() |
| HF Spaces | Push to Spaces repo | Production hosting |
| Custom server | `mount_gradio_app(app, blocks)` | Embed in FastAPI [gradio/routes.py:2500-2600]() |

**Sources:** [gradio/blocks.py:1800-2200](), [gradio/networking.py:22-77](), [gradio/routes.py:2500-2600]()

## Data Flow Summary

This diagram traces how data flows through the entire system from user input to output.

```mermaid
graph LR
    UserInput["User Input"]
    
    subgraph "Frontend"
        UIComponent["UI Component"]
        Serialize["Serialize to JSON"]
    end
    
    subgraph "Network"
        HTTP["HTTP POST"]
        FileUpload["/api/upload<br/>for files"]
    end
    
    subgraph "Backend Processing"
        RouteHandler["Route Handler"]
        Preprocess["Component.preprocess()"]
        UserFunc["User Function"]
        Postprocess["Component.postprocess()"]
    end
    
    subgraph "Response"
        JSON["JSON Response"]
        SSE["SSE Stream<br/>(generators)"]
    end
    
    UserInput --> UIComponent
    UIComponent --> Serialize
    Serialize --> HTTP
    Serialize -.files.-> FileUpload
    
    HTTP --> RouteHandler
    FileUpload --> RouteHandler
    
    RouteHandler --> Preprocess
    Preprocess --> UserFunc
    UserFunc --> Postprocess
    
    Postprocess --> JSON
    Postprocess --> SSE
    
    JSON --> UIComponent
    SSE --> UIComponent
```

**Data Transformation Pipeline:**

1. **Frontend Serialization**: Component converts UI state to JSON/FormData
2. **File Upload**: Files uploaded to `/api/upload`, receive temporary paths [gradio/routes.py:700-800]()
3. **Preprocessing**: `Component.preprocess()` converts JSON to Python objects [gradio/components/base.py:350-400]()
4. **Execution**: User function processes inputs
5. **Postprocessing**: `Component.postprocess()` converts outputs to JSON [gradio/components/base.py:400-450]()
6. **Response**: Sent as JSON (regular functions) or SSE stream (generators)

**Sources:** [gradio/routes.py:700-1400](), [gradio/components/base.py:350-450](), [gradio/processing_utils.py:1-300]()

## Key Design Patterns

### Context Managers for UI Building

```python
# Example from interface.py and blocks.py
with gr.Blocks() as demo:
    with gr.Row():
        input = gr.Textbox()
        output = gr.Textbox()
    btn.click(fn, inputs=input, outputs=output)
```

The `Blocks` and layout classes use context managers to build hierarchical UIs [gradio/blocks.py:492-540]().

### Event System

Events are defined using EventListener classes [gradio/events.py:100-300]() and trigger Dependency objects [gradio/events.py:400-600]() that wrap user functions.

### Dual Implementation Pattern

Every UI component has:
- Python class with `preprocess()`, `postprocess()`, `get_config()` [gradio/components/base.py:1-500]()
- Matching Svelte component in `js/@gradio/` packages

**Sources:** [gradio/blocks.py:492-540](), [gradio/events.py:100-600](), [gradio/components/base.py:1-500]()

---

# Page: Core Python Architecture

# Core Python Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [gradio/__init__.py](gradio/__init__.py)
- [gradio/blocks.py](gradio/blocks.py)
- [gradio/chat_interface.py](gradio/chat_interface.py)
- [gradio/data_classes.py](gradio/data_classes.py)
- [gradio/events.py](gradio/events.py)
- [gradio/external.py](gradio/external.py)
- [gradio/helpers.py](gradio/helpers.py)
- [gradio/interface.py](gradio/interface.py)
- [gradio/networking.py](gradio/networking.py)
- [gradio/processing_utils.py](gradio/processing_utils.py)
- [gradio/queueing.py](gradio/queueing.py)
- [gradio/route_utils.py](gradio/route_utils.py)
- [gradio/routes.py](gradio/routes.py)
- [gradio/test_data/blocks_configs.py](gradio/test_data/blocks_configs.py)
- [gradio/tunneling.py](gradio/tunneling.py)
- [gradio/utils.py](gradio/utils.py)
- [js/spa/test/test_chatinterface_streaming_echo.spec.ts](js/spa/test/test_chatinterface_streaming_echo.spec.ts)
- [test/test_blocks.py](test/test_blocks.py)
- [test/test_chat_interface.py](test/test_chat_interface.py)
- [test/test_components.py](test/test_components.py)
- [test/test_external.py](test/test_external.py)
- [test/test_helpers.py](test/test_helpers.py)
- [test/test_interfaces.py](test/test_interfaces.py)
- [test/test_networking.py](test/test_networking.py)
- [test/test_processing_utils.py](test/test_processing_utils.py)
- [test/test_queueing.py](test/test_queueing.py)
- [test/test_routes.py](test/test_routes.py)
- [test/test_tunneling.py](test/test_tunneling.py)
- [test/test_utils.py](test/test_utils.py)

</details>



## Purpose and Scope

This document provides an overview of Gradio's Python backend architecture, covering the core classes, design patterns, and subsystems that enable building machine learning web applications. The Python backend is responsible for:

- Defining the application structure via the `Blocks` and `Interface` APIs
- Managing components and their lifecycle
- Handling user interactions through an event system
- Processing requests via FastAPI routes
- Managing concurrent execution with queueing
- Serving files and handling security

For information about specific subsystems, see: [Interface System](#2.1), [Blocks System](#2.2), [Component System](#2.3), [Events and Dependencies](#2.4), [Routes and Server](#2.5), [Queue and Concurrency](#2.6), [Networking and Tunneling](#2.7), and [File Processing and Security](#2.8).

For information about the JavaScript/Svelte frontend, see [Frontend System](#3).

---

## Block Hierarchy and Core Classes

Gradio's architecture is built around a hierarchy of `Block` classes. Every UI element—whether it's a component like `Textbox`, a layout like `Row`, or the application itself—is a `Block`.

### Block Class Hierarchy

```mermaid
graph TD
    Block["Block<br/>(gradio/blocks.py:108-437)"]
    BlockContext["BlockContext<br/>(gradio/blocks.py:439-545)"]
    Component["Component<br/>(gradio/components/base.py)"]
    Blocks["Blocks<br/>(gradio/blocks.py:833+)"]
    Interface["Interface<br/>(gradio/interface.py:42-732)"]
    
    Block --> BlockContext
    BlockContext --> Component
    BlockContext --> Blocks
    BlockContext --> Layouts["Layout Classes<br/>(Row, Column, Tab, etc.)"]
    Blocks --> Interface
    Component --> ConcreteComponents["Concrete Components<br/>(Textbox, Image, Button, etc.)"]
    
    Block -.properties.-> BlockProps["• _id: int<br/>• visible: bool<br/>• elem_id: str<br/>• elem_classes: list"]
    BlockContext -.properties.-> ContextProps["• children: list[Block]<br/>• parent: BlockContext"]
    Component -.methods.-> ComponentMethods["• preprocess()<br/>• postprocess()<br/>• example_value()"]
    Blocks -.properties.-> BlocksProps["• blocks: dict[int, Block]<br/>• fns: dict[int, BlockFunction]<br/>• dependencies: list[Dependency]"]
```

**Sources:** [gradio/blocks.py:108-437](), [gradio/blocks.py:439-545](), [gradio/blocks.py:833+](), [gradio/interface.py:42-732]()

### Key Responsibilities by Class

| Class | Purpose | Key Methods/Properties |
|-------|---------|------------------------|
| `Block` | Base class for all renderable elements | `render()`, `unrender()`, `get_config()`, `_id`, `visible` |
| `BlockContext` | Container that can hold child blocks | `add()`, `children`, `__enter__/__exit__` |
| `Component` | Base for input/output components | `preprocess()`, `postprocess()`, `process_example()` |
| `Blocks` | Main application class with event handling | `launch()`, `queue()`, `set_event_trigger()`, `process_api()` |
| `Interface` | High-level wrapper for simple ML demos | Constructor creates Blocks structure automatically |

**Sources:** [gradio/blocks.py:108-437](), [gradio/blocks.py:439-545](), [gradio/interface.py:84-542]()

---

## Application Initialization Flow

When a Gradio app is created, it follows a specific initialization sequence that constructs the UI structure, registers events, and prepares the server.

### Initialization Sequence Diagram

```mermaid
sequenceDiagram
    participant User as User Code
    participant Blocks as Blocks Instance
    participant Context as Context Stack
    participant Components as Component Instances
    participant Events as Event System
    participant App as FastAPI App
    
    User->>Blocks: with gr.Blocks():
    Blocks->>Context: __enter__() - Push to context stack
    
    User->>Components: gr.Textbox(), gr.Button(), etc.
    Components->>Components: __init__(render=True by default)
    Components->>Context: render() - Register with current context
    Context->>Blocks: Add to blocks dict {_id: component}
    
    User->>Components: component.click(fn, inputs, outputs)
    Components->>Events: Create Dependency object
    Events->>Blocks: Add to dependencies list
    
    Blocks->>Context: __exit__() - Pop from context
    Blocks->>Blocks: fill_expected_parents() - Organize layout
    
    User->>Blocks: demo.launch()
    Blocks->>App: App.create_app(blocks, app_kwargs)
    App->>App: configure_app() - Set auth, blocks ref
    App->>App: Register FastAPI routes
    Blocks->>Blocks: get_config_file() - Serialize to JSON
    App->>App: Start uvicorn server
```

**Sources:** [gradio/blocks.py:1337-1444](), [gradio/blocks.py:190-215](), [gradio/routes.py:427-495](), [gradio/blocks.py:534-539]()

### Context Management

Gradio uses a context stack pattern to track which `BlockContext` is currently active. When components are created with `render=True`, they automatically register with the current context.

```mermaid
graph LR
    subgraph "Context Stack During Construction"
        Stack1["None<br/>(No context)"]
        Stack2["Blocks<br/>(gr.Blocks())"]
        Stack3["Column<br/>(gr.Column())"]
        Stack4["Row<br/>(gr.Row())"]
    end
    
    Stack1 -->|"with Blocks():"| Stack2
    Stack2 -->|"with Column():"| Stack3
    Stack3 -->|"with Row():"| Stack4
    Stack4 -->|"exit Row"| Stack3
    Stack3 -->|"exit Column"| Stack2
    Stack2 -->|"exit Blocks"| Stack1
```

The context stack is managed by `set_render_context()` and `get_render_context()` in [gradio/context.py]().

**Sources:** [gradio/blocks.py:492-539](), [gradio/context.py]()

---

## Request Processing Architecture

When a user interacts with a Gradio app (e.g., clicks a button), the request flows through multiple layers from the frontend to the Python function and back.

### End-to-End Request Flow

```mermaid
graph TB
    subgraph "Frontend"
        UI["UI Component<br/>(Svelte)"]
        Dispatch["Event Dispatch"]
    end
    
    subgraph "Network"
        HTTP["HTTP POST<br/>/gradio_api/api/predict/fn_index"]
        SSE["SSE Stream<br/>/gradio_api/queue/data"]
    end
    
    subgraph "FastAPI Routes (routes.py)"
        PredictRoute["predict_route()<br/>(routes.py:1087-1152)"]
        QueueRoute["sse_stream()<br/>(routes.py:1368-1446)"]
    end
    
    subgraph "Queue System (queueing.py)"
        Queue["Queue.process_events()<br/>(queueing.py:478-732)"]
        EventProcessor["Event.process()<br/>(queueing.py:152-473)"]
    end
    
    subgraph "Blocks Processing (blocks.py)"
        ProcessAPI["Blocks.process_api()<br/>(blocks.py:1898-2110)"]
        CallFunction["Blocks.call_function()<br/>(blocks.py:2112-2293)"]
    end
    
    subgraph "Component & Function Layer"
        Preprocess["Component.preprocess()"]
        UserFn["User Python Function"]
        Postprocess["Component.postprocess()"]
    end
    
    UI --> Dispatch
    Dispatch --> HTTP
    HTTP --> PredictRoute
    
    PredictRoute -->|"queue=True"| Queue
    PredictRoute -->|"queue=False"| ProcessAPI
    
    Queue --> EventProcessor
    EventProcessor --> SSE
    EventProcessor --> ProcessAPI
    
    ProcessAPI --> CallFunction
    CallFunction --> Preprocess
    Preprocess --> UserFn
    UserFn --> Postprocess
    Postprocess --> CallFunction
    CallFunction --> ProcessAPI
    
    ProcessAPI -->|Response| PredictRoute
    ProcessAPI -->|Generator yields| EventProcessor
    EventProcessor -->|SSE events| QueueRoute
    QueueRoute --> SSE
    SSE --> UI
```

**Sources:** [gradio/routes.py:1087-1152](), [gradio/routes.py:1368-1446](), [gradio/queueing.py:478-732](), [gradio/blocks.py:1898-2110](), [gradio/blocks.py:2112-2293]()

### Request Processing Stages

1. **Route Handling** ([gradio/routes.py:1087-1152]())
   - FastAPI route receives POST at `/gradio_api/api/predict/<fn_index>` or named API endpoint
   - Validates request body using `PredictBody` or `SimplePredictBody` pydantic models
   - Determines if request should be queued or processed directly

2. **Queue Processing** ([gradio/queueing.py:478-732]())
   - `Queue.process_events()` manages concurrent execution with `concurrency_limit`
   - Creates `Event` objects and adds them to processing queue
   - Streams results via Server-Sent Events (SSE)

3. **API Processing** ([gradio/blocks.py:1898-2110]())
   - `Blocks.process_api()` looks up the `BlockFunction` by `fn_index`
   - Prepares inputs using `state_holder` for session management
   - Calls `Blocks.call_function()` with processed inputs

4. **Function Execution** ([gradio/blocks.py:2112-2293]())
   - Preprocesses inputs via `Component.preprocess()`
   - Executes user function (handles sync, async, and generator functions)
   - Postprocesses outputs via `Component.postprocess()`
   - Handles file uploads via `processing_utils.move_files_to_cache()`

**Sources:** [gradio/routes.py:1087-1152](), [gradio/queueing.py:152-732](), [gradio/blocks.py:1898-2293]()

---

## Subsystem Integration

The following diagram shows how the major subsystems interact during typical operations:

### Component Interaction Map

```mermaid
graph TB
    subgraph "Application Layer"
        Interface["Interface"]
        Blocks["Blocks"]
    end
    
    subgraph "Component Layer"
        Components["Components<br/>(Textbox, Image, etc.)"]
        State["State Component"]
    end
    
    subgraph "Event & Execution Layer"
        EventListener["EventListener"]
        Dependency["Dependency"]
        BlockFunction["BlockFunction"]
    end
    
    subgraph "Server Layer"
        App["FastAPI App"]
        Routes["Route Handlers"]
        Queue["Queue System"]
        StateHolder["StateHolder"]
    end
    
    subgraph "External Services"
        Tunneling["Tunneling (frpc)"]
        FileSystem["File System Cache"]
    end
    
    Interface -->|extends| Blocks
    Blocks -->|contains| Components
    Blocks -->|contains| State
    
    Components -->|defines events| EventListener
    EventListener -->|creates| Dependency
    Dependency -->|wraps| BlockFunction
    
    Blocks -->|"launch() creates"| App
    App -->|configures| Routes
    App -->|references| Blocks
    
    Routes -->|queues to| Queue
    Routes -->|"direct call to"| Blocks
    Queue -->|"calls"| Blocks
    
    Blocks -->|uses| StateHolder
    StateHolder -->|manages| State
    
    Blocks -->|"share=True"| Tunneling
    Components -->|"read/write"| FileSystem
    BlockFunction -->|"read/write"| FileSystem
```

**Sources:** [gradio/interface.py:42-732](), [gradio/blocks.py:833-1444](), [gradio/events.py:1-800](), [gradio/routes.py:241-424](), [gradio/queueing.py:1-900]()

---

## Key Design Patterns

### 1. Component Registry Pattern

All blocks are registered in a central `blocks` dictionary mapping `_id` to `Block` instances. This enables:
- Configuration serialization via `get_config_file()`
- Efficient lookup during event handling
- Proper cleanup and lifecycle management

```python
# From gradio/blocks.py:611-617
class BlocksConfig:
    def __init__(self, root_block: Blocks):
        self._id: int = 0
        self.root_block = root_block
        self.blocks: dict[int, Component | Block] = {}
        self.fns: dict[int, BlockFunction] = {}
```

**Sources:** [gradio/blocks.py:611-617](), [gradio/blocks.py:190-215]()

### 2. Preprocess/Postprocess Pattern

Components transform data between frontend and Python representations:
- `preprocess()`: Frontend JSON → Python objects (e.g., base64 string → PIL Image)
- `postprocess()`: Python objects → Frontend JSON (e.g., NumPy array → base64 string)

This pattern is defined in the `Component` base class and implemented by all concrete components.

**Sources:** [gradio/components/base.py](), Diagram 3 from high-level overview

### 3. Event Listener Pattern

User interactions trigger events that create `Dependency` objects:

```python
# Usage pattern
button.click(fn=process, inputs=[textbox], outputs=[output])
# Creates a Dependency with EventListener
```

The `Dependency` wraps the user's function in a `BlockFunction` that handles preprocessing, execution, and postprocessing.

**Sources:** [gradio/events.py:200-500](), [gradio/blocks.py:619-730]()

### 4. Queue with Concurrency Control

The `Queue` class manages concurrent request execution:
- Uses `CapacityLimiter` from `anyio` for concurrency limits
- Streams results via SSE for generator functions
- Maintains session state via `StateHolder`

**Sources:** [gradio/queueing.py:60-732]()

---

## Configuration and Serialization

Gradio apps are serialized to JSON configuration that the frontend consumes. The configuration includes:
- Component definitions with IDs and properties
- Dependencies (event handlers) with input/output mappings
- Layout structure

### Configuration Generation

```mermaid
graph LR
    Blocks["Blocks Instance"] --> GetConfig["get_config_file()"]
    GetConfig --> ComponentConfigs["Component Configs"]
    GetConfig --> Dependencies["Dependencies List"]
    GetConfig --> LayoutTree["Layout Tree"]
    
    ComponentConfigs --> JSON["BlocksConfigDict"]
    Dependencies --> JSON
    LayoutTree --> JSON
    
    JSON --> Frontend["Frontend App"]
```

The `get_config_file()` method at [gradio/blocks.py:1540-1732]() recursively walks the block tree to generate configuration.

**Sources:** [gradio/blocks.py:1540-1732](), [gradio/data_classes.py:1-200]()

---

## State Management

Gradio uses a `StateHolder` class to manage session-specific state:

- **Session State**: Each session (identified by `session_hash`) has its own `SessionState` object
- **State Components**: `gr.State()` components store values that persist across function calls within a session
- **Lifecycle**: Session state is created on first request and cleaned up after inactivity

The state flow:

```mermaid
sequenceDiagram
    participant Client
    participant Routes
    participant StateHolder
    participant SessionState
    participant Function
    
    Client->>Routes: First request (no session_hash)
    Routes->>StateHolder: get_session(new_session_hash)
    StateHolder->>SessionState: Create new SessionState
    SessionState-->>StateHolder: Return session
    StateHolder-->>Routes: Return session
    
    Routes->>Function: Call with inputs + state values
    Function->>Function: Process
    Function-->>Routes: Return outputs + updated state
    
    Routes->>SessionState: Update state values
    Routes-->>Client: Response with session_hash
    
    Client->>Routes: Subsequent request (with session_hash)
    Routes->>StateHolder: get_session(session_hash)
    StateHolder-->>Routes: Existing session
    Routes->>Function: Call with stored state
```

**Sources:** [gradio/state_holder.py](), [gradio/blocks.py:1898-2110]()

---

## Launch and Server Lifecycle

The `launch()` method orchestrates server startup:

### Launch Sequence

```mermaid
graph TD
    Launch["demo.launch()"] --> ValidateQueue["Validate queue config"]
    ValidateQueue --> CreateApp["App.create_app(blocks)"]
    CreateApp --> ConfigureApp["app.configure_app(blocks)"]
    ConfigureApp --> SetupAuth["Setup authentication"]
    SetupAuth --> RegisterRoutes["Register FastAPI routes"]
    RegisterRoutes --> StartQueue["Start queue if enabled"]
    StartQueue --> StartServer["Start uvicorn server"]
    StartServer --> ShareCheck{"share=True?"}
    ShareCheck -->|Yes| SetupTunnel["networking.setup_tunnel()"]
    ShareCheck -->|No| Complete["Return app, local_url, share_url"]
    SetupTunnel --> Complete
```

Key steps:
1. **App Creation** ([gradio/routes.py:427-495]()): Creates FastAPI `App` instance with custom middleware
2. **Route Registration** ([gradio/routes.py:496-1900]()): Registers all API endpoints under `/gradio_api`
3. **Queue Initialization** ([gradio/blocks.py:1447-1495]()): Starts background task for queue processing if enabled
4. **Server Start**: Uses uvicorn to serve the FastAPI app
5. **Tunneling** ([gradio/networking.py:22-60]()): If `share=True`, establishes tunnel via `frpc` binary

**Sources:** [gradio/blocks.py:1337-1495](), [gradio/routes.py:427-495](), [gradio/networking.py:22-60]()

---

## File Handling and Caching

Gradio maintains a file cache for uploaded files and generated outputs:

- **Upload Folder**: `GRADIO_TEMP_DIR` or system temp dir + `/gradio`
- **File Movement**: `move_uploaded_files_to_cache()` in [gradio/route_utils.py:800-900]()
- **Hashing**: Files are hashed with `hash_file()` to create unique cache directories
- **Cleanup**: `delete_cache` parameter enables periodic cleanup of old files

File data is represented by the `FileData` dataclass which includes `path`, `url`, and metadata.

**Sources:** [gradio/processing_utils.py:1-500](), [gradio/route_utils.py:800-900](), [gradio/data_classes.py:100-200]()

---

## Summary

The Core Python Architecture of Gradio is organized around:

1. **Block Hierarchy**: All UI elements inherit from `Block`, with `BlockContext` for containers and `Component` for I/O
2. **Two-Level API**: `Interface` for simple cases, `Blocks` for complex apps
3. **Event System**: User interactions create `Dependency` objects that wrap user functions
4. **FastAPI Server**: `App` class handles routing, authentication, and request processing
5. **Queue System**: Manages concurrency and enables streaming with SSE
6. **Component Protocol**: Preprocess/postprocess pattern transforms data between frontend and Python

For detailed information about each subsystem, see the respective wiki pages: [Interface System](#2.1), [Blocks System](#2.2), [Component System](#2.3), [Events and Dependencies](#2.4), [Routes and Server](#2.5), [Queue and Concurrency](#2.6), [Networking and Tunneling](#2.7), and [File Processing and Security](#2.8).

---

# Page: Interface System

# Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio/interface.py](gradio/interface.py)
- [gradio/networking.py](gradio/networking.py)
- [gradio/tunneling.py](gradio/tunneling.py)
- [test/test_networking.py](test/test_networking.py)
- [test/test_tunneling.py](test/test_tunneling.py)

</details>



The Interface system provides Gradio's primary high-level API for creating web-based machine learning demos. It wraps Python functions with automatically generated UI components, handling input/output processing, layout rendering, and event management. This system abstracts away the complexity of the underlying [Blocks System](#2.2) while providing extensive customization options for demos and applications.

For low-level UI composition and custom layouts, see [Blocks System](#2.2). For component-specific functionality, see [UI Components](#3). For deployment and sharing mechanisms, see [Routes and Networking](#2.4).

## Core Architecture

The `Interface` class serves as the primary entry point, inheriting from `Blocks` and providing a simplified API for function wrapping. The system automatically infers appropriate UI components from function signatures and handles the complete data flow from user input to function execution to result display.

```mermaid
graph TD
    subgraph "Interface System Core"
        Interface["Interface Class<br/>gradio/interface.py:44"]
        Blocks["Blocks Base<br/>Inherited"]
        Components["Component System<br/>Input/Output"]
    end
    
    subgraph "Function Integration"
        UserFunction["User Function<br/>fn parameter"]
        Pipeline["HuggingFace Pipeline<br/>from_pipeline()"]
        FunctionWrapper["Function Wrapper<br/>Event Handling"]
    end
    
    subgraph "UI Rendering"
        InputColumn["Input Column<br/>render_input_column()"]
        OutputColumn["Output Column<br/>render_output_column()"]
        Controls["Control Buttons<br/>Submit/Clear/Stop"]
        Examples["Examples Display<br/>render_examples()"]
    end
    
    subgraph "Data Processing"
        Preprocessing["Input Processing<br/>Component.preprocess()"]
        Postprocessing["Output Processing<br/>Component.postprocess()"]
        StateManagement["State Management<br/>State Components"]
    end
    
    Interface --> Blocks
    Interface --> Components
    UserFunction --> FunctionWrapper
    Pipeline --> Interface
    
    Interface --> InputColumn
    Interface --> OutputColumn
    Interface --> Controls
    Interface --> Examples
    
    FunctionWrapper --> Preprocessing
    Preprocessing --> UserFunction
    UserFunction --> Postprocessing
    Components --> StateManagement
    
    InputColumn --> Components
    OutputColumn --> Components
```

Sources: [gradio/interface.py:1-705]()

## Function Wrapping System

The Interface system provides multiple ways to wrap functions, including direct function passing and automatic pipeline integration. The system analyzes function signatures to determine appropriate component types and handles parameter mapping.

```mermaid
graph LR
    subgraph "Function Sources"
        DirectFunction["Python Function<br/>fn parameter"]
        HFPipeline["HuggingFace Pipeline<br/>transformers/diffusers"]
        JSPipeline["JavaScript Pipeline<br/>WASM environment"]
    end
    
    subgraph "Analysis Phase"
        SignatureInspection["Signature Analysis<br/>inspect.getfullargspec()"]
        TypeHints["Type Hint Extraction<br/>utils.get_type_hints()"]
        ParameterMapping["Parameter Mapping<br/>Component Labels"]
    end
    
    subgraph "Component Creation"
        InputComponents["Input Components<br/>main_input_components"]
        OutputComponents["Output Components<br/>output_components"]
        AdditionalInputs["Additional Inputs<br/>additional_input_components"]
    end
    
    subgraph "Integration Methods"
        FromPipeline["from_pipeline()<br/>Class Method"]
        DirectInit["__init__()<br/>Direct Creation"]
        LoadFromJS["load_from_js_pipeline()<br/>WASM Support"]
    end
    
    DirectFunction --> SignatureInspection
    HFPipeline --> FromPipeline
    JSPipeline --> LoadFromJS
    
    SignatureInspection --> TypeHints
    TypeHints --> ParameterMapping
    ParameterMapping --> InputComponents
    ParameterMapping --> OutputComponents
    
    FromPipeline --> DirectInit
    LoadFromJS --> DirectInit
    DirectInit --> AdditionalInputs
```

Sources: [gradio/interface.py:64-87](), [gradio/interface.py:463-494]()

## Interface Types and Layout Rendering

The system supports four distinct interface types that determine layout and behavior. Each type has specific rendering logic and component arrangements.

| Interface Type | Description | Input Components | Output Components | Use Case |
|---|---|---|---|---|
| `STANDARD` | Full input/output interface | Required | Required | Standard ML demos |
| `INPUT_ONLY` | Input collection only | Required | None | Data collection forms |
| `OUTPUT_ONLY` | Generation interface | None | Required | Content generators |
| `UNIFIED` | Single component for both | Same as output | Same as input | Interactive editors |

```mermaid
graph TD
    subgraph "Interface Type Detection"
        TypeCheck["Interface Type Logic<br/>lines 218-334"]
        StandardType["STANDARD<br/>inputs && outputs"]
        InputOnly["INPUT_ONLY<br/>outputs == []"]
        OutputOnly["OUTPUT_ONLY<br/>inputs == []"]
        UnifiedType["UNIFIED<br/>same components"]
    end
    
    subgraph "Rendering Methods"
        RenderTitle["render_title_description()<br/>Title/Description"]
        RenderInput["render_input_column()<br/>Input Layout"]
        RenderOutput["render_output_column()<br/>Output Layout"]
        RenderExamples["render_examples()<br/>Examples Display"]
        RenderArticle["render_article()<br/>Article Content"]
    end
    
    subgraph "UI Components"
        SubmitBtn["Submit Button<br/>submit_btn_parms"]
        ClearBtn["Clear Button<br/>clear_btn_params"]
        StopBtn["Stop Button<br/>stop_btn_parms"]
        FlagBtns["Flag Buttons<br/>flagging_options"]
        DeepLink["Deep Link Button<br/>deep_link"]
    end
    
    TypeCheck --> StandardType
    TypeCheck --> InputOnly
    TypeCheck --> OutputOnly
    TypeCheck --> UnifiedType
    
    StandardType --> RenderInput
    StandardType --> RenderOutput
    InputOnly --> RenderInput
    OutputOnly --> RenderOutput
    UnifiedType --> RenderInput
    
    RenderInput --> SubmitBtn
    RenderInput --> ClearBtn
    RenderInput --> StopBtn
    RenderOutput --> FlagBtns
    RenderOutput --> DeepLink
```

Sources: [gradio/interface.py:218-334](), [gradio/interface.py:572-701]()

## Event System Integration

The Interface system integrates with Gradio's event system to handle user interactions, function execution, and UI updates. Events are attached during the rendering phase and managed through the underlying Blocks system.

```mermaid
sequenceDiagram
    participant User as "User Interaction"
    participant UI as "UI Components"
    participant Events as "Event System"
    participant Interface as "Interface Logic"
    participant Function as "User Function"
    participant Components as "Output Components"
    
    User->>UI: "Click Submit Button"
    UI->>Events: "Trigger submit event"
    Events->>Interface: "attach_submit_events()"
    Interface->>Function: "Call wrapped function"
    Function->>Interface: "Return results"
    Interface->>Components: "Update output components"
    Components->>UI: "Render updated values"
    UI->>User: "Display results"
    
    Note over Events,Interface: "Event chaining for complex workflows"
    Interface->>Events: "Chain additional events"
    Events->>Interface: "Handle clear/flag events"
```

Sources: [gradio/interface.py:553-567](), [gradio/interface.py:708-776]()

## Examples System and Caching

The Interface system includes comprehensive support for examples, with caching capabilities to improve performance. Examples can be provided as nested lists, file paths, or directories with CSV logs.

```mermaid
graph TD
    subgraph "Examples Input"
        NestedList["Nested List<br/>examples parameter"]
        DirectoryPath["Directory Path<br/>String path"]
        CSVLog["CSV Log File<br/>log.csv required"]
    end
    
    subgraph "Caching System"
        CacheExamples["cache_examples<br/>Boolean/lazy"]
        CacheMode["cache_mode<br/>eager/lazy"]
        PreloadExample["preload_example<br/>Integer index"]
    end
    
    subgraph "Examples Processing"
        ExamplesComponent["Examples Component<br/>gradio.Examples"]
        ExampleProcessing["Example Processing<br/>Validation/Formatting"]
        ExampleLabels["example_labels<br/>Custom Labels"]
    end
    
    subgraph "Performance Features"
        EagerCache["Eager Caching<br/>All examples cached at startup"]
        LazyCache["Lazy Caching<br/>Cache on first use"]
        Preloading["Example Preloading<br/>First example loaded"]
    end
    
    NestedList --> ExamplesComponent
    DirectoryPath --> CSVLog
    CSVLog --> ExamplesComponent
    
    CacheExamples --> EagerCache
    CacheExamples --> LazyCache
    CacheMode --> EagerCache
    CacheMode --> LazyCache
    PreloadExample --> Preloading
    
    ExamplesComponent --> ExampleProcessing
    ExampleProcessing --> ExampleLabels
```

Sources: [gradio/interface.py:94-100](), [gradio/interface.py:149-153](), [gradio/interface.py:777-844]()

## State Management and Component Lifecycle

The Interface system handles stateful interactions through State components and manages the complete component lifecycle from initialization to rendering to event handling.

```mermaid
graph LR
    subgraph "Component Initialization"
        ComponentCreation["get_component_instance()<br/>String to Component"]
        ComponentValidation["Component Validation<br/>Type checking"]
        LabelAssignment["Label Assignment<br/>Parameter names"]
    end
    
    subgraph "State Handling"
        StateDetection["State Component Detection<br/>state_input_indexes"]
        StateValidation["State Validation<br/>One input, one output"]
        StateVariable["State Variable Creation<br/>Default values"]
    end
    
    subgraph "Component Configuration"
        InteractiveMode["Interactive Mode<br/>Output components = false"]
        ComponentLabels["Component Labels<br/>Automatic assignment"]
        ComponentProperties["Component Properties<br/>Configuration"]
    end
    
    subgraph "Lifecycle Management"
        ComponentRendering["Component Rendering<br/>render() calls"]
        EventAttachment["Event Attachment<br/>Submit/Clear events"]
        StateUpdates["State Updates<br/>Between interactions"]
    end
    
    ComponentCreation --> ComponentValidation
    ComponentValidation --> LabelAssignment
    
    StateDetection --> StateValidation
    StateValidation --> StateVariable
    StateVariable --> ComponentConfiguration
    
    LabelAssignment --> InteractiveMode
    InteractiveMode --> ComponentLabels
    ComponentLabels --> ComponentProperties
    
    ComponentProperties --> ComponentRendering
    ComponentRendering --> EventAttachment
    EventAttachment --> StateUpdates
```

Sources: [gradio/interface.py:253-298](), [gradio/interface.py:320-349](), [gradio/interface.py:475-494]()

## Flagging and Data Collection

The Interface system provides built-in flagging capabilities for collecting user feedback and problematic inputs/outputs. The flagging system supports multiple modes and custom callbacks.

| Flagging Mode | Behavior | User Interface | Use Case |
|---|---|---|---|
| `"never"` | No flagging | No flag button | Production apps |
| `"manual"` | User-initiated flagging | Flag button visible | Quality control |
| `"auto"` | Automatic flagging | Submit triggers flag | Data collection |

```mermaid
graph TD
    subgraph "Flagging Configuration"
        FlaggingMode["flagging_mode<br/>never/auto/manual"]
        FlaggingOptions["flagging_options<br/>Custom flag types"]
        FlaggingCallback["flagging_callback<br/>CSVLogger default"]
        FlaggingDir["flagging_dir<br/>.gradio/flagged"]
    end
    
    subgraph "Flag Button Rendering"
        FlagBtnCreation["render_flag_btns()<br/>Button creation"]
        FlagBtnAttachment["attach_flagging_events()<br/>Event handling"]
        FlagBtnDisplay["Flag Button Display<br/>Per interface type"]
    end
    
    subgraph "Data Logging"
        CSVLogger["CSVLogger<br/>Default callback"]
        CustomCallback["Custom FlaggingCallback<br/>User-defined"]
        DataStorage["Data Storage<br/>Flagged directory"]
    end
    
    subgraph "Integration Points"
        ComponentSetup["Component Setup<br/>flagging_callback.setup()"]
        EventIntegration["Event Integration<br/>Flag on submit/manual"]
        StateCompatibility["State Compatibility<br/>Disabled with state"]
    end
    
    FlaggingMode --> FlagBtnCreation
    FlaggingOptions --> FlagBtnCreation
    FlaggingCallback --> CSVLogger
    FlaggingCallback --> CustomCallback
    
    FlagBtnCreation --> FlagBtnAttachment
    FlagBtnAttachment --> FlagBtnDisplay
    
    CSVLogger --> DataStorage
    CustomCallback --> DataStorage
    FlaggingDir --> DataStorage
    
    ComponentSetup --> EventIntegration
    EventIntegration --> StateCompatibility
```

Sources: [gradio/interface.py:411-448](), [gradio/interface.py:495-505](), [gradio/interface.py:580-581](), [gradio/interface.py:758-776]()

## Networking and Sharing Integration

The Interface system seamlessly integrates with Gradio's networking capabilities to enable local development, public sharing, and deployment across multiple platforms.

```mermaid
graph TD
    subgraph "Local Development"
        LocalServer["Local FastAPI Server<br/>Built-in server"]
        HotReload["Hot Reload Support<br/>Development mode"]
        LocalURL["Local URL<br/>localhost:port"]
    end
    
    subgraph "Public Sharing"
        ShareToken["share_token<br/>Authentication"]
        TunnelSetup["setup_tunnel()<br/>networking.py"]
        ShareURL["Public Share URL<br/>gradio.live domain"]
        TunnelClass["Tunnel Class<br/>tunneling.py"]
    end
    
    subgraph "Deployment Platforms"
        HuggingFaceSpaces["Hugging Face Spaces<br/>Cloud deployment"]
        CustomServers["Custom Servers<br/>Self-hosted"]
        ReverseProxy["Reverse Proxy<br/>Enterprise deployment"]
    end
    
    subgraph "Network Configuration"
        ServerName["server_name<br/>Host binding"]
        ServerPort["server_port<br/>Port configuration"]
        AppKwargs["app_kwargs<br/>FastAPI configuration"]
    end
    
    LocalServer --> LocalURL
    HotReload --> LocalServer
    
    ShareToken --> TunnelSetup
    TunnelSetup --> TunnelClass
    TunnelClass --> ShareURL
    
    LocalServer --> HuggingFaceSpaces
    LocalServer --> CustomServers
    CustomServers --> ReverseProxy
    
    ServerName --> LocalServer
    ServerPort --> LocalServer
    AppKwargs --> LocalServer
```

Sources: [gradio/networking.py:22-61](), [gradio/tunneling.py:63-194](), [test/test_networking.py:68-313]()

---

# Page: Blocks System

# Blocks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [gradio/__init__.py](gradio/__init__.py)
- [gradio/blocks.py](gradio/blocks.py)
- [gradio/chat_interface.py](gradio/chat_interface.py)
- [gradio/data_classes.py](gradio/data_classes.py)
- [gradio/events.py](gradio/events.py)
- [gradio/external.py](gradio/external.py)
- [gradio/helpers.py](gradio/helpers.py)
- [gradio/processing_utils.py](gradio/processing_utils.py)
- [gradio/queueing.py](gradio/queueing.py)
- [gradio/route_utils.py](gradio/route_utils.py)
- [gradio/routes.py](gradio/routes.py)
- [gradio/test_data/blocks_configs.py](gradio/test_data/blocks_configs.py)
- [gradio/utils.py](gradio/utils.py)
- [js/spa/test/test_chatinterface_streaming_echo.spec.ts](js/spa/test/test_chatinterface_streaming_echo.spec.ts)
- [test/test_blocks.py](test/test_blocks.py)
- [test/test_chat_interface.py](test/test_chat_interface.py)
- [test/test_components.py](test/test_components.py)
- [test/test_external.py](test/test_external.py)
- [test/test_helpers.py](test/test_helpers.py)
- [test/test_interfaces.py](test/test_interfaces.py)
- [test/test_processing_utils.py](test/test_processing_utils.py)
- [test/test_queueing.py](test/test_queueing.py)
- [test/test_routes.py](test/test_routes.py)
- [test/test_utils.py](test/test_utils.py)

</details>



## Purpose and Scope

The Blocks System is Gradio's low-level API for building custom UI layouts and interactive applications. It provides the foundational infrastructure for component registration, layout management, configuration generation, and event handling. While the Interface system ([2.1](#2.1)) provides a high-level abstraction for simple use cases, Blocks gives developers fine-grained control over UI composition and component interactions.

This document covers the core classes (`Block`, `BlockContext`, `Blocks`, `BlocksConfig`), the context manager system used for component registration, the configuration generation pipeline, and how Blocks integrates with the event system ([2.4](#2.4)) and routing layer ([2.5](#2.5)).

Sources: [gradio/blocks.py:1-100](), [gradio/__init__.py:1-282]()

## Core Classes Overview

```mermaid
classDiagram
    class Block {
        +int _id
        +str elem_id
        +list elem_classes
        +bool visible
        +BlockContext parent
        +Renderable rendered_in
        +bool is_rendered
        +int|str|tuple key
        +render()
        +unrender()
        +get_config() dict
        +get_block_name() str
    }
    
    class BlockContext {
        +list~Block~ children
        +add_child(Block)
        +fill_expected_parents()
        +__enter__()
        +__exit__()
    }
    
    class Blocks {
        +dict~int,Block~ blocks
        +dict~int,BlockFunction~ fns
        +Queue _queue
        +BlocksConfig config
        +bool is_running
        +launch()
        +get_config_file() dict
        +set_event_trigger()
    }
    
    class BlocksConfig {
        +int _id
        +Blocks root_block
        +dict~int,Block~ blocks
        +dict~int,BlockFunction~ fns
        +int fn_id
        +set_event_trigger()
    }
    
    Block <|-- BlockContext
    BlockContext <|-- Blocks
    Blocks --> BlocksConfig
    BlockContext o-- Block : contains
```

**Block Class Hierarchy**

Sources: [gradio/blocks.py:108-437]()

### Block

The `Block` class is the base class for all Gradio components and layout containers. Each block instance receives a unique ID and maintains references to its position in the component tree.

Key attributes:
- `_id`: Unique integer identifier assigned from `Context.id`
- `elem_id`, `elem_classes`: HTML attributes for CSS targeting
- `parent`: Reference to parent `BlockContext`
- `rendered_in`: Reference to the `Renderable` context (used for `gr.render()`)
- `key`: Optional user-provided key for preserving state across re-renders
- `is_rendered`: Boolean tracking whether the block has been added to a Blocks context

Sources: [gradio/blocks.py:108-236]()

### BlockContext

`BlockContext` extends `Block` to provide container functionality. It uses Python's context manager protocol to enable the intuitive nested syntax:

```python
with gr.Blocks() as demo:
    with gr.Row():
        gr.Textbox()
        gr.Button()
```

The context manager system maintains a stack of active contexts through `get_render_context()` and `set_render_context()`, allowing child components to automatically register with their parent container.

Key methods:
- `__enter__()`: Sets this context as the active render context
- `__exit__()`: Restores the previous context and calls `fill_expected_parents()`
- `fill_expected_parents()`: Automatically wraps components in expected parent containers (e.g., wrapping `gr.Button` in `gr.Form` if it should be grouped)

Sources: [gradio/blocks.py:439-546]()

### Blocks

`Blocks` is the main class that represents a complete Gradio application. It extends `BlockContext` and serves as the root container for all components and events.

Key responsibilities:
- Maintaining the global registry of all blocks (`self.blocks`)
- Managing event listeners and dependencies (`self.fns`)
- Generating the configuration file sent to the frontend (`get_config_file()`)
- Launching the FastAPI server and queue system
- Managing the application lifecycle

Sources: [gradio/blocks.py:644-2058]()

### BlocksConfig

`BlocksConfig` is a helper class that stores configuration state during the construction of a Blocks app. It maintains counters for IDs and provides the `set_event_trigger()` method used by event listeners.

Sources: [gradio/blocks.py:611-872]()

## Component Registration Flow

```mermaid
graph TD
    A["User Code:<br/>gr.Textbox()"] --> B["Block.__init__()"]
    B --> C["Assign _id from<br/>Context.id"]
    C --> D["Block.render()"]
    D --> E["get_blocks_context()"]
    E --> F{"root_context<br/>exists?"}
    F -->|Yes| G["get_render_context()"]
    F -->|No| END1["End"]
    G --> H["render_context.add(self)"]
    H --> I["Set self.parent"]
    I --> J["root_context.blocks[_id] = self"]
    J --> K["Mark is_rendered = True"]
    K --> END2["End"]
    
    style C fill:#f9f9f9
    style J fill:#f9f9f9
```

**Component Registration Process**

When a component is instantiated with `render=True` (the default), the following sequence occurs:

1. **ID Assignment** ([gradio/blocks.py:126-127]()): A unique `_id` is assigned from `Context.id`, which is a module-level counter incremented for each new block
2. **Render Context Lookup** ([gradio/blocks.py:194-195]()): `get_blocks_context()` returns the currently active `Blocks` instance (if any)
3. **Parent Registration** ([gradio/blocks.py:205-209]()): The component is added to the current `render_context` (usually a layout container like `Row` or `Column`)
4. **Global Registry** ([gradio/blocks.py:210-211]()): The block is registered in `root_context.blocks[_id]` for global access
5. **Rendered Flag** ([gradio/blocks.py:212]()): `is_rendered` is set to `True`

The `render=False` parameter allows creating components without immediately adding them to the UI tree, which is useful for conditional rendering or programmatic component creation.

Sources: [gradio/blocks.py:190-215](), [gradio/context.py:1-100]()

## Context Manager System

```mermaid
sequenceDiagram
    participant User
    participant BlocksInstance as "Blocks Instance"
    participant ContextStack as "Context Stack"
    participant Row
    participant Textbox

    User->>BlocksInstance: with gr.Blocks():
    BlocksInstance->>ContextStack: set_render_context(self)
    User->>Row: with gr.Row():
    Row->>ContextStack: set_render_context(row)
    User->>Textbox: gr.Textbox()
    Textbox->>ContextStack: get_render_context()
    ContextStack-->>Textbox: returns Row
    Textbox->>Row: row.add(textbox)
    Row->>Row: children.append(textbox)
    User->>Row: exit with block
    Row->>Row: fill_expected_parents()
    Row->>ContextStack: set_render_context(blocks)
    User->>BlocksInstance: exit with block
    BlocksInstance->>ContextStack: set_render_context(None)
```

**Context Manager Nesting for Layout Construction**

The context manager system uses a stack-based approach to track the active rendering context:

- `LocalContext.renderable` stores the current context using `contextvars`
- `set_render_context(context)` pushes a new context onto the stack ([gradio/context.py:70-80]())
- `get_render_context()` returns the top of the stack ([gradio/context.py:60-68]())
- When a component calls `render()`, it uses `get_render_context()` to find its parent

This design enables the intuitive nested syntax while maintaining a clear parent-child relationship in the component tree.

Sources: [gradio/blocks.py:492-540](), [gradio/context.py:1-150]()

## Configuration Generation

The configuration dictionary generated by `Blocks.get_config_file()` is the primary interface between the Python backend and the JavaScript frontend. This JSON structure describes the entire UI layout, component properties, and event dependencies.

```mermaid
graph LR
    A["Blocks.get_config_file()"] --> B["Iterate self.blocks"]
    B --> C["component.get_config()"]
    C --> D["Serialize properties"]
    D --> E["Add to components list"]
    B --> F["Iterate self.fns"]
    F --> G["Serialize dependencies"]
    G --> H["Add to dependencies list"]
    E --> I["Build config dict"]
    H --> I
    I --> J["Return BlocksConfigDict"]
    
    style C fill:#f9f9f9
    style G fill:#f9f9f9
    style J fill:#f9f9f9
```

**Configuration Generation Pipeline**

The configuration generation process ([gradio/blocks.py:1604-1735]()):

1. **Component Iteration**: Loop through `self.blocks` in order of `_id`
2. **Component Serialization**: Call `component.get_config()` for each block ([gradio/blocks.py:273-311]())
3. **Dependency Serialization**: Loop through `self.fns` to serialize event listeners
4. **Layout Tree**: Construct nested layout structure using parent-child relationships
5. **API Info**: Generate OpenAPI-compatible schema for each event handler

The resulting configuration includes:
- `components`: Array of component configurations with IDs and properties
- `dependencies`: Array of event listeners with input/output mappings
- `layout`: Tree structure representing the UI hierarchy
- `mode`: "blocks" (vs. "interface")
- `version`: Gradio version string

Sources: [gradio/blocks.py:1604-1735](), [gradio/data_classes.py:1-300]()

### Component Configuration Example

Each component's `get_config()` method returns a dictionary like:

```python
{
    "id": 123,
    "type": "textbox",
    "props": {
        "label": "Input",
        "placeholder": "Enter text...",
        "lines": 1,
        "max_lines": 20,
        "visible": True,
        "elem_id": "custom-id",
        "elem_classes": ["custom-class"]
    }
}
```

The `props` dictionary contains all constructor parameters, extracted via introspection of the `__init__` signature ([gradio/blocks.py:277-297]()).

Sources: [gradio/blocks.py:273-311]()

## Block Lifecycle and Key System

```mermaid
stateDiagram-v2
    [*] --> Unrendered: __init__(render=False)
    [*] --> Rendered: __init__(render=True)
    Unrendered --> Rendered: .render()
    Rendered --> Unrendered: .unrender()
    Rendered --> Replaced: gr.render() with same key
    Replaced --> Rendered: key preserved
    Rendered --> [*]: demo.close()
```

**Block Lifecycle States**

### Rendering and Unrendering

Blocks can be added to and removed from the component tree dynamically:

- **Rendering** ([gradio/blocks.py:190-215]()): Adds block to `root_context.blocks` and sets `is_rendered=True`
- **Unrendering** ([gradio/blocks.py:217-235]()): Removes from parent's children and deletes from `root_context.blocks`

### Key-Based State Preservation

The `key` parameter enables state preservation across re-renders ([gradio/blocks.py:115-129]()):

- When a block is created with a `key`, it checks `LocalContext.key_to_id_map`
- If the key exists, the block reuses the previous `_id` (sets `is_render_replacement=True`)
- This allows `gr.render()` to update components without losing their internal state

The `preserved_by_key` parameter specifies which properties should be preserved:

```python
gr.Textbox(key="input", preserved_by_key=["value"])
```

When this component is re-rendered with the same key, its `value` will be maintained.

Sources: [gradio/blocks.py:108-165](), [gradio/renderable.py:1-200]()

## Integration with Event System

The Blocks system integrates tightly with Gradio's event handling system ([2.4](#2.4)) through the `set_event_trigger()` method:

```mermaid
graph TD
    A["component.click(fn, inputs, outputs)"] --> B["EventListener.listener(fn, ...)"]
    B --> C["root_context.set_event_trigger()"]
    C --> D["Create BlockFunction"]
    D --> E["Assign fn_index"]
    E --> F["Store in self.fns[fn_index]"]
    F --> G["Return Dependency object"]
    G --> H["Store in component.EVENTS"]
    
    style D fill:#f9f9f9
    style E fill:#f9f9f9
```

**Event Registration Flow**

When an event is attached to a component:

1. **Event Listener Call** ([gradio/events.py:200-400]()): Component method like `.click()` calls the EventListener
2. **set_event_trigger** ([gradio/blocks.py:619-872]()): BlocksConfig.set_event_trigger() creates a BlockFunction
3. **Function Index Assignment** ([gradio/blocks.py:840-845]()): Assigns unique `fn_index` for API routing
4. **Storage** ([gradio/blocks.py:868-870]()): Stores BlockFunction in `self.fns[fn_index]`
5. **Dependency Object** ([gradio/events.py:100-200]()): Returns a Dependency for chaining (`.then()`, `.success()`, etc.)

The `fn_index` is used by the routing system ([2.5](#2.5)) to map API requests to the correct event handler: `/gradio_api/api/predict/{fn_index}`.

Sources: [gradio/blocks.py:619-872](), [gradio/events.py:1-500](), [gradio/block_function.py:1-200]()

## Launch Process and Server Integration

```mermaid
sequenceDiagram
    participant User
    participant Blocks
    participant App as "FastAPI App"
    participant Queue
    participant Routes
    participant Node as "Node Server"

    User->>Blocks: demo.launch()
    Blocks->>Blocks: get_config_file()
    Blocks->>App: App.create_app(self)
    App->>App: configure_app(blocks)
    App->>Routes: Mount API routes
    App->>Queue: Setup queue system
    alt ssr_mode=True
        App->>Node: start_node_server()
        Node-->>App: node_port
    end
    App->>App: Start uvicorn
    App-->>Blocks: server, url, share_url
    Blocks->>User: Return launch result
```

**Blocks Launch Sequence**

The `Blocks.launch()` method orchestrates the startup process ([gradio/blocks.py:1806-2058]()):

1. **Configuration Generation**: Call `get_config_file()` to serialize the UI
2. **App Creation**: Call `App.create_app()` to build the FastAPI application ([gradio/routes.py:427-495]())
3. **Queue Setup**: If `queue()` was called, configure the queueing system ([2.6](#2.6))
4. **Route Mounting**: Mount API routes under `/gradio_api/` prefix
5. **SSR Mode**: Optionally start Node.js server for server-side rendering
6. **Server Start**: Launch uvicorn with the FastAPI app
7. **Tunnel Creation**: If `share=True`, create a public tunnel via frpc ([2.7](#2.7))

After launch, the Blocks instance maintains references to the running server and can be closed with `demo.close()`.

Sources: [gradio/blocks.py:1806-2058](), [gradio/routes.py:427-495]()

## Block-to-Component Registry

```mermaid
graph TD
    subgraph "Python: gradio/blocks.py"
        A["Blocks.blocks<br/>dict[int, Block]"]
        B["Block._id: int"]
        C["Component instances"]
    end
    
    subgraph "JavaScript: frontend/app"
        D["config.components[]"]
        E["Component map by ID"]
        F["Svelte components"]
    end
    
    subgraph "API Routes"
        G["/gradio_api/config"]
        H["/gradio_api/api/predict/{fn_index}"]
    end
    
    C --> B
    B --> A
    A --> G
    G --> D
    D --> E
    E --> F
    H --> A
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
```

**Block Registry and ID Mapping**

The `Blocks.blocks` dictionary ([gradio/blocks.py:821-825]()) serves as the central registry mapping block IDs to instances:

- **Key**: Integer `_id` assigned during `Block.__init__()`
- **Value**: The Block or Component instance
- **Usage**: API routes use this registry to look up components by ID when processing requests

The ID system enables:
- **Configuration serialization**: IDs reference components in the JSON config
- **Event routing**: Dependencies specify component IDs for inputs/outputs
- **State management**: Session state keys use component IDs
- **File serving**: Component files are served at `/gradio_api/file={component.value}`

Sources: [gradio/blocks.py:821-825](), [gradio/routes.py:700-900]()

## Loading Blocks from Configuration

Gradio supports reconstructing a Blocks instance from a configuration dictionary using `Blocks.from_config()`:

```python
config = demo.get_config_file()
reconstructed = gr.Blocks.from_config(config, [function1, function2], "https://example.com")
```

This is used by `gr.load("spaces/...")` ([5.1](#5.1)) to create local interfaces for remote Gradio applications. The reconstruction process:

1. **Parse Components** ([gradio/blocks.py:2060-2200]()): Create component instances from `config["components"]`
2. **Rebuild Layout** ([gradio/blocks.py:2201-2300]()): Reconstruct the parent-child tree using `config["layout"]`
3. **Restore Dependencies** ([gradio/blocks.py:2301-2400]()): Reattach event listeners from `config["dependencies"]`
4. **Function Mapping**: Map function indices to the provided function list

The `proxy_url` parameter is set on all components to redirect file requests to the remote server.

Sources: [gradio/blocks.py:2060-2400](), [gradio/external.py:169-192]()

## Special Block Types

### FormComponent Grouping

Components that return `True` from `get_expected_parent()` are automatically wrapped in a `Form` container by `fill_expected_parents()` ([gradio/blocks.py:502-540]()). This groups related input components for better UX.

### Stateful Components

The `State` component ([gradio/components/state.py:1-100]()) is a special block type with `stateful=True`. It stores per-session data that persists across multiple API calls within the same session.

Sources: [gradio/blocks.py:502-540](), [gradio/components/state.py:1-100]()

## Configuration File Structure

The complete configuration dictionary structure returned by `get_config_file()`:

| Field | Type | Description |
|-------|------|-------------|
| `version` | string | Gradio version number |
| `mode` | string | "blocks" or "interface" |
| `dev_mode` | boolean | Development mode flag |
| `components` | array | List of component configurations |
| `dependencies` | array | List of event handlers |
| `layout` | object | Tree structure of UI layout |
| `css` | string | Custom CSS styles |
| `title` | string | Application title |
| `theme` | string | Theme name or configuration |
| `enable_queue` | boolean | Whether queue is enabled |

Each component in the `components` array includes:

| Field | Type | Description |
|-------|------|-------------|
| `id` | integer | Unique component identifier |
| `type` | string | Component type (e.g., "textbox") |
| `props` | object | Component properties |
| `skip_api` | boolean | Whether to skip in API |
| `api_info` | object | OpenAPI schema information |

Sources: [gradio/blocks.py:1604-1735](), [gradio/data_classes.py:50-150]()

---

# Page: Component System

# Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [gradio/__init__.py](gradio/__init__.py)
- [gradio/blocks.py](gradio/blocks.py)
- [gradio/chat_interface.py](gradio/chat_interface.py)
- [gradio/data_classes.py](gradio/data_classes.py)
- [gradio/events.py](gradio/events.py)
- [gradio/external.py](gradio/external.py)
- [gradio/helpers.py](gradio/helpers.py)
- [gradio/processing_utils.py](gradio/processing_utils.py)
- [gradio/queueing.py](gradio/queueing.py)
- [gradio/route_utils.py](gradio/route_utils.py)
- [gradio/routes.py](gradio/routes.py)
- [gradio/test_data/blocks_configs.py](gradio/test_data/blocks_configs.py)
- [gradio/utils.py](gradio/utils.py)
- [js/spa/test/test_chatinterface_streaming_echo.spec.ts](js/spa/test/test_chatinterface_streaming_echo.spec.ts)
- [test/test_blocks.py](test/test_blocks.py)
- [test/test_chat_interface.py](test/test_chat_interface.py)
- [test/test_components.py](test/test_components.py)
- [test/test_external.py](test/test_external.py)
- [test/test_helpers.py](test/test_helpers.py)
- [test/test_interfaces.py](test/test_interfaces.py)
- [test/test_processing_utils.py](test/test_processing_utils.py)
- [test/test_queueing.py](test/test_queueing.py)
- [test/test_routes.py](test/test_routes.py)
- [test/test_utils.py](test/test_utils.py)

</details>



## Overview

The Component System defines the base classes and lifecycle methods for all Gradio UI elements. At its core are three classes:

- **`Block`** - Base class for all renderable elements (components and layouts)
- **`BlockContext`** - Container class for hierarchical layouts (Row, Column, Tab, etc.)
- **`Component`** - Base class for input/output components with data transformation methods

This page focuses on the `Component` base class, the component lifecycle (preprocessing/postprocessing), and how components integrate with the `Blocks` system.

For how components are used in high-level APIs, see [Interface System](#2.1) and [Blocks System](#2.2). For event handling, see [Events and Dependencies](#2.4).

---

## Component Class Hierarchy

**Component Type Hierarchy:**

```mermaid
graph TB
    Block["Block<br/>(gradio/blocks.py:108-236)"]
    BlockContext["BlockContext<br/>(gradio/blocks.py:439-546)"]
    Component["Component<br/>(gradio.components.base)"]
    
    Block --> BlockContext
    Block --> Component
    
    Component --> Textbox["gr.Textbox<br/>(components.textbox)"]
    Component --> Image["gr.Image<br/>(components.image)"]
    Component --> Audio["gr.Audio<br/>(components.audio)"]
    Component --> Video["gr.Video<br/>(components.video)"]
    Component --> Dataframe["gr.Dataframe<br/>(components.dataframe)"]
    Component --> Chatbot["gr.Chatbot<br/>(components.chatbot)"]
    Component --> Button["gr.Button<br/>(components.button)"]
    Component --> More["...30+ components<br/>(gradio/components/)"]
    
    BlockContext --> Row["gr.Row"]
    BlockContext --> Column["gr.Column"]
    BlockContext --> Tab["gr.Tab"]
    BlockContext --> Group["gr.Group"]
```

All components inherit from `Block` [gradio/blocks.py:108-236](), which provides:
- Rendering into the Blocks context tree
- Configuration serialization via `get_config()`
- File caching and resource management
- Unique ID assignment via `Context.id`

`Component` extends `Block` to add data transformation methods (`preprocess()`, `postprocess()`) and API metadata.

**Sources:** [gradio/blocks.py:108-546](), [gradio/__init__.py:11-70](), [test/test_components.py:19-48]()

---

## Block Base Class

The `Block` class is the abstract base for all Gradio components. It handles core functionality including rendering, identification, configuration, and file management.

### Core Properties

| Property | Type | Purpose |
|----------|------|---------|
| `_id` | `int` | Unique identifier assigned by Context |
| `elem_id` | `str \| None` | Optional HTML DOM id for CSS targeting |
| `elem_classes` | `list[str] \| None` | CSS classes for styling |
| `visible` | `bool \| Literal["hidden"]` | Visibility state (True/False/"hidden") |
| `key` | `int \| str \| tuple` | Key for state preservation across re-renders |
| `parent` | `BlockContext \| None` | Parent container in component tree |
| `is_rendered` | `bool` | Whether component is in current render tree |

**Sources:** [gradio/blocks.py:108-160]()

### Rendering System

Components use a context-based rendering system that automatically adds them to the active `BlockContext`:

```mermaid
graph LR
    Create["Component Created<br/>Block.__init__()"]
    Render["render() called"]
    GetContext["Get active BlockContext"]
    AddToBlocks["Add to blocks dict"]
    AddToParent["Add to parent.children"]
    SetRendered["is_rendered = True"]
    
    Create --> Render
    Render --> GetContext
    GetContext --> AddToBlocks
    AddToBlocks --> AddToParent
    AddToParent --> SetRendered
```

The `render()` method (lines 190-215) adds the component to the current Blocks context:
- Retrieves active context via `get_blocks_context()`
- Checks for duplicate IDs and raises `DuplicateBlockError` if found
- Adds component to `root_context.blocks` dictionary
- Sets `self.parent` to current render context
- Marks component as rendered

The `unrender()` method (lines 217-235) removes a component from the layout without deleting event triggers.

**Sources:** [gradio/blocks.py:190-235](), [gradio/context.py]()

### Component Identification

Components use multiple identification schemes:

1. **Instance ID** (`_id`): Unique integer assigned during creation [gradio/blocks.py:120-129]()
2. **Block Name** (`get_block_name()`): Lowercase class name for Svelte file lookup [gradio/blocks.py:237-247]()
3. **Block Class** (`get_block_class()`): Class name for reconstruction (e.g., via `gr.load()`) [gradio/blocks.py:249-260]()
4. **Component Class ID**: Hash-based identifier for component type [test/test_components.py:75-92]()

Template components (those with `is_template=True`) return their parent class name to reuse the parent's frontend implementation.

**Sources:** [gradio/blocks.py:237-260](), [test/test_components.py:75-92]()

### File and Resource Management

Components provide methods for handling files and URLs:

**`move_resource_to_block_cache(url_or_file_path)`** [gradio/blocks.py:350-388]():
- Downloads URLs or copies local files to component's cache directory
- Returns path to cached file
- Adds file to `self.temp_files` for cleanup tracking
- Has both sync and async versions

**`serve_static_file(url_or_file_path)`** [gradio/blocks.py:390-418]():
- Wraps `move_resource_to_block_cache()` and returns `FileData` dict
- Returns format: `{"path": "...", "url": "/file=..."}`
- Handles both URLs and local paths
- Used by components to prepare files for frontend

**Sources:** [gradio/blocks.py:310-418](), [gradio/processing_utils.py:381-388]()

---

## BlockContext Class

`BlockContext` extends `Block` to serve as a container for child components. It implements Python's context manager protocol to create hierarchical layouts.

### Context Manager Pattern

```mermaid
graph TB
    Enter["__enter__()<br/>Set as render context"]
    AddChildren["Components created<br/>in with block"]
    Exit["__exit__()<br/>Restore parent context"]
    FillParents["fill_expected_parents()<br/>Auto-group FormComponents"]
    
    Enter --> AddChildren
    AddChildren --> Exit
    Exit --> FillParents
```

**Usage Pattern:**
```python
with gr.Column():  # __enter__ called
    gr.Textbox()   # Added as child
    gr.Button()    # Added as child
# __exit__ called, FormComponent grouping applied
```

### Expected Parent Grouping

The `fill_expected_parents()` method [gradio/blocks.py:482-512]() automatically wraps components that expect specific parent types:

- If a component's `get_expected_parent()` returns a type not matching current context
- Creates intermediate parent containers automatically
- Example: `FormComponent` instances get wrapped in `Form` containers

**Sources:** [gradio/blocks.py:421-526]()

---

## Component Configuration and Serialization

Components serialize their state to JSON for the frontend via the `get_config()` method.

### Configuration Generation

**get_config() Method Flow:**

```mermaid
graph LR
    InspectSig["inspect.signature()<br/>Get __init__ params"]
    GetAttrs["getattr(self, param)<br/>Extract values"]
    SerializeBlocks["Serialize nested Blocks<br/>to {config, id}"]
    AddEvents["Add event configs<br/>from self.events"]
    AddMeta["Add metadata:<br/>proxy_url, name"]
    
    InspectSig --> GetAttrs
    GetAttrs --> SerializeBlocks
    SerializeBlocks --> AddEvents
    AddEvents --> AddMeta
```

The `get_config()` method [gradio/blocks.py:273-312]() serializes component state:

1. **Inspect signature:** `inspect.signature(cls.__init__)` to get parameter names
2. **Extract attributes:** `getattr(self, parameter.name)` for each parameter
3. **Handle nested components:** Recursively call `get_config()` on Block instances
4. **Add event configs:** Merge `event.config_data()` from `self.events`
5. **Add metadata:** Include `proxy_url`, `name` (from `get_block_class()`), event flags

**Example Config Output:**
```python
{
    # Constructor parameters
    "label": "Input Text",
    "placeholder": "Type here...",
    "value": "default value",
    "lines": 1,
    
    # Metadata
    "proxy_url": None,
    "name": "textbox",
    
    # Event support flags (if applicable)
    "_selectable": False,
    "_undoable": False
}
```

**Config Delivery:** The `/config/` route [gradio/routes.py] serves configs for all components in the app via `Blocks.get_config_file()`.

**Sources:** [gradio/blocks.py:273-312](), [gradio/test_data/blocks_configs.py:1-1100](), [gradio/routes.py]()

### Constructor Args Recovery

The `recover_kwargs()` class method [gradio/blocks.py:314-327]() reverses config serialization:
- **Input:** Props dict from config (e.g., loaded from API or file)
- **Process:** Matches dict keys to `__init__` signature via `inspect.signature()`
- **Output:** Kwargs dict suitable for `Component(**kwargs)`

**Usage in Blocks Reconstruction:**

```mermaid
graph LR
    SavedConfig["Saved Config<br/>(JSON file)"]
    RecoverKwargs["Component.recover_kwargs()<br/>(gradio/blocks.py:314-327)"]
    Reconstruct["Component(**kwargs)<br/>Recreate instance"]
    
    SavedConfig -->|"props dict"| RecoverKwargs
    RecoverKwargs -->|"kwargs"| Reconstruct
```

This enables `Blocks.from_config()` [gradio/blocks.py:1934-2087]() to rebuild entire apps from serialized configs, used by:
- `gr.load()` to recreate Spaces [gradio/external.py]()
- State restoration across reloads
- Example caching

**Sources:** [gradio/blocks.py:314-327](), [gradio/blocks.py:1934-2087](), [test/test_blocks.py:76-110]()

---

## Component Lifecycle

```mermaid
graph TB
    Init["Component.__init__()<br/>Set properties"]
    Render["render()<br/>Add to context"]
    Frontend["Sent to Frontend<br/>via /config route"]
    UserInput["User Interaction"]
    Preprocess["preprocess()<br/>Frontend → Python"]
    Function["User Function<br/>Execution"]
    Postprocess["postprocess()<br/>Python → Frontend"]
    Update["Frontend Update"]
    
    Init --> Render
    Render --> Frontend
    Frontend --> UserInput
    UserInput --> Preprocess
    Preprocess --> Function
    Function --> Postprocess
    Postprocess --> Update
```

### Preprocessing: Frontend → Python

**Purpose:** Transform frontend data into Python objects for user functions.

Each component implements `preprocess(payload)`:
- **Input:** Raw payload from frontend (typically matches component's `data_model`)
- **Output:** Python-native object (str, PIL.Image, np.ndarray, pd.DataFrame, etc.)
- **Called by:** `BlockFunction` before invoking user function [gradio/block_function.py]()

**Preprocessing Flow:**

```mermaid
graph LR
    Frontend["Frontend<br/>Svelte Component"]
    API["API Request<br/>/api/predict"]
    Preprocess["component.preprocess()<br/>(e.g., gr.Image)"]
    UserFn["User Function<br/>fn(img: PIL.Image)"]
    
    Frontend -->|"FileData dict"| API
    API -->|"payload"| Preprocess
    Preprocess -->|"PIL.Image"| UserFn
```

**Example - Image Component:**
- Frontend sends: `{"path": "/tmp/abc.jpg", "url": "/file=...", "meta": {...}}`
- `gr.Image.preprocess()` converts to: PIL.Image or np.ndarray
- User function receives: Python image object

Testing: All components must successfully preprocess their `example_payload()` [test/test_components.py:134-157]()

**Sources:** [test/test_components.py:134-157](), [gradio/processing_utils.py](), [gradio/block_function.py]()

### Postprocessing: Python → Frontend

**Purpose:** Transform user function output into frontend-compatible format.

Each component implements `postprocess(value)`:
- **Input:** Python object from user function return value
- **Output:** Serializable dict/primitive for frontend (often matches `data_model`)
- **Called by:** `BlockFunction` after user function returns [gradio/block_function.py]()

**Postprocessing Flow:**

```mermaid
graph LR
    UserFn["User Function<br/>returns PIL.Image"]
    Postprocess["component.postprocess()<br/>(e.g., gr.Image)"]
    API["API Response<br/>/api/predict"]
    Frontend["Frontend Update<br/>Svelte Component"]
    
    UserFn -->|"PIL.Image"| Postprocess
    Postprocess -->|"FileData dict"| API
    API -->|"JSON response"| Frontend
```

**Example - Image Component:**
- User function returns: PIL.Image or np.ndarray
- `gr.Image.postprocess()` converts to: `{"path": "/cache/xyz.jpg", "url": "/file=...", "meta": {...}}`
- Frontend receives: FileData dict for display

**Update Dictionaries:**

The `postprocess_update_dict()` function [gradio/blocks.py:548-582]() handles special update syntax:
```python
return gr.update(value="new", visible=True, label="Updated")
# Becomes: {"__type__": "update", "value": "new", "visible": True, "label": "Updated"}
```

This allows modifying component properties without full re-render.

Testing: All components must successfully postprocess their `example_value()` [test/test_components.py:123-132]()

**Sources:** [gradio/blocks.py:548-582](), [test/test_components.py:123-132](), [gradio/block_function.py]()

### Example Values and Payloads

Components provide standardized examples for testing and documentation:

- **`example_value()`**: Returns a sample value in the format user functions expect
- **`example_payload()`**: Returns a sample payload in the format the frontend sends

All components must support these methods [test/test_components.py:117-150]().

**Sources:** [test/test_components.py:117-150]()

---

## Built-in Components

Gradio provides 30+ built-in components organized by category. All are exported from `gradio/__init__.py`.

### Input/Output Components

Core components for data input and output:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `Textbox` | Single/multi-line text | Max lines, placeholder, type |
| `Number` | Numeric input | Min, max, step, precision |
| `Slider` | Range selection | Min, max, step, continuous |
| `Checkbox` | Boolean toggle | Label, info text |
| `CheckboxGroup` | Multiple selection | Choices, select all option |
| `Radio` | Single selection | Choices, interactive |
| `Dropdown` | Dropdown menu | Choices, multiselect, search |
| `Image` | Image I/O | Sources (upload/webcam/canvas), tools |
| `Audio` | Audio I/O | Sources, waveform options |
| `Video` | Video I/O | Sources, format, subtitles |
| `File` | File upload/download | File types, count limits |
| `Dataframe` | Tabular data | Editable, sortable, filterable |
| `Chatbot` | Chat interface | Message types, reasoning tags |
| `JSON` | JSON viewer | Pretty print, collapsible |
| `HTML` | HTML content | Autoscroll, sanitization |
| `Markdown` | Markdown renderer | Code highlighting, LaTeX |

**Sources:** [gradio/__init__.py:11-70](), [test/test_components.py]()

### Specialized Components

| Component | Purpose |
|-----------|---------|
| `ImageEditor` | Image editing with layers, brushes |
| `ImageSlider` | Before/after image comparison |
| `MultimodalTextbox` | Text + file uploads |
| `AnnotatedImage` | Images with annotations |
| `HighlightedText` | Text with entity highlights |
| `Gallery` | Grid of images/videos |
| `Model3D` | 3D model viewer |
| `Plot` | Matplotlib/Plotly plots |
| `BarPlot`, `LinePlot`, `ScatterPlot` | Native plotting |
| `Code` | Code editor with syntax highlighting |
| `ColorPicker` | Color selection |
| `DateTime` | Date/time picker |
| `FileExplorer` | Directory browser |

**Sources:** [gradio/__init__.py:11-70]()

### UI Components

| Component | Purpose |
|-----------|---------|
| `Button` | Action trigger |
| `UploadButton` | File upload trigger |
| `ClearButton` | Clear component values |
| `DuplicateButton` | Duplicate Space |
| `DownloadButton` | Download files |
| `DeepLinkButton` | Create shareable URLs |
| `LoginButton` | OAuth login |
| `Label` | Classification output |
| `Timer` | Interval-based events |

**Sources:** [gradio/__init__.py:11-70]()

### State Management

| Component | Purpose |
|-----------|---------|
| `State` | Per-session state storage |
| `BrowserState` | Browser-side state |

Components marked as `stateful` [gradio/blocks.py:166-168]() persist across function calls within a session.

**Sources:** [gradio/blocks.py:166-168]()

### Layout Components

Layout components extend `BlockContext` to organize other components:

| Component | Purpose |
|-----------|---------|
| `Row` | Horizontal layout |
| `Column` | Vertical layout |
| `Tab`/`TabItem` | Tabbed interface |
| `Accordion` | Collapsible section |
| `Group` | Logical grouping (for forms) |
| `Sidebar` | Side panel |
| `Navbar` | Navigation bar |
| `Walkthrough`/`Step` | Multi-step workflows |

**Sources:** [gradio/__init__.py:106-118]()

---

## Component Properties

### Common Properties

All components inherit these properties from `Block`:

| Property | Type | Default | Purpose |
|----------|------|---------|---------|
| `elem_id` | `str \| None` | `None` | HTML id attribute |
| `elem_classes` | `list[str] \| str \| None` | `None` | CSS classes |
| `visible` | `bool \| "hidden"` | `True` | Visibility state |
| `render` | `bool` | `True` | Whether to auto-render |
| `key` | `int \| str \| tuple \| None` | `None` | State preservation key |

**Sources:** [gradio/blocks.py:108-160]()

### Interactive vs Static

Many I/O components support:
- **`interactive`**: Whether user can edit (for inputs) or actions trigger events
- **`show_label`**: Display component label
- **`container`**: Wrap in styled container
- **`scale`**: Relative width in layouts
- **`min_width`**: Minimum width in pixels

### Event Attributes

Components may have special event-related flags visible in config:
- **`_selectable`**: Supports `.select()` event (e.g., Gallery)
- **`_undoable`**: Supports undo/redo (e.g., ImageEditor)
- **`_retryable`**: Supports retry action (e.g., Chatbot)
- **`likeable`**: Supports like/dislike (e.g., Chatbot)

These are set on the component and included in config via `get_config()` [gradio/blocks.py:290-292]().

**Sources:** [gradio/blocks.py:290-292]()

---

## Frontend Integration

Each Python component has a corresponding Svelte implementation in the `@gradio/*` monorepo packages.

```mermaid
graph LR
    subgraph "Python Backend"
        PyComponent["gr.Textbox<br/>(Python Class)"]
        Config["get_config()<br/>→ JSON"]
    end
    
    subgraph "Communication"
        ConfigEndpoint["/config endpoint<br/>Components list"]
    end
    
    subgraph "Frontend"
        SvelteComponent["@gradio/textbox<br/>(Svelte Component)"]
        Render["Render in UI"]
    end
    
    PyComponent --> Config
    Config --> ConfigEndpoint
    ConfigEndpoint --> SvelteComponent
    SvelteComponent --> Render
```

### Component Name Mapping

The frontend identifies which Svelte component to use via the `name` field in config:
- Python: `get_block_name()` returns lowercase class name (e.g., "textbox")
- Frontend: Looks up `@gradio/textbox` package
- Template components use parent class name for component reuse

**Sources:** [gradio/blocks.py:237-247]()

### Configuration Delivery

The `/config` route [gradio/routes.py] serves the complete app configuration including:
```python
{
    "components": [
        {
            "id": 1,
            "type": "textbox",  # from get_block_name()
            "props": {          # from get_config()
                "label": "Input",
                "placeholder": "Type here...",
                # ... all component properties
            }
        },
        # ... more components
    ],
    "dependencies": [...],  # Event listeners
    # ... other app config
}
```

**Sources:** [gradio/routes.py](), [gradio/test_data/blocks_configs.py:1-1100]()

### Data Models and Validation

Components can define a `data_model` attribute for type-safe data handling:

**Data Model Types:**

| Type | Purpose | Example Usage |
|------|---------|---------------|
| `GradioModel` | Pydantic BaseModel with named fields | `FileData(path="...", url="...")` |
| `GradioRootModel` | Pydantic RootModel (single root value) | `RootModel[list[str]]` |

**Example - FileData Model:**

```python
# gradio/data_classes.py
class FileData(GradioModel):
    path: str
    url: Optional[str] = None
    size: Optional[int] = None
    orig_name: Optional[str] = None
    mime_type: Optional[str] = None
    # ... other fields
```

**Usage in Component Pipeline:**

```mermaid
graph LR
    Frontend["Frontend Payload<br/>(raw dict)"]
    Validate["Pydantic Validation<br/>data_model(**payload)"]
    Preprocess["component.preprocess()<br/>(validated data)"]
    UserFn["User Function"]
    
    Frontend --> Validate
    Validate --> Preprocess
    Preprocess --> UserFn
```

**Test Coverage:** All components with `data_model` must handle validation in `preprocess()` [test/test_components.py:151-157]():
```python
if issubclass(c.data_model, GradioModel):
    data = c.data_model(**data)
elif issubclass(c.data_model, GradioRootModel):
    data = c.data_model(root=data)
c.preprocess(data)  # Must not raise
```

Common data models: `FileData`, `JsonData`, `MediaStreamChunk` [gradio/data_classes.py]()

**Sources:** [gradio/data_classes.py](), [test/test_components.py:134-157]()

---

## Template Components

Template components are pre-configured versions of base components. They inherit from a base component but provide different defaults.

Example template components from [gradio/templates.py]:
- `Mic`/`Microphone`: `Audio` with `sources=["microphone"]`
- `Paint`: `ImageEditor` with `sources=["canvas"]`
- `Sketchpad`: `ImageEditor` optimized for drawing
- `Files`: `File` with `file_count="multiple"`
- `TextArea`: `Textbox` with `lines=7`

Template components:
- Set `is_template = True` attribute
- Use `get_block_name()` to return parent's name for Svelte reuse
- Provide simplified initialization with opinionated defaults

Testing confirms template components include parent config keys [test/test_components.py:103-114]().

**Sources:** [test/test_components.py:103-114](), [gradio/blocks.py:237-247]()

---

## Component Registration and Discovery

### Component Function

The `component()` function [gradio/components/__init__.py] creates components from string names:
```python
gr.components.component("textarea")  # Returns TextArea instance
```

### get_component_instance()

The `get_component_instance()` helper [gradio/components/__init__.py] handles flexible component creation:
- Accepts component instance, class, or string name
- Handles `render` and `unrender` parameters
- Used internally by Interface/ChatInterface to process component arguments

**Sources:** [test/test_components.py:20-40]()

---

## File Caching and Cleanup

### Cache Directory Structure

Components store files in a structured cache based on content hashing:
```
{GRADIO_CACHE}/
  ├── {hash_of_file_content}/
  │   └── filename.ext
  ├── {hash_of_url}/
  │   └── downloaded_file.ext
  └── ...
```

### Hashing Functions

Multiple hashing functions ensure files are deduplicated [gradio/processing_utils.py:126-156]():
- `hash_file()`: Hash file contents
- `hash_url()`: Hash URL string
- `hash_bytes()`: Hash byte data
- `hash_base64()`: Hash base64 string

All use SHA-256 with a consistent seed from `get_hash_seed()`.

### Temp Files Tracking

Each component maintains `self.temp_files: set[str]` [gradio/blocks.py:143]() containing paths to cached files. This enables:
- Cleanup when components are destroyed
- Identification of files to preserve (via `keep_in_cache`)
- Tracking of files added during component lifetime

**Sources:** [gradio/blocks.py:143-156](), [gradio/processing_utils.py:126-156]()

---

## Integration with Blocks System

Components integrate with `Blocks` through several mechanisms:

### Automatic Registration

**Registration Flow:**

```mermaid
graph TB
    Init["component = gr.Textbox()"]
    Render["render() called<br/>(gradio/blocks.py:190-215)"]
    GetContext["get_blocks_context()<br/>Find active Blocks"]
    AddToDict["blocks[component._id] = component"]
    SetParent["component.parent = current_context"]
    
    Init --> Render
    Render --> GetContext
    GetContext --> AddToDict
    AddToDict --> SetParent
```

When a component is created inside a `with gr.Blocks():` context:
1. Component's `__init__` calls `render()` if `render=True` [gradio/blocks.py:158-159]()
2. `render()` retrieves active context via `get_blocks_context()` [gradio/context.py]()
3. Component is added to `root_context.blocks` dict with `_id` as key
4. Component's `parent` is set to current `BlockContext`
5. `is_rendered` flag set to `True`

**Sources:** [gradio/blocks.py:190-215](), [gradio/context.py]()

### Event Dependencies

Components participate in event handling through the `set_event_trigger()` method:

```python
# User code
textbox.change(fn=process, inputs=textbox, outputs=label)

# Internal: Creates dependency linking textbox → fn → label
```

The `BlocksConfig.set_event_trigger()` method [gradio/blocks.py:619-891]() creates `BlockFunction` objects that:
- Store input component IDs
- Store output component IDs  
- Manage preprocessing/postprocessing
- Handle queueing and concurrency

See [Events and Dependencies](#2.4) for details.

**Sources:** [gradio/blocks.py:619-891](), [gradio/events.py]()

### Component Discovery

`Blocks` provides methods to traverse the component tree:

| Method | Purpose |
|--------|---------|
| `blocks[component_id]` | Direct lookup by `_id` |
| `get_component(elem_id)` | Find by `elem_id` string |
| `Blocks.blocks.values()` | Iterate all components |

**Sources:** [gradio/blocks.py]()

---

## Component Testing Requirements

All Gradio components must pass standardized tests to ensure correct lifecycle behavior:

### Required Test Coverage

| Test | Method | Purpose | Reference |
|------|--------|---------|-----------|
| **Config preservation** | `get_config()` | Config serialization matches constructor | [test/test_components.py:103-121]() |
| **Example value** | `example_value()` | Returns valid value for function input | [test/test_components.py:123-132]() |
| **Example payload** | `example_payload()` | Returns valid frontend payload | [test/test_components.py:134-157]() |
| **Preprocessing** | `preprocess()` | Handles example payload correctly | [test/test_components.py:145-157]() |
| **Postprocessing** | `postprocess()` | Handles example value correctly | [test/test_components.py:123-132]() |
| **Pickling** | `pickle.dumps()` | Component survives pickle/unpickle | [test/test_components.py:159-174]() |

### Example Test Pattern

```python
# From test/test_components.py:134-157
for component in io_components:
    c = component()  # or component(x="x", y="y") for plots
    
    # Get example payload
    data = c.example_payload()
    
    # Move files to cache (simulating frontend upload)
    data = processing_utils.async_move_files_to_cache(data, c)
    
    # Validate via data_model if defined
    if c.data_model:
        data = c.data_model(**data)
    
    # Preprocess must not raise
    c.preprocess(data)
```

**Sources:** [test/test_components.py:19-174]()

## Serialization and Pickling

All Gradio components must be pickleable to support:
- **Multiprocessing:** Queue workers in separate processes
- **Example caching:** Storing component state with examples
- **State persistence:** Session state across requests

**Pickle Test:**
```python
# test/test_components.py:159-174
pickled = pickle.dumps(component)
unpickled = pickle.loads(pickled)
assert component.get_config() == unpickled.get_config()
```

Components with unpickleable attributes (e.g., locks, file handles) must implement custom `__getstate__()` and `__setstate__()` methods.

**Sources:** [test/test_components.py:159-174]()

---

## Component API Information

Components expose API metadata for documentation and client generation:

### api_info Property

Each component can define `api_info` containing:
- JSON schema for input/output types
- Serialization format information
- Example payloads

This is used by:
- `/info` endpoint for API documentation
- Python and JS clients for type checking
- OpenAPI spec generation

**Sources:** [gradio/test_data/blocks_configs.py]()

### Skip API Flag

The `skip_api` property [gradio/blocks.py:170-172]() marks components that shouldn't appear in API:
- Layout components (Row, Column, etc.) return `True`
- I/O components return `False`
- Used to filter components from API endpoints

**Sources:** [gradio/blocks.py:170-172]()

---

# Page: Events and Dependencies

# Events and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [gradio/__init__.py](gradio/__init__.py)
- [gradio/blocks.py](gradio/blocks.py)
- [gradio/chat_interface.py](gradio/chat_interface.py)
- [gradio/data_classes.py](gradio/data_classes.py)
- [gradio/events.py](gradio/events.py)
- [gradio/external.py](gradio/external.py)
- [gradio/helpers.py](gradio/helpers.py)
- [gradio/processing_utils.py](gradio/processing_utils.py)
- [gradio/queueing.py](gradio/queueing.py)
- [gradio/route_utils.py](gradio/route_utils.py)
- [gradio/routes.py](gradio/routes.py)
- [gradio/test_data/blocks_configs.py](gradio/test_data/blocks_configs.py)
- [gradio/utils.py](gradio/utils.py)
- [js/spa/test/test_chatinterface_streaming_echo.spec.ts](js/spa/test/test_chatinterface_streaming_echo.spec.ts)
- [test/test_blocks.py](test/test_blocks.py)
- [test/test_chat_interface.py](test/test_chat_interface.py)
- [test/test_components.py](test/test_components.py)
- [test/test_external.py](test/test_external.py)
- [test/test_helpers.py](test/test_helpers.py)
- [test/test_interfaces.py](test/test_interfaces.py)
- [test/test_processing_utils.py](test/test_processing_utils.py)
- [test/test_queueing.py](test/test_queueing.py)
- [test/test_routes.py](test/test_routes.py)
- [test/test_utils.py](test/test_utils.py)

</details>



## Purpose and Scope

This document explains Gradio's event system and dependency management, which connects user interactions in the frontend to Python function execution in the backend. It covers the `EventListener` class, `Dependency` objects, event triggers, and the `set_event_trigger()` mechanism that wires components to functions.

For information about the Component system that generates events, see [Component System](#2.3). For information about how events are processed through the queue and executed, see [Queue and Concurrency](#2.6). For the HTTP routes that handle event requests, see [Routes and Server](#2.5).

## Core Architecture

```mermaid
graph TB
    subgraph "Component Layer"
        Component["Component<br/>(e.g., Button, Textbox)"]
        EventListener["EventListener<br/>(e.g., .click(), .change())"]
    end
    
    subgraph "Blocks Layer"
        BlocksConfig["BlocksConfig"]
        set_event_trigger["set_event_trigger()"]
        Dependency["Dependency Object"]
        BlockFunction["BlockFunction"]
    end
    
    subgraph "Runtime Layer"
        Routes["FastAPI Routes<br/>(/api/predict)"]
        Queue["Queue System"]
        Execute["Function Execution"]
    end
    
    Component -->|"has"| EventListener
    EventListener -->|"calls"| set_event_trigger
    set_event_trigger -->|"creates"| Dependency
    set_event_trigger -->|"creates"| BlockFunction
    BlocksConfig -->|"stores"| Dependency
    BlocksConfig -->|"stores (fns dict)"| BlockFunction
    Dependency -->|"references (fn_index)"| BlockFunction
    
    Routes -->|"looks up by fn_index"| BlockFunction
    Routes -->|"may enqueue"| Queue
    Queue -->|"processes"| Execute
    
    style EventListener fill:#f9f9f9
    style Dependency fill:#f9f9f9
    style BlockFunction fill:#f9f9f9
```

**Sources:** [gradio/blocks.py:619-668](), [gradio/events.py:1-800](), [gradio/routes.py:1-1500]()

## EventListener and Event Methods

An `EventListener` is a callable object that, when invoked on a component, registers an event handler. Each component defines which events it supports through its `EVENTS` attribute.

```mermaid
graph LR
    subgraph "Component Definition"
        Button["Button Component"]
        EVENTS["EVENTS = [EventListener('click')]"]
    end
    
    subgraph "Usage"
        button_click["button.click(fn, inputs, outputs)"]
    end
    
    subgraph "Result"
        EventListenerMethod["EventListenerMethod<br/>(trigger info)"]
        Dependency["Dependency<br/>(stored in Blocks)"]
    end
    
    Button -->|"defines"| EVENTS
    button_click -->|"invokes"| EVENTS
    button_click -->|"returns"| EventListenerMethod
    button_click -->|"creates"| Dependency
    
    style EventListenerMethod fill:#f9f9f9
    style Dependency fill:#f9f9f9
```

**Key Classes:**

| Class | Purpose | Location |
|-------|---------|----------|
| `EventListener` | Defines an event type (e.g., "click", "change") | [gradio/events.py:83-266]() |
| `EventListenerMethod` | Return value from calling an event listener; used for chaining | [gradio/events.py:268-400]() |
| `Dependency` | Stores event configuration and function metadata | [gradio/events.py:402-750]() |

**Sources:** [gradio/events.py:83-400](), [gradio/blocks.py:184-189]()

## Event Types and Triggers

Common event types are defined as `EventListener` instances. Components declare which events they support via their `EVENTS` class attribute.

### Standard Event Types

| Event | Description | Typical Components |
|-------|-------------|-------------------|
| `click` | Triggered when clicked | Button, Image, Gallery |
| `change` | Triggered when value changes | All input components |
| `input` | Triggered on each keystroke/input | Textbox, Number |
| `submit` | Triggered on Enter key or submission | Textbox, Form |
| `select` | Triggered when item selected | Dropdown, Gallery, Dataframe |
| `upload` | Triggered when file uploaded | File, Image, Audio, Video |
| `edit` | Triggered when edited | Dataframe |

### Block-Level Events

The `Blocks` class itself supports special events:

- `load`: Triggered when the page loads [gradio/blocks.py:1700-1750]()
- `unload`: Triggered when the page unloads [gradio/blocks.py:1750-1800]()

**Sources:** [gradio/events.py:83-266](), [gradio/blocks.py:1700-1800](), [test/test_blocks.py:98-110]()

## Dependency Objects

A `Dependency` object stores all configuration for an event handler. It is created when an event listener method is called and stored in the `BlocksConfig`.

```mermaid
graph TB
    subgraph "Dependency Structure"
        Dependency["Dependency Object"]
        
        Dependency_targets["targets: EventListenerMethod[]<br/>(which events trigger this)"]
        Dependency_trigger_after["trigger_after: int | None<br/>(dependency to wait for)"]
        Dependency_trigger_only_on_success["trigger_only_on_success: bool"]
        Dependency_fn_index["Stored at fns[fn_index]"]
        
        Dependency --> Dependency_targets
        Dependency --> Dependency_trigger_after
        Dependency --> Dependency_trigger_only_on_success
        Dependency --> Dependency_fn_index
    end
    
    subgraph "Associated BlockFunction"
        BlockFunction["BlockFunction<br/>(actual function + metadata)"]
        fn["fn: Callable"]
        inputs["inputs: Component[]"]
        outputs["outputs: Component[]"]
        preprocess["preprocess: bool"]
        postprocess["postprocess: bool"]
        
        BlockFunction --> fn
        BlockFunction --> inputs
        BlockFunction --> outputs
        BlockFunction --> preprocess
        BlockFunction --> postprocess
    end
    
    Dependency_fn_index -.references.-> BlockFunction
    
    style Dependency fill:#f9f9f9
    style BlockFunction fill:#f9f9f9
```

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `targets` | `Sequence[EventListenerMethod]` | Which component events trigger this |
| `trigger_after` | `int \| None` | Index of dependency to run after |
| `trigger_only_on_success` | `bool` | Only run if previous succeeded |
| `trigger_only_on_failure` | `bool` | Only run if previous failed |
| `cancels` | `list[int]` | Dependency indices to cancel |
| `trigger_mode` | `"once" \| "multiple" \| "always_last"` | How to handle concurrent triggers |

**Sources:** [gradio/events.py:402-750](), [gradio/blocks.py:619-668]()

## The set_event_trigger Method

The `set_event_trigger()` method in `BlocksConfig` is the central mechanism that creates dependencies. It is called internally when you use event methods like `.click()` or `.change()`.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant EventListener as "EventListener"
    participant Blocks as "Blocks Context"
    participant Config as "BlocksConfig"
    participant Deps as "Dependencies Storage"
    
    User->>EventListener: button.click(fn, inputs, outputs)
    EventListener->>Blocks: get_blocks_context()
    EventListener->>Config: set_event_trigger(...)
    
    Config->>Config: Create BlockFunction
    Config->>Config: Assign fn_index
    Config->>Deps: Store BlockFunction at fns[fn_index]
    Config->>Deps: Create Dependency object
    Config->>Deps: Store in dependencies list
    
    Config-->>EventListener: Return (BlockFunction, fn_index)
    EventListener-->>User: Return EventListenerMethod
```

### Function Signature

The method accepts these key parameters:

```python
def set_event_trigger(
    self,
    targets: Sequence[EventListenerMethod],  # Event triggers
    fn: Callable | None,                      # Function to run
    inputs: Component | Sequence[Component] | None,  # Input components
    outputs: Component | Sequence[Component] | None, # Output components
    preprocess: bool = True,                  # Run component.preprocess()
    postprocess: bool = True,                 # Run component.postprocess()
    show_progress: Literal["full", "minimal", "hidden"] = "full",
    api_name: str | None = None,             # API endpoint name
    js: str | None = None,                   # Client-side JS
    queue: bool = True,                      # Use queue
    batch: bool = False,                     # Batch processing
    trigger_after: int | None = None,        # Chain after another event
    trigger_mode: Literal["once", "multiple", "always_last"] = "once",
    concurrency_limit: int | None | Literal["default"] = "default",
    # ... many more parameters
) -> tuple[BlockFunction, int]:
    # Returns (BlockFunction, fn_index)
```

**Sources:** [gradio/blocks.py:619-800](), [gradio/events.py:402-750]()

## Event Data Classes

Special event data classes can be passed to event handler functions to provide context about the event.

```mermaid
graph TB
    EventData["EventData<br/>(Base class)"]
    
    SelectData["SelectData<br/>(index, value, row_value)"]
    LikeData["LikeData<br/>(index, value, liked)"]
    EditData["EditData<br/>(index, data)"]
    KeyUpData["KeyUpData<br/>(input_value, key)"]
    DeletedFileData["DeletedFileData<br/>(file)"]
    
    EventData --> SelectData
    EventData --> LikeData
    EventData --> EditData
    EventData --> KeyUpData
    EventData --> DeletedFileData
    
    style EventData fill:#f9f9f9
```

### Using Event Data

Event data is automatically injected if a parameter is annotated with an event data type:

```python
# Example function signature
def handle_select(value, evt: gr.SelectData):
    print(f"Selected index: {evt.index}")
    print(f"Selected value: {evt.value}")
    return value

# Register event
gallery.select(handle_select, inputs=[textbox], outputs=[output])
```

The system detects this via `special_args` inspection and automatically passes the event data:

**Sources:** [gradio/events.py:752-900](), [gradio/helpers.py:620-670](), [gradio/blocks.py:900-950]()

## Event Lifecycle

The complete lifecycle from user interaction to function execution:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend (Svelte)"
    participant API as "API Route<br/>/api/predict"
    participant Queue as "Queue System"
    participant Blocks as "BlocksConfig"
    participant BF as "BlockFunction"
    participant Comp as "Components"
    participant Fn as "User Function"
    
    User->>Frontend: Click button / Change input
    Frontend->>Frontend: Trigger event listener
    Frontend->>API: POST /api/predict/<fn_index>
    
    API->>Blocks: Lookup fns[fn_index]
    Blocks-->>API: BlockFunction
    
    alt queue=True
        API->>Queue: Enqueue request
        Queue->>Queue: Wait for slot
        Queue->>BF: Process
    else queue=False
        API->>BF: Process directly
    end
    
    BF->>Comp: Preprocess inputs
    Comp-->>BF: Processed data
    
    BF->>Fn: Execute fn(*inputs)
    
    alt Generator function
        loop Each yield
            Fn-->>BF: Yield value
            BF->>Comp: Postprocess
            Comp-->>API: Partial result
            API-->>Frontend: SSE stream
        end
    else Regular function
        Fn-->>BF: Return value
        BF->>Comp: Postprocess
        Comp-->>API: Final result
        API-->>Frontend: JSON response
    end
    
    Frontend-->>User: Update UI
```

**Sources:** [gradio/routes.py:800-1200](), [gradio/queueing.py:200-600](), [gradio/blocks.py:1200-1500]()

## Event Chaining and Cancellation

Events can be chained together or cancel other events.

### Event Chaining with .then()

```python
# .then() creates a new event that runs after the first
btn.click(fn1, inputs, outputs).then(
    fn2, inputs2, outputs2
)
```

The `.then()` method sets `trigger_after` to the previous event's fn_index:

**Implementation:**
- `trigger_after` parameter links dependencies [gradio/blocks.py:651]()
- `trigger_only_on_success` ensures conditional execution [gradio/blocks.py:652-653]()

### Event Cancellation

Events can cancel other running events:

```python
submit_btn.click(fn, inputs, outputs)
cancel_btn.click(None, None, None, cancels=[submit_btn])
```

The `cancels` parameter accepts event objects and stores their fn_indices:

**Sources:** [gradio/blocks.py:649](), [gradio/events.py:32-80](), [gradio/utils.py:900-950]()

## Trigger Modes

The `trigger_mode` parameter controls how concurrent event triggers are handled:

| Mode | Behavior |
|------|----------|
| `"once"` | No new triggers while event is running (default for most events) |
| `"multiple"` | Allow unlimited concurrent runs |
| `"always_last"` | Allow one pending trigger; cancel intermediate ones (default for `.change()`) |

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    state "trigger_mode='once'" as Once {
        Idle --> Running: Trigger
        Running --> Running: Ignore triggers
        Running --> Idle: Complete
    }
    
    state "trigger_mode='multiple'" as Multiple {
        Idle --> Running1: Trigger 1
        Running1 --> Running1And2: Trigger 2
        Running1And2 --> Running1And2And3: Trigger 3
    }
    
    state "trigger_mode='always_last'" as AlwaysLast {
        Idle --> Running: Trigger 1
        Running --> RunningPending: Trigger 2
        RunningPending --> RunningPending: Cancel old, keep latest
        RunningPending --> Running: Complete & start pending
    }
```

**Sources:** [gradio/blocks.py:654](), [gradio/queueing.py:150-300]()

## API Visibility and Naming

Events can be exposed as API endpoints with controlled visibility:

```python
# Public API endpoint
btn.click(fn, inputs, outputs, api_name="predict")

# Private (not in API docs, but callable)
btn.click(fn, inputs, outputs, api_visibility="private")

# Undocumented (in API, not in docs)
btn.click(fn, inputs, outputs, api_visibility="undocumented")

# Not exposed as API
btn.click(fn, inputs, outputs, api_name=None)
```

### API Name Resolution

1. If `api_name` is explicitly provided, use it
2. If `api_name=None`, the event is not exposed
3. Auto-generated names are slugified from function names [gradio/route_utils.py:700-750]()
4. Duplicate names get suffixed: `predict`, `predict_1`, `predict_2`

**Sources:** [gradio/blocks.py:642-643](), [gradio/blocks.py:1850-2000](), [test/test_routes.py:122-184]()

## Special Event Parameters

### JavaScript Execution

The `js` parameter allows running client-side code before the Python function:

```python
btn.click(
    fn=process,
    inputs=[inp],
    outputs=[out],
    js="(x) => { console.log(x); return x.toUpperCase(); }"
)
```

The JS function receives inputs and its return values are passed to the Python function.

### Show Progress

Controls progress indicator display:

| Value | Behavior |
|-------|----------|
| `"full"` | Show spinner + runtime display |
| `"minimal"` | Show only runtime display |
| `"hidden"` | No progress indicator |

### Batch Processing

When `batch=True`, the function receives lists of inputs and should return lists of outputs:

```python
def batch_fn(texts: list[str]) -> tuple[list[str]]:
    return ([t.upper() for t in texts],)

btn.click(batch_fn, inputs=inp, outputs=out, batch=True, max_batch_size=4)
```

**Sources:** [gradio/blocks.py:644-662](), [test/test_routes.py:193-220]()

## Concurrency Control

Events can have concurrency limits to control how many instances run simultaneously:

```python
# Limit to 2 concurrent executions
btn.click(fn, inputs, outputs, concurrency_limit=2)

# Share limit across multiple events
btn1.click(fn1, concurrency_id="shared")
btn2.click(fn2, concurrency_id="shared")  # Shares limit with btn1
```

The `concurrency_limit` and `concurrency_id` work together:
- Events with the same `concurrency_id` share a concurrency limit
- The limit defaults to 1 unless explicitly set
- `concurrency_limit="default"` uses the Blocks-level default

**Sources:** [gradio/blocks.py:655-657](), [gradio/queueing.py:50-150]()

## Configuration Export

Dependencies are serialized to JSON for the frontend via `get_config_file()`:

```python
{
    "dependencies": [
        {
            "targets": [[0, "click"]],  # Component ID and event name
            "fn_index": 0,
            "inputs": [1, 2],           # Component IDs
            "outputs": [3],
            "trigger_after": None,
            "trigger_only_on_success": False,
            "queue": True,
            "api_name": "predict",
            "show_progress": "full",
            # ... more fields
        }
    ]
}
```

The frontend uses this to know which API endpoint to call when events fire.

**Sources:** [gradio/blocks.py:2200-2400](), [gradio/test_data/blocks_configs.py:1-500]()

## Common Event Patterns

### Example 1: Simple Click Handler

```python
with gr.Blocks() as demo:
    inp = gr.Textbox()
    out = gr.Textbox()
    btn = gr.Button("Submit")
    
    btn.click(
        fn=lambda x: x.upper(),
        inputs=inp,
        outputs=out
    )
```

**What happens:**
1. `btn.click()` calls `EventListener.__call__()`
2. Creates a `Dependency` with `targets=[btn.click]`
3. Stores a `BlockFunction` wrapping the lambda
4. Returns `EventListenerMethod` for potential chaining

### Example 2: Chained Events

```python
btn.click(
    process_step1, inputs=inp, outputs=mid
).then(
    process_step2, inputs=mid, outputs=out
)
```

**What happens:**
1. First `.click()` creates dependency at index N
2. `.then()` creates second dependency with `trigger_after=N`
3. When btn clicked, both run sequentially

### Example 3: Event with Data

```python
def on_select(evt: gr.SelectData):
    return f"You selected {evt.value} at index {evt.index}"

gallery.select(on_select, None, output)
```

**What happens:**
1. System detects `gr.SelectData` annotation via `is_special_typed_parameter()`
2. When event fires, constructs `SelectData` with event metadata
3. Passes it to function automatically

**Sources:** [test/test_blocks.py:76-110](), [test/test_interfaces.py:54-70](), [test/test_chat_interface.py:1-100]()

---

# Page: Routes and Server

# Routes and Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [gradio/__init__.py](gradio/__init__.py)
- [gradio/blocks.py](gradio/blocks.py)
- [gradio/chat_interface.py](gradio/chat_interface.py)
- [gradio/data_classes.py](gradio/data_classes.py)
- [gradio/events.py](gradio/events.py)
- [gradio/external.py](gradio/external.py)
- [gradio/helpers.py](gradio/helpers.py)
- [gradio/processing_utils.py](gradio/processing_utils.py)
- [gradio/queueing.py](gradio/queueing.py)
- [gradio/route_utils.py](gradio/route_utils.py)
- [gradio/routes.py](gradio/routes.py)
- [gradio/test_data/blocks_configs.py](gradio/test_data/blocks_configs.py)
- [gradio/utils.py](gradio/utils.py)
- [js/spa/test/test_chatinterface_streaming_echo.spec.ts](js/spa/test/test_chatinterface_streaming_echo.spec.ts)
- [test/test_blocks.py](test/test_blocks.py)
- [test/test_chat_interface.py](test/test_chat_interface.py)
- [test/test_components.py](test/test_components.py)
- [test/test_external.py](test/test_external.py)
- [test/test_helpers.py](test/test_helpers.py)
- [test/test_interfaces.py](test/test_interfaces.py)
- [test/test_processing_utils.py](test/test_processing_utils.py)
- [test/test_queueing.py](test/test_queueing.py)
- [test/test_routes.py](test/test_routes.py)
- [test/test_utils.py](test/test_utils.py)

</details>



This page documents the FastAPI-based routing system that powers Gradio applications, including the core API endpoints (`/api/predict`, `/api/upload`, `/queue/data`), request handling pipeline, and server configuration. For information about queue management and SSE streaming, see [Queue and Concurrency](#2.6). For details on tunneling and share links, see [Networking and Tunneling](#2.7).

## Overview

Gradio uses FastAPI as its web framework, wrapping it in a custom `App` class that extends `FastAPI` with Gradio-specific functionality. The server handles multiple types of requests:

- **API requests** for executing Python functions (`/api/predict/*`, `/api/*`)
- **File operations** for uploading and serving files (`/api/upload`, `/file=*`)
- **Configuration** for frontend initialization (`/config/`)
- **Authentication** for access control (`/login`, `/logout`, `/user`)
- **Static assets** for the UI (`/`, `/svelte/*`, `/static/*`)

All API endpoints are prefixed with `/gradio_api` (defined as `API_PREFIX` in [gradio/route_utils.py:59]()).

Sources: [gradio/routes.py:1-240](), [gradio/route_utils.py:59](), [gradio/blocks.py:427-495]()

## App Class Architecture

```mermaid
classDiagram
    class FastAPI {
        <<framework>>
    }
    
    class App {
        +blocks: Blocks
        +state_holder: StateHolder
        +tokens: dict
        +auth: dict|Callable
        +cookie_id: str
        +queue_token: str
        +iterators: dict
        +create_app() App
        +configure_app(blocks)
        +get_blocks() Blocks
        +proxy_to_node() Response
    }
    
    class StateHolder {
        +session_data: dict
        +set_blocks(blocks)
    }
    
    class Blocks {
        +config: BlocksConfigDict
        +fns: dict
        +dependencies: list
    }
    
    FastAPI <|-- App
    App --> StateHolder : manages
    App --> Blocks : serves
    StateHolder --> Blocks : references
```

**Diagram: App class structure and relationships**

The `App` class is defined in [gradio/routes.py:241-286]() and extends FastAPI with Gradio-specific state management:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `blocks` | `gradio.Blocks` | The Blocks instance being served |
| `state_holder` | `StateHolder` | Manages session state across requests |
| `tokens` | `dict[str, str]` | Maps authentication tokens to usernames |
| `auth` | `dict \| Callable` | Authentication configuration |
| `cookie_id` | `str` | Unique ID for cookie-based auth |
| `queue_token` | `str` | Token for queue authentication |
| `iterators` | `dict[str, AsyncIterator]` | Active streaming iterators |
| `uploaded_file_dir` | `str` | Directory for uploaded files |

The `create_app()` static method in [gradio/routes.py:427-495]() instantiates and configures the app, setting up middleware, routes, and optional features like MCP server support.

Sources: [gradio/routes.py:241-286](), [gradio/routes.py:427-495](), [gradio/blocks.py:339-358]()

## API Route Registration

```mermaid
graph TB
    create_app["App.create_app()"]
    app["App instance"]
    router["APIRouter(prefix='/gradio_api')"]
    
    create_app --> app
    create_app --> router
    
    router --> user_routes["/user<br/>/login_check<br/>/token<br/>/app_id"]
    router --> dev_routes["/dev/reload"]
    
    app --> auth_routes["/login<br/>/logout"]
    app --> main_routes["/<br/>/config/<br/>/svelte/*"]
    app --> api_routes["/api/predict/*<br/>/api/upload"]
    
    blocks_instance["Blocks.launch()"]
    blocks_instance --> create_app
    
    style router fill:#f9f9f9
    style app fill:#f9f9f9
```

**Diagram: Route registration flow from Blocks.launch() to endpoints**

Routes are registered in two phases:

1. **Router-prefixed routes** (`/gradio_api/*`): Defined in [gradio/routes.py:496-561]() and added to an `APIRouter` with the `API_PREFIX` prefix
2. **Direct app routes**: Defined throughout [gradio/routes.py:563-1200+]() and registered directly on the app instance

The `Blocks.launch()` method calls `App.create_app()` which sets up all routes before starting the server.

Sources: [gradio/routes.py:427-495](), [gradio/blocks.py:1711-1943](), [gradio/route_utils.py:59]()

## Core Endpoints

### Main Application Route

**Endpoint:** `GET /` and `GET /{page}`

The main route serves the HTML frontend application:

```mermaid
sequenceDiagram
    participant Browser
    participant main_route as "main()"
    participant templates as "Jinja2Templates"
    participant blocks as "Blocks"
    
    Browser->>main_route: GET /
    main_route->>blocks: get_config_file()
    blocks-->>main_route: config dict
    
    alt deep_link provided
        main_route->>main_route: load_deep_link()
        main_route->>main_route: restore component state
    end
    
    main_route->>templates: render("frontend/index.html")
    templates-->>main_route: HTMLResponse
    main_route-->>Browser: HTML page with config
```

**Diagram: Main route request handling**

The main route handler is defined in [gradio/routes.py:705-820+](). Key responsibilities:

1. Authenticate the user via `get_current_user` dependency
2. Retrieve the Blocks configuration via `app.get_blocks().get_config_file()`
3. Handle deep links by loading saved component state from disk
4. Filter config to page-specific components (for multi-page apps)
5. Render the `frontend/index.html` template with embedded config

The rendered page includes the full Gradio configuration embedded as JSON in the HTML, allowing the frontend to initialize without additional API calls.

Sources: [gradio/routes.py:705-820](), [gradio/routes.py:677-703]()

### Config Endpoint

**Endpoint:** `GET /config/` and `POST /config/`

Returns the current Blocks configuration as JSON:

```python
@app.get("/config/")
@app.post("/config/")
def get_config(request: fastapi.Request):
    return app.get_blocks().get_config_file()
```

The config includes:
- Component definitions with their props
- Dependency/event definitions
- Layout structure
- Theme configuration
- API endpoint information

Sources: [gradio/routes.py:822-834](), [gradio/blocks.py:1527-1661]()

### Predict Endpoints

**Endpoint:** `POST /api/predict/` and `POST /api/{api_name}/`

The predict endpoints execute user-defined functions:

```mermaid
graph TB
    request["POST /api/predict/"]
    predict_handler["predict()"]
    body["PredictBody<br/>{data, fn_index, session_hash}"]
    
    request --> predict_handler
    predict_handler --> body
    
    body --> determine_fn["Determine function<br/>by fn_index or api_name"]
    determine_fn --> call_fn["call_function()"]
    
    call_fn --> preprocess["Preprocess inputs<br/>via Components"]
    preprocess --> execute["Execute user function"]
    execute --> postprocess["Postprocess outputs<br/>via Components"]
    postprocess --> response["JSONResponse<br/>{data, duration}"]
    
    response --> client["Client"]
```

**Diagram: Predict endpoint request flow**

Two types of predict endpoints exist:

1. **Index-based**: `/api/predict/` with `fn_index` in request body
2. **Named**: `/api/{api_name}/` where `api_name` matches `api_name` parameter from event registration

The handler in [gradio/routes.py:1064-1200+]() performs these steps:

1. Parse request body as `PredictBody` or `SimplePredictBody`
2. Look up the `BlockFunction` by index or name
3. Validate authentication if required
4. Check if request should be queued (streaming functions automatically queue)
5. Call `call_function()` to execute the function
6. Return results as JSON or stream via SSE

For non-queued requests, the function executes immediately. For queued requests, execution happens through the queue system (see [Queue and Concurrency](#2.6)).

Sources: [gradio/routes.py:1064-1200](), [gradio/blocks.py:1353-1515](), [test/test_routes.py:114-121]()

### Upload Endpoint

**Endpoint:** `POST /api/upload`

Handles file uploads with multipart form data:

```mermaid
sequenceDiagram
    participant Client
    participant upload_route as "/api/upload"
    participant parser as "GradioMultiPartParser"
    participant file_system as "File System"
    
    Client->>upload_route: POST multipart/form-data
    upload_route->>parser: parse_body()
    
    loop For each file
        parser->>parser: validate filename
        parser->>parser: check header size
        parser->>file_system: save to upload_folder
        file_system-->>parser: file_path
        parser->>upload_route: track progress
    end
    
    parser-->>upload_route: [file_paths]
    upload_route-->>Client: JSON array of paths
```

**Diagram: File upload processing**

The upload endpoint is defined in [gradio/routes.py:923-1060](). It uses a custom `GradioMultiPartParser` from [gradio/route_utils.py:271-385]() that:

1. Validates uploaded files (size, name)
2. Saves files to the configured upload directory
3. Tracks upload progress via `FileUploadProgress`
4. Returns array of file paths to the client

The upload folder is determined by `get_upload_folder()` which defaults to a temporary directory or can be customized via environment variables.

Sources: [gradio/routes.py:923-1060](), [gradio/route_utils.py:271-385](), [test/test_routes.py:81-89]()

### Authentication Routes

**Login Endpoint:** `POST /login`

Authenticates users and issues session tokens:

```python
@app.post("/login")
async def login(request: fastapi.Request, form_data: OAuth2PasswordRequestForm = Depends()):
    username, password = form_data.username.strip(), form_data.password
    
    # Verify credentials against app.auth
    if verify_credentials(username, password):
        token = secrets.token_urlsafe(16)
        app.tokens[token] = username
        
        response = JSONResponse(content={"success": True})
        response.set_cookie(
            key=f"access-token-{app.cookie_id}",
            value=token,
            httponly=True,
            secure=True,
            samesite="none"
        )
        return response
    else:
        raise HTTPException(status_code=400, detail="Incorrect credentials.")
```

The implementation in [gradio/routes.py:563-606]() supports both dictionary-based auth (username/password pairs) and callable auth functions (including async).

**Logout Endpoint:** `GET /logout`

Clears session tokens and redirects to home:

```python
@app.get("/logout")
def logout(request: fastapi.Request, user: str = Depends(get_current_user)):
    response = RedirectResponse(url="/", status_code=302)
    response.delete_cookie(key=f"access-token-{app.cookie_id}")
    
    # Clear tokens for user
    for token in list(app.tokens.keys()):
        if app.tokens[token] == user:
            del app.tokens[token]
    
    return response
```

Defined in [gradio/routes.py:618-642]().

**User Info Endpoint:** `GET /user`

Returns the currently authenticated username:

```python
@router.get("/user")
def get_current_user(request: fastapi.Request) -> str | None:
    if app.auth_dependency is not None:
        return app.auth_dependency(request)
    
    token = request.cookies.get(f"access-token-{app.cookie_id}")
    return app.tokens.get(token)
```

Defined in [gradio/routes.py:496-504](). Used by other routes via FastAPI's dependency injection.

Sources: [gradio/routes.py:496-642](), [test/test_routes.py:246-336]()

## Request Processing Pipeline

```mermaid
sequenceDiagram
    participant Client
    participant Middleware
    participant Route as "Route Handler"
    participant BlockFunction
    participant Component
    participant UserFn as "User Function"
    
    Client->>Middleware: HTTP Request
    Middleware->>Middleware: CORS check
    Middleware->>Middleware: Authentication
    Middleware->>Route: Forward request
    
    Route->>Route: Parse request body
    Route->>BlockFunction: Lookup by fn_index/api_name
    
    alt Queue enabled
        Route->>Queue: Enqueue request
        Note over Queue: See Queue and<br/>Concurrency (2.6)
    else Direct execution
        BlockFunction->>Component: Preprocess inputs
        Component-->>BlockFunction: Python objects
        BlockFunction->>UserFn: Execute with inputs
        UserFn-->>BlockFunction: Results
        BlockFunction->>Component: Postprocess outputs
        Component-->>BlockFunction: Serialized data
    end
    
    BlockFunction-->>Route: Response data
    Route-->>Client: JSON/SSE Response
```

**Diagram: Complete request processing pipeline**

The request processing involves several layers:

1. **Middleware Layer** ([gradio/routes.py:450-455]()): 
   - `CustomCORSMiddleware` for CORS headers
   - `BrotliMiddleware` for compression
   - Optional SSR routing middleware

2. **Authentication Layer** ([gradio/routes.py:496-517]()):
   - `get_current_user()` dependency extracts user from cookies
   - `login_check()` dependency enforces authentication

3. **Request Parsing** ([gradio/routes.py:1064-1100]()):
   - Parse JSON body as `PredictBody` or `SimplePredictBody`
   - Extract `fn_index`, `session_hash`, `data` fields

4. **Function Lookup** ([gradio/blocks.py:660-850]()):
   - Resolve `BlockFunction` from `fn_index` or `api_name`
   - Validate function exists and is accessible

5. **Execution** ([gradio/blocks.py:1353-1515]()):
   - Component preprocessing (frontend → Python)
   - User function execution
   - Component postprocessing (Python → frontend)

6. **Response Generation**:
   - Streaming: SSE via `/queue/data` endpoint
   - Non-streaming: JSON response with results

Sources: [gradio/routes.py:450-1200](), [gradio/blocks.py:660-850](), [gradio/blocks.py:1353-1515]()

## SSR Mode and Node.js Proxy

When launched with SSR mode enabled, Gradio starts a Node.js server alongside the Python server and proxies frontend requests:

```mermaid
graph LR
    Browser["Browser"]
    Python["Python Server<br/>Port 7860"]
    Node["Node.js Server<br/>Port (dynamic)"]
    
    Browser -->|"Frontend requests<br/>/, /svelte/*"| Node
    Browser -->|"API requests<br/>/gradio_api/*"| Python
    
    Node -->|"Fetch config"| Python
    Node -->|"Server-side render"| Node
    Node -->|"Return HTML"| Browser
```

**Diagram: SSR mode architecture with dual servers**

The SSR routing middleware in [gradio/routes.py:459-494]() checks each request:

```python
@app.middleware("http")
async def conditional_routing_middleware(request: fastapi.Request, call_next):
    path = request.url.path
    
    if (node_process is not None and 
        not any(path.startswith(f"/{url}") for url in INTERNAL_ROUTES)):
        # Proxy to Node.js server for frontend rendering
        return await App.proxy_to_node(
            request, app, node_server_name, node_port, app_port, scheme
        )
    
    # Handle in Python server
    return await call_next(request)
```

The `proxy_to_node()` method in [gradio/routes.py:288-337]() forwards requests to the Node.js server running on a dynamically assigned port. The Node.js server performs server-side rendering of Svelte components and returns pre-rendered HTML.

Benefits of SSR mode:
- Faster initial page load
- Better SEO for public apps
- Progressive hydration

The Node.js server is started by `start_node_server()` from [gradio/node_server.py]().

Sources: [gradio/routes.py:288-337](), [gradio/routes.py:459-494](), [gradio/blocks.py:1758-1762]()

## Middleware Configuration

Gradio configures several middleware layers in [gradio/routes.py:450-455]():

```python
app.add_middleware(CustomCORSMiddleware, strict_cors=strict_cors)
app.add_middleware(BrotliMiddleware, quality=4, excluded_handlers=[mcp_subpath])
```

### CORS Middleware

The `CustomCORSMiddleware` in [gradio/route_utils.py:529-622]() handles Cross-Origin Resource Sharing:

| Mode | Behavior |
|------|----------|
| `strict_cors=True` | Only allows requests from the same origin |
| `strict_cors=False` | Allows requests from any origin (development mode) |

The middleware sets appropriate CORS headers:
- `Access-Control-Allow-Origin`
- `Access-Control-Allow-Methods`
- `Access-Control-Allow-Headers`
- `Access-Control-Allow-Credentials`

### Brotli Compression

The `BrotliMiddleware` from [gradio/brotli_middleware.py]() compresses responses using Brotli compression (quality level 4) for faster data transfer. It's excluded from certain routes like MCP endpoints to avoid interfering with streaming.

Sources: [gradio/routes.py:450-455](), [gradio/route_utils.py:529-622]()

## Static File Serving

Gradio serves several types of static files:

### Frontend Assets

**Endpoint:** `GET /svelte/{path:path}`

Serves compiled Svelte components from the build directory:

```python
@app.get("/svelte/{path:path}")
def _(path: str):
    svelte_path = Path(BUILD_PATH_LIB) / "svelte"
    return FileResponse(routes_safe_join(svelte_path, path))
```

Defined in [gradio/routes.py:648-655](). The `BUILD_PATH_LIB` points to `gradio/templates/frontend/assets/` in the installed package.

### User Files

**Endpoint:** `GET /file={filepath}`

Serves uploaded and cached files:

```python
@app.get("/file={path:path}")
@app.head("/file={path:path}")
async def file(path: str, request: fastapi.Request):
    # Validate file path against allowed_paths
    if not is_allowed_file(path, allowed_paths):
        raise HTTPException(status_code=403)
    
    # Check file hash matches (prevents unauthorized access)
    if not validate_file_hash(path):
        raise HTTPException(status_code=404)
    
    return FileResponse(path, headers=security_headers)
```

The implementation in [gradio/routes.py:894-922]() includes security checks:
- Validates file is in allowed directories
- Verifies file hash to prevent unauthorized access
- Sets security headers to prevent XSS attacks
- Supports range requests for video streaming

### Proxy Requests

**Endpoint:** `GET /proxy={url_path}`

Proxies requests to external URLs loaded via `gr.load()`:

```python
@app.get("/proxy={url_path:path}")
async def proxy(url_path: str):
    # Verify URL is in whitelist
    if not is_safe_proxy_url(url_path):
        raise HTTPException(status_code=403)
    
    # Forward request with auth headers if needed
    return await proxy_external_request(url_path)
```

This allows loading resources from Hugging Face Spaces and other trusted sources without CORS issues. Defined in [gradio/routes.py:860-893]().

Sources: [gradio/routes.py:648-922](), [gradio/blocks.py:360-376]()

## API Route Naming and Resolution

```mermaid
graph TB
    api_name["api_name parameter<br/>in event registration"]
    
    api_name --> validate{"Validate<br/>api_name"}
    
    validate -->|"Valid name"| assign["Assign to BlockFunction"]
    validate -->|"None"| auto_generate["Auto-generate from<br/>function name"]
    validate -->|"False"| skip["Skip API registration"]
    validate -->|"Duplicate"| rename["Append _1, _2, etc."]
    
    assign --> register["Register route<br/>/api/{api_name}/"]
    auto_generate --> register
    rename --> register
    skip --> no_route["No API route created"]
    
    register --> lookup["Lookup in<br/>app.get_blocks().fns"]
```

**Diagram: API route naming and resolution**

API routes are created based on the `api_name` parameter in event registration [gradio/blocks.py:660-850]():

1. **Explicit name**: If `api_name` is a string, use it directly
2. **Auto-generated**: If `api_name` is `None`, generate from function name
3. **No API**: If `api_name` is `False`, don't create an API route
4. **Conflict resolution**: If name conflicts, append `_1`, `_2`, etc.

The route lookup in [gradio/routes.py:1064-1100]() uses either:
- `fn_index`: Integer index into `blocks.fns` dictionary
- `api_name`: Named route extracted from URL path

Example:

```python
with gr.Blocks() as demo:
    txt = gr.Textbox()
    btn = gr.Button()
    
    # Creates /api/process/ endpoint
    btn.click(process_fn, txt, txt, api_name="process")
    
    # Creates /api/predict/ endpoint (auto-generated)
    btn.click(predict_fn, txt, txt, api_name=None)
    
    # No API endpoint created
    btn.click(ui_only_fn, txt, txt, api_name=False)
```

Sources: [gradio/blocks.py:660-850](), [gradio/routes.py:1064-1100](), [test/test_routes.py:122-184]()

## Configuration and Customization

The server can be customized via `launch()` parameters:

```python
demo.launch(
    server_name="0.0.0.0",      # Bind address
    server_port=7860,            # Port number
    ssl_keyfile="key.pem",       # SSL key
    ssl_certfile="cert.pem",     # SSL certificate
    ssl_keyfile_password="pwd",  # SSL key password
    root_path="/myapp",          # URL prefix for reverse proxy
    allowed_paths=["/data"],     # Allowed file directories
    blocked_paths=["/secrets"],  # Blocked file directories
    max_file_size="100mb",       # Maximum upload size
    auth=("user", "pass"),       # Authentication
    auth_message="Login required" # Auth error message
)
```

These parameters are processed in [gradio/blocks.py:1711-1943]() and passed to `App.create_app()`.

Additional customization via `app_kwargs`:

```python
# Custom lifespan handler
@asynccontextmanager
async def lifespan(app):
    # Startup
    print("Starting up")
    yield
    # Shutdown
    print("Shutting down")

demo.launch(app_kwargs={"lifespan": lifespan})
```

The `app_kwargs` dictionary is passed directly to FastAPI's constructor in [gradio/routes.py:427-443]().

Sources: [gradio/blocks.py:1711-1943](), [gradio/routes.py:427-443](), [test/test_routes.py:528-570]()

---

# Page: Queue and Concurrency

# Queue System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [gradio/__init__.py](gradio/__init__.py)
- [gradio/blocks.py](gradio/blocks.py)
- [gradio/chat_interface.py](gradio/chat_interface.py)
- [gradio/data_classes.py](gradio/data_classes.py)
- [gradio/events.py](gradio/events.py)
- [gradio/external.py](gradio/external.py)
- [gradio/helpers.py](gradio/helpers.py)
- [gradio/processing_utils.py](gradio/processing_utils.py)
- [gradio/queueing.py](gradio/queueing.py)
- [gradio/route_utils.py](gradio/route_utils.py)
- [gradio/routes.py](gradio/routes.py)
- [gradio/test_data/blocks_configs.py](gradio/test_data/blocks_configs.py)
- [gradio/utils.py](gradio/utils.py)
- [js/spa/test/test_chatinterface_streaming_echo.spec.ts](js/spa/test/test_chatinterface_streaming_echo.spec.ts)
- [test/test_blocks.py](test/test_blocks.py)
- [test/test_chat_interface.py](test/test_chat_interface.py)
- [test/test_components.py](test/test_components.py)
- [test/test_external.py](test/test_external.py)
- [test/test_helpers.py](test/test_helpers.py)
- [test/test_interfaces.py](test/test_interfaces.py)
- [test/test_processing_utils.py](test/test_processing_utils.py)
- [test/test_queueing.py](test/test_queueing.py)
- [test/test_routes.py](test/test_routes.py)
- [test/test_utils.py](test/test_utils.py)

</details>



The Queue System provides asynchronous job processing, concurrency management, and progress tracking for Gradio applications. It enables handling multiple simultaneous user requests with configurable concurrency limits, real-time progress updates, and efficient resource management.

For information about HTTP routing and API endpoints, see [Routes and Networking](#2.4). For details about component event handling, see [Events and Dependencies](#2.3).

## Architecture Overview

The queue system is built around four core classes that work together to manage asynchronous execution of user-triggered functions.

### Core Queue Components

```mermaid
classDiagram
    class Event {
        +str _id
        +str session_hash
        +BlockFunction fn
        +Request request
        +str concurrency_id
        +PredictBodyInternal data
        +ProgressMessage progress
        +bool alive
        +bool progress_pending
        +int n_calls
        +float run_time
        +asyncio.Event signal
    }
    
    class EventQueue {
        +list~Event~ queue
        +str concurrency_id
        +int concurrency_limit
        +int current_concurrency
        +defaultdict start_times_per_fn
    }
    
    class ProcessTime {
        +float process_time
        +int count
        +float avg_time
        +add(time)
    }
    
    class Queue {
        +LRUCache pending_messages_per_session
        +dict event_queue_per_concurrency_id
        +dict event_ids_to_events
        +list active_jobs
        +defaultdict process_time_per_fn
        +bool live_updates
        +int max_thread_count
        +float update_intervals
        +Blocks blocks
        +push()
        +start_processing()
        +process_events()
        +broadcast_estimations()
    }
    
    Queue --> EventQueue : manages via event_queue_per_concurrency_id
    EventQueue --> Event : contains in queue
    Event --> BlockFunction : executes fn
    Queue --> ProcessTime : tracks via process_time_per_fn
```

The `Event` class [gradio/queueing.py:46-79]() represents individual function calls with unique IDs, session tracking, and progress monitoring. Each `EventQueue` [gradio/queueing.py:81-90]() manages events for a specific concurrency group identified by `concurrency_id`. The `ProcessTime` class [gradio/queueing.py:92-102]() tracks execution statistics for performance estimation. The main `Queue` class [gradio/queueing.py:104-139]() orchestrates multiple event queues and manages the overall processing lifecycle.

Sources: [gradio/queueing.py:46-102](), [gradio/queueing.py:104-139]()

### Integration with Blocks System

```mermaid
graph TB
    Blocks["Blocks"] --> Queue["Queue"]
    Blocks --> BlockFunction["BlockFunction"]
    
    BlockFunction --> Event["Event"]
    Event --> EventQueue["EventQueue"]
    EventQueue --> Queue
    
    Queue --> "process_api()"
    Queue --> "send_message()"
    Queue --> "broadcast_message()"
    
    subgraph "Queue Parameters"
        queue_param["queue: bool"]
        concurrency_limit["concurrency_limit"]
        concurrency_id["concurrency_id"]
        time_limit["time_limit"]
    end
    
    BlockFunction --> queue_param
    BlockFunction --> concurrency_limit
    BlockFunction --> concurrency_id
    BlockFunction --> time_limit
```

The queue system integrates with the Blocks system through `BlockFunction` objects, which define queueing behavior and concurrency settings. Each Blocks instance maintains a single `Queue` that manages all asynchronous function executions.

Sources: [gradio/blocks.py:540-627](), [gradio/blocks.py:1395-1420]()

## Event Lifecycle

### Event Creation and Processing

Events flow through distinct stages from creation to completion, with progress tracking and message broadcasting throughout the lifecycle.

```mermaid
sequenceDiagram
    participant User
    participant Routes as "FastAPI Routes"
    participant Queue as "Queue"
    participant EventQueue as "EventQueue"  
    participant Event as "Event"
    participant route_utils as "route_utils"
    
    User->>Routes: POST /api/predict
    Routes->>Queue: push(body, request, username)
    Queue->>Queue: create_event_queue_for_fn(block_fn)
    Queue->>Event: new Event(session_hash, fn, request, username)
    Queue->>EventQueue: queue.append(event)
    Queue->>Queue: broadcast_estimations(concurrency_id)
    Queue-->>Routes: return (True, event_id)
    
    loop Processing Loop
        Queue->>Queue: start_processing()
        Queue->>Queue: get_events()
        Queue->>EventQueue: event_queue.queue.remove(event)
        Queue->>Queue: process_events(events, batch, start_time)
        Queue->>route_utils: call_process_api(app, body, gr_request, fn, root_path)
        route_utils-->>Queue: response
        Queue->>Queue: send_message(event, ProcessCompletedMessage)
    end
```

The `push()` method [gradio/queueing.py:212-263]() creates events and assigns them to appropriate event queues. The `start_processing()` loop [gradio/queueing.py:305-347]() continuously polls for available events and workers. The `process_events()` method [gradio/queueing.py:564-802]() handles the actual function execution through `route_utils.call_process_api()`.

Sources: [gradio/queueing.py:212-263](), [gradio/queueing.py:305-347](), [gradio/queueing.py:564-802]()

### Queue Processing Loop

The main processing logic runs in continuous async loops that handle different aspects of queue management:

```mermaid
graph TB
    start_processing["start_processing()"] --> check_queue["Check len(self) > 0"]
    check_queue --> check_workers["Check None in active_jobs"]
    check_workers --> get_events["get_events()"]
    get_events --> assign_worker["Assign to active_jobs slot"]
    assign_worker --> process_task["run_coro_in_background(process_events)"]
    process_task --> check_queue
    
    start_progress["start_progress_updates()"] --> check_active["Check active events"]
    check_active --> send_progress["Send pending progress messages"]
    send_progress --> sleep_progress["Sleep progress_update_sleep_when_free"]
    sleep_progress --> check_active
    
    notify_clients["notify_clients()"] --> sleep_interval["Sleep update_intervals"]
    sleep_interval --> broadcast_all["broadcast_estimations() for all queues"]
    broadcast_all --> sleep_interval
```

Three concurrent loops manage queue operations: `start_processing()` assigns events to workers, `start_progress_updates()` [gradio/queueing.py:349-367]() handles progress message batching, and `notify_clients()` [gradio/queueing.py:436-444]() provides periodic status updates when live updates are disabled.

Sources: [gradio/queueing.py:305-347](), [gradio/queueing.py:349-367](), [gradio/queueing.py:436-444]()

### Message Types and Communication

The queue system uses typed messages for different stages of event processing:

| Message Type | Purpose | Timing | Key Fields |
|--------------|---------|--------|------------|
| `EstimationMessage` | Queue position and ETA | On event creation and updates | `rank`, `rank_eta`, `queue_size` |
| `ProcessStartsMessage` | Execution beginning | When processing starts | `eta` |
| `ProgressMessage` | Function progress updates | During execution | `progress_data` with `ProgressUnit` list |
| `ProcessGeneratingMessage` | Streaming results | For generator functions | `output`, `success`, `time_limit` |
| `ProcessCompletedMessage` | Final results | On completion | `output`, `success` |
| `LogMessage` | Debug information | On demand | `log`, `level`, `duration`, `visible` |

Messages are sent via `send_message()` [gradio/queueing.py:173-182]() which adds them to session-specific message queues (`pending_messages_per_session`). The `broadcast_estimations()` method [gradio/queueing.py:446-510]() calculates queue position and estimated wait times based on historical execution data stored in `process_time_per_fn`.

Sources: [gradio/server_messages.py:16-40](), [gradio/queueing.py:22-32](), [gradio/queueing.py:173-182](), [gradio/queueing.py:446-510]()

## Concurrency Management

### EventQueue Concurrency Control

```mermaid
graph TB
    subgraph "event_queue_per_concurrency_id"
        eq1["EventQueue<br/>concurrency_id: fn._id_123<br/>concurrency_limit: 1<br/>current_concurrency: 1"]
        eq2["EventQueue<br/>concurrency_id: 'shared_gpu'<br/>concurrency_limit: 2<br/>current_concurrency: 1"] 
        eq3["EventQueue<br/>concurrency_id: 'cpu_tasks'<br/>concurrency_limit: None<br/>current_concurrency: 3"]
    end
    
    subgraph "Event Processing Logic"
        get_events["get_events()"] --> check_limit["current_concurrency < concurrency_limit"]
        check_limit --> select_event["Select first event from queue"]
        select_event --> increment["current_concurrency += 1"]
        increment --> process["process_events()"]
        process --> decrement["current_concurrency -= 1"]
    end
    
    subgraph "Concurrency Assignment"
        fn1["BlockFunction<br/>concurrency_id=None"] --> assign1["Uses str(id(fn))"]
        fn2["BlockFunction<br/>concurrency_id='shared_gpu'"] --> assign2["Uses 'shared_gpu'"]
        fn3["BlockFunction<br/>concurrency_id='cpu_tasks'"] --> assign3["Uses 'cpu_tasks'"]
    end
```

The `get_events()` method [gradio/queueing.py:280-303]() randomly shuffles concurrency IDs to ensure fair processing across groups. Events are only dequeued when `current_concurrency < concurrency_limit` or when `concurrency_limit` is `None` (unlimited). The `create_event_queue_for_fn()` method [gradio/queueing.py:149-168]() ensures event queues exist for each concurrency group and updates limits to the most restrictive value when multiple functions share an ID.

Sources: [gradio/queueing.py:280-303](), [gradio/queueing.py:149-168](), [gradio/queueing.py:81-90]()

### Default Concurrency Resolution

The `_resolve_concurrency_limit()` method [gradio/queueing.py:184-204]() determines final concurrency limits through a hierarchy:

1. Function-specific `concurrency_limit` parameter (when not `"default"`)
2. Global `default_concurrency_limit` from Queue constructor
3. `GRADIO_DEFAULT_CONCURRENCY_LIMIT` environment variable  
4. System default of `1`

```mermaid
flowchart TD
    fn_limit["BlockFunction.concurrency_limit"] --> is_default{"== 'default'?"}
    is_default -->|No| use_fn["Use function limit"]
    is_default -->|Yes| check_queue["Queue.default_concurrency_limit"]
    
    check_queue --> is_not_set{"== 'not_set'?"}
    is_not_set -->|No| use_queue["Use queue default"]
    is_not_set -->|Yes| check_env["GRADIO_DEFAULT_CONCURRENCY_LIMIT"]
    
    check_env --> env_exists{"Environment variable set?"}
    env_exists -->|Yes| parse_env["Parse env value"]
    env_exists -->|No| use_system["Use system default: 1"]
    
    parse_env --> is_none_str{"== 'none'?"}
    is_none_str -->|Yes| unlimited["Return None (unlimited)"]
    is_none_str -->|No| env_int["Return int(env_value)"]
```

Environment variable parsing supports `"none"` for unlimited concurrency or integer values for specific limits. The resolution occurs in `create_event_queue_for_fn()` when event queues are first created for each function.

Sources: [gradio/queueing.py:184-204](), [gradio/queueing.py:149-168]()

## Queue Configuration and Parameters

### BlockFunction Queue Settings

The queue behavior is configured through parameters in the `BlockFunction` class:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `queue` | `bool` | Enable/disable queueing (default: `True`) |
| `concurrency_limit` | `int \| None \| "default"` | Max concurrent executions |
| `concurrency_id` | `str \| None` | Shared concurrency group ID |
| `time_limit` | `float \| None` | Maximum execution time |
| `connection` | `"stream" \| "sse"` | Message transport method |
| `stream_every` | `float` | Streaming update interval |

Sources: [gradio/blocks.py:551-575]()

### Queue Initialization

The main `Queue` class accepts configuration for global queue behavior:

```python
def __init__(
    self,
    live_updates: bool,
    concurrency_count: int, 
    update_intervals: float,
    max_size: int | None,
    blocks: Blocks,
    default_concurrency_limit: int | None | Literal["not_set"] = "not_set"
)
```

The queue manages multiple `EventQueue` instances and coordinates message broadcasting to connected clients.

Sources: [gradio/queueing.py:104-140]()

### Route Integration

Queue functionality is exposed through FastAPI routes that handle event submission and status monitoring:

- `/queue/join` - Submit events to queue
- `/queue/status` - Get queue status information  
- `/queue/heartbeat` - Maintain client connections
- Server-Sent Events for real-time updates

Sources: [gradio/routes.py:1200-1300](), [gradio/route_utils.py:58]()

The queue system provides the foundation for Gradio's asynchronous processing capabilities, enabling responsive user interfaces while managing computational resources efficiently across concurrent user sessions.

---

# Page: Networking and Tunneling

# Networking and Tunneling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio/interface.py](gradio/interface.py)
- [gradio/networking.py](gradio/networking.py)
- [gradio/tunneling.py](gradio/tunneling.py)
- [test/test_networking.py](test/test_networking.py)
- [test/test_tunneling.py](test/test_tunneling.py)

</details>



## Purpose and Scope

This document covers Gradio's networking and tunneling subsystem, which enables users to create publicly accessible share links for their locally running Gradio applications. The tunneling system uses the Fast Reverse Proxy Client (frpc) to establish secure connections between local servers and remote share servers, making Gradio apps accessible from anywhere on the internet.

This page focuses on the tunnel creation mechanism and URL validation utilities. For information about the FastAPI server routes and request handling, see [Routes and Server](#2.5). For details about how the Queue manages concurrent requests over these connections, see [Queue and Concurrency](#2.6).

## System Architecture

The networking and tunneling system consists of two primary modules that work together to create and manage share links:

```mermaid
graph TB
    subgraph "gradio/networking.py"
        setup_tunnel["setup_tunnel()"]
        url_ok["url_ok()"]
        GRADIO_API_SERVER["GRADIO_API_SERVER<br/>constant"]
    end
    
    subgraph "gradio/tunneling.py"
        Tunnel["Tunnel class"]
        download_binary["download_binary()"]
        start_tunnel["start_tunnel()"]
        frpc_binary["frpc binary<br/>(downloaded)"]
    end
    
    subgraph "External Services"
        api_server["api.gradio.app/v3/tunnel-request"]
        share_server["Share Server<br/>(remote_host:remote_port)"]
        cdn["cdn-media.huggingface.co<br/>(frpc binaries)"]
    end
    
    subgraph "Local Application"
        local_server["Local FastAPI Server<br/>(local_host:local_port)"]
    end
    
    setup_tunnel --> GRADIO_API_SERVER
    setup_tunnel --> Tunnel
    GRADIO_API_SERVER -.HTTP GET.-> api_server
    Tunnel --> download_binary
    Tunnel --> start_tunnel
    download_binary -.downloads.-> cdn
    download_binary --> frpc_binary
    start_tunnel --> frpc_binary
    frpc_binary -.establishes connection.-> share_server
    share_server -.proxies traffic.-> local_server
    
    url_ok -.validates.-> local_server
```

**Sources:** [gradio/networking.py:1-77](), [gradio/tunneling.py:1-194]()

## Share Link Generation Flow

The process of creating a share link involves several steps coordinated between the networking and tunneling modules:

```mermaid
sequenceDiagram
    participant App as "Gradio App"
    participant setup as "setup_tunnel()"
    participant api as "api.gradio.app"
    participant Tunnel as "Tunnel class"
    participant frpc as "frpc binary"
    participant share as "Share Server"
    
    App->>setup: Call with local_host, local_port, share_token
    
    alt GRADIO_SHARE_SERVER_ADDRESS not set
        setup->>api: GET /v3/tunnel-request
        api-->>setup: {host, port, root_ca}
        setup->>setup: Write certificate to .gradio/certificate.pem
    else Custom share server
        setup->>setup: Parse GRADIO_SHARE_SERVER_ADDRESS
    end
    
    setup->>Tunnel: Create Tunnel instance
    setup->>Tunnel: start_tunnel()
    
    Tunnel->>Tunnel: download_binary() if needed
    
    alt Binary not cached
        Tunnel->>frpc: Download from cdn-media.huggingface.co
        Tunnel->>Tunnel: Verify SHA256 checksum
        Tunnel->>Tunnel: Set executable permissions
    end
    
    Tunnel->>frpc: Execute subprocess with args
    Note over Tunnel,frpc: Args include:<br/>-n share_token<br/>-l local_port<br/>-i local_host<br/>--server_addr remote_host:remote_port
    
    frpc->>share: Connect to share server
    share-->>frpc: Establish tunnel
    
    frpc->>Tunnel: Write "start proxy success: <url>" to stdout
    Tunnel->>Tunnel: Parse URL from stdout
    Tunnel-->>setup: Return share URL
    setup-->>App: Return share URL
```

**Sources:** [gradio/networking.py:22-60](), [gradio/tunneling.py:112-193]()

## Tunnel Class Implementation

The `Tunnel` class in `gradio/tunneling.py` manages the complete lifecycle of an frpc tunnel connection:

### Initialization

The `Tunnel.__init__()` method accepts connection parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `remote_host` | `str` | Hostname of the share server |
| `remote_port` | `int` | Port number of the share server |
| `local_host` | `str` | Local hostname (usually "127.0.0.1") |
| `local_port` | `int` | Local port where Gradio app is running |
| `share_token` | `str` | Authentication token for the tunnel |
| `share_server_tls_certificate` | `str \| None` | Path to TLS certificate file |

**Sources:** [gradio/tunneling.py:64-80]()

### Binary Management

The `frpc` binary is a platform-specific executable that implements the Fast Reverse Proxy Client. The system handles binary downloads and verification:

```mermaid
graph TB
    check_exists["Check if BINARY_PATH exists"]
    get_platform["Determine platform info:<br/>platform.system() + machine"]
    construct_url["Construct BINARY_URL<br/>from platform"]
    download["HTTP GET binary from<br/>cdn-media.huggingface.co"]
    save["Save to HF_HOME/gradio/frpc/<br/>frpc_<platform>_v<version>"]
    chmod["Set executable permissions<br/>os.chmod(st.st_mode | S_IEXEC)"]
    checksum["Calculate SHA256 hash"]
    verify["Verify against CHECKSUMS dict"]
    
    check_exists -->|not exists| get_platform
    get_platform --> construct_url
    construct_url --> download
    download --> save
    save --> chmod
    chmod --> checksum
    checksum --> verify
    check_exists -->|exists| end_node[Return]
    verify --> end_node
```

**Platform Support:**

The system supports multiple platforms by selecting the appropriate binary:

- Windows: `amd64`, `386`
- Linux: `amd64`, `arm64`, `arm`, `386`, `mips`, `mips64`, `mips64le`, `mipsle`, `riscv64`
- macOS (Darwin): `amd64`, `arm64`
- FreeBSD: `amd64`, `386`

**Sources:** [gradio/tunneling.py:17-52](), [gradio/tunneling.py:83-111]()

### Tunnel Process Execution

The `_start_tunnel()` method spawns the frpc binary as a subprocess:

```mermaid
graph LR
    construct["Construct command array"]
    add_basic["Add basic args:<br/>http, -n token, -l port<br/>-i host, --uc, --sd random"]
    check_tls["Check if TLS certificate provided"]
    add_tls["Add TLS args:<br/>--tls_enable<br/>--tls_trusted_ca_file"]
    popen["subprocess.Popen()"]
    register["atexit.register(kill)"]
    read["Read stdout until<br/>'start proxy success' found"]
    parse["Parse URL from output"]
    
    construct --> add_basic
    add_basic --> check_tls
    check_tls -->|Yes| add_tls
    check_tls -->|No| popen
    add_tls --> popen
    popen --> register
    register --> read
    read --> parse
```

**Command Arguments:**

The frpc process is invoked with the following arguments:

| Argument | Value | Purpose |
|----------|-------|---------|
| `http` | - | Specifies HTTP proxy mode |
| `-n` | `share_token` | Authentication token |
| `-l` | `local_port` | Local port to forward |
| `-i` | `local_host` | Local host to forward |
| `--uc` | - | Unknown (frpc-specific) |
| `--sd` | `random` | Subdomain mode |
| `--ue` | - | Unknown (frpc-specific) |
| `--server_addr` | `remote_host:remote_port` | Share server address |
| `--disable_log_color` | - | Disable colored logs |
| `--tls_enable` | - | Enable TLS (if certificate provided) |
| `--tls_trusted_ca_file` | `certificate_path` | CA certificate path (if provided) |

**Sources:** [gradio/tunneling.py:123-154]()

### Output Parsing and Error Handling

The `_read_url_from_tunnel_stream()` method reads the subprocess stdout to extract the share URL:

```mermaid
stateDiagram-v2
    [*] --> Reading
    Reading --> CheckTimeout: Check elapsed time
    CheckTimeout --> RaiseError: > 30 seconds
    CheckTimeout --> ReadLine: < 30 seconds
    ReadLine --> EmptyLine: line == ""
    ReadLine --> SuccessLine: "start proxy success" in line
    ReadLine --> LoginFailed: "login to server failed" in line
    EmptyLine --> Reading
    SuccessLine --> ParseURL: Extract URL with regex
    ParseURL --> [*]: Return URL
    LoginFailed --> RaiseError
    RaiseError --> [*]: Raise ValueError
```

The method maintains a timeout of 30 seconds (defined by `TUNNEL_TIMEOUT_SECONDS`) and accumulates log output. If the tunnel fails to start, all accumulated logs are printed to stderr before raising an exception.

**Sources:** [gradio/tunneling.py:54-58](), [gradio/tunneling.py:156-193]()

## setup_tunnel() Function

The `setup_tunnel()` function in `gradio/networking.py` is the main entry point for creating share links. It orchestrates the tunnel creation process:

```mermaid
flowchart TD
    start["setup_tunnel(local_host, local_port,<br/>share_token, share_server_address,<br/>share_server_tls_certificate)"]
    check_env["Check GRADIO_SHARE_SERVER_ADDRESS<br/>environment variable"]
    check_param["Check share_server_address<br/>parameter"]
    use_env["Use environment variable value"]
    use_param["Use parameter value"]
    get_api["HTTP GET to<br/>api.gradio.app/v3/tunnel-request"]
    parse_response["Parse response JSON:<br/>host, port, root_ca"]
    write_cert["Write certificate to<br/>.gradio/certificate.pem"]
    parse_address["Parse share_server_address<br/>into host:port"]
    create_tunnel["Create Tunnel instance"]
    start["Call tunnel.start_tunnel()"]
    return["Return share URL"]
    
    start --> check_env
    check_env -->|set| use_env
    check_env -->|not set| check_param
    check_param -->|set| use_param
    check_param -->|not set| get_api
    get_api --> parse_response
    parse_response --> write_cert
    write_cert --> create_tunnel
    use_env --> parse_address
    use_param --> parse_address
    parse_address --> create_tunnel
    create_tunnel --> start
    start --> return
```

**Error Handling:**

If the API request to `api.gradio.app` fails, the function raises a `RuntimeError` with the message: `"Could not get share link from Gradio API Server."`

**Sources:** [gradio/networking.py:22-60]()

## URL Validation

The `url_ok()` function provides a utility to check if a URL is accessible:

```python
# Function signature from gradio/networking.py:63-76
def url_ok(url: str) -> bool:
    """Checks if URL returns 200, 401, 302, 303, or 307 status code"""
```

**Behavior:**

1. Attempts up to 5 HEAD requests to the URL
2. Uses a 3-second timeout per request
3. Waits 0.5 seconds between attempts
4. Suppresses SSL verification warnings
5. Returns `True` if status code is 200, 401, 302, 303, or 307
6. Returns `False` on connection errors or timeouts

**Accepted Status Codes:**

| Code | Meaning | Why Accepted |
|------|---------|--------------|
| 200 | OK | Normal success |
| 401 | Unauthorized | App has authentication enabled |
| 302 | Found (redirect) | Temporary redirect |
| 303 | See Other | Alternative temporary redirect |
| 307 | Temporary Redirect | Another redirect variant |

**Sources:** [gradio/networking.py:63-76]()

## Configuration and Environment Variables

The networking system respects several environment variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| `GRADIO_SHARE_SERVER_ADDRESS` | Custom share server address (format: `host:port`) | None (uses Gradio API server) |
| `HF_HOME` | Base directory for storing frpc binaries | Platform-specific |

**Configuration Constants:**

```python
# From gradio/networking.py:18-19
GRADIO_API_SERVER = "https://api.gradio.app/v3/tunnel-request"
GRADIO_SHARE_SERVER_ADDRESS = os.getenv("GRADIO_SHARE_SERVER_ADDRESS")

# From gradio/tunneling.py:17-52
VERSION = "0.3"  # frpc version
BINARY_FOLDER = Path(HF_HOME) / "gradio" / "frpc"
CERTIFICATE_PATH = ".gradio/certificate.pem"
TUNNEL_TIMEOUT_SECONDS = 30
```

**Sources:** [gradio/networking.py:18-19](), [gradio/tunneling.py:17-61]()

## Security Considerations

### Certificate Verification

When connecting to the Gradio API server, the system retrieves a root CA certificate and stores it locally:

```mermaid
graph LR
    api_request["Request tunnel info<br/>from API server"]
    receive_cert["Receive root_ca<br/>in JSON response"]
    create_dir["Create .gradio directory<br/>if not exists"]
    write_cert["Write certificate to<br/>.gradio/certificate.pem"]
    use_cert["Pass certificate path<br/>to frpc via --tls_trusted_ca_file"]
    
    api_request --> receive_cert
    receive_cert --> create_dir
    create_dir --> write_cert
    write_cert --> use_cert
```

**Sources:** [gradio/networking.py:39-43]()

### Binary Integrity

The system verifies the integrity of downloaded frpc binaries using SHA256 checksums:

1. Each platform-specific binary has a pre-computed checksum in the `CHECKSUMS` dictionary
2. After download, the system calculates the SHA256 hash of the binary
3. If the calculated hash doesn't match the expected value, a `ChecksumMismatchError` is raised
4. The binary is made executable only after successful verification

**Sources:** [gradio/tunneling.py:30-46](), [gradio/tunneling.py:102-110]()

### Process Lifecycle Management

The `Tunnel` class ensures proper cleanup of tunnel processes:

1. Registers an `atexit` handler that calls `tunnel.kill()` when the Python process exits
2. Maintains a global `CURRENT_TUNNELS` list to track active tunnels
3. The `kill()` method terminates the frpc subprocess and clears the process reference

**Sources:** [gradio/tunneling.py:18](), [gradio/tunneling.py:117-122](), [gradio/tunneling.py:153]()

## Integration with Interface and Blocks

When a Gradio app is launched with `share=True`, the networking system is invoked automatically:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Interface as "Interface/Blocks"
    participant launch as "launch() method"
    participant networking as "networking.setup_tunnel()"
    participant Tunnel as "Tunnel"
    
    User->>Interface: demo.launch(share=True)
    Interface->>launch: Execute launch logic
    launch->>launch: Start local FastAPI server
    launch->>launch: Generate share_token
    launch->>networking: Call setup_tunnel()
    networking->>Tunnel: Create and start tunnel
    Tunnel-->>networking: Return share_url
    networking-->>launch: Return share_url
    launch->>Interface: Store share_url
    launch->>User: Print share URL to console
```

The share URL is stored in the interface's `share_url` attribute and printed to the console for easy access.

**Sources:** [gradio/interface.py:428-430](), [test/test_tunneling.py:14-20]()

## Testing

The networking and tunneling system includes comprehensive tests:

### URL Validation Test

```python
# From test/test_networking.py:45-48
def test_url_ok():
    res = networking.url_ok("https://www.gradio.app")
    assert res
```

### Tunnel Setup Test

```python
# From test/test_tunneling.py:14-20
@pytest.mark.flaky
def test_setup_tunnel():
    io = Interface(lambda x: x, "number", "number")
    io.launch(show_error=True, prevent_thread_lock=True)
    share_url = networking.setup_tunnel(
        io.server_name, io.server_port, io.share_token, 
        io.share_server_address, None
    )
    assert isinstance(share_url, str)
```

The tunnel test is marked as `@pytest.mark.flaky` due to potential network instability and is skipped on Windows CI environments.

**Sources:** [test/test_networking.py:45-48](), [test/test_tunneling.py:7-20]()

## Error Messages and Troubleshooting

Common error scenarios and their messages:

| Error | Message | Cause |
|-------|---------|-------|
| Platform incompatible | "Cannot set up a share link as this platform is incompatible..." | Unsupported OS/architecture combination |
| API server unreachable | "Could not get share link from Gradio API Server." | Network error or API server down |
| Tunnel timeout | "Could not create share URL..." | frpc process failed to start within 30 seconds |
| Checksum mismatch | Raises `ChecksumMismatchError` | Downloaded binary corrupted or tampered with |
| Login failed | Tunnel error with frpc logs | Invalid share_token or server rejected connection |

**Sources:** [gradio/networking.py:45-47](), [gradio/tunneling.py:55-58](), [gradio/tunneling.py:88-92](), [gradio/tunneling.py:109-110]()

---

# Page: File Processing and Security

# File Processing and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [gradio/__init__.py](gradio/__init__.py)
- [gradio/blocks.py](gradio/blocks.py)
- [gradio/chat_interface.py](gradio/chat_interface.py)
- [gradio/data_classes.py](gradio/data_classes.py)
- [gradio/events.py](gradio/events.py)
- [gradio/external.py](gradio/external.py)
- [gradio/helpers.py](gradio/helpers.py)
- [gradio/processing_utils.py](gradio/processing_utils.py)
- [gradio/queueing.py](gradio/queueing.py)
- [gradio/route_utils.py](gradio/route_utils.py)
- [gradio/routes.py](gradio/routes.py)
- [gradio/test_data/blocks_configs.py](gradio/test_data/blocks_configs.py)
- [gradio/utils.py](gradio/utils.py)
- [js/spa/test/test_chatinterface_streaming_echo.spec.ts](js/spa/test/test_chatinterface_streaming_echo.spec.ts)
- [test/test_blocks.py](test/test_blocks.py)
- [test/test_chat_interface.py](test/test_chat_interface.py)
- [test/test_components.py](test/test_components.py)
- [test/test_external.py](test/test_external.py)
- [test/test_helpers.py](test/test_helpers.py)
- [test/test_interfaces.py](test/test_interfaces.py)
- [test/test_processing_utils.py](test/test_processing_utils.py)
- [test/test_queueing.py](test/test_queueing.py)
- [test/test_routes.py](test/test_routes.py)
- [test/test_utils.py](test/test_utils.py)

</details>



This document describes Gradio's file processing pipeline and security mechanisms. It covers how files are uploaded, cached, served, and protected from common security vulnerabilities.

**Scope**: This page focuses on the file handling infrastructure including uploads, downloads, caching, and security measures. For information about specific component preprocessing/postprocessing of file data, see [Component System](#2.3). For network-level security and routing, see [Routes and Server](#2.5).

---

## File Upload Pipeline

Gradio handles file uploads through a multi-stage pipeline that processes multipart form data, validates files, and moves them to a secure cache directory.

### Upload Flow Diagram

```mermaid
graph TB
    Client["Client Browser"] -->|"POST /gradio_api/upload"| UploadRoute["upload_route()<br/>[routes.py]"]
    UploadRoute --> FileUploadProgress["file_upload_statuses<br/>FileUploadProgress"]
    UploadRoute --> ParseForm["parse_body_with_multipart_parser()<br/>[route_utils.py]"]
    ParseForm --> GradioParser["GradioMultiPartParser<br/>custom_stream_handler()"]
    GradioParser --> TrackProgress["file_upload_statuses.track()"]
    GradioParser --> CreateUploadFile["GradioUploadFile<br/>max_file_size validation"]
    CreateUploadFile --> WriteTempFile["Write to TemporaryFile"]
    WriteTempFile --> MoveFiles["move_uploaded_files_to_cache()<br/>[route_utils.py:370-435]"]
    MoveFiles --> HashContent["hash_file()<br/>[processing_utils.py:126-132]"]
    HashContent --> CacheDir["cache_dir / hash / filename"]
    CacheDir --> Response["Return JSON<br/>[path1, path2, ...]"]
```

Sources: [gradio/routes.py:964-1005](), [gradio/route_utils.py:277-369](), [gradio/route_utils.py:370-435](), [gradio/processing_utils.py:126-132]()

### Upload Route Handler

The main upload endpoint is defined in `App.create_app()` and handles file uploads with progress tracking:

**Key Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `upload_route()` | FastAPI endpoint handler at `/gradio_api/upload` | [routes.py:964-1005]() |
| `GradioMultiPartParser` | Custom multipart parser with progress tracking | [route_utils.py:277-369]() |
| `GradioUploadFile` | Wrapper around `UploadFile` with size limits | [route_utils.py:182-243]() |
| `move_uploaded_files_to_cache()` | Moves files from temp to cache with hashing | [route_utils.py:370-435]() |
| `file_upload_statuses` | Global `FileUploadProgress` instance for tracking | [routes.py:238]() |

The upload route uses a custom multipart parser that reports progress via Server-Sent Events. Files are first written to temporary files, then moved to the cache directory using content-based hashing. The route returns a JSON array of cached file paths.

Sources: [gradio/routes.py:964-1005](), [gradio/route_utils.py:277-369](), [gradio/routes.py:238]()

### File Size Limits

Files are validated against maximum size limits during upload. The `GradioUploadFile` class extends Starlette's `UploadFile` to enforce size constraints:

```mermaid
graph LR
    StarletteUploadFile["starlette.UploadFile"] --> GradioUploadFile["GradioUploadFile"]
    GradioUploadFile --> SetMaxSize["__init__()<br/>max_file_size param"]
    SetMaxSize --> ReceiveData["receive()<br/>on each chunk"]
    ReceiveData --> CheckSize["Check _file_size_bytes<br/>vs max_file_size"]
    CheckSize -->|"Exceeds"| RaiseHTTP413["HTTPException(413)<br/>'File size exceeds...'"]
    CheckSize -->|"Within limit"| Continue["Continue writing"]
```

**Size Limit Configuration:**

The maximum file size is determined in this order:
1. `Blocks.max_file_size` parameter (if set)
2. `GRADIO_SERVER_MAX_FILE_SIZE` environment variable
3. Default unlimited (None)

The validation happens in `GradioUploadFile.receive()` which is called for each chunk received during multipart upload.

Sources: [gradio/route_utils.py:182-243](), [gradio/blocks.py:2175-2339]()

---

## File Serving and Download

Files are served through two mechanisms: direct file serving via the `/file=` endpoint and proxied external URLs.

### File Serving Routes

```mermaid
graph TB
    Client["Client Request"] --> CheckType{"URL Pattern?"}
    CheckType -->|"/file={path}"| FileEndpoint["file_route()<br/>[routes.py:1104-1237]"]
    CheckType -->|"/proxy={url_path}"| ProxyEndpoint["proxy_route()<br/>[routes.py:1239-1287]"]
    
    FileEndpoint --> ValidatePath["validate_file_is_in_allowed_paths()<br/>[routes.py:204-255]"]
    ValidatePath -->|"Allowed"| CheckRange{"Range<br/>header?"}
    ValidatePath -->|"Blocked"| Error403["HTTPException(403)"]
    CheckRange -->|"Yes"| RangedResponse["RangedFileResponse<br/>[ranged_response.py]"]
    CheckRange -->|"No"| FileResponse["FileResponse<br/>+ CSP header"]
    
    ProxyEndpoint --> BuildProxy["app.build_proxy_request()<br/>[routes.py:360-375]"]
    BuildProxy --> CheckWhitelist{"URL in<br/>blocks.proxy_urls?"}
    CheckWhitelist -->|"Yes"| ProxyRequest["httpx.send(request)"]
    CheckWhitelist -->|"No"| PermError["PermissionError"]
```

Sources: [gradio/routes.py:1104-1237](), [gradio/routes.py:1239-1287](), [gradio/routes.py:204-255](), [gradio/routes.py:360-375]()

### Path Validation

The `validate_file_is_in_allowed_paths()` function enforces security by checking files against allowed and blocked path lists:

**Validation Logic:**

1. **Resolve absolute path**: Convert to absolute path using `utils.abspath()`
2. **Check blocked paths**: Reject if in `blocked_paths`
3. **Check allowed paths**: Accept if in `allowed_paths` or cache directory
4. **Default deny**: Reject all other paths

```python
# Simplified validation flow
def validate_file_is_in_allowed_paths(path, allowed_paths, blocked_paths):
    # 1. Normalize path
    abs_path = abspath(path)
    
    # 2. Check blocked
    if any(is_in_or_equal(abs_path, blocked) for blocked in blocked_paths):
        raise ValueError("File is blocked")
    
    # 3. Check allowed
    if any(is_in_or_equal(abs_path, allowed) for allowed in allowed_paths):
        return
    
    # 4. Default deny
    raise ValueError("File not in allowed paths")
```

Sources: [gradio/routes.py:204-255](), [gradio/utils.py:1373-1411]()

---

## Cache System Architecture

Gradio implements a content-addressed cache system where files are stored using their content hash as the directory name, ensuring deduplication and efficient storage.

### Cache Directory Structure

```mermaid
graph TB
    GetUploadFolder["get_upload_folder()<br/>[utils.py:1423-1441]"] --> CheckEnv{"GRADIO_TEMP_DIR<br/>set?"}
    CheckEnv -->|"Yes"| UseEnv["Use env var path"]
    CheckEnv -->|"No"| UseTempDir["tempfile.gettempdir()<br/>+ '/gradio'"]
    
    UseEnv --> CacheRoot["Cache Root Dir"]
    UseTempDir --> CacheRoot
    
    CacheRoot --> Hash1["abc123.../"]
    CacheRoot --> Hash2["def456.../"]
    CacheRoot --> Hash3["789ghi.../"]
    
    Hash1 --> File1["image.png"]
    Hash2 --> File2["audio.wav"]
    Hash3 --> File3["video.mp4"]
```

**Content-Addressed Storage:**

Files are stored at: `{cache_root}/{content_hash}/{original_filename}`

Where `content_hash` is computed by:
- `hash_file()` - SHA-256 of file contents with hash_seed
- `hash_url()` - SHA-256 of URL string with hash_seed
- `hash_bytes()` - SHA-256 of raw bytes with hash_seed

The `hash_seed` is a UUID stored in `gradio/hash_seed.txt` and loaded once per installation via `get_hash_seed()`.

Sources: [gradio/utils.py:1423-1441](), [gradio/processing_utils.py:126-156](), [gradio/utils.py:629-644]()

### File Hashing Strategy

Files are hashed using SHA-256 with a session-specific seed for security:

```python
# Key hashing functions
hash_file(file_path)        # Hash file contents
hash_url(url)               # Hash URL string
hash_bytes(bytes)           # Hash raw bytes
hash_base64(base64_str)     # Hash base64 string
```

The hashing process includes a secret seed that's generated once per Gradio installation and stored in `hash_seed.txt`:

```mermaid
graph LR
    HashSeed["hash_seed<br/>(secret UUID)"] --> SHA256["SHA-256 Hasher"]
    FileContent["File Content<br/>(chunked)"] --> SHA256
    SHA256 --> HashHex["Hex Digest<br/>(64 chars)"]
```

Sources: [gradio/processing_utils.py:123-156](), [gradio/utils.py:629-644]()

### Cache Operations

| Function | Purpose | Source Location |
|----------|---------|-----------------|
| `save_file_to_cache()` | Copy file to cache if not exists | [processing_utils.py:221-234]() |
| `save_pil_to_cache()` | Save PIL image to cache | [processing_utils.py:158-169]() |
| `save_audio_to_cache()` | Save audio array to cache | [processing_utils.py:179-186]() |
| `save_base64_to_cache()` | Decode and save base64 to cache | [processing_utils.py:353-378]() |
| `save_bytes_to_cache()` | Save raw bytes to cache | [processing_utils.py:210-218]() |

All these functions follow the same pattern:
1. Hash the content
2. Create directory `{cache_dir}/{hash}/`
3. Write file if not exists
4. Return absolute path

Sources: [gradio/processing_utils.py:158-234]()

---

## SSRF Protection

Gradio implements Server-Side Request Forgery (SSRF) protection when downloading external URLs to prevent attackers from making the server access internal resources.

### SSRF Protection Architecture

```mermaid
graph TB
    DownloadURL["async_ssrf_protected_download()<br/>[processing_utils.py:280-318]"] --> ParseURL["urlparse(url)"]
    ParseURL --> CheckWhitelist{"hostname in<br/>PUBLIC_HOSTNAME_WHITELIST?"}
    
    CheckWhitelist -->|"Yes"| SafeHTTPX["sh.get(url,<br/>domain_whitelist)"]
    CheckWhitelist -->|"No"| SafeHTTPX
    
    SafeHTTPX --> DNSResolve["safehttpx resolves<br/>hostname to IP"]
    DNSResolve --> ValidateIP["Validate IP not private/<br/>loopback/link-local"]
    ValidateIP -->|"Public IP"| DownloadContent["Download file"]
    ValidateIP -->|"Private IP"| BlockRequest["Raise Exception"]
    
    DownloadContent --> FollowRedirects["Handle redirects<br/>(while loop)"]
    FollowRedirects --> SaveFile["aiofiles.open()<br/>write to cache"]
    SaveFile --> ReturnPath["Return cache path"]
```

**safehttpx Integration:**

Gradio uses the `safehttpx` library (imported as `sh`) which provides:
- DNS resolution before request
- IP address validation against private ranges
- Configurable domain whitelists for trusted hosts

This prevents attackers from using Gradio to probe internal networks or access metadata endpoints (e.g., AWS EC2 metadata at 169.254.169.254).

Sources: [gradio/processing_utils.py:280-318](), [gradio/processing_utils.py:241-261]()

### Protected Download Functions

**Async Version** (used during request handling):
```python
async def async_ssrf_protected_download(url: str, cache_dir: str) -> str
```
Uses `safehttpx.get()` with domain whitelist to download files safely.

**Sync Version** (used outside request context):
```python
def ssrf_protected_download(url: str, cache_dir: str) -> str
```
Wraps the async version using `synchronize_async()`.

**Unprotected Version** (for trusted sources):
```python
def unsafe_download(url: str, cache_dir: str) -> str
```
Used internally when URL source is verified.

### Public Hostname Whitelist

Certain hostnames are always allowed without IP validation to support DNS-split architectures like Hugging Face:

```python
PUBLIC_HOSTNAME_WHITELIST = [
    "hf.co",
    "huggingface.co", 
    "*.hf.co",
    "*.huggingface.co",
]
```

This allows Spaces to access HF Datasets and Models even if they resolve to internal IPs.

Sources: [gradio/processing_utils.py:237-246](), [gradio/processing_utils.py:249-261]()

### IP Validation

The `is_public_ip()` function validates that resolved IP addresses are not internal:

**Rejected IP Types:**
- Private addresses (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16)
- Loopback addresses (127.0.0.0/8)
- Link-local addresses (169.254.0.0/16)
- Multicast addresses
- Reserved addresses

Sources: [gradio/processing_utils.py:249-261]()

---

## Path Security and Validation

Gradio implements multiple layers of path security to prevent directory traversal attacks and unauthorized file access.

### Path Security Architecture

```mermaid
graph TB
    FilePath["File Path String"] --> AbsPath["abspath(path)<br/>[utils.py:1373-1396]"]
    AbsPath --> ResolveSymlinks["Path.resolve()<br/>Follow symlinks"]
    ResolveSymlinks --> Validate["validate_file_is_in_allowed_paths()<br/>[routes.py:204-255]"]
    
    Validate --> CheckBlocked{"any(is_in_or_equal(path,<br/>blocked) for blocked<br/>in blocked_paths)?"}
    CheckBlocked -->|"True"| DenyBlocked["ValueError:<br/>'File is blocked'"]
    CheckBlocked -->|"False"| CheckAllowed{"any(is_in_or_equal(path,<br/>allowed) for allowed<br/>in allowed_paths)?"}
    
    CheckAllowed -->|"True"| AllowAccess["Return validated path"]
    CheckAllowed -->|"False"| CheckCache{"is_in_or_equal(path,<br/>cache_dir)?"}
    CheckCache -->|"True"| AllowAccess
    CheckCache -->|"False"| DenyDefault["ValueError:<br/>'File not in allowed paths'"]
```

**Key Security Functions:**

| Function | Purpose | Location |
|----------|---------|----------|
| `abspath()` | Resolve symlinks and normalize paths | [utils.py:1373-1396]() |
| `is_in_or_equal()` | Check if path is within directory | [utils.py:1398-1411]() |
| `validate_file_is_in_allowed_paths()` | Full validation logic | [routes.py:204-255]() |

Sources: [gradio/routes.py:204-255](), [gradio/utils.py:1373-1411]()

### Path Normalization

The `abspath()` function provides secure path resolution:

```python
def abspath(path: str | Path) -> Path:
    """
    - Resolves relative paths to absolute paths
    - Resolves symlinks to their targets
    - Normalizes path separators
    - Validates path exists
    """
```

**Security Features:**
1. **Symlink resolution**: Follows symlinks to prevent bypass via symbolic links
2. **Path normalization**: Removes `..` and `.` components
3. **Existence validation**: Ensures path exists before returning
4. **Cross-platform**: Handles Windows and Unix paths consistently

Sources: [gradio/utils.py:1373-1396]()

### Path Comparison

The `is_in_or_equal()` function checks if a path is within an allowed directory:

```python
def is_in_or_equal(path: str | Path, dir: str | Path) -> bool:
    """
    Returns True if path is:
    - Equal to dir
    - A subdirectory of dir
    
    Uses resolved absolute paths for comparison
    """
```

This prevents directory traversal attacks like:
- `../../../../etc/passwd`
- Symlink-based bypasses
- Path canonicalization issues

Sources: [gradio/utils.py:1398-1411]()

### Configuration API

Applications configure allowed and blocked paths via `Blocks.launch()`:

```python
demo.launch(
    allowed_paths=["/home/user/safe_dir"],
    blocked_paths=["/home/user/safe_dir/secrets"]
)
```

**Default Behavior:**
- **Allowed**: Cache directory (`get_upload_folder()`)
- **Blocked**: None (empty list)
- **Policy**: Default deny (files must be explicitly allowed)

Sources: [gradio/blocks.py:2175-2339]()

---

## File Movement and Component Integration

Files are moved to the cache and integrated with components through the `move_files_to_cache()` function and block-level methods.

### File Movement Pipeline

```mermaid
graph TB
    ComponentData["Component Data<br/>(dict/FileData)"] --> MoveFiles["move_files_to_cache()<br/>[processing_utils.py:404-481]"]
    MoveFiles --> Traverse["traverse(data,<br/>is_file_obj_with_meta)"]
    Traverse --> CheckFileObj{"FileData with<br/>path field?"}
    
    CheckFileObj -->|"Yes"| GetPath["Extract path/url"]
    GetPath --> CheckType{"Path Type?"}
    
    CheckType -->|"is_http_url_like()"| DownloadURL["async_ssrf_protected_download()<br/>[processing_utils.py:280-318]"]
    CheckType -->|"data: URI"| SaveBase64["save_base64_to_cache()<br/>[processing_utils.py:353-378]"]
    CheckType -->|"Local path"| CheckInCache{"is_in_or_equal(path,<br/>cache_dir)?"}
    
    CheckInCache -->|"Yes"| KeepPath["Keep existing path"]
    CheckInCache -->|"No"| CopyFile["save_file_to_cache()<br/>[processing_utils.py:221-234]"]
    
    DownloadURL --> UpdateFileData["Update FileData.path<br/>to cache path"]
    SaveBase64 --> UpdateFileData
    CopyFile --> UpdateFileData
    KeepPath --> UpdateFileData
    
    UpdateFileData --> AddURL["Set FileData.url to<br/>/file={path}"]
    AddURL --> AddTempFiles["Add to block.temp_files"]
```

Sources: [gradio/processing_utils.py:404-481](), [gradio/blocks.py:310-418](), [gradio/processing_utils.py:280-318](), [gradio/processing_utils.py:353-378](), [gradio/processing_utils.py:221-234]()

### Block-Level File Methods

Each `Block` instance has methods for file handling:

**Async Method** (used in request handlers):
```python
async def async_move_resource_to_block_cache(
    self, url_or_file_path: str | Path | None
) -> str | None
```

**Sync Method** (used in examples caching):
```python
def move_resource_to_block_cache(
    self, url_or_file_path: str | Path | None  
) -> str | None
```

**File Serving** (converts paths to servable format):
```python
def serve_static_file(
    self, url_or_file_path: str | Path | dict | None
) -> dict | None
```

These methods:
1. Download URLs or copy files to cache
2. Add files to `block.temp_files` set for cleanup
3. Return cache path for component use

Sources: [gradio/blocks.py:310-418]()

### Component Integration Example

```mermaid
graph LR
    Image["gr.Image<br/>component"] --> Preprocess["preprocess()"]
    Preprocess --> MoveFiles["move_files_to_cache()"]
    MoveFiles --> CheckInCache{"In cache?"}
    CheckInCache -->|"No"| CopyToCache["Copy to cache"]
    CheckInCache -->|"Yes"| UseExisting["Use existing"]
    CopyToCache --> TempFiles["Add to temp_files"]
    UseExisting --> TempFiles
    TempFiles --> ReturnPath["Return file path"]
```

Sources: [gradio/processing_utils.py:404-481]()

---

## MIME Type and XSS Protection

Gradio implements XSS (Cross-Site Scripting) protection when serving files by validating MIME types and setting appropriate Content-Security-Policy headers.

### XSS Protection Strategy

```mermaid
graph TB
    FileRoute["file_route()<br/>[routes.py:1104-1237]"] --> GetMIME["mimetypes.guess_type(path)"]
    GetMIME --> CheckSafe{"mime_type in<br/>XSS_SAFE_MIMETYPES?"}
    
    CheckSafe -->|"Yes"| InlineDisposition["headers['Content-Disposition']<br/>= 'inline'"]
    CheckSafe -->|"No"| AttachmentDisposition["headers['Content-Disposition']<br/>= 'attachment'"]
    
    InlineDisposition --> AddCSP["headers['Content-Security-Policy']<br/>= 'sandbox'"]
    AttachmentDisposition --> AddCSP
    
    AddCSP --> CheckRange{"'Range' in<br/>request.headers?"}
    CheckRange -->|"Yes"| RangedResponse["RangedFileResponse()"]
    CheckRange -->|"No"| FileResponse["FileResponse(headers=headers)"]
```

**XSS_SAFE_MIMETYPES Set:**

Defined at [routes.py:157-170]():
```
image/jpeg, image/png, image/gif, image/webp
audio/mpeg, audio/wav, audio/ogg
video/mp4, video/webm, video/ogg
text/plain, application/json
```

All other MIME types are forced to download (`attachment` disposition) to prevent in-browser execution of potentially malicious content.

Sources: [gradio/routes.py:1104-1237](), [gradio/routes.py:157-170]()

### XSS-Safe MIME Types

Files with these MIME types are served inline (can be displayed in browser):

```python
XSS_SAFE_MIMETYPES = {
    "image/jpeg",
    "image/png", 
    "image/gif",
    "image/webp",
    "audio/mpeg",
    "audio/wav",
    "audio/ogg",
    "video/mp4",
    "video/webm",
    "video/ogg",
    "text/plain",
    "application/json",
}
```

All other MIME types are forced to download as attachments to prevent script execution.

Sources: [gradio/routes.py:155-168]()

### Content Security Policy

All served files include a strict CSP header:

```
Content-Security-Policy: sandbox
```

This CSP directive:
- Treats content as from a unique origin
- Prevents script execution
- Blocks form submission
- Disables plugins
- Prevents navigation

Even if an attacker uploads a malicious HTML file, the CSP prevents it from executing scripts or accessing the parent page.

Sources: [gradio/routes.py:1104-1237]()

---

## Temporary File Management

Gradio tracks temporary files for cleanup and provides mechanisms to preserve files that should persist across requests.

### Temporary File Tracking

```mermaid
graph TB
    BlockInit["Block.__init__()<br/>[blocks.py:108-160]"] --> InitSets["temp_files = set()<br/>keep_in_cache = set()"]
    
    MoveResource["move_resource_to_block_cache()<br/>[blocks.py:368-406]"] --> AddTemp["temp_files.add(path)"]
    
    SetDefaults["Component default value"] --> AddKeep["keep_in_cache.add(path)"]
    ExampleFiles["Example file paths"] --> AddKeep
    
    LaunchCleanup["launch(delete_cache=<br/>(max_age, interval))<br/>[blocks.py:2175-2339]"] --> CreateLifespan["create_lifespan_handler()<br/>[route_utils.py:120-176]"]
    CreateLifespan --> ScheduleCleanup["Schedule periodic cleanup"]
    
    ScheduleCleanup --> CheckFiles["For file in temp_files:"]
    CheckFiles --> InKeep{"file in<br/>keep_in_cache?"}
    InKeep -->|"Yes"| Skip["Skip deletion"]
    InKeep -->|"No"| CheckAge{"Age ><br/>max_age?"}
    CheckAge -->|"Yes"| Delete["os.remove(file)"]
    CheckAge -->|"No"| Skip
```

**Cleanup Configuration:**

The `delete_cache` parameter in `launch()` accepts a tuple:
- `(max_age_seconds, check_interval_seconds)`
- Default: `None` (no cleanup)
- Example: `(3600, 3600)` deletes files older than 1 hour, checking every hour

Files in `keep_in_cache` are never deleted, preserving:
- Component default values
- Example files
- Any files explicitly added to the set

Sources: [gradio/blocks.py:143-156](), [gradio/blocks.py:368-406](), [gradio/route_utils.py:120-176](), [gradio/blocks.py:2175-2339]()

### File Lifecycle

| Stage | File Set | Purpose |
|-------|----------|---------|
| Upload/Creation | `temp_files` | Track all files in cache |
| Default Value | `keep_in_cache` | Preserve component defaults |
| Example Files | `keep_in_cache` | Preserve example files |
| User Uploaded | `temp_files` only | Delete after timeout |

**Cleanup Configuration:**

Applications configure cleanup via `Blocks.launch()`:

```python
demo.launch(
    delete_cache=(3600, 3600)  # (max_age_seconds, check_interval_seconds)
)
```

If not specified, cleanup is disabled and files persist indefinitely.

Sources: [gradio/blocks.py:143-156](), [gradio/route_utils.py:120-176]()

### Example File Preservation

When examples are created, their files are automatically added to `keep_in_cache`:

```python
# In Examples.__init__()
for component in self.input_components:
    component.keep_in_cache.update(example_files)
```

This ensures example files remain available even with aggressive cleanup policies.

Sources: [gradio/helpers.py:224-337]()

---

## Security Best Practices

### For Application Developers

1. **Configure allowed_paths carefully**: Only allow directories that contain files you want to serve
2. **Use blocked_paths for sensitive directories**: Block access to configuration files, secrets, etc.
3. **Enable delete_cache**: Regularly clean temporary files to prevent disk exhaustion
4. **Validate file uploads**: Set appropriate `max_file_size` limits
5. **Be cautious with proxy_urls**: Only add trusted external domains

### For Custom Component Developers

1. **Always use `move_resource_to_block_cache()`**: Don't access files directly
2. **Add files to temp_files**: Ensure cleanup tracking
3. **Use async methods in preprocessing**: Call `async_move_resource_to_block_cache()` when possible
4. **Preserve defaults in keep_in_cache**: Add default file values to persist them

### Security Guarantees

| Attack Vector | Protection Mechanism |
|--------------|---------------------|
| Directory Traversal | Path normalization + allowed_paths validation |
| SSRF | IP validation + hostname whitelist |
| XSS via File Upload | MIME type checking + CSP headers |
| Symlink Bypass | Symlink resolution in abspath() |
| Path Canonicalization | Absolute path comparison |
| Disk Exhaustion | Optional cleanup with delete_cache |

Sources: [gradio/routes.py:204-255](), [gradio/processing_utils.py:280-318](), [gradio/routes.py:1104-1237]()

---

# Page: Frontend System

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/js/CHANGELOG.md](client/js/CHANGELOG.md)
- [client/js/package.json](client/js/package.json)
- [gradio/CHANGELOG.md](gradio/CHANGELOG.md)
- [gradio/package.json](gradio/package.json)
- [js/_website/CHANGELOG.md](js/_website/CHANGELOG.md)
- [js/_website/package.json](js/_website/package.json)
- [js/app/CHANGELOG.md](js/app/CHANGELOG.md)
- [js/app/package.json](js/app/package.json)
- [js/audio/CHANGELOG.md](js/audio/CHANGELOG.md)
- [js/audio/package.json](js/audio/package.json)
- [js/chatbot/CHANGELOG.md](js/chatbot/CHANGELOG.md)
- [js/chatbot/package.json](js/chatbot/package.json)
- [js/dataframe/CHANGELOG.md](js/dataframe/CHANGELOG.md)
- [js/dataframe/package.json](js/dataframe/package.json)
- [js/gallery/CHANGELOG.md](js/gallery/CHANGELOG.md)
- [js/gallery/package.json](js/gallery/package.json)
- [js/image/CHANGELOG.md](js/image/CHANGELOG.md)
- [js/image/package.json](js/image/package.json)
- [js/markdown/package.json](js/markdown/package.json)
- [js/preview/CHANGELOG.md](js/preview/CHANGELOG.md)
- [js/preview/package.json](js/preview/package.json)
- [js/video/CHANGELOG.md](js/video/CHANGELOG.md)
- [js/video/package.json](js/video/package.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Gradio frontend is a JavaScript/TypeScript application built with Svelte 5 and SvelteKit, organized as a pnpm workspace monorepo at the repository root. The system consists of a main SvelteKit application (`@self/app` in `js/app/`), 40+ component packages (`@gradio/*` in `js/*/`), a JavaScript client library (`@gradio/client` in `client/js/`), and supporting infrastructure for theming, i18n, and build processes. The frontend communicates with the Python backend via HTTP APIs and Server-Sent Events (SSE) to render interactive machine learning interfaces.

For details on Python-side component implementations, see page 2.3. For the JavaScript client library API, see page 4.2. For component development guidelines, see page 3.4.
</thinking>

Sources: [package.json:1-5](), [pnpm-lock.yaml:1-12](), [js/app/package.json:1-5](), [client/js/package.json:1-6]()

## Frontend Architecture Overview

The Gradio frontend is organized as a pnpm workspace monorepo containing multiple interconnected packages. The architecture separates concerns between the main application, reusable component packages, shared utilities, and the client library.

### High-Level Frontend Architecture

```mermaid
graph TB
    subgraph "Main Application"
        App["@self/app<br/>SvelteKit application<br/>js/app/"]
        Build["@self/build<br/>Build utilities<br/>js/build/"]
    end
    
    subgraph "Component Packages"
        Accordion["@gradio/accordion"]
        Audio["@gradio/audio"]
        Chatbot["@gradio/chatbot"]
        Dataframe["@gradio/dataframe"]
        Image["@gradio/image"]
        Video["@gradio/video"]
        More["40+ other components..."]
    end
    
    subgraph "Shared Utilities"
        Client["@gradio/client<br/>API client library<br/>client/js/"]
        Core["@gradio/core<br/>Core components<br/>js/core/"]
        Theme["@gradio/theme<br/>CSS theming<br/>js/theme/"]
        Utils["@gradio/utils<br/>Shared utilities<br/>js/utils/"]
        Atoms["@gradio/atoms<br/>Base UI primitives<br/>js/atoms/"]
        Icons["@gradio/icons<br/>Icon components<br/>js/icons/"]
    end
    
    subgraph "Supporting Packages"
        Upload["@gradio/upload<br/>File upload handling"]
        StatusTracker["@gradio/statustracker<br/>Progress tracking"]
        MarkdownCode["@gradio/markdown-code<br/>Code highlighting"]
    end
    
    subgraph "Development Tools"
        Preview["@gradio/preview<br/>Component preview<br/>js/preview/"]
        Storybook["Storybook<br/>Component development"]
    end
    
    App --> Core
    App --> Client
    App --> Theme
    
    Core --> Accordion
    Core --> Audio
    Core --> Chatbot
    Core --> Dataframe
    Core --> Image
    Core --> Video
    Core --> More
    
    Accordion --> Atoms
    Audio --> Atoms
    Chatbot --> Atoms
    Dataframe --> Atoms
    
    Chatbot --> Upload
    Chatbot --> StatusTracker
    Dataframe --> Upload
    Audio --> Upload
    
    Chatbot --> MarkdownCode
    
    Atoms --> Icons
    Atoms --> Utils
    
    Client --> Utils
    
    Preview --> Accordion
    Preview --> Audio
    Preview --> Chatbot
    
    Storybook --> Accordion
    Storybook --> Audio
    Storybook --> Chatbot
```

Sources: [package.json:1-175](), [pnpm-lock.yaml:1-100](), [js/app/package.json:1-35]()

### Package Organization

The monorepo contains several types of packages, each serving a specific purpose:

| Package Type | Location | Purpose | Key Packages |
|--------------|----------|---------|--------------|
| **Main App** | `js/app/` | SvelteKit application that renders Gradio UIs | `@self/app` |
| **Component Packages** | `js/*/` | Individual component implementations | `@gradio/chatbot`, `@gradio/dataframe`, `@gradio/image`, etc. |
| **Core Infrastructure** | `js/core/`, `js/client/` | Core rendering logic and API client | `@gradio/core`, `@gradio/client` |
| **Shared UI** | `js/atoms/`, `js/icons/` | Reusable UI primitives and icons | `@gradio/atoms`, `@gradio/icons` |
| **Utilities** | `js/utils/`, `js/theme/` | Shared utilities and theming | `@gradio/utils`, `@gradio/theme` |
| **Build Tools** | `js/build/`, `js/preview/` | Build and development utilities | `@self/build`, `@gradio/preview` |
| **Website** | `js/_website/` | Documentation website | `website` |

Sources: [pnpm-lock.yaml:11-426](), [package.json:93-169]()

### Technology Stack

The frontend uses modern JavaScript technologies with specific version requirements:

| Technology | Version | Purpose | Configuration |
|------------|---------|---------|---------------|
| **Svelte** | ^5.43.4 | Component framework | [package.json:79]() |
| **SvelteKit** | ^2.48.3 | Application framework with SSR | [js/app/package.json:16]() |
| **TypeScript** | ^5.9.3 | Type safety | [package.json:86]() |
| **Vite** | ^7.1.9 | Build tool and dev server | [package.json:88]() |
| **pnpm** | 10.17.0 | Monorepo package manager | [package.json:169]() |
| **Vitest** | ^3.2.4 | Unit testing | [package.json:90]() |
| **Playwright** | ^1.56.0 | E2E testing | [package.json:38]() |
| **Storybook** | ^10.1.11 | Component development | [package.json:162]() |
| **PostCSS** | 8.5.6 | CSS processing | [package.json:70]() |
| **Tailwind CSS** | ^4.1.14 | Utility-first CSS | [package.json:84]() |

**Node.js Requirements:**
- Node.js >= 24.0.0 (specified in [package.json:166]())
- pnpm ^10 (specified in [package.json:167]())

Sources: [package.json:34-90](), [package.json:165-169](), [js/app/package.json:14-23]()

## Main Application (@self/app)

The `@self/app` package is the core SvelteKit application that orchestrates all Gradio UI rendering. It receives configuration from the Python backend and dynamically renders the appropriate components.

### Application Structure

```mermaid
graph TB
    subgraph "SvelteKit Application"
        Routes["Routes<br/>+page.svelte<br/>+layout.svelte"]
        Blocks["Blocks.svelte<br/>js/core/src/Blocks.svelte"]
        Login["Login.svelte<br/>js/core/src/Login.svelte"]
    end
    
    subgraph "Core Functionality"
        Core["@gradio/core<br/>Component orchestration"]
        Client["@gradio/client<br/>API communication"]
        Theme["@gradio/theme<br/>CSS theming"]
    end
    
    subgraph "Build Output"
        AdapterNode["@sveltejs/adapter-node<br/>Node.js server"]
        StaticAssets["Static assets<br/>CSS, JS bundles"]
        ServerBuild["Server-side build<br/>SSR support"]
    end
    
    Routes --> Blocks
    Routes --> Login
    Blocks --> Core
    Blocks --> Client
    Blocks --> Theme
    
    Core --> AdapterNode
    Theme --> StaticAssets
    Blocks --> ServerBuild
```

### Application Entry Points

The main application at `js/app/` provides several key files:

| File | Location | Purpose |
|------|----------|---------|
| `package.json` | `js/app/package.json` | Package configuration with dependencies: `@gradio/client`, `@gradio/core`, `@gradio/theme` |
| `vite.config.ts` | `js/app/vite.config.ts` | Vite build configuration for SvelteKit |
| `svelte.config.js` | `js/app/svelte.config.js` | SvelteKit configuration with `@sveltejs/adapter-node` for Node.js deployment |
| `+page.svelte` | `js/app/src/routes/+page.svelte` | Main route component |
| `+layout.svelte` | `js/app/src/routes/+layout.svelte` | Layout wrapper |
| `after_build.js` | `js/app/after_build.js` | Post-build processing script |
| `cleanup_build.js` | `js/app/cleanup_build.js` | Build cleanup script |

**Build Scripts:**
- `dev`: `vite dev` - Development server with hot module reload
- `build`: `vite build && node after_build.js && node cleanup_build.js` - Production build with post-processing
- `preview`: `vite preview` - Preview production build

Sources: [js/app/package.json:1-35](), [js/app/CHANGELOG.md:1-20]()

### Build Process

The application build process transforms Svelte components into production-ready assets:

**Build Process Flow:**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant PNPM as "pnpm (monorepo manager)"
    participant Vite as "Vite 7.2.2"
    participant SvelteKit as "SvelteKit 2.49.0"
    participant Adapter as "@sveltejs/adapter-node"
    participant Output as "build/ directory"
    
    Dev->>PNPM: "pnpm dev"
    PNPM->>Vite: "Start dev server"
    Vite->>SvelteKit: "Load @self/app"
    SvelteKit->>Vite: "HMR (Hot Module Reload)"
    
    Dev->>PNPM: "pnpm build"
    PNPM->>SvelteKit: "css && vite build"
    SvelteKit->>Adapter: "Generate SSR + client bundles"
    Adapter->>Output: "Node.js server bundle"
    SvelteKit->>Output: "Client JS/CSS bundles"
    PNPM->>Output: "after_build.js post-processing"
    PNPM->>Output: "cleanup_build.js cleanup"
```

**Workspace-Level Build Commands:**

Located in root [package.json:5-28]():

| Command | Script | Purpose |
|---------|--------|---------|
| `dev` | `pnpm css && pnpm --filter @gradio/preview build && ... && pnpm --filter @self/app dev` | Start dev server |
| `css` | `pnpm --filter @gradio/theme generate` | Generate theme CSS |
| `build` | `pnpm css && ... && cross-env NODE_OPTIONS='--max-old-space-size=8192' pnpm --filter @self/app build` | Production build with increased memory |
| `format:write` | `prettier --write ...` | Format all code |
| `test` | `vitest dev --config .config/vitest.config.ts` | Run unit tests |
| `test:browser` | `pnpm --filter @self/spa test:browser` | Run browser tests |

**Component Package Build:**

Located in [package.json:27]():
```
pnpm --filter @gradio/* --filter=!@gradio/client --filter=!@gradio/preview exec svelte-package
```

This uses `@sveltejs/package` to build each component from source to `dist/` directory.

Sources: [js/app/package.json:5-12](), [package.json:5-28](), [pnpm-lock.yaml:45-51]()

## Component Packages (@gradio/*)

Each Gradio component is implemented as a separate npm package, allowing for independent versioning and development. Component packages follow a consistent structure with both Python and JavaScript implementations.

### Component Package Structure

Each component package typically contains:

```mermaid
graph TD
    ComponentPackage["@gradio/component<br/>js/component/"] --> SourceFiles["Source Files"]
    ComponentPackage --> PackageFiles["Package Files"]
    ComponentPackage --> BuildOutput["Build Output"]
    
    SourceFiles --> IndexSvelte["Index.svelte<br/>Main component"]
    SourceFiles --> ExampleSvelte["Example.svelte<br/>Example display"]
    SourceFiles --> SharedCode["shared/<br/>Shared utilities"]
    SourceFiles --> TypeScript["TypeScript types"]
    
    PackageFiles --> PackageJson["package.json<br/>Dependencies, exports"]
    PackageFiles --> Changelog["CHANGELOG.md<br/>Version history"]
    PackageFiles --> Readme["README.md<br/>Documentation"]
    
    BuildOutput --> DistFolder["dist/<br/>Built Svelte components"]
    BuildOutput --> TypeDefs["Type definitions"]
```

### Component Package Examples

#### @gradio/chatbot

The chatbot component package (version 0.29.1) demonstrates the typical component structure:

| File | Location | Purpose |
|------|----------|---------|
| `Index.svelte` | `js/chatbot/Index.svelte` | Main chatbot component with message rendering, file display, reasoning tags |
| `Example.svelte` | `js/chatbot/Example.svelte` | Example display for component galleries |
| `package.json` | `js/chatbot/package.json` | Package configuration with `main_changeset: true` |
| `CHANGELOG.md` | `js/chatbot/CHANGELOG.md` | Version history (recent: Svelte 5 migration, audio player UI improvements) |

**Key Dependencies** ([js/chatbot/package.json:9-23]()):
- `@gradio/atoms`: Base UI primitives (BlockLabel, Copy, etc.)
- `@gradio/client`: API communication and file handling
- `@gradio/gallery`: Image/video galleries in messages
- `@gradio/plot`: Plot component rendering
- `@gradio/upload`: File upload handling
- `@gradio/markdown-code`: Code syntax highlighting with Prism
- `@gradio/statustracker`: Progress tracking
- `@types/katex`: KaTeX math rendering types
- `@types/prismjs`: Prism syntax highlighting types
- `dequal`: Deep equality checking

**Package Exports** ([js/chatbot/package.json:32-40]()):
```json
{
  ".": {
    "gradio": "./Index.svelte",
    "svelte": "./dist/Index.svelte", 
    "types": "./dist/Index.svelte.d.ts"
  }
}
```

Sources: [js/chatbot/package.json:1-49](), [js/chatbot/CHANGELOG.md:1-70]()

#### @gradio/dataframe

The dataframe component package (version 0.21.2) includes advanced data table functionality:

**Dataframe Package Structure:**

```mermaid
graph TB
    DataframeRoot["@gradio/dataframe<br/>js/dataframe/"] --> SourceFiles["Source Files"]
    DataframeRoot --> BuildOutputs["Build Outputs"]
    DataframeRoot --> InterimPackage["Interim Package"]
    
    SourceFiles --> IndexSvelte["Index.svelte<br/>Main interactive component"]
    SourceFiles --> ExampleSvelte["Example.svelte<br/>Static example display"]
    SourceFiles --> SharedCode["shared/<br/>Table utilities"]
    
    BuildOutputs --> StandaloneDist["dist/standalone/<br/>Standalone build"]
    BuildOutputs --> RegularDist["dist/<br/>Regular build"]
    
    InterimPackage --> InterimPkg["@gradio/dataframe-interim<br/>Svelte 5 migration helper"]
```

**Key Dependencies** ([js/dataframe/package.json:11-25]()):
- `@gradio/atoms`: UI primitives (BlockLabel, StatusBar)
- `@gradio/button`: Button components for actions
- `@gradio/checkbox`: Boolean column editing
- `@gradio/client`: File upload/download
- `@gradio/upload`: CSV file upload
- `@gradio/markdown-code`: Markdown cell rendering
- `d3-dsv`: CSV/TSV parsing and serialization
- `@types/d3-dsv`: TypeScript types for d3-dsv
- `@types/katex`: KaTeX math rendering
- `dequal`: Deep equality for state comparisons

**Export Configuration** ([js/dataframe/package.json:26-38]()):
```json
{
  ".": {
    "gradio": "./Index.svelte",
    "svelte": "./dist/standalone/Index.svelte",
    "types": "./dist/standalone/Index.svelte.d.ts"
  },
  "./example": {
    "gradio": "./Example.svelte",
    "svelte": "./dist/Example.svelte",
    "types": "./dist/Example.svelte.d.ts"
  }
}
```

**Key Features:**
- Inline cell editing with type validation (number, bool, string, markdown, html)
- Column sorting and filtering
- CSV/TSV import/export via d3-dsv
- Standalone build for independent use (note the `standalone/` path in exports)
- Boolean columns with select-all checkbox (added in v0.19.3)
- Edit events for tracking changes

Sources: [js/dataframe/package.json:1-52](), [js/dataframe/CHANGELOG.md:1-150]()

#### @gradio/audio

The audio component (version 0.22.0) provides comprehensive audio recording, playback, and visualization:

**Key Dependencies** ([js/audio/package.json:9-23]()):
- `extendable-media-recorder@9.0.0`: Advanced recording capabilities
- `extendable-media-recorder-wav-encoder@7.0.76`: WAV encoding for recordings
- `wavesurfer.js@7.11.0`: Waveform visualization and editing
- `hls.js@1.5.13`: HTTP Live Streaming (HLS) support for streaming audio
- `svelte-range-slider-pips@4.1.0`: Range slider for audio trimming
- `resize-observer-polyfill@1.5.1`: Responsive waveform sizing
- `@gradio/button`: Play/pause/record buttons
- `@gradio/upload`: Audio file upload

**Export Configuration** ([js/audio/package.json:28-51]()):
```json
{
  ".": {
    "gradio": "./index.ts",
    "svelte": "./dist/index.js",
    "types": "./dist/index.d.ts"
  },
  "./example": {
    "gradio": "./Example.svelte"
  },
  "./shared": {
    "gradio": "./shared/index.ts"
  },
  "./base": {
    "gradio": "./static/StaticAudio.svelte"
  }
}
```

**Recent Features** (from [js/audio/CHANGELOG.md:1-50]()):
- Audio trim functionality (v0.22.0)
- `playback_position` property for read/write of current position (v0.21.0)
- Custom buttons support (v0.22.0)
- Undo functionality (fixed in v0.20.0-dev.2)
- Improved UI in gr.Chatbot (v0.20.0-dev.4)

Sources: [js/audio/package.json:1-61](), [js/audio/CHANGELOG.md:1-100]()

### Component Package Exports

Component packages use a standardized export structure:

```json
{
  "exports": {
    ".": {
      "gradio": "./Index.svelte",
      "svelte": "./dist/Index.svelte",
      "types": "./dist/Index.svelte.d.ts"
    },
    "./example": {
      "gradio": "./Example.svelte",
      "svelte": "./dist/Example.svelte",
      "types": "./dist/Example.svelte.d.ts"
    },
    "./package.json": "./package.json"
  }
}
```

This structure provides:
- **gradio**: Source files for development
- **svelte**: Built distribution files
- **types**: TypeScript type definitions
- **example**: Example display component for galleries

Sources: [js/chatbot/package.json:31-40](), [js/dataframe/package.json:27-39]()

### Component Development Workflow

Components are developed using the preview and Storybook systems:

```mermaid
sequenceDiagram
    participant Dev["Developer"]
    participant Preview["@gradio/preview"]
    participant Storybook["Storybook"]
    participant Component["Component Package"]
    participant Browser["Browser"]
    
    Dev->>Preview: "pnpm --filter @gradio/preview build"
    Preview->>Component: "Build component in isolation"
    Component->>Browser: "Preview component"
    
    Dev->>Storybook: "pnpm storybook"
    Storybook->>Component: "Load component stories"
    Component->>Browser: "Interactive component showcase"
    
    Dev->>Component: "Make changes to .svelte files"
    Component->>Browser: "Hot reload updates"
```

**Development Commands:**
- `pnpm --filter @gradio/component dev`: Development mode with hot reload
- `pnpm --filter @gradio/component build`: Build component package
- `pnpm storybook`: Launch Storybook for component development

Sources: [js/preview/package.json:1-58](), [package.json:21-22]()

## Shared Utilities and Infrastructure

### @gradio/core

The core package provides the fundamental rendering and orchestration logic:

```mermaid
graph TB
    CorePackage["@gradio/core<br/>js/core/"] --> MainComponents["Main Components"]
    CorePackage --> Utilities["Core Utilities"]
    CorePackage --> Types["Type Definitions"]
    
    MainComponents --> BlocksSvelte["Blocks.svelte<br/>Main orchestration component"]
    MainComponents --> LoginSvelte["Login.svelte<br/>Authentication UI"]
    MainComponents --> NavbarStore["navbar_store.ts<br/>Navbar state management"]
    
    Utilities --> ComponentRegistry["Component Registry<br/>Dynamic component loading"]
    Utilities --> StateManagement["State Management<br/>Component state tracking"]
    Utilities --> EventHandling["Event Handling<br/>User interaction processing"]
    
    Types --> ComponentTypes["Component Types"]
    Types --> ConfigTypes["Configuration Types"]
    Types --> EventTypes["Event Types"]
```

**Key Exports:**
```json
{
  "exports": {
    "./blocks": {
      "gradio": "./src/Blocks.svelte",
      "svelte": "./dist/src/Blocks.svelte",
      "types": "./dist/src/Blocks.svelte.d.ts"
    },
    "./login": {
      "gradio": "./src/Login.svelte",
      "svelte": "./dist/src/Login.svelte",
      "types": "./dist/src/Login.svelte.d.ts"
    },
    "./navbar_store": {
      "gradio": "./src/navbar_store.ts",
      "import": "./src/navbar_store.ts",
      "types": "./src/navbar_store.ts"
    }
  }
}
```

Sources: [js/core/package.json:1-106](), [js/core/CHANGELOG.md:1-100]()

### @gradio/atoms

The atoms package provides reusable UI primitives used across components:

```mermaid
graph LR
    AtomsPackage["@gradio/atoms<br/>js/atoms/"] --> BasicElements["Basic Elements"]
    AtomsPackage --> FormElements["Form Elements"]
    AtomsPackage --> LayoutElements["Layout Elements"]
    
    BasicElements --> BlockLabel["BlockLabel<br/>Component labels"]
    BasicElements --> BlockTitle["BlockTitle<br/>Component titles"]
    BasicElements --> Copy["Copy<br/>Copy-to-clipboard"]
    BasicElements --> Empty["Empty<br/>Empty state display"]
    
    FormElements --> Button["Button<br/>Base button component"]
    FormElements --> TextInput["TextInput<br/>Base text input"]
    FormElements --> SelectDropdown["SelectDropdown<br/>Base dropdown"]
    
    LayoutElements --> Loader["Loader<br/>Loading indicators"]
    LayoutElements --> StatusBar["StatusBar<br/>Status display"]
```

**Dependencies:**
- `@gradio/icons`: Icon components
- `@gradio/markdown-code`: Code highlighting
- `@gradio/utils`: Shared utilities

Sources: [pnpm-lock.yaml:627-641]()

### @gradio/client

The client package (version 2.0.2) provides API communication functionality for both Node.js and browser environments:

**@gradio/client Package Structure:**

```mermaid
graph TB
    ClientRoot["@gradio/client<br/>client/js/"] --> SourceCode["src/ (TypeScript)"]
    ClientRoot --> BuildScripts["Build Scripts"]
    ClientRoot --> Outputs["Build Outputs"]
    
    SourceCode --> IndexTs["index.ts<br/>Main exports"]
    SourceCode --> ClientClass["Client class<br/>API connection"]
    SourceCode --> UtilsModule["utils module<br/>Serialization, file handling"]
    
    BuildScripts --> ViteBuild["vite build --ssr<br/>Node.js bundle"]
    BuildScripts --> BrowserBuild["BROWSER_BUILD=true vite build<br/>Browser bundle"]
    BuildScripts --> TypeGen["tsc<br/>Type definitions"]
    
    Outputs --> NodeBundle["dist/index.js<br/>Node.js entry"]
    Outputs --> BrowserBundle["dist/browser.js<br/>Browser entry"]
    Outputs --> TypeDefs["dist/index.d.ts<br/>TypeScript types"]
```

**Package Exports** ([client/js/package.json:9-18]()):
```json
{
  "exports": {
    ".": {
      "gradio": "./src/index.ts",
      "browser": "./dist/browser.js",
      "import": "./dist/index.js",
      "default": "./dist/index.js"
    },
    "./browser.js": "./dist/browser.js"
  }
}
```

**Key Dependencies** ([client/js/package.json:19-25]()):
- `fetch-event-stream@^0.1.5`: SSE (Server-Sent Events) streaming support
- `msw@^2.11.3` (dev): Mock Service Worker for testing
- `typescript@^5.9.3` (dev): TypeScript compiler

**Build Commands** ([client/js/package.json:26-35]()):
- `bundle`: `vite build --ssr` - Build Node.js bundle
- `bundle:browser`: `BROWSER_BUILD=true vite build` - Build browser bundle  
- `generate_types`: `tsc` - Generate TypeScript definitions
- `build`: `pnpm clean && pnpm bundle && pnpm bundle:browser && pnpm generate_types`
- `test`: `pnpm test:client && pnpm test:client:node`
- `test:client`: `vitest run -c vite.config.js` - Browser tests
- `test:client:node`: `TEST_MODE=node vitest run -c vite.config.js` - Node.js tests

**Recent Changes** (from [client/js/CHANGELOG.md:1-30]()):
- v2.0.0: Major version with pass component props as input, renamed show_api
- v2.0.2: Added generic type parameter to `predict()` method
- v2.0.1: Added `x-gradio-user-header` support

Sources: [client/js/package.json:1-47](), [client/js/CHANGELOG.md:1-100]()

### @gradio/theme

The theme package (version 0.6.0) provides CSS theming and styling with support for light/dark modes:

**Theme Package Structure:**

```mermaid
graph TB
    ThemeRoot["@gradio/theme<br/>js/theme/"] --> Generation["Theme Generation"]
    ThemeRoot --> CSSOutput["CSS Output"]
    ThemeRoot --> Configuration["Configuration"]
    
    Generation --> GenerateScript["generate script<br/>Build-time CSS generation"]
    Generation --> PythonGen["scripts/generate_theme.py<br/>Python theme generator"]
    Generation --> PostCSS["PostCSS processing<br/>Custom media queries"]
    
    CSSOutput --> ThemeCSS["theme.css<br/>Generated CSS variables"]
    CSSOutput --> CustomMedia["Custom media queries<br/>Responsive breakpoints"]
    CSSOutput --> Prefixes["Prefixed selectors<br/>Component isolation"]
    
    Configuration --> ColorScheme["Color Scheme<br/>Primary, secondary, neutral"]
    Configuration --> Typography["Typography<br/>Font families, sizes"]
    Configuration --> Spacing["Spacing System<br/>Padding, margins, gaps"]
```

**CSS Processing Pipeline:**

The theme system uses several PostCSS plugins configured in [package.json:23-27]():
- `@csstools/postcss-global-data@^3.1.0`: Global CSS data handling
- `postcss@8.5.6`: CSS transformation
- `postcss-custom-media@^11.0.6`: Custom media query support
- `postcss-nested@^7.0.2`: Nested CSS rules
- `postcss-prefix-selector@^2.1.1`: Selector prefixing for isolation

**Theme Generation Command:**

Located in workspace scripts [package.json:7]():
```
css: "pnpm --filter @gradio/theme generate"
```

This command must run before building the main app to generate the CSS variables used throughout the application.

**Usage in Main App:**

The main app depends on `@gradio/theme` ([js/app/package.json:28]()):
```json
"@gradio/theme": "workspace:^"
```

And imports it for styling the entire application.

Sources: [package.json:7](), [package.json:23-27](), [js/app/package.json:27-28]()

### @gradio/upload

The upload package handles file upload functionality:

```mermaid
graph TB
    UploadPackage["@gradio/upload<br/>js/upload/"] --> UploadFeatures["Upload Features"]
    UploadPackage --> FileHandling["File Handling"]
    UploadPackage --> ProgressTracking["Progress Tracking"]
    
    UploadFeatures --> DragDrop["Drag & Drop<br/>File drop zones"]
    UploadFeatures --> FileSelect["File Selection<br/>File picker dialog"]
    UploadFeatures --> MultipleFiles["Multiple Files<br/>Batch uploads"]
    
    FileHandling --> Validation["File Validation<br/>Type, size checks"]
    FileHandling --> Preview["File Preview<br/>Image/video thumbnails"]
    FileHandling --> Chunking["Chunked Upload<br/>Large file support"]
    
    ProgressTracking --> ProgressBar["Progress Bar<br/>Upload progress"]
    ProgressTracking --> StatusUpdates["Status Updates<br/>Success/error states"]
```

Sources: [js/chatbot/package.json:17-18](), [js/dataframe/package.json:18-19]()

## Component Integration with Blocks System

### Component Registration and Rendering

Components integrate with the Blocks system through a standardized registration process:

```mermaid
graph TD
    UserCode["User creates component"] --> AutoRender{"Auto-render enabled?"}
    AutoRender -->|Yes| RegisterComponent["Register in BlockContext"]
    AutoRender -->|No| PendingComponent["Component created but not rendered"]
    
    RegisterComponent --> BlocksDict["Add to blocks dict with unique ID"]
    BlocksDict --> ConfigGeneration["Include in config generation"]
    
    PendingComponent --> ManualRender["Manual .render() call"]
    ManualRender --> RegisterComponent
```

The registration process assigns each component:
- **Unique ID**: Used for frontend-backend communication
- **Parent context**: Reference to containing Block or BlockContext
- **Render status**: Tracking whether component is active in the interface

Sources: [gradio/blocks.py:206-231](), [gradio/blocks.py:433-460]()

### Event System Integration

Components participate in the Gradio event system by declaring supported events and handling user interactions:

```mermaid
graph LR
    ComponentEvents["Component Events"] --> SupportedEvents["EVENTS class attribute<br/>• click<br/>• change<br/>• submit<br/>• select"]
    ComponentEvents --> EventListeners["Event listener methods<br/>• .click()<br/>• .change()<br/>• .submit()"]
    ComponentEvents --> EventData["Event data classes<br/>• EventData<br/>• SelectData<br/>• UploadData"]
```

Event integration allows components to:
- **Trigger functions**: User interactions invoke Python callbacks
- **Pass data**: Event objects carry component state and user selections
- **Chain reactions**: Component events can trigger other component updates
- **Conditional execution**: Events can depend on component states

Sources: [gradio/events.py:1-100](), [gradio/components/base.py:250-300]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/js/CHANGELOG.md](client/js/CHANGELOG.md)
- [client/js/package.json](client/js/package.json)
- [gradio/CHANGELOG.md](gradio/CHANGELOG.md)
- [gradio/package.json](gradio/package.json)
- [js/_website/CHANGELOG.md](js/_website/CHANGELOG.md)
- [js/_website/package.json](js/_website/package.json)
- [js/app/CHANGELOG.md](js/app/CHANGELOG.md)
- [js/app/package.json](js/app/package.json)
- [js/audio/CHANGELOG.md](js/audio/CHANGELOG.md)
- [js/audio/package.json](js/audio/package.json)
- [js/chatbot/CHANGELOG.md](js/chatbot/CHANGELOG.md)
- [js/chatbot/package.json](js/chatbot/package.json)
- [js/dataframe/CHANGELOG.md](js/dataframe/CHANGELOG.md)
- [js/dataframe/package.json](js/dataframe/package.json)
- [js/gallery/CHANGELOG.md](js/gallery/CHANGELOG.md)
- [js/gallery/package.json](js/gallery/package.json)
- [js/image/CHANGELOG.md](js/image/CHANGELOG.md)
- [js/image/package.json](js/image/package.json)
- [js/markdown/package.json](js/markdown/package.json)
- [js/preview/CHANGELOG.md](js/preview/CHANGELOG.md)
- [js/preview/package.json](js/preview/package.json)
- [js/video/CHANGELOG.md](js/video/CHANGELOG.md)
- [js/video/package.json](js/video/package.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



## Purpose and Scope

This document describes the JavaScript/Svelte frontend architecture of Gradio, including the monorepo structure, build system, package organization, and component development patterns. For information about how components integrate with the Python backend, see [Component System](#2.3). For details on specific component implementations, see [Dataframe Component](#3.2) and [Chatbot Component](#3.3).

## Monorepo Structure

The Gradio frontend is organized as a pnpm workspace monorepo located in the `js/` directory. All frontend packages are managed as workspace dependencies with strict versioning.

```mermaid
graph TB
    root["Root Workspace<br/>(package.json)"]
    
    subgraph "Main Applications"
        app["@self/app<br/>(js/app)"]
        spa["@self/spa<br/>(js/spa)"]
        website["@gradio/website<br/>(js/_website)"]
    end
    
    subgraph "Core Infrastructure"
        client["@gradio/client<br/>(client/js)"]
        core["@gradio/core<br/>(js/core)"]
        theme["@gradio/theme<br/>(js/theme)"]
        build["@self/build<br/>(js/build)"]
    end
    
    subgraph "UI Components"
        chatbot["@gradio/chatbot<br/>(js/chatbot)"]
        dataframe["@gradio/dataframe<br/>(js/dataframe)"]
        audio["@gradio/audio<br/>(js/audio)"]
        video["@gradio/video<br/>(js/video)"]
        image["@gradio/image<br/>(js/image)"]
        button["@gradio/button<br/>(js/button)"]
        others["...40+ more components"]
    end
    
    subgraph "Shared Utilities"
        atoms["@gradio/atoms<br/>(js/atoms)"]
        icons["@gradio/icons<br/>(js/icons)"]
        utils["@gradio/utils<br/>(js/utils)"]
        upload["@gradio/upload<br/>(js/upload)"]
        statustracker["@gradio/statustracker<br/>(js/statustracker)"]
    end
    
    root --> app
    root --> spa
    root --> website
    
    app --> core
    app --> client
    app --> theme
    app --> build
    
    core -.imports.-> chatbot
    core -.imports.-> dataframe
    core -.imports.-> audio
    core -.imports.-> others
    
    chatbot --> atoms
    chatbot --> icons
    chatbot --> utils
    chatbot --> upload
    chatbot --> client
    
    dataframe --> atoms
    dataframe --> utils
    dataframe --> upload
    
    atoms --> icons
    atoms --> utils
```

**Sources:** [package.json:1-175](), [pnpm-lock.yaml:1-100]()

The workspace configuration uses `workspace:^` protocol for internal dependencies, ensuring all packages reference the local workspace versions rather than published npm versions.

| Package Type | Count | Purpose |
|-------------|-------|---------|
| Main Applications | 3 | App runtime, SPA mode, documentation site |
| Core Infrastructure | 4 | Client API, app orchestration, theming, build tools |
| UI Components | 40+ | Individual Svelte components (chatbot, dataframe, etc.) |
| Shared Utilities | 10+ | Common UI atoms, icons, utilities |

**Sources:** [pnpm-lock.yaml:12-398](), [package.json:92-163]()

## Main Application Package

The `@self/app` package is the primary application runtime that renders Gradio interfaces. It uses SvelteKit for server-side rendering (SSR) support.

```mermaid
graph LR
    subgraph "App Entry Point"
        app_pkg["@self/app<br/>(js/app/package.json)"]
        vite_config["vite.config.ts"]
        svelte_config["svelte.config.js"]
    end
    
    subgraph "Dependencies"
        gradio_client["@gradio/client"]
        gradio_core["@gradio/core"]
        gradio_theme["@gradio/theme"]
        self_build["@self/build"]
        hf_header["@huggingface/space-header"]
    end
    
    subgraph "Build Output"
        node_build["Node.js Build<br/>(SSR)"]
        static_assets["Static Assets<br/>(CSS, JS)"]
    end
    
    app_pkg --> gradio_client
    app_pkg --> gradio_core
    app_pkg --> gradio_theme
    app_pkg --> self_build
    app_pkg --> hf_header
    
    vite_config --> node_build
    vite_config --> static_assets
```

**Sources:** [js/app/package.json:1-34]()

### Key Scripts

The app package defines several build and development scripts:

- `dev`: Starts development server with CSS preprocessing
- `build`: Production build with cleanup and post-processing
- `preview`: Preview production build

**Sources:** [js/app/package.json:5-12](), [package.json:6-8]()

### SvelteKit Adapter

The application uses `@sveltejs/adapter-node` for SSR deployment, producing a Node.js server that can render Gradio interfaces server-side for improved initial load times.

**Sources:** [js/app/package.json:31]()

## Component Packages

Each Gradio component is published as an independent npm package with a standardized structure. Components follow a dual implementation pattern where the Python backend defines preprocessing/postprocessing logic and the frontend implements the UI.

### Component Package Structure

```mermaid
graph TB
    subgraph "Component Package (e.g., @gradio/chatbot)"
        pkg_json["package.json<br/>version, dependencies"]
        
        subgraph "Source Files"
            index["Index.svelte<br/>Main component"]
            example["Example.svelte<br/>Preview mode"]
            shared["shared/<br/>Utilities"]
        end
        
        subgraph "Exports"
            main_export["Main: ./Index.svelte"]
            example_export["Example: ./Example.svelte"]
            dist_export["Dist: ./dist/*"]
        end
        
        subgraph "Build Output"
            dist_index["dist/Index.svelte<br/>Compiled component"]
            dist_types["dist/Index.svelte.d.ts<br/>TypeScript types"]
        end
    end
    
    pkg_json --> index
    pkg_json --> example
    
    index --> dist_index
    index --> dist_types
    
    main_export -.references.-> index
    example_export -.references.-> example
    dist_export -.references.-> dist_index
```

**Sources:** [js/chatbot/package.json:1-48](), [js/dataframe/package.json:1-51]()

### Package Exports Configuration

Components use conditional exports to support different import contexts:

```json
{
  "exports": {
    ".": {
      "gradio": "./Index.svelte",
      "svelte": "./dist/Index.svelte",
      "types": "./dist/Index.svelte.d.ts"
    },
    "./example": {
      "gradio": "./Example.svelte",
      "svelte": "./dist/Example.svelte"
    }
  }
}
```

The `gradio` export points to source files for development within the monorepo, while `svelte` points to compiled output for external consumers.

**Sources:** [js/chatbot/package.json:32-38](), [js/dataframe/package.json:26-38]()

### Common Component Dependencies

Most components share these dependencies:

| Dependency | Purpose |
|-----------|---------|
| `@gradio/atoms` | Basic UI primitives (buttons, inputs, etc.) |
| `@gradio/client` | API communication with Python backend |
| `@gradio/icons` | Icon library |
| `@gradio/statustracker` | Loading/error states |
| `@gradio/upload` | File upload handling |
| `@gradio/utils` | Shared utilities |
| `svelte` | UI framework (^5.43.4) |

**Sources:** [js/chatbot/package.json:9-22](), [js/audio/package.json:9-22](), [js/dataframe/package.json:11-24]()

### Example: Chatbot Component Dependencies

```mermaid
graph TD
    chatbot["@gradio/chatbot"]
    
    chatbot --> atoms["@gradio/atoms"]
    chatbot --> client["@gradio/client"]
    chatbot --> gallery["@gradio/gallery"]
    chatbot --> icons["@gradio/icons"]
    chatbot --> markdown["@gradio/markdown-code"]
    chatbot --> plot["@gradio/plot"]
    chatbot --> statustracker["@gradio/statustracker"]
    chatbot --> theme["@gradio/theme"]
    chatbot --> upload["@gradio/upload"]
    chatbot --> utils["@gradio/utils"]
    
    chatbot -.devDependencies.-> audio["@gradio/audio"]
    chatbot -.devDependencies.-> image["@gradio/image"]
    chatbot -.devDependencies.-> video["@gradio/video"]
    chatbot -.devDependencies.-> preview["@gradio/preview"]
```

**Sources:** [js/chatbot/package.json:9-29]()

## Build System

The frontend build system uses Vite as the primary bundler with pnpm for package management. Different packages have different build strategies depending on their purpose.

### Build Tools and Configuration

```mermaid
graph TB
    subgraph "Build Tools"
        pnpm["pnpm<br/>Package Manager<br/>v10.17.0"]
        vite["Vite<br/>Bundler<br/>v7.2.2"]
        esbuild["esbuild<br/>Minifier<br/>v0.25.12"]
        svelte_pkg["@sveltejs/package<br/>Svelte Library Builder<br/>v2.5.4"]
    end
    
    subgraph "CSS Processing"
        postcss["PostCSS<br/>v8.5.6"]
        tailwind["Tailwind CSS<br/>v4.1.17"]
        autoprefixer["Autoprefixer<br/>v10.4.22"]
        custom_media["postcss-custom-media"]
        nested["postcss-nested"]
    end
    
    subgraph "Component Build"
        svelte_plugin["@sveltejs/vite-plugin-svelte<br/>v6.2.1"]
        preprocess["svelte-preprocess<br/>v6.0.3"]
    end
    
    pnpm --> vite
    vite --> esbuild
    vite --> svelte_plugin
    vite --> postcss
    
    postcss --> tailwind
    postcss --> autoprefixer
    postcss --> custom_media
    postcss --> nested
    
    svelte_plugin --> preprocess
    
    svelte_pkg -.component packaging.-> svelte_plugin
```

**Sources:** [package.json:34-90](), [pnpm-lock.yaml:73-177]()

### Build Scripts

Root-level build scripts orchestrate the entire monorepo build:

| Script | Purpose |
|--------|---------|
| `build` | Full production build: CSS generation → dataframe build → app build → spa build → preview build |
| `css` | Generate theme CSS via `@gradio/theme` |
| `dev` | Development mode: CSS + preview + dataframe + app dev server |
| `package` | Package components for npm using `svelte-package` |

**Sources:** [package.json:6-8](), [package.json:27]()

### Component Packaging

Components are packaged using `@sveltejs/package` which:
1. Compiles Svelte components to JavaScript
2. Generates TypeScript declarations
3. Preserves the Svelte component structure for consumers
4. Outputs to `dist/` directory

**Sources:** [package.json:45-48](), [package.json:27]()

### Build Output Structure

```mermaid
graph LR
    subgraph "Source (js/component)"
        src_index["Index.svelte"]
        src_example["Example.svelte"]
        src_shared["shared/utils.ts"]
    end
    
    subgraph "Build Process"
        svelte_package["svelte-package"]
        typescript["TypeScript Compiler"]
    end
    
    subgraph "Output (dist/)"
        dist_index["Index.svelte<br/>(compiled)"]
        dist_index_d["Index.svelte.d.ts"]
        dist_example["Example.svelte"]
        dist_example_d["Example.svelte.d.ts"]
        dist_shared["shared/utils.js"]
        dist_shared_d["shared/utils.d.ts"]
    end
    
    src_index --> svelte_package
    src_example --> svelte_package
    src_shared --> svelte_package
    
    svelte_package --> typescript
    
    typescript --> dist_index
    typescript --> dist_index_d
    typescript --> dist_example
    typescript --> dist_example_d
    typescript --> dist_shared
    typescript --> dist_shared_d
```

**Sources:** [js/chatbot/package.json:32-38](), [js/dataframe/package.json:26-38]()

## Svelte 5 Migration

The frontend is undergoing a migration to Svelte 5, as evidenced by recent changesets and dependency updates. This migration impacts all component packages.

### Migration Status

| Aspect | Status | Version |
|--------|--------|---------|
| Svelte Core | Migrated | ^5.43.4 |
| Component Syntax | In Progress | Runes-based reactivity |
| Build Tooling | Updated | vite-plugin-svelte v6.2.1 |

**Sources:** [package.json:79](), [pnpm-lock.yaml:148-150](), [gradio/CHANGELOG.md:56]()

### Key Migration Changes

From recent changelogs, the Svelte 5 migration includes:

1. **Runes-based reactivity**: Components are being updated to use Svelte 5's rune system (`$state`, `$derived`, `$effect`)
2. **Event handling updates**: Changes to how events are dispatched and handled
3. **Component lifecycle**: Updates to lifecycle patterns
4. **Build configuration**: Updated `@sveltejs/vite-plugin-svelte` and `@sveltejs/package`

**Sources:** [gradio/CHANGELOG.md:56](), [js/app/CHANGELOG.md:56](), [js/chatbot/CHANGELOG.md:48-64]()

### Example: Component Changes

The changelog shows components being systematically migrated:

- `@gradio/chatbot` → Migrated with event fixes
- `@gradio/dataframe` → Migrated with boolean column fixes
- `@gradio/audio` → Migrated with error handling updates
- `@gradio/video` → Migrated with subtitle support

**Sources:** [js/chatbot/CHANGELOG.md:60-64](), [js/dataframe/CHANGELOG.md:43-47](), [js/audio/CHANGELOG.md:51-57]()

## Development Workflow

### Local Development

The monorepo provides several development modes:

```mermaid
graph TD
    dev_mode["Development Mode"]
    
    dev_mode --> css_gen["1. Generate CSS<br/>(pnpm css)"]
    css_gen --> preview_build["2. Build Preview<br/>(@gradio/preview)"]
    preview_build --> df_build["3. Build Dataframe<br/>(@gradio/dataframe-interim)"]
    df_build --> app_dev["4. Start App Server<br/>(@self/app dev)"]
    
    app_dev --> hot_reload["Hot Module Reload<br/>(Vite HMR)"]
    app_dev --> component_preview["Component Preview<br/>(@gradio/preview)"]
```

**Sources:** [package.json:6]()

### Testing Infrastructure

The monorepo uses multiple testing frameworks:

| Test Type | Tool | Command |
|-----------|------|---------|
| Unit Tests | Vitest | `pnpm test` |
| Browser Tests | Playwright | `pnpm test:browser` |
| Component Tests | Playwright CT | `pnpm test:ct` |
| Type Checking | svelte-check | `pnpm ts:check` |

**Sources:** [package.json:13-20](), [package.json:25]()

### Code Quality Tools

```mermaid
graph LR
    subgraph "Linting & Formatting"
        eslint["ESLint<br/>v9.39.1"]
        prettier["Prettier<br/>v3.6.2"]
        svelte_check["svelte-check<br/>v4.3.4"]
    end
    
    subgraph "ESLint Plugins"
        ts_eslint["@typescript-eslint"]
        svelte_eslint["eslint-plugin-svelte"]
    end
    
    subgraph "Prettier Plugins"
        prettier_svelte["prettier-plugin-svelte"]
        prettier_css["prettier-plugin-css-order"]
    end
    
    eslint --> ts_eslint
    eslint --> svelte_eslint
    
    prettier --> prettier_svelte
    prettier --> prettier_css
    
    svelte_check -.type checking.-> eslint
```

**Sources:** [package.json:52-87]()

Commands:
- `pnpm format:check` / `pnpm format:write`: Prettier formatting
- `pnpm lint`: ESLint validation
- `pnpm ts:check`: TypeScript type checking

**Sources:** [package.json:9-12]()

### Storybook Integration

The monorepo includes Storybook for component development:

- `@storybook/svelte-vite`: Storybook with Vite and Svelte support
- `@storybook/addon-svelte-csf`: CSF stories in Svelte format
- `@storybook/addon-a11y`: Accessibility testing
- `@storybook/addon-vitest`: Test integration

**Sources:** [package.json:152-157](), [pnpm-lock.yaml:362-394]()

## Client Library Integration

The `@gradio/client` package provides the API layer between the frontend and Python backend.

```mermaid
graph TB
    subgraph "Client Package"
        client_src["src/index.ts"]
        client_browser["browser.js"]
        client_node["index.js"]
    end
    
    subgraph "Build Outputs"
        dist_browser["dist/browser.js<br/>(Browser Bundle)"]
        dist_node["dist/index.js<br/>(Node.js Bundle)"]
        dist_types["dist/*.d.ts<br/>(TypeScript Types)"]
    end
    
    subgraph "Consumers"
        app["@self/app"]
        components["Component Packages"]
        external["External Apps"]
    end
    
    client_src --> dist_browser
    client_src --> dist_node
    client_src --> dist_types
    
    dist_browser --> app
    dist_node --> app
    dist_browser --> components
    dist_node --> external
```

**Sources:** [client/js/package.json:1-46]()

### Export Conditions

The client uses conditional exports for different environments:

```json
{
  "exports": {
    ".": {
      "gradio": "./src/index.ts",
      "browser": "./dist/browser.js",
      "import": "./dist/index.js",
      "default": "./dist/index.js"
    }
  }
}
```

This allows the client to provide browser-optimized bundles vs. Node.js bundles with different feature sets (e.g., file system access).

**Sources:** [client/js/package.json:9-17]()

### Client Build Scripts

- `bundle`: Vite SSR build for Node.js
- `bundle:browser`: Browser-specific build with `BROWSER_BUILD=true`
- `build`: Clean + bundle + types generation

**Sources:** [client/js/package.json:27-31]()

## Theme System

The `@gradio/theme` package provides centralized theming and CSS generation.

```mermaid
graph LR
    subgraph "Theme Package"
        theme_src["Theme Source"]
        css_generator["CSS Generator<br/>(pnpm generate)"]
    end
    
    subgraph "CSS Processing"
        postcss_config["PostCSS Config"]
        custom_media["Custom Media Queries"]
        nested_css["Nested CSS"]
        tailwind_cfg["Tailwind Config"]
    end
    
    subgraph "Output"
        theme_css["Generated CSS"]
        css_vars["CSS Custom Properties"]
    end
    
    theme_src --> css_generator
    css_generator --> postcss_config
    
    postcss_config --> custom_media
    postcss_config --> nested_css
    postcss_config --> tailwind_cfg
    
    custom_media --> theme_css
    nested_css --> theme_css
    tailwind_cfg --> css_vars
```

**Sources:** [package.json:7-8](), [package.json:70-73]()

The theme system uses:
- PostCSS custom media for responsive design
- PostCSS nested for SCSS-like syntax
- Tailwind CSS v4.1 for utility classes
- CSS custom properties for dynamic theming

**Sources:** [package.json:84](), [pnpm-lock.yaml:121-133]()

## Website and Documentation

The `@gradio/website` package builds the Gradio documentation site using SvelteKit with static site generation.

```mermaid
graph TB
    subgraph "Website Package (js/_website)"
        website_src["src/ (SvelteKit routes)"]
        mdsvex["MDsveX<br/>(Markdown processing)"]
        adapter["@sveltejs/adapter-static"]
    end
    
    subgraph "Dependencies"
        docs_components["@gradio/code<br/>@gradio/paramviewer<br/>@gradio/tabs"]
        markdown_tools["prism-svelte<br/>flexsearch"]
    end
    
    subgraph "Build Targets"
        vercel["Vercel<br/>(@sveltejs/adapter-vercel)"]
        static["Static Site<br/>(Cloudflare Pages)"]
    end
    
    website_src --> mdsvex
    mdsvex --> docs_components
    website_src --> markdown_tools
    
    adapter --> static
    vercel -.alternative.-> static
```

**Sources:** [js/_website/package.json:1-43]()

### Documentation Build Process

1. Python guide generation: `python generate_jsons/generate.py`
2. Theme CSS generation: `python ../../scripts/generate_theme.py`
3. Vite build with static adapter
4. Deploy to Cloudflare Pages or Vercel

**Sources:** [js/_website/package.json:6-7]()

The website uses Tailwind CSS v3 (legacy version for stability) and includes:
- Syntax highlighting via Prism.js
- Search via FlexSearch
- Custom Markdown rendering via MDsveX

**Sources:** [js/_website/package.json:13-22](), [js/_website/package.json:28-41]()

---

# Page: Dataframe Component

# Dataframe Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/dataframe_events/run.ipynb](demo/dataframe_events/run.ipynb)
- [demo/dataframe_events/run.py](demo/dataframe_events/run.py)
- [gradio/components/dataframe.py](gradio/components/dataframe.py)
- [gradio/templates.py](gradio/templates.py)
- [js/dataframe/Dataframe.stories.svelte](js/dataframe/Dataframe.stories.svelte)
- [js/dataframe/Index.svelte](js/dataframe/Index.svelte)
- [js/dataframe/shared/BooleanCell.svelte](js/dataframe/shared/BooleanCell.svelte)
- [js/dataframe/shared/EditableCell.svelte](js/dataframe/shared/EditableCell.svelte)
- [js/dataframe/shared/Table.svelte](js/dataframe/shared/Table.svelte)
- [js/dataframe/shared/TableCell.svelte](js/dataframe/shared/TableCell.svelte)
- [js/dataframe/shared/TableHeader.svelte](js/dataframe/shared/TableHeader.svelte)
- [js/dataframe/shared/Toolbar.svelte](js/dataframe/shared/Toolbar.svelte)
- [js/dataframe/shared/context/dataframe_context.ts](js/dataframe/shared/context/dataframe_context.ts)
- [js/dataframe/shared/types.ts](js/dataframe/shared/types.ts)
- [js/dataframe/shared/utils/data_processing.ts](js/dataframe/shared/utils/data_processing.ts)
- [js/dataframe/shared/utils/drag_utils.ts](js/dataframe/shared/utils/drag_utils.ts)
- [js/dataframe/shared/utils/keyboard_utils.ts](js/dataframe/shared/utils/keyboard_utils.ts)
- [js/spa/test/dataframe_events.spec.ts](js/spa/test/dataframe_events.spec.ts)
- [test/components/test_dataframe.py](test/components/test_dataframe.py)

</details>



The Dataframe Component provides an interactive spreadsheet-like interface for displaying and editing tabular data in Gradio applications. It supports various data formats including pandas DataFrames, numpy arrays, polars DataFrames, and Python lists, with rich editing capabilities, sorting, filtering, and advanced user interactions.

For information about other UI components, see [UI Components](#3). For client library usage with dataframes, see [Python Client](#4.1) and [JavaScript Client](#4.2).

## Architecture Overview

The Dataframe Component follows Gradio's standard component architecture with a Python backend and Svelte frontend, enhanced with sophisticated state management for complex user interactions.

### Component Structure

```mermaid
graph TB
    subgraph "Python Backend"
        DataframeClass["Dataframe(Component)"]
        DataframeData["DataframeData(GradioModel)"]
        ProcessMethods["preprocess()<br/>postprocess()<br/>get_cell_data()"]
    end
    
    subgraph "Frontend Core"
        IndexSvelte["Index.svelte"]
        TableSvelte["Table.svelte"]
        DataframeContext["dataframe_context.ts"]
    end
    
    subgraph "UI Components"
        EditableCell["EditableCell.svelte"]
        TableCell["TableCell.svelte"] 
        TableHeader["TableHeader.svelte"]
        BooleanCell["BooleanCell.svelte"]
        CellMenu["CellMenu.svelte"]
        Toolbar["Toolbar.svelte"]
    end
    
    subgraph "Utilities"
        KeyboardUtils["keyboard_utils.ts"]
        DragUtils["drag_utils.ts"]
        SortUtils["sort_utils.ts"]
        FilterUtils["filter_utils.ts"]
        TableUtils["table_utils.ts"]
    end
    
    DataframeClass --> DataframeData
    DataframeClass --> ProcessMethods
    
    IndexSvelte --> TableSvelte
    TableSvelte --> DataframeContext
    DataframeContext --> EditableCell
    DataframeContext --> TableCell
    DataframeContext --> TableHeader
    
    TableSvelte --> Toolbar
    EditableCell --> BooleanCell
    TableCell --> CellMenu
    
    DataframeContext --> KeyboardUtils
    DataframeContext --> DragUtils
    TableSvelte --> SortUtils
    TableSvelte --> FilterUtils
    TableSvelte --> TableUtils
```

**Sources:** [gradio/components/dataframe.py:1-540](), [js/dataframe/Index.svelte:1-122](), [js/dataframe/shared/Table.svelte:1-1244](), [js/dataframe/shared/context/dataframe_context.ts:1-500]()

### Data Flow Architecture

```mermaid
sequenceDiagram
    participant User
    participant TableCell as "TableCell.svelte"
    participant EditableCell as "EditableCell.svelte"
    participant Context as "dataframe_context"
    participant Table as "Table.svelte"
    participant Backend as "Dataframe.preprocess()"
    participant DataModel as "DataframeData"
    
    User->>TableCell: Click cell
    TableCell->>Context: handle_cell_click()
    Context->>Context: set_editing([row, col])
    Context->>EditableCell: render edit mode
    User->>EditableCell: Enter new value
    EditableCell->>Context: handle_cell_blur()
    Context->>Context: save_cell_value()
    Context->>Table: trigger_change()
    Table->>Backend: dispatch("change", payload)
    Backend->>DataModel: DataframeData(headers, data, metadata)
    Backend->>Backend: preprocess(payload)
    Backend-->>Table: Return processed data
    Table->>User: Update VirtualTable display
```

**Sources:** [js/dataframe/shared/TableCell.svelte:105-156](), [js/dataframe/shared/EditableCell.svelte:78-101](), [js/dataframe/shared/context/dataframe_context.ts:420-470](), [js/dataframe/shared/Table.svelte:331-352](), [gradio/components/dataframe.py:235-271]()

## Core Data Processing

### Backend Data Handling

The Python `Dataframe` class serves as the primary interface for data processing and validation:

```mermaid
graph LR
    subgraph "Input Processing"
        InputData["pandas.DataFrame<br/>numpy.array<br/>polars.DataFrame<br/>list[list]<br/>dict"]
        PostProcess["postprocess()"]
        GetCellData["get_cell_data()"]
        GetHeaders["get_headers()"]
    end
    
    subgraph "Data Model"
        DataframeDataModel["DataframeData<br/>headers: list[Any]<br/>data: list[list[Any]]<br/>metadata: dict"]
    end
    
    subgraph "Output Processing"  
        PreProcess["preprocess()"]
        OutputData["pandas.DataFrame<br/>numpy.array<br/>polars.DataFrame<br/>list[list]"]
    end
    
    InputData --> PostProcess
    PostProcess --> GetCellData
    PostProcess --> GetHeaders
    GetCellData --> DataframeDataModel
    GetHeaders --> DataframeDataModel
    DataframeDataModel --> PreProcess
    PreProcess --> OutputData
```

**Sources:** [gradio/components/dataframe.py:414-462](), [gradio/components/dataframe.py:227-263](), [gradio/components/dataframe.py:338-387]()

### Frontend State Management

The frontend uses a sophisticated context-based state management system:

```mermaid
graph TB
    subgraph "DataFrameState"
        ConfigState["config:<br/>editable, pinned_columns<br/>show_search, static_columns"]
        SortState["sort_state:<br/>sort_columns[]<br/>row_order[]<br/>initial_data"]
        FilterState["filter_state:<br/>filter_columns[]<br/>initial_data"]
        UIState["ui_state:<br/>selected_cells[]<br/>editing: [row,col]<br/>active_cell_menu"]
        SearchState["current_search_query"]
    end
    
    subgraph "DataFrameActions"
        SelectionActions["handle_cell_click()<br/>set_selected_cells()<br/>get_range_selection()"]
        EditActions["set_editing()<br/>handle_cell_blur()<br/>trigger_change()"]
        SortActions["handle_sort()<br/>sort_data()<br/>reset_sort_state()"]
        FilterActions["handle_filter()<br/>filter_data()<br/>handle_search()"]
        MenuActions["toggle_cell_menu()<br/>set_active_cell_menu()"]
    end
    
    ConfigState --> SelectionActions
    UIState --> SelectionActions
    UIState --> EditActions
    SortState --> SortActions
    FilterState --> FilterActions
    SearchState --> FilterActions
    UIState --> MenuActions
```

**Sources:** [js/dataframe/shared/context/dataframe_context.ts:19-73](), [js/dataframe/shared/context/dataframe_context.ts:75-172]()

## Key Features and Capabilities

### Data Type Support

The component supports multiple data types with specialized rendering and editing:

| Data Type | Frontend Component | Backend Processing | Special Features |
|-----------|-------------------|-------------------|------------------|
| `str` | `EditableCell` text span | String validation | Text truncation with `max_chars`, wrapping support |
| `number` | `EditableCell` numeric | `cast_value_to_type()` conversion | Numeric formatting and validation |
| `bool` | `BooleanCell` checkbox | Boolean string conversion | Interactive checkbox with `BaseCheckbox` |
| `markdown` | `MarkdownCode` renderer | Markdown processing | LaTeX delimiter support, line breaks control |
| `html` | Raw HTML display via `@html` | HTML sanitization | Direct HTML rendering in cell |
| `image` | Embedded Image component | URL/path handling | Embedded image display with component system |
| `date` | `EditableCell` date | Date parsing and validation | Date format validation |
| `auto` | Dynamic based on data | `set_auto_datatype()` detection | Automatic type inference from pandas/polars |

**Sources:** [js/dataframe/shared/EditableCell.svelte:13-20](), [js/dataframe/shared/BooleanCell.svelte:1-52](), [gradio/components/dataframe.py:79-84](), [gradio/components/dataframe.py:472-553](), [js/dataframe/shared/utils/utils.ts:40]()

### Interactive Features

The component provides extensive user interaction capabilities:

```mermaid
graph LR
    subgraph "Selection Operations"
        CellSelection["handle_cell_click()"]
        RangeSelection["get_range_selection()"]
        MultiSelection["handle_selection()"]
        DragSelection["create_drag_handlers()"]
        RowColSelection["handle_select_row/column()"]
    end
    
    subgraph "Editing Operations"
        InlineEdit["set_editing()"]
        KeyboardEdit["handle_enter_key()"]
        TabNavigation["handle_tab_key()"]
        KeyboardShortcuts["handle_keydown()"]
        CellBlur["handle_cell_blur()"]
    end
    
    subgraph "Data Operations"
        SortColumns["handle_sort()"]
        FilterRows["handle_filter()"]
        SearchData["handle_search()"]
        AddRemoveRows["add_row()/delete_row_at()"]
        AddRemoveCols["add_col()/delete_col_at()"]
        Virtualization["VirtualTable rendering"]
    end
    
    subgraph "Advanced Features"
        PinnedColumns["actual_pinned_columns"]
        StaticColumns["static_columns protection"]
        TextWrapping["wrap text support"]
        RowNumbers["show_row_numbers"]
        Toolbar["Toolbar with copy/search/fullscreen"]
    end
    
    CellSelection --> InlineEdit
    RangeSelection --> KeyboardShortcuts
    MultiSelection --> KeyboardShortcuts
    DragSelection --> KeyboardShortcuts
    InlineEdit --> CellBlur
    SortColumns --> FilterRows
    FilterRows --> SearchData
    Virtualization --> PinnedColumns
```

**Sources:** [js/dataframe/shared/selection_utils.ts:1-200](), [js/dataframe/shared/utils/keyboard_utils.ts:1-300](), [js/dataframe/shared/utils/drag_utils.ts:1-105](), [js/dataframe/shared/VirtualTable.svelte:22](), [js/dataframe/shared/Toolbar.svelte:1-160]()

### Advanced Configuration Options

The component supports extensive customization through constructor parameters:

```mermaid
graph TB
    subgraph "Display Configuration"
        ShowLabel["show_label: bool"]
        MaxHeight["max_height: int|str"]
        ColumnWidths["column_widths: list[str]"]
        ShowRowNumbers["show_row_numbers: bool"]
        WrapText["wrap: bool"]
        LineBreaks["line_breaks: bool"]
        MaxChars["max_chars: int"]
    end
    
    subgraph "Interaction Configuration"
        Interactive["interactive: bool"]
        StaticColumns["static_columns: list[int]"]
        PinnedColumns["pinned_columns: int"]
        RowCount["row_count: tuple[int, str]"]
        ColCount["col_count: tuple[int, str]"]
        Editable["editable derived from interactive"]
    end
    
    subgraph "Feature Configuration"
        ShowSearch["show_search: 'none'|'search'|'filter'"]
        ShowCopyButton["show_copy_button: bool"]
        ShowFullscreen["show_fullscreen_button: bool"]
        LatexDelimiters["latex_delimiters: list[dict]"]
        DataType["datatype: str|list[str]"]
        TypeOutput["type: 'pandas'|'numpy'|'array'|'polars'"]
    end
    
    subgraph "Virtualization & Performance"
        VirtualTable["VirtualTable for large datasets"]
        ActualPinnedColumns["actual_pinned_columns calculation"]
        CellWidthCalculation["set_cell_widths() dynamic sizing"]
        ScrollbarWidth["table_scrollbar_width"]
    end
```

**Sources:** [gradio/components/dataframe.py:63-146](), [js/dataframe/shared/Table.svelte:50-82](), [js/dataframe/shared/VirtualTable.svelte:22](), [js/dataframe/shared/Table.svelte:490-531]()

## Event System and User Interactions

### Event Types and Handlers

The component implements a comprehensive event system for user interactions:

```mermaid
graph LR
    subgraph "User Events"
        ClickEvent["Cell click"]
        KeyEvent["Keyboard input"] 
        DragEvent["Mouse drag"]
        MenuEvent["Context menu"]
        SearchEvent["Search input"]
        HeaderEvent["Header click"]
        BlurEvent["Cell blur"]
    end
    
    subgraph "Event Handlers"
        CellClickHandler["handle_cell_click()"]
        KeyboardHandler["handle_keydown()"]
        DragHandlers["create_drag_handlers()"]
        MenuHandler["toggle_cell_menu()"]
        SearchHandler["handle_search()"]
        HeaderHandler["handle_header_click()"]
        BlurHandler["handle_cell_blur()"]
    end
    
    subgraph "Context State Updates"
        SelectionUpdate["set_selected_cells()"]
        EditingUpdate["set_editing()"]
        DataUpdate["trigger_change()"]
        UIUpdate["set_active_cell_menu()"]
        FilterUpdate["handle_filter()"]
        HeaderUpdate["set_header_edit()"]
        SortUpdate["handle_sort()"]
    end
    
    subgraph "Gradio Dispatches"
        ChangeDispatch["dispatch('change')"]
        InputDispatch["dispatch('input')"]
        SelectDispatch["dispatch('select')"]
        SearchDispatch["dispatch('search')"]
        FullscreenDispatch["dispatch('fullscreen')"]
    end
    
    ClickEvent --> CellClickHandler
    KeyEvent --> KeyboardHandler
    DragEvent --> DragHandlers
    MenuEvent --> MenuHandler
    SearchEvent --> SearchHandler
    HeaderEvent --> HeaderHandler
    BlurEvent --> BlurHandler
    
    CellClickHandler --> SelectionUpdate
    KeyboardHandler --> EditingUpdate
    DragHandlers --> SelectionUpdate
    MenuHandler --> UIUpdate
    SearchHandler --> FilterUpdate
    HeaderHandler --> HeaderUpdate
    BlurHandler --> DataUpdate
    
    DataUpdate --> ChangeDispatch
    EditingUpdate --> InputDispatch
    SelectionUpdate --> SelectDispatch
    FilterUpdate --> SearchDispatch
```

**Sources:** [js/dataframe/shared/context/dataframe_context.ts:420-500](), [js/dataframe/shared/utils/keyboard_utils.ts:30-300](), [js/dataframe/shared/utils/drag_utils.ts:16-105](), [js/dataframe/shared/Table.svelte:161-166]()

### Keyboard Navigation and Shortcuts

The component implements comprehensive keyboard support:

| Key Combination | Action | Handler Function |
|----------------|--------|------------------|
| `Arrow Keys` | Navigate cells | `move_cursor()` in `keyboard_utils.ts` |
| `Arrow Keys` (header selected) | Navigate headers | `handle_header_navigation()` |
| `Enter` | Edit cell / Confirm edit | `handle_enter_key()` |
| `Enter` (on header) | Edit header | `set_header_edit()` |
| `Tab` / `Shift+Tab` | Navigate cells horizontally | `handle_tab_key()` |
| `Delete` / `Backspace` | Clear cell content | `handle_delete_operation()` |
| `Ctrl/Cmd+C` | Copy selection | `copy_table_data()` in `table_utils.ts` |
| `Shift+Click` | Extend selection | `get_range_selection()` |
| `Ctrl/Cmd+Click` | Multi-select | `handle_selection()` |
| `Escape` | Cancel edit / Clear selection | `clear_ui_state()` |
| `ArrowUp` (from row 0) | Select column header | `set_selected_header()` |
| Default printable keys | Start editing mode | `handle_default_key()` |

**Sources:** [js/dataframe/shared/utils/keyboard_utils.ts:48-300](), [js/dataframe/shared/selection_utils.ts:50-200](), [js/dataframe/shared/utils/table_utils.ts:35-60]()

## Integration with Gradio Framework

### Component Registration and Events

The Dataframe component integrates with Gradio's event system through standard component interfaces:

```mermaid
graph TB
    subgraph "Gradio Events"
        ChangeEvent["Events.change"]
        InputEvent["Events.input"] 
        SelectEvent["Events.select"]
    end
    
    subgraph "Component Methods"
        PreprocessMethod["preprocess(payload)"]
        PostprocessMethod["postprocess(value)"]
        ExampleMethod["process_example(value)"]
    end
    
    subgraph "Data Models"
        InputModel["DataframeData"]
        OutputModel["pandas.DataFrame<br/>numpy.array<br/>list[list]"]
    end
    
    ChangeEvent --> PreprocessMethod
    InputEvent --> PreprocessMethod
    SelectEvent --> PostprocessMethod
    
    PreprocessMethod --> InputModel
    PostprocessMethod --> OutputModel
    ExampleMethod --> OutputModel
```

**Sources:** [gradio/components/dataframe.py:58](), [gradio/components/dataframe.py:227-263](), [gradio/components/dataframe.py:515-533]()

### Template Integration

The component provides specialized templates for different use cases:

```mermaid
graph LR
    subgraph "Base Dataframe"
        DataframeComponent["Dataframe(Component)"]
    end
    
    subgraph "Template Components"
        NumpyTemplate["Numpy(Dataframe)<br/>type='numpy'<br/>is_template=True"]
    end
    
    subgraph "Configuration"
        ValidTypes["'pandas'|'numpy'|'array'|'polars'"]
        AutoDatatype["datatype='auto' with set_auto_datatype()"]
        PolarsSupport["_is_polars_available() check"]
    end
    
    DataframeComponent --> NumpyTemplate
    DataframeComponent --> ValidTypes
    DataframeComponent --> AutoDatatype
    DataframeComponent --> PolarsSupport
```

**Sources:** [gradio/templates.py:610-700](), [gradio/components/dataframe.py:166-175](), [gradio/components/dataframe.py:33-43](), [gradio/components/dataframe.py:472-553]()

The Dataframe Component represents one of Gradio's most sophisticated UI components, providing enterprise-grade spreadsheet functionality with extensive customization options and seamless integration with Python data science workflows.

---

# Page: Chatbot Component

# Chatbot Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/itchy-rabbits-yawn.md](.changeset/itchy-rabbits-yawn.md)
- [.changeset/salty-icons-pay.md](.changeset/salty-icons-pay.md)
- [.changeset/swift-cloths-call.md](.changeset/swift-cloths-call.md)
- [gradio/components/chatbot.py](gradio/components/chatbot.py)
- [gradio/components/markdown.py](gradio/components/markdown.py)
- [js/chatbot/Chatbot.stories.svelte](js/chatbot/Chatbot.stories.svelte)
- [js/chatbot/Chatbot.test.ts](js/chatbot/Chatbot.test.ts)
- [js/chatbot/Index.svelte](js/chatbot/Index.svelte)
- [js/chatbot/shared/ButtonPanel.svelte](js/chatbot/shared/ButtonPanel.svelte)
- [js/chatbot/shared/ChatBot.svelte](js/chatbot/shared/ChatBot.svelte)
- [js/chatbot/shared/Message.svelte](js/chatbot/shared/Message.svelte)
- [js/chatbot/shared/MessageContent.svelte](js/chatbot/shared/MessageContent.svelte)
- [js/chatbot/shared/utils.ts](js/chatbot/shared/utils.ts)
- [js/markdown-code/MarkdownCode.svelte](js/markdown-code/MarkdownCode.svelte)
- [js/markdown-code/html-tags.ts](js/markdown-code/html-tags.ts)
- [js/markdown/Index.svelte](js/markdown/Index.svelte)
- [js/markdown/shared/Markdown.svelte](js/markdown/shared/Markdown.svelte)
- [test/components/test_chatbot.py](test/components/test_chatbot.py)

</details>



## Purpose and Scope

This document covers the `gr.Chatbot` component, a conversational interface that displays chat messages in an OpenAI-style format with support for multimodal content, embedded components, markdown rendering, and interactive features like feedback and message editing. The component consists of a Python backend class (`Chatbot`) that handles data processing and a Svelte-based frontend that renders the chat interface.

For information about client-side interaction with chatbots, see [4.1](#4.1) and [4.2](#4.2). For details on the broader component system architecture, see [2.3](#2.3).

---

## Component Architecture Overview

The Chatbot component follows Gradio's dual-implementation pattern with coordinated Python and JavaScript components:

```mermaid
graph TB
    subgraph "Python Backend - gradio/components/chatbot.py"
        ChatbotClass["Chatbot(Component)"]
        DataModels["Data Models<br/>ChatMessage, Message<br/>MetadataDict, OptionDict"]
        Preprocess["preprocess()"]
        Postprocess["postprocess()"]
        ReasoningExtraction["_extract_thinking_blocks()"]
    end
    
    subgraph "JavaScript Frontend - js/chatbot/"
        IndexSvelte["Index.svelte<br/>Wrapper"]
        ChatBotSvelte["ChatBot.svelte<br/>Main Component"]
        MessageSvelte["Message.svelte<br/>Message Renderer"]
        MessageContentSvelte["MessageContent.svelte"]
        ThoughtSvelte["Thought.svelte<br/>Reasoning Display"]
        UtilsTS["utils.ts<br/>Helpers"]
    end
    
    ChatbotClass --> Preprocess
    ChatbotClass --> Postprocess
    ChatbotClass --> ReasoningExtraction
    DataModels --> Preprocess
    DataModels --> Postprocess
    
    IndexSvelte --> ChatBotSvelte
    ChatBotSvelte --> MessageSvelte
    MessageSvelte --> MessageContentSvelte
    MessageSvelte --> ThoughtSvelte
    ChatBotSvelte --> UtilsTS
    
    Postprocess -.JSON.-> IndexSvelte
    Preprocess <-.Events.- ChatBotSvelte
```

**Sources:** [gradio/components/chatbot.py:1-900](), [js/chatbot/Index.svelte:1-159](), [js/chatbot/shared/ChatBot.svelte:1-537]()

---

## Data Models and Message Format

### Message Structure

The Chatbot uses an OpenAI-compatible message format with role-based messages. Each message can contain multiple content items (text, files, or embedded components).

**Python Data Models:**

| Model | Purpose | Key Fields |
|-------|---------|------------|
| `ChatMessage` | User-facing dataclass for creating messages | `content`, `role`, `metadata`, `options` |
| `Message` | Internal validated model | `role`, `content[]`, `metadata`, `options` |
| `MetadataDict` | Thought/reasoning metadata | `title`, `id`, `parent_id`, `log`, `duration`, `status` |
| `OptionDict` | Interactive button options | `value`, `label` |

**Content Types:**

| Type | Python Model | Frontend Type | Use Case |
|------|--------------|---------------|----------|
| Text | `TextMessage` | `"text"` | Plain text with markdown |
| File | `FileMessage` | `"file"` | Uploaded files (images, videos, audio, documents) |
| Component | `ComponentMessage` | `"component"` | Embedded Gradio components |

**Sources:** [gradio/components/chatbot.py:37-147](), [js/chatbot/types.ts]()

### TypeScript Interface (Frontend)

```mermaid
graph LR
    subgraph "Message Types"
        Message["Message<br/>{role, content[], metadata, options}"]
        Text["Text<br/>{type: 'text', text: string}"]
        File["File<br/>{type: 'file', file: FileData}"]
        Component["Component<br/>{type: 'component', component, value, props}"]
    end
    
    Message --> Text
    Message --> File
    Message --> Component
    
    subgraph "Normalised Frontend"
        NormalisedMessage["NormalisedMessage<br/>+ index, role"]
        TextMessage["TextMessage<br/>content: string"]
        ComponentMessage["ComponentMessage<br/>content: ComponentData"]
    end
    
    Text -.normalise_messages.-> TextMessage
    File -.convert_file_message.-> ComponentMessage
    Component -.-> ComponentMessage
    
    TextMessage --> NormalisedMessage
    ComponentMessage --> NormalisedMessage
```

**Sources:** [js/chatbot/shared/utils.ts:165-238]()

---

## Python Backend Implementation

### Chatbot Class

The `Chatbot` class in `gradio/components/chatbot.py` extends the base `Component` class and defines the chatbot's behavior, configuration, and data transformations.

**Key Constructor Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `value` | `list[MessageDict \| Message]` | `None` | Initial messages |
| `editable` | `"user" \| "all" \| None` | `None` | Enable message editing |
| `feedback_options` | `list[str]` | `("Like", "Dislike")` | Feedback button labels |
| `layout` | `"panel" \| "bubble"` | `"bubble"` | Visual layout style |
| `reasoning_tags` | `list[tuple[str, str]]` | `None` | Tags to extract as reasoning blocks |
| `avatar_images` | `tuple[str, str]` | `None` | User and bot avatar paths |
| `allow_tags` | `list[str] \| bool` | `True` | HTML tags to preserve |
| `group_consecutive_messages` | `bool` | `True` | Group same-role messages |

**Sources:** [gradio/components/chatbot.py:229-311]()

### Events

The Chatbot component supports the following events defined in the `EVENTS` list:

```python
EVENTS = [
    Events.change,      # Value changed
    Events.select,      # Message selected
    Events.like,        # Feedback given
    Events.retry,       # Retry button clicked
    Events.undo,        # Undo button clicked
    Events.example_select,  # Example clicked
    Events.option_select,   # Option button clicked
    Events.clear,       # Clear button clicked
    Events.copy,        # Copy button clicked
    Events.edit,        # Message edited
]
```

**Sources:** [gradio/components/chatbot.py:216-227]()

---

## Data Transformation Pipeline

### Postprocessing (Python → Frontend)

The `postprocess()` method transforms Python message objects into a standardized format for the frontend:

```mermaid
graph TB
    Input["Python Input<br/>list[MessageDict | ChatMessage]"]
    
    PostprocessMethod["_postprocess(message)"]
    
    ContentCheck{"Content<br/>Type?"}
    
    String["str → TextMessage"]
    FileData["FileData → FileMessage"]
    Component["GradioComponent<br/>→ ComponentMessage"]
    Dict["dict with 'path'<br/>→ FileMessage"]
    
    ReasoningCheck{"reasoning_tags<br/>enabled?"}
    
    ExtractThinking["_extract_thinking_blocks()<br/>Split text by reasoning tags"]
    
    ThinkingMsg["Message with<br/>metadata={title:'Reasoning'}"]
    ProseMsg["Message with<br/>normal content"]
    
    Output["ChatbotDataMessages<br/>(list[Message])"]
    
    Input --> PostprocessMethod
    PostprocessMethod --> ContentCheck
    
    ContentCheck --> String
    ContentCheck --> FileData
    ContentCheck --> Component
    ContentCheck --> Dict
    
    String --> ReasoningCheck
    FileData --> ReasoningCheck
    Component --> ReasoningCheck
    Dict --> ReasoningCheck
    
    ReasoningCheck -->|Yes| ExtractThinking
    ReasoningCheck -->|No| Output
    
    ExtractThinking --> ThinkingMsg
    ExtractThinking --> ProseMsg
    
    ThinkingMsg --> Output
    ProseMsg --> Output
```

**Key Methods:**

- **`_postprocess_content()`**: Converts individual content items to `TextMessage`, `FileMessage`, or `ComponentMessage` [gradio/components/chatbot.py:482-543]()
- **`_extract_thinking_blocks()`**: Extracts content between reasoning tags (e.g., `<thinking>...</thinking>`) into separate thought messages [gradio/components/chatbot.py:641-690]()

**Sources:** [gradio/components/chatbot.py:544-640](), [gradio/components/chatbot.py:641-690]()

### Preprocessing (Frontend → Python)

The `preprocess()` method converts frontend data back to Python format:

```mermaid
graph LR
    FrontendData["ChatbotDataMessages"]
    PreprocessMethod["preprocess()"]
    
    ContentLoop["For each message.content"]
    
    FileType{"Content<br/>Type?"}
    
    FileMsg["FileMessage<br/>→ FileMessageDict"]
    TextMsg["TextMessage<br/>→ TextMessageDict"]
    ComponentMsg["ComponentMessage<br/>→ ComponentMessageDict<br/>+ instantiate component"]
    
    Output["list[NormalizedMessageDict]"]
    
    FrontendData --> PreprocessMethod
    PreprocessMethod --> ContentLoop
    ContentLoop --> FileType
    
    FileType --> FileMsg
    FileType --> TextMsg
    FileType --> ComponentMsg
    
    FileMsg --> Output
    TextMsg --> Output
    ComponentMsg --> Output
```

**Component Instantiation:**

When preprocessing a `ComponentMessage`, the method:
1. Imports the component class using `import_component_and_data()` [gradio/components/chatbot.py:188-201]()
2. Instantiates the component with the stored constructor args
3. Calls the component's `preprocess()` method on the value
4. Stores the instantiated component in the message dict

**Sources:** [gradio/components/chatbot.py:442-464](), [gradio/components/chatbot.py:406-441]()

---

## Frontend Architecture

### Component Hierarchy

```mermaid
graph TB
    Index["Index.svelte<br/>Gradio integration wrapper"]
    
    Block["Block<br/>Layout container"]
    StatusTracker["StatusTracker<br/>Loading states"]
    ChatBot["ChatBot.svelte<br/>Main chat UI"]
    
    Examples["Examples.svelte<br/>Example messages"]
    MessageWrap["Message groups loop<br/>(groupedMessages)"]
    Message["Message.svelte<br/>Per-message renderer"]
    Pending["Pending.svelte<br/>Loading indicator"]
    ButtonPanel["ButtonPanel.svelte<br/>Action buttons"]
    
    MessageContent["MessageContent.svelte<br/>Content renderer"]
    Thought["Thought.svelte<br/>Reasoning/thought display"]
    Component["Component.svelte<br/>Embedded component wrapper"]
    Markdown["MarkdownCode<br/>Markdown renderer"]
    
    Index --> Block
    Index --> StatusTracker
    Index --> ChatBot
    
    ChatBot --> Examples
    ChatBot --> MessageWrap
    ChatBot --> Pending
    
    MessageWrap --> Message
    Message --> ButtonPanel
    Message --> MessageContent
    Message --> Thought
    
    MessageContent --> Markdown
    MessageContent --> Component
    Thought --> Markdown
```

**Sources:** [js/chatbot/Index.svelte:1-159](), [js/chatbot/shared/ChatBot.svelte:1-537](), [js/chatbot/shared/Message.svelte:1-652]()

### ChatBot.svelte Main Component

The `ChatBot.svelte` component manages the overall chat interface state and rendering:

**Key Responsibilities:**
- **Message grouping**: Groups consecutive messages from the same role using `group_messages()` [js/chatbot/shared/utils.ts:260-295]()
- **Component loading**: Dynamically loads embedded component implementations [js/chatbot/shared/ChatBot.svelte:52-62]()
- **Autoscroll**: Manages scroll-to-bottom behavior [js/chatbot/shared/ChatBot.svelte:127-174]()
- **Event dispatching**: Handles user interactions (like, retry, undo, edit, etc.) [js/chatbot/shared/ChatBot.svelte:112-125]()

**State Management:**

```mermaid
graph LR
    Value["value<br/>(NormalisedMessage[])"]
    GroupMessages["group_messages()"]
    GroupedMessages["groupedMessages<br/>(NormalisedMessage[][])"]
    
    Components["_components<br/>(Record<string, Component>)"]
    LoadComponents["load_components()"]
    GetComponents["get_components_from_messages()"]
    
    Value --> GroupMessages
    GroupMessages --> GroupedMessages
    
    Value --> GetComponents
    GetComponents --> LoadComponents
    LoadComponents --> Components
    
    GroupedMessages -.render.-> MessageLoop["each groupedMessages"]
    Components -.provide.-> MessageLoop
```

**Sources:** [js/chatbot/shared/ChatBot.svelte:182-184](), [js/chatbot/shared/utils.ts:297-312](), [js/chatbot/shared/utils.ts:314-325]()

---

## Message Rendering

### Message.svelte

The `Message.svelte` component renders a single message or group of consecutive messages:

**Layout Modes:**

| Mode | CSS Class | Alignment | Use Case |
|------|-----------|-----------|----------|
| `"bubble"` | `.bubble` | User right, Bot left | Chat-style bubbles |
| `"panel"` | `.panel` | Full width panels | Document-style layout |

**Avatar Rendering:**

If `avatar_images` is provided, avatars are displayed in `.avatar-container` elements:
- User avatar: Right side of user messages
- Bot avatar: Left side of bot messages

**Sources:** [js/chatbot/shared/Message.svelte:155-275](), [js/chatbot/shared/Message.svelte:277-651]()

### Message Content Rendering

The `MessageContent.svelte` component handles different content types:

```mermaid
graph TB
    MessageContent["MessageContent.svelte"]
    
    TypeCheck{"message.type"}
    
    TextBranch["type === 'text'"]
    ComponentBranch["type === 'component'"]
    
    Markdown["MarkdownCode component<br/>Render markdown, latex, code"]
    
    ComponentCheck{"component in<br/>_components?"}
    
    ComponentWrapper["Component.svelte<br/>Wrapper for Gradio component"]
    FileDisplay["File link display<br/>(for component === 'file')"]
    
    MessageContent --> TypeCheck
    TypeCheck --> TextBranch
    TypeCheck --> ComponentBranch
    
    TextBranch --> Markdown
    ComponentBranch --> ComponentCheck
    
    ComponentCheck -->|Yes| ComponentWrapper
    ComponentCheck -->|No, file| FileDisplay
```

**Text Rendering:**
- Uses `MarkdownCode` from `@gradio/markdown-code` package
- Supports LaTeX delimiters, HTML sanitization, line breaks
- Processes markdown if `render_markdown` is enabled

**Component Rendering:**
- For embedded components, uses `Component.svelte` wrapper
- For file components, displays file icon and download link
- Dynamically imports component implementations

**Sources:** [js/chatbot/shared/MessageContent.svelte:1-143]()

### Thought (Reasoning) Display

When a message has `metadata.title`, it's rendered as a collapsible thought/reasoning block by `Thought.svelte`:

**Metadata Fields:**
- `title`: Display title for the thought accordion
- `id`, `parent_id`: For nested thoughts (hierarchical structure)
- `log`: Additional log message
- `duration`: Time taken (displayed in parentheses)
- `status`: `"pending"` (shows spinner, open) or `"done"` (closed by default)

**Sources:** [js/chatbot/shared/Thought.svelte](), [gradio/components/chatbot.py:37-57]()

---

## Interactive Features

### Button Panel System

The `ButtonPanel.svelte` component provides action buttons for messages:

```mermaid
graph LR
    ButtonPanel["ButtonPanel.svelte"]
    
    LikeDislike["LikeDislike.svelte<br/>Feedback buttons"]
    Copy["Copy.svelte<br/>Copy message"]
    Download["Download button<br/>For files"]
    Share["ShareButton<br/>Upload to HF"]
    
    Retry["Retry button<br/>show_retry"]
    Undo["Undo button<br/>show_undo"]
    Edit["Edit button<br/>show_edit"]
    
    ButtonPanel --> LikeDislike
    ButtonPanel --> Copy
    ButtonPanel --> Download
    ButtonPanel --> Share
    ButtonPanel --> Retry
    ButtonPanel --> Undo
    ButtonPanel --> Edit
```

**Button Visibility Conditions:**

| Button | Condition | Event Dispatched |
|--------|-----------|------------------|
| Like/Dislike | `likeable && show_like` | `"like"` with `LikeData` |
| Copy | `show_copy_button && is_all_text(message)` | `"copy"` with `CopyData` |
| Download | `show_download_button && file?.url` | (Native download) |
| Share | `show_share_button && file` | `"share"` |
| Retry | `show_retry && is_last_bot_message()` | `"retry"` |
| Undo | `show_undo && is_last_bot_message()` | `"undo"` |
| Edit | `show_edit` (user messages or all) | `"edit"` |

**Sources:** [js/chatbot/shared/ButtonPanel.svelte:1-170](), [js/chatbot/shared/utils.ts:246-258]()

### Edit Mode

When the edit button is clicked:

1. `edit_index` is set to the message index [js/chatbot/shared/ChatBot.svelte:101-102]()
2. Message content is copied to `edit_messages` array [js/chatbot/shared/ChatBot.svelte:205]()
3. `Message.svelte` renders a `textarea` instead of content [js/chatbot/shared/Message.svelte:184-192]()
4. Submit/Cancel buttons replace normal button panel [js/chatbot/shared/ButtonPanel.svelte:49-61]()
5. On submit, `"edit"` event is dispatched with `EditData` [js/chatbot/shared/ChatBot.svelte:208-215]()

**Sources:** [js/chatbot/shared/ChatBot.svelte:186-237](), [js/chatbot/shared/Message.svelte:48-66]()

---

## Reasoning Tags Feature

The `reasoning_tags` parameter enables automatic extraction of reasoning/thinking content from assistant messages:

### Python-Side Extraction

```mermaid
graph TB
    Input["Assistant message content:<br/>'<thinking>Analyzing...</thinking><br/>Here is my answer.'"]
    
    PostProcess["_postprocess()"]
    
    ExtractCheck{"reasoning_tags<br/>enabled?"}
    
    ExtractThinking["_extract_thinking_blocks()<br/>with tags=[('<thinking>', '</thinking>')]"]
    
    Regex["Regex pattern:<br/>'(<thinking>)(.*?)(?:</thinking>|$)'"]
    
    IterateMatches["For each match"]
    
    ProseSegment["Prose before match<br/>→ Message(content=[TextMessage])<br/>metadata=None"]
    
    ThinkingSegment["Thinking content<br/>→ Message(content=[TextMessage])<br/>metadata={title:'Reasoning', status}"]
    
    StatusCheck{"Match has<br/>close tag?"}
    
    StatusDone["status='done'"]
    StatusPending["status='pending'<br/>(streaming incomplete)"]
    
    Output["list[Message]<br/>Alternating prose/thinking"]
    
    Input --> PostProcess
    PostProcess --> ExtractCheck
    ExtractCheck -->|Yes| ExtractThinking
    ExtractCheck -->|No| Output
    
    ExtractThinking --> Regex
    Regex --> IterateMatches
    
    IterateMatches --> ProseSegment
    IterateMatches --> ThinkingSegment
    
    ThinkingSegment --> StatusCheck
    StatusCheck -->|Yes| StatusDone
    StatusCheck -->|No| StatusPending
    
    ProseSegment --> Output
    StatusDone --> Output
    StatusPending --> Output
```

**Key Implementation Details:**

- Regex pattern supports multiple tag types (e.g., `<thinking>`, `<reasoning>`) [gradio/components/chatbot.py:656-663]()
- Unclosed tags (streaming case) are marked `status="pending"` [gradio/components/chatbot.py:673-688]()
- Order of prose and thinking blocks is preserved [gradio/components/chatbot.py:665-672]()
- Non-text content (files, components) is appended to the final message [gradio/components/chatbot.py:621-629]()

**Sources:** [gradio/components/chatbot.py:641-690](), [test/components/test_chatbot.py:124-362]()

### Frontend Display

When messages have `metadata.title`, they're rendered by `Thought.svelte` as collapsible accordions with:
- Title and optional log/duration in header
- Spinner icon if `status="pending"`
- Nested thoughts if `parent_id` is set
- Markdown-rendered content

**Sources:** [js/chatbot/shared/Thought.svelte]()

---

## Embedded Components

The Chatbot supports embedding other Gradio components within messages:

### Component Message Structure

```python
{
    "type": "component",
    "component": "image",  # Component name (lowercase)
    "value": {...},  # Component-specific value
    "constructor_args": {"label": "Photo"},  # Constructor parameters
    "props": {...}  # Serialized config from get_config()
}
```

### Processing Flow

```mermaid
sequenceDiagram
    participant User as User Function
    participant Chatbot as Chatbot.postprocess()
    participant ComponentClass as GradioComponent
    participant Frontend as Component.svelte
    
    User->>Chatbot: return [{"content": gr.Image(...)}]
    Chatbot->>ComponentClass: Unrender component
    Chatbot->>ComponentClass: component.get_config()
    ComponentClass-->>Chatbot: Config dict with value
    Chatbot->>Chatbot: Create ComponentMessage
    Chatbot-->>Frontend: Send ComponentMessage
    
    Frontend->>Frontend: load_component(component_name, variant)
    Frontend->>Frontend: Dynamic import component
    Frontend->>Frontend: Render in Component.svelte wrapper
```

**Component Import:**

The frontend dynamically loads component implementations:
```typescript
const comp = await load_component(component_name, variant);
_components[component_name] = comp.default;
```

For embedded components in chatbot, the variant is typically `"base"` (except `"dataframe"` which uses `"component"`) [js/chatbot/shared/utils.ts:306]()

**Sources:** [gradio/components/chatbot.py:502-523](), [js/chatbot/shared/utils.ts:297-312](), [js/chatbot/shared/Component.svelte]()

---

## Message Grouping and Display

### Consecutive Message Grouping

The `group_consecutive_messages` parameter controls whether consecutive messages from the same role are displayed together:

```mermaid
graph TB
    Messages["Messages:<br/>[user1, bot1, bot2, user2]"]
    
    GroupCheck{"group_consecutive<br/>_messages?"}
    
    GroupTrue["group_messages(messages, true)"]
    GroupFalse["group_messages(messages, false)"]
    
    GroupedTrue["Grouped:<br/>[[user1], [bot1, bot2], [user2]]"]
    GroupedFalse["Grouped:<br/>[[user1], [bot1], [bot2], [user2]]"]
    
    RenderTrue["Render 3 message-row divs<br/>Second contains 2 messages"]
    RenderFalse["Render 4 message-row divs<br/>Each contains 1 message"]
    
    Messages --> GroupCheck
    GroupCheck -->|True| GroupTrue
    GroupCheck -->|False| GroupFalse
    
    GroupTrue --> GroupedTrue
    GroupFalse --> GroupedFalse
    
    GroupedTrue --> RenderTrue
    GroupedFalse --> RenderFalse
```

**Algorithm:**

```typescript
function group_messages(
    messages: NormalisedMessage[],
    display_consecutive_in_same_bubble: boolean
): NormalisedMessage[][] {
    if (!display_consecutive_in_same_bubble) {
        return messages.map(m => [m]);  // Each message in own group
    }
    
    // Group consecutive messages with same role
    const groups = [];
    let currentGroup = [];
    let currentRole = null;
    
    for (const message of messages) {
        if (message.role === currentRole) {
            currentGroup.push(message);
        } else {
            if (currentGroup.length > 0) groups.push(currentGroup);
            currentGroup = [message];
            currentRole = message.role;
        }
    }
    if (currentGroup.length > 0) groups.push(currentGroup);
    return groups;
}
```

**Sources:** [js/chatbot/shared/utils.ts:260-295](), [js/chatbot/Chatbot.test.ts:262-295]()

---

## Markdown and LaTeX Rendering

### Markdown Processing

Text messages are rendered using `MarkdownCode` from `@gradio/markdown-code`:

**Processing Pipeline:**

```mermaid
graph LR
    RawText["Raw message text"]
    
    LatexExtract["Extract LaTeX blocks<br/>(preserve delimiters)"]
    MarkdownParse["marked.parse()<br/>Convert to HTML"]
    LatexRestore["Restore LaTeX blocks"]
    TagEscape["escapeTags()<br/>Escape custom tags"]
    Sanitize["sanitize()<br/>HTML sanitization"]
    KaTeX["KaTeX render<br/>(client-side)"]
    
    RawText --> LatexExtract
    LatexExtract --> MarkdownParse
    MarkdownParse --> LatexRestore
    LatexRestore --> TagEscape
    TagEscape --> Sanitize
    Sanitize --> KaTeX
```

**LaTeX Delimiters:**

Default delimiters: `[{ left: "$$", right: "$$", display: true }]`

Custom delimiters can be specified in the constructor:
```python
gr.Chatbot(latex_delimiters=[
    {"left": "$", "right": "$", "display": False},
    {"left": "$$", "right": "$$", "display": True}
])
```

**Sources:** [js/markdown-code/MarkdownCode.svelte:103-136](), [js/markdown-code/MarkdownCode.svelte:138-178](), [gradio/components/chatbot.py:320-322]()

### Custom Tag Preservation

The `allow_tags` parameter preserves custom HTML tags from sanitization:

```typescript
if (allow_tags === true) {
    // Preserve all non-standard HTML tags
    const tagRegex = /<\/?([a-zA-Z][a-zA-Z0-9-]*)([\s>])/g;
    content = content.replace(tagRegex, (match, tagName) => {
        if (!standardHtmlAndSvgTags.includes(tagName.toLowerCase())) {
            return match.replace(/</g, "&lt;").replace(/>/g, "&gt;");
        }
        return match;
    });
} else if (Array.isArray(allow_tags)) {
    // Preserve specific tags
    for (const tag of allow_tags) {
        // Escape opening and closing tags
    }
}
```

**Sources:** [js/markdown-code/MarkdownCode.svelte:67-101](), [js/markdown-code/html-tags.ts:206-209]()

---

## File Handling

### File Message Creation

Files are automatically converted to component messages based on MIME type:

| MIME Type | Component | Value Format |
|-----------|-----------|--------------|
| `audio/*` | `"audio"` | `FileData` |
| `video/*` | `"video"` | `FileData` |
| `image/*` | `"image"` | `FileData` |
| `.glb`, `.gltf`, `.obj`, etc. | `"model3d"` | `FileData` |
| Other | `"file"` | `FileData[]` (array) |

**MIME Type Detection:**

```typescript
function get_component_for_mime_type(
    mime_type: string | null | undefined,
    file?: { path?: string }
): string {
    if (!mime_type) {
        // Check file extension for 3D models
        const path = file?.path?.toLowerCase();
        if (path?.endsWith(".glb") || path?.endsWith(".obj") /* ... */) {
            return "model3d";
        }
        return "file";
    }
    
    if (mime_type.includes("audio")) return "audio";
    if (mime_type.includes("video")) return "video";
    if (mime_type.includes("image")) return "image";
    return "file";
}
```

**Sources:** [js/chatbot/shared/utils.ts:117-143](), [js/chatbot/shared/utils.ts:145-163](), [gradio/components/chatbot.py:473-480]()

### File Display

Files are rendered differently based on the component type:
- **Media components** (audio, video, image): Rendered as embedded components
- **Generic files**: Displayed as file links with icon and extension badge [js/chatbot/shared/MessageContent.svelte:62-92]()

**Sources:** [js/chatbot/shared/MessageContent.svelte:46-92]()

---

## Event Flow and Interaction

### User Action → Event Dispatch

```mermaid
sequenceDiagram
    participant User
    participant ButtonPanel
    participant Message
    participant ChatBot
    participant Index
    participant Backend
    
    User->>ButtonPanel: Click like button
    ButtonPanel->>ButtonPanel: handle_action("Like")
    ButtonPanel->>Message: dispatch via handle_action
    Message->>ChatBot: handle_action(i, message, "Like")
    ChatBot->>ChatBot: dispatch("like", LikeData)
    ChatBot->>Index: on:like event
    Index->>Index: gradio.dispatch("like", detail)
    Index->>Backend: Event listener triggers
    Backend->>Backend: Execute user's .like() handler
```

**Event Data Structures:**

```typescript
// LikeData
{
    index: number | [number, number],
    value: message_content,
    liked: true | false | string  // true=Like, false=Dislike, string=custom
}

// EditData
{
    index: number | [number, number],
    value: string,  // New content
    previous_value: string,
    _dispatch_value: [{ type: "text", text: string }]
}

// SelectData
{
    index: number | [number, number],
    value: message_content
}
```

**Sources:** [js/chatbot/shared/ChatBot.svelte:186-237](), [js/chatbot/shared/utils.ts:102-112]()

---

## Styling and Layout

### Layout Modes

**Bubble Layout:**
- Messages displayed as chat bubbles
- User messages aligned right, bot messages aligned left
- Avatar positioned outside bubble
- Margin: `calc(var(--spacing-xl) * 2)` on sides

**Panel Layout:**
- Full-width panels alternating background colors
- User rows: `background-color: var(--color-accent-soft)`
- Bot rows: `background-color: var(--background-fill-secondary)`
- Avatar aligned with content, no bubble shape

**Sources:** [js/chatbot/shared/Message.svelte:417-447](), [js/chatbot/shared/Message.svelte:450-647]()

### Avatar Positioning

```mermaid
graph LR
    subgraph "Bubble Layout - User Row"
        FlexWrap1["flex-wrap<br/>(message content)"]
        Avatar1["avatar-container<br/>(order: 2)"]
        FlexWrap1 -.order 1.-> Avatar1
    end
    
    subgraph "Bubble Layout - Bot Row"
        Avatar2["avatar-container<br/>(order: 0)"]
        FlexWrap2["flex-wrap<br/>(message content)"]
        Avatar2 -.order 0.-> FlexWrap2
    end
    
    subgraph "Panel Layout"
        Avatar3["avatar-container"]
        FlexWrap3["flex-wrap"]
        Avatar3 -.inline.-> FlexWrap3
    end
```

**Sources:** [js/chatbot/shared/Message.svelte:155-164](), [js/chatbot/shared/Message.svelte:496-533]()

---

## Testing

The Chatbot component includes comprehensive tests covering:

**Python Tests:**
- Message format validation [test/components/test_chatbot.py:6-114]()
- Avatar image caching [test/components/test_chatbot.py:116-122]()
- Reasoning tags extraction (single, multiple, nested, consecutive blocks) [test/components/test_chatbot.py:124-287]()
- Pending status for unclosed tags [test/components/test_chatbot.py:327-362]()

**Frontend Tests:**
- Message rendering (user, bot, multimodal) [js/chatbot/Chatbot.test.ts:22-177]()
- File link rendering [js/chatbot/Chatbot.test.ts:179-204]()
- Copy all functionality [js/chatbot/Chatbot.test.ts:206-239]()
- Custom tag preservation [js/chatbot/Chatbot.test.ts:241-260]()
- Message grouping logic [js/chatbot/Chatbot.test.ts:262-295]()
- Feedback button display [js/chatbot/Chatbot.test.ts:297-327]()

**Sources:** [test/components/test_chatbot.py:1-380](), [js/chatbot/Chatbot.test.ts:1-328]()

---

## Configuration Example

```python
import gradio as gr

chatbot = gr.Chatbot(
    value=[
        {"role": "user", "content": "What is 2+2?"},
        {
            "role": "assistant",
            "content": "<thinking>Let me calculate...</thinking>\nThe answer is 4.",
            "metadata": {"title": "Calculation"},
        }
    ],
    layout="bubble",
    avatar_images=("user.png", "bot.png"),
    feedback_options=["👍", "👎", "Flag"],
    editable="user",
    reasoning_tags=[("<thinking>", "</thinking>")],
    allow_tags=["thinking", "tool"],
    group_consecutive_messages=True,
    latex_delimiters=[
        {"left": "$", "right": "$", "display": False},
        {"left": "$$", "right": "$$", "display": True}
    ]
)
```

**Sources:** [gradio/components/chatbot.py:229-311]()

---

# Page: Component Development

# Component Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [client/js/CHANGELOG.md](client/js/CHANGELOG.md)
- [client/js/package.json](client/js/package.json)
- [gradio/CHANGELOG.md](gradio/CHANGELOG.md)
- [gradio/__init__.py](gradio/__init__.py)
- [gradio/blocks.py](gradio/blocks.py)
- [gradio/chat_interface.py](gradio/chat_interface.py)
- [gradio/data_classes.py](gradio/data_classes.py)
- [gradio/events.py](gradio/events.py)
- [gradio/external.py](gradio/external.py)
- [gradio/helpers.py](gradio/helpers.py)
- [gradio/package.json](gradio/package.json)
- [gradio/processing_utils.py](gradio/processing_utils.py)
- [gradio/queueing.py](gradio/queueing.py)
- [gradio/route_utils.py](gradio/route_utils.py)
- [gradio/routes.py](gradio/routes.py)
- [gradio/test_data/blocks_configs.py](gradio/test_data/blocks_configs.py)
- [gradio/utils.py](gradio/utils.py)
- [js/_website/CHANGELOG.md](js/_website/CHANGELOG.md)
- [js/_website/package.json](js/_website/package.json)
- [js/app/CHANGELOG.md](js/app/CHANGELOG.md)
- [js/app/package.json](js/app/package.json)
- [js/audio/CHANGELOG.md](js/audio/CHANGELOG.md)
- [js/audio/package.json](js/audio/package.json)
- [js/chatbot/CHANGELOG.md](js/chatbot/CHANGELOG.md)
- [js/chatbot/package.json](js/chatbot/package.json)
- [js/dataframe/CHANGELOG.md](js/dataframe/CHANGELOG.md)
- [js/dataframe/package.json](js/dataframe/package.json)
- [js/gallery/CHANGELOG.md](js/gallery/CHANGELOG.md)
- [js/gallery/package.json](js/gallery/package.json)
- [js/image/CHANGELOG.md](js/image/CHANGELOG.md)
- [js/image/package.json](js/image/package.json)
- [js/markdown/package.json](js/markdown/package.json)
- [js/preview/CHANGELOG.md](js/preview/CHANGELOG.md)
- [js/preview/package.json](js/preview/package.json)
- [js/spa/test/test_chatinterface_streaming_echo.spec.ts](js/spa/test/test_chatinterface_streaming_echo.spec.ts)
- [js/video/CHANGELOG.md](js/video/CHANGELOG.md)
- [js/video/package.json](js/video/package.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [test/test_blocks.py](test/test_blocks.py)
- [test/test_chat_interface.py](test/test_chat_interface.py)
- [test/test_components.py](test/test_components.py)
- [test/test_external.py](test/test_external.py)
- [test/test_helpers.py](test/test_helpers.py)
- [test/test_interfaces.py](test/test_interfaces.py)
- [test/test_processing_utils.py](test/test_processing_utils.py)
- [test/test_queueing.py](test/test_queueing.py)
- [test/test_routes.py](test/test_routes.py)
- [test/test_utils.py](test/test_utils.py)

</details>



This page documents the architecture and development process for Gradio components. Components are the building blocks of Gradio interfaces, providing interactive UI elements that process user input and display outputs. Each component follows a dual implementation pattern with synchronized Python and Svelte (JavaScript) code.

For information about using existing components in Gradio applications, see the Component System documentation ([2.3](#2.3)). For information about the Frontend Architecture, see ([3.1](#3.1)).

## Component Architecture Overview

Gradio components follow a dual implementation pattern where each component consists of:

1. **Python Component** - Defines data processing logic, validation, and API interface
2. **Svelte Component** - Implements the user interface and browser interactions

These two implementations remain synchronized through a configuration system and standardized data transformation pipeline.

```mermaid
graph TB
    subgraph "Python Layer"
        PyComponent["Component Base Class<br/>(Block → Component)"]
        PyPreprocess["preprocess()<br/>Frontend → Python data"]
        PyPostprocess["postprocess()<br/>Python → Frontend data"]
        PyConfig["get_config()<br/>Serialization"]
        PyComponent --> PyPreprocess
        PyComponent --> PyPostprocess
        PyComponent --> PyConfig
    end
    
    subgraph "JavaScript/Svelte Layer"
        SvelteIndex["Index.svelte<br/>Gradio Integration"]
        SvelteCore["Component.svelte<br/>UI Implementation"]
        SvelteEvents["Event Dispatch"]
        SvelteIndex --> SvelteCore
        SvelteCore --> SvelteEvents
    end
    
    subgraph "Integration Layer"
        ConfigFile["blocks.get_config_file()"]
        Registry["Component Registry"]
        DynamicLoad["Dynamic Loading"]
    end
    
    PyConfig --> ConfigFile
    ConfigFile --> Registry
    Registry --> DynamicLoad
    DynamicLoad --> SvelteIndex
    SvelteEvents -.dispatch.-> PyComponent
    PyPreprocess --> PyPostprocess
```

**Component Dual Implementation Pattern**

Sources: [gradio/blocks.py:108-437](), [gradio/components/base.py]() (referenced in imports), Diagram 3 from high-level architecture

## Python Component Implementation

### Component Base Class

All Python components inherit from the `Component` class, which itself extends `Block`. The base class hierarchy is:

- `Block` - Base class for all UI elements [gradio/blocks.py:108-437]()
- `BlockContext` - Base class for container elements [gradio/blocks.py:439-545]()
- `Component` - Base class for interactive components (not shown in provided files, but referenced throughout)

Key attributes defined in the `Block` class:

```python
class Block:
    _id: int                          # Unique identifier
    visible: bool                     # Visibility state
    elem_id: str | None              # HTML element ID
    elem_classes: list[str] | None   # CSS classes
    key: int | str | None            # Optional key for state preservation
```

Sources: [gradio/blocks.py:108-160]()

### Component Class Identification

Each component class has a unique identifier computed from its module path and class name:

```mermaid
graph LR
    ClassName["Component Class Name"] --> Hash["hashlib.sha256"]
    ModulePath["Module Path"] --> Hash
    Hash --> ComponentClassID["component_class_id"]
    
    ComponentClassID --> Registry["Component Registry"]
    ComponentClassID --> Frontend["Frontend Dynamic Loading"]
```

**Component Class ID Generation**

The `get_component_class_id()` method generates a deterministic hash:

- Input: Class name + module path
- Output: SHA256 hash used for component registration
- Purpose: Enables dynamic component loading in frontend

Sources: [gradio/blocks.py:474-487](), [test/test_components.py:75-93]()

### Core Component Methods

#### get_block_name()

Returns the name used to identify the Svelte component file:

- For regular components: Returns lowercase class name
- For template components: Returns lowercase parent class name
- This name maps to the Svelte component file (e.g., `textbox` → `Textbox.svelte`)

Sources: [gradio/blocks.py:237-247]()

#### get_config()

Serializes component state for transmission to the frontend:

```mermaid
graph TB
    Component["Component Instance"] --> Signature["inspect.signature()"]
    Signature --> Parameters["Extract __init__ parameters"]
    
    Parameters --> ValueExtraction["getattr(self, param_name)"]
    ValueExtraction --> Serialization["Serialize Values"]
    
    Serialization --> DataclassCheck{Is Dataclass?}
    DataclassCheck -->|Yes| DataclassAsdict["dataclasses.asdict()"]
    DataclassCheck -->|No| BlockCheck{Is Block?}
    
    BlockCheck -->|Yes| RecursiveConfig["Recursive get_config()"]
    BlockCheck -->|No| ListCheck{Is List/Tuple?}
    
    ListCheck -->|Yes| SerializeList["Serialize each item"]
    ListCheck -->|No| DirectValue["Use value directly"]
    
    DataclassAsdict --> Config["Component Config Dict"]
    RecursiveConfig --> Config
    SerializeList --> Config
    DirectValue --> Config
    
    Events["Event Listeners"] --> Config
    ProxyUrl["proxy_url"] --> Config
    BlockName["get_block_class()"] --> Config
```

**Component Configuration Serialization Pipeline**

The method inspects the component's `__init__` signature and serializes all parameters:

1. Extract parameter values using `getattr()`
2. Handle special types (dataclasses, nested Blocks, lists)
3. Add event listener configurations
4. Add metadata (proxy_url, component name)

Sources: [gradio/blocks.py:273-311]()

#### preprocess() and postprocess()

These methods transform data between frontend and Python representations:

- **preprocess()**: Converts frontend data (JSON, base64, file paths) to Python objects
  - Called before passing data to user's Python function
  - Handles type conversion, validation, file loading
  
- **postprocess()**: Converts Python objects to frontend-compatible format
  - Called after user's Python function returns
  - Serializes complex types to JSON/base64/file references

Example data flow:

```mermaid
sequenceDiagram
    participant Frontend
    participant Routes
    participant Preprocess
    participant UserFn as User Function
    participant Postprocess
    
    Frontend->>Routes: POST /api/predict
    Note over Frontend,Routes: {"data": [...], "fn_index": 0}
    
    Routes->>Preprocess: component.preprocess(data)
    Note over Preprocess: Convert frontend format<br/>to Python objects
    
    Preprocess->>UserFn: Execute fn(*processed_inputs)
    UserFn->>Postprocess: Return Python objects
    
    Note over Postprocess: Convert Python objects<br/>to frontend format
    Postprocess->>Routes: Processed data
    
    Routes->>Frontend: JSON Response
    Note over Routes,Frontend: {"data": [...]}
```

**Data Transformation Pipeline Through Component Methods**

Sources: [gradio/processing_utils.py:265-330](), [gradio/blocks.py:548-582](), Diagram 6 from high-level architecture

### Component Registration and Rendering

Components are registered when instantiated within a `Blocks` context:

```mermaid
graph TB
    ComponentInit["Component.__init__()"] --> CheckRender{render=True?}
    CheckRender -->|Yes| CallRender["self.render()"]
    CheckRender -->|No| Skip["Skip rendering"]
    
    CallRender --> GetContext["get_blocks_context()"]
    GetContext --> CheckDuplicate{ID already<br/>in blocks?}
    
    CheckDuplicate -->|Yes| ErrorCheck{is_render_replacement?}
    ErrorCheck -->|No| RaiseDuplicate["Raise DuplicateBlockError"]
    ErrorCheck -->|Yes| UpdateBlock["Replace existing block"]
    
    CheckDuplicate -->|No| RegisterBlock["root_context.blocks[_id] = self"]
    
    UpdateBlock --> AddToParent["parent.children.append(self)"]
    RegisterBlock --> AddToParent
    
    AddToParent --> SetRendered["self.is_rendered = True"]
```

**Component Registration Flow**

The registration process:

1. Component initialized with unique `_id` from `Context.id` counter
2. If `render=True`, calls `render()` method
3. Checks for duplicate IDs in current Blocks context
4. Adds component to parent's children list
5. Registers in root Blocks' component dictionary

Sources: [gradio/blocks.py:108-235]()

### Template Components

Template components are specialized versions of existing components with preset configurations:

- Inherit from a base component class
- Override default parameters in `__init__`
- Share the same Svelte component as parent
- Identified by `is_template` attribute

Example template components:
- `Mic`/`Microphone` (templates of `Audio`)
- `Sketchpad` (template of `ImageEditor`)
- `TextArea` (template of `Textbox`)

The `get_block_name()` method returns the parent class name for template components:

Sources: [gradio/blocks.py:237-260](), [test/test_components.py:103-121]()

## Svelte Component Implementation

### Component Structure

Each Svelte component follows a three-file structure:

```mermaid
graph TB
    subgraph "Svelte Component Files"
        Index["Index.svelte<br/>Gradio Framework Integration"]
        Component["Component.svelte<br/>Core UI Implementation"]
        Shared["shared/ utilities<br/>Context, helpers, types"]
    end
    
    Index --> Component
    Component --> Shared
    
    subgraph "Index.svelte Responsibilities"
        LoadingState["Loading State Management"]
        InteractiveMode["Interactive Mode Handling"]
        EventDispatch["Event Dispatch to Python"]
        ValueSync["Value Synchronization"]
    end
    
    Index --> LoadingState
    Index --> InteractiveMode
    Index --> EventDispatch
    Index --> ValueSync
    
    subgraph "Component.svelte Responsibilities"
        UIRender["UI Rendering"]
        UserInteraction["User Interaction Handling"]
        StateManagement["Internal State Management"]
        Styling["Styling & Theming"]
    end
    
    Component --> UIRender
    Component --> UserInteraction
    Component --> StateManagement
    Component --> Styling
```

**Svelte Component File Structure**

Sources: Package structure visible in [pnpm-lock.yaml:188-361](), component organization in [package.json:92-151]()

### Index.svelte - Gradio Integration Layer

The `Index.svelte` file acts as the bridge between Gradio's framework and the component's UI:

**Key Responsibilities:**

1. **Props Management**: Receives configuration from Python via `get_config()`
2. **Loading States**: Manages `loading_status` for async operations
3. **Interactive Mode**: Handles `interactive` prop for enabling/disabling input
4. **Event Dispatching**: Forwards user interactions to Python event handlers
5. **Value Updates**: Syncs component value with Gradio's state system

**Event Flow:**

```mermaid
sequenceDiagram
    participant User
    participant ComponentSvelte as Component.svelte
    participant IndexSvelte as Index.svelte
    participant GradioCore as Gradio Core
    participant Python
    
    User->>ComponentSvelte: Interact (click, change)
    ComponentSvelte->>IndexSvelte: Dispatch custom event
    IndexSvelte->>GradioCore: gradio.dispatch(event_name, data)
    GradioCore->>Python: Trigger Python event handler
    
    Python->>GradioCore: Return processed data
    GradioCore->>IndexSvelte: Update value prop
    IndexSvelte->>ComponentSvelte: Pass new value
    ComponentSvelte->>User: Render updated UI
```

**Event Dispatch Flow from Svelte to Python**

Sources: [gradio/blocks.py:298-301](), event handling patterns from [gradio/events.py:1-100]()

### Component.svelte - UI Implementation

The core component file implements the actual user interface:

**Typical Structure:**

```typescript
<script lang="ts">
  // Props from Index.svelte
  export let value: ComponentValue;
  export let interactive: boolean;
  export let label: string;
  // ... other props
  
  // Internal state
  let internal_value = value;
  
  // Event dispatcher
  import { createEventDispatcher } from "svelte";
  const dispatch = createEventDispatcher();
  
  // Handle user interaction
  function handleChange() {
    dispatch("change", internal_value);
  }
</script>

<style>
  /* Component-specific styles */
</style>

<!-- Component UI markup -->
```

Sources: Component development patterns from [js/chatbot/package.json](), [js/app/package.json]()

## Data Flow and Type Handling

### Data Models

Components use Pydantic models to define data structures:

```mermaid
graph TB
    subgraph "Python Data Models"
        GradioModel["GradioModel<br/>BaseModel subclass"]
        GradioRootModel["GradioRootModel<br/>RootModel subclass"]
        FileData["FileData<br/>File metadata"]
        JsonData["JsonData<br/>Generic JSON"]
    end
    
    subgraph "Component Data Flow"
        FrontendData["Frontend Data<br/>(JSON)"]
        Preprocess["preprocess()"]
        PythonData["Python Objects"]
        UserFunction["User Function"]
        Postprocess["postprocess()"]
    end
    
    FrontendData --> Preprocess
    Preprocess --> PythonData
    PythonData --> UserFunction
    UserFunction --> PythonData
    PythonData --> Postprocess
    Postprocess --> FrontendData
    
    GradioModel -.defines.-> PythonData
    FileData -.used in.-> Preprocess
    JsonData -.used in.-> Postprocess
```

**Component Data Model Integration**

Components may define a `data_model` attribute specifying the expected data structure:

- `GradioModel`: For structured data with named fields
- `GradioRootModel`: For list/primitive data with validation
- Both inherit from Pydantic models for automatic validation

Sources: [gradio/data_classes.py:1-100](), [test/test_components.py:134-157]()

### File Processing

Components handling files use a standardized file processing pipeline:

**File Upload and Caching:**

```mermaid
graph TB
    Upload["File Upload"] --> CheckURL{Is HTTP URL?}
    
    CheckURL -->|Yes| SSRFCheck["SSRF Protection"]
    CheckURL -->|No| LocalFile["Local File Path"]
    
    SSRFCheck --> Download["async_ssrf_protected_download()"]
    
    Download --> Cache["save_to_cache()"]
    LocalFile --> CheckCache{In cache dir?}
    
    CheckCache -->|No| CopyToCache["save_file_to_cache()"]
    CheckCache -->|Yes| UseExisting["Use existing"]
    
    Cache --> TempFiles["block.temp_files.add()"]
    CopyToCache --> TempFiles
    UseExisting --> TempFiles
    
    TempFiles --> ServeStatic["serve_static_file()"]
    ServeStatic --> FileData["FileData model"]
```

**File Processing and Caching Pipeline**

Key methods for file handling:

- `move_resource_to_block_cache()`: Synchronous file caching [gradio/blocks.py:368-406]()
- `async_move_resource_to_block_cache()`: Async version for routes [gradio/blocks.py:328-366]()
- `serve_static_file()`: Converts file paths to FileData [gradio/blocks.py:408-436]()

Sources: [gradio/blocks.py:328-436](), [gradio/processing_utils.py:221-235]()

## Component Lifecycle

### Initialization and Configuration

```mermaid
stateDiagram-v2
    [*] --> Created: __init__()
    
    Created --> Rendered: render()
    Created --> Unrendered: render=False
    
    Rendered --> InBlocks: Added to Blocks.blocks
    InBlocks --> Configured: get_config()
    
    Configured --> Serialized: to JSON
    Serialized --> Frontend: Sent to browser
    
    Frontend --> Loaded: Component loaded
    Loaded --> Interactive: User interaction
    
    Interactive --> EventTriggered: Event fired
    EventTriggered --> Preprocess: Data processing
    Preprocess --> UserFunction: Execute
    UserFunction --> Postprocess: Transform output
    Postprocess --> Frontend: Update UI
    
    Frontend --> [*]: Component destroyed
```

**Component Lifecycle State Transitions**

### Configuration Generation

The `get_config_file()` method in Blocks generates the complete configuration:

```python
def get_config_file():
    # Serialize all components
    config = {
        "version": VERSION,
        "mode": "blocks",
        "components": [
            {
                **component.get_config(),
                "id": component_id
            }
            for component_id, component in blocks.items()
        ],
        "dependencies": [
            # Event listener configurations
        ]
    }
    return config
```

This configuration is:
1. Generated on app launch
2. Sent to frontend on page load
3. Used by frontend to dynamically load components

Sources: [gradio/blocks.py:1257-1400]() (approximate location based on structure), [test/test_blocks.py:76-96]()

## Creating Custom Components

### Python Component Template

To create a custom component:

1. **Inherit from Component base class**
2. **Implement required methods:**
   - `preprocess()`: Frontend data → Python
   - `postprocess()`: Python → Frontend data
   - `example_value()`: Sample data for testing
   - `example_payload()`: Sample frontend payload

3. **Define component properties:**
   - Use type hints for automatic documentation
   - Set default values in `__init__`
   - Mark interactive properties appropriately

4. **Handle events:**
   - Define `EVENTS` class attribute listing supported events
   - Use `EventListener` objects for event configuration

### Component Example Values

Every component must provide example data for testing:

```python
def example_value(self) -> Any:
    """Return a sample value for this component type."""
    pass

def example_payload(self) -> Any:
    """Return a sample frontend payload."""
    pass
```

These methods are tested automatically to ensure components work correctly:

Sources: [test/test_components.py:123-157]()

### Component Serialization

Components must be pickleable for certain operations:

- Required for caching examples
- Needed for multiprocessing scenarios
- Tested automatically in the test suite

The `get_config()` method must return a JSON-serializable dictionary.

Sources: [test/test_components.py:159-174]()

## Component Class ID and Hashing

### Unique Identification

Each component class has a deterministic hash-based identifier:

```python
@classmethod
def get_component_class_id(cls) -> str:
    module_path = inspect.getfile(cls)
    module_hash = hashlib.sha256(
        f"{cls.__name__}_{module_path}".encode()
    ).hexdigest()
    return module_hash
```

This identifier:
- Remains stable across app restarts
- Differs for different component classes
- Used for component registration and dynamic loading
- Ensures no collisions between custom and built-in components

**Example Usage:**

```python
button_id = gr.Button().component_class_id
textbox_id = gr.Textbox().component_class_id
# These IDs are unique and deterministic
```

Sources: [gradio/blocks.py:474-487](), [test/test_components.py:75-93]()

### Constructor Args Preservation

Component constructor arguments are preserved for inspection:

```python
@property
def constructor_args(self) -> dict[str, Any]:
    """Get the arguments passed to component's initializer."""
    return self._constructor_args[0] if self._constructor_args else {}
```

This enables:
- Component introspection
- Configuration serialization
- State preservation during hot reload

Sources: [gradio/blocks.py:175-183](), [test/test_components.py:95-101]()

## Advanced Component Features

### Component Keys and State Preservation

Components can use keys for state preservation during hot reload:

```python
with gr.Blocks() as demo:
    textbox = gr.Textbox(key="my_textbox")
    # State preserved across reloads using this key
```

The `key` system:
- Maps component instances across app reloads
- Preserves specified properties (via `preserved_by_key`)
- Enables stateful development workflow

Sources: [gradio/blocks.py:115-165](), [gradio/utils.py:473-506]()

### Proxy URLs

Components can specify `proxy_url` for accessing remote resources:

- Set automatically for components loaded via `gr.load()`
- Enables CORS-safe access to external files
- Validated against allowlist to prevent SSRF attacks

Sources: [gradio/blocks.py:118-136](), [gradio/routes.py:360-376]()

### Template Component Pattern

Template components extend existing components with preset configurations:

```python
class TextArea(Textbox):
    is_template = True
    
    def __init__(self, lines: int = 7, max_lines: int = 20, **kwargs):
        super().__init__(lines=lines, max_lines=max_lines, **kwargs)
```

Key characteristics:
- Set `is_template = True` class attribute
- `get_block_name()` returns parent class name
- Shares Svelte component with parent
- Tested to ensure all parent config keys present

Sources: [gradio/templates.py]() (referenced in imports), [test/test_components.py:103-121]()

## Component Testing

### Required Test Coverage

All components must pass standardized tests:

1. **Example Value Test**: `example_value()` must produce valid data
2. **Example Payload Test**: `example_payload()` must be preprocessable
3. **Serialization Test**: Component must be pickleable
4. **Template Config Test**: Templates must have all parent config keys

### Test Utilities

Component tests use standard patterns:

```python
def test_component_example_values(io_components):
    for component in io_components:
        c = component()
        c.postprocess(c.example_value())

def test_component_example_payloads(io_components):
    for component in io_components:
        c = component()
        data = c.example_payload()
        c.preprocess(data)
```

Sources: [test/test_components.py:123-174]()

## Integration with Gradio Framework

### Block Configuration System

Components integrate with Gradio's configuration system:

```mermaid
graph LR
    Components["Component Instances"] --> GetConfig["get_config()"]
    GetConfig --> BlocksConfig["Blocks.get_config_file()"]
    
    BlocksConfig --> ComponentsArray["components: []"]
    BlocksConfig --> DependenciesArray["dependencies: []"]
    
    ComponentsArray --> JSONConfig["JSON Configuration"]
    DependenciesArray --> JSONConfig
    
    JSONConfig --> Frontend["Frontend App"]
    Frontend --> DynamicLoad["Dynamic Component Loading"]
```

**Configuration Flow to Frontend**

The configuration includes:
- Component properties and initial values
- Event listener configurations  
- Layout structure (parent-child relationships)
- Component class identifiers for dynamic loading

Sources: [gradio/blocks.py:273-311](), [gradio/test_data/blocks_configs.py:1-100]()

### Event System Integration

Components integrate with Gradio's event system through the `EVENTS` attribute:

```python
class MyComponent(Component):
    EVENTS = [
        EventListener("change", callback=...),
        EventListener("submit", callback=...),
    ]
```

Event listeners are automatically:
- Included in component configuration
- Registered with the Blocks event system
- Exposed in the API documentation

Sources: [gradio/blocks.py:185-189](), [gradio/events.py:40-150]()

---

This documentation covers the essential aspects of component development in Gradio. For practical examples of component implementation, examine the built-in components in the `gradio/components/` directory. For information about the broader Blocks system that components integrate with, see the Blocks System documentation ([2.2](#2.2)).

---

# Page: Client Libraries

# Client Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/smooth-gifts-accept.md](.changeset/smooth-gifts-accept.md)
- [client/js/src/client.ts](client/js/src/client.ts)
- [client/js/src/globals.d.ts](client/js/src/globals.d.ts)
- [client/js/src/helpers/api_info.ts](client/js/src/helpers/api_info.ts)
- [client/js/src/helpers/init_helpers.ts](client/js/src/helpers/init_helpers.ts)
- [client/js/src/test/api_info.test.ts](client/js/src/test/api_info.test.ts)
- [client/js/src/test/handlers.ts](client/js/src/test/handlers.ts)
- [client/js/src/test/init_helpers.test.ts](client/js/src/test/init_helpers.test.ts)
- [client/js/src/test/typing.test.ts](client/js/src/test/typing.test.ts)
- [client/js/src/test/upload_files.test.ts](client/js/src/test/upload_files.test.ts)
- [client/js/src/types.ts](client/js/src/types.ts)
- [client/js/src/utils/duplicate.ts](client/js/src/utils/duplicate.ts)
- [client/js/src/utils/predict.ts](client/js/src/utils/predict.ts)
- [client/js/src/utils/submit.ts](client/js/src/utils/submit.ts)
- [client/python/CHANGELOG.md](client/python/CHANGELOG.md)
- [client/python/gradio_client/CHANGELOG.md](client/python/gradio_client/CHANGELOG.md)
- [client/python/gradio_client/client.py](client/python/gradio_client/client.py)
- [client/python/gradio_client/package.json](client/python/gradio_client/package.json)
- [client/python/gradio_client/utils.py](client/python/gradio_client/utils.py)
- [client/python/test/conftest.py](client/python/test/conftest.py)
- [client/python/test/test_client.py](client/python/test/test_client.py)
- [client/python/test/test_utils.py](client/python/test/test_utils.py)
- [globals.d.ts](globals.d.ts)
- [gradio/server_messages.py](gradio/server_messages.py)
- [js/statustracker/static/ToastContent.svelte](js/statustracker/static/ToastContent.svelte)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document covers the client libraries that enable programmatic interaction with Gradio applications. Gradio provides two client libraries:

- **Python Client** (`gradio_client`) - Detailed in [Python Client](#4.1)
- **JavaScript Client** (`@gradio/client`) - Detailed in [JavaScript Client](#4.2)

Both clients allow developers to call Gradio app endpoints programmatically, handle streaming responses, upload/download files, and monitor execution status. For information about how Gradio apps expose their APIs, see [Routes and Server](#2.5).

## Overview

The client libraries provide a programmatic interface to interact with any Gradio application, whether hosted locally, on Hugging Face Spaces, or on custom servers. They abstract away the complexity of HTTP requests, Server-Sent Events (SSE) communication, file handling, and authentication.

### Key Features

Both client libraries share the following capabilities:

| Feature | Description |
|---------|-------------|
| **Connection Management** | Connect to Gradio apps via URL or Space name |
| **Prediction Methods** | `predict()` for blocking calls, `submit()` for background jobs |
| **File Handling** | Automatic upload/download of files with local caching |
| **Authentication** | Support for HTTP auth and HuggingFace tokens |
| **Status Tracking** | Real-time status updates via SSE |
| **API Introspection** | `view_api()` to discover available endpoints |
| **Session Management** | Maintain state across multiple calls |

Sources: [client/python/gradio_client/client.py:60-76](), [client/js/src/client.ts:44-54]()

## Client Architecture

The following diagram shows how client libraries fit into the Gradio ecosystem:

```mermaid
graph TB
    subgraph "Client Libraries"
        PythonClient["Python Client<br/>gradio_client.Client<br/>class"]
        JSClient["JavaScript Client<br/>@gradio/client<br/>Client class"]
    end
    
    subgraph "Client Core Methods"
        Predict["predict()<br/>Blocking call"]
        Submit["submit()<br/>Background job"]
        ViewAPI["view_api()<br/>Introspection"]
        Upload["upload_files()<br/>File handling"]
    end
    
    subgraph "Communication Layer"
        HTTP["HTTP Requests<br/>/api/predict<br/>/queue/join"]
        SSE["Server-Sent Events<br/>/queue/data<br/>Status streaming"]
        FileUpload["File Upload<br/>/upload"]
    end
    
    subgraph "Gradio Server"
        Routes["FastAPI Routes<br/>App class"]
        Queue["Event Queue<br/>Processing"]
        Components["Component System<br/>Preprocessing"]
    end
    
    PythonClient --> Predict
    PythonClient --> Submit
    PythonClient --> ViewAPI
    PythonClient --> Upload
    
    JSClient --> Predict
    JSClient --> Submit
    JSClient --> ViewAPI
    JSClient --> Upload
    
    Predict --> HTTP
    Submit --> SSE
    ViewAPI --> HTTP
    Upload --> FileUpload
    
    HTTP --> Routes
    SSE --> Routes
    FileUpload --> Routes
    
    Routes --> Queue
    Routes --> Components
```

**Client Architecture Overview**

This diagram maps the client library classes and methods to the underlying communication protocols and server components.

Sources: [client/python/gradio_client/client.py:61-76](), [client/js/src/client.ts:44-148](), [client/js/src/utils/submit.ts:31-38]()

## Connection and Initialization

Both clients follow a similar initialization pattern:

### Python Client Initialization

The Python `Client` class accepts a source URL or Space name and initializes connection to the Gradio app:

```mermaid
graph LR
    Init["Client.__init__()"] --> ParseSrc["Parse src parameter"]
    ParseSrc --> CheckSpace["Check if HF Space"]
    CheckSpace --> |"Space name"| SpaceURL["_space_name_to_src()"]
    CheckSpace --> |"URL"| DirectURL["Use URL directly"]
    SpaceURL --> GetConfig["_get_config()"]
    DirectURL --> GetConfig
    GetConfig --> GetAPIInfo["_get_api_info()"]
    GetAPIInfo --> CreateEndpoints["Create Endpoint objects"]
    CreateEndpoints --> StartHeartbeat["Start heartbeat thread"]
```

**Python Client Initialization Flow**

Sources: [client/python/gradio_client/client.py:78-211]()

### JavaScript Client Initialization

The JavaScript client uses a static `connect()` method to create and initialize instances:

```mermaid
graph LR
    Connect["Client.connect()"] --> Constructor["new Client()"]
    Constructor --> Init["init()"]
    Init --> ResolveAuth["resolve_cookies()"]
    ResolveAuth --> ResolveConfig["_resolve_config()"]
    ResolveConfig --> ResolveHeartbeat["_resolve_heartbeat()"]
    ResolveHeartbeat --> ViewAPI["view_api()"]
    ViewAPI --> MapIDs["map_names_to_ids()"]
```

**JavaScript Client Initialization Flow**

Sources: [client/js/src/client.ts:186-224](), [client/js/src/client.ts:264-276]()

## Prediction Methods

Both clients provide two primary methods for invoking Gradio endpoints:

### predict() - Blocking Call

The `predict()` method makes a synchronous call and blocks until the result is ready:

| Aspect | Python | JavaScript |
|--------|--------|------------|
| Method Signature | `predict(*args, api_name, fn_index, headers, **kwargs)` | `predict(endpoint, data, event_data)` |
| Return Type | `Any` (direct result) | `Promise<PredictReturn>` |
| Implementation | Calls `submit().result()` | Uses `post_data()` for non-queued |
| File Path | [client/python/gradio_client/client.py:471-498]() | [client/js/src/utils/predict.ts]() |

Sources: [client/python/gradio_client/client.py:471-498](), [client/js/src/client.ts:178-182]()

### submit() - Asynchronous Job

The `submit()` method returns a `Job` object (Python) or `SubmitIterable` (JavaScript) that can be used to track progress and retrieve results:

```mermaid
graph TB
    Submit["submit()"] --> CreateJob["Create Job object"]
    CreateJob --> InferFnIndex["_infer_fn_index()"]
    InferFnIndex --> ConstructArgs["construct_args()"]
    ConstructArgs --> MakeEndToEnd["endpoint.make_end_to_end_fn()"]
    MakeEndToEnd --> ExecutorSubmit["executor.submit()"]
    ExecutorSubmit --> Job["Return Job/SubmitIterable"]
    
    Job --> Status["job.status()"]
    Job --> Result["job.result()"]
    Job --> Cancel["job.cancel()"]
    Job --> Outputs["job.outputs()"]
```

**Submit Method Flow**

Sources: [client/python/gradio_client/client.py:511-589](), [client/js/src/utils/submit.ts:31-137]()

## Communication Protocols

The client libraries support multiple protocols for communicating with Gradio servers:

### Protocol Support Matrix

| Protocol | Python Client | JavaScript Client | Use Case |
|----------|--------------|-------------------|----------|
| `sse` | ✓ | ✓ | Legacy SSE v0 |
| `sse_v1` | ✓ | ✓ | SSE with single stream |
| `sse_v2` | ✓ | ✓ | SSE with diff streaming |
| `sse_v2.1` | ✓ | ✓ | SSE v2 improvements |
| `sse_v3` | ✓ | ✓ | Latest SSE protocol |
| `ws` | Deprecated | Not supported | WebSocket (legacy) |

Sources: [client/python/gradio_client/client.py:163-165](), [client/js/src/types.ts:197]()

### Server-Sent Events (SSE) Flow

Both clients use SSE for streaming responses and status updates:

```mermaid
sequenceDiagram
    participant Client
    participant QueueJoin as "/queue/join"
    participant QueueData as "/queue/data"
    participant SSEStream as "SSE Stream"
    
    Client->>QueueJoin: POST data + session_hash
    QueueJoin-->>Client: event_id
    Client->>SSEStream: GET /queue/data?session_hash
    
    loop Status Updates
        SSEStream-->>Client: estimation message
        SSEStream-->>Client: process_starts message
        SSEStream-->>Client: progress message (optional)
        SSEStream-->>Client: process_generating (for generators)
    end
    
    SSEStream-->>Client: process_completed message
    Client->>Client: Close stream
```

**SSE Communication Pattern**

Sources: [client/python/gradio_client/utils.py:484-570](), [client/js/src/utils/submit.ts:387-476]()

## File Handling

Both clients provide automatic file upload and download capabilities:

### File Upload Process

```mermaid
graph LR
    FileData["FileData object"] --> CheckLocal["Check if local file"]
    CheckLocal --> |"Local"| ReadFile["Read file to bytes"]
    CheckLocal --> |"URL"| DownloadFile["Download from URL"]
    ReadFile --> UploadEndpoint["/upload endpoint"]
    DownloadFile --> UploadEndpoint
    UploadEndpoint --> ServerStorage["Server file storage"]
    ServerStorage --> ReturnPath["Return file path"]
```

**File Upload Flow**

The Python client uses `handle_file()` to wrap file paths:

```python
from gradio_client import Client, handle_file

client = Client("space_name")
result = client.predict(
    handle_file("path/to/image.jpg"),
    api_name="/predict"
)
```

Sources: [client/python/gradio_client/client.py:356-365](), [client/js/src/upload.ts](), [client/js/src/utils/upload_files.ts:5-64]()

### File Download Process

When the server returns file references, clients automatically download them to a local cache directory:

| Client | Default Location | Configuration |
|--------|-----------------|---------------|
| Python | `GRADIO_TEMP_DIR` or `/tmp/gradio` | `download_files` parameter |
| JavaScript | Browser-dependent | N/A (in-memory) |

Sources: [client/python/gradio_client/client.py:55-57](), [client/python/gradio_client/client.py:88-132]()

## Status Tracking

Clients provide real-time status updates for submitted jobs through the `JobStatus` system:

### Status Update Types

```mermaid
graph TB
    Start["Job Submitted"] --> Starting["Status.STARTING"]
    Starting --> JoiningQueue["Status.JOINING_QUEUE"]
    JoiningQueue --> InQueue["Status.IN_QUEUE"]
    InQueue --> SendingData["Status.SENDING_DATA"]
    SendingData --> Processing["Status.PROCESSING"]
    Processing --> Progress["Status.PROGRESS<br/>(optional)"]
    Progress --> Iterating["Status.ITERATING<br/>(for generators)"]
    Iterating --> Finished["Status.FINISHED"]
    Processing --> Finished
    
    InQueue --> Cancelled["Status.CANCELLED"]
    Processing --> Cancelled
    
    JoiningQueue --> QueueFull["Status.QUEUE_FULL"]
```

**Job Status State Machine**

Sources: [client/python/gradio_client/utils.py:139-189](), [client/js/src/types.ts:375-399]()

### Status Classes and Structures

**Python Status Classes:**

| Class | Location | Purpose |
|-------|----------|---------|
| `Status` | [client/python/gradio_client/utils.py:139-189]() | Enum of status codes |
| `StatusUpdate` | [client/python/gradio_client/utils.py:213-226]() | Update message with metadata |
| `ProgressUnit` | [client/python/gradio_client/utils.py:191-211]() | Progress bar information |
| `JobStatus` | [client/python/gradio_client/utils.py:253-262]() | Current job state |
| `Communicator` | [client/python/gradio_client/utils.py:264-277]() | Thread communication helper |

**JavaScript Status Interface:**

```typescript
interface Status {
    queue: boolean;
    code?: string;
    success?: boolean;
    stage: "pending" | "error" | "complete" | "generating" | "streaming";
    duration?: number;
    eta?: number;
    progress_data?: ProgressUnit[];
}
```

Sources: [client/js/src/types.ts:375-399]()

## API Introspection

The `view_api()` method allows clients to discover available endpoints and their parameters:

### API Information Structure

```mermaid
graph TB
    ViewAPI["view_api()"] --> FetchInfo["Fetch /info endpoint"]
    FetchInfo --> ParseInfo["Parse API info"]
    ParseInfo --> NamedEndpoints["named_endpoints"]
    ParseInfo --> UnnamedEndpoints["unnamed_endpoints"]
    
    NamedEndpoints --> EndpointInfo["EndpointInfo"]
    UnnamedEndpoints --> EndpointInfo
    
    EndpointInfo --> Parameters["parameters[]"]
    EndpointInfo --> Returns["returns[]"]
    EndpointInfo --> Types["types (generator/cancel)"]
    
    Parameters --> ParamInfo["ParameterInfo<br/>- label<br/>- parameter_name<br/>- python_type<br/>- component"]
```

**API Information Structure**

Sources: [client/python/gradio_client/client.py:591-743](), [client/js/src/utils/view_api.ts:7-59]()

### Example API Information

The API info includes parameter details, types, and default values:

```python
{
    'named_endpoints': {
        '/predict': {
            'parameters': [
                {
                    'label': 'input',
                    'parameter_name': 'text',
                    'python_type': {'type': 'str', 'description': 'string value'},
                    'component': 'Textbox',
                    'parameter_has_default': False
                }
            ],
            'returns': [
                {
                    'label': 'output',
                    'python_type': {'type': 'str', 'description': 'string value'},
                    'component': 'Textbox'
                }
            ]
        }
    }
}
```

Sources: [client/python/gradio_client/client.py:647-714]()

## Authentication and Security

Both clients support multiple authentication mechanisms:

### Authentication Methods

| Method | Python Client | JavaScript Client | Use Case |
|--------|--------------|-------------------|----------|
| HF Token | `token` parameter | `token` option | Access private Spaces |
| HTTP Auth | `auth` parameter | `auth` option | Basic authentication |
| Custom Headers | `headers` parameter | `headers` option | Custom auth mechanisms |
| Cookies | `httpx_kwargs["cookies"]` | Automatic | Session persistence |

Sources: [client/python/gradio_client/client.py:81-119](), [client/js/src/client.ts:186-196]()

### Space State Handling

Clients automatically handle Space states (building, running, paused):

```mermaid
graph LR
    Connect["Connect to Space"] --> CheckState["_get_space_state()"]
    CheckState --> |"BUILDING"| Wait["Wait for build"]
    CheckState --> |"RUNNING"| Proceed["Continue initialization"]
    CheckState --> |"PAUSED/ERROR"| Fail["Raise ValueError"]
    Wait --> CheckState
```

**Space State Handling**

Sources: [client/python/gradio_client/client.py:144-155](), [client/python/gradio_client/utils.py:61-67]()

## Session Management

Clients maintain sessions using a `session_hash` to preserve state across requests:

### Session Hash Generation

- **Python**: `str(uuid.uuid4())` generated in `__init__`
- **JavaScript**: `Math.random().toString(36).substring(2)` generated in constructor

Sources: [client/python/gradio_client/client.py:190](), [client/js/src/client.ts:53]()

### Session Reset

Both clients provide methods to reset the session and clear server-side state:

```python
# Python
client.reset_session()  # Generates new session_hash, clears state
```

```javascript
// JavaScript
client.session_hash = Math.random().toString(36).substring(2);
```

Sources: [client/python/gradio_client/client.py:744-746](), [client/js/src/client.ts:53]()

## Heartbeat Connection

For apps with stateful components, clients maintain a heartbeat connection:

```mermaid
sequenceDiagram
    participant Client
    participant HeartbeatURL as "/heartbeat/{session_hash}"
    participant Server
    
    Client->>Client: Check config.connect_heartbeat
    Client->>HeartbeatURL: GET (streaming connection)
    
    loop While connected
        HeartbeatURL-->>Client: Heartbeat event
        Client->>Client: Check _kill_heartbeat flag
    end
    
    Client->>Client: Session ended
    Client->>HeartbeatURL: Close stream
```

**Heartbeat Connection Flow**

Sources: [client/python/gradio_client/client.py:207-243](), [client/js/src/client.ts:226-262]()

## Error Handling

Clients provide specific exception types for different error scenarios:

### Python Client Exceptions

| Exception | Location | When Raised |
|-----------|----------|-------------|
| `AppError` | [client/python/gradio_client/exceptions.py]() | App-level errors |
| `AuthenticationError` | [client/python/gradio_client/exceptions.py]() | Auth failures |
| `ValidationError` | [client/python/gradio_client/exceptions.py]() | Input validation errors |
| `QueueError` | [client/python/gradio_client/utils.py:104-108]() | Queue full or issues |

### JavaScript Client Error Handling

The JavaScript client uses typed status messages to communicate errors:

```typescript
interface StatusMessage {
    type: "status";
    stage: "pending" | "error" | "complete" | "generating";
    message?: string | ValidationError[];
    broken?: boolean;
}
```

Sources: [client/js/src/types.ts:401-406]()

## Protocol Version Compatibility

Clients detect and adapt to the server's protocol version:

### Protocol Detection

```mermaid
graph LR
    GetConfig["Get /config"] --> CheckProtocol["Check config.protocol"]
    CheckProtocol --> |"sse"| SSEV0["Use SSE v0"]
    CheckProtocol --> |"sse_v1"| SSEV1["Use SSE v1"]
    CheckProtocol --> |"sse_v2"| SSEV2["Use SSE v2 (diffs)"]
    CheckProtocol --> |"sse_v2.1"| SSEV21["Use SSE v2.1"]
    CheckProtocol --> |"sse_v3"| SSEV3["Use SSE v3"]
    CheckProtocol --> |"ws"| Deprecated["WebSocket (deprecated)"]
```

**Protocol Version Detection**

Sources: [client/python/gradio_client/client.py:163-165](), [client/js/src/types.ts:197]()

## Common Client Patterns

Both client libraries support common usage patterns:

### Pattern 1: Simple Prediction

```python
# Python
client = Client("space/name")
result = client.predict(input_data, api_name="/predict")
```

```javascript
// JavaScript
const client = await Client.connect("space/name");
const result = await client.predict("/predict", { data: input_data });
```

### Pattern 2: Streaming Results

```python
# Python
for output in client.submit(input_data, api_name="/generate"):
    print(output)
```

```javascript
// JavaScript
const job = client.submit("/generate", { data: input_data });
for await (const message of job) {
    console.log(message.data);
}
```

### Pattern 3: Status Monitoring

```python
# Python
job = client.submit(data, api_name="/predict")
while not job.done():
    status = job.status()
    print(f"Progress: {status.code}, ETA: {status.eta}")
    time.sleep(0.1)
result = job.result()
```

Sources: [client/python/test/test_client.py:223-239](), [client/js/src/utils/submit.ts:100-163]()

---

# Page: Python Client

# Python Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/python/CHANGELOG.md](client/python/CHANGELOG.md)
- [client/python/gradio_client/CHANGELOG.md](client/python/gradio_client/CHANGELOG.md)
- [client/python/gradio_client/client.py](client/python/gradio_client/client.py)
- [client/python/gradio_client/package.json](client/python/gradio_client/package.json)
- [client/python/gradio_client/utils.py](client/python/gradio_client/utils.py)
- [client/python/test/conftest.py](client/python/test/conftest.py)
- [client/python/test/test_client.py](client/python/test/test_client.py)
- [client/python/test/test_utils.py](client/python/test/test_utils.py)
- [requirements.txt](requirements.txt)

</details>



The Python Client (`gradio_client`) is a library that enables programmatic interaction with any Gradio application as an API. It provides synchronous and asynchronous methods for calling Gradio app endpoints, handling file uploads/downloads, monitoring job status, and managing Hugging Face Spaces. This document covers the client architecture, core methods, session management, and communication protocols.

For information about the JavaScript/TypeScript client, see [JavaScript Client](#4.2). For details on how Gradio apps expose their APIs, see [Routes and Server](#2.5).

---

## Client Architecture Overview

The Python Client communicates with Gradio applications through HTTP and Server-Sent Events (SSE). The client automatically discovers available API endpoints, handles data serialization, manages file transfers, and provides both blocking and non-blocking execution modes.

```mermaid
graph TB
    subgraph "Client Public API"
        Client["Client"]
        predict["predict()"]
        submit["submit()"]
        view_api["view_api()"]
        duplicate["duplicate()"]
    end
    
    subgraph "Internal Components"
        Endpoint["Endpoint"]
        Job["Job"]
        Communicator["Communicator"]
        JobStatus["JobStatus"]
    end
    
    subgraph "Backend Communication"
        SSE["SSE Stream<br/>(sse_url)"]
        API["API Route<br/>(api_url)"]
        Upload["Upload Route<br/>(upload_url)"]
        Heartbeat["Heartbeat Route<br/>(heartbeat_url)"]
    end
    
    Client --> predict
    Client --> submit
    Client --> view_api
    Client --> duplicate
    
    predict --> Endpoint
    submit --> Endpoint
    submit --> Job
    
    Endpoint --> Communicator
    Job --> Communicator
    Communicator --> JobStatus
    
    Endpoint --> SSE
    Endpoint --> API
    Endpoint --> Upload
    Client --> Heartbeat
```

**Sources:** [client/python/gradio_client/client.py:61-212]()

---

## Client Class Initialization

The `Client` class establishes a connection to a Gradio app, retrieves its configuration, and prepares API endpoints for invocation. Connections can be made to Hugging Face Spaces, temporary share URLs, or any hosted Gradio instance.

### Connection Workflow

```mermaid
sequenceDiagram
    participant User
    participant Client
    participant HFHub as "Hugging Face Hub"
    participant GradioApp as "Gradio App"
    
    User->>Client: Client(src, token)
    
    alt src is Space name
        Client->>HFHub: Resolve Space URL
        HFHub-->>Client: Space URL
        Client->>HFHub: Check Space state
        alt Building
            HFHub-->>Client: SpaceStage.BUILDING
            loop Wait for build
                Client->>HFHub: Poll space state
            end
        end
    end
    
    Client->>GradioApp: GET /config
    GradioApp-->>Client: App configuration
    
    Client->>GradioApp: GET /info
    GradioApp-->>Client: API endpoint info
    
    Client->>Client: Create Endpoint objects
    Client->>Client: Start heartbeat thread
    
    Client-->>User: Ready
```

**Sources:** [client/python/gradio_client/client.py:78-211]()

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `src` | `str` | Space name (e.g., `"abidlabs/whisper"`) or full URL |
| `token` | `str \| None` | HuggingFace token for private Spaces |
| `max_workers` | `int` | Max concurrent threads (default: 40) |
| `verbose` | `bool` | Print connection messages |
| `auth` | `tuple[str, str] \| None` | Basic auth credentials |
| `headers` | `dict[str, str] \| None` | Additional HTTP headers |
| `download_files` | `str \| Path \| False` | Directory for downloaded files |
| `ssl_verify` | `bool` | Whether to verify SSL certificates |
| `httpx_kwargs` | `dict[str, Any] \| None` | Additional `httpx` parameters |

**Sources:** [client/python/gradio_client/client.py:78-104]()

### Client Attributes

The `Client` instance maintains several key attributes after initialization:

```mermaid
classDiagram
    class Client {
        +str src
        +str session_hash
        +dict headers
        +dict cookies
        +dict endpoints
        +str protocol
        +ThreadPoolExecutor executor
        +Thread heartbeat
        +bool stream_open
        +dict pending_messages_per_event
        
        +predict() Any
        +submit() Job
        +view_api() dict|str|None
        +duplicate() Client
        +reset_session() None
        +close() None
    }
    
    class Endpoint {
        +Client client
        +int|str fn_index
        +dict dependency
        +str protocol
        +list parameters_info
        
        +make_end_to_end_fn() Callable
        +process_predictions() tuple
        +_upload_file() dict
    }
    
    Client "1" --> "*" Endpoint : contains
```

**Sources:** [client/python/gradio_client/client.py:61-217]()

---

## Core Prediction Methods

The Client provides two primary methods for invoking API endpoints: `predict()` for blocking calls and `submit()` for non-blocking execution with streaming support.

### predict() - Blocking Execution

The `predict()` method calls an endpoint and waits for the final result. It internally calls `submit().result()`.

```python
# Example usage
from gradio_client import Client

client = Client("gradio/calculator")
result = client.predict(5, "add", 4, api_name="/predict")
# Returns: 9.0
```

**Method Signature:**
```python
def predict(
    self,
    *args,
    api_name: str | None = None,
    fn_index: int | None = None,
    headers: dict[str, str] | None = None,
    **kwargs,
) -> Any
```

**Sources:** [client/python/gradio_client/client.py:471-498]()

### submit() - Non-Blocking Execution

The `submit()` method returns a `Job` object immediately, allowing asynchronous monitoring and result retrieval. This is essential for streaming endpoints and long-running predictions.

```python
# Example usage
job = client.submit(5, "add", 4, api_name="/predict")

# Monitor status
while not job.done():
    status = job.status()
    print(f"Status: {status.code}, ETA: {status.eta}s")
    
# Get result
result = job.result()
```

**Method Signature:**
```python
def submit(
    self,
    *args,
    api_name: str | None = None,
    fn_index: int | None = None,
    headers: dict[str, str] | None = None,
    result_callbacks: Callable | list[Callable] | None = None,
    **kwargs,
) -> Job
```

**Sources:** [client/python/gradio_client/client.py:511-591]()

### Argument Construction

The client supports both positional and keyword arguments. When keyword arguments are provided, they are matched against parameter names from the API info.

```mermaid
flowchart TD
    A["predict() called with<br/>args and kwargs"] --> B{Has parameters_info?}
    B -->|Yes| C["construct_args()"]
    B -->|No| D["Use args directly"]
    
    C --> E{Has kwargs?}
    E -->|Yes| F["Match kwargs to<br/>parameter_name"]
    E -->|No| G["Use args in order"]
    
    F --> H["Fill missing with<br/>parameter_default"]
    G --> H
    
    H --> I{All required<br/>params provided?}
    I -->|Yes| J["Execute endpoint"]
    I -->|No| K["Raise TypeError"]
```

**Sources:** [client/python/gradio_client/utils.py:1297-1373](), [client/python/gradio_client/client.py:542-547]()

---

## Job Status Monitoring

The `Job` class represents an asynchronous API call. It provides methods to check status, retrieve intermediate outputs, and cancel execution.

### Job Status Workflow

```mermaid
stateDiagram-v2
    [*] --> STARTING: submit()
    STARTING --> JOINING_QUEUE: Connect to SSE
    JOINING_QUEUE --> IN_QUEUE: Position assigned
    IN_QUEUE --> SENDING_DATA: Dequeued
    SENDING_DATA --> PROCESSING: Data received
    PROCESSING --> ITERATING: Generator yields
    ITERATING --> ITERATING: More outputs
    PROCESSING --> FINISHED: Complete
    ITERATING --> FINISHED: No more outputs
    
    STARTING --> CANCELLED: job.cancel()
    IN_QUEUE --> CANCELLED: job.cancel()
    PROCESSING --> CANCELLED: job.cancel()
    ITERATING --> CANCELLED: job.cancel()
    
    FINISHED --> [*]
    CANCELLED --> [*]
```

**Sources:** [client/python/gradio_client/utils.py:139-189]()

### Job Class Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `status()` | `StatusUpdate` | Current job status with progress info |
| `done()` | `bool` | Whether execution is complete |
| `result(timeout=None)` | `Any` | Blocks until complete, returns result |
| `outputs()` | `list[Any]` | All intermediate outputs from generator |
| `cancel()` | `None` | Cancels the job on the server |

**StatusUpdate Fields:**
- `code`: `Status` enum value (STARTING, IN_QUEUE, PROCESSING, etc.)
- `rank`: Position in queue (if queued)
- `queue_size`: Total queue size
- `eta`: Estimated time to completion (seconds)
- `progress_data`: List of `ProgressUnit` objects from `gr.Progress()`
- `success`: Whether execution succeeded
- `time`: Timestamp of status update

**Sources:** [client/python/gradio_client/utils.py:213-226]()

---

## Communication Protocols

The client supports multiple Server-Sent Events (SSE) protocol versions for real-time communication with Gradio apps. The protocol version is automatically determined from the app's configuration.

### SSE Protocol Versions

```mermaid
graph LR
    subgraph "Legacy"
        sse["sse<br/>(old protocol)"]
    end
    
    subgraph "Modern Protocols"
        sse_v1["sse_v1"]
        sse_v2["sse_v2<br/>(with diffs)"]
        sse_v2_1["sse_v2.1"]
        sse_v3["sse_v3<br/>(persistent stream)"]
    end
    
    sse --> sse_v1
    sse_v1 --> sse_v2
    sse_v2 --> sse_v2_1
    sse_v2_1 --> sse_v3
```

**Protocol Differences:**

| Protocol | URL | Data Sending | Streaming | Notes |
|----------|-----|--------------|-----------|-------|
| `sse` | `/queue/join` | POST to `/queue/data` | Yes | Legacy, single event |
| `sse_v1` | `/queue/data` | POST to `/queue/join` | Yes | Reversed URLs |
| `sse_v2` | `/queue/data` | POST to `/queue/join` | Yes | Supports diffs for efficiency |
| `sse_v2.1` | `/queue/data` | POST to `/queue/join` | Yes | Minor improvements |
| `sse_v3` | `/queue/data` | POST to `/queue/join` | Yes | Persistent stream, multiple events |

**Sources:** [client/python/gradio_client/client.py:163-165](), [client/python/gradio_client/utils.py:43-58]()

### Message Streaming Implementation

The client maintains a persistent SSE connection and distributes messages to active jobs:

```mermaid
sequenceDiagram
    participant Job1
    participant Job2
    participant Client
    participant SSE as "SSE Stream Thread"
    participant Server
    
    Job1->>Client: submit()
    Client->>Server: POST /queue/join (event_id_1)
    
    alt Stream not open
        Client->>SSE: Start stream_messages()
        SSE->>Server: GET /queue/data?session_hash=...
    end
    
    Server-->>SSE: msg: {event_id: event_id_1, ...}
    SSE->>Client: pending_messages_per_event[event_id_1].append(msg)
    Job1->>Client: Read messages for event_id_1
    
    Job2->>Client: submit()
    Client->>Server: POST /queue/join (event_id_2)
    
    Server-->>SSE: msg: {event_id: event_id_2, ...}
    SSE->>Client: pending_messages_per_event[event_id_2].append(msg)
    Job2->>Client: Read messages for event_id_2
```

**Sources:** [client/python/gradio_client/client.py:245-311](), [client/python/gradio_client/utils.py:484-569]()

---

## File Handling

The client provides comprehensive file upload and download capabilities, automatically managing temporary directories and handling various file sources.

### File Upload Process

All file paths must be wrapped with `handle_file()` before passing to the client:

```python
from gradio_client import Client, handle_file

client = Client("gradio/image_captioner")

# Local file
result = client.predict(handle_file("/path/to/image.jpg"))

# URL
result = client.predict(handle_file("https://example.com/image.jpg"))

# Multiple files
result = client.predict([
    handle_file("file1.txt"),
    handle_file("file2.txt")
])
```

**File Upload Flow:**

```mermaid
sequenceDiagram
    participant User
    participant Client
    participant Endpoint
    participant Server
    
    User->>Client: predict(handle_file("image.jpg"))
    Client->>Endpoint: Process arguments
    
    Endpoint->>Endpoint: Detect FileData objects
    
    alt Local file
        Endpoint->>Endpoint: Read file content
        Endpoint->>Server: POST /upload<br/>(multipart/form-data)
    else URL
        Endpoint->>Server: POST /upload<br/>(with URL)
    end
    
    Server-->>Endpoint: {path: "/file/...", url: "...", orig_name: "..."}
    
    Endpoint->>Server: POST /queue/join<br/>(with file metadata)
    Server-->>Client: Result with file paths
    
    alt download_files != False
        Client->>Server: GET file URL
        Server-->>Client: File content
        Client->>Client: Save to download_files dir
    end
```

**Sources:** [client/python/gradio_client/client.py:125-132]()

### File Download Configuration

The `download_files` parameter controls where output files are saved:

| Value | Behavior |
|-------|----------|
| `str` or `Path` | Download files to specified directory |
| `False` | Do not download; return `FileData` with remote path |
| Default | Use `GRADIO_TEMP_DIR` or system temp directory |

**Sources:** [client/python/gradio_client/client.py:88](), [client/python/gradio_client/client.py:55-57]()

---

## Session Management

The client maintains session state through a `session_hash` identifier and persistent heartbeat connection. This enables stateful applications using `gr.State` components.

### Session Lifecycle

```mermaid
graph TB
    Init["Client initialized"] --> GenHash["Generate session_hash<br/>(UUID)"]
    GenHash --> StartHB["Start heartbeat thread"]
    
    StartHB --> Active["Active session"]
    
    Active --> |"predict/submit"| SendData["Include session_hash<br/>in requests"]
    SendData --> Active
    
    Active --> |"reset_session()"| NewHash["Generate new<br/>session_hash"]
    NewHash --> RefreshHB["Refresh heartbeat"]
    RefreshHB --> Active
    
    Active --> |"close()"| StopHB["Kill heartbeat thread"]
    StopHB --> Closed["Session closed"]
```

**Sources:** [client/python/gradio_client/client.py:190](), [client/python/gradio_client/client.py:207-211](), [client/python/gradio_client/client.py:218-220](), [client/python/gradio_client/client.py:746-748]()

### Heartbeat Mechanism

The heartbeat thread maintains an open connection to prevent session timeout:

```python
def _stream_heartbeat(self):
    while True:
        url = self.heartbeat_url.format(session_hash=self.session_hash)
        with httpx.stream("GET", url, ...) as response:
            for _ in response.iter_lines():
                if self._refresh_heartbeat.is_set():
                    break  # Reset connection
                if self._kill_heartbeat.is_set():
                    return  # Shutdown
```

**Heartbeat Events:**
- `_refresh_heartbeat`: Triggered by `reset_session()` to restart connection
- `_kill_heartbeat`: Triggered by `close()` to terminate thread

**Sources:** [client/python/gradio_client/client.py:222-243]()

---

## API Introspection

The `view_api()` method provides programmatic access to endpoint information, including parameter types, defaults, and return values.

### API Information Structure

```python
client = Client("gradio/calculator")
api_info = client.view_api(return_format="dict")

# Structure:
{
    "named_endpoints": {
        "/predict": {
            "parameters": [
                {
                    "label": "num1",
                    "parameter_name": "num1",
                    "parameter_has_default": False,
                    "parameter_default": None,
                    "python_type": {"type": "int | float", "description": "numeric value"},
                    "component": "Number",
                    "example_input": "5"
                },
                # ... more parameters
            ],
            "returns": [
                {
                    "label": "output",
                    "python_type": {"type": "int | float"},
                    "component": "Number"
                }
            ]
        }
    },
    "unnamed_endpoints": {
        0: { /* endpoint info */ }
    }
}
```

**Sources:** [client/python/gradio_client/client.py:643-744]()

### Endpoint Discovery

```mermaid
flowchart TD
    A["Client initialized"] --> B["GET /info?serialize=False"]
    B --> C{App version?}
    
    C -->|">= 3.36.1"| D["Use /info route"]
    C -->|"< 3.36.1"| E["POST to space-fetcher<br/>service"]
    
    D --> F["Filter by api_visibility"]
    E --> F
    
    F --> G["Create named_endpoints<br/>and unnamed_endpoints"]
    
    G --> H["Store in self._info"]
    
    H --> I["Create Endpoint objects<br/>in self.endpoints"]
    
    I --> J{Endpoint has api_name?}
    J -->|Yes| K["endpoints[api_name]"]
    J -->|No| L["endpoints[fn_index]"]
```

**Sources:** [client/python/gradio_client/client.py:593-641](), [client/python/gradio_client/client.py:192-197]()

---

## Space Duplication

The `Client.duplicate()` class method creates a persistent copy of a Hugging Face Space under your account, with configurable hardware and secrets.

### Duplication Workflow

```mermaid
sequenceDiagram
    participant User
    participant Client
    participant HFHub as "Hugging Face Hub"
    
    User->>Client: duplicate(from_id, token, hardware, ...)
    
    Client->>HFHub: get_space_runtime(from_id)
    HFHub-->>Client: Original space info
    
    Client->>HFHub: get_space_runtime(to_id)
    
    alt Space already exists
        HFHub-->>Client: Space info
        Client->>User: Print "Using existing Space"
    else Space not found
        HFHub-->>Client: RepositoryNotFoundError
        Client->>HFHub: duplicate_space(from_id, to_id, private)
        HFHub-->>Client: Space created
        
        opt Secrets provided
            loop For each secret
                Client->>HFHub: add_space_secret(key, value)
            end
        end
    end
    
    opt Hardware upgrade
        Client->>HFHub: request_space_hardware(hardware)
        Client->>HFHub: set_space_timeout(sleep_timeout)
    end
    
    Client->>Client: Create new Client(to_id)
    Client-->>User: Return client
```

**Sources:** [client/python/gradio_client/client.py:352-463]()

### Hardware Options

| Hardware Tier | Value | Notes |
|---------------|-------|-------|
| CPU Basic | `"cpu-basic"` | Free tier |
| CPU Upgrade | `"cpu-upgrade"` | Paid |
| T4 Small | `"t4-small"` | GPU |
| T4 Medium | `"t4-medium"` | GPU |
| A10G Small | `"a10g-small"` | GPU |
| A10G Large | `"a10g-large"` | GPU |
| A100 Large | `"a100-large"` | GPU |

**Sources:** [client/python/gradio_client/client.py:359-367]()

---

## Authentication

The client supports multiple authentication mechanisms for accessing protected Gradio apps and private Hugging Face Spaces.

### Authentication Methods

```mermaid
graph TB
    subgraph "Authentication Types"
        HFToken["Hugging Face Token<br/>(token parameter)"]
        BasicAuth["Basic Auth<br/>(auth parameter)"]
        CustomHeaders["Custom Headers<br/>(headers parameter)"]
    end
    
    subgraph "Header Construction"
        HFToken --> |"Authorization"| HFHeader["x-hf-authorization:<br/>Bearer {token}"]
        BasicAuth --> |"Login POST"| Cookies["Cookies"]
        CustomHeaders --> |"Merge"| AllHeaders["self.headers"]
    end
    
    HFHeader --> Request["HTTP Requests"]
    Cookies --> Request
    AllHeaders --> Request
```

**Authentication Priority:**
1. Custom headers override default headers
2. Basic auth triggers login flow, stores cookies
3. HF token is sent as `x-hf-authorization` header

**Sources:** [client/python/gradio_client/client.py:109-118](), [client/python/gradio_client/client.py:159-160]()

### ZeroGPU Header Forwarding

For Spaces using ZeroGPU, the client can forward the `x-ip-token` header to track quota usage:

```python
def add_zero_gpu_headers(self, headers: dict[str, str]) -> dict[str, str]:
    if not self.space_id:
        return headers
    try:
        from gradio.context import LocalContext
        request = LocalContext.request.get(None)
        if request and "x-ip-token" in request.headers:
            headers["x-ip-token"] = request.headers["x-ip-token"]
    except ImportError:
        pass
    return headers
```

This method must be called from within a Gradio app's event listener to access the request context.

**Sources:** [client/python/gradio_client/client.py:750-769]()

---

## Error Handling

The client defines specific exception types for different failure scenarios:

| Exception | Module | Raised When |
|-----------|--------|-------------|
| `QueueError` | `utils` | Queue is full or request rejected |
| `InvalidAPIEndpointError` | `utils` | Invalid `api_name` or `fn_index` |
| `AuthenticationError` | `exceptions` | Authentication failed |
| `AppError` | `exceptions` | Server raised an error during processing |
| `ValidationError` | `exceptions` | Input validation failed |

**Server Error Propagation:**

When a Gradio app raises an exception with `show_error=True` or uses `gr.Error`, the client re-raises the same exception:

```python
try:
    result = client.predict("invalid", api_name="/divide_by_zero")
except Exception as e:
    print(f"Server error: {e}")
    # Prints the actual error message from the server
```

**Sources:** [client/python/gradio_client/utils.py:98-120](), [client/python/gradio_client/exceptions.py:1-30]()

---

## Dependencies

The client has minimal required dependencies to maximize portability:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `httpx` | `>=0.24.1,<1.0` | HTTP client with streaming support |
| `huggingface_hub` | `>=0.33.5,<2.0` | Space management and authentication |
| `fsspec` | (implicit) | File system abstraction |
| `packaging` | (from gradio) | Version parsing |

**Sources:** [requirements.txt:9-10]()

---

## Usage Examples

### Basic Prediction
```python
from gradio_client import Client

client = Client("gradio/calculator")
result = client.predict(5, "add", 4, api_name="/predict")
print(result)  # 9.0
```

### Streaming Output
```python
client = Client("gradio/text_generator")

for partial_result in client.submit("Write a story", api_name="/generate"):
    print(partial_result, end="")
```

### Progress Monitoring
```python
job = client.submit("long_computation", api_name="/process")

while not job.done():
    status = job.status()
    if status.progress_data:
        for progress in status.progress_data:
            print(f"{progress.desc}: {progress.index}/{progress.length}")
    time.sleep(0.5)

result = job.result()
```

### File Handling
```python
from gradio_client import Client, handle_file

client = Client("gradio/image_classifier")

result = client.predict(
    handle_file("https://example.com/dog.jpg"),
    api_name="/classify"
)
print(result)  # {"label": "dog", "confidence": 0.95}
```

### Space Duplication
```python
client = Client.duplicate(
    "gradio/whisper",
    token=HF_TOKEN,
    private=True,
    hardware="t4-small",
    secrets={"API_KEY": "secret_value"}
)

result = client.predict(handle_file("audio.mp3"))
```

**Sources:** [client/python/test/test_client.py:52-582]()

---

# Page: JavaScript Client

# JavaScript Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/smooth-gifts-accept.md](.changeset/smooth-gifts-accept.md)
- [client/js/src/client.ts](client/js/src/client.ts)
- [client/js/src/globals.d.ts](client/js/src/globals.d.ts)
- [client/js/src/helpers/api_info.ts](client/js/src/helpers/api_info.ts)
- [client/js/src/helpers/init_helpers.ts](client/js/src/helpers/init_helpers.ts)
- [client/js/src/test/api_info.test.ts](client/js/src/test/api_info.test.ts)
- [client/js/src/test/handlers.ts](client/js/src/test/handlers.ts)
- [client/js/src/test/init_helpers.test.ts](client/js/src/test/init_helpers.test.ts)
- [client/js/src/test/typing.test.ts](client/js/src/test/typing.test.ts)
- [client/js/src/test/upload_files.test.ts](client/js/src/test/upload_files.test.ts)
- [client/js/src/types.ts](client/js/src/types.ts)
- [client/js/src/utils/duplicate.ts](client/js/src/utils/duplicate.ts)
- [client/js/src/utils/predict.ts](client/js/src/utils/predict.ts)
- [client/js/src/utils/submit.ts](client/js/src/utils/submit.ts)
- [globals.d.ts](globals.d.ts)
- [gradio/server_messages.py](gradio/server_messages.py)
- [js/statustracker/package.json](js/statustracker/package.json)
- [js/statustracker/static/ToastContent.svelte](js/statustracker/static/ToastContent.svelte)

</details>



## Purpose and Scope

The JavaScript Client (`@gradio/client`) is a TypeScript/JavaScript library that enables programmatic interaction with Gradio applications from browser or Node.js environments. It provides a client-side API for connecting to Gradio apps, making predictions, handling file uploads, and receiving real-time event streams.

This document covers the JavaScript client implementation. For the Python client, see [Python Client](#4.1). For information about the backend routes that this client communicates with, see [Routes and Server](#2.5).

---

## Client Class Architecture

The `Client` class is the primary interface for interacting with Gradio applications. It manages connection state, configuration, API metadata, authentication, and provides methods for making predictions.

```mermaid
classDiagram
    class Client {
        +String app_reference
        +ClientOptions options
        +Config config
        +ApiInfo api_info
        +String session_hash
        +String jwt
        +EventSource stream_instance
        +connect(app_reference, options) Client
        +predict(endpoint, data) Promise
        +submit(endpoint, data) SubmitIterable
        +view_api() ApiInfo
        +upload_files(root_url, files) Promise
        +fetch(input, init) Promise
        +stream(url) EventSource
        +component_server(component_id, fn_name, data) Promise
        +close() void
        -init() Promise
        -resolve_config(endpoint) Promise
        -resolve_cookies() Promise
        -resolve_heartbeat(config) Promise
    }
    
    class ClientOptions {
        +token
        +status_callback
        +auth
        +events
        +headers
        +query_params
        +session_hash
    }
    
    class Config {
        +dependencies Dependency[]
        +components ComponentMeta[]
        +String root
        +String protocol
        +String api_prefix
        +Boolean connect_heartbeat
    }
    
    class ApiInfo {
        +named_endpoints
        +unnamed_endpoints
    }
    
    Client --> ClientOptions
    Client --> Config
    Client --> ApiInfo
```

**Key Properties:**

- **app_reference** [client/js/src/client.ts:45](): Space name (e.g., "hmb/hello_world") or direct URL
- **config** [client/js/src/client.ts:49](): App configuration fetched from `/config` endpoint
- **api_info** [client/js/src/client.ts:51](): API metadata from `/info` endpoint containing parameter/return types
- **session_hash** [client/js/src/client.ts:53](): Unique session identifier for tracking events
- **jwt** [client/js/src/client.ts:54](): JSON Web Token for authenticated Spaces
- **stream_instance** [client/js/src/client.ts:68](): EventSource for SSE communication

Sources: [client/js/src/client.ts:44-70](), [client/js/src/types.ts:159-207](), [client/js/src/types.ts:319-328]()

---

## Connection and Initialization

The client connects to Gradio apps through a multi-step initialization process that resolves the endpoint, fetches configuration, and establishes authentication.

### Connection Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Client
    participant process_endpoint
    participant resolve_config
    participant resolve_heartbeat
    participant view_api
    participant Backend

    User->>Client: Client.connect(app_reference, options)
    Client->>Client: new Client(app_reference, options)
    Client->>Client: init()
    
    alt options.auth provided
        Client->>Client: resolve_cookies()
        Client->>Backend: POST /login
        Backend-->>Client: Set-Cookie header
    end
    
    Client->>Client: _resolve_config()
    Client->>process_endpoint: process_endpoint(app_reference)
    
    alt app_reference is HF Space name
        process_endpoint->>Backend: GET /api/spaces/{space}/host
        Backend-->>process_endpoint: { host, subdomain }
    end
    
    process_endpoint-->>Client: { http_protocol, host, space_id }
    
    Client->>resolve_config: resolve_config(endpoint)
    resolve_config->>Backend: GET {endpoint}/config
    Backend-->>resolve_config: Config object
    resolve_config-->>Client: config
    
    Client->>resolve_heartbeat: _resolve_heartbeat(config)
    
    alt config.connect_heartbeat
        resolve_heartbeat->>Backend: GET /heartbeat/{session_hash} (SSE)
        Backend-->>resolve_heartbeat: EventSource stream
    end
    
    resolve_heartbeat-->>Client: void
    
    Client->>view_api: view_api()
    view_api->>Backend: GET /info
    Backend-->>view_api: ApiInfo
    view_api-->>Client: api_info
    
    Client-->>User: Client instance
```

**Initialization Steps:**

1. **Process Endpoint** [client/js/src/helpers/api_info.ts:20-72](): Resolves app reference to protocol, host, and space_id
   - HuggingFace Space names (e.g., "hmb/hello_world") → fetch host from HF API
   - Direct URLs (e.g., "https://example.hf.space") → parse directly
   
2. **Resolve Configuration** [client/js/src/helpers/init_helpers.ts:67-125](): Fetches `/config` endpoint
   - Returns `Config` object with components, dependencies, and app settings
   - Handles authentication errors (401) and authorization

3. **Resolve Heartbeat** [client/js/src/client.ts:226-262](): Establishes persistent connection if needed
   - Connects to `/heartbeat/{session_hash}` via SSE
   - Obtains JWT token for authenticated Spaces

4. **View API** [client/js/src/utils/view_api.ts:7-57](): Fetches `/info` endpoint
   - Transforms `ApiInfo<ApiData>` to `ApiInfo<JsApiData>`
   - Maps endpoint names to dependency IDs

Sources: [client/js/src/client.ts:213-224](), [client/js/src/client.ts:316-358](), [client/js/src/helpers/api_info.ts:20-72](), [client/js/src/helpers/init_helpers.ts:67-125](), [client/js/src/utils/view_api.ts:7-57]()

### Endpoint Resolution

```mermaid
graph TB
    app_ref["app_reference"]
    
    app_ref --> is_space_name{RE_SPACE_NAME<br/>test?}
    app_ref --> is_space_domain{RE_SPACE_DOMAIN<br/>test?}
    
    is_space_name -->|Yes| fetch_host["fetch HF API<br/>/api/spaces/{space}/host"]
    fetch_host --> return_space["return {<br/>space_id: app_reference,<br/>host, http_protocol, ws_protocol<br/>}"]
    
    is_space_domain -->|Yes| parse_domain["parse domain<br/>extract space_id from host"]
    parse_domain --> return_domain["return {<br/>space_id: extracted,<br/>host, http_protocol, ws_protocol<br/>}"]
    
    is_space_name -->|No| is_space_domain
    is_space_domain -->|No| parse_url["determine_protocol()<br/>parse URL"]
    parse_url --> return_url["return {<br/>space_id: false,<br/>host, http_protocol, ws_protocol<br/>}"]
```

Sources: [client/js/src/helpers/api_info.ts:17-72](), [client/js/src/helpers/init_helpers.ts:213-235]()

---

## Making Predictions

The client provides two methods for invoking backend functions: `predict()` for simple request-response and `submit()` for streaming events.

### Predict vs Submit

| Feature | `predict()` | `submit()` |
|---------|-------------|------------|
| Return Type | `Promise<PredictReturn>` | `AsyncIterable<GradioEvent>` |
| Event Streaming | No | Yes |
| Cancellation | Not supported | `cancel()` method |
| Progress Updates | No | Yes (status events) |
| Generator Support | Single final result | Intermediate outputs |
| Use Case | Simple functions | Long-running, streaming, or generator functions |

Sources: [client/js/src/types.ts:84-88](), [client/js/src/types.ts:77-82](), [client/js/src/types.ts:102-109]()

### Prediction Flow

```mermaid
sequenceDiagram
    participant User
    participant Client
    participant submit
    participant handle_blob
    participant post_data
    participant Backend
    participant open_stream
    participant fire_event

    User->>Client: submit(endpoint, data, event_data)
    Client->>submit: submit.call(this, endpoint, data)
    
    submit->>submit: get_endpoint_info(api_info, endpoint)
    Note over submit: Resolve fn_index, endpoint_info, dependency
    
    submit->>submit: map_data_to_params(data, endpoint_info)
    Note over submit: Map positional/keyword args to parameters
    
    submit->>handle_blob: handle_blob(root, resolved_data, endpoint_info)
    Note over handle_blob: Upload files and convert blobs
    handle_blob->>Backend: upload_files() if needed
    handle_blob-->>submit: processed payload
    
    submit->>submit: handle_payload(payload, dependency, components)
    Note over submit: Apply component preprocessing
    
    alt skip_queue(fn_index, config)
        submit->>post_data: POST /run/{endpoint}
        Backend-->>post_data: { data, render_config }
        post_data-->>submit: [output, status_code]
        submit->>fire_event: fire_event({ type: "data", data })
        submit->>fire_event: fire_event({ type: "status", stage: "complete" })
    else queue enabled
        submit->>post_data: POST /queue/join
        Backend-->>post_data: { event_id }
        post_data-->>submit: event_id
        
        submit->>submit: event_callbacks[event_id] = callback
        submit->>open_stream: open_stream() if not stream_status.open
        
        loop SSE messages
            Backend->>open_stream: SSE message { msg, event_id, data }
            open_stream->>submit: callback(message)
            submit->>submit: handle_message(data, last_status)
            
            alt msg: "process_generating"
                submit->>fire_event: fire_event({ type: "status", stage: "generating" })
                submit->>fire_event: fire_event({ type: "data", data })
            else msg: "process_completed"
                submit->>fire_event: fire_event({ type: "data", data })
                submit->>fire_event: fire_event({ type: "status", stage: "complete" })
                submit->>submit: close()
            else msg: "estimation"
                submit->>fire_event: fire_event({ type: "status", stage: "pending", position, eta })
            end
        end
    end
    
    submit-->>User: AsyncIterable<GradioEvent>
    
    loop User iteration
        User->>submit: for await (event of iterator)
        submit-->>User: { type, data, endpoint, fn_index }
    end
```

Sources: [client/js/src/utils/submit.ts:31-699](), [client/js/src/helpers/api_info.ts:426-477]()

### Data Mapping

The client automatically maps input data to the correct parameter positions using `map_data_to_params()`:

**Positional Arguments (Array):**
```typescript
// Data provided as array
client.predict("/predict", [input1, input2, input3])
// → Passed directly to backend
```

**Keyword Arguments (Object):**
```typescript
// Data provided as object
client.predict("/predict", { 
  param1: input1, 
  param3: input3 
  // param2 omitted, uses parameter_default if available
})
// → Resolved to [input1, param2_default, input3]
```

The mapping process [client/js/src/helpers/api_info.ts:426-477]():
1. Validates all provided keys match parameter names
2. Uses `parameter_default` for optional parameters not provided
3. Throws error if required parameters are missing
4. Maintains correct parameter order based on endpoint_info

Sources: [client/js/src/helpers/api_info.ts:426-477](), [client/js/src/utils/submit.ts:63-70]()

---

## Event Streaming System

The client uses Server-Sent Events (SSE) for real-time communication with the backend, supporting multiple concurrent event streams.

### SSE Architecture

```mermaid
graph TB
    subgraph "Client State"
        stream_status["stream_status<br/>{ open: boolean }"]
        stream_instance["stream_instance<br/>EventSource"]
        event_callbacks["event_callbacks<br/>Record&lt;event_id, callback&gt;"]
        pending_stream_messages["pending_stream_messages<br/>Record&lt;event_id, messages[]&gt;"]
        unclosed_events["unclosed_events<br/>Set&lt;event_id&gt;"]
    end
    
    subgraph "Stream Connection"
        open_stream["open_stream()"]
        stream_method["stream(url)"]
        readable_stream["readable_stream()"]
        
        open_stream --> stream_method
        stream_method --> readable_stream
        readable_stream --> stream_instance
    end
    
    subgraph "Message Handling"
        onmessage["stream.onmessage"]
        handle_message["handle_message(data)"]
        
        stream_instance --> onmessage
        onmessage --> handle_message
        
        handle_message -->|event_id exists| callback["event_callbacks[event_id](data)"]
        handle_message -->|no event_id| broadcast["broadcast to all callbacks"]
        handle_message -->|callback not ready| queue["pending_stream_messages[event_id].push(data)"]
    end
    
    subgraph "Protocol Support"
        sse_v3["sse_v3<br/>Latest protocol"]
        sse_v2["sse_v2/sse_v2.1<br/>Diff streaming"]
        sse_v1["sse_v1<br/>Basic SSE"]
        sse["sse<br/>Legacy"]
        
        protocol["config.protocol"] --> sse_v3
        protocol --> sse_v2
        protocol --> sse_v1
        protocol --> sse
    end
```

Sources: [client/js/src/utils/stream.ts:5-89](), [client/js/src/client.ts:59-68](), [client/js/src/utils/submit.ts:387-617]()

### Event Types and Message Flow

```mermaid
graph LR
    subgraph "Backend Messages"
        estimation["estimation<br/>{ rank, queue_size, rank_eta }"]
        process_starts["process_starts<br/>{ eta }"]
        process_generating["process_generating<br/>{ output, progress_data }"]
        process_streaming["process_streaming<br/>{ output, time_limit }"]
        process_completed["process_completed<br/>{ output, success }"]
        progress["progress<br/>{ progress_data }"]
        log["log<br/>{ log, level, title }"]
        heartbeat["heartbeat"]
        close_stream["close_stream"]
        unexpected_error["unexpected_error<br/>{ message }"]
    end
    
    subgraph "Client Event Types"
        status_event["StatusMessage<br/>{ type: 'status', stage, queue }"]
        data_event["PayloadMessage<br/>{ type: 'data', data }"]
        log_event["LogMessage<br/>{ type: 'log', log }"]
        render_event["RenderMessage<br/>{ type: 'render', data }"]
    end
    
    estimation --> status_event
    process_starts --> status_event
    process_generating --> status_event
    process_generating --> data_event
    process_streaming --> status_event
    process_streaming --> data_event
    process_completed --> status_event
    process_completed --> data_event
    progress --> status_event
    log --> log_event
    heartbeat --> skip["Ignored"]
    close_stream --> close["close_stream()"]
    unexpected_error --> status_event
```

The `handle_message()` function [client/js/src/helpers/api_info.ts:234-401]() transforms backend messages into typed client events. Each message type maps to specific event properties:

- **estimation**: Updates queue position and ETA
- **process_generating**: Fires both status (stage="generating") and data events
- **process_completed**: Fires final data event and status (stage="complete" or "error")
- **progress**: Updates progress_data without changing stage
- **log**: Fires log event with message and level

Sources: [client/js/src/helpers/api_info.ts:234-401](), [client/js/src/types.ts:342-355](), [client/js/src/types.ts:375-426]()

### Stream Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    
    Disconnected --> Connecting: open_stream()
    Connecting --> Connected: stream.onopen
    Connected --> Listening: register event_callbacks[event_id]
    
    Listening --> ReceivingMessages: stream.onmessage
    ReceivingMessages --> Listening: callback(data)
    
    Listening --> Closing: close() or close_stream message
    Closing --> Disconnected: abort_controller.abort()
    
    Connected --> Error: stream.onerror
    Error --> Disconnected: broadcast error to callbacks
    
    note right of Listening
        Multiple event_ids can be
        registered simultaneously for
        concurrent requests
    end note
```

Sources: [client/js/src/utils/stream.ts:5-99](), [client/js/src/utils/submit.ts:605-617]()

### Diff Streaming (SSE v2+)

For generator functions, SSE v2/v2.1/v3 protocols support diff streaming to reduce payload size:

```mermaid
graph TB
    first_msg["First message<br/>data = full output"]
    pending_diff_streams["pending_diff_streams[event_id] = data"]
    
    subsequent_msg["Subsequent message<br/>data = diff array"]
    apply_diff["apply_diff_stream()"]
    apply_edit["apply_edit(target, path, action, value)"]
    
    first_msg --> pending_diff_streams
    subsequent_msg --> apply_diff
    apply_diff --> apply_edit
    
    subgraph "Diff Actions"
        replace["replace: set path to value"]
        append["append: concatenate value"]
        add["add: insert value at path"]
        delete["delete: remove at path"]
    end
    
    apply_edit --> replace
    apply_edit --> append
    apply_edit --> add
    apply_edit --> delete
```

Diff format: `[action, path, value][]` where:
- **action**: "replace", "append", "add", "delete"
- **path**: Array of keys/indices to navigate to target
- **value**: New value to apply

Sources: [client/js/src/utils/stream.ts:101-178](), [client/js/src/utils/submit.ts:538-544]()

---

## File Upload System

The client handles file uploads through a multi-step process that validates, chunks, and tracks upload progress.

### Upload Flow

```mermaid
sequenceDiagram
    participant User
    participant handle_blob
    participant upload
    participant prepare_files
    participant upload_files
    participant Backend

    User->>handle_blob: handle_blob(endpoint, data, endpoint_info)
    
    loop each parameter
        handle_blob->>handle_blob: is Blob/File?
        
        alt is file type
            handle_blob->>upload: upload(file_data, root_url, upload_id)
            
            upload->>prepare_files: prepare_files(files, is_stream)
            Note over prepare_files: Convert to FileData[]<br/>with data URLs or buffers
            prepare_files-->>upload: FileData[]
            
            upload->>upload: check file sizes vs max_file_size
            
            upload->>upload_files: upload_files(root_url, files, upload_id)
            
            loop chunks of 1000 files
                upload_files->>Backend: POST /upload<br/>FormData with files
                Backend-->>upload_files: [file paths...]
            end
            
            upload_files-->>upload: { files: [paths] }
            
            upload->>upload: update FileData with server paths
            upload-->>handle_blob: updated FileData
        else not file
            handle_blob->>handle_blob: keep original value
        end
    end
    
    handle_blob-->>User: processed data array
```

Sources: [client/js/src/utils/handle_blob.ts](), [client/js/src/utils/upload_files.ts:5-52](), [client/js/src/upload.ts]()

### FileData Structure

```mermaid
classDiagram
    class FileData {
        +String name
        +String orig_name
        +Number size
        +String data
        +File blob
        +Boolean is_file
        +String mime_type
        +String alt_text
    }
    
    class Command {
        +String type = "command"
        +String command
        +Object meta
        +FileData fileData
    }
    
    FileData --> Command: can be wrapped in
```

The `FileData` interface [client/js/src/types.ts:330-339]() represents file metadata:
- **name**: Server path after upload (e.g., "/file=abc123.jpg")
- **orig_name**: Original filename from user
- **data**: Data URL (browser) or base64 string (Node.js)
- **blob**: Original File/Blob object
- **size**: File size in bytes
- **mime_type**: MIME type string

The `Command` class [client/js/src/types.ts:55-73]() is used for local file system operations (Node.js only).

Sources: [client/js/src/types.ts:330-339](), [client/js/src/types.ts:55-73]()

### Upload Progress Tracking

The client supports upload progress tracking via SSE endpoint `/upload_progress`:

```mermaid
graph TB
    upload_id["upload_id<br/>Unique identifier"]
    
    Component["Frontend Component"] -->|pass upload_id| UploadProgress["UploadProgress.svelte"]
    UploadProgress -->|stream_handler| stream["stream(/upload_progress?upload_id=...)"]
    
    stream -->|SSE messages| onmessage["stream.onmessage"]
    
    onmessage -->|parse| update_progress["Update progress:<br/>{ orig_name, chunk_size }"]
    update_progress --> files_with_progress["files_with_progress[]<br/>Track per-file progress"]
    
    files_with_progress --> calculate["calculateTotalProgress()"]
    calculate --> css_var["CSS var:<br/>--upload-progress-width"]
```

Sources: [js/upload/src/UploadProgress.svelte:1-189]()

---

## Type System

The client uses TypeScript for type safety and provides comprehensive type definitions for all API interactions.

### Core Type Hierarchy

```mermaid
classDiagram
    class ApiData {
        +String label
        +String parameter_name
        +Any parameter_default
        +Boolean parameter_has_default
        +Object type
        +String component
        +String serializer
        +Object python_type
    }
    
    class JsApiData {
        +String label
        +String parameter_name
        +Any parameter_default
        +Boolean parameter_has_default
        +String type
        +String description
        +String component
        +String serializer
        +Object python_type
    }
    
    class EndpointInfo {
        +T[] parameters
        +T[] returns
        +DependencyTypes type
    }
    
    class ApiInfo {
        +Record~String, EndpointInfo~ named_endpoints
        +Record~String, EndpointInfo~ unnamed_endpoints
    }
    
    class Config {
        +Dependency[] dependencies
        +ComponentMeta[] components
        +String root
        +String protocol
        +String api_prefix
        +Boolean connect_heartbeat
        +Record pages
    }
    
    class Dependency {
        +Number id
        +Number[][] targets
        +Number[] inputs
        +Number[] outputs
        +Boolean backend_fn
        +String trigger
        +String api_name
        +DependencyTypes types
        +String connection
    }
    
    ApiInfo --> EndpointInfo
    EndpointInfo --> ApiData: server format
    EndpointInfo --> JsApiData: client format
    Config --> Dependency
    Config --> ComponentMeta
```

Sources: [client/js/src/types.ts:7-44](), [client/js/src/types.ts:159-207](), [client/js/src/types.ts:249-286]()

### Event Type System

```mermaid
graph TB
    GradioEvent["GradioEvent<br/>(Union type)"]
    
    GradioEvent --> StatusMessage["StatusMessage<br/>type: 'status'"]
    GradioEvent --> PayloadMessage["PayloadMessage<br/>type: 'data'"]
    GradioEvent --> LogMessage["LogMessage<br/>type: 'log'"]
    GradioEvent --> RenderMessage["RenderMessage<br/>type: 'render'"]
    
    StatusMessage --> Status["Status {<br/>stage, queue, message,<br/>progress_data, eta<br/>}"]
    PayloadMessage --> Payload["Payload {<br/>fn_index, data,<br/>event_data, trigger_id<br/>}"]
    LogMessage --> Log["Log {<br/>log, level, title<br/>}"]
    RenderMessage --> Render["Render {<br/>components, layout,<br/>dependencies<br/>}"]
```

The `GradioEvent` type [client/js/src/types.ts:352-354]() is a discriminated union that allows type-safe event handling:

```typescript
for await (const event of client.submit("/predict", data)) {
  switch (event.type) {
    case "status":
      // event is StatusMessage
      console.log(event.stage, event.eta);
      break;
    case "data":
      // event is PayloadMessage
      console.log(event.data);
      break;
    case "log":
      // event is LogMessage
      console.log(event.log, event.level);
      break;
  }
}
```

Sources: [client/js/src/types.ts:342-426](), [client/js/src/types.ts:375-399]()

### Type Transformations

The client transforms Python API types to JavaScript-friendly types:

| Python Serializer | Component | Parameter Type | Return Type |
|------------------|-----------|----------------|-------------|
| JSONSerializable | Any | `any` | `any` |
| FileSerializable | Any | `Blob \| File \| Buffer` | `{ name, data, size, ... }` |
| FileSerializable (array) | Any | `(Blob \| File \| Buffer)[]` | `{ name, data, ... }[]` |
| Image | Image | `Blob \| File \| Buffer` | `string` (URL) |
| ListStringSerializable | Any | `string[]` | `string[]` |
| GallerySerializable | Gallery | `[(Blob \| File \| Buffer), string?][]` | `[{ name, data, ... }, string?][]` |

The `transform_api_info()` function [client/js/src/helpers/api_info.ts:86-176]() applies these transformations when processing the `/info` endpoint response.

Sources: [client/js/src/helpers/api_info.ts:86-176](), [client/js/src/helpers/api_info.ts:178-231]()

---

## Authentication

The client supports two authentication mechanisms: HuggingFace tokens and HTTP basic authentication.

### Authentication Methods

```mermaid
graph TB
    subgraph "Token Authentication"
        token["options.token<br/>(hf_xxx)"]
        token --> header_auth["Authorization:<br/>Bearer {token}"]
        header_auth --> all_requests["Applied to all<br/>fetch() requests"]
        
        token --> jwt_flow["JWT for Spaces"]
        jwt_flow --> get_jwt["get_jwt(space_id, token)"]
        get_jwt --> jwt_endpoint["GET /api/spaces/{space}/jwt"]
        jwt_endpoint --> jwt_stored["Store in client.jwt"]
        jwt_stored --> sign_param["Add __sign param<br/>to SSE URLs"]
    end
    
    subgraph "Basic Authentication"
        basic_auth["options.auth<br/>[username, password]"]
        basic_auth --> resolve_cookies["resolve_cookies()"]
        resolve_cookies --> login_endpoint["POST /login<br/>FormData"]
        login_endpoint --> set_cookie["Set-Cookie header"]
        set_cookie --> parse_cookies["parse_and_set_cookies()"]
        parse_cookies --> client_cookies["client.cookies"]
        client_cookies --> cookie_header["Cookie header<br/>in all requests"]
    end
```

**Token Authentication Flow:**
1. Provided via `ClientOptions.token` [client/js/src/types.ts:319-328]()
2. Added to all requests as `Authorization: Bearer {token}` header
3. For HuggingFace Spaces, exchanged for JWT via `/api/spaces/{space}/jwt` [client/js/src/helpers/init_helpers.ts:35-54]()
4. JWT added as `__sign` query parameter to SSE connections [client/js/src/client.ts:252-255]()

**Basic Authentication Flow:**
1. Provided via `ClientOptions.auth` as `[username, password]` tuple
2. Client calls `resolve_cookies()` [client/js/src/helpers/init_helpers.ts:156-177]()
3. POSTs credentials to `/login` endpoint as FormData
4. Parses `Set-Cookie` header and stores in `client.cookies` [client/js/src/client.ts:492-494]()
5. Appends cookies to all subsequent requests [client/js/src/client.ts:110-122]()

Sources: [client/js/src/helpers/init_helpers.ts:35-54](), [client/js/src/helpers/init_helpers.ts:156-211](), [client/js/src/client.ts:110-147](), [client/js/src/client.ts:252-255]()

### Cookie Management

```mermaid
graph LR
    raw_cookie["Set-Cookie header<br/>'token1=abc; Path=/; token2=def'"]
    
    raw_cookie --> parse["parse_and_set_cookies()"]
    parse --> split["Split by comma"]
    split --> extract["Extract name=value pairs"]
    extract --> cookies_array["['token1=abc', 'token2=def']"]
    
    cookies_array --> join["join('; ')"]
    join --> cookie_string["'token1=abc; token2=def'"]
    
    cookie_string --> set_cookies["client.set_cookies()"]
    set_cookies --> client_cookies["client.cookies"]
    
    client_cookies --> fetch_method["client.fetch()"]
    fetch_method --> append_header["headers.append('Cookie', cookies)"]
```

Sources: [client/js/src/helpers/init_helpers.ts:237-247](), [client/js/src/client.ts:492-494](), [client/js/src/client.ts:110-122]()

---

## Component Server Integration

The client supports invoking server-side component methods via the `/component_server` endpoint:

```mermaid
sequenceDiagram
    participant Component
    participant Client
    participant Backend
    
    Component->>Client: component_server(component_id, fn_name, data)
    
    Note over Client: Build request based on data type
    
    alt data has binary field
        Client->>Client: Create FormData
        Client->>Client: Append component_id, fn_name, session_hash
        Client->>Client: Append data fields
    else plain data
        Client->>Client: Create JSON body<br/>{ data, component_id, fn_name, session_hash }
    end
    
    Client->>Backend: POST /component_server/
    Note over Backend: Execute component method
    Backend-->>Client: JSON response
    Client-->>Component: Return output
```

The `component_server()` method [client/js/src/client.ts:411-490]() allows components to invoke backend methods:
- Used for interactive component features (e.g., dataframe cell updates)
- Supports both JSON and FormData requests
- Uses component's `root_url` if specified, otherwise falls back to app root
- Includes authentication headers and session tracking

Sources: [client/js/src/client.ts:411-490]()

---

## Reconnection and App State

The client provides reconnection capabilities to detect when the backend app has changed:

```mermaid
stateDiagram-v2
    [*] --> Connected: Client.connect()
    
    Connected --> CheckingReconnect: reconnect()
    CheckingReconnect --> FetchAppId: GET /app_id
    
    FetchAppId --> Connected: app_id matches<br/>return "connected"
    FetchAppId --> Changed: app_id differs<br/>return "changed"
    FetchAppId --> Broken: fetch fails<br/>return "broken"
    
    note right of CheckingReconnect
        Used to detect if backend
        app has been updated or
        restarted
    end note
```

The `reconnect()` method [client/js/src/client.ts:278-296]():
1. Fetches current `app_id` from `/app_id` endpoint
2. Compares with stored `config.app_id`
3. Returns status: "connected", "changed", or "broken"

This allows frontends to prompt users to reload when the app changes.

Sources: [client/js/src/client.ts:278-296]()

---

## Browser vs Node.js Environments

The client adapts its behavior based on the execution environment:

| Feature | Browser | Node.js |
|---------|---------|---------|
| File Reading | File API (`Blob`, `FileReader`) | `fs` module (`Buffer`) |
| Data URLs | `data:` URLs for files | Base64 strings |
| Fetch | Native `fetch()` | `node-fetch` or similar |
| EventSource | Native or polyfill | Custom implementation |
| Cookies | Managed by browser | Manually sent in headers |
| Config Detection | `window.gradio_config` | Always fetch from server |

The client uses environment detection (`typeof window !== "undefined"`) to apply appropriate implementations.

Sources: [client/js/src/helpers/init_helpers.ts:77-109](), [client/js/src/utils/submit.ts:86-88](), [client/js/src/utils/submit.ts:404-421]()

---

## Usage Examples

### Basic Connection and Prediction

```typescript
import { Client } from "@gradio/client";

// Connect to a Gradio app
const client = await Client.connect("hmb/hello_world");

// Make a simple prediction
const result = await client.predict("/predict", [input1, input2]);
console.log(result.data);
```

### Streaming with Event Handling

```typescript
// Submit with event streaming
const job = client.submit("/generate", { prompt: "Hello" });

for await (const event of job) {
  switch (event.type) {
    case "status":
      if (event.stage === "pending") {
        console.log(`Position: ${event.position}, ETA: ${event.eta}s`);
      }
      break;
    case "data":
      console.log("Generated:", event.data);
      break;
  }
}
```

### File Upload

```typescript
// Upload a file
const file = new File(["content"], "example.txt");
const result = await client.predict("/upload", {
  file: file,
  message: "Test"
});
```

### Authentication

```typescript
// HuggingFace token
const client = await Client.connect("private/space", {
  token: "hf_..."
});

// Basic authentication
const client = await Client.connect("auth-app.hf.space", {
  auth: ["username", "password"]
});
```

Sources: [client/js/src/client.ts:264-276](), [client/js/src/client.ts:186-211]()

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [gradio/__init__.py](gradio/__init__.py)
- [gradio/blocks.py](gradio/blocks.py)
- [gradio/chat_interface.py](gradio/chat_interface.py)
- [gradio/data_classes.py](gradio/data_classes.py)
- [gradio/events.py](gradio/events.py)
- [gradio/external.py](gradio/external.py)
- [gradio/helpers.py](gradio/helpers.py)
- [gradio/processing_utils.py](gradio/processing_utils.py)
- [gradio/queueing.py](gradio/queueing.py)
- [gradio/route_utils.py](gradio/route_utils.py)
- [gradio/routes.py](gradio/routes.py)
- [gradio/test_data/blocks_configs.py](gradio/test_data/blocks_configs.py)
- [gradio/utils.py](gradio/utils.py)
- [js/spa/test/test_chatinterface_streaming_echo.spec.ts](js/spa/test/test_chatinterface_streaming_echo.spec.ts)
- [test/test_blocks.py](test/test_blocks.py)
- [test/test_chat_interface.py](test/test_chat_interface.py)
- [test/test_components.py](test/test_components.py)
- [test/test_external.py](test/test_external.py)
- [test/test_helpers.py](test/test_helpers.py)
- [test/test_interfaces.py](test/test_interfaces.py)
- [test/test_processing_utils.py](test/test_processing_utils.py)
- [test/test_queueing.py](test/test_queueing.py)
- [test/test_routes.py](test/test_routes.py)
- [test/test_utils.py](test/test_utils.py)

</details>



This document describes the systems for loading and integrating external models, APIs, and applications into Gradio. The external integration layer provides three primary functions: `gr.load()` for HuggingFace models and Spaces, `gr.load_chat()` for OpenAI-compatible chat endpoints, and `gr.load_openapi()` for REST APIs. These functions automatically generate Gradio interfaces from external resources, requiring minimal configuration.

For information about the client libraries used by these integrations, see [Client Libraries](#4).

---

## System Overview

The external integrations system enables rapid Gradio app creation from existing resources without manually building interfaces. All integration functions return ready-to-launch `Blocks` or `ChatInterface` instances.

### Core Integration Functions

| Function | Purpose | Output |
|----------|---------|--------|
| `gr.load()` | Load HuggingFace models or Spaces | `Interface`, `ChatInterface`, or `Blocks` |
| `gr.load_chat()` | Load OpenAI-compatible chat endpoints | `ChatInterface` |
| `gr.load_openapi()` | Load REST APIs from OpenAPI specs | `Blocks` |

Sources: [gradio/external.py:43-166](), [gradio/external.py:817-923](), [gradio/external.py:926-1029]()

---

## gr.load() System Architecture

The `gr.load()` function provides a unified entry point for loading HuggingFace resources. It dispatches to specialized loaders based on the `src` parameter.

### Load Function Flow

```mermaid
graph TB
    LoadCall["gr.load(name, src, token)"]
    ParseSrc["Parse src parameter"]
    SrcModels["src='models'"]
    SrcSpaces["src='spaces'"]
    SrcCallable["src=callable"]
    AcceptToken{"accept_token?"}
    
    FromModel["from_model()"]
    FromSpaces["from_spaces()"]
    CallableFn["Custom src function"]
    
    TokenUI["Create token input UI"]
    DirectLoad["load_blocks_from_huggingface()"]
    
    Output["Blocks/Interface/ChatInterface"]
    
    LoadCall --> ParseSrc
    ParseSrc --> SrcModels
    ParseSrc --> SrcSpaces
    ParseSrc --> SrcCallable
    
    SrcModels --> AcceptToken
    SrcSpaces --> AcceptToken
    SrcCallable --> CallableFn
    
    AcceptToken -->|False| DirectLoad
    AcceptToken -->|True| TokenUI
    TokenUI --> DirectLoad
    
    DirectLoad --> FromModel
    DirectLoad --> FromSpaces
    
    FromModel --> Output
    FromSpaces --> Output
    CallableFn --> Output
```

Sources: [gradio/external.py:43-166](), [gradio/external.py:169-191]()

---

## HuggingFace Model Integration

The `from_model()` function creates interfaces for HuggingFace models using the Inference API. It detects the pipeline type and generates appropriate components.

### Pipeline Detection and Component Mapping

The system uses `external_utils.get_model_info()` to fetch model metadata and determine the pipeline type. Each pipeline type maps to specific input/output components:

```mermaid
graph LR
    ModelName["Model Name"]
    HfApi["HfApi.model_info()"]
    Pipeline["Pipeline Tag"]
    
    AudioClass["audio-classification"]
    TextGen["text-generation"]
    ImageClass["image-classification"]
    QA["question-answering"]
    
    AudioClassComp["Audio → Label"]
    TextGenComp["Textbox → Textbox"]
    ImageClassComp["Image → Label"]
    QAComp["Textbox + Textbox → Textbox + Label"]
    
    Interface["gr.Interface"]
    
    ModelName --> HfApi
    HfApi --> Pipeline
    
    Pipeline --> AudioClass
    Pipeline --> TextGen
    Pipeline --> ImageClass
    Pipeline --> QA
    
    AudioClass --> AudioClassComp
    TextGen --> TextGenComp
    ImageClass --> ImageClassComp
    QA --> QAComp
    
    AudioClassComp --> Interface
    TextGenComp --> Interface
    ImageClassComp --> Interface
    QAComp --> Interface
```

### Supported Pipeline Types

| Pipeline Type | Input Component(s) | Output Component(s) | Client Method |
|--------------|-------------------|---------------------|---------------|
| `audio-classification` | `Audio(type="filepath")` | `Label` | `client.audio_classification` |
| `audio-to-audio` | `Audio(type="filepath")` | `Audio` | Custom POST |
| `automatic-speech-recognition` | `Audio(type="filepath")` | `Textbox` | `client.automatic_speech_recognition` |
| `feature-extraction` | `Textbox` | `Dataframe` | `client.feature_extraction` |
| `fill-mask` | `Textbox` | `Label` | `client.fill_mask` |
| `image-classification` | `Image(type="filepath")` | `Label` | `client.image_classification` |
| `question-answering` | `Textbox`, `Textbox` | `Textbox`, `Label` | `client.question_answering` |
| `summarization` | `Textbox` | `Textbox` | `client.summarization` |
| `text-classification` | `Textbox` | `Label` | `client.text_classification` |
| `text-generation` | `Textbox` | `Textbox` | Custom wrapper |
| `text2text-generation` | `Textbox` | `Textbox` | `client.text_generation` |
| `translation` | `Textbox` | `Textbox` | `client.translation` |
| `zero-shot-classification` | `Textbox`, `Textbox`, `Checkbox` | `Label` | Custom wrapper |
| `sentence-similarity` | `Textbox`, `Textbox` | `JSON` | Custom wrapper |
| `text-to-speech` | `Textbox` | `Audio` | `client.text_to_speech` |
| `text-to-image` | `Textbox` | `Image` | `client.text_to_image` |
| `token-classification` | `Textbox` | `HighlightedText` | Custom wrapper |
| `document-question-answering` | `Image`, `Textbox` | `Label` | `client.document_question_answering` |
| `visual-question-answering` | `Image`, `Textbox` | `Label` | `client.visual_question_answering` |
| `image-to-text` | `Image(type="filepath")` | `Textbox` | `client.image_to_text` |
| `tabular-classification` | `Dataframe` | `Dataframe` | Custom wrapper |
| `tabular-regression` | `Dataframe` | `Dataframe` | Custom wrapper |
| `object-detection` | `Image(type="filepath")` | `AnnotatedImage` | Custom wrapper |
| `image-to-image` | `Image`, `Textbox` | `Image` | `client.image_to_image` |
| `image-text-to-text` | `Image`, `Textbox` | `Textbox` | Custom wrapper |

Sources: [gradio/external.py:194-509]()

### Conversational Models

For text-generation models with a `conversational` tag, the system creates a `ChatInterface` instead of an `Interface`:

```python
# Detection at external.py:313-329
if tags and "conversational" in tags:
    from gradio import ChatInterface
    fn = external_utils.conversational_wrapper(client)
    return ChatInterface(fn, chatbot=chatbot, **kwargs)
```

The `conversational_wrapper()` uses `InferenceClient.chat_completion()` with streaming support.

Sources: [gradio/external.py:311-329](), [gradio/external_utils.py:135-148]()

### Inference API Integration

The generated interface function `query_huggingface_inference_endpoints()` wraps the Inference API calls with preprocessing and postprocessing:

```mermaid
graph TB
    UserInput["User Input"]
    Preprocess["preprocess(*data)"]
    ClientFn["client.{method}(*data)"]
    ErrorHandle["external_utils.handle_hf_error(e)"]
    Postprocess["postprocess(data)"]
    Output["Output"]
    
    UserInput --> Preprocess
    Preprocess --> ClientFn
    ClientFn -->|Success| Postprocess
    ClientFn -->|Error| ErrorHandle
    Postprocess --> Output
```

Sources: [gradio/external.py:479-509]()

---

## HuggingFace Space Integration

The `from_spaces()` function loads existing Gradio Spaces by reconstructing their interfaces from configuration.

### Space Version Detection

```mermaid
graph TB
    SpaceName["Space Name"]
    FetchHost["GET /api/spaces/{name}/host"]
    IframeURL["iframe_url"]
    FetchConfig["GET {iframe_url}/config"]
    
    Status404["404 Response"]
    Status200["200 Response"]
    
    ExtractJS["Extract from window.gradio_config"]
    ParseJSON["Parse JSON config"]
    
    CheckVersion{"'allow_flagging' in config?"}
    
    Gradio2x["from_spaces_interface()"]
    Gradio3x["from_spaces_blocks()"]
    
    SpaceName --> FetchHost
    FetchHost --> IframeURL
    IframeURL --> FetchConfig
    
    FetchConfig --> Status404
    FetchConfig --> Status200
    
    Status404 --> ExtractJS
    Status200 --> ParseJSON
    
    ExtractJS --> CheckVersion
    ParseJSON --> CheckVersion
    
    CheckVersion -->|Yes| Gradio2x
    CheckVersion -->|No| Gradio3x
```

Sources: [gradio/external.py:512-574]()

### Gradio 2.x Space Loading

For legacy Spaces, `from_spaces_interface()` creates a direct API wrapper:

1. **Fetch config** from Space HTML or `/config` endpoint
2. **Extract component definitions** using `external_utils.streamline_spaces_interface()`
3. **Create API function** that POSTs to `/api/predict/`
4. **Build Interface** with the components and API function

Sources: [gradio/external.py:637-685](), [gradio/external_utils.py:295-314]()

### Gradio 3.x/4.x Space Loading

For modern Spaces, `from_spaces_blocks()` uses `gradio_client.Client` to reconstruct the full Blocks interface:

```mermaid
graph TB
    Client["Client(space, token)"]
    Config["client.config"]
    Endpoints["client.endpoints"]
    
    CreateFns["Create predict functions"]
    EventData{"collects_event_data?"}
    
    EndToEndFn["endpoint.make_end_to_end_fn()"]
    EventDataFn["make_event_data_fn()"]
    
    FromConfig["Blocks.from_config()"]
    ResetSession["blocks.load() → reset_session()"]
    
    Client --> Config
    Client --> Endpoints
    
    Endpoints --> CreateFns
    CreateFns --> EventData
    
    EventData -->|No| EndToEndFn
    EventData -->|Yes| EventDataFn
    
    EndToEndFn --> FromConfig
    EventDataFn --> FromConfig
    
    FromConfig --> ResetSession
```

The system checks for version compatibility and raises `GradioVersionIncompatibleError` for Spaces older than 4.0.0b14.

Sources: [gradio/external.py:589-634](), [gradio/external.py:576-586]()

### Event Data Handling

For endpoints that collect event data (clicks, selections, etc.), the system creates a wrapper function that passes `EventData._data` to the Space's endpoint:

```python
# At external.py:576-586
def make_event_data_fn(client, endpoint):
    helper = client.new_helper(endpoint.fn_index)
    
    def event_data_fn(event_data: gr.EventData, *args):
        fn = endpoint.make_end_to_end_fn(helper)
        return fn(*args, event_data=event_data._data)
    
    return event_data_fn
```

Sources: [gradio/external.py:576-586]()

---

## Token Management and Authentication

The external integration system handles HuggingFace tokens for accessing private models and Spaces.

### Token Flow

```mermaid
graph TB
    LoadCall["gr.load(name, src, token, accept_token)"]
    
    TokenParam{"token parameter?"}
    EnvVar{"HF_TOKEN env var?"}
    AcceptToken{"accept_token?"}
    
    UseToken["Use provided token"]
    UseEnv["Use HF_TOKEN"]
    NoToken["No token"]
    
    LoginButton{"LoginButton instance?"}
    CreateAccordion["Create token input accordion"]
    CreateLoginUI["Use LoginButton for OAuth"]
    
    ContextToken["Context.token = token"]
    RenderBlock["@gr.render() with token"]
    
    LoadCall --> TokenParam
    TokenParam -->|Yes| UseToken
    TokenParam -->|No| EnvVar
    
    EnvVar -->|Yes| UseEnv
    EnvVar -->|No| NoToken
    
    UseToken --> AcceptToken
    UseEnv --> AcceptToken
    NoToken --> AcceptToken
    
    AcceptToken -->|False| ContextToken
    AcceptToken -->|LoginButton| CreateLoginUI
    AcceptToken -->|True| CreateAccordion
    
    CreateAccordion --> RenderBlock
    CreateLoginUI --> RenderBlock
    ContextToken --> RenderBlock
```

The `Context.token` global state stores the token for all subsequent API calls. A warning is issued if multiple models/Spaces are loaded with different tokens.

Sources: [gradio/external.py:84-166](), [gradio/external.py:169-191]()

### Accept Token UI

When `accept_token=True`, a UI is created for users to enter their token:

- **Textbox** with `type="password"` for token input
- **Checkbox** for "Remember me on this device"
- **BrowserState** to persist token across sessions
- **@gr.render()** decorator to dynamically load the Space/model after token submission

Sources: [gradio/external.py:119-166]()

---

## gr.load_chat() System

The `load_chat()` function creates a `ChatInterface` for OpenAI-compatible chat endpoints, supporting services like Ollama, vLLM, and OpenRouter.

### Load Chat Architecture

```mermaid
graph TB
    LoadChat["gr.load_chat(base_url, model, token)"]
    OpenAIClient["OpenAI(api_key, base_url)"]
    
    FileTypes{"file_types parameter"}
    TextEncoded["text_encoded: TEXT_FILE_EXTENSIONS"]
    Image["image: IMAGE_FILE_EXTENSIONS"]
    
    MultimodalTextbox["gr.MultimodalTextbox"]
    NoTextbox["textbox=None"]
    
    StreamingMode{"streaming?"}
    StreamFn["open_api_stream()"]
    NonStreamFn["open_api()"]
    
    FormatConv["format_conversation()"]
    ChatCompletion["client.chat.completions.create()"]
    
    ChatInterface["gr.ChatInterface"]
    
    LoadChat --> OpenAIClient
    LoadChat --> FileTypes
    
    FileTypes --> TextEncoded
    FileTypes --> Image
    
    TextEncoded --> MultimodalTextbox
    Image --> MultimodalTextbox
    FileTypes -->|None| NoTextbox
    
    LoadChat --> StreamingMode
    StreamingMode -->|True| StreamFn
    StreamingMode -->|False| NonStreamFn
    
    StreamFn --> FormatConv
    NonStreamFn --> FormatConv
    FormatConv --> ChatCompletion
    
    MultimodalTextbox --> ChatInterface
    NoTextbox --> ChatInterface
    ChatCompletion --> ChatInterface
```

Sources: [gradio/external.py:817-923]()

### Message Formatting

The `format_conversation()` function converts Gradio's message format to OpenAI's format:

1. **Process history messages**: Convert file content to `image_url` objects with base64 encoding
2. **Handle new message**:
   - If string: Simple text message
   - If `MultimodalValue`: Extract text and files
3. **Separate file types**:
   - Text files (matching `TEXT_FILE_EXTENSIONS`): Read and append to message text
   - Image files (matching `IMAGE_FILE_EXTENSIONS`): Convert to `image_url` objects
4. **Build conversation array**: Create OpenAI-compatible message objects with role and content

```python
# Text file extensions at external.py:688-750
TEXT_FILE_EXTENSIONS = (
    ".doc", ".docx", ".rtf", ".epub", ".odt", ".odp", ".pptx",
    ".txt", ".md", ".py", ".ipynb", ".js", ".jsx", ".html", ".css",
    ".java", ".cs", ".php", ".c", ".cc", ".cpp", # ... more
)

# Image file extensions at external.py:751
IMAGE_FILE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif", ".webp")
```

Sources: [gradio/external.py:754-814](), [gradio/external.py:688-751]()

### Streaming Support

For streaming responses, the function yields cumulative text:

```python
# At external.py:876-890
def open_api_stream(message, history):
    conversation = format_conversation(history, message)
    stream = client.chat.completions.create(
        model=model,
        messages=conversation,
        stream=True,
    )
    response = ""
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content is not None:
            response += chunk.choices[0].delta.content
            yield response
```

Sources: [gradio/external.py:876-890]()

---

## gr.load_openapi() System

The `load_openapi()` function generates a Gradio interface from an OpenAPI v3 specification, creating interactive forms for API endpoints.

### OpenAPI Loading Flow

```mermaid
graph TB
    LoadAPI["gr.load_openapi(spec, base_url)"]
    
    SpecType{"spec type?"}
    URL["HTTP URL"]
    File["File path"]
    Dict["Python dict"]
    
    FetchSpec["httpx.get(url)"]
    ReadFile["json.load(file)"]
    UseDict["Use dict directly"]
    
    ParseSpec["Parse OpenAPI JSON"]
    FilterPaths["Filter by paths/exclude_paths"]
    FilterMethods["Filter by methods"]
    
    CreateBlocks["gr.Blocks()"]
    Sidebar["Create sidebar"]
    
    ForEachPath["For each endpoint"]
    CreateAccordion["gr.Accordion(path)"]
    CreateForm["Create input components"]
    
    CreateEndpointFn["create_endpoint_fn()"]
    ClickEvent["btn.click(endpoint_fn)"]
    
    Output["Blocks instance"]
    
    LoadAPI --> SpecType
    
    SpecType --> URL
    SpecType --> File
    SpecType --> Dict
    
    URL --> FetchSpec
    File --> ReadFile
    Dict --> UseDict
    
    FetchSpec --> ParseSpec
    ReadFile --> ParseSpec
    UseDict --> ParseSpec
    
    ParseSpec --> FilterPaths
    FilterPaths --> FilterMethods
    FilterMethods --> CreateBlocks
    
    CreateBlocks --> Sidebar
    Sidebar --> ForEachPath
    
    ForEachPath --> CreateAccordion
    CreateAccordion --> CreateForm
    CreateForm --> CreateEndpointFn
    CreateEndpointFn --> ClickEvent
    
    ClickEvent --> Output
```

Sources: [gradio/external.py:926-1029]()

### Path and Method Filtering

The function supports regex patterns for including/excluding endpoints:

```python
# At external.py:976-1002
for path, path_item in spec["paths"].items():
    if paths and not any(re.match(p, path) for p in paths):
        continue
    if exclude_paths and any(re.match(p, path) for p in exclude_paths):
        continue
    
    for method, operation in path_item.items():
        if methods and method.lower() not in methods:
            continue
```

Sources: [gradio/external.py:976-1002]()

### Component Generation from Schemas

The system generates Gradio components based on OpenAPI parameter and request body schemas.

#### Parameter Components

The `component_from_parameter_schema()` function maps OpenAPI types to Gradio components:

| OpenAPI Type | Component | Special Handling |
|--------------|-----------|------------------|
| `enum` values | `Dropdown(choices=enum)` | Fixed choices, no custom values |
| `number`, `integer` | `Number` | - |
| `boolean` | `Checkbox` | - |
| `array` | `Textbox` (JSON array) | Requires JSON input |
| `string` or other | `Textbox` | Default fallback |

Sources: [gradio/external_utils.py:468-512]()

#### Request Body Components

The `component_from_request_body_schema()` function handles request bodies:

1. **File uploads**: Detects `application/octet-stream` or `multipart/form-data` with binary format → `gr.File()`
2. **JSON bodies**: Creates `Textbox` with pre-populated JSON example from schema
3. **Schema resolution**: Uses `resolve_schema_ref()` to follow `$ref` pointers

```mermaid
graph TB
    RequestBody["requestBody schema"]
    ContentType{"content-type?"}
    
    OctetStream["application/octet-stream"]
    MultipartForm["multipart/form-data"]
    AppJSON["application/json"]
    
    CheckBinary{"format: binary?"}
    FileComp["gr.File(label='File')"]
    
    ExtractSchema["Extract schema"]
    ResolveRefs["resolve_schema_ref()"]
    BuildExample["Build example from properties"]
    TextboxComp["gr.Textbox(value=json.dumps(example))"]
    
    RequestBody --> ContentType
    
    ContentType --> OctetStream
    ContentType --> MultipartForm
    ContentType --> AppJSON
    
    OctetStream --> CheckBinary
    MultipartForm --> CheckBinary
    
    CheckBinary -->|Yes| FileComp
    
    AppJSON --> ExtractSchema
    ExtractSchema --> ResolveRefs
    ResolveRefs --> BuildExample
    BuildExample --> TextboxComp
```

Sources: [gradio/external_utils.py:531-586]()

### Endpoint Function Creation

The `create_endpoint_fn()` function generates a callable that makes HTTP requests:

1. **Parse parameters**: Separate query params, path params, and request body
2. **Build URL**: Replace path parameter placeholders
3. **Set headers**: Include authentication token if provided
4. **Make request**: Use appropriate HTTP method (GET, POST, PUT, PATCH, DELETE)
5. **Handle response**: Return JSON for success, error dict for failures

The function also generates:
- **Docstring** with endpoint description and parameter documentation
- **Function signature** with named parameters matching the OpenAPI spec

Sources: [gradio/external_utils.py:326-465]()

### UI Layout

The generated interface includes:

1. **Sidebar** (25% width):
   - List of available endpoints
   - Method badges (colored boxes showing HTTP method)
   - Endpoint paths
2. **Main area** (75% width):
   - Accordion for each endpoint
   - Input components for parameters
   - Submit button
   - JSON output display

```python
# Method badge generation at external_utils.py:588-604
def method_box(method: str) -> str:
    color_map = {
        "GET": "#61affe",
        "POST": "#49cc90",
        "PUT": "#fca130",
        "DELETE": "#f93e3e",
        "PATCH": "#50e3c2",
    }
    # Returns HTML span with styled method badge
```

Sources: [gradio/external.py:1003-1029](), [gradio/external_utils.py:588-604]()

---

## Helper Functions and Utilities

The `external_utils.py` module provides specialized helper functions for data processing and API interaction.

### Postprocessing Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `postprocess_label()` | Convert classification scores | `List[ImageClassificationOutputElement]` | `Dict[str, float]` |
| `postprocess_mask_tokens()` | Format fill-mask results | `List[Dict]` | `Dict[str, float]` |
| `postprocess_question_answering()` | Extract QA results | `Dict` | `Tuple[str, Dict]` |
| `postprocess_visual_question_answering()` | Format VQA scores | `List[Dict]` | `Dict[str, float]` |

Sources: [gradio/external_utils.py:96-109]()

### Wrapper Functions

Several pipeline types require custom wrappers around the Inference API:

```mermaid
graph TB
    ZeroShot["zero_shot_classification_wrapper()"]
    SentSim["sentence_similarity_wrapper()"]
    TextGen["text_generation_wrapper()"]
    Conv["conversational_wrapper()"]
    Token["token_classification_wrapper()"]
    ObjDet["object_detection_wrapper()"]
    ImgText["image_text_to_text_wrapper()"]
    Tabular["tabular_wrapper()"]
    
    Client["InferenceClient"]
    
    ZeroShot --> |"Split comma-separated labels"| Client
    SentSim --> |"Split newline-separated sentences"| Client
    TextGen --> |"Prepend input to output"| Client
    Conv --> |"Build message history"| Client
    Token --> |"Format NER list"| Client
    ObjDet --> |"Format bounding boxes"| Client
    ImgText --> |"Build multimodal messages"| Client
    Tabular --> |"Add model parameter"| Client
```

Sources: [gradio/external_utils.py:112-287]()

### Tabular Data Processing

For tabular models, the system reads example data from the model's README:

1. **Fetch README**: GET `https://huggingface.co/{model}/resolve/main/README.md`
2. **Parse YAML frontmatter**: Extract `widget.structuredData`
3. **Replace NaN values**: Convert `float('nan')` to `"NaN"` string
4. **Convert columns to rows**: Use `cols_to_rows()` to restructure data

```python
# At external_utils.py:66-82
def cols_to_rows(example_data: dict) -> tuple[list[str], list[list]]:
    headers = list(example_data.keys())
    n_rows = max(len(example_data[header] or []) for header in headers)
    data = []
    for row_index in range(n_rows):
        row_data = []
        for header in headers:
            col = example_data[header] or []
            if row_index >= len(col):
                row_data.append("NaN")
            else:
                row_data.append(col[row_index])
        data.append(row_data)
    return headers, data
```

Sources: [gradio/external_utils.py:36-82]()

### Error Handling

The `handle_hf_error()` function provides user-friendly error messages:

- **429 errors**: Raise `TooManyRequestsError` for rate limiting
- **401 errors**: Raise `Error` with "Unauthorized, please make sure you are signed in"
- **Other errors**: Re-raise with original message

Sources: [gradio/external_utils.py:317-323]()

---

## Integration with Core Systems

### Relationship to Client Libraries

All Space loading uses `gradio_client.Client` internally:

```mermaid
graph TB
    FromSpaces["from_spaces_blocks()"]
    Client["Client(space, token)"]
    Config["client.config"]
    Endpoints["client.endpoints"]
    
    FromConfig["Blocks.from_config()"]
    PredictFns["endpoint.make_end_to_end_fn()"]
    
    FromSpaces --> Client
    Client --> Config
    Client --> Endpoints
    
    Endpoints --> PredictFns
    Config --> FromConfig
    PredictFns --> FromConfig
```

Sources: [gradio/external.py:589-634]()

### Relationship to Interface and Blocks

External integrations return standard Gradio constructs:

- **HuggingFace models** → `gr.Interface` (most cases) or `gr.ChatInterface` (conversational)
- **HuggingFace Spaces** → `gr.Interface` (Gradio 2.x) or `gr.Blocks` (Gradio 3.x/4.x)
- **OpenAI chat** → `gr.ChatInterface`
- **OpenAPI endpoints** → `gr.Blocks`

All outputs can be launched, shared, or embedded like any Gradio app.

Sources: [gradio/external.py:508](), [gradio/external.py:630](), [gradio/external.py:684](), [gradio/external.py:918](), [gradio/external.py:1029]()

---

## Example Integrations

### Loading a HuggingFace Model

```python
# Load an image classification model
demo = gr.load("models/google/vit-base-patch16-224")
demo.launch()

# Load with custom parameters
demo = gr.load(
    "models/gpt2",
    alias="my_gpt2",
    description="GPT-2 text generation",
    examples=["Once upon a time"]
)
```

Sources: [test/test_external.py:136-156]()

### Loading a HuggingFace Space

```python
# Load a public Space
demo = gr.load("spaces/gradio/hello_worldv4-sse")
output = demo("Hello")

# Load a private Space with token
demo = gr.load(
    "spaces/username/private-space",
    token="hf_..."
)
```

Sources: [test/test_external.py:343-351]()

### Loading an OpenAI-Compatible Chat

```python
# Load Ollama model
demo = gr.load_chat(
    "http://localhost:11434/v1/",
    model="llama3.2",
    token="ollama",
    file_types=["text_encoded", "image"],
    system_message="You are a helpful assistant.",
    streaming=True
)
demo.launch()
```

Sources: [gradio/external.py:840-848]()

### Loading from OpenAPI Spec

```python
# Load Pet Store API
demo = gr.load_openapi(
    openapi_spec="https://petstore3.swagger.io/api/v3/openapi.json",
    base_url="https://petstore3.swagger.io/api/v3",
    paths=["/pet.*"],  # Only pet-related endpoints
    methods=["get", "post"],  # Only GET and POST
)
demo.launch()
```

Sources: [demo/load_openapi_spec/run.py:1-11]()

---

# Page: HuggingFace Integration

# HuggingFace Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [gradio/__init__.py](gradio/__init__.py)
- [gradio/blocks.py](gradio/blocks.py)
- [gradio/chat_interface.py](gradio/chat_interface.py)
- [gradio/data_classes.py](gradio/data_classes.py)
- [gradio/events.py](gradio/events.py)
- [gradio/external.py](gradio/external.py)
- [gradio/helpers.py](gradio/helpers.py)
- [gradio/processing_utils.py](gradio/processing_utils.py)
- [gradio/queueing.py](gradio/queueing.py)
- [gradio/route_utils.py](gradio/route_utils.py)
- [gradio/routes.py](gradio/routes.py)
- [gradio/test_data/blocks_configs.py](gradio/test_data/blocks_configs.py)
- [gradio/utils.py](gradio/utils.py)
- [js/spa/test/test_chatinterface_streaming_echo.spec.ts](js/spa/test/test_chatinterface_streaming_echo.spec.ts)
- [test/test_blocks.py](test/test_blocks.py)
- [test/test_chat_interface.py](test/test_chat_interface.py)
- [test/test_components.py](test/test_components.py)
- [test/test_external.py](test/test_external.py)
- [test/test_helpers.py](test/test_helpers.py)
- [test/test_interfaces.py](test/test_interfaces.py)
- [test/test_processing_utils.py](test/test_processing_utils.py)
- [test/test_queueing.py](test/test_queueing.py)
- [test/test_routes.py](test/test_routes.py)
- [test/test_utils.py](test/test_utils.py)

</details>



## Purpose and Scope

This document covers Gradio's integration with HuggingFace Hub, specifically the `gr.load()` function that enables automatic loading of machine learning models and Spaces from HuggingFace. This includes automatic component inference based on model types, authentication mechanisms, and the process of creating Gradio interfaces from remote resources.

For information about creating custom interfaces from scratch, see [Interface System](#2.1). For client-side interaction with deployed Gradio apps, see [Python Client](#4.1).

## Overview

Gradio provides seamless integration with HuggingFace Hub through the `gr.load()` function, which allows developers to instantly create web interfaces for HuggingFace models or load existing Gradio applications from Spaces. The system automatically infers appropriate input/output components based on the model's task type and handles authentication for private resources.

**Key Features:**
- Automatic component inference from model metadata
- Support for both models (via Inference API) and Spaces
- Token-based authentication for private resources
- Support for third-party providers (e.g., Replicate, SambaNova)
- Automatic creation of Interface or ChatInterface based on model type

Sources: [gradio/external.py:1-50]()

## System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        load["gr.load()"]
        blocks_load["Blocks.load()"]
    end
    
    subgraph "Source Resolution"
        load --> src_check{"src parameter?"}
        src_check -->|"models"| from_model
        src_check -->|"spaces"| from_spaces
        src_check -->|"custom function"| custom_fn["Custom Function"]
        src_check -->|"None"| parse_name["Parse name prefix"]
    end
    
    subgraph "Model Loading Path"
        from_model["from_model()"]
        from_model --> hf_client["InferenceClient"]
        hf_client --> get_model_info["get_model_info()"]
        get_model_info --> task_inference["Task/Pipeline Type"]
        task_inference --> component_factory["Component Factory"]
        component_factory --> interface_creation["Interface/ChatInterface"]
    end
    
    subgraph "Space Loading Path"
        from_spaces["from_spaces()"]
        from_spaces --> gradio_client["Client(space_name)"]
        gradio_client --> config_fetch["Fetch /config"]
        config_fetch --> blocks_from_config["Blocks.from_config()"]
    end
    
    subgraph "Authentication"
        token_param["token parameter"]
        hf_token_env["HF_TOKEN env var"]
        context_token["Context.token"]
        token_param --> auth_header["Authorization Header"]
        hf_token_env --> auth_header
        context_token --> auth_header
    end
    
    component_factory --> Interface
    Interface --> return_blocks["Return Blocks"]
    blocks_from_config --> return_blocks
    
    style from_model fill:#f9f9f9
    style from_spaces fill:#f9f9f9
```

**Diagram: HuggingFace Integration Architecture**

Sources: [gradio/external.py:43-191](), [gradio/external.py:194-395](), [gradio/external.py:398-477]()

## The `gr.load()` Function

The `gr.load()` function is the primary entry point for loading HuggingFace resources. It provides a flexible interface that can load models, Spaces, or use custom loading functions.

### Function Signature

```python
def load(
    name: str,
    src: Callable | Literal["models", "spaces", "huggingface"] | None = None,
    token: str | None = None,
    accept_token: bool | LoginButton = False,
    provider: PROVIDER_T | None = None,
    **kwargs,
) -> Blocks
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Model/Space name (e.g., "google/vit-base-patch16-224") or formatted as `{src}/{name}` |
| `src` | `Callable \| Literal` | Source type: "models", "spaces", "huggingface", or custom function |
| `token` | `str \| None` | HuggingFace token for authentication |
| `accept_token` | `bool \| LoginButton` | Whether to render a token input or login button |
| `provider` | `PROVIDER_T \| None` | Third-party provider for model inference |
| `**kwargs` | `dict` | Additional parameters passed to Interface/ChatInterface constructor |

### Source Resolution Logic

```mermaid
graph TB
    start["gr.load(name, src, ...)"] --> has_src{"src provided?"}
    
    has_src -->|"No"| parse["Parse name for prefix"]
    parse --> extract["Extract src from name"]
    extract --> call_load["Call load_blocks_from_huggingface()"]
    
    has_src -->|"Yes, callable"| custom["Execute custom function"]
    custom --> return_custom["Return Blocks"]
    
    has_src -->|"Yes, 'models'"| models_path["Load from models"]
    has_src -->|"Yes, 'spaces'"| spaces_path["Load from spaces"]
    has_src -->|"Yes, 'huggingface'"| hf_path["Auto-detect from metadata"]
    
    models_path --> call_load
    spaces_path --> call_load
    hf_path --> call_load
    
    call_load --> check_accept{"accept_token?"}
    
    check_accept -->|"False"| direct_load["Direct load"]
    check_accept -->|"True"| create_wrapper["Create token input wrapper"]
    check_accept -->|"LoginButton"| oauth_wrapper["Create OAuth wrapper"]
    
    create_wrapper --> render_input["Render with gr.render()"]
    oauth_wrapper --> render_oauth["Render with LoginButton"]
    
    direct_load --> return_blocks["Return Blocks"]
    render_input --> return_blocks
    render_oauth --> return_blocks
    
    style call_load fill:#f9f9f9
    style check_accept fill:#f9f9f9
```

**Diagram: Source Resolution and Token Handling Flow**

Sources: [gradio/external.py:43-167]()

### Token Acceptance Modes

When `accept_token=True`, `gr.load()` creates a wrapper interface that prompts users for their token before loading the resource. This enables secure access to private models/Spaces without hardcoding tokens.

**Implementation:**
- Creates a `gr.Textbox` with `type="password"` for token input [gradio/external.py:120-165]()
- Uses `gr.render()` to dynamically create the interface after token submission [gradio/external.py:156-164]()
- Optionally supports `gr.LoginButton` for OAuth-based authentication [gradio/external.py:102-117]()
- Stores token in `gr.BrowserState` when "Remember me" is checked [gradio/external.py:127-147]()

Sources: [gradio/external.py:94-167]()

## Loading Models from HuggingFace

The `from_model()` function creates Gradio interfaces for HuggingFace models using the Inference API. It automatically infers the appropriate input/output components based on the model's task type.

### Model Loading Process

```mermaid
sequenceDiagram
    participant User
    participant load as "gr.load()"
    participant from_model as "from_model()"
    participant hf_client as "InferenceClient"
    participant model_info as "get_model_info()"
    participant component_factory as "Component Factory"
    participant interface as "Interface/ChatInterface"
    
    User->>load: gr.load("model/name", src="models")
    load->>from_model: from_model(model_name, token)
    
    from_model->>hf_client: Initialize InferenceClient
    from_model->>model_info: get_model_info(model_name, token)
    model_info-->>from_model: pipeline, tags
    
    from_model->>from_model: Determine task type
    
    alt Task: audio-classification
        from_model->>component_factory: Create Audio + Label
    else Task: text-generation (conversational)
        from_model->>interface: Create ChatInterface
        interface-->>User: Return ChatInterface
    else Task: image-classification
        from_model->>component_factory: Create Image + Label
    else Task: question-answering
        from_model->>component_factory: Create 2 Textbox + Textbox + Label
    else Other tasks
        from_model->>component_factory: Create task-specific components
    end
    
    component_factory->>interface: Create Interface(fn, inputs, outputs)
    interface-->>User: Return Interface
```

**Diagram: Model Loading Sequence**

Sources: [gradio/external.py:194-395]()

### Supported Task Types and Component Mapping

| Task Type | Input Components | Output Components | HF Method |
|-----------|------------------|-------------------|-----------|
| `audio-classification` | `Audio(type="filepath")` | `Label` | `client.audio_classification` |
| `audio-to-audio` | `Audio(type="filepath")` | `Audio` | Custom POST |
| `automatic-speech-recognition` | `Audio(type="filepath")` | `Textbox` | `client.automatic_speech_recognition` |
| `feature-extraction` | `Textbox` | `Dataframe` | `client.feature_extraction` |
| `fill-mask` | `Textbox` | `Label` | `client.fill_mask` |
| `image-classification` | `Image(type="filepath")` | `Label` | `client.image_classification` |
| `question-answering` | `Textbox`, `Textbox` | `Textbox`, `Label` | `client.question_answering` |
| `summarization` | `Textbox` | `Textbox` | `client.summarization` |
| `text-classification` | `Textbox` | `Label` | `client.text_classification` |
| `text-generation` | `Textbox` | `Textbox` or `Chatbot` | `client.text_generation` |
| `text2text-generation` | `Textbox` | `Textbox` | `client.text_generation` |
| `translation` | `Textbox` | `Textbox` | `client.translation` |
| `zero-shot-classification` | `Textbox`, `Textbox`, `Checkbox` | `Label` | `client.zero_shot_classification` |
| `conversational` | `MultimodalTextbox` | `Chatbot` | Custom wrapper |
| `sentence-similarity` | `Textbox`, `Textbox` | `Label`, `JSON` | `client.sentence_similarity` |

Sources: [gradio/external.py:224-394]()

### Special Case: Conversational Models

When a model has the "conversational" tag, `from_model()` creates a `ChatInterface` instead of a regular `Interface`:

```python
if tags and "conversational" in tags:
    from gradio import ChatInterface
    from gradio.components import Chatbot

    fn = external_utils.conversational_wrapper(client)
    examples = [
        "What is the capital of Pakistan?",
        "Tell me a joke about calculus.",
        "Explain gravity to a 5-year-old.",
        "What were the main causes of World War I?",
    ]
    chat_interface_kwargs = {
        "examples": examples,
    }
    kwargs = dict(chat_interface_kwargs, **kwargs)
    chatbot = Chatbot(scale=1, allow_tags=True)
    return ChatInterface(fn, chatbot=chatbot, **kwargs)
```

Sources: [gradio/external.py:312-329]()

### Inference Client Setup

The `InferenceClient` is configured with specific headers and authentication:

```python
headers = {"X-Wait-For-Model": "true"}
client = huggingface_hub.InferenceClient(
    model=model_name, headers=headers, token=token, provider=provider
)
```

- `X-Wait-For-Model: true` - Ensures the model is loaded before processing requests
- `token` - HuggingFace authentication token for private models
- `provider` - Optional third-party provider (e.g., Replicate, SambaNova, fal-ai)

Sources: [gradio/external.py:201-204]()

## Loading Spaces from HuggingFace

The `from_spaces()` function loads existing Gradio applications from HuggingFace Spaces by fetching their configuration and reconstructing the interface.

### Space Loading Process

```mermaid
graph TB
    start["from_spaces(space_name, token)"] --> create_client["Create Client(space_name, token)"]
    create_client --> fetch_config["client.view_api()"]
    fetch_config --> parse_config["Parse API info"]
    
    parse_config --> has_named_endpoints{"Named endpoints exist?"}
    
    has_named_endpoints -->|"Yes"| create_tabbed["Create TabbedInterface"]
    has_named_endpoints -->|"No"| single_interface["Create single Interface"]
    
    create_tabbed --> iterate_endpoints["For each named endpoint"]
    iterate_endpoints --> create_endpoint_interface["Create Interface for endpoint"]
    create_endpoint_interface --> add_to_tabs["Add to TabbedInterface"]
    
    single_interface --> create_predict_fn["Create predict_fn wrapper"]
    create_predict_fn --> infer_components["Infer input/output components"]
    
    add_to_tabs --> return_tabbed["Return TabbedInterface"]
    infer_components --> return_interface["Return Interface"]
    
    style fetch_config fill:#f9f9f9
    style infer_components fill:#f9f9f9
```

**Diagram: Space Loading Flow**

Sources: [gradio/external.py:398-477]()

### Component Inference from API Info

When loading a Space, Gradio infers components from the API information:

```python
def component_or_layout_class(cls_name: str) -> type[Component] | type[BlockContext] | None:
    """
    Returns the component, template, or layout class with the given class name, or
    None if not found.
    """
```

The inference process:
1. Fetches API info via `client.view_api()` [gradio/external.py:401-402]()
2. For each endpoint, extracts input/output parameter info [gradio/external.py:418-453]()
3. Maps parameter types to component classes using `component_or_layout_class()` [gradio/utils.py:1093-1107]()
4. Creates components with serializers matching the API spec [gradio/external.py:418-453]()

### Predict Function Wrapper

The system creates a wrapper function that uses the Gradio Client to call the Space's API:

```python
def predict_fn(*params):
    data = {}
    for i, param in enumerate(inputs):
        data[param] = params[i]
    return client.predict(
        api_name=api_name,
        fn_index=fn_index,
        **data,
    )
```

This wrapper:
- Maps positional arguments to named parameters [gradio/external.py:430-433]()
- Calls the Space's API endpoint via the Client [gradio/external.py:434-438]()
- Returns results in the format expected by Gradio components

Sources: [gradio/external.py:429-438]()

### Multiple Endpoints: TabbedInterface

When a Space has multiple named API endpoints, Gradio creates a `TabbedInterface` with one tab per endpoint:

```python
if len(named_api_endpoints) > 1:
    interfaces = []
    for api_name, fn_info in named_api_endpoints.items():
        interfaces.append(
            load_blocks_from_repo(
                space_name=name,
                client=client,
                fn_info=fn_info,
                alias=alias,
                api_name=api_name,
                **kwargs,
            )
        )
    return gradio.TabbedInterface(interfaces, [api_name for api_name in named_api_endpoints.keys()])
```

Sources: [gradio/external.py:462-477]()

## Authentication and Token Management

### Token Sources and Precedence

Gradio accepts authentication tokens from multiple sources with the following precedence:

```mermaid
graph TB
    start["Token Resolution"] --> check_param{"token parameter provided?"}
    
    check_param -->|"Yes"| use_param["Use provided token"]
    check_param -->|"No"| check_src{"src == 'models' or 'huggingface'?"}
    
    check_src -->|"Yes"| check_env{"HF_TOKEN env var set?"}
    check_src -->|"No"| no_token["No token"]
    
    check_env -->|"Yes"| use_env["Use HF_TOKEN"]
    check_env -->|"No"| check_local{"Local HF token exists?"}
    
    check_local -->|"Yes"| use_local["Use local token"]
    check_local -->|"No"| no_token
    
    use_param --> set_context["Set Context.token"]
    use_env --> set_context
    use_local --> set_context
    
    set_context --> add_header["Add Authorization header"]
    add_header --> make_request["Make API request"]
    
    no_token --> make_request
    
    style set_context fill:#f9f9f9
```

**Diagram: Token Resolution Flow**

Sources: [gradio/external.py:84-90](), [gradio/external.py:178-184]()

### Context.token Storage

When loading a model or Space with authentication, the token is stored in `Context.token` for subsequent requests:

```python
if token is not None:
    if Context.token is not None and Context.token != token:
        warnings.warn(
            """You are loading a model/Space with a different access token than the one you used to load a previous model/Space. This is not recommended, as it may cause unexpected behavior."""
        )
    Context.token = token
```

This enables:
- Automatic authentication for proxy requests to HuggingFace resources [gradio/blocks.py:363-375]()
- Consistent token usage across multiple loaded resources
- Warning when switching tokens mid-session [gradio/external.py:180-182]()

Sources: [gradio/external.py:178-184](), [gradio/context.py]()

### Security Considerations

**Token Usage:**
- Only provide tokens for trusted Spaces when loading with `src="spaces"`, as the Space can read the token [gradio/external.py:59]()
- For models (`src="models"`), tokens are safe as they're only used for Inference API authentication
- HF tokens can be found at: https://huggingface.co/settings/tokens

**Proxy URL Whitelist:**
When a loaded model/Space includes URLs (e.g., for avatar images), Gradio maintains a whitelist of safe proxy URLs to prevent SSRF attacks:

```python
is_safe_url = any(
    url.host == httpx.URL(root).host for root in self.blocks.proxy_urls
)
if not is_safe_url:
    raise PermissionError("This URL cannot be proxied.")
```

Sources: [gradio/routes.py:360-375]()

## Integration with Gradio Client

The HuggingFace integration uses the `gradio_client` library internally for Space loading:

```mermaid
graph LR
    from_spaces["from_spaces()"] --> Client["Client(space_name, token)"]
    Client --> view_api["client.view_api()"]
    Client --> predict["client.predict()"]
    
    view_api --> endpoint_info["Endpoint Information"]
    endpoint_info --> component_creation["Create Components"]
    
    predict --> predict_wrapper["predict_fn wrapper"]
    predict_wrapper --> interface_fn["Interface function"]
    
    style Client fill:#f9f9f9
```

**Diagram: Client Library Integration**

Key interactions:
- `Client(space_name, token)` - Creates a client connected to the Space [gradio/external.py:400]()
- `client.view_api()` - Retrieves endpoint metadata [gradio/external.py:401-402]()
- `client.predict()` - Makes prediction calls in the wrapper function [gradio/external.py:434-438]()

Sources: [gradio/external.py:398-477]()

## Examples and Usage Patterns

### Loading a Public Model

```python
import gradio as gr

# Load image classification model
demo = gr.load("google/vit-base-patch16-224", src="models")
demo.launch()
```

### Loading with Authentication

```python
import gradio as gr

# Load private model with token
demo = gr.load(
    "my-username/private-model",
    src="models",
    token="hf_..."
)
demo.launch()
```

### Loading a Space

```python
import gradio as gr

# Load existing Gradio Space
demo = gr.load("gradio/question-answering", src="spaces")
demo.launch()
```

### Using Third-Party Providers

```python
import gradio as gr

# Use Replicate as provider
demo = gr.load(
    "meta/llama-2-7b-chat",
    src="models",
    provider="replicate",
    token="..."
)
demo.launch()
```

### Interactive Token Input

```python
import gradio as gr

# Prompt user for token
demo = gr.load(
    "private-model",
    src="models",
    accept_token=True
)
demo.launch()
```

Sources: [gradio/external.py:65-68](), [test/test_external.py:33-126]()

## Error Handling

### Common Errors

| Error Type | Condition | Location |
|------------|-----------|----------|
| `ValueError` | `src` not provided and name format invalid | [gradio/external.py:74-76]() |
| `ValueError` | Invalid `src` parameter value | [gradio/external.py:81-83]() |
| `GradioVersionIncompatibleError` | Space uses incompatible Gradio version | [test/test_external.py:141-153]() |
| `TooManyRequestsError` | Inference API rate limit exceeded | Exception class |
| `PermissionError` | Unsafe URL proxy attempt | [gradio/routes.py:369]() |

### Version Compatibility

When loading Spaces, Gradio checks for version compatibility:

```python
if client_utils.is_http_url_like(name):
    # For direct URLs, version check may not be possible
    pass
else:
    # For Space names, version is checked automatically
    # Raises GradioVersionIncompatibleError if incompatible
    pass
```

Sources: [test/test_external.py:141-153]()

## Component Configuration and Proxy URLs

When loading models/Spaces, Gradio tracks proxy URLs for secure resource loading:

```python
# In Blocks class
self.proxy_urls: set[str] = set()

# URLs are added when loading external resources
if client_utils.is_http_url_like(url):
    self.proxy_urls.add(url)
```

This enables:
- Safe proxying of external resources (e.g., example images, avatars)
- SSRF protection by whitelisting known-safe URLs
- Automatic handling of HuggingFace resource URLs

The proxy system uses the `/proxy` route to fetch external resources while maintaining security:

```python
@app.get("/proxy")
async def proxy(url: str):
    rp_req = app.build_proxy_request(url)
    # ... proxy request handling
```

Sources: [gradio/routes.py:360-375](), [gradio/blocks.py]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/changes/action.yml](.github/actions/changes/action.yml)
- [.github/actions/install-all-deps/action.yml](.github/actions/install-all-deps/action.yml)
- [.github/actions/install-frontend-deps/action.yml](.github/actions/install-frontend-deps/action.yml)
- [.github/workflows/delete-stale-spaces.yml](.github/workflows/delete-stale-spaces.yml)
- [.github/workflows/generate-changeset.yml](.github/workflows/generate-changeset.yml)
- [.github/workflows/npm-previews.yml](.github/workflows/npm-previews.yml)
- [.github/workflows/previews-build.yml](.github/workflows/previews-build.yml)
- [.github/workflows/previews-deploy.yml](.github/workflows/previews-deploy.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/storybook-build.yml](.github/workflows/storybook-build.yml)
- [.github/workflows/storybook-deploy.yml](.github/workflows/storybook-deploy.yml)
- [.github/workflows/test-functional.yml](.github/workflows/test-functional.yml)
- [.github/workflows/test-hygiene.yml](.github/workflows/test-hygiene.yml)
- [.github/workflows/test-python.yml](.github/workflows/test-python.yml)
- [.github/workflows/tests-js.yml](.github/workflows/tests-js.yml)
- [.github/workflows/trigger-changeset.yml](.github/workflows/trigger-changeset.yml)
- [.github/workflows/update-checks.yml](.github/workflows/update-checks.yml)
- [.github/workflows/website-build.yml](.github/workflows/website-build.yml)
- [.github/workflows/website-deploy.yml](.github/workflows/website-deploy.yml)
- [.github/workflows/website-docs-build.yml](.github/workflows/website-docs-build.yml)
- [.github/workflows/website-docs-deploy.yml](.github/workflows/website-docs-deploy.yml)
- [client/js/CHANGELOG.md](client/js/CHANGELOG.md)
- [client/js/package.json](client/js/package.json)
- [gradio/CHANGELOG.md](gradio/CHANGELOG.md)
- [gradio/package.json](gradio/package.json)
- [js/_website/CHANGELOG.md](js/_website/CHANGELOG.md)
- [js/_website/package.json](js/_website/package.json)
- [js/app/CHANGELOG.md](js/app/CHANGELOG.md)
- [js/app/package.json](js/app/package.json)
- [js/audio/CHANGELOG.md](js/audio/CHANGELOG.md)
- [js/audio/package.json](js/audio/package.json)
- [js/chatbot/CHANGELOG.md](js/chatbot/CHANGELOG.md)
- [js/chatbot/package.json](js/chatbot/package.json)
- [js/dataframe/CHANGELOG.md](js/dataframe/CHANGELOG.md)
- [js/dataframe/package.json](js/dataframe/package.json)
- [js/gallery/CHANGELOG.md](js/gallery/CHANGELOG.md)
- [js/gallery/package.json](js/gallery/package.json)
- [js/image/CHANGELOG.md](js/image/CHANGELOG.md)
- [js/image/package.json](js/image/package.json)
- [js/markdown/package.json](js/markdown/package.json)
- [js/preview/CHANGELOG.md](js/preview/CHANGELOG.md)
- [js/preview/package.json](js/preview/package.json)
- [js/video/CHANGELOG.md](js/video/CHANGELOG.md)
- [js/video/package.json](js/video/package.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/upload_website_demos.py](scripts/upload_website_demos.py)

</details>



This document covers Gradio's build and deployment infrastructure, including the frontend JavaScript build system, Python packaging, CI/CD pipeline, and various deployment options. The system supports multiple build targets and deployment environments, from local development to cloud platforms.

For information about the development workflow and contribution process, see [Contributing to Gradio](#8.1). For details about the testing infrastructure that integrates with the build system, see [Testing Infrastructure](#7.1).

## Build System Overview

Gradio employs a hybrid build architecture combining Python packaging with a JavaScript monorepo managed by PNPM. The build system uses `pnpm` workspaces to manage 60+ JavaScript packages and coordinates frontend/backend builds through custom scripts.

### Build Architecture

```mermaid
graph TB
    subgraph "Source_Code"
        PythonSrc["gradio/<br/>Python Backend"]
        JSSrc["js/<br/>Component Packages"]
        ClientSrc["client/js/<br/>@gradio/client"]
        AppSrc["js/app/<br/>@self/app"]
    end
    
    subgraph "Build_Tools"
        PNPM["pnpm@10.17.0<br/>Workspace Manager"]
        Vite["Vite 7.x<br/>Build Tool"]
        SvelteKit["@sveltejs/kit<br/>App Framework"]
        UV["uv 0.9.2<br/>Python Installer"]
    end
    
    subgraph "Build_Scripts"
        BuildScript["pnpm build"]
        CSSScript["pnpm css"]
        PackageScript["pnpm package"]
        DevScript["pnpm dev"]
    end
    
    subgraph "Artifacts"
        AppBuild["js/app/build/<br/>Main UI"]
        Templates["gradio/templates/<br/>Served Assets"]
        ComponentDist["js/*/dist/<br/>Component Packages"]
        ClientDist["client/js/dist/<br/>API Client"]
    end
    
    JSSrc --> PNPM
    ClientSrc --> PNPM
    AppSrc --> PNPM
    
    PNPM --> BuildScript
    PNPM --> CSSScript
    PNPM --> PackageScript
    PNPM --> DevScript
    
    BuildScript --> Vite
    DevScript --> Vite
    PackageScript --> SvelteKit
    
    Vite --> AppBuild
    Vite --> ClientDist
    SvelteKit --> ComponentDist
    
    AppBuild --> Templates
    
    PythonSrc --> UV
```

Sources: [package.json:1-175](), [pnpm-lock.yaml:1-10](), [js/app/package.json:1-34](), [client/js/package.json:1-46]()

## Frontend Build System

The frontend uses a PNPM monorepo architecture with multiple build targets. The primary applications are `@self/app` (main Gradio interface), `@self/spa` (single-page application), and `@gradio/lite` (WebAssembly version).

### Frontend Package Architecture

```mermaid
graph TB
    subgraph "Core_Applications"
        App["@self/app<br/>Main App<br/>js/app/"]
        Spa["@self/spa<br/>SPA Mode<br/>js/spa/"]
        Website["website<br/>Docs Site<br/>js/_website/"]
    end
    
    subgraph "Component_Packages"
        Client["@gradio/client<br/>client/js/"]
        Core["@gradio/core<br/>js/core/"]
        Theme["@gradio/theme<br/>js/theme/"]
        Chatbot["@gradio/chatbot<br/>js/chatbot/"]
        Dataframe["@gradio/dataframe<br/>js/dataframe/"]
        Audio["@gradio/audio<br/>js/audio/"]
        MoreComponents["30+ more components<br/>js/*/"]
    end
    
    subgraph "Build_Utilities"
        BuildPkg["@self/build<br/>js/build/"]
        Preview["@gradio/preview<br/>js/preview/"]
        Tootils["@self/tootils<br/>js/tootils/"]
    end
    
    subgraph "Build_Outputs"
        AppBuild["js/app/build/<br/>Node.js Server"]
        SpaBuild["js/spa/dist/<br/>Static Files"]
        WebsiteBuild["js/_website/build/<br/>Static Site"]
        ComponentDist["Component dist/<br/>Packaged Components"]
    end
    
    App --> Core
    Spa --> Core
    Website --> Core
    
    Core --> Client
    Core --> Theme
    Core --> Chatbot
    Core --> Dataframe
    Core --> Audio
    Core --> MoreComponents
    
    App --> AppBuild
    Spa --> SpaBuild
    Website --> WebsiteBuild
    MoreComponents --> ComponentDist
```

The build process follows these key steps:

1. **CSS Generation**: `pnpm css` generates theme CSS from `@gradio/theme` via [package.json:7]()
2. **Client Building**: `@gradio/client` builds first as a dependency via [package.json:13]()
3. **Component Packaging**: `pnpm package` builds all `@gradio/*` component packages via [package.json:28]()
4. **Application Building**: Main apps use Vite with SvelteKit adapters via [package.json:8]()
5. **Template Copying**: Build artifacts are copied to `gradio/templates/`

Sources: [package.json:5-29](), [js/app/package.json:1-34](), [js/_website/package.json:1-43](), [js/core/package.json:1-92](), [client/js/package.json:1-46]()

### Build Commands and Targets

| Command | Purpose | Output |
|---------|---------|---------|
| `pnpm dev` | Development server with hot reload | `localhost:9876` |
| `pnpm css` | Generate theme CSS files | `@gradio/theme/src/` |
| `pnpm build` | Build main app, SPA, and preview | `gradio/templates/` |
| `pnpm package` | Package all component libraries | `js/*/dist/` |
| `pnpm website` | Build documentation website | `js/_website/build/` |
| `pnpm test` | Run JavaScript unit tests | Test results |
| `pnpm test:browser` | Run browser functional tests | Playwright reports |
| `pnpm format:check` | Check code formatting | Prettier validation |
| `pnpm lint` | Lint JavaScript code | ESLint results |

The build system uses `cross-env` for cross-platform compatibility and `NODE_OPTIONS='--max-old-space-size=8192'` for memory-intensive builds via [package.json:8]().

Sources: [package.json:5-29](), [js/app/package.json:5-12](), [js/_website/package.json:5-11]()

## Python Build System

The Python build system uses standard Python packaging tools with `uv` for dependency management. The version is maintained in `gradio/package.json` and the build produces wheel files for distribution.

### Build Configuration

```mermaid
graph LR
    subgraph "Build_Tools"
        UV["uv 0.9.2<br/>Dependency Manager"]
        PythonBuild["python -m build<br/>Build Tool"]
        SetupTools["setuptools<br/>Build Backend"]
    end
    
    subgraph "Source_Structure"
        GradioDir["gradio/<br/>Python Package"]
        Templates["gradio/templates/<br/>Frontend Assets"]
        ClientPy["client/python/<br/>Python Client"]
        Version["gradio/package.json<br/>Version Info"]
    end
    
    subgraph "Build_Process"
        InstallDeps["uv pip install -e ."]
        BuildWheel["python -m build -w"]
        CopyAssets["Copy Frontend Build"]
    end
    
    subgraph "Artifacts"
        Wheel["dist/gradio-X.X.X-py3-none-any.whl"]
        ClientWheel["dist/gradio_client-X.X.X-py3-none-any.whl"]
    end
    
    UV --> InstallDeps
    PythonBuild --> BuildWheel
    
    GradioDir --> BuildWheel
    Templates --> BuildWheel
    Version --> BuildWheel
    
    CopyAssets --> Templates
    
    BuildWheel --> Wheel
    ClientPy --> ClientWheel
```

Key build components include:

- **Version Management**: Version read from `gradio/package.json` via [gradio/package.json:3]()
- **Frontend Integration**: Pre-built frontend assets copied to `gradio/templates/`
- **Client Library**: Separate `gradio_client` package in `client/python/`
- **Build Command**: `python -m build -w` creates wheel files via [.github/workflows/previews-build.yml:49-53]()

Sources: [gradio/package.json:1-6](), [client/js/package.json:1-46](), [.github/workflows/previews-build.yml:49-58]()

## CI/CD Pipeline

The build and deployment pipeline is implemented through GitHub Actions with reusable action components and multiple workflow types for testing, building, and deploying.

### CI/CD Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger_Events"
        PullRequest["Pull Request<br/>opened/sync/labeled"]
        PushMain["Push to main"]
        WorkflowDispatch["Manual Trigger<br/>workflow_dispatch"]
    end
    
    subgraph "Test_Workflows"
        TestPython["test-python.yml<br/>Python Tests"]
        TestJS["tests-js.yml<br/>JS Tests"]
        TestFunctional["test-functional.yml<br/>Playwright Tests"]
        TestHygiene["test-hygiene.yml<br/>Code Quality"]
    end
    
    subgraph "Build_Workflows"
        PreviewsBuild["previews-build.yml<br/>Build Demos"]
        WebsiteBuild["website-build.yml<br/>Build Docs"]
        StorybookBuild["storybook-build.yml<br/>Build Storybook"]
    end
    
    subgraph "Deploy_Workflows"
        PreviewsDeploy["previews-deploy.yml<br/>HF Spaces"]
        WebsiteDeploy["website-deploy.yml<br/>Cloudflare"]
        StorybookDeploy["storybook-deploy.yml<br/>Chromatic"]
        Publish["publish.yml<br/>PyPI/NPM"]
    end
    
    subgraph "Quality_Workflows"
        GenerateChangeset["generate-changeset.yml<br/>Version Management"]
        UpdateChecks["update-checks.yml<br/>Status Updates"]
    end
    
    PullRequest --> TestPython
    PullRequest --> TestJS
    PullRequest --> TestFunctional
    PullRequest --> GenerateChangeset
    
    PushMain --> Publish
    
    TestPython --> PreviewsBuild
    PreviewsBuild --> PreviewsDeploy
    
    WebsiteBuild --> WebsiteDeploy
    StorybookBuild --> StorybookDeploy
    
    Publish --> WebsiteBuild
```

### Reusable Actions

The CI/CD system uses two main reusable actions:

**install-all-deps Action** ([.github/actions/install-all-deps/action.yml]())
- Installs Python (via `actions/setup-python`) and Node.js dependencies
- Uses `uv` for fast Python package installation via [.github/actions/install-all-deps/action.yml:49-60]()
- Supports Ubuntu and Windows via [.github/actions/install-all-deps/action.yml:25-34]()
- Caches dependencies based on requirements files via [.github/actions/install-all-deps/action.yml:65-73]()
- Installs ffmpeg for media processing via [.github/actions/install-all-deps/action.yml:74-75]()

**install-frontend-deps Action** ([.github/actions/install-frontend-deps/action.yml]())
- Installs pnpm@10.17.0 via [.github/actions/install-frontend-deps/action.yml:19-22]()
- Sets up Node.js 24 with pnpm caching via [.github/actions/install-frontend-deps/action.yml:23-27]()
- Runs `pnpm i --frozen-lockfile --ignore-scripts` via [.github/actions/install-frontend-deps/action.yml:28-30]()
- Builds CSS and frontend if not cached via [.github/actions/install-frontend-deps/action.yml:31-37]()

### Test Workflows

**Python Tests** ([.github/workflows/test-python.yml]())
- Runs on Ubuntu and Windows (conditional) via [.github/workflows/test-python.yml:47-52]()
- Tests both "flaky" and "not flaky" test categories via [.github/workflows/test-python.yml:48]()
- Runs linting with `./scripts/lint_backend.sh` via [.github/workflows/test-python.yml:64-67]()
- Executes parallel tests with `pytest -n auto` via [.github/workflows/test-python.yml:77-80]()

**JavaScript Tests** ([.github/workflows/tests-js.yml]())
- Runs format checking with `pnpm format:check` via [.github/workflows/tests-js.yml:56]()
- Executes unit tests with `pnpm test:run` via [.github/workflows/tests-js.yml:62]()

**Functional Tests** ([.github/workflows/test-functional.yml]())
- Tests both SSR and non-SSR modes via [.github/workflows/test-functional.yml:47]()
- Installs Playwright browsers via [.github/workflows/test-functional.yml:62]()
- Runs browser tests with `pnpm test:browser` via [.github/workflows/test-functional.yml:66-70]()
- Includes reload mode tests via [.github/workflows/test-functional.yml:82-85]()

Sources: [.github/actions/install-all-deps/action.yml:1-99](), [.github/actions/install-frontend-deps/action.yml:1-38](), [.github/workflows/test-python.yml:1-86](), [.github/workflows/tests-js.yml:1-64](), [.github/workflows/test-functional.yml:1-93]()

## Deployment Options

Gradio supports multiple deployment strategies, from local development to cloud platforms, with specialized builds for different environments.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Local Deployment"
        LocalDev["Local Development<br/>gradio app.py"]
        HotReload["Hot Reload<br/>--reload flag"]
        DevServer["Development Server<br/>localhost:7860"]
    end
    
    subgraph "Cloud Deployment"
        HFSpaces["Hugging Face Spaces<br/>app.py + requirements.txt"]
        CustomServer["Custom Server<br/>Self-hosted"]
        StaticDeploy["Static Deployment<br/>Gradio Lite"]
    end
    
    subgraph "Specialized Builds"
        SSRBuild["SSR Build<br/>@sveltejs/adapter-node"]
        LiteWASM["Lite WASM Build<br/>Pyodide Integration"]
        MCPServer["MCP Server<br/>Model Context Protocol"]
    end
    
    subgraph "Build Artifacts"
        PythonWheel["Python Package<br/>pip install gradio"]
        JSAssets["JavaScript Assets<br/>gradio/templates/"]
        LiteBundle["Lite Bundle<br/>@gradio/lite"]
    end
    
    LocalDev --> DevServer
    HotReload --> DevServer
    
    HFSpaces --> PythonWheel
    CustomServer --> PythonWheel
    StaticDeploy --> LiteBundle
    
    SSRBuild --> JSAssets
    LiteWASM --> LiteBundle
    MCPServer --> PythonWheel
    
    PythonWheel --> JSAssets
```

### Deployment Targets

| Target | Build Command | Output | Use Case |
|--------|---------------|--------|----------|
| **Local Dev** | `python app.py` | Direct execution | Development & testing |
| **HF Spaces** | Auto-build from repo | Docker container | Cloud hosting |  
| **Custom Server** | `pip install gradio` | Installed package | Self-hosted production |
| **Static/Lite** | `pnpm build:lite` | WASM bundle | Client-side execution |
| **SSR** | `pnpm build` | Node.js app | Server-side rendering |

The system automatically handles asset copying and template generation through build hooks:

- **Frontend Integration**: Custom hook copies built assets via [pyproject.toml:89-90]()
- **Lite Compilation**: Specialized hook for WASM builds via [pyproject.toml:86-87]()
- **Template Management**: Built frontend assets stored in `gradio/templates/`

### Website and Documentation Deployment

The documentation website has its own build pipeline:

- **Build Command**: `pnpm --filter @gradio/website build` via [package.json:29]()
- **Static Generation**: Uses SvelteKit static adapter
- **Deployment**: Supports Vercel and Cloudflare Pages via [js/_website/package.json:32]()

Sources: [pyproject.toml:72-90](), [js/_website/package.json:1-39](), [js/lite/package.json:13-17](), [js/app/package.json:33]()

---

# Page: Frontend Build System

# Frontend Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/changes/action.yml](.github/actions/changes/action.yml)
- [.github/actions/install-all-deps/action.yml](.github/actions/install-all-deps/action.yml)
- [.github/actions/install-frontend-deps/action.yml](.github/actions/install-frontend-deps/action.yml)
- [.github/workflows/delete-stale-spaces.yml](.github/workflows/delete-stale-spaces.yml)
- [.github/workflows/generate-changeset.yml](.github/workflows/generate-changeset.yml)
- [.github/workflows/npm-previews.yml](.github/workflows/npm-previews.yml)
- [.github/workflows/previews-build.yml](.github/workflows/previews-build.yml)
- [.github/workflows/previews-deploy.yml](.github/workflows/previews-deploy.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/storybook-build.yml](.github/workflows/storybook-build.yml)
- [.github/workflows/storybook-deploy.yml](.github/workflows/storybook-deploy.yml)
- [.github/workflows/test-functional.yml](.github/workflows/test-functional.yml)
- [.github/workflows/test-hygiene.yml](.github/workflows/test-hygiene.yml)
- [.github/workflows/test-python.yml](.github/workflows/test-python.yml)
- [.github/workflows/tests-js.yml](.github/workflows/tests-js.yml)
- [.github/workflows/trigger-changeset.yml](.github/workflows/trigger-changeset.yml)
- [.github/workflows/update-checks.yml](.github/workflows/update-checks.yml)
- [.github/workflows/website-build.yml](.github/workflows/website-build.yml)
- [.github/workflows/website-deploy.yml](.github/workflows/website-deploy.yml)
- [.github/workflows/website-docs-build.yml](.github/workflows/website-docs-build.yml)
- [.github/workflows/website-docs-deploy.yml](.github/workflows/website-docs-deploy.yml)
- [client/js/CHANGELOG.md](client/js/CHANGELOG.md)
- [client/js/package.json](client/js/package.json)
- [gradio/CHANGELOG.md](gradio/CHANGELOG.md)
- [gradio/package.json](gradio/package.json)
- [js/_website/CHANGELOG.md](js/_website/CHANGELOG.md)
- [js/_website/package.json](js/_website/package.json)
- [js/app/CHANGELOG.md](js/app/CHANGELOG.md)
- [js/app/package.json](js/app/package.json)
- [js/audio/CHANGELOG.md](js/audio/CHANGELOG.md)
- [js/audio/package.json](js/audio/package.json)
- [js/chatbot/CHANGELOG.md](js/chatbot/CHANGELOG.md)
- [js/chatbot/package.json](js/chatbot/package.json)
- [js/dataframe/CHANGELOG.md](js/dataframe/CHANGELOG.md)
- [js/dataframe/package.json](js/dataframe/package.json)
- [js/gallery/CHANGELOG.md](js/gallery/CHANGELOG.md)
- [js/gallery/package.json](js/gallery/package.json)
- [js/image/CHANGELOG.md](js/image/CHANGELOG.md)
- [js/image/package.json](js/image/package.json)
- [js/markdown/package.json](js/markdown/package.json)
- [js/preview/CHANGELOG.md](js/preview/CHANGELOG.md)
- [js/preview/package.json](js/preview/package.json)
- [js/video/CHANGELOG.md](js/video/CHANGELOG.md)
- [js/video/package.json](js/video/package.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/upload_website_demos.py](scripts/upload_website_demos.py)

</details>



This document explains the frontend build and packaging architecture for the Gradio codebase. It covers how Gradio's UI components are built, packaged, and distributed. For information about the continuous integration and deployment pipeline, see [CI/CD Pipeline](#5.2).

## Overview

Gradio uses a pnpm workspace monorepo architecture defined in [package.json:1-175](). The repository contains:

- **Frontend**: Svelte 5 components in `js/*` directories, TypeScript client libraries
- **Backend**: Python code in `gradio/` and `client/python/`
- **Distribution**: NPM packages published to registry, frontend assets bundled into Python wheel

The frontend build system orchestrates:
1. Svelte component compilation via `@sveltejs/package` 
2. TypeScript compilation and bundling with Vite and esbuild
3. Theme CSS generation from `@gradio/theme`
4. NPM package creation for components
5. Asset bundling for Python package inclusion

**Build System Architecture**

```mermaid
flowchart TB
    subgraph "Source Files"
        SvelteFiles["js/*/Index.svelte<br/>Component Source"]
        TSFiles["js/*/src/*.ts<br/>TypeScript Code"]
        ThemeFiles["js/theme/src/"]
    end

    subgraph "Build Tools"
        PNPM["pnpm@10.17.0<br/>Workspace Manager"]
        Vite["vite@7.2.2<br/>Dev Server & Bundler"]
        ESBuild["esbuild@0.25.12<br/>TS Compiler"]
        SveltePackage["@sveltejs/package@2.5.4<br/>Component Packager"]
        SvelteKit["@sveltejs/kit@2.49.0<br/>App Framework"]
    end

    subgraph "Build Outputs"
        ComponentDist["js/*/dist/<br/>Compiled Components"]
        NPMPackages["@gradio/* packages<br/>Published to NPM"]
        AppBuild["js/app/build/<br/>SvelteKit Output"]
        PyAssets["gradio/templates/<br/>Python Package Assets"]
    end

    SvelteFiles --> SveltePackage
    TSFiles --> ESBuild
    ThemeFiles --> Vite
    
    SveltePackage --> ComponentDist
    ESBuild --> ComponentDist
    
    PNPM --> Vite
    PNPM --> SveltePackage
    PNPM --> SvelteKit
    
    Vite --> AppBuild
    SvelteKit --> AppBuild
    ComponentDist --> NPMPackages
    
    AppBuild --> PyAssets
    NPMPackages --> NPMRegistry["NPM Registry"]
    PyAssets --> PyWheel["gradio-*.whl"]
```

Sources: 
- [package.json:1-175](package.json)
- [pnpm-lock.yaml:1-10](pnpm-lock.yaml)
- [js/app/package.json:1-35](js/app/package.json)
- [gradio/package.json:1-6](gradio/package.json)

## Monorepo Structure

### Package Organization

Gradio's frontend code is organized into pnpm workspace packages. The workspace root [package.json](package.json) defines `pnpm@10.17.0` as the package manager and lists all component packages as devDependencies. Each package has independent versioning controlled by changesets.

**Workspace Package Categories**

```mermaid
flowchart TB
    subgraph "UI Component Packages (js/*)"
        Chatbot["@gradio/chatbot@0.28.0<br/>js/chatbot/"]
        Dataframe["@gradio/dataframe@0.21.0<br/>js/dataframe/"]
        Audio["@gradio/audio@0.20.0<br/>js/audio/"]
        Image["@gradio/image@0.24.0<br/>js/image/"]
        Video["@gradio/video@0.17.0<br/>js/video/"]
        More["30+ other components"]
    end
    
    subgraph "Core Infrastructure (js/*)"
        Client["@gradio/client@2.0.0<br/>client/js/"]
        Core["@gradio/core@1.0.1<br/>js/core/"]
        Theme["@gradio/theme@0.5.0<br/>js/theme/"]
        Atoms["@gradio/atoms@0.19.0<br/>js/atoms/"]
        Utils["@gradio/utils@0.10.3<br/>js/utils/"]
        Build["@self/build@0.5.0<br/>js/build/"]
    end
    
    subgraph "Application Packages"
        App["@self/app@2.0.1<br/>js/app/<br/>SvelteKit with adapter-node"]
        SPA["@self/spa<br/>js/spa/<br/>Single Page Application"]
        Website["@gradio/website@0.67.0<br/>js/_website/<br/>adapter-vercel"]
        SpacesTest["@self/spaces-test<br/>js/_spaces-test/<br/>adapter-auto"]
    end
    
    subgraph "Build Tools"
        Preview["@gradio/preview@0.15.1<br/>js/preview/<br/>Component Dev Server"]
        Tootils["@self/tootils<br/>js/tootils/<br/>Build Utilities"]
    end
    
    Chatbot --> Atoms
    Chatbot --> Client
    Chatbot --> Utils
    Dataframe --> Atoms
    Audio --> Atoms
    
    Core --> Client
    Core --> Theme
    Core --> Utils
    
    App --> Core
    App --> Client
    App --> Theme
    App --> Build
    
    SPA --> Core
    Website --> Theme
```

The workspace uses `workspace:^` protocol in package.json dependencies to link local packages, enabling cross-package development without publishing.

Sources:
- [package.json:93-169](package.json)
- [pnpm-lock.yaml:12-409](pnpm-lock.yaml)
- [js/app/package.json:25-33](js/app/package.json)
- [js/chatbot/package.json:1-49](js/chatbot/package.json)
- [js/core/package.json:1-106](js/core/package.json)
- [client/js/package.json:1-46](client/js/package.json)

### Component Package Structure

Each UI component package follows a standardized structure with specific export configurations:

| File/Directory | Purpose | Example |
|----------------|---------|---------|
| `Index.svelte` | Main component implementation | `js/chatbot/Index.svelte` |
| `Example.svelte` | Example for documentation | `js/chatbot/Example.svelte` |
| `package.json` | Package metadata, exports, dependencies | `js/chatbot/package.json` |
| `src/` | Additional TypeScript source files | `js/dataframe/src/` |
| `dist/` | Compiled output (generated by svelte-package) | `js/*/dist/` |
| `CHANGELOG.md` | Version history managed by changesets | `js/chatbot/CHANGELOG.md` |

**Package Exports Configuration**

Component packages define multiple export paths in package.json:

```json
{
  "exports": {
    ".": {
      "gradio": "./Index.svelte",           // Source for Gradio build
      "svelte": "./dist/Index.svelte",      // Compiled Svelte
      "types": "./dist/Index.svelte.d.ts"   // Type definitions
    },
    "./example": {
      "gradio": "./Example.svelte",
      "svelte": "./dist/Example.svelte",
      "types": "./dist/Example.svelte.d.ts"
    },
    "./package.json": "./package.json"
  }
}
```

**Component Build Process**

```mermaid
flowchart LR
    subgraph "Source Files"
        IndexSvelte["Index.svelte<br/>Main Component"]
        ExampleSvelte["Example.svelte<br/>Demo Component"]
        TSFiles["src/*.ts<br/>TypeScript Utilities"]
        PackageJSON["package.json<br/>Exports Config"]
    end
    
    subgraph "Build via svelte-package"
        SvelteCompiler["Svelte Compiler<br/>svelte@5.43.14"]
        TSCompiler["TypeScript Compiler<br/>typescript@5.9.3"]
    end
    
    subgraph "Build Artifacts"
        DistSvelte["dist/Index.svelte<br/>Compiled Component"]
        DistExample["dist/Example.svelte<br/>Compiled Example"]
        DistTypes["dist/*.d.ts<br/>Type Definitions"]
    end
    
    IndexSvelte --> SvelteCompiler
    ExampleSvelte --> SvelteCompiler
    TSFiles --> TSCompiler
    
    SvelteCompiler --> DistSvelte
    SvelteCompiler --> DistExample
    TSCompiler --> DistTypes
    
    PackageJSON -.defines.-> DistSvelte
    PackageJSON -.defines.-> DistExample
```

The `"main_changeset": true` field in package.json marks packages for version management by the changesets system.

Sources:
- [js/chatbot/package.json:1-49](js/chatbot/package.json)
- [js/dataframe/package.json:1-52](js/dataframe/package.json)
- [js/audio/package.json:1-61](js/audio/package.json)
- [js/video/package.json:1-59](js/video/package.json)
- [package.json:46-48](package.json)

## Build Tools and Process

### Core Build Tools

The build system uses these primary tools specified in [package.json](package.json):

| Tool | Version | Purpose |
|------|---------|---------|
| `pnpm` | 10.17.0 | Workspace manager, dependency installation |
| `vite` | 7.2.2 | Dev server, production bundling |
| `@sveltejs/package` | 2.5.4 | Svelte component package builder (patched) |
| `@sveltejs/kit` | 2.49.0 | Application framework for `@self/app` |
| `@sveltejs/vite-plugin-svelte` | 6.2.1 | Svelte integration for Vite |
| `esbuild` | 0.25.12 | Fast JavaScript/TypeScript compiler |
| `typescript` | 5.9.3 | Type checker and compiler |
| `svelte` | 5.43.14 | Svelte 5 compiler |
| `svelte-check` | 4.3.2 | Type checking for Svelte files |

**Build Tool Pipeline**

```mermaid
flowchart TB
    subgraph "Source Code"
        ComponentSvelte["js/*/Index.svelte<br/>Svelte 5 Components"]
        ComponentTS["js/*/src/*.ts<br/>TypeScript Logic"]
        AppSvelte["js/app/src/**/*.svelte<br/>SvelteKit App"]
        ThemeCSS["js/theme/src/**<br/>Theme Definitions"]
    end
    
    subgraph "Build Tools & Configs"
        ViteConfig["vite.config.ts<br/>Bundler Config"]
        TSConfig["tsconfig.json<br/>TypeScript Config"]
        SvelteKitConfig["js/app/svelte.config.js<br/>SvelteKit Config"]
        SveltePackageCmd["svelte-package<br/>--input . --tsconfig ../../tsconfig.json"]
    end
    
    subgraph "Build Processes"
        ComponentBuild["Component Build<br/>pnpm package"]
        AppBuild["App Build<br/>pnpm --filter @self/app build"]
        ThemeBuild["Theme Build<br/>pnpm --filter @gradio/theme generate"]
        ClientBuild["Client Build<br/>pnpm --filter @gradio/client build"]
    end
    
    subgraph "Outputs"
        ComponentDist["js/*/dist/<br/>Compiled Components + .d.ts"]
        AppDist["js/app/build/<br/>SvelteKit SSR Output"]
        ClientDist["client/js/dist/<br/>browser.js + index.js"]
        ThemeDist["js/theme/src/pollen.css<br/>Generated Theme CSS"]
    end
    
    ComponentSvelte --> SveltePackageCmd
    ComponentTS --> SveltePackageCmd
    SveltePackageCmd --> ComponentBuild
    TSConfig --> ComponentBuild
    ComponentBuild --> ComponentDist
    
    AppSvelte --> AppBuild
    ViteConfig --> AppBuild
    SvelteKitConfig --> AppBuild
    AppBuild --> AppDist
    
    ThemeCSS --> ThemeBuild
    ThemeBuild --> ThemeDist
    
    ComponentTS --> ClientBuild
    ClientBuild --> ClientDist
```

The `@sveltejs/package` tool is patched (see `pnpm-lock.yaml` patchedDependencies) to customize the build behavior.

Sources:
- [package.json:35-91](package.json)
- [pnpm-lock.yaml:7-10](pnpm-lock.yaml)
- [js/app/package.json:14-23](js/app/package.json)
- [client/js/package.json:26-35](client/js/package.json)
- [js/preview/package.json:10-41](js/preview/package.json)

### Build Commands

Root-level build commands from [package.json:5-29](package.json):

| Command | Implementation | Purpose |
|---------|----------------|---------|
| `pnpm dev` | `pnpm css && pnpm --filter @gradio/preview build && pnpm --filter=@gradio/dataframe-interim build && pnpm --filter @self/app dev` | Start dev server with hot reload |
| `pnpm css` | `pnpm --filter @gradio/theme generate` | Generate theme CSS files |
| `pnpm build` | `pnpm css && pnpm --filter=@gradio/dataframe-interim build && cross-env NODE_OPTIONS='--max-old-space-size=8192' pnpm --filter @self/app build --emptyOutDir && pnpm --filter @self/spa build --emptyOutDir && pnpm --filter @gradio/preview build` | Full production build |
| `pnpm package` | `pnpm --filter @gradio/* --filter=!@gradio/client --filter=!@gradio/preview exec svelte-package --input=. --tsconfig=../../tsconfig.json` | Build all component packages |
| `pnpm test` | `pnpm --filter @gradio/client build && vitest dev --config .config/vitest.config.ts` | Run unit tests |
| `pnpm test:run` | `pnpm --filter @gradio/client build && vitest run --config .config/vitest.config.ts --reporter=verbose` | Run tests once |
| `pnpm test:browser` | `pnpm --filter @self/spa test:browser` | Run Playwright browser tests |
| `pnpm lint` | `ESLINT_USE_FLAT_CONFIG=true eslint -c .config/eslint.config.js js client/js` | ESLint code check |
| `pnpm format:write` | `prettier --ignore-path .config/.prettierignore --write --config .config/.prettierrc.json --plugin prettier-plugin-svelte .` | Format all code |
| `pnpm ts:check` | `svelte-check --tsconfig tsconfig.json --threshold error` | TypeScript type checking |
| `pnpm storybook` | `storybook dev -p 6006 --config-dir js/storybook` | Launch Storybook UI dev |
| `pnpm build-storybook` | `storybook build --config-dir js/storybook --webpack-stats-json` | Build static Storybook |
| `pnpm ci:version` | `changeset version && pnpm i --lockfile-only && node ./.changeset/fix_changelogs.cjs` | Update versions via changesets |
| `pnpm ci:publish` | `pnpm changeset tag && git push origin --tags && pnpm publish --no-git-checks --access public -r --filter=@gradio/*` | Publish packages to NPM |

**SvelteKit App Build** (`js/app/package.json`):

| Command | Purpose |
|---------|---------|
| `pnpm dev` | `vite dev` - Development server |
| `pnpm build` | `vite build && node after_build.js && node cleanup_build.js` - Production build with post-processing |
| `pnpm preview` | `vite preview` - Preview production build |

The build uses `cross-env NODE_OPTIONS='--max-old-space-size=8192'` to allocate 8GB RAM for large builds.

Sources:
- [package.json:5-29](package.json)
- [js/app/package.json:5-13](js/app/package.json)
- [js/_website/package.json:5-12](js/_website/package.json)

## SvelteKit Application Architecture

### Main Application Package

The `@self/app` package ([js/app/](js/app/)) is a SvelteKit 2 application that serves as the main Gradio frontend. It uses:

- **Adapter**: `@sveltejs/adapter-node@5.4.0` for Node.js SSR deployment
- **Framework**: SvelteKit 2.49.0 with Svelte 5.43.14
- **Build Tool**: Vite 7.2.2

**SvelteKit App Dependencies**

```mermaid
flowchart TB
    subgraph "SvelteKit App (js/app/)"
        AppRoutes["src/routes/<br/>SvelteKit Routes"]
        AppLayout["src/lib/<br/>Layouts & Logic"]
        AppConfig["svelte.config.js<br/>adapter-node config"]
        ViteConfig["vite.config.js<br/>Vite config"]
    end
    
    subgraph "Core Dependencies"
        GradioCore["@gradio/core@1.0.1<br/>Core UI framework"]
        GradioClient["@gradio/client@2.0.0<br/>API client"]
        GradioTheme["@gradio/theme@0.5.0<br/>Theming system"]
        SelfBuild["@self/build@0.5.0<br/>Build utilities"]
    end
    
    subgraph "External Dependencies"
        HFHeader["@huggingface/space-header@1.0.4<br/>Spaces UI header"]
        SveltePreprocess["svelte-preprocess@6.0.3<br/>CSS/TS preprocessing"]
    end
    
    subgraph "Build Output"
        BuildDir["build/<br/>SSR server + static assets"]
        ServerJS["build/index.js<br/>Node.js server entry"]
        ClientAssets["build/client/<br/>Client-side bundles"]
    end
    
    AppRoutes --> GradioCore
    AppRoutes --> GradioClient
    AppLayout --> GradioTheme
    
    GradioCore --> BuildDir
    AppConfig --> BuildDir
    ViteConfig --> BuildDir
    
    BuildDir --> ServerJS
    BuildDir --> ClientAssets
    
    HFHeader --> AppLayout
    SveltePreprocess --> AppConfig
```

The build creates an SSR-capable Node.js server at `js/app/build/index.js` that can render Gradio apps on the server.

Sources:
- [js/app/package.json:1-35](js/app/package.json)
- [js/app/CHANGELOG.md:1-15](js/app/CHANGELOG.md)

### Website Application

The `@gradio/website` package ([js/_website/](js/_website/)) serves the documentation site:

- **Adapter**: `@sveltejs/adapter-vercel@5.10.3` for Vercel deployment
- **Features**: MDSveX for Markdown rendering, PrismJS for syntax highlighting
- **Purpose**: Hosts gradio.app documentation and guides

The website build generates static assets deployed to Vercel and Cloudflare.

Sources:
- [js/_website/package.json:1-44](js/_website/package.json)
- [js/_website/CHANGELOG.md:1-40](js/_website/CHANGELOG.md)

### Spaces Test Application

The `@self/spaces-test` package ([js/_spaces-test/](js/_spaces-test/)) is used for testing on Hugging Face Spaces:

- **Adapter**: `@sveltejs/adapter-auto@6.1.1` for automatic deployment
- **Purpose**: Test environment that mimics Spaces deployment

This ensures compatibility with the Hugging Face Spaces hosting environment.

Sources:
- [pnpm-lock.yaml:430-456](pnpm-lock.yaml)

## Versioning and Package Management

### Changesets System

Gradio uses [@changesets/cli](https://github.com/changesets/changesets) for version management. The system tracks changes across the monorepo and coordinates releases:

- **Configuration**: `.changeset/config.json` defines changeset behavior
- **Changelogs**: Auto-generated using `@changesets/changelog-github@0.5.1`
- **Version Command**: `pnpm ci:version` updates versions and lockfile
- **Publish Command**: `pnpm ci:publish` publishes to NPM with tags

**Version Management Flow**

```mermaid
flowchart TB
    subgraph "Development"
        PRChanges["Pull Request<br/>Code Changes"]
        ChangesetAdd["pnpm changeset<br/>Add changeset file"]
        ChangesetFile[".changeset/*.md<br/>Change description"]
    end
    
    subgraph "Version Bump Process"
        VersionCmd["pnpm ci:version"]
        UpdateVersions["changeset version<br/>Update package.json versions"]
        UpdateLockfile["pnpm i --lockfile-only<br/>Update pnpm-lock.yaml"]
        FixChangelogs["fix_changelogs.cjs<br/>Clean up CHANGELOG.md"]
        UpdateCHANGELOG["Update CHANGELOG.md<br/>in each package"]
    end
    
    subgraph "Package Versions"
        GradioPkg["gradio/package.json<br/>version: 6.0.2"]
        AppPkg["js/app/package.json<br/>@self/app@2.0.1"]
        ClientPkg["client/js/package.json<br/>@gradio/client@2.0.0"]
        CorePkg["js/core/package.json<br/>@gradio/core@1.0.1"]
        ComponentPkgs["js/*/package.json<br/>Component versions"]
    end
    
    subgraph "Publishing"
        PublishCmd["pnpm ci:publish"]
        CreateTags["changeset tag<br/>Create git tags"]
        PushTags["git push origin --tags"]
        PublishNPM["pnpm publish -r<br/>Publish to NPM"]
    end
    
    PRChanges --> ChangesetAdd
    ChangesetAdd --> ChangesetFile
    
    ChangesetFile --> VersionCmd
    VersionCmd --> UpdateVersions
    UpdateVersions --> UpdateLockfile
    UpdateVersions --> UpdateCHANGELOG
    UpdateLockfile --> FixChangelogs
    
    UpdateVersions --> GradioPkg
    UpdateVersions --> AppPkg
    UpdateVersions --> ClientPkg
    UpdateVersions --> CorePkg
    UpdateVersions --> ComponentPkgs
    
    GradioPkg --> PublishCmd
    AppPkg --> PublishCmd
    ClientPkg --> PublishCmd
    
    PublishCmd --> CreateTags
    CreateTags --> PushTags
    PushTags --> PublishNPM
```

The `main_changeset: true` field in component package.json files marks them for tracking by the changesets system.

Sources:
- [package.json:23-25](package.json)
- [package.json:35-38](package.json)
- [gradio/package.json:2-3](gradio/package.json)
- [js/chatbot/package.json:30](js/chatbot/package.json)
- [js/dataframe/package.json:9](js/dataframe/package.json)

### Component CHANGELOG Files

Each component maintains a CHANGELOG.md with version history:

- **Format**: Markdown with version headers and change categories
- **Categories**: Features, Fixes, Dependency updates
- **Generation**: Automated by changesets based on changeset files
- **Linking**: GitHub PR and commit links auto-injected

Example from [js/chatbot/CHANGELOG.md:1-50](js/chatbot/CHANGELOG.md):

```markdown
## 0.28.0

### Features
- [#11908] Fix Chatbot autoscroll

### Fixes
- [#12240] Fixed hardcoded UI labels

### Dependencies
- @gradio/atoms@0.19.0
- @gradio/client@2.0.0
```

Sources:
- [js/chatbot/CHANGELOG.md:1-50](js/chatbot/CHANGELOG.md)
- [js/dataframe/CHANGELOG.md:1-50](js/dataframe/CHANGELOG.md)
- [js/audio/CHANGELOG.md:1-50](js/audio/CHANGELOG.md)
- [gradio/CHANGELOG.md:1-50](gradio/CHANGELOG.md)

## NPM Package Publishing

### Package Registry Configuration

JavaScript packages are published to the NPM registry with public access. The publishing process uses:

- **Registry**: Default NPM registry (registry.npmjs.org)
- **Access**: `--access public` for all `@gradio/*` scoped packages
- **Filter**: `pnpm publish -r --filter=@gradio/*` publishes all components
- **No Git Checks**: `--no-git-checks` flag skips git validation

**Component Package Exports**

Each published component package includes multiple export paths for different use cases:

```json
{
  "name": "@gradio/chatbot",
  "version": "0.28.0",
  "exports": {
    "./package.json": "./package.json",
    ".": {
      "gradio": "./Index.svelte",           // Gradio internal use
      "svelte": "./dist/Index.svelte",      // External Svelte projects
      "types": "./dist/Index.svelte.d.ts"   // TypeScript definitions
    },
    "./example": {
      "gradio": "./Example.svelte",
      "svelte": "./dist/Example.svelte",
      "types": "./dist/Example.svelte.d.ts"
    }
  },
  "peerDependencies": {
    "svelte": "^5.43.4"
  }
}
```

The `"gradio"` export points to source files for use within the Gradio monorepo, while `"svelte"` exports point to compiled artifacts for external consumers.

Sources:
- [package.json:24](package.json)
- [js/chatbot/package.json:31-39](js/chatbot/package.json)
- [js/dataframe/package.json:27-39](js/dataframe/package.json)
- [js/audio/package.json:29-51](js/audio/package.json)

### Client Package Distribution

The `@gradio/client` package has special build considerations:

- **Dual Builds**: Browser and Node.js builds from [client/js/package.json:26-35](client/js/package.json)
- **Browser Build**: `BROWSER_BUILD=true vite build` creates browser-compatible bundle
- **Exports**:
  ```json
  {
    "exports": {
      ".": {
        "gradio": "./src/index.ts",
        "browser": "./dist/browser.js",
        "import": "./dist/index.js",
        "default": "./dist/index.js"
      },
      "./browser.js": "./dist/browser.js"
    }
  }
  ```

The `browser` export provides a web-compatible version without Node.js dependencies.

Sources:
- [client/js/package.json:1-46](client/js/package.json)
- [client/js/CHANGELOG.md:1-50](client/js/CHANGELOG.md)

## Development Workflow

### Initial Setup

1. **Install pnpm**: Requires `pnpm@10.17.0` specified in [package.json:174](package.json)
2. **Install dependencies**: Run `pnpm i` at repository root
3. **Build prerequisite packages**:
   ```bash
   pnpm --filter @gradio/theme generate      # Generate CSS
   pnpm --filter @gradio/preview build       # Build dev preview tool
   pnpm --filter @gradio/dataframe-interim build  # Build dataframe dependency
   ```

### Development Server

Start the development server with hot module replacement:

```bash
pnpm dev
# Runs: pnpm css && pnpm --filter @gradio/preview build && 
#       pnpm --filter=@gradio/dataframe-interim build && 
#       pnpm --filter @self/app dev
```

This launches the SvelteKit dev server at `http://localhost:5173` with:
- Hot reload for Svelte components
- TypeScript compilation on-the-fly
- CSS updates without full page refresh

**Development Workflow Diagram**

```mermaid
flowchart LR
    subgraph "Setup Phase"
        Clone["git clone<br/>gradio repo"]
        Install["pnpm i<br/>Install deps"]
        BuildTheme["pnpm css<br/>Generate theme"]
    end
    
    subgraph "Development Loop"
        StartDev["pnpm dev<br/>Start dev server"]
        EditCode["Edit .svelte/.ts<br/>in js/* or client/js/"]
        HMR["Hot Module Reload<br/>Browser updates"]
        Test["Manual testing<br/>or pnpm test"]
    end
    
    subgraph "Pre-commit"
        Format["pnpm format:write<br/>Prettier formatting"]
        Lint["pnpm lint<br/>ESLint check"]
        TypeCheck["pnpm ts:check<br/>svelte-check"]
        AddChangeset["pnpm changeset<br/>Document changes"]
    end
    
    subgraph "Build Verification"
        BuildProd["pnpm build<br/>Production build"]
        BuildPackages["pnpm package<br/>Package components"]
    end
    
    Clone --> Install
    Install --> BuildTheme
    BuildTheme --> StartDev
    
    StartDev --> EditCode
    EditCode --> HMR
    HMR --> Test
    Test --> EditCode
    
    Test --> Format
    Format --> Lint
    Lint --> TypeCheck
    TypeCheck --> AddChangeset
    
    AddChangeset --> BuildProd
    BuildProd --> BuildPackages
```

Sources:
- [package.json:6](package.json)
- [package.json:7](package.json)
- [package.json:170-174](package.json)

### Component Development with Storybook

Launch Storybook for isolated component development:

```bash
pnpm storybook
# Opens Storybook at http://localhost:6006
```

Storybook configuration is in `js/storybook/` and includes:
- Component stories for visual testing
- Interaction testing with `@storybook/test`
- Visual regression testing integration with Chromatic

Sources:
- [package.json:21](package.json)
- [package.json:93-169](package.json)

### Testing Strategy

Multiple test suites cover different aspects:

| Test Type | Command | Purpose |
|-----------|---------|---------|
| Unit Tests | `pnpm test` or `pnpm test:run` | Vitest unit tests |
| Browser Tests | `pnpm test:browser` | Playwright E2E tests |
| Client Tests | `pnpm test:client` | Client library tests |
| Type Checking | `pnpm ts:check` | TypeScript/Svelte validation |
| Component Tests | `pnpm test:ct` | Playwright component tests |

Test configuration files:
- `.config/vitest.config.ts` - Vitest configuration
- `.config/playwright-ct.config.ts` - Playwright component testing

Sources:
- [package.json:13-20](package.json)
- [package.json:26](package.json)

## Debugging and Troubleshooting

Common build issues and their solutions:

| Issue | Cause | Solution |
|-------|-------|----------|
| Missing dependencies | PNPM workspace package not linked | Run `pnpm i` to reinstall dependencies |
| TypeScript errors | Type issues in code | Fix type issues or add type definitions |
| Build failing | Configuration issues | Check console for specific error messages |
| Frontend not updating | Caching issues | Clear browser cache or restart dev server |
| Package version mismatch | Version synchronization issue | Update version in respective package.json files |

Sources:
- [package.json:5-31](package.json)
- [.vscode/settings.json:1-26](.vscode/settings.json)

## Build Configuration Files

### TypeScript Configuration

The root [tsconfig.json](tsconfig.json) defines TypeScript compiler options for the entire monorepo:

- **Target**: ES2020 for modern JavaScript features
- **Module**: ESNext with Node16 resolution for ESM
- **Strict**: Enabled for type safety
- **Paths**: Workspace package aliases (e.g., `@gradio/*`)

Individual packages may extend this with their own `tsconfig.json`.

### Prettier Configuration

Code formatting is enforced via `.config/.prettierrc.json`:

```bash
pnpm format:write
# Uses: prettier --ignore-path .config/.prettierignore 
#               --write 
#               --config .config/.prettierrc.json 
#               --plugin prettier-plugin-svelte .
```

Prettier configuration includes:
- Tab width: 2 spaces (default)
- Line width: 80 characters (default)
- Plugin: `prettier-plugin-svelte@3.4.0` for Svelte formatting

### ESLint Configuration

Linting uses flat config format in `.config/eslint.config.js`:

```bash
ESLINT_USE_FLAT_CONFIG=true eslint -c .config/eslint.config.js js client/js
```

ESLint plugins:
- `@typescript-eslint/eslint-plugin@8.46.4`
- `eslint-plugin-svelte@3.13.0`
- `eslint-plugin-jsdoc@61.1.12`

### Vite Configuration

Base Vite config is defined but not shown in provided files. Individual packages have their own Vite configs:
- `js/app/vite.config.js` - Main app bundling
- `client/js/vite.config.js` - Client library bundling

### PostCSS Configuration

CSS processing uses PostCSS with plugins:

| Plugin | Version | Purpose |
|--------|---------|---------|
| `postcss` | 8.5.6 | CSS transformation framework |
| `postcss-nested` | 7.0.2 | Nested CSS rules |
| `postcss-custom-media` | 11.0.6 | Custom media queries |
| `postcss-prefix-selector` | 2.1.1 | Selector prefixing |
| `autoprefixer` | 10.4.22 | Vendor prefix addition |

### Tailwind CSS

Tailwind is used in the website package:

- Version: `tailwindcss@4.1.17` (root) and `@3.4.18` (website)
- Plugin: `@tailwindcss/forms@0.5.10` for form styling
- Configuration: `js/_website/tailwind.config.js`

Sources:
- [package.json:9-10](package.json)
- [package.json:11](package.json)
- [package.json:53-54](package.json)
- [package.json:67-88](package.json)
- [package.json:71-76](package.json)
- [package.json:85](package.json)
- [js/_website/package.json:10-12](js/_website/package.json)

## Conclusion

The Gradio build system is a sophisticated setup that handles the complexity of a hybrid Python/JavaScript codebase. It uses modern tools like pnpm for JavaScript package management, Vite and esbuild for bundling, and Hatch for Python packaging. 

This architecture enables:
- Fast development cycles with hot reloading
- Modular component development
- Efficient production builds
- Consistent deployment across platforms

Understanding the build system is essential for contributing to Gradio and for debugging issues that may arise during development or deployment.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/changes/action.yml](.github/actions/changes/action.yml)
- [.github/actions/install-all-deps/action.yml](.github/actions/install-all-deps/action.yml)
- [.github/actions/install-frontend-deps/action.yml](.github/actions/install-frontend-deps/action.yml)
- [.github/workflows/delete-stale-spaces.yml](.github/workflows/delete-stale-spaces.yml)
- [.github/workflows/generate-changeset.yml](.github/workflows/generate-changeset.yml)
- [.github/workflows/npm-previews.yml](.github/workflows/npm-previews.yml)
- [.github/workflows/previews-build.yml](.github/workflows/previews-build.yml)
- [.github/workflows/previews-deploy.yml](.github/workflows/previews-deploy.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/storybook-build.yml](.github/workflows/storybook-build.yml)
- [.github/workflows/storybook-deploy.yml](.github/workflows/storybook-deploy.yml)
- [.github/workflows/test-functional.yml](.github/workflows/test-functional.yml)
- [.github/workflows/test-hygiene.yml](.github/workflows/test-hygiene.yml)
- [.github/workflows/test-python.yml](.github/workflows/test-python.yml)
- [.github/workflows/tests-js.yml](.github/workflows/tests-js.yml)
- [.github/workflows/trigger-changeset.yml](.github/workflows/trigger-changeset.yml)
- [.github/workflows/update-checks.yml](.github/workflows/update-checks.yml)
- [.github/workflows/website-build.yml](.github/workflows/website-build.yml)
- [.github/workflows/website-deploy.yml](.github/workflows/website-deploy.yml)
- [.github/workflows/website-docs-build.yml](.github/workflows/website-docs-build.yml)
- [.github/workflows/website-docs-deploy.yml](.github/workflows/website-docs-deploy.yml)
- [.gitignore](.gitignore)
- [client/python/test/requirements.txt](client/python/test/requirements.txt)
- [demo/theme_new_step_3/run.ipynb](demo/theme_new_step_3/run.ipynb)
- [demo/theme_new_step_3/run.py](demo/theme_new_step_3/run.py)
- [demo/theme_soft/run.ipynb](demo/theme_soft/run.ipynb)
- [demo/theme_soft/run.py](demo/theme_soft/run.py)
- [scripts/upload_website_demos.py](scripts/upload_website_demos.py)
- [test/requirements.in](test/requirements.in)
- [test/requirements.txt](test/requirements.txt)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for Gradio, including GitHub Actions workflows, testing automation, build processes, and deployment strategies. For information about the frontend build system specifically, see [Frontend Build System](#6.1). For deployment options and strategies, see [Deployment Options](#6.3).

## Purpose and Scope

The Gradio CI/CD pipeline automates testing, building, versioning, and deployment across multiple platforms. The pipeline handles:

- Multi-platform testing (Python, JavaScript, end-to-end)
- Preview deployments for pull requests (HuggingFace Spaces, Cloudflare Pages)
- Package publishing (PyPI, npm)
- Website and documentation deployment
- Visual regression testing (Chromatic/Storybook)
- Version management with changesets

## Overall Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>(opened/sync/labeled)"]
        Push["Push to main"]
        Schedule["Scheduled (cron)"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Change Detection"
        Changes[".github/actions/changes"]
        Filters["Path Filters<br/>(gradio, js, functional, website, visual)"]
    end
    
    subgraph "Test Workflows"
        PythonTests["test-python.yml<br/>pytest + lint + typecheck"]
        JSTests["tests-js.yml<br/>vitest + format check"]
        FunctionalTests["test-functional.yml<br/>Playwright E2E"]
        HygieneTests["test-hygiene.yml<br/>notebooks + large files"]
    end
    
    subgraph "Build Workflows"
        PreviewsBuild["previews-build.yml<br/>Build Python wheel"]
        WebsiteBuild["website-build.yml<br/>Build website"]
        DocsBuild["website-docs-build.yml<br/>Generate docs JSON"]
        StorybookBuild["storybook-build.yml<br/>Build Storybook"]
    end
    
    subgraph "Deploy Workflows"
        PreviewsDeploy["previews-deploy.yml<br/>HF Spaces + S3"]
        WebsiteDeploy["website-deploy.yml<br/>Cloudflare Pages"]
        StorybookDeploy["storybook-deploy.yml<br/>Chromatic"]
        Publish["publish.yml<br/>PyPI + npm"]
    end
    
    subgraph "Version Management"
        TriggerChangeset["trigger-changeset.yml"]
        GenerateChangeset["generate-changeset.yml<br/>Auto-generate changesets"]
    end
    
    PR --> Changes
    Push --> Changes
    Schedule --> Changes
    Manual --> Changes
    
    Changes --> Filters
    
    Filters --> PythonTests
    Filters --> JSTests
    Filters --> FunctionalTests
    Filters --> HygieneTests
    
    Filters --> PreviewsBuild
    Filters --> WebsiteBuild
    Filters --> DocsBuild
    Filters --> StorybookBuild
    
    PreviewsBuild --> PreviewsDeploy
    WebsiteBuild --> WebsiteDeploy
    DocsBuild --> WebsiteDeploy
    StorybookBuild --> StorybookDeploy
    
    PR --> TriggerChangeset
    TriggerChangeset --> GenerateChangeset
    
    Push --> Publish
```

**Workflow Orchestration**

The pipeline uses a multi-stage architecture where workflows trigger sequentially using GitHub Actions `workflow_run` events. This approach separates build and deployment stages to enforce security boundaries and enable preview deployments from forks.

Sources: [.github/workflows/test-functional.yml:1-93](), [.github/workflows/test-python.yml:1-86](), [.github/workflows/tests-js.yml:1-65](), [.github/workflows/previews-build.yml:1-82](), [.github/workflows/previews-deploy.yml:1-163](), [.github/workflows/website-build.yml:1-96](), [.github/workflows/website-deploy.yml:1-104]()

## Change Detection System

```mermaid
graph TB
    subgraph "Change Detection Action"
        ChangesAction[".github/actions/changes/action.yml"]
        FilterPaths["gradio-app/github/actions/filter-paths"]
        InputToJSON["gradio-app/github/actions/input-to-json"]
    end
    
    subgraph "Filter Types"
        GradioFilter["Filter: 'gradio'<br/>Python backend changes"]
        JSFilter["Filter: 'js'<br/>JavaScript changes"]
        FunctionalFilter["Filter: 'functional'<br/>End-to-end test changes"]
        WebsiteFilter["Filter: 'website'<br/>Website/docs changes"]
        VisualFilter["Filter: 'visual'<br/>Storybook changes"]
    end
    
    subgraph "Outputs"
        ShouldRun["should_run: true/false"]
        PRNumber["pr_number"]
        SHA["sha"]
        SourceBranch["source_branch"]
        SourceRepo["source_repo"]
        Labels["labels"]
        GradioVersion["gradio_version"]
    end
    
    subgraph "Artifact"
        OutputJSON["output.json<br/>Uploaded as artifact"]
    end
    
    ChangesAction --> FilterPaths
    FilterPaths --> GradioFilter
    FilterPaths --> JSFilter
    FilterPaths --> FunctionalFilter
    FilterPaths --> WebsiteFilter
    FilterPaths --> VisualFilter
    
    ChangesAction --> InputToJSON
    InputToJSON --> OutputJSON
    
    GradioFilter --> ShouldRun
    JSFilter --> ShouldRun
    FunctionalFilter --> ShouldRun
    WebsiteFilter --> ShouldRun
    VisualFilter --> ShouldRun
    
    ChangesAction --> ShouldRun
    ChangesAction --> PRNumber
    ChangesAction --> SHA
    ChangesAction --> SourceBranch
    ChangesAction --> SourceRepo
    ChangesAction --> Labels
    ChangesAction --> GradioVersion
```

**Change Detection Workflow**

The change detection system determines which workflows should run based on modified files. The `.github/actions/changes` action:

1. Uses path filters to match changed files against predefined patterns
2. Retrieves the current Gradio version from PyPI for preview builds
3. Extracts PR metadata (number, labels, source repo/branch)
4. Serializes all information to `output.json` and uploads as an artifact
5. Dependent workflows download this artifact to determine if they should execute

This approach optimizes CI resource usage by skipping irrelevant tests. For example, Python-only changes skip JavaScript tests.

Sources: [.github/actions/changes/action.yml:1-79](), [.github/workflows/test-python.yml:20-38](), [.github/workflows/tests-js.yml:21-39](), [.github/workflows/test-functional.yml:20-37]()

## Testing Pipeline

### Python Backend Tests

The `test-python.yml` workflow executes Python backend tests with the following matrix:

| OS | Test Type | Execution |
|---|---|---|
| ubuntu-latest | not flaky | Always runs on PRs and main |
| windows-latest | not flaky | Only with `windows-tests` label |
| ubuntu-latest | flaky | Only with `flaky-tests` label |
| windows-latest | flaky | Only with both labels |

**Test Execution Flow**

```mermaid
graph LR
    subgraph "Python Test Workflow"
        InstallDeps["install-all-deps<br/>uv + venv + frontend"]
        Lint["./scripts/lint_backend.sh<br/>(Linux only)"]
        Typecheck["./scripts/type_check_backend.sh<br/>(Linux only)"]
        ParallelTests["pytest -n auto<br/>-m 'not flaky and not serial'"]
        SerialTests["pytest<br/>-m 'not flaky and serial'"]
    end
    
    InstallDeps --> Lint
    Lint --> Typecheck
    Typecheck --> ParallelTests
    ParallelTests --> SerialTests
```

The workflow uses pytest markers to categorize tests:
- `not flaky`: Stable tests that run on every PR
- `flaky`: Tests with intermittent failures, run with explicit label
- `serial`: Tests that cannot run in parallel (e.g., port conflicts)

**Dependency Installation**

The `.github/actions/install-all-deps` composite action handles dependency installation:

1. Sets up Python using `actions/setup-python@v5`
2. Installs `uv` (fast Python package installer) for Linux or Windows
3. Creates a virtual environment using `uv venv`
4. Caches the venv based on requirements file hashes
5. Installs test dependencies from `test/requirements.txt`
6. Installs Gradio and gradio_client in editable mode
7. Installs frontend dependencies using `install-frontend-deps`
8. Generates JSON files for documentation

Sources: [.github/workflows/test-python.yml:1-86](), [.github/actions/install-all-deps/action.yml:1-99](), [test/requirements.txt:1-386](), [test/requirements.in:1-32]()

### JavaScript/Frontend Tests

The `tests-js.yml` workflow executes JavaScript tests:

```mermaid
graph LR
    subgraph "JavaScript Test Workflow"
        InstallFrontend["install-frontend-deps<br/>pnpm install + build CSS"]
        BuildClient["pnpm --filter @gradio/client build"]
        FormatCheck["pnpm format:check"]
        UnitTests["pnpm test:run<br/>(Vitest)"]
        ClientTests["pnpm --filter @gradio/client test"]
    end
    
    InstallFrontend --> BuildClient
    BuildClient --> FormatCheck
    FormatCheck --> UnitTests
    UnitTests --> ClientTests
```

The frontend test suite includes:
- Format checking with Prettier
- Unit tests with Vitest
- Client library tests

**Frontend Dependency Installation**

The `.github/actions/install-frontend-deps` action:

1. Caches built frontend templates to avoid rebuilds
2. Installs pnpm v10.17.0
3. Sets up Node.js v24 with pnpm cache
4. Runs `pnpm i --frozen-lockfile --ignore-scripts`
5. Builds CSS with `pnpm css`
6. Builds frontend with `pnpm build` (if not cached)

Sources: [.github/workflows/tests-js.yml:1-65](), [.github/actions/install-frontend-deps/action.yml:1-38]()

### End-to-End Functional Tests

The `test-functional.yml` workflow executes Playwright-based browser tests with SSR mode variations:

```mermaid
graph TB
    subgraph "Functional Test Matrix"
        SSRTrue["SSR Mode: true"]
        SSRFalse["SSR Mode: false"]
    end
    
    subgraph "Test Execution"
        InstallDeps["install-all-deps"]
        InstallPlaywright["playwright install chromium firefox"]
        BuildPackages["Build @gradio/utils + @gradio/theme"]
        BrowserTests["pnpm test:browser"]
        ComponentTests["pnpm run test:ct"]
        ReloadTests["pnpm test:browser:reload"]
    end
    
    SSRTrue --> InstallDeps
    SSRFalse --> InstallDeps
    
    InstallDeps --> InstallPlaywright
    InstallPlaywright --> BuildPackages
    BuildPackages --> BrowserTests
    BrowserTests --> ComponentTests
    ComponentTests --> ReloadTests
```

The workflow tests both server-side rendering (SSR) and client-side rendering modes. It uploads screenshots from failed tests as artifacts for debugging.

**Additional Test Dependencies**

Some demos require specific dependencies:
- `demo/outbreak_forecast/requirements.txt` - forecasting dependencies
- `demo/stream_video_out/requirements.txt` - video streaming dependencies

Sources: [.github/workflows/test-functional.yml:1-93]()

### Hygiene Tests

The `test-hygiene.yml` workflow enforces code quality standards:

1. **Notebook Generation**: Runs `scripts/generate_notebooks.py` to generate Jupyter notebooks from demo scripts
2. **Notebook Validation**: Ensures generated notebooks match committed versions
3. **Large File Detection**: Checks for files exceeding 5MB using `actionsdesk/lfs-warning`

Sources: [.github/workflows/test-hygiene.yml:1-37]()

## Preview Deployments

### Preview Build Pipeline

```mermaid
sequenceDiagram
    participant PR as Pull Request
    participant Build as previews-build.yml
    participant Deploy as previews-deploy.yml
    participant S3 as AWS S3
    participant Spaces as HuggingFace Spaces
    
    PR->>Build: Trigger on PR
    Build->>Build: install-all-deps
    Build->>Build: Build Python wheel<br/>gradio-{version}-py3-none-any.whl
    Build->>Build: Copy demo/ directory
    Build->>Build: Create JS client tarball<br/>npm pack
    Build->>Build: Upload artifacts
    
    Build->>Deploy: workflow_run: completed
    
    Deploy->>S3: Upload wheel to<br/>s3://gradio-pypi-previews/{sha}/
    Deploy->>S3: Upload JS tarball to<br/>s3://gradio-npm-previews/{sha}/
    Deploy->>Spaces: Upload demo to<br/>gradio-pr-deploys/pr-{number}-all-demos
    Deploy->>PR: Comment with preview URLs
```

**Preview Build Process**

The `previews-build.yml` workflow creates preview artifacts:

1. Modifies `gradio/package.json` to inject the current PyPI version
2. Builds the Python wheel using `python3 -m build -w`
3. Copies demos from `demo/` directory using a GitHub action
4. Creates a JavaScript client tarball with `npm pack`
5. Uploads artifacts: `gradio-build`, `all_demos`, `js-client-tarball`

**Preview Deployment Process**

The `previews-deploy.yml` workflow deploys previews:

1. Downloads artifacts from the build workflow
2. Uploads Python wheel to S3 bucket `gradio-pypi-previews` with SHA-based path
3. Uploads JS tarball to S3 bucket `gradio-npm-previews`
4. Uses `scripts/upload_demo_to_space.py` to deploy to HuggingFace Spaces
5. Comments on PR with installation instructions and preview links

**Installation Instructions Generated**

```bash
# Install Gradio from PR
pip install https://gradio-pypi-previews.s3.amazonaws.com/{sha}/gradio-{version}-py3-none-any.whl

# Install Gradio Python Client from PR
pip install "gradio-client @ git+https://github.com/gradio-app/gradio@{sha}#subdirectory=client/python"

# Install Gradio JS Client from PR
npm install https://gradio-npm-previews.s3.amazonaws.com/{sha}/{tarball}
```

Sources: [.github/workflows/previews-build.yml:1-82](), [.github/workflows/previews-deploy.yml:1-163](), [scripts/upload_website_demos.py:1-164]()

### Website Deployment

```mermaid
graph TB
    subgraph "Website Build Chain"
        DocsBuild["website-docs-build.yml<br/>Generate docs JSON"]
        DocsDeploy["website-docs-deploy.yml<br/>Upload to S3"]
        WebsiteBuild["website-build.yml<br/>Build SvelteKit site"]
        WebsiteDeploy["website-deploy.yml<br/>Deploy to Cloudflare"]
    end
    
    subgraph "Artifacts"
        WebsiteJSON["website-json artifact<br/>js/_website/src/lib/json"]
        WebsiteTemplates["website-templates artifact<br/>js/_website/src/lib/templates"]
        WebsiteBuildDir["website artifact<br/>js/_website/build"]
    end
    
    subgraph "Deployment Targets"
        S3Docs["S3: gradio-docs-json/{version}/"]
        CloudflarePreview["Cloudflare Pages<br/>(PR previews)"]
        CloudflareProd["Cloudflare Pages<br/>(production)"]
    end
    
    DocsBuild --> WebsiteJSON
    DocsBuild --> WebsiteTemplates
    DocsBuild --> DocsDeploy
    DocsDeploy --> S3Docs
    
    WebsiteJSON --> WebsiteBuild
    WebsiteTemplates --> WebsiteBuild
    WebsiteBuild --> WebsiteBuildDir
    WebsiteBuildDir --> WebsiteDeploy
    
    WebsiteDeploy --> CloudflarePreview
    WebsiteDeploy --> CloudflareProd
```

**Documentation Build Process**

The `website-docs-build.yml` workflow generates documentation JSON:

1. Runs `install-all-deps` which executes `js/_website/generate_jsons/generate.py`
2. Generates JSON files describing components, methods, and guides
3. Uploads `website-json` and `website-templates` artifacts

**Documentation Deployment**

The `website-docs-deploy.yml` workflow deploys documentation:

1. Downloads JSON and template artifacts
2. For changesets on main branch, uploads to `s3://gradio-docs-json/{version}/`
3. This enables versioned documentation for different Gradio releases

**Website Build and Deployment**

The `website-build.yml` and `website-deploy.yml` workflows:

1. Build the website with `VERCEL=1 pnpm --filter website build`
2. Upload docs.json to HuggingFace dataset using `scripts/upload_docs_json.py`
3. Deploy to Cloudflare Pages using `cloudflare/wrangler-action@v3.5.0`
4. Create preview deployments for PRs with branch-specific URLs
5. Deploy production site when pushing to main branch

Sources: [.github/workflows/website-docs-build.yml:1-67](), [.github/workflows/website-docs-deploy.yml:1-94](), [.github/workflows/website-build.yml:1-96](), [.github/workflows/website-deploy.yml:1-104]()

### Storybook Visual Regression Testing

```mermaid
graph TB
    subgraph "Storybook Pipeline"
        Build["storybook-build.yml"]
        Deploy["storybook-deploy.yml"]
    end
    
    subgraph "Build Steps"
        BuildClient["Build @gradio/client"]
        GenTheme["Generate theme.css<br/>scripts/generate_theme.py"]
        InstallPlaywright["Install Playwright chromium"]
        BuildStorybook["pnpm build-storybook"]
    end
    
    subgraph "Deploy Steps"
        DownloadArtifact["Download storybook-static"]
        Chromatic["Publish to Chromatic<br/>chromaui/action@v13"]
        UpdateStatus["Update commit status<br/>UI Tests"]
    end
    
    subgraph "Conditional Logic"
        NoVisualLabel["Label: no-visual-update"]
        SkipChromatic["Skip Chromatic,<br/>set status to success"]
    end
    
    Build --> BuildClient
    BuildClient --> GenTheme
    GenTheme --> InstallPlaywright
    InstallPlaywright --> BuildStorybook
    BuildStorybook --> Deploy
    
    Deploy --> DownloadArtifact
    DownloadArtifact --> Chromatic
    Chromatic --> UpdateStatus
    
    NoVisualLabel --> SkipChromatic
```

**Storybook Build Process**

The `storybook-build.yml` workflow:

1. Filters changes using the `visual` filter
2. Generates `theme.css` from Python theme definitions
3. Installs Playwright for visual snapshot capture
4. Builds Storybook with `pnpm build-storybook --quiet --stats-json`
5. Uploads `storybook-static` artifact

**Chromatic Deployment**

The `storybook-deploy.yml` workflow:

1. Publishes Storybook to Chromatic for visual regression testing
2. Uses `onlyChanged: true` to test only modified components
3. Skips deployment if PR has `no-visual-update` label
4. Updates commit status with test results
5. Comments on PR with Storybook preview URL

Chromatic compares visual snapshots across commits to detect unintended UI changes.

Sources: [.github/workflows/storybook-build.yml:1-72](), [.github/workflows/storybook-deploy.yml:1-127]()

## Version Management with Changesets

```mermaid
sequenceDiagram
    participant PR as Pull Request
    participant Trigger as trigger-changeset.yml
    participant Generate as generate-changeset.yml
    participant Bot as gradio-pr-bot
    participant Review as PR Review
    
    PR->>Trigger: opened/edited/labeled
    Trigger->>Generate: workflow_run
    
    Generate->>Generate: Checkout PR branch
    Generate->>Generate: gradio-app/github/actions/generate-changeset
    
    alt Changeset Needed
        Generate->>Bot: Create/update changeset file<br/>.changeset/{hash}.md
        Bot->>PR: Push changeset commit
        Generate->>PR: Comment with changeset details
        Generate->>Review: Set commit status: pending
    else No Changes Needed
        Generate->>PR: Comment: no changeset needed
        Generate->>Review: Set commit status: success
    end
    
    Review->>PR: Approve if changeset valid
```

**Changeset Generation Process**

The changeset system manages semantic versioning across the monorepo:

1. **Trigger**: The `trigger-changeset.yml` workflow triggers on PR events
2. **Generation**: The `generate-changeset.yml` workflow:
   - Analyzes changed packages in the monorepo
   - Determines appropriate version bumps (major/minor/patch)
   - Generates a changeset file in `.changeset/` directory
   - Commits the changeset to the PR branch using `gradio-pr-bot`
3. **Approval**: Sets commit status based on whether a valid changeset exists
4. **Publishing**: The `publish.yml` workflow consumes changesets on main branch

**Changeset File Format**

```markdown
---
"gradio": patch
"@gradio/client": patch
---

fix: Resolve issue with component rendering
```

The changeset specifies:
- Which packages are affected
- Version bump type (major, minor, patch)
- Description of changes for the changelog

Sources: [.github/workflows/trigger-changeset.yml:1-18](), [.github/workflows/generate-changeset.yml:1-116]()

## Publishing Pipeline

```mermaid
graph TB
    subgraph "Publish Workflow (publish.yml)"
        CheckoutMain["Checkout main branch<br/>fetch-depth: 0"]
        InstallDeps["install-all-deps<br/>python_version: 3.12"]
        BuildPackages["pnpm package<br/>Build all JS packages"]
        BuildClient["Build @gradio/client<br/>+ @gradio/preview"]
        Changesets["changesets/action@v1<br/>version + publish"]
    end
    
    subgraph "Changeset Actions"
        Version["pnpm ci:version<br/>Update package.json versions"]
        Publish["pnpm ci:publish<br/>Publish to npm"]
        CreatePR["Create PR:<br/>chore: update versions"]
    end
    
    subgraph "Post-Publish"
        PublishPyPI["publish-pypi<br/>Upload to PyPI with OIDC"]
        LabelPR["Add labels:<br/>no-visual-update<br/>flaky-tests<br/>windows-tests"]
        TriggerSpaces["Trigger previews-build.yml<br/>Update website demos"]
    end
    
    CheckoutMain --> InstallDeps
    InstallDeps --> BuildPackages
    BuildPackages --> BuildClient
    BuildClient --> Changesets
    
    Changesets --> Version
    Changesets --> Publish
    Changesets --> CreatePR
    
    Changesets --> PublishPyPI
    CreatePR --> LabelPR
    PublishPyPI --> TriggerSpaces
```

**Publishing Process**

The `publish.yml` workflow runs on pushes to main:

1. **Build Phase**:
   - Installs dependencies with Python 3.12
   - Builds JavaScript packages with `pnpm package`
   - Builds client libraries

2. **Version Management**:
   - Runs `changesets/action` which executes:
     - `pnpm ci:version`: Updates package.json versions based on changesets
     - `pnpm ci:publish`: Publishes packages to npm
   - Creates a PR titled "chore: update versions" if changesets exist
   - If no changesets, proceeds to publish

3. **PyPI Publishing**:
   - Uses OIDC authentication (no tokens required)
   - Uploads wheel to PyPI via `gradio-app/github/actions/publish-pypi`
   - Uploads wheel to S3 for SDK documentation

4. **Post-Publish**:
   - Adds labels to version PR (`no-visual-update`, `flaky-tests`, `windows-tests`)
   - Triggers `previews-build.yml` to update website demos
   - Website demos deploy to `gradio/{demo_name}` and `gradio/{demo_name}_main` spaces

**npm Package Publishing**

JavaScript packages are published with provenance using npm's built-in publishing. The workspace configuration in `package.json` determines which packages are published (public packages only).

Sources: [.github/workflows/publish.yml:1-92](), [scripts/upload_website_demos.py:51-164]()

## Caching Strategy

### Python Dependency Caching

The `install-all-deps` action caches Python dependencies:

```yaml
cache:
  path: |
    venv/**
    client/python/venv
  key: "gradio-lib-main-${{python_version}}-${{os}}-latest-pip-${{ hashFiles('requirements.txt') }}-${{ hashFiles('test/requirements.txt') }}"
```

The cache key includes:
- Python version
- Operating system
- Hashes of requirements files
- Test flag (separate cache for test dependencies)

Cache is restored before installation and only rebuilt if requirements change.

### Frontend Dependency Caching

The `install-frontend-deps` action caches:

1. **pnpm Store**: Cached by `actions/setup-node@v4` using `cache: pnpm` and `cache-dependency-path: pnpm-lock.yaml`
2. **Built Templates**: Cached to avoid rebuilding frontend:
   ```yaml
   path: gradio/templates/**
   key: gradio-lib-main-front-end-${{ hashFiles('js/**', 'client/js/**')}}
   ```

The template cache enables skipping `pnpm build` if frontend code hasn't changed, significantly reducing CI time.

Sources: [.github/actions/install-all-deps/action.yml:65-73](), [.github/actions/install-frontend-deps/action.yml:12-18]()

## Status Checks and PR Comments

### Commit Status Updates

The `update-checks.yml` workflow updates commit statuses for workflows that skip execution:

```mermaid
graph LR
    subgraph "Status Update Logic"
        DownloadArtifact["Download changes artifact"]
        CheckShouldRun["should_run == false?"]
        SetStatus["set-commit-status<br/>Mark check as success"]
    end
    
    subgraph "Status Names"
        JSStatus["js / js-test"]
        PythonStatus["test-ubuntu-latest-not-flaky"]
        FunctionalStatus["functional / functional-test"]
        ChangesetStatus["changeset-approval"]
    end
    
    DownloadArtifact --> CheckShouldRun
    CheckShouldRun --> SetStatus
    
    SetStatus --> JSStatus
    SetStatus --> PythonStatus
    SetStatus --> FunctionalStatus
    SetStatus --> ChangesetStatus
```

This ensures required status checks pass even when workflows skip due to no relevant file changes.

### PR Comment System

A reusable workflow `.github/workflows/comment-queue.yml` manages PR comments for deployment statuses:

| Deployment | Statuses | Comment Content |
|---|---|---|
| Spaces Preview | pending, success, failure | Preview link or error |
| Website | pending, success, failure | Cloudflare URL or error |
| Storybook | pending, success, failure | Chromatic link or error |
| Changesets | pending, success, failure, warning | Changeset status or link |

Comments are queued and updated to provide real-time deployment feedback.

Sources: [.github/workflows/update-checks.yml:1-69](), [.github/workflows/previews-deploy.yml:41-162](), [.github/workflows/website-deploy.yml:37-103]()

## Cleanup and Maintenance

### Stale Space Deletion

The `delete-stale-spaces.yml` workflow runs daily to clean up old PR preview spaces:

1. Runs on schedule (cron: `0 0 * * *`) or manually via `workflow_dispatch`
2. Configurable staleness threshold (default: 7 days)
3. Executes `scripts/delete_old_spaces.py` to delete spaces in `gradio-pr-deploys` organization
4. Uses HuggingFace Hub API to find and remove stale spaces

This prevents accumulation of unused preview deployments.

Sources: [.github/workflows/delete-stale-spaces.yml:1-43]()

## Concurrency Control

Most workflows implement concurrency control to cancel outdated runs:

```yaml
concurrency:
  group: "${{ github.event.pull_request.number }}-${{ github.ref_name }}-${{ github.workflow }}"
  cancel-in-progress: true
```

This groups workflow runs by:
- PR number (for PRs)
- Branch name (for pushes)
- Workflow name

When a new run starts in the same group, the previous run is cancelled, saving CI resources and providing faster feedback.

Sources: [.github/workflows/test-functional.yml:10-12](), [.github/workflows/test-python.yml:10-12](), [.github/workflows/tests-js.yml:14-16]()

## Environment Variables and Secrets

### Required Secrets

| Secret | Purpose | Used In |
|---|---|---|
| `GITHUB_TOKEN` | Repository access | All workflows (automatic) |
| `COMMENT_TOKEN` | PR comments | Comment workflows |
| `GRADIO_PAT` | Publishing releases | publish.yml |
| `SPACES_DEPLOY_TOKEN` | HF Spaces deployment | previews-deploy.yml |
| `WEBSITE_SPACES_DEPLOY_TOKEN` | Website demos | previews-deploy.yml |
| `CLOUDFLARE_API_TOKEN` | Cloudflare Pages | website-deploy.yml |
| `CLOUDFLARE_ACCOUNT_ID` | Cloudflare account | website-deploy.yml |
| `CHROMATIC_PROJECT_TOKEN` | Visual testing | storybook-deploy.yml |
| `PYPI_PREVIEWS_AWS_S3_ACCESS_KEY` | Preview wheel storage | previews-deploy.yml |
| `PYPI_PREVIEWS_AWS_S3_SECRET_ACCESS_KEY` | Preview wheel storage | previews-deploy.yml |
| `NPM_PREVIEWS_AWS_S3_ACCESS_KEY` | Preview tarball storage | previews-deploy.yml |
| `NPM_PREVIEWS_AWS_S3_SECRET_ACCESS_KEY` | Preview tarball storage | previews-deploy.yml |
| `DOCS_JSON_AWS_S3_ACCESS_KEY` | Docs JSON storage | website-docs-deploy.yml |
| `DOCS_JSON_AWS_S3_SECRET_ACCESS_KEY` | Docs JSON storage | website-docs-deploy.yml |

### Environment Variables

| Variable | Purpose | Used In |
|---|---|---|
| `CI` | Indicates CI environment | Most workflows |
| `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD` | Skip Playwright auto-install | Build workflows |
| `GRADIO_SSR_MODE` | Enable/disable SSR | test-functional.yml |
| `HF_TOKEN` | HuggingFace API access | test-python.yml |
| `VERCEL` | Enable Vercel-specific builds | website-build.yml |

Sources: [.github/workflows/publish.yml:49-66](), [.github/workflows/previews-deploy.yml:77-96](), [.github/workflows/website-deploy.yml:72-84](), [.github/workflows/test-functional.yml:66-68]()

## Test Configuration Files

### Python Test Requirements

The test dependencies are managed in two files:

- **[test/requirements.in:1-32]()**: Source file listing direct dependencies
- **[test/requirements.txt:1-386]()**: Compiled with `uv pip compile` for reproducible installs

Key test dependencies:
- `pytest`, `pytest-asyncio`, `pytest-cov`, `pytest-rerunfailures`, `pytest-xdist` - Testing framework
- `hypothesis` - Property-based testing
- `coverage` - Code coverage measurement
- `ruff` - Linting and formatting
- `respx` - HTTP mocking
- `docker` - Container management for tests
- `boto3` - AWS S3 operations
- `transformers`, `diffusers`, `torch` - ML model testing

### JavaScript Client Test Requirements

The `client/python/test/requirements.txt` contains minimal dependencies for client library tests:

- `pytest`, `pytest-asyncio`, `pytest-xdist` - Testing framework
- `ty` - Type extensions
- `pydub` - Audio processing

Sources: [test/requirements.in:1-32](), [test/requirements.txt:1-386](), [client/python/test/requirements.txt:1-6]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/changes/action.yml](.github/actions/changes/action.yml)
- [.github/actions/install-all-deps/action.yml](.github/actions/install-all-deps/action.yml)
- [.github/actions/install-frontend-deps/action.yml](.github/actions/install-frontend-deps/action.yml)
- [.github/workflows/delete-stale-spaces.yml](.github/workflows/delete-stale-spaces.yml)
- [.github/workflows/generate-changeset.yml](.github/workflows/generate-changeset.yml)
- [.github/workflows/npm-previews.yml](.github/workflows/npm-previews.yml)
- [.github/workflows/previews-build.yml](.github/workflows/previews-build.yml)
- [.github/workflows/previews-deploy.yml](.github/workflows/previews-deploy.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/storybook-build.yml](.github/workflows/storybook-build.yml)
- [.github/workflows/storybook-deploy.yml](.github/workflows/storybook-deploy.yml)
- [.github/workflows/test-functional.yml](.github/workflows/test-functional.yml)
- [.github/workflows/test-hygiene.yml](.github/workflows/test-hygiene.yml)
- [.github/workflows/test-python.yml](.github/workflows/test-python.yml)
- [.github/workflows/tests-js.yml](.github/workflows/tests-js.yml)
- [.github/workflows/trigger-changeset.yml](.github/workflows/trigger-changeset.yml)
- [.github/workflows/update-checks.yml](.github/workflows/update-checks.yml)
- [.github/workflows/website-build.yml](.github/workflows/website-build.yml)
- [.github/workflows/website-deploy.yml](.github/workflows/website-deploy.yml)
- [.github/workflows/website-docs-build.yml](.github/workflows/website-docs-build.yml)
- [.github/workflows/website-docs-deploy.yml](.github/workflows/website-docs-deploy.yml)
- [README.md](README.md)
- [client/python/README.md](client/python/README.md)
- [guides/01_getting-started/01_quickstart.md](guides/01_getting-started/01_quickstart.md)
- [readme_files/zh-cn/README.md](readme_files/zh-cn/README.md)
- [readme_template.md](readme_template.md)
- [render_readme.py](render_readme.py)
- [scripts/upload_website_demos.py](scripts/upload_website_demos.py)

</details>



This document covers the various strategies and configurations available for deploying Gradio applications across different environments and platforms. It focuses on the technical implementation details, configuration options, and deployment mechanisms built into the Gradio framework.

For information about the frontend build system that prepares assets for deployment, see [Frontend Build System](#5.1). For details about the CI/CD pipeline automation, see [CI/CD Pipeline](#5.2).

## Overview

Gradio provides multiple deployment pathways ranging from local development servers to production deployments on cloud platforms. The deployment architecture is built around the `Interface` and `Blocks` classes' `launch()` method, which supports various configuration options for different hosting scenarios.

## Deployment Architecture

```mermaid
graph TB
    subgraph "Local Development"
        LocalApp[Interface.launch]
        DevServer[FastAPI Server]
        LocalHost[localhost:7860]
    end
    
    subgraph "Public Sharing"
        GradioLive[gradio.live]
        TunnelSetup[setup_tunnel]
        TunnelClass[Tunnel class]
        FrpcBinary[frpc binary]
    end
    
    subgraph "Cloud Platforms"
        HFSpaces[Hugging Face Spaces]
        CustomServer[Custom Servers]
        StaticHosts[Static Hosting]
    end
    
    subgraph "CI/CD Deployment"
        GHActions[GitHub Actions]
        PreviewsBuild[previews-build.yml]
        WebsiteDeploy[website-deploy.yml]
        CloudflarePages[Cloudflare Pages]
    end
    
    LocalApp --> DevServer
    DevServer --> LocalHost
    LocalApp --> TunnelSetup
    TunnelSetup --> TunnelClass
    TunnelClass --> FrpcBinary
    FrpcBinary --> GradioLive
    
    LocalApp --> HFSpaces
    LocalApp --> CustomServer
    LocalApp --> StaticHosts
    
    GHActions --> PreviewsBuild
    GHActions --> WebsiteDeploy
    WebsiteDeploy --> CloudflarePages
    PreviewsBuild --> HFSpaces
```

Sources: [gradio/interface.py:143-202](), [gradio/networking.py:22-60](), [gradio/tunneling.py:63-81]()

## Local Development Deployment

The primary deployment method for local development uses the `launch()` method available on both `Interface` and `Blocks` classes. This method starts a FastAPI server and provides various configuration options.

### Basic Launch Configuration

```mermaid
graph LR
    LaunchCall[launch method] --> FastAPIServer[FastAPI App]
    FastAPIServer --> ServerConfig[Server Configuration]
    ServerConfig --> NetworkSetup[Network Setup]
    
    subgraph "Launch Parameters"
        ServerName[server_name]
        ServerPort[server_port]
        ShowError[show_error]
        PreventThreadLock[prevent_thread_lock]
    end
    
    LaunchCall --> ServerName
    LaunchCall --> ServerPort
    LaunchCall --> ShowError
    LaunchCall --> PreventThreadLock
```

Key launch parameters include:
- `server_name`: Host address for the server (default: "127.0.0.1")
- `server_port`: Port number for the server (default: 7860)
- `show_error`: Whether to show error messages in the UI
- `prevent_thread_lock`: Whether to run server in a separate thread
- `app_kwargs`: Additional FastAPI application configuration

Sources: [gradio/interface.py:456-461](), [test/test_networking.py:51-65]()

## Public Sharing via Tunneling

Gradio provides a built-in public sharing mechanism through the `gradio.live` service, implemented via the tunneling system.

### Tunneling System Architecture

```mermaid
graph TB
    subgraph "Local Application"
        GradioApp[Gradio App]
        LocalServer[Local FastAPI Server]
        ShareToken[share_token]
    end
    
    subgraph "Gradio API Server"
        APIServer[GRADIO_API_SERVER]
        TunnelRequest[/v3/tunnel-request]
        PayloadResponse[host, port, certificate]
    end
    
    subgraph "Tunnel Infrastructure"
        SetupTunnel[setup_tunnel function]
        TunnelClass[Tunnel class]
        FrpcBinary[frpc binary download]
        TunnelProcess[frpc subprocess]
    end
    
    subgraph "Public Access"
        PublicURL[gradio.live URL]
        Certificate[TLS Certificate]
    end
    
    GradioApp --> ShareToken
    ShareToken --> SetupTunnel
    SetupTunnel --> APIServer
    APIServer --> TunnelRequest
    TunnelRequest --> PayloadResponse
    PayloadResponse --> TunnelClass
    TunnelClass --> FrpcBinary
    FrpcBinary --> TunnelProcess
    TunnelProcess --> PublicURL
    PayloadResponse --> Certificate
```

The tunneling system involves several key components:

**API Server Communication**: The `setup_tunnel` function contacts `GRADIO_API_SERVER` to obtain tunnel configuration.

**Binary Management**: The system downloads and manages platform-specific `frpc` binaries with checksum verification.

**Tunnel Process**: A subprocess runs the `frpc` binary to establish the tunnel connection.

Sources: [gradio/networking.py:18-60](), [gradio/tunneling.py:17-46](), [gradio/tunneling.py:112-154]()

### Tunnel Configuration

The `Tunnel` class manages the tunnel lifecycle:

- **Remote/Local Endpoints**: Maps remote server to local application
- **Share Token**: Authenticates tunnel requests
- **TLS Configuration**: Handles certificate-based encryption
- **Process Management**: Monitors tunnel subprocess and handles cleanup

Sources: [gradio/tunneling.py:63-81](), [gradio/tunneling.py:156-193]()

## Hugging Face Spaces Deployment

Gradio applications can be deployed to Hugging Face Spaces, which is automated through the CI/CD pipeline.

### Spaces Deployment Pipeline

```mermaid
graph TB
    subgraph "Source Code"
        LocalApp[Gradio Application]
        Requirements[requirements.txt]
        AppFile[app.py]
    end
    
    subgraph "GitHub Actions"
        PreviewsBuild[previews-build.yml]
        PreviewsDeploy[previews-deploy.yml]
        UploadScript[upload_demo_to_space.py]
    end
    
    subgraph "Build Artifacts"
        GradioWheel[Gradio Wheel Package]
        DemoFiles[Demo Files]
        S3Storage[AWS S3 Storage]
    end
    
    subgraph "Hugging Face Infrastructure"
        SpacesAPI[HF Spaces API]
        SpaceEnvironment[Space Environment]
        PublicURL[Public Space URL]
    end
    
    LocalApp --> PreviewsBuild
    Requirements --> PreviewsBuild
    AppFile --> PreviewsBuild
    
    PreviewsBuild --> GradioWheel
    PreviewsBuild --> DemoFiles
    GradioWheel --> S3Storage
    
    PreviewsBuild --> PreviewsDeploy
    PreviewsDeploy --> UploadScript
    UploadScript --> SpacesAPI
    S3Storage --> SpaceEnvironment
    SpaceEnvironment --> PublicURL
```

The Spaces deployment process involves:

1. **Build Phase**: Creates wheel packages and demo files
2. **Storage Phase**: Uploads artifacts to S3 for distribution
3. **Deployment Phase**: Uses HF API to create/update Spaces
4. **Configuration**: Injects custom Gradio versions and dependencies

Sources: [.github/workflows/previews-build.yml:35-89](), [.github/workflows/previews-deploy.yml:50-137]()

## Custom Server Deployment

For production deployments, Gradio applications can be deployed on custom servers with various configuration options.

### Server Configuration Options

The `launch()` method supports several parameters relevant to production deployment:

- `app_kwargs`: FastAPI application configuration (docs URL, middleware, etc.)
- `ssl_keyfile`/`ssl_certfile`: HTTPS configuration
- `server_name`: Custom domain binding
- `auth`: Authentication configuration
- `max_threads`: Concurrency control

### Reverse Proxy Integration

Gradio supports deployment behind reverse proxies, as demonstrated in the test infrastructure:

```mermaid
graph LR
    subgraph "Client Request Flow"
        Client[HTTP Client]
        Proxy[Reverse Proxy]
        GradioApp[Gradio Application]
    end
    
    subgraph "Header Management"
        XForwardedFor[X-Forwarded-For]
        XForwardedHost[X-Forwarded-Host]
        XForwardedProto[X-Forwarded-Proto]
        HostHeader[Host Header]
    end
    
    Client --> Proxy
    Proxy --> GradioApp
    Proxy --> XForwardedFor
    Proxy --> XForwardedHost
    Proxy --> XForwardedProto
    Proxy --> HostHeader
```

The reverse proxy handling includes:
- Request forwarding with proper headers
- Content type handling for JavaScript assets
- Error handling for upstream failures
- Path rewriting for subdirectory deployments

Sources: [test/test_networking.py:68-312]()

## Static Hosting Deployment

For Gradio Lite applications, static hosting deployment is available through various platforms.

### Cloudflare Pages Deployment

The CI/CD pipeline includes automated deployment to Cloudflare Pages:

- **Build Process**: Generates static assets via website build
- **Branch Deployment**: Creates preview URLs for pull requests
- **Production Deployment**: Deploys main branch to production domain
- **Asset Management**: Handles JavaScript bundles and static files

### Deployment Workflow

The deployment process follows this pattern:

1. **Trigger**: Workflow runs complete (website-build.yml)
2. **Artifact Download**: Retrieves built website assets
3. **Deployment**: Uses Cloudflare Wrangler for deployment
4. **URL Generation**: Provides preview/production URLs

Sources: [.github/workflows/website-deploy.yml:46-84](), [.github/workflows/website-build.yml:43-92]()

## CI/CD Deployment Patterns

The Gradio repository implements comprehensive CI/CD patterns for automated deployment across multiple platforms.

### Multi-Platform Build Matrix

```mermaid
graph TB
    subgraph "Source Changes"
        PRChanges[Pull Request]
        MainPush[Main Branch Push]
        WorkflowDispatch[Manual Trigger]
    end
    
    subgraph "Build Matrix"
        PythonBuild[Python Package Build]
        JSBuild[JavaScript Build]
        LiteBuild[Gradio Lite Build]
        DocsBuild[Documentation Build]
    end
    
    subgraph "Deployment Targets"
        PyPIRelease[PyPI Package]
        NPMRelease[NPM Packages]
        HFSpaces[HF Spaces Previews]
        CloudflarePages[Cloudflare Pages]
        S3Artifacts[S3 Artifact Storage]
    end
    
    PRChanges --> PythonBuild
    PRChanges --> JSBuild
    PRChanges --> LiteBuild
    MainPush --> DocsBuild
    WorkflowDispatch --> HFSpaces
    
    PythonBuild --> PyPIRelease
    JSBuild --> NPMRelease
    LiteBuild --> HFSpaces
    DocsBuild --> CloudflarePages
    PythonBuild --> S3Artifacts
```

### Deployment Environment Configuration

The CI/CD system uses environment-specific configurations:

- **Preview Environments**: S3-backed preview deployments for pull requests
- **Production Environments**: Official package releases and documentation
- **Development Environments**: Local development with hot reloading

Key environment variables and secrets manage deployment credentials:
- `PYPI_API_TOKEN`: PyPI package publishing
- `NPM_PUBLISH_TOKEN`: NPM package publishing  
- `CLOUDFLARE_API_TOKEN`: Static site deployment
- `SPACES_DEPLOY_TOKEN`: HF Spaces deployment

Sources: [.github/workflows/publish.yml:14-79](), [.github/workflows/previews-deploy.yml:76-105]()

## Network and Security Configuration

### URL Validation and Health Checks

The networking module provides URL validation functionality for deployment health checks:

- **Connection Testing**: Validates server availability
- **Status Code Handling**: Supports various HTTP response codes (200, 401, 302, 303, 307)
- **Timeout Management**: Configurable timeouts for health checks
- **Retry Logic**: Multiple attempts with backoff

### Certificate Management

For secure deployments, the tunneling system manages TLS certificates:

- **Dynamic Certificate Download**: Retrieved from API server
- **Certificate Storage**: Cached in `.gradio/certificate.pem`
- **Validation**: Integrated with tunnel establishment process

Sources: [gradio/networking.py:63-76](), [gradio/tunneling.py:60-61]()

---

# Page: Special Features

# Special Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [gradio/__init__.py](gradio/__init__.py)
- [gradio/blocks.py](gradio/blocks.py)
- [gradio/chat_interface.py](gradio/chat_interface.py)
- [gradio/data_classes.py](gradio/data_classes.py)
- [gradio/events.py](gradio/events.py)
- [gradio/external.py](gradio/external.py)
- [gradio/flagging.py](gradio/flagging.py)
- [gradio/helpers.py](gradio/helpers.py)
- [gradio/processing_utils.py](gradio/processing_utils.py)
- [gradio/queueing.py](gradio/queueing.py)
- [gradio/route_utils.py](gradio/route_utils.py)
- [gradio/routes.py](gradio/routes.py)
- [gradio/test_data/blocks_configs.py](gradio/test_data/blocks_configs.py)
- [gradio/utils.py](gradio/utils.py)
- [js/spa/test/test_chatinterface_streaming_echo.spec.ts](js/spa/test/test_chatinterface_streaming_echo.spec.ts)
- [test/test_blocks.py](test/test_blocks.py)
- [test/test_chat_interface.py](test/test_chat_interface.py)
- [test/test_components.py](test/test_components.py)
- [test/test_external.py](test/test_external.py)
- [test/test_flagging.py](test/test_flagging.py)
- [test/test_helpers.py](test/test_helpers.py)
- [test/test_interfaces.py](test/test_interfaces.py)
- [test/test_processing_utils.py](test/test_processing_utils.py)
- [test/test_queueing.py](test/test_queueing.py)
- [test/test_routes.py](test/test_routes.py)
- [test/test_utils.py](test/test_utils.py)

</details>



This page documents specialized features in Gradio that extend the core functionality beyond basic app creation and deployment. These features include:

- **Share URLs and Tunneling**: Create temporary public URLs for local Gradio apps
- **Flagging System**: Collect and log user feedback on predictions  
- **MCP Server Integration**: Expose Gradio apps as Model Context Protocol (MCP) servers for LLM tool calling
- **Deep Links**: Share URLs that preserve the current state of all components
- **Analytics and Monitoring**: Built-in performance tracking for API endpoints

For information about the core Python architecture including Interface and Blocks, see [Core Python Architecture](#2). For deployment options, see [Deployment Options](#6.3). For details on the flagging system specifically, see [Flagging System](#7.1). For MCP server integration details, see [MCP Server Integration](#7.2).

## Share URLs and Tunneling

The share URL system allows developers to create temporary public URLs (e.g., `https://abc123.gradio.live`) for locally running Gradio apps. This is implemented through a tunneling mechanism using the `frpc` (Fast Reverse Proxy Client) binary.

### Architecture

```mermaid
graph TB
    LocalApp["Local Gradio App<br/>localhost:7860"]
    SetupTunnel["setup_tunnel()<br/>gradio.networking"]
    Tunnel["Tunnel instance<br/>gradio.tunneling.Tunnel"]
    FrpcBinary["frpc binary<br/>~/.cache/huggingface/gradio/frpc"]
    GradioAPI["Gradio API Server<br/>api.gradio.app/v3/tunnel-request"]
    ShareServer["Share Server<br/>remote_host:remote_port"]
    PublicURL["Public Share URL<br/>*.gradio.live"]
    
    LocalApp -->|"launch(share=True)"| SetupTunnel
    SetupTunnel -->|"HTTP GET"| GradioAPI
    GradioAPI -->|"Returns host, port, cert"| SetupTunnel
    SetupTunnel -->|"Creates"| Tunnel
    Tunnel -->|"download_binary()"| FrpcBinary
    FrpcBinary -->|"Start subprocess"| ShareServer
    ShareServer -->|"stdout: start proxy success"| Tunnel
    Tunnel -->|"Returns URL"| PublicURL
    PublicURL -.->|"Routes HTTP traffic"| LocalApp
```

### Implementation Components

#### Tunnel Class

The `Tunnel` class [gradio/tunneling.py:63-194]() manages the lifecycle of a tunnel connection:

| Component | Purpose | Details |
|-----------|---------|---------|
| Binary Download | Get platform-specific `frpc` | Downloads from HuggingFace CDN [gradio/tunneling.py:83-111]() |
| Checksum Verification | Security validation | Verifies SHA256 against known hashes [gradio/tunneling.py:102-110]() |
| Subprocess Management | Run `frpc` process | Uses `subprocess.Popen` with stdout/stderr pipes [gradio/tunneling.py:150-152]() |
| URL Parsing | Extract public URL | Reads stdout for "start proxy success" message [gradio/tunneling.py:156-193]() |
| Cleanup | Terminate tunnel | Registered with `atexit` [gradio/tunneling.py:153]() |

Constructor parameters [gradio/tunneling.py:64-81]():
- `remote_host`, `remote_port`: Share server endpoint
- `local_host`, `local_port`: Local Gradio app endpoint  
- `share_token`: Unique authentication token
- `share_server_tls_certificate`: Optional TLS certificate path

#### Setup Function

The `setup_tunnel()` function [gradio/networking.py:22-61]() orchestrates tunnel creation:

```mermaid
sequenceDiagram
    participant App as Gradio App
    participant Setup as setup_tunnel()
    participant API as api.gradio.app
    participant Tunnel as Tunnel instance
    
    App->>Setup: launch(share=True)
    Setup->>API: GET /v3/tunnel-request
    API->>Setup: {host, port, root_ca}
    Setup->>Setup: Save certificate to<br/>.gradio/certificate.pem
    Setup->>Tunnel: Create instance
    Tunnel->>Tunnel: download_binary()
    Tunnel->>Tunnel: start_tunnel()
    Tunnel->>Setup: share_url
    Setup->>App: Return URL
```

Key steps:
1. Queries `GRADIO_API_SERVER` for available share server [gradio/networking.py:36-43]()
2. Downloads and stores TLS root CA certificate [gradio/networking.py:40-43]()
3. Creates `Tunnel` instance with server details [gradio/networking.py:51-58]()
4. Returns the generated public URL

#### Binary Management

[gradio/tunneling.py:26-52]() defines platform-specific binary handling:

```python
BINARY_REMOTE_NAME = f"frpc_{platform.system().lower()}_{machine.lower()}"
BINARY_URL = f"https://cdn-media.huggingface.co/frpc-gradio-{VERSION}/{BINARY_REMOTE_NAME}"
BINARY_PATH = str(BINARY_FOLDER / BINARY_FILENAME)
```

Supported platforms include Linux (amd64, arm64, 386), macOS (amd64, arm64), Windows (amd64, 386), and FreeBSD.

### Security Considerations

- **Checksum Verification**: All binaries verified against SHA256 checksums [gradio/tunneling.py:102-110]()
- **TLS Encryption**: Connections use TLS with certificate validation [gradio/tunneling.py:142-149]()
- **Random Subdomains**: `--sd random` flag generates unpredictable URLs [gradio/tunneling.py:136]()
- **Automatic Cleanup**: Tunnels terminated on app shutdown [gradio/tunneling.py:117-121]()
- **Timeout Protection**: 30-second timeout for tunnel establishment [gradio/tunneling.py:54]()

### Integration Example

[test/test_tunneling.py:14-20]() demonstrates basic usage:

```python
io = Interface(lambda x: x, "number", "number")
io.launch(show_error=True, prevent_thread_lock=True)
share_url = networking.setup_tunnel(
    io.server_name, io.server_port, io.share_token, 
    io.share_server_address, None
)
```

Sources: [gradio/tunneling.py:1-194](), [gradio/networking.py:1-77](), [test/test_tunneling.py:1-21]()

## Flagging System

The flagging system allows users to flag input-output pairs for review, providing a built-in feedback mechanism. This is primarily used in `gr.Interface` applications.

### Flagging Modes

[gradio/interface.py:388-398]() defines three flagging modes:

| Mode | Environment Variable | User Interface | Behavior |
|------|---------------------|----------------|----------|
| `"never"` | `GRADIO_FLAGGING_MODE=never` | No flag button | Flagging disabled |
| `"manual"` | `GRADIO_FLAGGING_MODE=manual` | Flag button(s) shown | User clicks to flag |
| `"auto"` | `GRADIO_FLAGGING_MODE=auto` | Submit button flags | Every submission flagged |

Configuration precedence [gradio/interface.py:388-398]():
1. `flagging_mode` parameter in `Interface.__init__()`
2. `GRADIO_FLAGGING_MODE` environment variable
3. Default: `"manual"`

### Callback Architecture

```mermaid
graph TB
    User["User Interaction<br/>(Click flag button)"]
    Interface["gr.Interface"]
    AttachFlagging["attach_flagging_events()"]
    FlaggingCallback["FlaggingCallback<br/>Abstract Base"]
    CSVLogger["CSVLogger<br/>Default"]
    CustomCallback["Custom Implementation"]
    Setup["setup(components, dir)"]
    Flag["flag(data, flag_option)"]
    Storage["Storage Backend"]
    
    User --> Interface
    Interface --> AttachFlagging
    AttachFlagging --> FlaggingCallback
    FlaggingCallback --> CSVLogger
    FlaggingCallback --> CustomCallback
    FlaggingCallback --> Setup
    FlaggingCallback --> Flag
    CSVLogger --> Storage
    CustomCallback --> Storage
```

#### FlaggingCallback Interface

The base `FlaggingCallback` class [gradio/flagging.py]() (imported at [gradio/interface.py:31]()) defines:

- `setup(components: list[Component], flagging_dir: str)`: Initialize storage
- `flag(data: list[Any], flag_option: str | None)`: Process flagged data

#### CSVLogger Implementation

[gradio/interface.py:415-419]() shows default behavior:

```python
if flagging_callback is None:
    flagging_callback = CSVLogger()

self.flagging_callback = flagging_callback
self.flagging_dir = flagging_dir
```

CSVLogger features:
- Writes to `{flagging_dir}/log.csv` by default
- One row per flagged submission
- Columns: timestamp, input values, output values, flag label
- Creates directory if missing [gradio/interface.py:419]()

#### Setup Invocation

[gradio/interface.py:466-475]() calls setup based on interface type:

```python
if self.flagging_mode != "never":
    if self.interface_type == InterfaceTypes.UNIFIED:
        self.flagging_callback.setup(self.input_components, self.flagging_dir)
    elif self.interface_type == InterfaceTypes.INPUT_ONLY:
        pass
    else:
        self.flagging_callback.setup(
            self.input_components + self.output_components,
            self.flagging_dir
        )
```

### Flagging Options

[gradio/interface.py:400-413]() configures available flag labels:

| Input Format | Example | UI Display |
|--------------|---------|------------|
| `None` | Default | Single "Flag" button |
| List of strings | `["Good", "Bad"]` | "Flag as Good", "Flag as Bad" buttons |
| List of tuples | `[("👍", "good"), ("👎", "bad")]` | "👍", "👎" buttons, storing "good"/"bad" values |

The `flagging_options` parameter controls what labels/values are stored when flagging.

### UI Integration

#### Button Rendering

[gradio/interface.py:551-552]() creates flag buttons:

```python
def render_flag_btns(self) -> list[Button]:
    return [Button(label) for label, _ in self.flagging_options]
```

Buttons appear in different locations based on interface type:
- **Standard**: Output column [gradio/interface.py:656-658]()
- **Unified**: Input column [gradio/interface.py:606-608]()
- **INPUT_ONLY**: No flag buttons (can't flag without outputs)

#### Event Attachment

[gradio/interface.py:529]() attaches flagging events:

```python
self.attach_flagging_events(flag_btns, _clear_btn, _submit_event)
```

This connects each flag button's click event to the flagging callback.

### Special Cases

#### State Components

[gradio/interface.py:269-274]() disables flagging with State:

```python
if cache_examples:
    warnings.warn(
        "Cache examples cannot be used with state inputs and outputs. "
        "Setting cache_examples to False."
    )
self.cache_examples = False
```

Rationale: `gr.State` values are not serializable to CSV format, so flagging is disabled when State components are present.

#### Interface Types

Different interface types handle flagging differently [gradio/interface.py:194-201]():

- **STANDARD**: Flags inputs + outputs
- **INPUT_ONLY**: Flagging disabled (no outputs to flag)
- **OUTPUT_ONLY**: Flags generated outputs
- **UNIFIED**: Flags current component values

Sources: [gradio/interface.py:84-677](), [gradio/flagging.py]() (referenced at [gradio/interface.py:31]())

## MCP Server Integration

The Model Context Protocol (MCP) integration enables Gradio apps to function as tool servers for Large Language Models. LLMs can discover and call Gradio functions as tools, with automatic schema generation from Python type hints and docstrings.

### Architecture Overview

```mermaid
graph TB
    subgraph "Gradio Application"
        Interface["gr.Interface or<br/>gr.Blocks"]
        Functions["Python Functions"]
        Docstrings["Docstrings +<br/>Type Hints"]
        BlockFns["BlockFunction<br/>instances"]
        APIInfo["API Info<br/>get_api_info()"]
    end
    
    subgraph "GradioMCPServer"
        MCPServerClass["GradioMCPServer<br/>gradio.mcp"]
        CreateServer["create_mcp_server()"]
        ToolMapping["tool_to_endpoint<br/>mapping"]
        MCPServer["mcp.Server<br/>instance"]
    end
    
    subgraph "MCP Endpoints"
        ListTools["@server.list_tools()"]
        CallTool["@server.call_tool()"]
        ListResources["@server.list_resources()"]
        ReadResource["@server.read_resource()"]
        ListPrompts["@server.list_prompts()"]
    end
    
    subgraph "Transport Layer"
        StreamableHTTP["StreamableHTTPSessionManager<br/>/gradio_api/mcp/"]
        SSE["SSE Transport<br/>/gradio_api/mcp/messages"]
    end
    
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
        Other["Other MCP Clients"]
    end
    
    Interface --> Functions
    Functions --> Docstrings
    Functions --> BlockFns
    Interface --> APIInfo
    BlockFns --> MCPServerClass
    APIInfo --> MCPServerClass
    MCPServerClass --> CreateServer
    CreateServer --> ToolMapping
    CreateServer --> MCPServer
    MCPServer --> ListTools
    MCPServer --> CallTool
    MCPServer --> ListResources
    MCPServer --> ReadResource
    MCPServer --> ListPrompts
    
    ListTools --> StreamableHTTP
    CallTool --> StreamableHTTP
    ListResources --> StreamableHTTP
    ReadResource --> StreamableHTTP
    ListPrompts --> StreamableHTTP
    
    ListTools --> SSE
    CallTool --> SSE
    
    StreamableHTTP --> Claude
    StreamableHTTP --> Cursor
    StreamableHTTP --> Other
    SSE --> Claude
```

### Enabling the MCP Server

[gradio/blocks.py]() (referenced) supports two activation methods:

**Method 1: Launch Parameter**
```python
demo.launch(mcp_server=True)
```

**Method 2: Environment Variable**
```bash
export GRADIO_MCP_SERVER=True
```

When enabled, [gradio/mcp.py:46-123]() initializes the server:

```python
class GradioMCPServer:
    def __init__(self, blocks: "Blocks"):
        self.blocks = blocks
        self.api_info = self.blocks.get_api_info()
        self.mcp_server = self.create_mcp_server()
        self.tool_to_endpoint = self.get_tool_to_endpoint()
```

### Tool Generation Pipeline

```mermaid
graph LR
    Endpoint["API Endpoint<br/>e.g., /predict"]
    BlockFn["BlockFunction"]
    GetName["Extract Function Name"]
    Sanitize["Sanitize to<br/>MCP Format"]
    Prefix["Add Space Prefix"]
    Docstring["Parse Docstring"]
    TypeHints["Extract Type Hints"]
    Schema["Generate JSON Schema"]
    Tool["MCP Tool Definition"]
    
    Endpoint --> BlockFn
    BlockFn --> GetName
    GetName --> Sanitize
    Sanitize --> Prefix
    BlockFn --> Docstring
    BlockFn --> TypeHints
    Docstring --> Schema
    TypeHints --> Schema
    Prefix --> Tool
    Schema --> Tool
```

#### Tool Name Generation

[gradio/mcp.py:174-197]() creates tool names:

```python
def get_tool_to_endpoint(self) -> dict[str, str]:
    tool_to_endpoint = {}
    for endpoint_name in self.api_info["named_endpoints"]:
        block_fn = self.get_block_fn_from_endpoint_name(endpoint_name)
        fn_name = (
            getattr(block_fn.fn, "__name__", None)
            or (hasattr(block_fn.fn, "__class__") 
                and getattr(block_fn.fn.__class__, "__name__", None))
            or endpoint_name.lstrip("/")
        )
        tool_name = self.tool_prefix + fn_name
        tool_name = self.valid_and_unique_tool_name(
            tool_name, set(tool_to_endpoint.keys())
        )
        tool_to_endpoint[tool_name] = endpoint_name
```

Name sanitization [gradio/mcp.py:156-172]():
- Converts to alphanumeric + underscores only
- Truncates to 120 characters (leaving room for uniqueness suffix)
- Adds numeric suffix if name conflicts exist
- Prefixes with Space ID on Hugging Face Spaces [gradio/mcp.py:79-80]()

#### Schema Generation

[gradio/mcp.py:457-469]() (in `list_tools()`) generates schemas:

```python
description, parameters = self.get_fn_description(block_fn, tool_name)
schema, _ = self.get_input_schema(tool_name, parameters)

tools.append(
    self.types.Tool(
        name=tool_name,
        description=description,
        inputSchema=schema,
        _meta=tool_meta,
    )
)
```

The schema includes:
- Parameter names from function signature
- Parameter types from type hints
- Parameter descriptions from docstring
- Default values from component `.value` attributes
- Required vs optional indicators

### Tool Execution Flow

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as GradioMCPServer
    participant Prepare as _prepare_tool_call_args
    participant Convert as convert_strings_to_filedata
    participant GrClient as gradio_client.Client
    participant App as Gradio App
    participant Post as postprocess_output_data
    
    Client->>Server: call_tool(name, arguments)
    Server->>Prepare: Validate & prepare
    Prepare->>Convert: Convert file strings
    Convert->>Prepare: FileData objects
    Prepare->>Server: endpoint, args, headers
    Server->>GrClient: _get_or_create_client()
    Server->>GrClient: submit(args, api_name)
    
    alt With progress_token
        loop Status Updates
            App->>GrClient: SSE: JOINING_QUEUE
            GrClient->>Server: StatusUpdate
            Server->>Client: send_progress_notification
            App->>GrClient: SSE: IN_QUEUE
            GrClient->>Server: StatusUpdate  
            Server->>Client: send_progress_notification
            App->>GrClient: SSE: PROCESSING
            GrClient->>Server: StatusUpdate
            Server->>Client: send_progress_notification
        end
    end
    
    App->>GrClient: Final output
    GrClient->>Server: job.result() or update.outputs
    Server->>Post: Process outputs
    Post->>Server: MCP content
    Server->>Client: CallToolResult
```

#### Argument Preparation

[gradio/mcp.py:235-279]() prepares arguments:

```python
def _prepare_tool_call_args(
    self, name: str, arguments: dict[str, Any]
) -> tuple[str, list[Any], dict[str, str], "BlockFunction"]:
    selected_tools = self.get_selected_tools_from_request()
    _, filedata_positions = self.get_input_schema(name)
    processed_kwargs = self.convert_strings_to_filedata(
        arguments, filedata_positions
    )
    endpoint_name = self.tool_to_endpoint.get(name)
    block_fn = self.get_block_fn_from_endpoint_name(endpoint_name)
    
    parameters_info = self.api_info["named_endpoints"][endpoint_name]["parameters"]
    processed_args = client_utils.construct_args(
        parameters_info,
        (),
        processed_kwargs,
    )
```

Key steps:
1. Validate tool is selected (if tool filtering enabled)
2. Identify which parameters are file inputs
3. Convert base64/URL strings to FileData objects
4. Construct positional arguments in correct order

#### Client Management

[gradio/mcp.py:212-233]() creates or reuses client:

```python
def _get_or_create_client(self) -> Client:
    if self._client_instance is None:
        context_request = self.mcp_server.request_context.request
        route_path = self.get_route_path(context_request)
        root_url = route_utils.get_root_url(
            request=context_request,
            route_path=route_path,
            root_path=self.root_path,
        )
        self._client_instance = Client(
            self.local_url or root_url,
            download_files=False,
            verbose=False,
            analytics_enabled=False,
            ssl_verify=False,
        )
    return self._client_instance
```

This uses `gradio_client.Client` to call the app's own API, enabling:
- Consistent preprocessing/postprocessing
- Queue integration  
- Progress tracking
- Authentication handling

#### Execution Paths

[gradio/mcp.py:384-433]() implements two execution paths:

**Without Progress Tracking** [gradio/mcp.py:281-292]():
```python
async def _execute_tool_without_progress(self, job: Any) -> list[Any]:
    result = await run_sync(job.result)
    return [result]
```

**With Progress Tracking** [gradio/mcp.py:326-370]():
```python
async def _execute_tool_with_progress(
    self, job: Any, progress_token: str
) -> dict[str, Any]:
    step = 0
    async for update in job:
        if update.type == "status":
            message = self._format_progress_message(update)
            await self.mcp_server.request_context.session.send_progress_notification(
                progress_token=progress_token,
                progress=step,
                message=message,
            )
            step += 1
```

Progress is tracked when:
- MCP client provides `progressToken` in meta [gradio/mcp.py:396-397]()
- Gradio function uses queue [gradio/mcp.py:408]()

#### Output Processing

[gradio/mcp.py:679-854]() (in `postprocess_output_data()`) converts outputs:

| Output Type | MCP Content Type | Processing |
|-------------|-----------------|------------|
| FileData (image) | `ImageContent` | Extracts image, gets MIME type, encodes base64 |
| FileData (other) | `TextContent` + URL | Returns file URL as text |
| Plain text | `TextContent` | Direct text content |
| Structured data | `TextContent` (JSON) | JSON serialization |

[test/test_mcp.py:74-118]() shows example outputs:
- Images become `ImageContent` with base64 data
- Files become text with clickable URLs
- Multiple outputs can be returned in content array

### File Handling

#### Input File Conversion

[gradio/mcp.py:800-858]() converts file inputs:

```python
def convert_strings_to_filedata(
    self, data: dict[str, Any], filedata_positions: list[list[str | int]]
) -> dict[str, Any]:
    for position in filedata_positions:
        # Navigate to file parameter
        current = data
        for key in position[:-1]:
            current = current[key]
        
        # Convert string to FileData
        file_string = current[position[-1]]
        if file_string.startswith("data:"):
            # Base64 data URI
            file_data = self.save_base64_to_temp_file(file_string)
        elif file_string.startswith(("http://", "https://")):
            # Already a URL
            file_data = FileData(path=file_string, url=file_string)
        else:
            raise ValueError("Invalid file format")
        
        current[position[-1]] = file_data.model_dump()
```

Supported formats:
- `data:image/png;base64,...` - Base64 encoded files
- `http://...` or `https://...` - Remote file URLs

[test/test_mcp.py:56-72]() validates this conversion.

#### File Upload Tool

For convenience, MCP clients that only support STDIO transport can use an auxiliary file upload tool [js/core/src/api_docs/MCPSnippet.svelte:185-195]():

```json
{
  "mcpServers": {
    "upload_files_to_gradio": {
      "command": "uvx",
      "args": [
        "--from", "gradio[mcp]",
        "gradio", "upload-mcp",
        "<GRADIO_URL>",
        "<UPLOAD_DIRECTORY>"
      ]
    }
  }
}
```

This tool uploads local files and returns URLs usable in subsequent tool calls.

### Advanced MCP Features

#### Resources

[gradio/mcp.py:472-506]() implements MCP resources for data exposure:

```python
@server.list_resources()
async def list_resources() -> list[self.types.Resource]:
    for block_fn in block_functions:
        if block_fn.fn._mcp_type == "resource":
            uri_template = block_fn.fn._mcp_uri_template
            resources.append(
                self.types.Resource(
                    uri=uri_template,
                    name=block_fn.fn.__name__,
                    description=description,
                    mimeType=block_fn.fn._mcp_mime_type,
                )
            )
```

Resources are defined with `@gr.mcp.resource()` decorator [guides/10_mcp/01_building-mcp-server-with-gradio.md:210-222]():
- Can be static (`uri="greeting://"`) or templated (`uri="greeting://{name}"`)
- Support text and binary data (images, PDFs, etc.)
- Accessed via `read_resource()` endpoint [gradio/mcp.py:541-606]()

#### Prompts

[gradio/mcp.py:608-636]() implements MCP prompts for reusable templates:

```python
@server.list_prompts()
async def list_prompts() -> list[self.types.Prompt]:
    for block_fn in block_functions:
        if block_fn.fn._mcp_type == "prompt":
            prompts.append(
                self.types.Prompt(
                    name=block_fn.fn.__name__,
                    description=description,
                    arguments=[
                        self.types.PromptArgument(
                            name=param_name,
                            description=param_desc,
                            required=not has_default,
                        )
                        for param_name, has_default in params
                    ]
                )
            )
```

Prompts are defined with `@gr.mcp.prompt()` decorator [guides/10_mcp/01_building-mcp-server-with-gradio.md:223-231]() and return structured messages.

#### Tool Selection

[gradio/mcp.py:141-154]() enables selective tool exposure:

```python
def get_selected_tools_from_request(self) -> list[str] | None:
    context_request = self.mcp_server.request_context.request
    query_params = dict(getattr(context_request, "query_params", {}))
    if "tools" in query_params:
        tools = query_params["tools"].split(",")
        full_tool_names = [self.tool_prefix + tool for tool in tools]
        return full_tool_names
    return None
```

Clients can filter tools using query parameter:
```
https://example.com/gradio_api/mcp/?tools=tool1,tool2,tool3
```

This is useful for:
- Creating specialized MCP endpoints
- Limiting LLM token usage
- Organizing tools by category

[test/test_mcp.py:200-244]() validates this functionality.

#### State Component Handling

[gradio/mcp.py:199-210]() warns about `gr.State`:

```python
def warn_about_state_inputs(self) -> None:
    for _, endpoint_name in self.tool_to_endpoint.items():
        block_fn = self.get_block_fn_from_endpoint_name(endpoint_name)
        if block_fn and any(isinstance(input, State) for input in block_fn.inputs):
            warnings.warn(
                "This MCP server includes a tool that has a gr.State input, which will not be "
                "updated between tool calls. The original, default value of the State will be "
                "used each time."
            )
```

State components are automatically filtered from tool parameters [gradio/mcp.py:403-415]():
```python
processed_args = self.insert_empty_state(block_fn.inputs, processed_args)
# ... execute function ...
output_data = self.pop_returned_state(block_fn.outputs, output_data)
```

This prevents state from appearing in tool schemas while still allowing functions that use state internally.

### Transport Layers

#### Streamable HTTP

[gradio/mcp.py:86-122]() configures Streamable HTTP transport:

```python
manager = self.StreamableHTTPSessionManager(
    app=self.mcp_server, json_response=False, stateless=True
)

async def handle_streamable_http(
    scope: Scope, receive: Receive, send: Send
) -> None:
    path = scope.get("path", "")
    if not path.endswith(("/gradio_api/mcp", "/gradio_api/mcp/http")):
        response = Response(content="Path not found", status_code=404)
        await response(scope, receive, send)
        return
    await manager.handle_request(scope, receive, send)
```

Accessible at: `/gradio_api/mcp/`

Configuration example [js/core/src/api_docs/MCPSnippet.svelte:86-97]():
```json
{
  "mcpServers": {
    "gradio": {
      "url": "https://example.com/gradio_api/mcp/"
    }
  }
}
```

#### SSE/STDIO Transport

For clients that only support STDIO (e.g., Claude Desktop), [js/core/src/api_docs/MCPSnippet.svelte:99-106]() generates:

```json
{
  "mcpServers": {
    "gradio": {
      "command": "npx",
      "args": [
        "mcp-remote",
        "https://example.com/gradio_api/mcp/",
        "--transport", "streamable-http"
      ]
    }
  }
}
```

This uses `mcp-remote` as a bridge between STDIO and HTTP.

### UI Integration

[js/core/src/api_docs/ApiDocs.svelte:56-92]() adds MCP tab to API docs:

```typescript
let current_language: "python" | "javascript" | "bash" | "mcp" = "python";

const langs = [
    ["python", "Python", python],
    ["javascript", "JavaScript", javascript],
    ["bash", "cURL", bash],
    ["mcp", "MCP", mcp]
] as const;
```

[js/core/src/api_docs/MCPSnippet.svelte:1-677]() provides:
- Tool listing with expand/collapse
- Tool selection checkboxes
- Transport selection (Streamable HTTP vs STDIO)
- Configuration snippet generation
- Analytics display per tool [js/core/src/api_docs/MCPSnippet.svelte:222-236]()
- File upload tool toggle [js/core/src/api_docs/MCPSnippet.svelte:304-326]()

Sources: [gradio/mcp.py:1-1018](), [test/test_mcp.py:1-371](), [js/core/src/api_docs/ApiDocs.svelte:1-690](), [js/core/src/api_docs/MCPSnippet.svelte:1-677](), [guides/10_mcp/01_building-mcp-server-with-gradio.md:1-258]()

## Deep Links

Deep links allow users to share URLs that preserve the current state of all components in a Gradio app. This creates shareable snapshots of the interface with specific input values pre-filled.

### Activation Logic

```mermaid
graph TD
    Launch["demo.launch()"]
    CheckParam{"deep_link<br/>parameter?"}
    IsString{"Is string?"}
    IsTrue{"Is True?"}
    CheckSpace{"Running on<br/>HF Spaces?"}
    CreateButton["Create DeepLinkButton"]
    NoButton["deep_link = None"]
    
    Launch --> CheckParam
    CheckParam -->|"Provided"| IsString
    CheckParam -->|"None"| CheckSpace
    CheckParam -->|"False"| NoButton
    IsString -->|"Yes"| CreateButton
    IsString -->|"No"| IsTrue
    IsTrue -->|"Yes"| CreateButton
    IsTrue -->|"No"| NoButton
    CheckSpace -->|"Yes (SPACE_ID set)"| CreateButton
    CheckSpace -->|"No"| NoButton
```

[gradio/interface.py:179-187]() implements activation:

```python
if isinstance(deep_link, str):
    deep_link = DeepLinkButton(value=deep_link, render=False, interactive=False)
elif deep_link is True:
    deep_link = DeepLinkButton(render=False, interactive=False)
if utils.get_space() and deep_link is None:
    deep_link = DeepLinkButton(render=False, interactive=False)
if deep_link is False:
    deep_link = None
```

Configuration options:
- `deep_link=True`: Enable with auto-generated URL
- `deep_link="custom_url"`: Enable with custom URL base
- `deep_link=False`: Explicitly disable
- `deep_link=None`: Auto-enable on Hugging Face Spaces

### Button Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialized: deep_link created
    Initialized --> Activated: self.deep_link.activate()
    Activated --> Rendered: Rendered in UI
    Rendered --> NonInteractive: Initially grayed out
    NonInteractive --> Interactive: After submission completes
    Interactive --> Updated: User clicks, URL updates
    Updated --> Interactive: Can click again
```

#### Initialization

[gradio/interface.py:479-480]() activates the button during render:

```python
if self.deep_link:
    self.deep_link.activate()
```

#### Rendering Locations

The button is rendered in multiple locations based on interface type:

**Input-Only Interfaces** [gradio/interface.py:583-585]():
```python
if self.deep_link and self.interface_type == InterfaceTypes.INPUT_ONLY:
    self.deep_link.render()
```

**Unified Interfaces** [gradio/interface.py:599-600]():
```python
if self.deep_link:
    self.deep_link.render()
```

**Standard Interfaces** [gradio/interface.py:641-642]():
```python
if self.deep_link:
    self.deep_link.render()
```

#### State Updates

[gradio/interface.py:530-537]() makes button interactive after submission:

```python
if _submit_event and self.deep_link:
    _submit_event.then(
        lambda: DeepLinkButton(interactive=True),
        inputs=None,
        outputs=[self.deep_link],
        js=True,
        api_visibility="undocumented",
    )
```

This JavaScript-based update:
1. Runs after the submit event completes
2. Sets `interactive=True` on the button
3. Enables user to click and copy the URL
4. Uses `js=True` for client-side execution (no server roundtrip)

### URL Generation

The deep link URL includes:
- Base URL of the Gradio app
- Query parameters encoding component states
- Component IDs and their current values

When a user loads a deep link URL:
1. Query parameters are parsed
2. Component values are restored
3. Interface displays with pre-filled inputs
4. User can immediately submit or modify

### Use Cases

| Use Case | Description | Example |
|----------|-------------|---------|
| Demo Sharing | Share specific examples | Designer shares a generated image with specific prompts |
| Bug Reports | Reproduce issues | User reports error with exact inputs that caused it |
| Documentation | Link to examples | Tutorial links to pre-filled demo |
| Tutorials | Step-by-step guides | Course materials with interactive examples |
| Collaboration | Share configurations | Team member shares parameter settings |

Sources: [gradio/interface.py:179-187](), [gradio/interface.py:479-537](), [gradio/interface.py:583-642]()

## Analytics and Monitoring

Gradio includes built-in analytics for tracking API endpoint performance, accessible via the `/monitoring/summary` endpoint. This provides real-time insights into function execution metrics.

### Event Analytics Collection

```mermaid
graph LR
    Event["Event Created"]
    Push["Queue.push()"]
    RecordQueued["Record 'queued' status"]
    Processing["Event Processing Starts"]
    RecordProcessing["Record 'processing' status"]
    Complete["Event Completes"]
    RecordComplete["Record 'success' or 'failed'<br/>+ process_time"]
    Analytics["event_analytics dict"]
    
    Event --> Push
    Push --> RecordQueued
    RecordQueued --> Analytics
    Processing --> RecordProcessing
    RecordProcessing --> Analytics
    Complete --> RecordComplete
    RecordComplete --> Analytics
```

[gradio/queueing.py:148-153]() initializes tracking:

```python
self.event_analytics: dict[str, dict[str, float | str | None]] = {}
self.cached_event_analytics_summary = {"functions": {}}
self.event_count_at_last_cache = 0
self.ANAYLTICS_CACHE_FREQUENCY = int(
    os.getenv("GRADIO_ANALYTICS_CACHE_FREQUENCY", "1")
)
```

### Per-Event Tracking

[gradio/queueing.py:391-397]() records data when event is queued:

```python
self.event_analytics[event._id] = {
    "time": time.time(),
    "status": "queued",
    "process_time": None,
    "function": fn.api_name,
    "session_hash": body.session_hash,
}
```

[gradio/queueing.py:465]() updates status to "processing":
```python
self.event_analytics[event._id]["status"] = "processing"
```

[gradio/queueing.py:793-822]() records completion:
```python
await run_sync(self.compute_analytics_summary, self.event_analytics)
if "functions" not in self.cached_event_analytics_summary:
    self.cached_event_analytics_summary["functions"] = {}

# Update process time tracking
self.process_time_per_fn[fn].add(end - start)

# Update event analytics with final status
self.event_analytics[awake_events[0]._id]["status"] = "success" if success else "failed"
self.event_analytics[awake_events[0]._id]["process_time"] = end - start
```

### Summary Computation

[gradio/queueing.py:175-201]() computes summary statistics:

```python
def compute_analytics_summary(self, event_analytics):
    if (
        len(event_analytics) - self.event_count_at_last_cache
        >= self.ANAYLTICS_CACHE_FREQUENCY
    ):
        df = self._get_df(event_analytics)
        self.event_count_at_last_cache = len(event_analytics)
        grouped = df.groupby("function")
        metrics = {"functions": {}}
        for fn_name, fn_df in grouped:
            status = fn_df["status"].values
            success = np.sum(status == "success")
            failure = np.sum(status == "failed")
            total = success + failure
            success_rate = success / total if total > 0 else None
            percentiles = np.percentile(fn_df["process_time"].values, [50, 90, 99])
            metrics["functions"][fn_name] = {
                "success_rate": success_rate,
                "process_time_percentiles": {
                    "50th": percentiles[0],
                    "90th": percentiles[1],
                    "99th": percentiles[2],
                },
                "total_requests": fn_df.shape[0],
            }
        self.cached_event_analytics_summary = metrics
    return self.cached_event_analytics_summary
```

#### Computed Metrics

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| Success Rate | successful / (successful + failed) | Reliability indicator |
| P50 Latency | 50th percentile of process times | Typical performance |
| P90 Latency | 90th percentile of process times | Upper bound for most requests |
| P99 Latency | 99th percentile of process times | Worst-case scenarios |
| Total Requests | Count of all events | Usage volume |

#### Caching Strategy

[gradio/queueing.py:176-179]() implements frequency-based caching:
- Summary recalculated every N events
- N controlled by `GRADIO_ANALYTICS_CACHE_FREQUENCY` environment variable
- Default: recalculate every 1 event [gradio/queueing.py:151-153]()
- Reduces computational overhead for high-traffic apps

[test/test_queueing.py:114-152]() validates caching behavior:
```python
monkeypatch.setenv("GRADIO_ANALYTICS_CACHE_FREQUENCY", 2)
# First request: summary empty
event_analytics = tc.get("/monitoring/summary").json()
assert event_analytics == {"functions": {}}
# After 2 requests: summary computed
client.predict("a", api_name="/predict")
client.predict("a", api_name="/predict")
event_analytics = tc.get("/monitoring/summary").json()
assert "predict" in event_analytics["functions"]
```

### UI Display

#### Endpoint Details

[js/core/src/api_docs/EndpointDetail.svelte:11-43]() displays inline analytics:

```svelte
{#if analytics && api_name && analytics[api_name]}
    {@const endpoint_analytics = analytics[api_name]}
    {@const p50 = endpoint_analytics.process_time_percentiles["50th"]}
    <span class="analytics-inline">
        <span class="analytics-content">
            <span class="analytics-text-wrapper">
                {endpoint_analytics.total_requests} requests ({Math.round(
                    success_rate * 100
                )}% successful, p50: {format_latency(p50)})
            </span>
            <div class="analytics-tooltip">
                <PercentileChart {p50} {p90} {p99} />
            </div>
        </span>
    </span>
{/if}
```

Features:
- Success rate with color coding [js/core/src/api_docs/utils.ts:150-157]():
  - Green: > 90% success
  - Orange: 10-90% success
  - Red: < 10% success
- P50 latency shown inline
- Tooltip with percentile chart on hover [js/core/src/api_docs/PercentileChart.svelte]()

#### MCP Tool Analytics

[js/core/src/api_docs/MCPSnippet.svelte:222-236]() displays per-tool metrics:

```svelte
{#if analytics[tool.meta.endpoint_name]}
    {@const endpoint_analytics = analytics[tool.meta.endpoint_name]}
    {@const p50 = endpoint_analytics.process_time_percentiles["50th"]}
    <div class="tool-analytics-wrapper">
        <span class="tool-analytics">
            {endpoint_analytics.total_requests} requests ({Math.round(
                success_rate * 100
            )}% successful, p50: {format_latency(p50)})
        </span>
    </div>
{/if}
```

#### Latency Formatting

[js/core/src/api_docs/utils.ts:145-148]() formats latency values:

```typescript
export function format_latency(val: number): string {
    if (val < 1) return `${Math.round(val * 1000)} ms`;
    return `${val.toFixed(2)} s`;
}
```

Examples:
- 0.005 → "5 ms"
- 0.250 → "250 ms"
- 1.234 → "1.23 s"
- 45.678 → "45.68 s"

### API Access

The `/monitoring/summary` endpoint [gradio/queueing.py]() (referenced) returns JSON:

```json
{
  "functions": {
    "predict": {
      "success_rate": 0.95,
      "process_time_percentiles": {
        "50th": 0.123,
        "90th": 0.456,
        "99th": 1.234
      },
      "total_requests": 1000
    },
    "generate": {
      "success_rate": 0.88,
      "process_time_percentiles": {
        "50th": 2.345,
        "90th": 5.678,
        "99th": 12.345
      },
      "total_requests": 500
    }
  }
}
```

This endpoint can be used for:
- External monitoring dashboards
- Alerting systems
- Performance analysis tools
- Capacity planning

Sources: [gradio/queueing.py:148-201](), [gradio/queueing.py:391-822](), [test/test_queueing.py:114-152](), [js/core/src/api_docs/EndpointDetail.svelte:1-116](), [js/core/src/api_docs/MCPSnippet.svelte:176-236](), [js/core/src/api_docs/utils.ts:145-157]()

---

# Page: Flagging System

# Flagging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio/flagging.py](gradio/flagging.py)
- [test/test_flagging.py](test/test_flagging.py)

</details>



## Purpose and Scope

The Flagging System provides a data collection mechanism that allows users to mark specific inputs and outputs for review, debugging, or dataset creation. This system enables applications to capture user feedback and problematic cases during runtime. This document covers the `FlaggingCallback` interface, built-in CSV logger implementations, and integration with the Interface and Blocks systems.

For information about the broader Interface and Blocks systems, see [Interface System](#2.1) and [Blocks System](#2.2).

## Overview

The Flagging System allows users to save input-output pairs from their Gradio applications by clicking a "Flag" button in the interface. The system is extensible through the `FlaggingCallback` abstract class, which defines the interface for custom flagging implementations. Gradio provides several built-in implementations that log flagged data to CSV files.

**Key Features:**
- Abstract callback interface for custom implementations
- Multiple built-in CSV loggers with different behaviors
- Automatic file handling and directory management
- Support for different flagging modes (manual, auto, never)
- Optional flag categories and user tracking
- Thread-safe operation in concurrent environments
- Special support for chat conversations

Sources: [gradio/flagging.py:1-427]()

## Architecture

### Class Hierarchy

```mermaid
classDiagram
    class FlaggingCallback {
        <<abstract>>
        +setup(components, flagging_dir)*
        +flag(flag_data, flag_option, username)* int
    }
    
    class SimpleCSVLogger {
        +components: Sequence[Component]
        +flagging_dir: str | Path
        +setup(components, flagging_dir)
        +flag(flag_data, flag_option, username) int
    }
    
    class ClassicCSVLogger {
        +components: Sequence[Component]
        +flagging_dir: str | Path
        +simplify_file_data: bool
        +setup(components, flagging_dir)
        +flag(flag_data, flag_option, username) int
    }
    
    class CSVLogger {
        +components: Sequence[Component]
        +flagging_dir: Path
        +simplify_file_data: bool
        +verbose: bool
        +dataset_file_name: str | None
        +lock: Lock
        +first_time: bool
        +dataset_filepath: Path
        +setup(components, flagging_dir)
        +flag(flag_data, flag_option, username) int
        -_create_dataset_file(additional_headers)
    }
    
    class ChatCSVLogger {
        +flagging_dir: str
        +setup(flagging_dir)
        +flag(like_data, messages)
    }
    
    class FlagMethod {
        +flagging_callback: FlaggingCallback
        +label: str
        +value: str | None
        +visual_feedback: bool
        +__call__(request, *flag_data)
        +reset()
    }
    
    FlaggingCallback <|-- SimpleCSVLogger
    FlaggingCallback <|-- ClassicCSVLogger
    FlaggingCallback <|-- CSVLogger
    
    FlagMethod --> FlaggingCallback
```

**Diagram 1: Flagging System Class Hierarchy**

This diagram shows the core classes in the flagging system. `FlaggingCallback` defines the abstract interface with two required methods: `setup()` and `flag()`. The CSV logger implementations provide different behaviors for logging flagged data, while `FlagMethod` wraps a callback to provide visual feedback in the UI.

Sources: [gradio/flagging.py:26-61](), [gradio/flagging.py:64-115](), [gradio/flagging.py:118-195](), [gradio/flagging.py:197-346](), [gradio/flagging.py:348-390](), [gradio/flagging.py:392-427]()

### FlaggingCallback Interface

The `FlaggingCallback` abstract class defines the contract for all flagging implementations:

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `setup()` | `components: Sequence[Component]`<br>`flagging_dir: str` | `None` | Called once during `Interface.launch()` to initialize the flagging system |
| `flag()` | `flag_data: list[Any]`<br>`flag_option: str \| None`<br>`username: str \| None` | `int` | Called each time the flag button is pressed; returns total number of flagged samples |

**Setup Phase:**
The `setup()` method receives the list of components that will be flagged and the directory where flagging data should be stored. Implementations typically use this to create necessary directories and store references to components.

**Flagging Phase:**
The `flag()` method receives the actual data to be flagged, an optional flag category (if `flagging_options` are configured), and the username of the logged-in user (if authentication is enabled). It returns the total count of flagged samples.

Sources: [gradio/flagging.py:26-61]()

## Built-in Implementations

### SimpleCSVLogger

`SimpleCSVLogger` is a minimal implementation that logs flagged data to a CSV file without headers. Each row contains the processed data from each component.

**Behavior:**
- Creates `log.csv` in the flagging directory
- No header row
- No timestamp, username, or flag option columns
- Creates subdirectories for each component based on their labels
- Components save their data using their `flag()` method

**File Structure:**
```
flagging_dir/
├── log.csv
└── <component_label>/
    └── <saved files>
```

**CSV Format:**
```
component1_data,component2_data,component3_data
component1_data,component2_data,component3_data
```

Sources: [gradio/flagging.py:64-115](), [test/test_flagging.py:52-66]()

### ClassicCSVLogger

`ClassicCSVLogger` is the implementation used in Gradio versions prior to 5.0. It logs data with a header row and includes metadata columns.

**Behavior:**
- Creates `log.csv` with header row on first flag
- Header includes component labels, "flag", "username", "timestamp"
- Always includes all metadata columns
- Supports `simplify_file_data` option to simplify file paths in CSV
- Not concurrent-safe (no locking mechanism)

**Parameters:**
- `simplify_file_data: bool = True` - If True, simplifies file data representation before writing to CSV

**File Structure:**
```
flagging_dir/
├── log.csv
└── <component_label>/
    └── <saved files>
```

**CSV Format:**
```
component 0,component 1,flag,username,timestamp
value1,value2,flag_option,username,2024-01-15 10:30:00
```

Sources: [gradio/flagging.py:118-195]()

### CSVLogger

`CSVLogger` is the default implementation in Gradio 5.0+. It provides concurrent-safe logging and intelligent dataset file management.

**Key Features:**

1. **Concurrent-Safe**: Uses `multiprocessing.Lock` to prevent race conditions when multiple requests flag data simultaneously
2. **Dynamic Dataset Files**: Creates new dataset files (e.g., `dataset1.csv`, `dataset2.csv`) when component structure changes
3. **Conditional Columns**: Only creates "flag" and "username" columns if those features are actually used
4. **Verbose Logging**: Optionally prints dataset file creation/usage messages
5. **Custom File Names**: Supports specifying a custom dataset file name

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `simplify_file_data` | `bool` | `True` | Simplifies file data representation in CSV |
| `verbose` | `bool` | `True` | Prints console messages about dataset file operations |
| `dataset_file_name` | `str \| None` | `None` | Custom name for the dataset file (must end in `.csv`) |

**Dataset File Creation Logic:**

```mermaid
flowchart TD
    Start["flag() called"] --> FirstTime{"first_time?"}
    FirstTime -->|Yes| CreateFile["_create_dataset_file()"]
    FirstTime -->|No| WriteData["Write data to CSV"]
    
    CreateFile --> CheckCustomName{"dataset_file_name<br/>provided?"}
    CheckCustomName -->|Yes| UseCustom["Use custom name"]
    CheckCustomName -->|No| FindFiles["Find existing dataset*.csv files"]
    
    FindFiles --> HasFiles{"Files exist?"}
    HasFiles -->|No| CreateDataset1["Create dataset1.csv"]
    HasFiles -->|Yes| GetLatest["Get latest dataset file"]
    
    GetLatest --> CompareHeaders{"Headers match<br/>current components?"}
    CompareHeaders -->|Yes| UseExisting["Use existing file"]
    CompareHeaders -->|No| CreateNext["Create dataset<N+1>.csv"]
    
    UseCustom --> WriteHeaders["Write header row"]
    CreateDataset1 --> WriteHeaders
    CreateNext --> WriteHeaders
    UseExisting --> WriteData
    WriteHeaders --> WriteData
    
    WriteData --> CountLines["Count lines in CSV"]
    CountLines --> Return["Return line count"]
```

**Diagram 2: CSVLogger Dataset File Creation Flow**

This diagram shows how `CSVLogger` intelligently manages dataset files. When headers change (because component labels changed), it creates a new numbered dataset file rather than corrupting the existing one.

**File Structure:**
```
flagging_dir/
├── dataset1.csv
├── dataset2.csv  (created if headers change)
└── <component_label>/
    └── <saved files>
```

**CSV Format:**
```
component 0,component 1,flag,username,timestamp
value1,value2,flag_option,user123,2024-01-15 10:30:00
```

Note: "flag" and "username" columns only appear if `flag_option` or `username` are provided on the first call to `flag()`.

Sources: [gradio/flagging.py:197-346](), [test/test_flagging.py:14-48]()

### ChatCSVLogger

`ChatCSVLogger` is a specialized implementation for chat interfaces that logs conversation history along with like/dislike reactions.

**Behavior:**
- Designed for use with `gr.Chatbot` component
- Logs entire conversation history as JSON
- Captures like/dislike reactions via `LikeData`
- Creates `log.csv` with fixed column structure

**Setup:**
Unlike other loggers, `ChatCSVLogger` only requires a `flagging_dir` parameter (no components list).

**Parameters to `flag()`:**
- `like_data: LikeData` - Contains the liked status and message index
- `messages: list` - The full conversation history

**CSV Format:**
```
conversation,index,value,flag,timestamp
"[{...}, {...}]",0,Like,2024-01-15 10:30:00
"[{...}, {...}]",1,Dislike,2024-01-15 10:31:00
```

Where:
- `conversation`: JSON-serialized message list
- `index`: Index of the message that was liked/disliked
- `value`: Not used (kept for consistency)
- `flag`: "Like", "Dislike", or custom value
- `timestamp`: When the reaction occurred

Sources: [gradio/flagging.py:348-390]()

## Integration with Interface

### FlagMethod Class

The `FlagMethod` class wraps a `FlaggingCallback` to provide visual feedback and request handling when users click the flag button.

```mermaid
sequenceDiagram
    participant User
    participant FlagButton as "Flag Button"
    participant FlagMethod as "FlagMethod.__call__()"
    participant Callback as "FlaggingCallback.flag()"
    participant CSV as "CSV File"
    
    User->>FlagButton: Click flag button
    FlagButton->>FlagMethod: Call with request + flag_data
    
    FlagMethod->>FlagMethod: Extract username from request
    FlagMethod->>Callback: flag(flag_data, flag_option, username)
    
    Callback->>CSV: Write flagged data
    CSV-->>Callback: Row count
    Callback-->>FlagMethod: Row count
    
    alt visual_feedback = True
        FlagMethod->>FlagMethod: time.sleep(0.8)
        FlagMethod->>FlagButton: Update button state
        FlagButton-->>User: Show success feedback
    end
```

**Diagram 3: FlagMethod Execution Flow**

This diagram shows how `FlagMethod` handles a flag button click, extracting user information from the request and providing visual feedback.

**FlagMethod Components:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `flagging_callback` | `FlaggingCallback` | The callback instance that performs the actual flagging |
| `label` | `str` | Button label (e.g., "Flag", "Flag as inappropriate") |
| `value` | `str \| None` | Category value to pass to `flag()` (from `flagging_options`) |
| `visual_feedback` | `bool` | Whether to show button state changes |
| `__name__` | `str` | Always set to "Flag" |

**Visual Feedback Behavior:**
When `visual_feedback=True`, `FlagMethod`:
1. Shows error message if flagging fails
2. Sleeps for 0.8 seconds to allow user to observe button change
3. Calls `reset()` to restore button to original state

Sources: [gradio/flagging.py:392-427]()

### Flagging Modes

The `Interface` class supports three flagging modes via the `flagging_mode` parameter:

| Mode | Description | Flag Button Behavior |
|------|-------------|---------------------|
| `"manual"` | User must click flag button to save data | Button visible, requires explicit click |
| `"auto"` | Data automatically flagged on every submission | No button shown, flags automatically |
| `"never"` | Flagging disabled completely | No button, no flagging callback setup |

Sources: [test/test_flagging.py:86-98]()

### Flagging Options

The `flagging_options` parameter in `Interface` allows multiple flag categories:

**Input Formats:**
1. `None` - Single "Flag" button with no category
2. `["option1", "option2"]` - Creates "Flag as option1", "Flag as option2" buttons
3. `[("Label 1", "value1"), ("Label 2", "value2")]` - Custom labels with specific values

**Processing:**
The options are converted to tuples of `(label, value)` pairs:
- `None` → `[("Flag", None)]`
- `["yes", "no"]` → `[("Flag as yes", "yes"), ("Flag as no", "no")]`
- Custom tuples remain unchanged

Each option creates a separate `FlagMethod` instance with its specific `value`.

Sources: [test/test_flagging.py:100-110]()

## Component Integration

### Component.flag() Method

Each Gradio component implements a `flag()` method that handles component-specific data serialization for flagging. This method is called by the flagging callback for each component's data.

**Method Signature:**
```python
def flag(self, sample: Any, flag_dir: Path | str) -> Any:
    """
    Parameters:
        sample: The component's output value to be flagged
        flag_dir: Directory where component-specific files should be saved
    
    Returns:
        Serialized data suitable for CSV writing (typically str)
    """
```

**Common Patterns:**

1. **Text Components**: Return the value directly
2. **File Components**: Save file to `flag_dir` and return the file path
3. **Complex Components**: Serialize to JSON or create structured representation

**File Management:**
When components save files (images, audio, etc.), they:
1. Create subdirectories in `flag_dir` based on component label
2. Use `client_utils.strip_invalid_filename_characters()` to sanitize directory names
3. Return the saved file path for CSV recording

Sources: [gradio/flagging.py:95-107](), [gradio/flagging.py:163-181](), [gradio/flagging.py:309-328]()

## Complete Flagging Flow

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Interface/Blocks"
    participant FlagMethod
    participant Callback as "FlaggingCallback"
    participant Component1 as "Component 1"
    participant Component2 as "Component 2"
    participant FileSystem as "File System"
    
    Note over Interface: During launch()
    Interface->>Callback: setup(components, flagging_dir)
    Callback->>FileSystem: Create flagging_dir
    
    Note over User,FileSystem: During runtime
    User->>Interface: Submit inputs, get outputs
    User->>FlagMethod: Click "Flag" button
    
    FlagMethod->>FlagMethod: Extract username from gr.Request
    FlagMethod->>Callback: flag(flag_data, flag_option, username)
    
    loop For each component
        Callback->>Component1: component.flag(sample, save_dir)
        Component1->>FileSystem: Save files if needed
        FileSystem-->>Component1: File path
        Component1-->>Callback: Serialized data
    end
    
    Callback->>Callback: Build CSV row
    Callback->>FileSystem: Append to CSV file
    Callback->>FileSystem: Count total rows
    FileSystem-->>Callback: Row count
    
    Callback-->>FlagMethod: Row count
    
    alt visual_feedback enabled
        FlagMethod->>FlagMethod: sleep(0.8)
        FlagMethod->>Interface: Update button state
    end
    
    FlagMethod-->>User: Visual confirmation
```

**Diagram 4: Complete Flagging Data Flow**

This sequence diagram shows the complete flow from interface launch to flag button click, including component serialization and file operations.

Sources: [gradio/flagging.py:1-427]()

## File Management and Storage

### Directory Structure

The flagging system creates the following directory structure:

```
flagging_dir/
├── dataset1.csv              # CSVLogger: Main dataset file
├── dataset2.csv              # CSVLogger: Created when headers change
├── log.csv                   # SimpleCSVLogger/ClassicCSVLogger/ChatCSVLogger
└── component_0/              # Component-specific files
    ├── image_001.png
    ├── image_002.png
    └── audio_001.wav
```

**Directory Creation:**
- Flagging directory created during `setup()` via `os.makedirs(flagging_dir, exist_ok=True)`
- Component subdirectories created as needed during `flag()` calls
- Directory names sanitized using `client_utils.strip_invalid_filename_characters()`

### CSV File Format Details

**SimpleCSVLogger (log.csv):**
```csv
value1,value2,value3
value4,value5,value6
```
- No header row
- Number of columns matches number of components

**ClassicCSVLogger (log.csv):**
```csv
component 0,component 1,component 2,flag,username,timestamp
value1,value2,value3,inappropriate,user123,2024-01-15 10:30:00.123456
value4,value5,value6,,user456,2024-01-15 10:31:00.789012
```
- Header always includes all columns
- Empty strings for missing optional values

**CSVLogger (dataset*.csv):**
```csv
Input Text,Output Image,timestamp
"Hello world",/path/to/image.png,2024-01-15 10:30:00.123456
"Another input",/path/to/image2.png,2024-01-15 10:31:00.789012
```
Or with optional columns:
```csv
Input Text,Output Image,flag,username,timestamp
"Hello",/path/to/image.png,spam,user1,2024-01-15 10:30:00.123456
```
- Headers derived from component labels
- Optional "flag" and "username" columns added only if used
- Always includes "timestamp" column

**ChatCSVLogger (log.csv):**
```csv
conversation,index,value,flag,timestamp
"[{""role"":""user"",""content"":""Hi""},{""role"":""assistant"",""content"":""Hello""}]",1,,Like,2024-01-15 10:30:00.123456
```
- Fixed column structure
- Conversation serialized as JSON string

### Data Sanitization

The system applies sanitization to ensure CSV compatibility:

**Via `utils.sanitize_list_for_csv()`:**
- Converts all values to strings
- Handles special CSV characters
- Ensures proper escaping

**Via `utils.simplify_file_data_in_str()`** (when `simplify_file_data=True`):
- Simplifies file path representations
- Makes CSV more readable
- Applied by `ClassicCSVLogger` and `CSVLogger`

Sources: [gradio/flagging.py:109-115](), [gradio/flagging.py:186-194](), [gradio/flagging.py:336-344](), [gradio/flagging.py:384-389]()

## Thread Safety and Concurrency

### CSVLogger Concurrency Protection

`CSVLogger` is the only built-in implementation that provides thread-safe operation:

**Mechanism:**
- Uses `multiprocessing.Lock` initialized in `__init__`
- Lock acquired before writing to CSV file
- Lock released after counting rows
- Protects against race conditions in multi-worker or concurrent environments

**Protected Section:**
```python
with self.lock:
    with open(self.dataset_filepath, "a", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(utils.sanitize_list_for_csv(csv_data))
    with open(self.dataset_filepath, encoding="utf-8") as csvfile:
        line_count = len(list(csv.reader(csvfile))) - 1
```

**Limitations:**
- `SimpleCSVLogger` and `ClassicCSVLogger` do not use locking
- In concurrent environments, these may experience race conditions
- `CSVLogger` is recommended for production deployments with multiple workers

Sources: [gradio/flagging.py:230](), [gradio/flagging.py:336-344]()

## Custom FlaggingCallback Implementation

To create a custom flagging implementation, subclass `FlaggingCallback` and implement the required methods:

**Minimal Example Structure:**
```python
class CustomLogger(FlaggingCallback):
    def setup(self, components: Sequence[Component], flagging_dir: str):
        # Initialize your storage system
        # Store references to components and flagging_dir
        pass
    
    def flag(
        self,
        flag_data: list[Any],
        flag_option: str | None = None,
        username: str | None = None,
    ) -> int:
        # Process and store the flagged data
        # Return the total count of flagged samples
        return count
```

**Key Considerations:**
1. **setup()** is called once during interface launch - initialize resources here
2. **flag()** is called on each flag event - must be efficient
3. Return value should be the total count of flagged samples (useful for UI feedback)
4. Consider thread safety if supporting concurrent deployments
5. Use `component.flag()` method to serialize component-specific data
6. Handle file uploads by saving to appropriate subdirectories

Sources: [gradio/flagging.py:26-61]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [client/python/scripts/test.sh](client/python/scripts/test.sh)
- [client/python/test/requirements.txt](client/python/test/requirements.txt)
- [demo/theme_new_step_3/run.ipynb](demo/theme_new_step_3/run.ipynb)
- [demo/theme_new_step_3/run.py](demo/theme_new_step_3/run.py)
- [demo/theme_soft/run.ipynb](demo/theme_soft/run.ipynb)
- [demo/theme_soft/run.py](demo/theme_soft/run.py)
- [gradio/cli/commands/components/files/tsconfig.json](gradio/cli/commands/components/files/tsconfig.json)
- [js/README.md](js/README.md)
- [js/dataframe/shared/EmptyRowButton.svelte](js/dataframe/shared/EmptyRowButton.svelte)
- [js/dataframe/shared/RowNumber.svelte](js/dataframe/shared/RowNumber.svelte)
- [js/preview/src/_deepmerge_internal.ts](js/preview/src/_deepmerge_internal.ts)
- [js/spa/test/dataframe_colorful.spec.ts](js/spa/test/dataframe_colorful.spec.ts)
- [scripts/build_frontend.sh](scripts/build_frontend.sh)
- [scripts/create_test_requirements.sh](scripts/create_test_requirements.sh)
- [scripts/format_backend.sh](scripts/format_backend.sh)
- [scripts/format_frontend.sh](scripts/format_frontend.sh)
- [scripts/helpers.sh](scripts/helpers.sh)
- [scripts/install_gradio.sh](scripts/install_gradio.sh)
- [scripts/install_test_requirements.sh](scripts/install_test_requirements.sh)
- [scripts/lint_backend.sh](scripts/lint_backend.sh)
- [scripts/run_backend_tests.sh](scripts/run_backend_tests.sh)
- [scripts/run_frontend.sh](scripts/run_frontend.sh)
- [test/requirements.in](test/requirements.in)
- [test/requirements.txt](test/requirements.txt)

</details>



This page provides an overview of Gradio's testing and development systems, including the testing frameworks, development tools, and quality assurance processes that ensure code reliability and maintainability.

**For detailed testing setup and execution instructions, see [Testing Infrastructure](#8.1).**  
**For contribution guidelines and development workflows, see [Contributing to Gradio](#8.2).**

## System Architecture Overview

### Testing and Development System Components

The Gradio testing and development infrastructure consists of multiple interconnected systems that work together to ensure code quality and facilitate contributions.

**Testing System Architecture**

```mermaid
graph TB
    subgraph "Python Backend Testing"
        pytest["pytest<br/>(test/requirements.txt)"]
        pytest_asyncio["pytest-asyncio<br/>(async tests)"]
        pytest_xdist["pytest-xdist<br/>(parallel execution)"]
        ruff["ruff<br/>(linting/formatting)"]
    end
    
    subgraph "JavaScript Frontend Testing"
        vitest["vitest<br/>(unit tests)"]
        playwright["playwright<br/>(E2E tests)"]
        storybook["storybook<br/>(component stories)"]
        chromatic["chromatic<br/>(visual regression)"]
    end
    
    subgraph "Quality Assurance Scripts"
        run_backend_tests["scripts/run_backend_tests.sh"]
        format_backend["scripts/format_backend.sh"]
        format_frontend["scripts/format_frontend.sh"]
        lint_backend["scripts/lint_backend.sh"]
    end
    
    subgraph "CI/CD Automation"
        github_actions["GitHub Actions"]
        test_python_workflow[".github/workflows/test-python.yml"]
        test_js_workflow[".github/workflows/tests-js.yml"]
        test_functional_workflow[".github/workflows/test-functional.yml"]
    end
    
    subgraph "Development Tools"
        install_gradio["scripts/install_gradio.sh"]
        install_test_reqs["scripts/install_test_requirements.sh"]
        run_frontend["scripts/run_frontend.sh"]
        build_frontend["scripts/build_frontend.sh"]
    end
    
    pytest --> run_backend_tests
    ruff --> format_backend
    ruff --> lint_backend
    vitest --> test_js_workflow
    playwright --> test_functional_workflow
    
    run_backend_tests --> test_python_workflow
    format_backend --> test_python_workflow
    format_frontend --> test_js_workflow
    
    install_gradio --> Development
    install_test_reqs --> Development
    run_frontend --> Development
    
    github_actions --> test_python_workflow
    github_actions --> test_js_workflow
    github_actions --> test_functional_workflow
```

Sources: [test/requirements.txt:242-255](), [scripts/run_backend_tests.sh:1-7](), [scripts/format_backend.sh:1-9](), [scripts/format_frontend.sh:1-12](), [scripts/lint_backend.sh:1-7](), [scripts/install_gradio.sh:1-13](), [scripts/install_test_requirements.sh:1-13](), [scripts/run_frontend.sh:1-11](), [scripts/build_frontend.sh:1-13]()

## Testing Framework Overview

Gradio uses a multi-layered testing approach that covers both backend Python code and frontend JavaScript components.

### Backend Testing: pytest Ecosystem

The Python backend uses `pytest` as the core testing framework with specialized plugins for different testing scenarios.

**pytest Configuration and Plugins**

```mermaid
graph LR
    subgraph "pytest Core"
        pytest["pytest==8.3.4"]
    end
    
    subgraph "Test Execution Plugins"
        pytest_asyncio["pytest-asyncio==0.25.3<br/>(async test support)"]
        pytest_xdist["pytest-xdist==3.6.1<br/>(parallel execution)"]
        pytest_rerunfailures["pytest-rerunfailures==15.0<br/>(flaky test handling)"]
    end
    
    subgraph "Quality Plugins"
        pytest_cov["pytest-cov==6.0.0<br/>(coverage reporting)"]
        coverage["coverage==7.6.10<br/>(coverage.xml)"]
    end
    
    subgraph "Test Utilities"
        hypothesis["hypothesis==6.124.7<br/>(property-based testing)"]
        respx["respx==0.22.0<br/>(HTTP mocking)"]
    end
    
    pytest --> pytest_asyncio
    pytest --> pytest_xdist
    pytest --> pytest_rerunfailures
    pytest --> pytest_cov
    pytest_cov --> coverage
    pytest --> hypothesis
    pytest --> respx
```

| Plugin | Purpose | Key Files |
|--------|---------|-----------|
| `pytest` | Core test framework | `test/*.py` |
| `pytest-asyncio` | Async/await test support | Tests with async functions |
| `pytest-xdist` | Parallel test execution | Invoked with `-n auto` flag |
| `pytest-cov` | Coverage measurement | Generates `coverage.xml` |
| `hypothesis` | Property-based testing | `.hypothesis/` cache |

Sources: [test/requirements.txt:242-255](), [test/requirements.txt:116-117](), [test/requirements.txt:44-47](), [test/requirements.txt:284-285]()

### Frontend Testing: JavaScript Tools

The frontend uses modern JavaScript testing tools integrated with the pnpm monorepo structure.

**Frontend Testing Stack**

```mermaid
graph TB
    subgraph "Unit Testing"
        vitest["vitest<br/>(*.test.ts files)"]
    end
    
    subgraph "E2E Testing"
        playwright["playwright<br/>(js/spa/test/*.spec.ts)"]
        playwright_browsers["chromium + firefox<br/>(installed browsers)"]
    end
    
    subgraph "Visual Testing"
        storybook["storybook<br/>(*.stories.svelte)"]
        chromatic["chromatic<br/>(visual regression)"]
    end
    
    subgraph "Code Quality"
        prettier["prettier<br/>(pnpm format:write)"]
        typescript["TypeScript<br/>(pnpm ts:check)"]
    end
    
    vitest --> UnitTests["Component unit tests"]
    playwright --> playwright_browsers
    playwright_browsers --> E2ETests["Browser automation tests"]
    storybook --> ComponentStories["Component documentation"]
    storybook --> chromatic
    prettier --> FormattingCheck["Code formatting"]
    typescript --> TypeCheck["Type checking"]
```

| Tool | File Pattern | Purpose |
|------|--------------|---------|
| `vitest` | `*.test.ts` | Unit testing JavaScript components |
| `playwright` | `*.spec.ts` | End-to-end browser testing |
| `storybook` | `*.stories.svelte` | Component stories and visual testing |
| `prettier` | All JS/TS/Svelte | Code formatting |
| `TypeScript` | All TS files | Static type checking |

Sources: [CONTRIBUTING.md:251-256](), [CONTRIBUTING.md:258-286](), [CONTRIBUTING.md:287-292](), [js/README.md:59-99]()

## Development Scripts and Automation

Gradio provides shell scripts in the `scripts/` directory to automate common development and testing tasks. These scripts are the primary interface for developers working on the codebase.

### Core Development Scripts

**Installation and Setup Scripts**

```mermaid
graph LR
    subgraph "Installation Scripts"
        install_gradio["scripts/install_gradio.sh"]
        install_test_reqs["scripts/install_test_requirements.sh"]
    end
    
    subgraph "Actions"
        pip_install_e["pip install -e ."]
        pip_install_client["pip install -e client/python"]
        pip_install_test_reqs["pip install -r test/requirements.txt"]
    end
    
    subgraph "Dependencies"
        helpers["scripts/helpers.sh<br/>(pip_required, pnpm_required)"]
    end
    
    install_gradio --> pip_install_e
    install_gradio --> pip_install_client
    install_test_reqs --> pip_install_test_reqs
    
    install_gradio --> helpers
    install_test_reqs --> helpers
```

| Script | Purpose | Key Dependencies |
|--------|---------|------------------|
| `scripts/install_gradio.sh` | Install Gradio in editable mode | `pip` |
| `scripts/install_test_requirements.sh` | Install test dependencies | `pip`, `test/requirements.txt` |
| `scripts/run_frontend.sh` | Start frontend dev server | `pnpm` |
| `scripts/build_frontend.sh` | Build frontend for production | `pnpm` |

Sources: [scripts/install_gradio.sh:1-13](), [scripts/install_test_requirements.sh:1-13](), [scripts/run_frontend.sh:1-11](), [scripts/build_frontend.sh:1-13](), [scripts/helpers.sh:1-90]()

### Code Quality Scripts

**Formatting and Linting Automation**

```mermaid
graph TB
    subgraph "Backend Quality"
        format_backend["scripts/format_backend.sh"]
        lint_backend["scripts/lint_backend.sh"]
    end
    
    subgraph "Frontend Quality"
        format_frontend["scripts/format_frontend.sh"]
    end
    
    subgraph "Tools"
        ruff_check["ruff check --fix"]
        ruff_format["ruff format"]
        type_check["type_check_backend.sh"]
        prettier["pnpm format:write"]
        ts_check["pnpm ts:check"]
    end
    
    format_backend --> ruff_check
    format_backend --> ruff_format
    format_backend --> type_check
    
    lint_backend --> ruff_check
    lint_backend --> ruff_format
    
    format_frontend --> prettier
    format_frontend --> ts_check
```

| Script | Commands | Target Files |
|--------|----------|--------------|
| `scripts/format_backend.sh` | `ruff check --fix`, `ruff format` | `gradio/`, `test/`, `client/` |
| `scripts/lint_backend.sh` | `ruff check`, `ruff format --check` | `gradio/`, `test/`, `client/` |
| `scripts/format_frontend.sh` | `pnpm format:write`, `pnpm ts:check` | `js/**/*.ts`, `js/**/*.svelte` |

Sources: [scripts/format_backend.sh:1-9](), [scripts/lint_backend.sh:1-7](), [scripts/format_frontend.sh:1-12]()

## Test Execution Workflow

The test execution workflow spans local development and continuous integration environments.

### Local Test Execution

**Backend Testing Workflow**

```mermaid
graph LR
    subgraph "Developer Actions"
        CodeChange["Code Change"]
        RunTests["Run Tests Locally"]
    end
    
    subgraph "Test Execution"
        run_backend_tests["scripts/run_backend_tests.sh"]
        pytest_command["python -m pytest test -m 'not flaky'"]
    end
    
    subgraph "Test Types"
        UnitTests["Unit Tests<br/>(test/*.py)"]
        IntegrationTests["Integration Tests<br/>(demo apps)"]
        ClientTests["Client Tests<br/>(client/python/test/)"]
    end
    
    CodeChange --> RunTests
    RunTests --> run_backend_tests
    run_backend_tests --> pytest_command
    pytest_command --> UnitTests
    pytest_command --> IntegrationTests
    pytest_command --> ClientTests
```

Sources: [scripts/run_backend_tests.sh:1-7](), [CONTRIBUTING.md:224-250]()

**Frontend Testing Workflow**

```mermaid
graph LR
    subgraph "Developer Actions"
        JSCodeChange["JS/Svelte Change"]
        RunJSTests["Run Frontend Tests"]
    end
    
    subgraph "Test Commands"
        pnpm_test["pnpm test"]
        pnpm_test_browser["pnpm test:browser"]
        pnpm_storybook["pnpm storybook"]
    end
    
    subgraph "Test Types"
        UnitTests["Unit Tests<br/>(*.test.ts)"]
        BrowserTests["Browser Tests<br/>(*.spec.ts)"]
        VisualTests["Visual Tests<br/>(*.stories.svelte)"]
    end
    
    JSCodeChange --> RunJSTests
    RunJSTests --> pnpm_test
    RunJSTests --> pnpm_test_browser
    RunJSTests --> pnpm_storybook
    
    pnpm_test --> UnitTests
    pnpm_test_browser --> BrowserTests
    pnpm_storybook --> VisualTests
```

Sources: [CONTRIBUTING.md:251-292](), [js/README.md:89-110]()

## Test Dependencies and Requirements Management

Gradio maintains separate dependency specifications for production code and testing infrastructure.

### Test Requirements Structure

**Dependency Management System**

```mermaid
graph TB
    subgraph "Requirement Files"
        requirements_in["test/requirements.in<br/>(high-level specs)"]
        requirements_txt["test/requirements.txt<br/>(pinned versions)"]
        client_requirements["client/python/test/requirements.txt"]
    end
    
    subgraph "Compilation Process"
        create_test_requirements["scripts/create_test_requirements.sh"]
        uv_pip_compile["uv pip compile"]
    end
    
    subgraph "Installation Process"
        install_test_requirements["scripts/install_test_requirements.sh"]
        pip_install["pip install -r"]
    end
    
    requirements_in --> create_test_requirements
    create_test_requirements --> uv_pip_compile
    uv_pip_compile --> requirements_txt
    
    requirements_txt --> install_test_requirements
    install_test_requirements --> pip_install
```

| File | Purpose | Update Frequency |
|------|---------|------------------|
| `test/requirements.in` | High-level dependencies | When adding new test dependencies |
| `test/requirements.txt` | Compiled, pinned versions | Generated from `.in` file |
| `client/python/test/requirements.txt` | Client-specific test deps | Managed separately |

Sources: [test/requirements.in:1-32](), [test/requirements.txt:1-386](), [scripts/create_test_requirements.sh:1-12](), [scripts/install_test_requirements.sh:1-13]()

### Core Test Dependencies

**Backend Testing Dependencies**

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| **Core Testing** | `pytest==8.3.4` | Primary test framework |
| **Async Support** | `pytest-asyncio==0.25.3` | Async test execution |
| **Parallel Execution** | `pytest-xdist==3.6.1` | Distributed testing |
| **Coverage** | `coverage==7.6.10`, `pytest-cov==6.0.0` | Code coverage measurement |
| **Property Testing** | `hypothesis==6.124.7` | Property-based testing |
| **HTTP Mocking** | `respx==0.22.0` | Mock HTTP requests |
| **Code Quality** | `ruff==0.12.9` | Linting and formatting |

Sources: [test/requirements.txt:242-255](), [test/requirements.txt:44-47](), [test/requirements.txt:116-117](), [test/requirements.txt:284-285](), [test/requirements.txt:292-294]()

**Testing Support Libraries**

| Category | Packages | Purpose |
|----------|----------|---------|
| **ML Testing** | `torch==2.6.0`, `transformers==4.48.1`, `diffusers==0.32.2` | Model integration testing |
| **Data Testing** | `pandas==2.2.3`, `polars==1.31.0`, `altair==5.5.0` | DataFrame and chart testing |
| **Media Testing** | `Pillow==11.1.0`, `pydub==0.25.1`, `scikit-image==0.25.1` | Image and audio testing |
| **Web Testing** | `fastapi==0.115.7`, `httpx==0.28.1`, `uvicorn==0.34.0` | API endpoint testing |
| **Cloud Testing** | `boto3==1.36.8` | AWS integration testing |

Sources: [test/requirements.txt:337-349](), [test/requirements.txt:200-218](), [test/requirements.txt:68-71](), [test/requirements.txt:23-24]()

## Test Artifact Management

Gradio generates various artifacts during testing that are managed through `.gitignore` patterns to keep the repository clean.

### Ignored Test Artifacts

**Test Artifact Exclusion Patterns**

```mermaid
graph TB
    subgraph "Coverage Artifacts"
        coverage_file[".coverage"]
        coverage_xml["coverage.xml"]
        test_txt["test.txt"]
    end
    
    subgraph "Visual Test Artifacts"
        snapshots["**/snapshots/**/*.png"]
        playwright_report["playwright-report/"]
        test_results["test-results"]
    end
    
    subgraph "Testing Cache"
        hypothesis_dir[".hypothesis"]
    end
    
    subgraph "gitignore"[".gitignore Configuration"]
        patterns["Exclusion Patterns"]
    end
    
    patterns --> coverage_file
    patterns --> coverage_xml
    patterns --> test_txt
    patterns --> snapshots
    patterns --> playwright_report
    patterns --> test_results
    patterns --> hypothesis_dir
```

| Artifact Type | Pattern | Purpose |
|---------------|---------|---------|
| **Coverage Data** | `.coverage`, `coverage.xml` | Test coverage reports |
| **Test Output** | `test.txt` | Test execution logs |
| **Visual Snapshots** | `**/snapshots/**/*.png` | Playwright screenshot comparisons |
| **Test Reports** | `playwright-report/`, `test-results` | E2E test results |
| **Property Test Cache** | `.hypothesis` | Hypothesis test database |

Sources: [.gitignore:38-46]()

## Development Environment Options

Gradio supports multiple development environment configurations to accommodate different workflows and platforms.

### Local Development Setup

Developers can set up Gradio locally using the provided installation scripts. The basic workflow requires:

1. **Python 3.10+** for backend development
2. **Node.js v16.14+** and **pnpm 9.x** for frontend development
3. Running `scripts/install_gradio.sh` to install dependencies
4. Running `scripts/install_test_requirements.sh` for test dependencies

See [Contributing to Gradio](#8.2) for detailed setup instructions.

Sources: [CONTRIBUTING.md:8-12](), [CONTRIBUTING.md:35-105]()

### Dev Container Configuration

Gradio provides a complete dev container configuration for containerized development environments.

**Dev Container Setup**

```mermaid
graph TB
    subgraph "Dev Container Configuration"
        devcontainer_json[".devcontainer/devcontainer.json"]
    end
    
    subgraph "Base Image"
        python_image["mcr.microsoft.com/devcontainers/python:1-3.10"]
    end
    
    subgraph "Features"
        git_feature["Git"]
        node_feature["Node.js + pnpm 9"]
        ffmpeg_feature["FFmpeg"]
    end
    
    subgraph "VS Code Extensions"
        python_ext["Python extensions"]
        prettier_ext["Prettier"]
        svelte_ext["Svelte"]
    end
    
    subgraph "Port Forwarding"
        gradio_port["7860 (Gradio)"]
        dev_port["9876 (Frontend Dev)"]
    end
    
    subgraph "Post-Create Commands"
        install_scripts["Install scripts execution"]
        build_frontend["Frontend build"]
    end
    
    devcontainer_json --> python_image
    devcontainer_json --> git_feature
    devcontainer_json --> node_feature
    devcontainer_json --> ffmpeg_feature
    devcontainer_json --> python_ext
    devcontainer_json --> prettier_ext
    devcontainer_json --> svelte_ext
    devcontainer_json --> gradio_port
    devcontainer_json --> dev_port
    devcontainer_json --> install_scripts
    install_scripts --> build_frontend
```

| Configuration | Value | Purpose |
|---------------|-------|---------|
| **Base Image** | `python:1-3.10` | Python 3.10 development environment |
| **Node Version** | `pnpm 9` | Frontend package management |
| **Gradio Port** | `7860` | Backend application |
| **Dev Port** | `9876` | Frontend dev server |
| **CPU** | `4` | Minimum CPU cores |
| **Memory** | `8gb` | Minimum memory |

Sources: [.devcontainer/devcontainer.json:1-44](), [CONTRIBUTING.md:131-150]()

## Code Quality Tools

Gradio uses `ruff` as its primary code quality tool for both linting and formatting Python code.

### Ruff Integration

**Ruff Usage in Scripts**

```mermaid
graph LR
    subgraph "Ruff Commands"
        ruff_check["ruff check<br/>(linting)"]
        ruff_check_fix["ruff check --fix<br/>(auto-fix)"]
        ruff_format["ruff format<br/>(formatting)"]
        ruff_format_check["ruff format --check<br/>(format validation)"]
    end
    
    subgraph "Script Integration"
        format_backend["scripts/format_backend.sh"]
        lint_backend["scripts/lint_backend.sh"]
    end
    
    subgraph "Target Directories"
        gradio_dir["gradio/"]
        test_dir["test/"]
        client_dir["client/"]
    end
    
    format_backend --> ruff_check_fix
    format_backend --> ruff_format
    lint_backend --> ruff_check
    lint_backend --> ruff_format_check
    
    ruff_check_fix --> gradio_dir
    ruff_check_fix --> test_dir
    ruff_check_fix --> client_dir
    ruff_format --> gradio_dir
    ruff_format --> test_dir
    ruff_format --> client_dir
```

| Script | Commands | Purpose |
|--------|----------|---------|
| `scripts/format_backend.sh` | `ruff check --fix`, `ruff format` | Auto-fix and format code |
| `scripts/lint_backend.sh` | `ruff check`, `ruff format --check` | Validate code quality |

Sources: [scripts/format_backend.sh:1-9](), [scripts/lint_backend.sh:1-7](), [test/requirements.txt:292-294]()

### Frontend Code Quality

Frontend code quality is maintained through `prettier` for formatting and TypeScript for type checking.

**Frontend Quality Tools**

```mermaid
graph LR
    subgraph "Frontend Tools"
        prettier["prettier"]
        typescript["TypeScript"]
    end
    
    subgraph "Commands"
        format_write["pnpm format:write"]
        format_check["pnpm format:check"]
        ts_check["pnpm ts:check"]
    end
    
    subgraph "Script"
        format_frontend["scripts/format_frontend.sh"]
    end
    
    format_frontend --> format_write
    format_frontend --> ts_check
    format_write --> prettier
    ts_check --> typescript
```

Sources: [scripts/format_frontend.sh:1-12](), [js/README.md:63-87]()

## Pull Request and CI Workflow

The testing infrastructure integrates with GitHub Actions to provide automated quality checks on all pull requests.

### PR Submission Process

**Pull Request Workflow**

```mermaid
graph TB
    subgraph "Developer Actions"
        MakeChanges["Make Code Changes"]
        FormatCode["Format Code Locally"]
        RunLocalTests["Run Local Tests"]
        SubmitPR["Submit Pull Request"]
    end
    
    subgraph "Formatting Scripts"
        format_backend["scripts/format_backend.sh"]
        format_frontend["scripts/format_frontend.sh"]
    end
    
    subgraph "CI Checks"
        BackendTests["Backend Tests<br/>(pytest)"]
        FrontendTests["Frontend Tests<br/>(vitest)"]
        BrowserTests["Browser Tests<br/>(playwright)"]
        LintChecks["Lint Checks<br/>(ruff)"]
    end
    
    subgraph "Review Process"
        InitialReview["Initial Review Request"]
        MaintainerReview["Maintainer Review"]
        Merge["Merge to main"]
    end
    
    MakeChanges --> FormatCode
    FormatCode --> format_backend
    FormatCode --> format_frontend
    format_backend --> RunLocalTests
    format_frontend --> RunLocalTests
    RunLocalTests --> SubmitPR
    
    SubmitPR --> BackendTests
    SubmitPR --> FrontendTests
    SubmitPR --> BrowserTests
    SubmitPR --> LintChecks
    
    BackendTests --> InitialReview
    FrontendTests --> InitialReview
    BrowserTests --> InitialReview
    LintChecks --> InitialReview
    InitialReview --> MaintainerReview
    MaintainerReview --> Merge
```

Sources: [CONTRIBUTING.md:382-413](), [.github/PULL_REQUEST_TEMPLATE.md:1-26]()

### PR Requirements

Before submitting a pull request, developers should:

1. **Format Code**: Run `scripts/format_backend.sh` and `scripts/format_frontend.sh`
2. **Run Tests**: Execute `scripts/run_backend_tests.sh` locally
3. **Target an Issue**: PRs should address an existing GitHub issue
4. **Request Review**: Tag a maintainer and request initial review
5. **Pass CI Checks**: All automated checks must pass

Sources: [CONTRIBUTING.md:382-413](), [.github/PULL_REQUEST_TEMPLATE.md:14-25]()

## Development Workflow Integration

Testing is integrated into the development workflow through various scripts and processes:

```mermaid
flowchart LR
    subgraph "Development Workflow"
        CodeChanges["Code Changes"]
        LocalTests["Local Tests"]
        Formatting["Code Formatting"]
        PRSubmission["PR Submission"]
        CITests["CI Tests"]
        CodeReview["Code Review"]
        Merge["Merge"]
    end

    CodeChanges --> Formatting
    Formatting --> LocalTests
    LocalTests --> PRSubmission
    PRSubmission --> CITests
    CITests --> CodeReview
    CodeReview --> Merge
```

The typical workflow includes:

1. Making code changes
2. Running formatting: `scripts/format_backend.sh` and `scripts/format_frontend.sh`
3. Running local tests
4. Submitting a pull request
5. Automated CI tests run
6. Code review
7. Merging changes

This integrated approach ensures that code quality is maintained throughout the development process.

Sources: [scripts/format_backend.sh:1-9](), [scripts/format_frontend.sh:1-12](), [scripts/install_gradio.sh:1-13]()

## Best Practices for Testing

When contributing to Gradio, follow these testing best practices:

1. **Write tests for new features**: All new functionality should have corresponding tests
2. **Update golden masters when needed**: If your changes intentionally modify output, update the golden master references
3. **Test edge cases**: Consider boundary conditions and error scenarios
4. **Use appropriate test types**: Choose unit tests for isolated functionality and integration tests for component interactions
5. **Maintain test independence**: Tests should not depend on the state from other tests
6. **Keep tests fast**: Optimize tests to run quickly to facilitate rapid development

Following these practices helps maintain the quality and reliability of the Gradio codebase.

Sources: [test/requirements.txt:1-382](), [scripts/format_backend.sh:1-9]()

## Conclusion

Gradio's comprehensive testing infrastructure ensures the reliability and quality of both the Python backend and JavaScript frontend components. By combining various testing methodologies, automated quality tools, and continuous integration, the project maintains high standards while enabling rapid development.

For information about contributing to Gradio, including detailed development setup instructions, see [Development and Contribution](#8).

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/changes/action.yml](.github/actions/changes/action.yml)
- [.github/actions/install-all-deps/action.yml](.github/actions/install-all-deps/action.yml)
- [.github/actions/install-frontend-deps/action.yml](.github/actions/install-frontend-deps/action.yml)
- [.github/workflows/delete-stale-spaces.yml](.github/workflows/delete-stale-spaces.yml)
- [.github/workflows/generate-changeset.yml](.github/workflows/generate-changeset.yml)
- [.github/workflows/npm-previews.yml](.github/workflows/npm-previews.yml)
- [.github/workflows/previews-build.yml](.github/workflows/previews-build.yml)
- [.github/workflows/previews-deploy.yml](.github/workflows/previews-deploy.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/storybook-build.yml](.github/workflows/storybook-build.yml)
- [.github/workflows/storybook-deploy.yml](.github/workflows/storybook-deploy.yml)
- [.github/workflows/test-functional.yml](.github/workflows/test-functional.yml)
- [.github/workflows/test-hygiene.yml](.github/workflows/test-hygiene.yml)
- [.github/workflows/test-python.yml](.github/workflows/test-python.yml)
- [.github/workflows/tests-js.yml](.github/workflows/tests-js.yml)
- [.github/workflows/trigger-changeset.yml](.github/workflows/trigger-changeset.yml)
- [.github/workflows/update-checks.yml](.github/workflows/update-checks.yml)
- [.github/workflows/website-build.yml](.github/workflows/website-build.yml)
- [.github/workflows/website-deploy.yml](.github/workflows/website-deploy.yml)
- [.github/workflows/website-docs-build.yml](.github/workflows/website-docs-build.yml)
- [.github/workflows/website-docs-deploy.yml](.github/workflows/website-docs-deploy.yml)
- [.gitignore](.gitignore)
- [client/python/test/requirements.txt](client/python/test/requirements.txt)
- [demo/theme_new_step_3/run.ipynb](demo/theme_new_step_3/run.ipynb)
- [demo/theme_new_step_3/run.py](demo/theme_new_step_3/run.py)
- [demo/theme_soft/run.ipynb](demo/theme_soft/run.ipynb)
- [demo/theme_soft/run.py](demo/theme_soft/run.py)
- [scripts/upload_website_demos.py](scripts/upload_website_demos.py)
- [test/requirements.in](test/requirements.in)
- [test/requirements.txt](test/requirements.txt)

</details>



This page documents the testing infrastructure used in the Gradio repository, focusing on how tests are organized, executed, and maintained. The testing system includes various types of tests, from unit tests to end-to-end tests, with special emphasis on visual regression testing and golden master testing.

For information about development dependencies and tools used for testing, see [Development Dependencies](#7.2).

## Overview

Gradio employs a comprehensive testing strategy across multiple test types and execution environments:

1. **pytest** - Python backend unit and integration tests
2. **vitest** - JavaScript/TypeScript unit tests  
3. **Playwright** - End-to-end functional tests with browser automation
4. **Chromatic** - Visual regression testing via Storybook
5. **pytest-xdist** - Parallel test execution
6. **pytest-asyncio** - Async test support
7. **pytest-rerunfailures** - Flaky test handling

The testing infrastructure ensures both Python backend and JavaScript frontend components work correctly across different environments, including special handling for SSR mode and flaky tests.

**Testing Infrastructure and CI Integration**
```mermaid
flowchart TB
    subgraph "Test Suites"
        PythonTests["test/**/*.py<br/>Backend tests"]
        JSTests["js/*/test/**/*.test.ts<br/>Unit tests"]
        BrowserTests["js/spa/test/**/*.spec.ts<br/>E2E tests"]
        ComponentTests["test:ct<br/>Component tests"]
    end

    subgraph "Test Runners"
        pytest["pytest -m 'not flaky'<br/>pytest -m 'flaky'"]
        vitest["vitest"]
        playwright["@playwright/test"]
    end

    subgraph "CI Workflows"
        TestPython[".github/workflows/test-python.yml"]
        TestJS[".github/workflows/tests-js.yml"]
        TestFunctional[".github/workflows/test-functional.yml"]
        StorybookBuild[".github/workflows/storybook-build.yml"]
    end

    subgraph "Test Artifacts"
        Screenshots["playwright-screenshots-SSR-*"]
        Coverage[".coverage<br/>coverage.xml"]
        TestResults["test-results/"]
    end

    PythonTests --> pytest
    JSTests --> vitest
    BrowserTests --> playwright
    ComponentTests --> playwright
    
    TestPython --> pytest
    TestJS --> vitest
    TestFunctional --> playwright
    StorybookBuild --> playwright
    
    pytest --> Coverage
    playwright --> Screenshots
    playwright --> TestResults
```

Sources: [.github/workflows/test-python.yml:1-86](), [.github/workflows/tests-js.yml:1-65](), [.github/workflows/test-functional.yml:1-93](), [test/requirements.txt:1-386](), [.gitignore:38-45]()

## Test Organization

Tests are organized by type and technology across the repository:

**Backend Tests (Python)**
- Location: `test/` directory
- Test files use standard pytest naming: `test_*.py` 
- Marked with pytest markers for categorization:
  - `@pytest.mark.flaky` - Tests with known intermittent failures
  - `@pytest.mark.serial` - Tests that must run serially (not in parallel)
  - Unmarked tests are considered stable and can run in parallel

**Frontend Unit Tests (JavaScript)**
- Location: `js/*/test/` directories within each package
- Test files: `*.test.ts` or `*.test.js`
- Runner: vitest
- Configuration per package in `vitest.config.ts`

**End-to-End Tests (Playwright)**
- Location: `js/spa/test/` for browser automation tests
- Test files: `*.spec.ts`
- Covers full application stack from UI to backend
- Runs in both SSR and non-SSR modes

**Component Tests (Playwright CT)**
- Executed via `pnpm test:ct`
- Tests individual Svelte components in isolation
- Uses Playwright's component testing framework

**Test Artifacts**
The `.gitignore` file shows ignored test artifacts:
- `.coverage` and `coverage.xml` - Python coverage reports
- `test.txt` - Test output files
- `**/snapshots/**/*.png` - Playwright screenshot snapshots
- `playwright-report/` - HTML test reports
- `.hypothesis/` - Hypothesis test data
- `test-results/` - Playwright test results

Sources: [.gitignore:38-45](), [.gitignore:86](), [.github/workflows/test-python.yml:77-85](), [.github/workflows/test-functional.yml:78-81]()

## End-to-End Testing with Playwright

Playwright provides browser automation for functional testing of the complete Gradio application stack.

### Test Execution Matrix

Functional tests run in a matrix configuration testing different rendering modes:

**Playwright Test Matrix**
```mermaid
flowchart TB
    subgraph "Test Configuration Matrix"
        SSRTrue["SSR Mode: true<br/>GRADIO_SSR_MODE=true"]
        SSRFalse["SSR Mode: false<br/>GRADIO_SSR_MODE=false"]
    end

    subgraph "Browser Projects"
        Chromium["chromium"]
        Firefox["firefox"]
    end

    subgraph "Test Execution"
        BrowserTests["pnpm test:browser<br/>js/spa/test/*.spec.ts"]
        CTTests["pnpm test:ct<br/>Component tests"]
        ReloadTests["pnpm test:browser:reload<br/>Reload mode tests"]
    end

    subgraph "Artifacts"
        Screenshots["playwright-screenshots-SSR-*"]
        ReloadScreenshots["reload-mode-playwright-screenshots-SSR-*"]
        TestResultsDir["test-results/"]
    end

    SSRTrue --> BrowserTests
    SSRFalse --> BrowserTests
    
    Chromium --> BrowserTests
    Firefox --> BrowserTests
    
    BrowserTests --> Screenshots
    CTTests --> Screenshots
    ReloadTests --> ReloadScreenshots
    
    BrowserTests --> TestResultsDir
    CTTests --> TestResultsDir
    ReloadTests --> TestResultsDir
```

The test matrix is defined in `.github/workflows/test-functional.yml`:
```yaml
strategy:
  matrix:
    ssr: [true, false]
```

Tests install browsers via `pnpm exec playwright install chromium firefox` and execute with the `GRADIO_SSR_MODE` environment variable set according to the matrix.

Sources: [.github/workflows/test-functional.yml:45-93]()

### Test File Organization

Playwright tests are located in `js/spa/test/` with `.spec.ts` extension. Each test file corresponds to a demo in the `demo/` directory, allowing the test to navigate to `localhost:${port}/${test_name}`.

Environment variables used:
- `GRADIO_E2E_TEST_PORT` - Port where test server runs
- `GRADIO_SSR_MODE` - Whether to test SSR rendering
- `CI=true` - Enables CI-specific behaviors

Test utilities for setup are provided but the specific implementation details are in internal test helper packages.

Sources: [.github/workflows/test-functional.yml:16-17](), [.github/workflows/test-functional.yml:66-70]()

## Python Testing with pytest

Gradio uses pytest as its Python testing framework with advanced features for parallel execution and flaky test handling.

### Test Execution Strategy

Python tests run in a matrix configuration:

**pytest Execution Matrix**
```mermaid
flowchart TB
    subgraph "OS Matrix"
        Ubuntu["ubuntu-latest"]
        Windows["windows-latest<br/>(conditional)"]
    end

    subgraph "Test Type Matrix"
        NotFlaky["pytest -m 'not flaky and not serial'<br/>Parallel stable tests"]
        NotFlakySerial["pytest -m 'not flaky and serial'<br/>Serial stable tests"]
        Flaky["pytest -m 'flaky and not serial'<br/>Parallel flaky tests<br/>(conditional)"]
        FlakySerial["pytest -m 'flaky and serial'<br/>Serial flaky tests<br/>(conditional)"]
    end

    subgraph "Execution"
        ParallelExec["python -m pytest -n auto"]
        SerialExec["python -m pytest"]
        Linting["scripts/lint_backend.sh"]
        TypeCheck["scripts/type_check_backend.sh"]
    end

    Ubuntu --> NotFlaky
    Ubuntu --> NotFlakySerial
    Ubuntu --> Linting
    Ubuntu --> TypeCheck
    Windows --> NotFlaky
    Windows --> NotFlakySerial
    
    NotFlaky --> ParallelExec
    Flaky --> ParallelExec
    NotFlakySerial --> SerialExec
    FlakySerial --> SerialExec
```

The test workflow excludes certain configurations using matrix exclusion:
- Windows tests only run when the PR has the `windows-tests` label
- Flaky tests only run when the PR has the `flaky-tests` label

Test execution commands from the workflow:
```bash
# Parallel tests
python -m pytest -n auto -m "${{ matrix.test-type }} and not serial"

# Serial tests (only for not flaky)
python -m pytest -m "${{ matrix.test-type }} and serial"
```

Sources: [.github/workflows/test-python.yml:39-86]()

### Test Dependencies

Test dependencies are managed in `test/requirements.in` and compiled to `test/requirements.txt`. Key testing packages:

| Package | Purpose |
|---------|---------|
| `pytest==8.3.4` | Core test framework |
| `pytest-asyncio==0.25.3` | Async test support |
| `pytest-cov==6.0.0` | Coverage reporting |
| `pytest-rerunfailures==15.0` | Retry flaky tests |
| `pytest-xdist==3.6.1` | Parallel test execution |
| `hypothesis==6.124.7` | Property-based testing |
| `respx==0.22.0` | HTTP mocking for testing |

Additional test requirements for specific scenarios:
- `boto3==1.36.8` - S3 integration tests
- `docker==7.1.0` - Container-based tests
- `torch==2.6.0` - ML model tests
- `transformers==4.48.1` - HuggingFace integration tests
- `diffusers==0.32.2` - Image generation tests
- `scikit-image==0.25.1` - Image processing tests

Sources: [test/requirements.txt:1-386](), [test/requirements.in:1-32]()

### Test Setup and Virtual Environment

Tests use `uv` for fast dependency installation:

1. Create virtual environment: `uv venv venv --python=3.10`
2. Install test requirements: `uv pip install -r test/requirements.txt --torch-backend cpu`
3. Install client test requirements: `uv pip install -r client/python/test/requirements.txt`
4. Install Gradio locally: `uv pip install -e client/python && uv pip install -e ".[oauth, mcp]"`

The venv is cached based on requirements file hashes for faster CI runs.

Sources: [.github/actions/install-all-deps/action.yml:61-88](), [.github/workflows/test-python.yml:56-62]()

## JavaScript Testing with vitest

JavaScript unit tests use vitest for fast, modern testing of frontend code.

### Test Workflow

**JavaScript Test Execution**
```mermaid
flowchart TB
    subgraph "Dependencies"
        InstallPNPM["pnpm/action-setup@v4<br/>version: 10.17.0"]
        PNPMInstall["pnpm i --frozen-lockfile --ignore-scripts"]
        BuildCSS["pnpm css"]
        BuildClient["pnpm --filter @gradio/client build"]
    end

    subgraph "Test Execution"
        FormatCheck["pnpm format:check"]
        UnitTests["pnpm test:run"]
        ClientTests["pnpm --filter @gradio/client test"]
    end

    subgraph "Outputs"
        TestResults["Test Results"]
        CoverageReport["Coverage Report"]
    end

    InstallPNPM --> PNPMInstall
    PNPMInstall --> BuildCSS
    BuildCSS --> BuildClient
    
    BuildClient --> FormatCheck
    BuildClient --> UnitTests
    BuildClient --> ClientTests
    
    UnitTests --> TestResults
    ClientTests --> TestResults
    UnitTests --> CoverageReport
    ClientTests --> CoverageReport
```

The workflow defined in `.github/workflows/tests-js.yml`:
1. Skips build via `skip_build: true` for faster execution
2. Builds only the client library needed for tests
3. Runs format checks with prettier
4. Executes unit tests with `pnpm test:run`
5. Runs client-specific tests separately

Test commands:
```bash
pnpm format:check  # Prettier format validation
pnpm test:run      # Vitest unit tests across all packages
pnpm --filter @gradio/client test  # Client library tests
```

Sources: [.github/workflows/tests-js.yml:40-65](), [.github/actions/install-frontend-deps/action.yml:19-37]()

### Test Organization

JavaScript tests are distributed across the pnpm monorepo:

- `js/*/test/*.test.ts` - Unit tests for each package
- `js/client/js/test/` - Client library tests
- Test files use `.test.ts` or `.test.js` extensions
- Each package may have its own `vitest.config.ts`

The JavaScript client library has separate test requirements in `client/python/test/requirements.txt`:
```
pytest-asyncio
pytest==7.1.2
pytest-xdist
ty==0.0.2
pydub==0.25.1
```

Sources: [.github/workflows/tests-js.yml:53-64](), [client/python/test/requirements.txt:1-6]()

## Visual Regression Testing with Chromatic

Chromatic provides automated visual regression testing through Storybook, detecting unintended UI changes.

### Storybook Build and Deploy Pipeline

**Chromatic Visual Testing Pipeline**
```mermaid
flowchart TB
    subgraph "Build Phase (storybook-build.yml)"
        InstallDeps["install-all-deps<br/>python_version: 3.10"]
        BuildClient["pnpm --filter @gradio/client build"]
        GenerateTheme["scripts/generate_theme.py<br/>--outfile js/storybook/theme.css"]
        InstallPlaywright["pnpm exec playwright install chromium"]
        BuildStorybook["pnpm build-storybook --quiet --stats-json"]
    end

    subgraph "Deploy Phase (storybook-deploy.yml)"
        DownloadArtifact["Download storybook-static artifact"]
        ChromaticPublish["chromaui/action@v13<br/>projectToken + onlyChanged: true"]
        VisualDiff["Visual Diff Comparison"]
        UpdateStatus["Update PR Check Status"]
    end

    subgraph "Skip Conditions"
        NoVisualUpdate["Label: no-visual-update"]
        ManualApproval["Manual UI Review"]
    end

    InstallDeps --> BuildClient
    BuildClient --> GenerateTheme
    GenerateTheme --> InstallPlaywright
    InstallPlaywright --> BuildStorybook
    
    BuildStorybook --> DownloadArtifact
    DownloadArtifact --> ChromaticPublish
    ChromaticPublish --> VisualDiff
    VisualDiff --> ManualApproval
    ManualApproval --> UpdateStatus
    
    NoVisualUpdate -.->|bypasses| ChromaticPublish
```

The workflows coordinate to build and test UI components:

**storybook-build.yml**:
1. Generates theme CSS from Python theme definitions
2. Installs Chromium for screenshot generation
3. Builds static Storybook site
4. Uploads `storybook-static` artifact

**storybook-deploy.yml**:
1. Downloads built Storybook from artifact
2. Publishes to Chromatic with `onlyChanged: true`
3. Generates visual diffs against base branch
4. Sets commit status for PR checks

The `no-visual-update` label bypasses Chromatic publishing and automatically approves the UI check.

Sources: [.github/workflows/storybook-build.yml:39-72](), [.github/workflows/storybook-deploy.yml:66-106](), [.github/workflows/storybook-deploy.yml:51-65]()

### Chromatic Configuration

Chromatic is configured via the `chromaui/action@v13` with:
- `projectToken: ${{ secrets.CHROMATIC_PROJECT_TOKEN }}` - Authentication
- `onlyChanged: true` - Only test changed components
- `exitOnceUploaded: true` - Don't wait for results
- `storybookBuildDir: storybook-static` - Path to built Storybook

Outputs from Chromatic action:
- `changeCount` - Number of visual changes detected
- `errorCount` - Number of errors in snapshot testing
- `storybookUrl` - URL to view Storybook
- `buildUrl` - URL to Chromatic build results

Sources: [.github/workflows/storybook-deploy.yml:97-105](), [.github/workflows/storybook-deploy.yml:76-79]()

## Continuous Integration Workflows

The testing infrastructure is integrated with GitHub Actions through several workflows that run automatically on pull requests and pushes to main.

**CI Workflow Architecture**
```mermaid
flowchart TB
    subgraph "Trigger Events"
        PR["Pull Request"]
        Push["Push to main"]
        WorkflowDispatch["Manual Trigger"]
    end

    subgraph "Core Test Workflows"
        TestPython["test-python.yml"]
        TestJS["tests-js.yml"]
        TestFunctional["test-functional.yml"]
        TestHygiene["test-hygiene.yml"]
    end

    subgraph "Build & Deploy Workflows"
        PreviewsBuild["previews-build.yml"]
        PreviewsDeploy["previews-deploy.yml"]
        WebsiteBuild["website-build.yml"]
        WebsiteDeploy["website-deploy.yml"]
    end

    subgraph "Status Updates"
        UpdateChecks["update-checks.yml"]
        CommentQueue["comment-queue.yml"]
    end

    PR --> TestPython
    PR --> TestJS
    PR --> TestFunctional
    PR --> TestHygiene
    Push --> TestPython
    Push --> TestJS
    
    PR --> PreviewsBuild
    PreviewsBuild --> PreviewsDeploy
    
    TestPython -.->|on completion| UpdateChecks
    TestJS -.->|on completion| UpdateChecks
    TestFunctional -.->|on completion| UpdateChecks
    
    UpdateChecks --> CommentQueue
```

**Change Detection**

The `changes` action ([.github/actions/changes/action.yml]()) optimizes CI by determining which tests need to run based on file changes:

- Filters changed files by type (Python, JavaScript, functional tests, etc.)
- Outputs `should_run` to conditionally execute workflows
- Extracts PR metadata for status reporting

**Test Matrix Configuration**

Workflows use matrix strategies to test across multiple configurations:

- **Python tests**: 3.9, 3.10, 3.11 on Ubuntu and Windows
- **Functional tests**: SSR mode (true/false)
- **JavaScript tests**: Multiple Node.js versions

**Concurrency Control**

Workflows use concurrency groups to cancel outdated test runs:
```yaml
concurrency:
  group: "${{ github.event.pull_request.number }}-${{ github.ref_name }}-${{ github.workflow }}"
  cancel-in-progress: true
```

This prevents resource waste when pushing multiple commits in quick succession.

Sources: [.github/workflows/test-python.yml:10-12](), [.github/workflows/tests-js.yml:14-16](), [.github/workflows/test-functional.yml:10-12](), [.github/actions/changes/action.yml:1-49](), [.github/workflows/update-checks.yml:1-84]()

## Test Artifacts and Reporting

CI workflows generate and upload various artifacts for debugging and review:

**Artifact Types**
| Artifact | Source Workflow | Purpose |
|----------|-----------------|---------|
| `playwright-screenshots-SSR-*` | test-functional.yml | Screenshots from functional tests |
| `reload-mode-playwright-screenshots-SSR-*` | test-functional.yml | Reload mode test screenshots |
| `test-results` | test-functional.yml | Detailed Playwright test results |
| `npm-logs` | publish.yml | npm publishing logs |
| `gradio-build` | previews-build.yml | Wheel files for preview deployments |
| `js-client-tarball` | previews-build.yml | JavaScript client package |
| `website` | website-build.yml | Built website for deployment |

**Preview Deployments**

The previews system provides temporary deployments for PRs:

1. `previews-build.yml` builds the wheel and packages
2. Uploads to S3 at `https://gradio-pypi-previews.s3.amazonaws.com/{sha}/`
3. `previews-deploy.yml` deploys to HuggingFace Spaces
4. Comments on PR with installation instructions and Space URL

**Status Comments**

The `comment-queue.yml` workflow posts status updates to PRs:
- Test results (pending/success/failure)
- Preview deployment URLs
- Installation commands for testing the PR build

Sources: [.github/workflows/test-functional.yml:71-92](), [.github/workflows/previews-build.yml:1-97](), [.github/workflows/previews-deploy.yml:1-163](), [.github/workflows/publish.yml:51-59]()

## Dependency Installation for Testing

Test dependencies are installed via reusable GitHub Actions that handle caching and environment setup.

### install-all-deps Action

The `install-all-deps` action provides complete environment setup for testing.

**Dependency Installation Flow**
```mermaid
flowchart TB
    subgraph "Python Setup"
        SetupPython["actions/setup-python@v5<br/>cache: pip"]
        InstallUV["curl astral.sh/uv/0.9.2/install.sh"]
        CreateVenv["uv venv venv --python=3.10"]
        CacheVenv["actions/cache@v4<br/>key: gradio-lib-main-{python}-{os}-pip-{hashes}"]
    end

    subgraph "Test Dependencies"
        TestReqs["uv pip install -r test/requirements.txt<br/>--torch-backend cpu"]
        ClientTestReqs["uv pip install -r client/python/test/requirements.txt"]
        InstallFFmpeg["FedericoCarboni/setup-ffmpeg@v2"]
    end

    subgraph "Local Installation"
        InstallClient["uv pip install -e client/python"]
        InstallGradio["uv pip install -e '.[oauth, mcp]'"]
    end

    subgraph "Frontend Setup"
        CallFrontendAction["install-frontend-deps action"]
        GenerateJSON["python js/_website/generate_jsons/generate.py"]
    end

    SetupPython --> InstallUV
    InstallUV --> CreateVenv
    CreateVenv --> CacheVenv
    CacheVenv -->|cache miss| TestReqs
    TestReqs --> ClientTestReqs
    ClientTestReqs --> InstallFFmpeg
    InstallFFmpeg --> InstallClient
    InstallClient --> InstallGradio
    InstallGradio --> CallFrontendAction
    CallFrontendAction --> GenerateJSON
```

**Input Parameters**:
- `skip_build` (default: false) - Skip frontend build
- `test` (default: false) - Install test dependencies
- `python_version` (default: 3.10) - Python version to use
- `os` (default: ubuntu-latest) - Operating system

**Cache Key Structure**:
```
gradio-lib-main-{python_version}-{os}-latest-pip-{hash(client/python/requirements.txt)}-{hash(requirements.txt)}-{hash(test/requirements.txt)}-{hash(client/python/test/requirements.txt)}{test == true && '-test' || ''}
```

The action installs `uv` for fast dependency resolution (50-100x faster than pip) and uses frozen lockfiles for reproducibility.

Sources: [.github/actions/install-all-deps/action.yml:1-99]()

### install-frontend-deps Action

The `install-frontend-deps` action sets up the JavaScript/TypeScript environment.

**Frontend Dependency Installation**
```mermaid
flowchart TB
    subgraph "Cache Check"
        CacheFrontend["actions/cache@v4<br/>path: gradio/templates/**<br/>key: gradio-lib-main-front-end-{hash(js/**, client/js/**)}"]
    end

    subgraph "Node Setup"
        InstallPNPM["pnpm/action-setup@v4<br/>version: 10.17.0"]
        SetupNode["actions/setup-node@v4<br/>node-version: 24<br/>cache: pnpm"]
    end

    subgraph "Build Steps"
        PNPMInstall["pnpm i --frozen-lockfile --ignore-scripts"]
        BuildCSS["pnpm css"]
        BuildFrontend["pnpm build<br/>(if skip_build=false && cache miss)"]
    end

    CacheFrontend --> InstallPNPM
    InstallPNPM --> SetupNode
    SetupNode --> PNPMInstall
    PNPMInstall --> BuildCSS
    BuildCSS --> BuildFrontend
```

**Input Parameters**:
- `skip_build` (default: false) - Skip the `pnpm build` step

The action uses:
- pnpm 10.17.0 for workspace management
- Node.js 24 with built-in cache
- `pnpm-lock.yaml` for reproducible installs
- Frontend build caching based on `js/**` and `client/js/**` hashes

Sources: [.github/actions/install-frontend-deps/action.yml:1-38]()

### Cache Optimization

Both actions implement aggressive caching to reduce CI time:

| Cache Type | Path | Key Components |
|------------|------|----------------|
| Python venv | `venv/**`, `client/python/venv` | Python version, OS, requirements hashes, test flag |
| Frontend build | `gradio/templates/**` | Hash of `js/**` and `client/js/**` |
| pnpm node_modules | Auto-cached by `setup-node` | `pnpm-lock.yaml` |
| pip packages | Auto-cached by `setup-python` | `requirements.txt`, `test/requirements.txt` |

Sources: [.github/actions/install-all-deps/action.yml:65-73](), [.github/actions/install-frontend-deps/action.yml:12-18]()

## Test Markers and Labels

Gradio uses pytest markers and GitHub labels to control test execution.

### Pytest Markers

Tests can be marked to control execution behavior:

**Test Marker Usage**
```mermaid
flowchart LR
    subgraph "Test Markers"
        NoMarker["No marker<br/>(stable, parallel-safe)"]
        Flaky["@pytest.mark.flaky<br/>(intermittent failures)"]
        Serial["@pytest.mark.serial<br/>(must run alone)"]
        Both["@pytest.mark.flaky<br/>@pytest.mark.serial"]
    end

    subgraph "Execution Strategy"
        ParallelAuto["pytest -n auto<br/>(pytest-xdist)"]
        SerialSingle["pytest<br/>(single process)"]
    end

    subgraph "CI Conditions"
        Always["Always runs"]
        FlakyLabel["Requires 'flaky-tests' label"]
    end

    NoMarker --> ParallelAuto
    NoMarker --> Always
    
    Serial --> SerialSingle
    Serial --> Always
    
    Flaky --> ParallelAuto
    Flaky --> FlakyLabel
    
    Both --> SerialSingle
    Both --> FlakyLabel
```

Test execution command patterns:
```bash
# Stable parallel tests (always run)
pytest -n auto -m "not flaky and not serial"

# Stable serial tests (always run)
pytest -m "not flaky and serial"

# Flaky parallel tests (conditional)
pytest -n auto -m "flaky and not serial"

# Flaky serial tests (conditional)
pytest -m "flaky and serial"
```

Sources: [.github/workflows/test-python.yml:77-85]()

### GitHub PR Labels

Labels control which tests execute in CI:

| Label | Effect |
|-------|--------|
| `windows-tests` | Enables Windows test matrix |
| `flaky-tests` | Enables flaky test execution |
| `no-visual-update` | Skips Chromatic visual regression tests |

The workflow uses matrix exclusion to conditionally run tests:
```yaml
exclude:
  - os: ${{ github.event_name == 'pull_request' && contains( github.event.pull_request.labels.*.name, 'windows-tests') && 'dummy' || 'windows-latest' }}
  - test-type: ${{ github.event_name == 'pull_request' && contains( github.event.pull_request.labels.*.name, 'flaky-tests') && 'dummy' || 'flaky' }}
```

The `no-visual-update` label bypasses Chromatic and auto-approves the UI Tests check.

Sources: [.github/workflows/test-python.yml:49-51](), [.github/workflows/storybook-deploy.yml:44-57]()

## Writing and Running Tests

### Adding Python Tests

1. Create test file in `test/` directory with `test_*.py` naming
2. Add test dependencies to `test/requirements.in` if needed
3. Run `bash scripts/create_test_requirements.sh` to update `test/requirements.txt`
4. Mark tests appropriately:
   ```python
   import pytest
   
   @pytest.mark.flaky  # For intermittent failures
   @pytest.mark.serial  # For tests requiring serial execution
   def test_something():
       pass
   ```

5. Run locally:
   ```bash
   python -m pytest test/test_something.py -v
   python -m pytest test/ -k test_specific_thing
   ```

Sources: [test/requirements.in:1-2](), [.github/workflows/test-python.yml:77-85]()

### Adding JavaScript Tests

1. Create test file in appropriate package: `js/{package}/test/*.test.ts`
2. Use vitest test utilities
3. Run locally:
   ```bash
   pnpm test:run  # All tests
   pnpm --filter @gradio/client test  # Specific package
   ```

Sources: [.github/workflows/tests-js.yml:61-64]()

### Adding Playwright E2E Tests

1. Create demo in `demo/{test_name}/run.py`
2. Create test file: `js/spa/test/{test_name}.spec.ts`
3. Test will automatically navigate to demo
4. Run locally:
   ```bash
   pnpm test:browser
   GRADIO_SSR_MODE=true pnpm test:browser  # Test SSR mode
   ```

Sources: [.github/workflows/test-functional.yml:65-85]()

## Conclusion

Gradio's testing infrastructure provides comprehensive coverage of both frontend and backend functionality, ensuring that the library works correctly across different environments and use cases. The combination of golden master testing, end-to-end testing, and special handling for Lite mode allows for thorough validation of all aspects of the codebase.

---

# Page: Contributing to Gradio

# Contributing to Gradio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [client/python/scripts/test.sh](client/python/scripts/test.sh)
- [gradio/cli/commands/components/files/tsconfig.json](gradio/cli/commands/components/files/tsconfig.json)
- [js/README.md](js/README.md)
- [js/dataframe/shared/EmptyRowButton.svelte](js/dataframe/shared/EmptyRowButton.svelte)
- [js/dataframe/shared/RowNumber.svelte](js/dataframe/shared/RowNumber.svelte)
- [js/preview/src/_deepmerge_internal.ts](js/preview/src/_deepmerge_internal.ts)
- [js/spa/test/dataframe_colorful.spec.ts](js/spa/test/dataframe_colorful.spec.ts)
- [scripts/build_frontend.sh](scripts/build_frontend.sh)
- [scripts/create_test_requirements.sh](scripts/create_test_requirements.sh)
- [scripts/format_backend.sh](scripts/format_backend.sh)
- [scripts/format_frontend.sh](scripts/format_frontend.sh)
- [scripts/helpers.sh](scripts/helpers.sh)
- [scripts/install_gradio.sh](scripts/install_gradio.sh)
- [scripts/install_test_requirements.sh](scripts/install_test_requirements.sh)
- [scripts/lint_backend.sh](scripts/lint_backend.sh)
- [scripts/run_backend_tests.sh](scripts/run_backend_tests.sh)
- [scripts/run_frontend.sh](scripts/run_frontend.sh)

</details>



## Purpose and Scope

This page provides a comprehensive guide for contributing to the Gradio codebase. It covers the complete contribution workflow from environment setup to pull request submission, including development practices, testing requirements, and code quality standards.

For information about the testing infrastructure and frameworks used in Gradio, see [Testing Infrastructure](#8.1). This page focuses on the practical steps and workflows for making contributions.

---

## Prerequisites

Before contributing to Gradio, ensure you have the following installed:

| Requirement | Minimum Version | Purpose |
|------------|----------------|---------|
| Python | 3.10+ | Backend development and testing |
| Node.js | v16.14+ | Frontend development (if needed) |
| pnpm | 9.x | Frontend package management (if needed) |

**Note**: Frontend tools (Node.js and pnpm) are only required if you are making changes to the JavaScript/Svelte components or the Gradio website.

Sources: [CONTRIBUTING.md:8-12]()

---

## Development Environment Setup

Gradio supports two primary methods for setting up a development environment: local installation and dev containers.

### Setup Options Overview

```mermaid
graph TB
    Start["Start Contributing"]
    
    subgraph "Local Setup"
        Clone1["Clone Repository"]
        InstallScript["Run install_gradio.sh/bat"]
        TestReqs["Run install_test_requirements.sh/bat"]
        BuildFrontend["Run build_frontend.sh/bat<br/>(if making frontend changes)"]
    end
    
    subgraph "Dev Container Setup"
        Clone2["Clone Repository"]
        OpenEditor["Open in VS Code"]
        ReopenContainer["Execute: Dev Containers:<br/>Reopen in container"]
        AutoSetup["Automatic setup via<br/>postCreateCommand"]
    end
    
    subgraph "Verification"
        CreateApp["Create test app.py"]
        RunApp["gradio app.py"]
        Verify["Verify app launches<br/>on port 7860"]
    end
    
    Start --> Clone1
    Start --> Clone2
    
    Clone1 --> InstallScript
    InstallScript --> TestReqs
    TestReqs --> BuildFrontend
    
    Clone2 --> OpenEditor
    OpenEditor --> ReopenContainer
    ReopenContainer --> AutoSetup
    
    BuildFrontend --> CreateApp
    AutoSetup --> CreateApp
    
    CreateApp --> RunApp
    RunApp --> Verify
```

Sources: [CONTRIBUTING.md:31-150](), [.devcontainer/devcontainer.json:1-43]()

### Local Installation

The local installation process uses convenience scripts that handle dependency installation:

#### Step 1: Install Gradio

```bash
# macOS/Linux
bash scripts/install_gradio.sh

# Windows
scripts\install_gradio.bat
```

This script performs:
- Editable install of the main Gradio package via `pip install -e .`
- Editable install of the Gradio Python client via `pip install -e client/python`

#### Step 2: Install Test Requirements (Optional)

```bash
# macOS/Linux
bash scripts/install_test_requirements.sh

# Windows
scripts\install_test_requirements.bat
```

This script installs dependencies from [test/requirements.txt]() and OAuth requirements. **Recommendation**: Use a virtual environment with Python 3.10 to match pinned dependency versions.

#### Step 3: Build Frontend (Optional)

Only required if making frontend changes:

```bash
# macOS/Linux
bash scripts/build_frontend.sh

# Windows
scripts\build_frontend.bat
```

This script executes [scripts/generate_theme.py]() and runs `pnpm i --frozen-lockfile --ignore-scripts` followed by `pnpm build`.

Sources: [CONTRIBUTING.md:35-105](), [scripts/install_gradio.sh:1-13](), [scripts/install_test_requirements.sh:1-13](), [scripts/build_frontend.sh:1-13]()

### Dev Container Setup

Dev containers provide a consistent, pre-configured development environment across all platforms (macOS/Windows/Linux) and GitHub Codespaces.

**Prerequisites**:
- Editor with dev container support (e.g., VS Code)
- Docker Desktop 2.0+ (macOS/Windows) or Docker CE/EE 18.06+ (Linux)
- VS Code Dev Containers extension (if using VS Code)

**Configuration**: The dev container is defined in [.devcontainer/devcontainer.json:1-43]() and includes:

| Feature | Configuration |
|---------|--------------|
| Base Image | `mcr.microsoft.com/devcontainers/python:1-3.10` |
| Node/pnpm | Automatically installed (pnpm 9.x) |
| VS Code Extensions | Python, Pylance, Black formatter, Prettier, Svelte |
| Port Forwarding | 7860 (Gradio app), 9876 (frontend dev server) |
| Post-Create Command | Runs `install_gradio.sh`, `install_test_requirements.sh`, `build_frontend.sh` |
| Resource Requirements | 4 CPUs, 8GB RAM, 32GB storage |

**Setup Steps**:
1. Clone repository
2. Open in VS Code
3. Execute command: `Dev Containers: Reopen in container`
4. Wait for automatic setup to complete

Sources: [CONTRIBUTING.md:131-150](), [.devcontainer/devcontainer.json:1-43]()

---

## Repository Structure

Understanding the repository layout helps focus contributions on the relevant parts of the codebase:

```mermaid
graph TB
    Root["Repository Root"]
    
    subgraph "Python Backend"
        Gradio["gradio/<br/>Main Python package"]
        Interface["gradio/interface.py<br/>Interface class"]
        Blocks["gradio/blocks.py<br/>Blocks class"]
        Components["gradio/components/<br/>Component implementations"]
        Test["test/<br/>Python unit tests"]
    end
    
    subgraph "JavaScript Frontend"
        JS["js/<br/>Monorepo root"]
        App["js/app/<br/>Main application"]
        ComponentsJS["js/*/<br/>Individual components<br/>(dataframe, chatbot, etc.)"]
        Website["js/_website/<br/>gradio.app website"]
    end
    
    subgraph "Documentation"
        Guides["guides/<br/>Written tutorials"]
        Templates["js/_website/src/lib/templates/gradio/<br/>API reference templates"]
    end
    
    subgraph "Client Libraries"
        PythonClient["client/python/<br/>gradio_client package"]
        JSClient["js/client/<br/>@gradio/client package"]
    end
    
    subgraph "Scripts & Config"
        Scripts["scripts/<br/>Helper scripts"]
        DevContainer[".devcontainer/<br/>Dev container config"]
        GHActions[".github/<br/>CI/CD workflows"]
    end
    
    Root --> Gradio
    Root --> JS
    Root --> Guides
    Root --> PythonClient
    Root --> Scripts
    
    Gradio --> Interface
    Gradio --> Blocks
    Gradio --> Components
    Gradio --> Test
    
    JS --> App
    JS --> ComponentsJS
    JS --> Website
    
    Scripts --> DevContainer
    Scripts --> GHActions
```

**Key Directories**:

- **`/gradio`**: Python source code for the core library
  - `interface.py`: High-level `Interface` API
  - `blocks.py`: Low-level `Blocks` API  
  - `components/`: All Gradio component implementations
  - `routes.py`: FastAPI routing system
  - `queueing.py`: Request queue management

- **`/test`**: Python unit tests using pytest

- **`/js`**: Frontend monorepo containing all JavaScript/Svelte code
  - `/js/_website`: Code for www.gradio.app
  - `/js/[component]`: Individual component packages (e.g., `/js/dataframe`)

- **`/guides`**: Markdown files for tutorials and guides on the website

- **`/client/python`**: Python client library (`gradio_client`)

- **`/scripts`**: Helper scripts for installation, testing, and formatting

Sources: [CONTRIBUTING.md:152-163]()

---

## Development Workflow

### Finding Issues to Contribute

The recommended workflow for contributions starts with identifying an issue:

1. **Browse open issues** tagged with ["good first issue"](https://github.com/gradio-app/gradio/issues?q=is%3Aopen+is%3Aissue+label%3A%22good+first+issue%22)
2. **Check for existing work** to avoid duplication
3. **Create an issue** if contributing a new feature or significant change
4. **Comment on the issue** to indicate you're working on it

**Important**: PRs without associated issues (except for very small fixes) may be closed. This ensures alignment with project goals and avoids duplicate work.

Sources: [CONTRIBUTING.md:14-23](), [.github/PULL_REQUEST_TEMPLATE.md:14-18]()

### Running Gradio Applications Locally

After setting up the environment, you can run Gradio apps in development mode:

#### Backend Development

Create a test file `app.py` in the repository root:

```python
import gradio as gr

with gr.Blocks() as demo:
    gr.Button()
    
if __name__ == "__main__":
    demo.launch()
```

Run with auto-reload:

```bash
gradio app.py
```

This starts the backend server on port 7860 and watches for changes in the `gradio/` folder, automatically reloading when changes are detected.

**Note**: Ensure your `PYTHONPATH` includes the repository directory if you have Gradio installed elsewhere:

```bash
export PYTHONPATH="./"
```

#### Frontend Development

For frontend changes, run the frontend development server in a separate terminal:

```bash
# macOS/Linux
bash scripts/run_frontend.sh

# Windows
scripts\run_frontend.bat
```

This script runs `pnpm i` and `pnpm dev`, which:
- Installs frontend dependencies
- Starts a development server on port 9876
- Automatically reloads on frontend file changes
- Opens a separate browser tab for the development UI

Sources: [CONTRIBUTING.md:165-216](), [scripts/run_frontend.sh:1-11]()

### Local Development Workflow Diagram

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Backend as "gradio app.py<br/>(Port 7860)"
    participant Frontend as "pnpm dev<br/>(Port 9876)"
    participant Browser as "Browser"
    
    Dev->>Backend: Start backend server
    Backend->>Browser: Serves API on 7860
    
    Dev->>Frontend: Start frontend dev server
    Frontend->>Browser: Opens UI on 9876
    
    Dev->>Dev: Edit Python code in gradio/
    Backend->>Backend: Auto-reload detected
    Backend->>Browser: Updated API behavior
    
    Dev->>Dev: Edit Svelte/JS code in js/
    Frontend->>Frontend: Hot reload detected
    Frontend->>Browser: Updated UI instantly
    
    Browser->>Backend: API requests
    Backend->>Browser: JSON responses
```

Sources: [CONTRIBUTING.md:165-216](), [js/README.md:30-47]()

### Running Demo Applications

Gradio includes demo applications for all components in `/gradio/demo/`. To run a specific demo:

```bash
gradio demo/chatbot_simple/run.py
```

This is useful for testing component functionality during development.

Sources: [CONTRIBUTING.md:217-221]()

---

## Code Quality and Formatting

Gradio enforces strict code quality standards through automated formatting and type checking. All code must pass these checks before being merged.

### Formatting Workflow

```mermaid
graph LR
    subgraph "Backend Formatting"
        EditPython["Edit Python Files<br/>gradio/, test/, client/"]
        FormatBackend["bash scripts/format_backend.sh"]
        Ruff["ruff check --fix<br/>ruff format"]
        TypeCheck["bash scripts/type_check_backend.sh"]
    end
    
    subgraph "Frontend Formatting"
        EditJS["Edit JS/Svelte Files<br/>js/"]
        FormatFrontend["bash scripts/format_frontend.sh"]
        Prettier["pnpm format:write"]
        TSCheck["pnpm ts:check"]
    end
    
    EditPython --> FormatBackend
    FormatBackend --> Ruff
    Ruff --> TypeCheck
    
    EditJS --> FormatFrontend
    FormatFrontend --> Prettier
    Prettier --> TSCheck
    
    TypeCheck --> CI["CI Checks Pass"]
    TSCheck --> CI
```

Sources: [CONTRIBUTING.md:392-437](), [scripts/format_backend.sh:1-9](), [scripts/format_frontend.sh:1-12]()

### Backend Code Formatting

Format Python code before committing:

```bash
# macOS/Linux
bash scripts/format_backend.sh

# Windows
scripts\format_backend.bat
```

**What it does** ([scripts/format_backend.sh:1-9]()):
1. Verifies Gradio is importable: `python -c "import gradio"`
2. Runs `ruff check --fix` on `gradio`, `test`, and `client` directories
3. Runs `ruff format` for consistent code style
4. Executes type checking via `scripts/type_check_backend.sh`

**Code Style**: Gradio follows the [ruff](https://github.com/astral-sh/ruff) code style for Python.

Sources: [scripts/format_backend.sh:1-9](), [CONTRIBUTING.md:392-413]()

### Frontend Code Formatting

Format JavaScript/Svelte code before committing:

```bash
# macOS/Linux
bash scripts/format_frontend.sh

# Windows
scripts\format_frontend.bat
```

**What it does** ([scripts/format_frontend.sh:1-12]()):
1. Installs dependencies: `pnpm i`
2. Runs Prettier: `pnpm format:write`
3. Runs TypeScript type checking: `pnpm ts:check`

**Code Style**: Frontend code uses [Prettier](https://prettier.io/) for consistent formatting and TypeScript for type safety.

Sources: [scripts/format_frontend.sh:1-12](), [CONTRIBUTING.md:415-437](), [js/README.md:63-87]()

---

## Testing

Gradio uses three testing frameworks covering different aspects of the system. See [Testing Infrastructure](#8.1) for detailed information about the test frameworks themselves.

### Testing Architecture

```mermaid
graph TB
    subgraph "Backend Tests"
        PytestTests["Python Unit Tests<br/>test/*.py"]
        PytestCmd["bash scripts/run_backend_tests.sh"]
        PytestExec["python -m pytest test -m 'not flaky'"]
    end
    
    subgraph "Frontend Tests"
        VitestTests["Frontend Unit Tests<br/>js/**/*.test.ts"]
        VitestCmd["pnpm test"]
        VitestExec["Vitest runner"]
    end
    
    subgraph "Browser Tests"
        PlaywrightTests["E2E Browser Tests<br/>js/spa/test/*spec.ts"]
        PlaywrightSetup["Install browsers:<br/>pnpm exec playwright install"]
        PlaywrightCmd["pnpm test:browser"]
        PlaywrightExec["Playwright runner"]
    end
    
    subgraph "CI Environment"
        CIChecks["GitHub Actions"]
        AllTests["All Test Suites"]
    end
    
    PytestTests --> PytestCmd
    PytestCmd --> PytestExec
    
    VitestTests --> VitestCmd
    VitestCmd --> VitestExec
    
    PlaywrightTests --> PlaywrightSetup
    PlaywrightSetup --> PlaywrightCmd
    PlaywrightCmd --> PlaywrightExec
    
    PytestExec --> AllTests
    VitestExec --> AllTests
    PlaywrightExec --> AllTests
    
    AllTests --> CIChecks
```

Sources: [CONTRIBUTING.md:224-291](), [js/README.md:89-110]()

### Backend Tests (Pytest)

Backend tests are located in the `/test` directory and use pytest.

**Running tests locally**:

```bash
# macOS/Linux
bash scripts/run_backend_tests.sh

# Windows
scripts\run_backend_tests.bat
```

This executes `python -m pytest test -m "not flaky"`, which runs all non-flaky tests.

**Test requirements**: Must be installed first via `scripts/install_test_requirements.sh` (see [Setup](#development-environment-setup)).

Sources: [CONTRIBUTING.md:228-249](), [scripts/run_backend_tests.sh:1-7]()

### Frontend Unit Tests (Vitest)

Frontend unit tests use Vitest and are defined in files matching `*.test.ts`.

**Running tests**:

```bash
pnpm test
```

This command should be run from the repository root or the `js/` directory.

Sources: [CONTRIBUTING.md:251-255](), [js/README.md:99]()

### Browser Tests (Playwright)

End-to-end browser tests are located in `js/spa/test/` and defined in `*spec.ts` files.

**Installation**:

```bash
# Install required demo dependencies
pip install -r demo/outbreak_forecast/requirements.txt
pip install -r demo/stream_video_out/requirements.txt

# Install browsers
pnpm exec playwright install chromium firefox
pnpm exec playwright install-deps chromium firefox

# Package required modules
pnpm --filter @gradio/utils --filter @gradio/theme package
```

**Running tests**:

```bash
# Run tests
pnpm test:browser

# Run tests with UI mode (interactive)
pnpm test:browser --ui

# Build frontend and run tests
pnpm test:browser:full
```

Sources: [CONTRIBUTING.md:257-285](), [js/README.md:103-110]()

### Visual Regression Testing (Storybook)

For significant visual changes to components, update or add Storybook stories:

**Creating stories**: Define stories in `*.stories.svelte` files

**Running Storybook locally**:

```bash
pnpm storybook
```

This allows visual inspection of component changes in isolation.

Sources: [CONTRIBUTING.md:287-291]()

---

## Documentation Contributions

Gradio welcomes contributions to the website and documentation. The documentation system has two main parts: API reference and guides.

### Documentation Structure

```mermaid
graph TB
    subgraph "Documentation Sources"
        PythonDocs["Python Docstrings<br/>@document() decorated classes"]
        Templates["MDSvex Templates<br/>js/_website/src/lib/templates/gradio/"]
        GuidesFiles["Markdown Guides<br/>guides/"]
    end
    
    subgraph "Template Organization"
        BuildingDemos["01_building-demos/<br/>Interface, Blocks, etc."]
        BlocksLayout["02_blocks-layout/"]
        Components["03_components/<br/>Component docs"]
        Helpers["04_helpers/"]
        Modals["05_modals/"]
        Routes["06_routes/"]
    end
    
    subgraph "Website Build"
        EditableInstall["pip install -e ."]
        WebsiteDev["pnpm dev<br/>(from js/_website)"]
        WebsiteServe["http://localhost:5173/"]
    end
    
    subgraph "Documentation Versions"
        MainDocs["Main Build<br/>/main/docs/..."]
        ReleasedDocs["Released Version<br/>/docs/..."]
    end
    
    PythonDocs --> EditableInstall
    Templates --> WebsiteDev
    GuidesFiles --> WebsiteDev
    
    EditableInstall --> WebsiteDev
    WebsiteDev --> WebsiteServe
    
    WebsiteServe --> MainDocs
    WebsiteServe --> ReleasedDocs
    
    Templates --> BuildingDemos
    Templates --> Components
```

Sources: [CONTRIBUTING.md:293-380]()

### Building the Website

All website code lives in `js/_website/`.

**Development mode**:

```bash
cd js/_website
pnpm i
pnpm dev
```

This serves the website on `http://localhost:5173/` with hot reloading.

**Production build**:

```bash
pnpm build && pnpm preview
```

This serves the built website on `http://localhost:4173/`.

Sources: [CONTRIBUTING.md:297-316]()

### API Reference Documentation

API reference pages are built from MDSvex templates that combine Markdown and Svelte. Templates are located in `js/_website/src/lib/templates/gradio/`.

**Directory structure** ([CONTRIBUTING.md:327-342]()):

```
├── gradio/
│   ├── 01_building-demos/
│   │   ├── 01_interface.svx
│   │   ├── 02_chatinterface.svx
│   │   ├── 03_tabbedinterface.svx
│   │   ├── 04_blocks.svx
│   ├── 02_blocks-layout/
│   ├── 03_components/
│   ├── 04_helpers/
│   ├── 05_modals/
│   ├── 06_routes/
│   ├── other/
```

**Key concepts**:

- **Numerical prefixes** (e.g., `01_`, `02_`) control page ordering but are omitted from URLs
- **`@document()` decorator**: Wrapping classes/functions in Python source code makes their docstrings available in templates as `obj.parameters`, etc.
- Templates can include both auto-generated content from docstrings and custom Markdown sections

**Example**: The [Image component docs](https://www.gradio.app/docs/gradio/image) template is at [js/_website/src/lib/templates/gradio/03_components/image.svx](). It references `obj.parameters` which pulls from the docstrings in [gradio/components/image.py]().

**Viewing changes**:

```bash
# Ensure editable install
pip install -e .

# Start website dev server
cd js/_website
pnpm dev
```

Sources: [CONTRIBUTING.md:318-360]()

### Guides

Guides (e.g., [Quickstart](https://www.gradio.app/guides/quickstart)) are standard Markdown files in the `/guides` directory. The directory structure follows the same pattern as API templates with nested folders and numerical prefixes for ordering.

**Viewing changes**:

```bash
# Ensure editable install
pip install -e .

# Start website dev server
cd js/_website
pnpm dev
```

Sources: [CONTRIBUTING.md:362-374]()

### Main vs. Released Documentation

The website supports documentation for two versions:

| Version | URL Pattern | Purpose |
|---------|------------|---------|
| Released | `https://www.gradio.app/docs/...` | Latest PyPI release |
| Main | `https://www.gradio.app/main/docs/...` | Latest GitHub main branch |

**Viewing unreleased changes**: Use the toggle on any documentation page or prefix routes with `/main`. Changes to documentation won't appear in the released version until included in a PyPI release.

Sources: [CONTRIBUTING.md:376-380]()

---

## Submitting Pull Requests

All PRs must be submitted against the `main` branch and should address an open issue unless the change is very small.

### PR Submission Process

```mermaid
sequenceDiagram
    participant Contributor
    participant Fork as "Forked Repo"
    participant PR as "Pull Request"
    participant CI as "CI Checks"
    participant Maintainer
    participant Main as "Main Branch"
    
    Contributor->>Fork: Create feature branch
    Contributor->>Fork: Make changes
    Contributor->>Fork: Run format_backend.sh
    Contributor->>Fork: Run format_frontend.sh
    Contributor->>Fork: Run tests locally
    Contributor->>Fork: Commit and push
    
    Contributor->>PR: Open PR against main
    Contributor->>PR: Add descriptive title
    Contributor->>PR: Link to issue
    Contributor->>PR: Fill PR template
    
    PR->>CI: Trigger CI workflows
    CI->>CI: Run backend tests
    CI->>CI: Run frontend tests
    CI->>CI: Run browser tests
    CI->>CI: Check formatting
    CI->>CI: Check type safety
    
    alt CI Fails
        CI-->>Contributor: Report failures
        Contributor->>Fork: Fix issues
        Contributor->>PR: Push updates
        PR->>CI: Re-run checks
    end
    
    CI->>PR: All checks pass
    Contributor->>Maintainer: Request review<br/>(tag maintainer)
    Maintainer->>PR: Review code
    
    alt Changes Requested
        Maintainer-->>Contributor: Request changes
        Contributor->>Fork: Make updates
        Contributor->>PR: Push changes
    end
    
    Maintainer->>Main: Merge PR
```

Sources: [CONTRIBUTING.md:382-391](), [.github/PULL_REQUEST_TEMPLATE.md:1-26]()

### PR Requirements

Before requesting a review, ensure:

1. **Initial CI checks are passing** - This is mandatory before requesting review
2. **Clear, descriptive title** - Summarizes the change in plain English
3. **Linked to an issue** - Via "Closes: #(issue)" in the PR description
4. **Code is formatted** - Run formatting scripts (see below)
5. **Tests pass locally** - At minimum, run backend tests
6. **Maintainer is tagged** - Tag a maintainer in comments and request review

**Maintainers**: @abidlabs, @aliabid94, @aliabd, @AK391, @dawoodkhan82, @pngwn, @freddyaboulton, @hannahblair, @hysts, @whitphx

**Ignored checks**: Vercel and Spaces checks only run on maintainer PRs and can be safely ignored by contributors.

Sources: [CONTRIBUTING.md:384-390]()

### PR Template

The PR template ([.github/PULL_REQUEST_TEMPLATE.md:1-26]()) requires:

**Description**:
- Concise summary of changes in clear English
- Issue reference: `Closes: #(issue)`

**AI Disclosure**:
- Disclosure required for non-trivial AI assistance
- Self-review required for AI-generated content

**Testing confirmation**:
- Backend tests should run locally: `bash scripts/run_backend_tests.sh`

**Formatting confirmation**:
- Backend: `bash scripts/format_backend.sh`
- Frontend (if applicable): `bash scripts/format_frontend.sh`

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-26]()

### Pre-Commit Checklist

Before submitting a PR:

| Task | Command | Required For |
|------|---------|--------------|
| Format backend | `bash scripts/format_backend.sh` | All Python changes |
| Format frontend | `bash scripts/format_frontend.sh` | All JS/Svelte changes |
| Run backend tests | `bash scripts/run_backend_tests.sh` | All PRs (recommended) |
| Run frontend tests | `pnpm test` | Frontend changes |
| Run browser tests | `pnpm test:browser` | UI changes |

Sources: [CONTRIBUTING.md:392-437](), [.github/PULL_REQUEST_TEMPLATE.md:20-24]()

---

## Troubleshooting

### Common Issues and Solutions

#### Issue: `ERROR: Error loading ASGI app. Could not import module "<filename>"`

**Cause**: Incorrect filename or wrong directory

**Solution**: Verify you're using the correct filename and are in the file's directory.

Sources: [CONTRIBUTING.md:448-451]()

---

#### Issue: `ERR_PNPM_RECURSIVE_RUN_FIRST_FAIL @self/spa@1.0.0 build:local`

**Cause**: Corrupted `node_modules` or `pnpm-lock.yaml`

**Solution**: Delete and reinstall:

```bash
rm -rf node_modules/
rm pnpm-lock.yaml

# macOS/Linux
bash scripts/install_gradio.sh
bash scripts/build_frontend.sh

# Windows
scripts\install_gradio.bat
scripts\build_frontend.bat
```

Sources: [CONTRIBUTING.md:455-488]()

---

#### Issue: `FATAL ERROR: JavaScript heap out of memory`

**Cause**: Insufficient Node.js heap size during frontend build

**Solution**: Increase heap size:

```bash
NODE_OPTIONS=--max_old_space_size=8192 bash scripts/build_frontend.sh
```

Sources: [CONTRIBUTING.md:491-493]()

---

#### Issue: Unexpected exceptions or outdated version warnings

**Cause**: System Gradio installation shadowing local development version

**Solution**: Ensure `PYTHONPATH` includes the repository directory:

```bash
export PYTHONPATH="./"
```

This ensures `import gradio` uses the local repository version rather than an installed version.

Sources: [CONTRIBUTING.md:497-506](), [CONTRIBUTING.md:187-188]()

---

## Getting Help

If you need assistance getting started with contributions:

| Resource | Purpose |
|----------|---------|
| ["good first issue" label](https://github.com/gradio-app/gradio/issues?q=is%3Aopen+is%3Aissue+label%3A%22good+first+issue%22) | Find beginner-friendly issues |
| [Discord community](https://discord.com/invite/feTf9x3ZSB) | Ask questions and get help from the community |
| [GitHub Issues](https://github.com/gradio-app/gradio/issues) | Report bugs or request features |

Sources: [CONTRIBUTING.md:442-446]()