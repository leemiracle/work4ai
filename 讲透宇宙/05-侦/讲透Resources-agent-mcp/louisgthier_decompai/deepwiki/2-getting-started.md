<!-- source: DeepWiki mcp.deepwiki.com · repo louisgthier/decompai · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run.py](run.py)
- [src/__init__.py](src/__init__.py)

</details>



This document guides you through installing, configuring, and running DecompAI for the first time. It covers the three installation methods (Docker Compose, local Python, and development mode), environment variable configuration, and a quick start tutorial for uploading and analyzing your first binary.

For detailed information about the deployment process and container image building, see [Deployment](#10). For configuration reference details, see [Configuration Reference](#12.3).

---

## Installation Methods

DecompAI supports three installation approaches, each with different tradeoffs for ease of use, development workflow, and environment isolation.

### Docker Compose Installation (Recommended)

The recommended installation method uses Docker Compose to orchestrate both the application container and the runner container environment. This approach provides complete isolation and ensures consistent tool availability.

**Prerequisites:**
- Docker Engine 20.10+ with Docker Compose
- Access to `/var/run/docker.sock` (for Docker-in-Docker pattern)
- 4GB+ free disk space for container images

**Installation steps:**

```bash
# Clone the repository
git clone https://github.com/louisgthier/decompai.git
cd decompai

# Set the host root path and start the stack
DECOMPAI_HOST_ROOT=$PWD docker compose up -d
```

For Windows PowerShell users:
```powershell
$env:DECOMPAI_HOST_ROOT = Get-Location
docker compose up -d
```

The `docker-compose.yaml` file defines two services:

| Service | Image | Purpose |
|---------|-------|---------|
| `decompai` | `louisgauthier/decompai:1.0.0` | Main application container running Gradio UI and LangGraph agent |
| Runner (implicit) | `louisgauthier/decompai-runner:1.0.0` | Ephemeral containers spawned on-demand for tool execution |

**What happens on first run:**

1. Docker Compose pulls or builds the `decompai` application image
2. The runner image (`decompai-runner`) is pulled from the registry (or built if unavailable)
3. The application container mounts `/var/run/docker.sock` to enable Docker-in-Docker
4. Port 7860 is forwarded to the host for Gradio UI access
5. A volume is created for persistent session storage at `ANALYSIS_SESSIONS_ROOT`

The runner image build can take 10-15 minutes on first execution as it installs Ghidra 11.3, radare2 with plugins, and the complete Kali Linux toolchain. Subsequent runs use cached layers.

**Sources:** [README.md:60-67](), [README.md:74-101]()

```mermaid
graph TB
    subgraph "Host Machine"
        Clone["git clone decompai"]
        EnvFile[".env file<br/>(API keys)"]
        ComposeFile["docker-compose.yaml"]
        DockerSocket["/var/run/docker.sock"]
    end
    
    subgraph "Docker Registry"
        AppImage["louisgauthier/decompai:1.0.0"]
        RunnerImage["louisgauthier/decompai-runner:1.0.0"]
    end
    
    subgraph "Running Containers"
        AppContainer["decompai container<br/>Port 7860<br/>runs run.py"]
        RunnerContainer["ephemeral runner containers<br/>spawned by app"]
    end
    
    Clone --> EnvFile
    EnvFile --> ComposeFile
    ComposeFile -->|"docker compose up"| AppImage
    ComposeFile -->|pulls| RunnerImage
    AppImage -->|starts| AppContainer
    AppContainer -->|mounts| DockerSocket
    AppContainer -->|spawns via docker API| RunnerContainer
    RunnerImage -->|instantiates| RunnerContainer
    
    AppContainer -->|listens on| Port7860["localhost:7860"]
```

**Diagram: Docker Compose Installation Flow**

**Sources:** [README.md:60-101](), [docker-compose.yaml]()

---

### Local Python Installation

For development or environments where Docker is unavailable, you can run the application directly with Python while still leveraging Docker for tool execution.

**Prerequisites:**
- Python 3.11+
- Docker Engine (for runner containers)
- pip package manager

**Installation steps:**

```bash
# Clone and install dependencies
git clone https://github.com/louisgthier/decompai.git
cd decompai
pip install -r requirements.txt

# Run the application
python run.py
```

In this mode:
- The Python process runs directly on your host at [run.py:1-11]()
- Gradio UI is served on port 7860 by default (configurable via `GRADIO_SERVER_PORT`)
- Runner containers are still spawned via Docker for binary analysis tools
- You can override the runner image with `export DECOMPAI_RUNNER_IMAGE=custom:tag`

**Custom Runner Image:**

```bash
# Build a custom runner
docker buildx build --platform linux/amd64 \
  -f Dockerfile.runner -t decompai-runner:dev .

# Use it with local Python
export DECOMPAI_RUNNER_IMAGE=decompai-runner:dev
python run.py
```

Set `DECOMPAI_RUNNER_BUILD=true` to automatically rebuild the runner image before tool execution.

**Sources:** [README.md:69-71](), [README.md:80-88]()

---

### Development Mode with Gradio CLI

The Gradio CLI provides hot-reload functionality for rapid development iteration. This mode automatically restarts the application when source files change.

```bash
# Install dependencies (if not already done)
pip install -r requirements.txt

# Run with hot reload
gradio run.py
```

The Gradio CLI watches for changes in:
- `run.py` (entry point)
- `src/main.py` (agent and UI logic)
- `src/tools/` (tool implementations)
- `src/config.py` (configuration)

**Note:** Hot reload does not rebuild Docker images. For runner image changes, use the manual build commands from the local Python installation section above.

**Sources:** [README.md:113-117]()

---

## Configuration

DecompAI uses `pydantic-settings` for configuration management, loading values from environment variables and a `.env` file. The configuration system is defined in [src/config.py]() and exposed through the `settings` singleton at [src/__init__.py:1-3]().

### Environment Variables

Create a `.env` file in the project root with the following required variables:

```dotenv
# LLM Provider Configuration (at least one required)
OPENAI_API_KEY=sk-proj-ABC123...
GEMINI_API_KEY=ya29.A0AR...

# Model Selection
LLM_MODEL=gemini-2.5-pro

# Optional: Session Storage
ANALYSIS_SESSIONS_ROOT=/tmp/decompai_analysis_sessions

# Optional: Gradio Server Configuration
GRADIO_SERVER_NAME=0.0.0.0
GRADIO_SERVER_PORT=7860
GRADIO_SHARE=false

# Optional: Runner Image
DECOMPAI_RUNNER_IMAGE=louisgauthier/decompai-runner:1.0.0
DECOMPAI_RUNNER_BUILD=false
```

**Configuration Loading Flow:**

```mermaid
graph LR
    subgraph "Configuration Sources"
        EnvFile[".env file<br/>in project root"]
        EnvVars["Environment Variables<br/>(system or shell)"]
    end
    
    subgraph "src/config.py"
        SettingsClass["Settings class<br/>(pydantic BaseSettings)"]
        SettingsSingleton["settings instance<br/>(Settings())"]
    end
    
    subgraph "Application Components"
        RunPy["run.py<br/>imports settings"]
        MainPy["src/main.py<br/>uses settings"]
        ToolsPy["src/tools/tools.py<br/>reads settings"]
        UtilsPy["src/utils/utils.py<br/>uses RUNNER_IMAGE"]
    end
    
    EnvFile -->|"loaded by pydantic"| SettingsClass
    EnvVars -->|"override .env"| SettingsClass
    SettingsClass -->|"instantiates"| SettingsSingleton
    SettingsSingleton -->|"from src.config import settings"| RunPy
    SettingsSingleton -->|"imported"| MainPy
    SettingsSingleton -->|"imported"| ToolsPy
    SettingsSingleton -->|"imported"| UtilsPy
```

**Diagram: Configuration Loading and Distribution**

**Sources:** [src/__init__.py:1-3](), [src/config.py](), [README.md:49-58]()

### Key Configuration Fields

| Variable | Purpose | Default |
|----------|---------|---------|
| `OPENAI_API_KEY` | OpenAI API authentication | *Required if using OpenAI models* |
| `GEMINI_API_KEY` | Google Gemini API authentication | *Required if using Gemini models* |
| `LLM_MODEL` | Model selection (e.g., `gemini-2.5-pro`, `gpt-4o`) | `gemini-2.5-pro` |
| `ANALYSIS_SESSIONS_ROOT` | Session storage directory | `/tmp/decompai_analysis_sessions` |
| `GRADIO_SERVER_NAME` | Gradio bind address | `0.0.0.0` |
| `GRADIO_SERVER_PORT` | Gradio listen port | `7860` |
| `DECOMPAI_RUNNER_IMAGE` | Runner container image tag | `louisgauthier/decompai-runner:1.0.0` |

The `Settings` class uses pydantic's `BaseSettings` with `env_file=".env"` to automatically load these values. Environment variables take precedence over `.env` file values, allowing easy override in container deployments.

**Sources:** [README.md:49-58](), [README.md:157-162]()

### LLM Model Selection

DecompAI supports multiple LLM providers and models:

**OpenAI Models:**
- `gpt-4o` (recommended)
- `gpt-4o-mini` (cost-effective)
- `gpt-4-turbo` (legacy)

**Google Gemini Models:**
- `gemini-2.5-pro` (default, best performance)
- `gemini-2.5-flash` (faster, lower cost)
- `gemini-1.5-pro` (legacy)

The model selection affects context window size, token counting, and rate limiting behavior. For details on how models are instantiated and configured, see [LLM Provider Support](#6.1).

**Sources:** [README.md:55-58]()

---

## Quick Start Tutorial

This section walks through a complete first-run session: starting the application, uploading a binary, and performing initial analysis.

### Starting the Application

After completing installation and configuration, start the application using your chosen method:

**Docker Compose:**
```bash
docker compose up -d
docker compose logs -f  # View logs
```

**Local Python:**
```bash
python run.py
```

**Gradio CLI:**
```bash
gradio run.py
```

The application starts on `http://localhost:7860` by default. The Gradio interface loads with these components:

| Component | Purpose |
|-----------|---------|
| File upload button | Binary upload trigger |
| Chat interface | Conversational interaction with agent |
| "Erase Session" button | Delete current session and restart |

**Sources:** [run.py:1-11](), [README.md:105-124]()

### Session Initialization Flow

When you upload a binary file, the application performs these steps:

```mermaid
graph TD
    Upload["User uploads binary file<br/>(e.g., challenge.elf)"]
    Hash["Calculate SHA-256 hash<br/>hash_file() in utils"]
    CheckSession["Check for existing session<br/>{ANALYSIS_SESSIONS_ROOT}/{hash}/"]
    
    CreateSession["create_session_for_binary()<br/>Create session directory"]
    CopyBinary["Copy binary to session path"]
    CreateWorkspace["Create agent_workspace/ subdirectory"]
    
    Disassemble["Automatic disassembly<br/>disassemble_binary() or summarize_assembly()"]
    InitState["Initialize State object<br/>messages, binary_path, session_path"]
    LoadChat["Load initial message in ChatInterface"]
    
    Upload --> Hash
    Hash --> CheckSession
    CheckSession -->|"session exists"| LoadExisting["Load existing session<br/>Restore state.json"]
    CheckSession -->|"new session"| CreateSession
    
    CreateSession --> CopyBinary
    CopyBinary --> CreateWorkspace
    CreateWorkspace --> Disassemble
    
    Disassemble --> InitState
    LoadExisting --> InitState
    InitState --> LoadChat
    LoadChat --> Ready["Agent ready for interaction"]
```

**Diagram: Binary Upload and Session Initialization**

**Sources:** [README.md:130-136](), [README.md:155-162]()

The session directory structure created is:

```
/tmp/decompai_analysis_sessions/{SHA256_HASH}/
├── binary_copy              # Copy of uploaded binary
├── disassembled_code.asm    # Initial disassembly output
├── state.json               # Serialized agent state
├── agent_workspace/         # Working directory for tools
│   ├── scripts/             # Python scripts written by agent
│   ├── ghidra_projects/     # Ghidra project files
│   └── ...                  # Other tool outputs
```

For details on session management, see [Session Management](#3.3).

**Sources:** [README.md:155-162]()

### Automatic Initial Analysis

After session initialization, the agent automatically performs initial analysis based on binary size:

| Binary Size | Initial Action | Tool Used |
|-------------|----------------|-----------|
| < 500KB | Full disassembly | `disassemble_binary()` |
| ≥ 500KB | Summary only | `summarize_assembly()` |

The initial analysis message appears in the chat interface:

```
🤖 Agent: I've disassembled the binary. Here's what I found:

- Architecture: x86-64
- Entry point: 0x401000
- Main sections: .text, .data, .rodata, .bss
- Function count: 42 detected symbols

How would you like to proceed?
```

This message is added to the `messages` list in the State object and displayed through Gradio's `ChatInterface`. For details on message processing, see [Message Processing and Streaming](#3.4).

**Sources:** [README.md:134-136]()

### Interactive Chat Usage

Once initialized, you can interact with the agent conversationally. The agent uses a ReAct-style loop to process requests, invoke tools, and stream responses.

**Example interactions:**

| User Request | Agent Actions | Tools Invoked |
|--------------|---------------|---------------|
| "What does the main function do?" | Disassemble main, analyze control flow, explain purpose | `disassemble_function`, potentially `decompile_function_with_ghidra` |
| "Are there any buffer overflow vulnerabilities?" | Search for unsafe string functions, check bounds | `disassemble_binary`, `get_string_at_address` |
| "Decompile the authentication function" | Locate function, run Ghidra decompiler, explain logic | `decompile_function_with_ghidra` |
| "List all functions" | Use radare2 to extract function symbols | `r2_stateless_shell` with `afl` command |

**Streaming Response Flow:**

```mermaid
graph LR
    UserInput["User types message<br/>in ChatInterface"]
    ProcessRequest["process_request()<br/>async generator in main.py"]
    
    subgraph "LangGraph Agent Loop"
        CallModel["call_model()<br/>Invoke LLM"]
        ShouldContinue["should_continue_or_feedback()<br/>Routing logic"]
        ToolsNode["ToolNode<br/>Execute tools"]
    end
    
    StreamChunk["Yield message chunk"]
    GradioDisplay["Gradio renders chunk<br/>in real-time"]
    
    UserInput --> ProcessRequest
    ProcessRequest --> CallModel
    CallModel --> ShouldContinue
    ShouldContinue -->|"has tool_calls"| ToolsNode
    ShouldContinue -->|"no tool_calls"| StreamChunk
    ToolsNode --> CallModel
    
    CallModel --> StreamChunk
    StreamChunk --> GradioDisplay
    GradioDisplay --> UserInput
```

**Diagram: Interactive Chat Request Flow**

**Sources:** [README.md:138-150](), [src/main.py]()

The agent supports:
- **Stateful tool execution**: Radare2 commands build on previous outputs via `r2_stateful_shell`
- **File operations**: Read/write files in the agent workspace for multi-step analysis
- **Script execution**: Write Python scripts and execute them with `run_python_script`
- **Shell access**: Use `kali_stateful_shell` for arbitrary command execution

For comprehensive tool documentation, see [Binary Analysis Tools](#4).

**Sources:** [README.md:138-150]()

---

## Verification and Troubleshooting

### Verify Installation

After starting the application, verify successful initialization:

1. **Web UI Access**: Navigate to `http://localhost:7860` and confirm the Gradio interface loads
2. **Docker Connectivity**: Check that the app can communicate with Docker:
   ```bash
   docker ps  # Should show running decompai container (if using Docker Compose)
   ```
3. **Runner Image Availability**: Verify the runner image exists:
   ```bash
   docker images | grep decompai-runner
   ```

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "Permission denied" accessing `/var/run/docker.sock` | User lacks Docker group membership | Add user to `docker` group: `sudo usermod -aG docker $USER` |
| "Port 7860 already in use" | Another service using the port | Change `GRADIO_SERVER_PORT` in `.env` or stop conflicting service |
| "Failed to pull runner image" | Registry authentication or network issue | Check Docker Hub access or build locally with `docker build -f Dockerfile.runner` |
| "Invalid API key" errors | Missing or incorrect `.env` configuration | Verify API keys in `.env` match your provider accounts |

For detailed troubleshooting guides, see [Troubleshooting](#11).

**Sources:** [README.md:105-124](), [README.md:60-101]()

---

## Next Steps

After completing this quick start:

- **Explore Tools**: Learn about available binary analysis tools in [Binary Analysis Tools](#4)
- **Understand Architecture**: Deep dive into the agent system in [Core Architecture](#3)
- **Customize Configuration**: Review all settings in [Configuration Reference](#12.3)
- **Deploy to Production**: See production deployment guides in [Deployment](#10)

**Sources:** [README.md:1-204]()

---

