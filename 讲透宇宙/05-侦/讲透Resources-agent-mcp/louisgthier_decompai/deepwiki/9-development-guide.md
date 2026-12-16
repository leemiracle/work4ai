<!-- source: DeepWiki mcp.deepwiki.com · repo louisgthier/decompai · page 9 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)

</details>



This guide provides essential information for developers who want to contribute to or extend DecompAI. It covers development environment setup, workflows, coding conventions, and testing practices.

For detailed information on specific aspects of development:
- Project structure and organization: see [Project Structure](#9.1)
- Testing framework and practices: see [Testing](#9.2)
- Creating new agent tools: see [Adding New Tools](#9.3)
- Naming and style conventions: see [Code Conventions](#9.4)

For understanding the underlying architecture before contributing, see [Core Architecture](#3) and [Binary Analysis Tools](#4).

---

## Development Environment Setup

DecompAI supports two primary development modes: containerized development using Docker Compose, and local Python development with containerized tool execution.

### Containerized Development (Recommended)

The recommended approach uses Docker Compose to run the entire application stack while mounting your local source code for live editing.

```bash
# Clone the repository
git clone https://github.com/louisgthier/decompai.git
cd decompai

# Install Python dependencies locally for IDE support
pip install -r requirements.txt

# Start the containerized stack
DECOMPAI_HOST_ROOT=$PWD docker compose up -d
```

This configuration:
- Runs the application in the `decompai` container
- Mounts your local source code at `/app` inside the container
- Provides access to the host Docker daemon via `/var/run/docker.sock`
- Exposes the Gradio interface on port 7860
- Automatically pulls or builds the `decompai-runner` image

**Development Environment Diagram**

```mermaid
graph TB
    subgraph Host["Host Machine"]
        SourceCode["Source Code<br/>/path/to/decompai/"]
        DockerDaemon["Docker Daemon<br/>/var/run/docker.sock"]
        IDE["IDE/Editor<br/>VSCode, PyCharm, etc."]
    end
    
    subgraph AppContainer["decompai Container"]
        AppProcess["Gradio Process<br/>run.py"]
        MountedSrc["Mounted Source<br/>/app/src/"]
        MountedTests["Mounted Tests<br/>/app/tests/"]
        SocketMount["/var/run/docker.sock<br/>(mounted)"]
    end
    
    subgraph RunnerContainers["Ephemeral Runner Containers"]
        Runner1["decompai-runner<br/>Spawned on demand"]
        Runner2["decompai-runner<br/>Spawned on demand"]
    end
    
    IDE -->|"Edit files"| SourceCode
    SourceCode -->|"Volume mount"| MountedSrc
    SourceCode -->|"Volume mount"| MountedTests
    DockerDaemon -->|"Socket mount"| SocketMount
    SocketMount -->|"docker run commands"| DockerDaemon
    DockerDaemon -->|"Spawns"| Runner1
    DockerDaemon -->|"Spawns"| Runner2
    AppProcess -->|"Uses"| MountedSrc
    AppProcess -->|"Creates containers via"| SocketMount
```

Sources: [docker-compose.yaml:1-40](), [README.md:60-71](), [AGENTS.md:10-11]()

### Local Python Development

For development outside Docker, run the application directly with Python while still leveraging containerized tool execution:

```bash
# Install dependencies
pip install -r requirements.txt

# Create .env file with API keys
cat > .env << EOF
OPENAI_API_KEY=sk-proj-...
GEMINI_API_KEY=...
LLM_MODEL=gemini-2.5-pro
EOF

# Run with standard Python
python run.py

# Or run with hot reload using Gradio CLI
gradio run.py
```

The application will still spawn `decompai-runner` containers for tool execution. You can override the runner image with `export DECOMPAI_RUNNER_IMAGE=decompai-runner:dev` when testing custom builds.

Sources: [README.md:69-71](), [README.md:105-124](), [AGENTS.md:9-14]()

---

## Project Structure Overview

Understanding the codebase organization is essential for contributing effectively. The repository follows a clear separation between application logic, utilities, tools, and containerization.

**Project Structure Diagram**

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> SrcDir["src/<br/>Core application"]
    Root --> TestsDir["tests/<br/>Unit tests"]
    Root --> AssetsDir["assets/<br/>UI resources"]
    Root --> BinariesDir["binaries/<br/>Test binaries"]
    Root --> DockerFiles["Docker files"]
    Root --> ConfigFiles["Configuration"]
    
    SrcDir --> MainPy["main.py<br/>LangGraph agent"]
    SrcDir --> StatePy["state.py<br/>State TypedDict"]
    SrcDir --> ConfigPy["config.py<br/>Settings class"]
    SrcDir --> ToolsDir["tools/<br/>Agent tools"]
    SrcDir --> UtilsDir["utils/<br/>Utility functions"]
    
    ToolsDir --> ToolsPy["tools.py<br/>Tool definitions"]
    ToolsDir --> SandboxPy["sandboxed_shell.py<br/>DockerizedBashProcess"]
    
    UtilsDir --> UtilsPy["utils.py<br/>Binary analysis utils"]
    UtilsDir --> LLMUtilsPy["llm_utils.py<br/>Token counting"]
    
    DockerFiles --> Dockerfile["Dockerfile<br/>App container"]
    DockerFiles --> DockerfileRunner["Dockerfile.runner<br/>Tool container"]
    DockerFiles --> DockerCompose["docker-compose.yaml"]
    
    ConfigFiles --> EnvFile[".env<br/>API keys"]
    ConfigFiles --> Requirements["requirements.txt"]
    ConfigFiles --> AgentsMd["AGENTS.md<br/>Dev guidelines"]
    
    Root --> RunPy["run.py<br/>Gradio UI entry"]
```

Sources: [AGENTS.md:6-7](), [README.md:1-204]()

### Key Directories and Files

| Path | Purpose |
|------|---------|
| `src/main.py` | Defines the LangGraph agent workflow, state transitions, and conditional routing logic |
| `src/state.py` | Contains the `State` TypedDict that flows through the agent graph |
| `src/config.py` | Implements pydantic-settings based configuration with environment variable loading |
| `src/tools/tools.py` | Defines all agent tools using LangChain's `@tool` decorator |
| `src/tools/sandboxed_shell.py` | Implements `DockerizedBashProcess` and `SandboxedShellTool` for containerized execution |
| `src/utils/utils.py` | Binary analysis utilities including `disassemble_binary`, `detect_architecture`, and Docker command execution |
| `src/utils/llm_utils.py` | LLM-specific utilities for token counting, context validation, and message history management |
| `run.py` | Gradio UI implementation and entry point |
| `tests/` | Pytest test suite with fixtures and unit tests |
| `Dockerfile` | Multi-stage build definition for the application container |
| `Dockerfile.runner` | Build definition for the Kali-based runner container with pre-installed tools |

Sources: [AGENTS.md:6-7](), [README.md:1-204]()

---

## Development Workflow

The typical development workflow follows this pattern:

**Development Workflow Diagram**

```mermaid
graph LR
    Fork["1. Fork & Clone"]
    Branch["2. Create Branch"]
    Develop["3. Develop & Test"]
    Commit["4. Commit Changes"]
    Push["5. Push Branch"]
    PR["6. Open Pull Request"]
    Review["7. Code Review"]
    Merge["8. Merge"]
    
    Fork --> Branch
    Branch --> Develop
    Develop --> Commit
    Commit --> Develop
    Commit --> Push
    Push --> PR
    PR --> Review
    Review --> Develop
    Review --> Merge
    
    subgraph DevelopCycle["Development Cycle"]
        Develop
        LocalTest["Run pytest"]
        DockerTest["Test Docker build"]
        Lint["Run formatter/linter"]
        
        Develop --> LocalTest
        LocalTest --> Lint
        Lint --> DockerTest
        DockerTest --> Develop
    end
```

### Step-by-Step Workflow

**1. Fork and Clone**

Fork the repository on GitHub and clone your fork locally:

```bash
git clone https://github.com/YOUR_USERNAME/decompai.git
cd decompai
```

**2. Create a Feature Branch**

Create a descriptive branch name following the convention:

```bash
git checkout -b feat/your-feature-name
# or
git checkout -b fix/bug-description
```

**3. Set Up Development Environment**

Install dependencies and configure your environment:

```bash
pip install -r requirements.txt
cp .env.example .env  # Create from example and add your API keys
```

**4. Make Changes**

Edit the relevant files in `src/`, `tests/`, or other directories. Follow the coding conventions documented in [Code Conventions](#9.4).

**5. Run Tests Locally**

Before committing, run the test suite:

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_disassemble.py

# Run tests matching a pattern
pytest -k test_disassemble_reports_unknown_sections

# Run with verbose output
pytest -v
```

Tests should complete in under 1 minute and not mutate real session directories.

**6. Test Docker Builds (if applicable)**

If you modified Docker-related files, test the builds:

```bash
# Test runner image build
DOCKER_BUILDKIT=1 docker buildx build --platform linux/amd64 \
  -f Dockerfile.runner -t decompai-runner:dev .

# Test app image build
docker buildx build --platform linux/amd64 \
  -f Dockerfile -t decompai:dev .

# Test the full stack
DECOMPAI_RUNNER_IMAGE=decompai-runner:dev DECOMPAI_HOST_ROOT=$PWD \
  docker compose up -d
```

**7. Commit Changes**

Write commits following Conventional Commits format:

```bash
git add .
git commit -m "feat: add new disassembly tool for ARM binaries"
# or
git commit -m "fix: handle missing Ghidra installation gracefully"
# or
git commit -m "refactor: extract common Docker logic to utils"
```

**8. Push and Open Pull Request**

Push your branch and open a PR on GitHub:

```bash
git push origin feat/your-feature-name
```

In your PR description:
- Describe the problem being solved
- Summarize the approach taken
- Link to any related issues
- Include screenshots for UI changes
- Note test results and Docker build status

Sources: [AGENTS.md:22-24](), [README.md:184-189]()

---

## Key Development Concepts

### Docker-in-Docker Pattern

DecompAI uses a sophisticated Docker-in-Docker architecture where the application container spawns ephemeral runner containers. This pattern has important implications for development:

- The application container must have access to the host Docker socket (`/var/run/docker.sock`)
- All tool execution happens in isolated runner containers, not in the app container
- Runner containers are short-lived and created on-demand
- The agent workspace is mounted into runner containers via volume mounts

When developing new tools, you must use either `run_command_in_docker` from [src/utils/utils.py:1-100]() or `SandboxedShellTool` from [src/tools/sandboxed_shell.py:1-200]() to ensure commands execute in the proper environment.

**Tool Execution Path**

```mermaid
graph LR
    Agent["Agent in main.py"]
    ToolInvoke["Tool invocation"]
    UtilsLayer["Utils layer"]
    DockerSocket["/var/run/docker.sock"]
    RunnerSpawn["Spawn runner container"]
    ToolExec["Execute in runner"]
    
    Agent -->|"Calls"| ToolInvoke
    ToolInvoke -->|"Uses"| UtilsLayer
    UtilsLayer -->|"docker run via"| DockerSocket
    DockerSocket -->|"Creates"| RunnerSpawn
    RunnerSpawn -->|"Runs tool in"| ToolExec
```

Sources: [AGENTS.md:3-4](), [docker-compose.yaml:1-40]()

### State Management

The `State` TypedDict defined in [src/state.py:1-50]() is the central data structure that flows through the LangGraph agent. When developing:

- Never mutate state directly; always return new state updates from nodes
- State is persisted to JSON automatically via LangChain's serialization
- Tool invocations can inject state using the `InjectedState` annotation
- State includes conversation history, binary paths, session paths, and tool-specific state (e.g., radare2 command history)

### Tool System

Tools are defined using LangChain's `@tool` decorator in [src/tools/tools.py:1-1000](). Key points:

- Tools must have descriptive docstrings that explain their purpose to the LLM
- Tools can inject state with `Annotated[dict, InjectedState]` parameters
- Tool implementations should be focused and single-purpose
- All file I/O should happen in the agent workspace, not arbitrary paths
- Error handling must be robust with informative error messages

See [Adding New Tools](#9.3) for a detailed guide.

Sources: [AGENTS.md:6-7](), [README.md:28-36]()

---

## Common Development Tasks

### Running the Application Locally

**Standard mode:**
```bash
python run.py
```

**Hot reload mode (auto-restarts on file changes):**
```bash
gradio run.py
```

Access at `http://localhost:7860`

### Building Custom Runner Images

When adding new tools to the runner environment:

```bash
# Edit Dockerfile.runner to add your tools

# Build with buildkit
DOCKER_BUILDKIT=1 docker buildx build --platform linux/amd64 \
  -f Dockerfile.runner -t decompai-runner:dev .

# Test with the custom image
export DECOMPAI_RUNNER_IMAGE=decompai-runner:dev
python run.py
```

Or enable automatic rebuilding:
```bash
export DECOMPAI_RUNNER_BUILD=true
python run.py
```

### Testing Individual Tools

Create isolated tests in `tests/` that exercise tool functionality:

```python
# tests/test_new_tool.py
import pytest
from src.tools.tools import your_new_tool

def test_your_new_tool_basic_functionality():
    """Test that your_new_tool handles normal input."""
    result = your_new_tool(input_param="test_value")
    assert "expected_output" in result

def test_your_new_tool_error_handling():
    """Test that your_new_tool handles errors gracefully."""
    with pytest.raises(ValueError):
        your_new_tool(input_param=None)
```

Run with:
```bash
pytest tests/test_new_tool.py -v
```

### Debugging Tool Execution

To debug what's happening inside runner containers:

1. **Check container logs:**
```bash
docker ps  # Find running decompai-runner containers
docker logs <container_id>
```

2. **Enable verbose output:**
Set `DEBUG=true` in your `.env` file to get detailed execution logs.

3. **Inspect the agent workspace:**
After a session, examine `/tmp/decompai_analysis_sessions/<hash>/agent_workspace/` to see what files were created.

4. **Test tools in isolation:**
Manually spawn a runner container and test commands:
```bash
docker run -it --rm \
  -v $(pwd)/binaries:/workspace/binaries \
  louisgauthier/decompai-runner:1.0.0 \
  /bin/bash
```

Sources: [README.md:105-124](), [AGENTS.md:9-14](), [README.md:73-102]()

---

## Testing Strategy

**Testing Architecture Diagram**

```mermaid
graph TB
    TestRunner["pytest<br/>Test Runner"]
    
    TestRunner --> UnitTests["Unit Tests<br/>tests/test_*.py"]
    TestRunner --> Fixtures["Test Fixtures<br/>Temporary dirs, mock state"]
    
    UnitTests --> UtilsTests["Utils Tests<br/>test_disassemble.py"]
    UnitTests --> ToolsTests["Tools Tests<br/>test_tools.py"]
    UnitTests --> StateTests["State Tests<br/>test_state.py"]
    
    UtilsTests -->|"Tests"| DisassembleFunc["utils.disassemble_binary"]
    UtilsTests -->|"Tests"| DetectArch["utils.detect_architecture"]
    
    ToolsTests -->|"Tests"| ToolFunctions["Tool implementations"]
    ToolsTests -->|"Uses"| MockContainers["Mock Docker containers"]
    
    StateTests -->|"Tests"| StateSerialization["State JSON serialization"]
    StateTests -->|"Tests"| StateUpdates["State update logic"]
    
    Fixtures -->|"Provides"| TempDirs["Temporary test directories"]
    Fixtures -->|"Provides"| SampleBinaries["Sample test binaries"]
    Fixtures -->|"Provides"| MockState["Mock State objects"]
```

Key testing principles from [AGENTS.md:19-21]():

- All new tools and agent behaviors need Pytest coverage
- Tests should run in under 1 minute
- Use descriptive test names like `test_disassemble_reports_unknown_sections`
- Include regression tests for failure paths (malformed binaries, missing tools)
- Use fixtures or temporary paths, never mutate real session directories
- Mock external dependencies where appropriate

Example test structure:
```python
def test_disassemble_handles_invalid_binary(tmp_path):
    """Verify disassemble_binary raises appropriate error for invalid files."""
    invalid_file = tmp_path / "not_a_binary.txt"
    invalid_file.write_text("This is not a binary")
    
    with pytest.raises(Exception) as exc_info:
        disassemble_binary(str(invalid_file))
    assert "not a valid binary" in str(exc_info.value).lower()
```

Sources: [AGENTS.md:19-21]()

---

## Security Considerations

When developing for DecompAI, follow these security practices:

| Concern | Practice |
|---------|----------|
| **API Keys** | Store in `.env` only, never commit to repository. Use `python-dotenv` and pydantic-settings for loading |
| **Binary Handling** | All binary analysis must happen in isolated Docker containers with restricted capabilities |
| **Tool Installation** | Audit any new packages added to `Dockerfile.runner`. Pin versions in requirements |
| **Privileged Execution** | Runner containers require `--privileged` for low-level tooling. Document security implications |
| **Session Storage** | Document cleanup steps for `ANALYSIS_SESSIONS_ROOT` to prevent data leaks between uploads |
| **User Input** | Sanitize file paths and user queries before passing to tools or shell commands |

From [AGENTS.md:25-27]():
- Never store secrets in code or sample binaries
- Docker image runs privileged tools (`gdb`, `objdump`, `ghidra`), so audit package installs carefully
- Keep downloads pinned to specific versions
- Document cleanup steps for session artifacts

Sources: [AGENTS.md:25-27](), [README.md:49-58]()

---

## Environment Variables Reference

Key environment variables for development:

| Variable | Purpose | Default |
|----------|---------|---------|
| `OPENAI_API_KEY` | OpenAI API authentication | Required if using OpenAI models |
| `GEMINI_API_KEY` | Google Gemini API authentication | Required if using Gemini models |
| `LLM_MODEL` | Model selection (e.g., `gemini-2.5-pro`) | `gemini-2.5-flash` |
| `DECOMPAI_RUNNER_IMAGE` | Runner container image to use | `louisgauthier/decompai-runner:1.0.0` |
| `DECOMPAI_RUNNER_BUILD` | Rebuild runner before tool execution | `false` |
| `DECOMPAI_HOST_ROOT` | Host path for workspace mounting | Current directory |
| `ANALYSIS_SESSIONS_ROOT` | Session storage directory | `/tmp/decompai_analysis_sessions` |
| `DEBUG` | Enable verbose logging | `false` |

These are loaded via [src/config.py:1-50]() using pydantic-settings.

Sources: [README.md:49-58](), [AGENTS.md:25-27]()

---

## Getting Help

When you encounter issues during development:

1. **Check existing documentation:**
   - [Troubleshooting](#11) for common issues
   - [Tool API Reference](#12.2) for tool-specific questions
   - [Configuration Reference](#12.3) for environment setup

2. **Review recent changes:**
   ```bash
   git log --oneline --graph --decorate --all
   ```

3. **Search existing issues:**
   Check GitHub issues for similar problems or questions

4. **Ask in pull requests:**
   Open a draft PR with your work-in-progress and ask for guidance

5. **Consult the test suite:**
   Look at `tests/` for examples of how to use various components

Sources: [README.md:184-189](), [AGENTS.md:1-27]()

---

