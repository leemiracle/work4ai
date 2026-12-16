<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>





This page guides you through installing ChatDev 2.0, configuring your environment, and executing your first workflow. It covers the essential steps to get the platform operational on your local machine using both the Web Console interface and the Python SDK.

For detailed installation procedures, see [Installation](#2.1). For comprehensive configuration options, see [Configuration](#2.2). For step-by-step workflow execution tutorials, see [Quick Start Guide](#2.3). For containerized deployment, see [Docker Deployment](#2.4).

---

## Overview of Setup Process

The ChatDev 2.0 setup involves three main components: the backend API server, the frontend web application, and environment configuration. The following diagram illustrates the setup workflow:

```mermaid
graph TB
    START["Start Setup"]
    
    subgraph "Prerequisites Check"
        CHECK_PYTHON["Python 3.12+"]
        CHECK_NODE["Node.js 18+"]
        CHECK_UV["uv package manager"]
    end
    
    subgraph "Installation Phase"
        CLONE["Clone Repository<br/>git clone"]
        BACKEND_DEPS["Install Backend<br/>uv sync"]
        FRONTEND_DEPS["Install Frontend<br/>cd frontend && npm install"]
    end
    
    subgraph "Configuration Phase"
        CREATE_ENV["Create .env file<br/>in project root"]
        SET_API["Set API_KEY"]
        SET_BASE["Set BASE_URL"]
    end
    
    subgraph "Launch Phase"
        START_BACKEND["Start Backend<br/>uv run python server_main.py"]
        START_FRONTEND["Start Frontend<br/>npm run dev in frontend/"]
        ACCESS["Access http://localhost:5173"]
    end
    
    START --> CHECK_PYTHON
    CHECK_PYTHON --> CHECK_NODE
    CHECK_NODE --> CHECK_UV
    
    CHECK_UV --> CLONE
    CLONE --> BACKEND_DEPS
    BACKEND_DEPS --> FRONTEND_DEPS
    
    FRONTEND_DEPS --> CREATE_ENV
    CREATE_ENV --> SET_API
    SET_API --> SET_BASE
    
    SET_BASE --> START_BACKEND
    START_BACKEND --> START_FRONTEND
    START_FRONTEND --> ACCESS
    
    ACCESS --> END["Ready to Use"]
```

**Setup Flow**: The process begins with verifying system prerequisites (Python, Node.js, uv), proceeds through dependency installation for both backend and frontend, configures environment variables for API access, and concludes with launching both servers.

Sources: [README.md:102-143](), [README-zh.md:100-141]()

---

## Prerequisites

ChatDev 2.0 requires the following software installed on your system:

| Component | Version | Purpose |
|-----------|---------|---------|
| **Operating System** | macOS / Linux / WSL / Windows | Host platform |
| **Python** | 3.12+ | Backend runtime |
| **Node.js** | 18+ | Frontend build tooling |
| **uv** | Latest | Python package management |

### Installing uv

The `uv` package manager is required for Python dependency management. Install it following the official documentation at [docs.astral.sh/uv](https://docs.astral.sh/uv/).

**Verification**: After installation, verify the tools are available:

```bash
python --version  # Should show 3.12 or higher
node --version    # Should show 18 or higher
uv --version      # Should show uv installation
```

Sources: [README.md:104-109](), [README-zh.md:102-107]()

---

## Installation Steps

### Backend Installation

The backend uses Python dependencies managed by `uv`. From the project root directory:

```bash
uv sync
```

This command reads the dependency specifications and installs all required Python packages. The `uv sync` operation creates a virtual environment and installs packages defined in the project configuration.

**What gets installed**: The backend dependencies include FastAPI (web framework), Pydantic (data validation), and various runtime modules for agent orchestration and workflow execution.

### Frontend Installation

The frontend is a Vue 3 application built with Vite. Navigate to the frontend directory and install dependencies:

```bash
cd frontend
npm install
```

This installs JavaScript dependencies specified in `package.json`, including Vue 3 framework, Vite build tool, and UI components.

**Directory structure after installation**:
- `node_modules/` contains JavaScript packages
- `.venv/` (in project root) contains Python packages

Sources: [README.md:111-121](), [README-zh.md:109-119]()

---

## Configuration

### Environment Variables File

Create a `.env` file in the **project root directory** (not in `frontend/`). This file stores sensitive configuration that should not be committed to version control.

**Minimal configuration**:

```bash
# LLM Provider Configuration
API_KEY=sk-your-api-key-here
BASE_URL=https://api.openai.com/v1

# Optional: Additional Service Keys
SERPER_DEV_API_KEY=your-serper-key-here
JINA_API_KEY=your-jina-key-here
```

### Variable Substitution in Workflows

Workflow YAML files use `${VAR}` syntax to reference environment variables. For example:

```yaml
nodes:
  - type: agent_node
    parameters:
      api_key: ${API_KEY}
      base_url: ${BASE_URL}
```

At runtime, the system substitutes these placeholders with values from `.env`. This enables the same workflow configuration to work across development, staging, and production environments with different credentials.

**Security note**: The `.env` file is excluded from version control via `.gitignore`. Never commit credentials to the repository.

For comprehensive configuration options including all environment variables, see [Configuration](#2.2).

Sources: [README.md:138-142](), [README-zh.md:136-140]()

---

## Running the Application

### Starting the Backend Server

From the project root directory, launch the FastAPI backend:

```bash
uv run python server_main.py --port 6400 --reload
```

**Command breakdown**:
- `uv run`: Executes the command in the uv-managed Python environment
- `python server_main.py`: Starts the FastAPI application
- `--port 6400`: Binds the server to port 6400
- `--reload`: Enables auto-reload on code changes (development mode)

The backend server provides HTTP REST API endpoints at `http://localhost:6400`.

### Starting the Frontend Development Server

In a separate terminal, navigate to the frontend directory and start Vite:

```bash
cd frontend
VITE_API_BASE_URL=http://localhost:6400 npm run dev
```

**Command breakdown**:
- `VITE_API_BASE_URL=http://localhost:6400`: Environment variable telling the frontend where the backend is located
- `npm run dev`: Starts the Vite development server with hot module replacement

The frontend development server runs at `http://localhost:5173`.

### Accessing the Web Console

Open a web browser and navigate to:

```
http://localhost:5173
```

You should see the DevAll Web Console with three main tabs:
- **Tutorial**: Step-by-step guides and documentation
- **Workflow**: Visual workflow designer canvas
- **Launch**: Workflow execution and monitoring interface

Sources: [README.md:123-136](), [server_main.py]() (referenced implicitly)

---

## System Ports and Communication

The following diagram shows how the components communicate during runtime:

```mermaid
graph LR
    USER["User Browser<br/>http://localhost:5173"]
    
    subgraph "Frontend Server"
        VITE["Vite Dev Server<br/>Port 5173<br/>frontend/"]
        VUE["Vue 3 Application"]
    end
    
    subgraph "Backend Server"
        FASTAPI["FastAPI Server<br/>Port 6400<br/>server_main.py"]
        RUNTIME["Runtime Layer<br/>runtime/"]
        WORKFLOW["Workflow Engine<br/>workflow/"]
    end
    
    subgraph "Configuration"
        ENV[".env file<br/>API_KEY<br/>BASE_URL"]
    end
    
    subgraph "External Services"
        LLM["LLM Provider<br/>OpenAI, etc."]
    end
    
    USER -->|"HTTP GET/POST"| VITE
    VITE --> VUE
    VUE -->|"HTTP Requests<br/>VITE_API_BASE_URL"| FASTAPI
    
    FASTAPI --> RUNTIME
    RUNTIME --> WORKFLOW
    
    FASTAPI -.->|"Reads config"| ENV
    RUNTIME -.->|"Reads config"| ENV
    
    RUNTIME -->|"API calls"| LLM
```

**Port Configuration**: The frontend development server (Vite) listens on port 5173 and proxies API requests to the backend on port 6400. The `VITE_API_BASE_URL` environment variable configures this connection. The backend reads `.env` for LLM provider credentials.

Sources: [README.md:123-136](), [server_main.py]() (referenced implicitly)

---

## First Workflow Execution

### Option 1: Using the Web Console

After accessing `http://localhost:5173`, follow these steps:

1. **Navigate to Launch tab**: Click the "Launch" tab in the navigation bar
2. **Select a workflow**: Choose a pre-built workflow template (e.g., `demo.yaml`)
3. **Enter task prompt**: In the task input field, enter a natural language description of what you want to accomplish
4. **Execute**: Click the launch/execute button
5. **Monitor progress**: Watch real-time logs as agents execute workflow nodes
6. **View results**: Inspect the final output and any generated artifacts

**Example task prompt**: "Generate a simple analysis of the provided data"

### Option 2: Using the Python SDK

For programmatic access, use the `run_workflow()` function:

```python
from runtime.sdk import run_workflow

# Execute a workflow
result = run_workflow(
    yaml_file="yaml_instance/demo.yaml",
    task_prompt="Summarize the attached document in one sentence.",
    attachments=["/path/to/document.pdf"],
    variables={"API_KEY": "sk-xxxx"}  # Optional override
)

# Access the final output
if result.final_message:
    print(f"Output: {result.final_message.text_content()}")
```

The SDK provides direct access to the runtime layer, bypassing the web API for automation scenarios.

For detailed workflow execution patterns and examples, see [Quick Start Guide](#2.3).

Sources: [README.md:162-177](), [README-zh.md:160-175]()

---

## Dual Access Patterns

ChatDev 2.0 provides two distinct access patterns for different use cases:

```mermaid
graph TB
    subgraph "User Entry Points"
        WEB_USER["Interactive User<br/>Development & Testing"]
        SDK_USER["Automation System<br/>Batch Processing"]
    end
    
    subgraph "Web Console Path"
        WEB["Web Console<br/>localhost:5173"]
        API["FastAPI Backend<br/>server_main.py<br/>Port 6400"]
    end
    
    subgraph "SDK Path"
        SDK["Python SDK<br/>runtime.sdk.run_workflow"]
    end
    
    subgraph "Core Execution"
        RUNTIME["Runtime Layer<br/>runtime/"]
        WORKFLOW["Workflow Engine<br/>workflow/"]
        AGENTS["Agent Instances"]
    end
    
    subgraph "Configuration Sources"
        YAML["YAML Workflows<br/>yaml_instance/"]
        ENV_FILE[".env file"]
    end
    
    WEB_USER --> WEB
    SDK_USER --> SDK
    
    WEB -->|"HTTP POST /execute_workflow"| API
    API --> WORKFLOW
    
    SDK -->|"Direct import"| RUNTIME
    RUNTIME --> WORKFLOW
    
    WORKFLOW --> AGENTS
    
    YAML -.->|"Loaded by"| WORKFLOW
    ENV_FILE -.->|"Read by"| RUNTIME
    ENV_FILE -.->|"Read by"| API
```

**Path Selection**:
- **Web Console Path**: Use for interactive development, visual workflow design, real-time monitoring, and human-in-the-loop feedback
- **Python SDK Path**: Use for automation scripts, batch processing, CI/CD integration, and production deployments where UI is not needed

Both paths execute the same workflow engine and produce identical results. The Web Console path adds HTTP transport and real-time streaming capabilities, while the SDK path provides direct programmatic access.

Sources: [README.md:146-177](), Architecture diagrams (provided context)

---

## Verifying Installation

After completing the setup, verify the installation is working correctly:

### Backend Health Check

With the backend running, open a browser or use curl:

```bash
curl http://localhost:6400/health
```

Expected response: HTTP 200 status indicating the server is operational.

### Frontend Access Check

Navigate to `http://localhost:5173` and verify:
- ✓ The Web Console loads without errors
- ✓ Tutorial tab displays documentation
- ✓ Workflow tab shows the canvas interface
- ✓ Launch tab lists available workflow templates

### SDK Import Check

In a Python interpreter:

```python
from runtime.sdk import run_workflow
print("SDK import successful")
```

If no errors occur, the SDK is properly installed and importable.

---

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| `command not found: uv` | uv not installed | Install uv from [docs.astral.sh/uv](https://docs.astral.sh/uv/) |
| Backend fails to start | Python version < 3.12 | Upgrade Python to 3.12+ |
| Frontend fails to start | Node.js version < 18 | Upgrade Node.js to 18+ |
| Frontend can't reach backend | Wrong `VITE_API_BASE_URL` | Ensure it's set to `http://localhost:6400` |
| Workflow execution fails | Missing `.env` file | Create `.env` with `API_KEY` and `BASE_URL` |
| LLM API errors | Invalid API key | Verify `API_KEY` in `.env` is correct |

For more detailed troubleshooting, check the backend terminal logs and browser console for error messages.

---

## Next Steps

After successfully setting up ChatDev 2.0:

1. **Explore the Tutorial**: The Web Console's Tutorial tab contains comprehensive guides for using the platform
2. **Try Demo Workflows**: Execute pre-built workflows in `yaml_instance/demo_*.yaml` to understand the system capabilities
3. **Design Your First Workflow**: Use the Workflow canvas to create a custom multi-agent system
4. **Learn YAML Configuration**: See [Workflow System](#6) for details on workflow configuration syntax
5. **Extend with Custom Tools**: See [Extension System](#7) to add domain-specific functionality

For production deployment scenarios, see [Docker Deployment](#2.4).

Sources: [README.md:144-221](), [README-zh.md:142-220]()

---

