# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gui_agents/s1/__init__.py](gui_agents/s1/__init__.py)
- [models.md](models.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to Agent-S, an open-source framework for autonomous computer interaction through Agent-Computer Interface (ACI). It covers the mission, system architecture evolution, core components, and package structure.

For installation and configuration details, see [Installation and Setup](#1.1). For specific agent implementations, see [AgentS3 System (Current)](#3), [AgentS2.5 System](#7), [AgentS2 System (Hierarchical)](#6), or [AgentS1 System (Graph Search)](#8). For LMM infrastructure details, see [Core Infrastructure](#2).

**Sources:** [README.md:1-84]()

## What is Agent-S?

Agent-S is an open-source framework that enables autonomous interaction with computers through a unified Agent-Computer Interface. The system allows AI agents to control graphical user interfaces (GUIs) by:

1. **Observing** the computer screen via screenshots.
2. **Planning** actions using Large Multimodal Models (LMMs).
3. **Executing** actions through grounded coordinate-based interactions.
4. **Learning** from past experiences through memory systems.

The framework supports cross-platform operation (Linux, macOS, Windows) and has evolved through four major versions (S1, S2, S2.5, S3), each representing different architectural approaches to GUI automation.

**Key Achievements:**
- **OSWorld Benchmark**: 72.60% accuracy with Behavior Best-of-N (bBoN) - **First to surpass human performance** [README.md:6-61]().
- **WindowsAgentArena**: 56.6% accuracy with 3 rollouts [README.md:96]().
- **AndroidWorld**: 71.6% accuracy with 3 rollouts [README.md:96]().
- **Research Recognition**: ICLR 2025 (Agent S1), COLM 2025 (Agent S2), Best Paper Award at ICLR 2025 Agentic AI Workshop [README.md:64-68]().

**Sources:** [README.md:6](), [README.md:61-66](), [README.md:88-96]()

## Agent Architecture Evolution

Agent-S has evolved through four generations, each refining the approach to autonomous GUI interaction:

| Version | Module Path | Main Class | Key Methods | Architecture Type |
|---------|-------------|------------|-------------|-------------------|
| **S1** | `gui_agents/s1/agents/agent_s.py` | `GraphSearchAgent` | `predict()`, `expand()` | Hierarchical + Graph Search |
| **S2** | `gui_agents/s2/agents/agent_s.py` | `AgentS2` | `predict()`, `manager_step()`, `worker_step()` | Hierarchical + DAG Planning |
| **S2.5** | `gui_agents/s2_5/agents/agent_s.py` | `AgentS2_5` | `predict()`, `worker_step()` | Flat Architecture |
| **S3** | `gui_agents/s3/agents/agent_s.py` | `AgentS3` | `predict()`, `worker_step()` | Flat + CodeAgent |

### Version Evolution and Code Locations

```mermaid
graph TB
    subgraph S1["Agent S1 (ICLR 2025)"]
        S1Agent["GraphSearchAgent<br/>gui_agents/s1/agents/agent_s.py"]
        S1Manager["Manager<br/>gui_agents/s1/agents/manager.py"]
        S1Worker["Worker<br/>gui_agents/s1/agents/worker.py"]
        S1ACI["Platform ACIs<br/>gui_agents/aci/"]
    end
    
    subgraph S2["Agent S2 (COLM 2025)"]
        S2Agent["AgentS2<br/>gui_agents/s2/agents/agent_s.py"]
        S2Manager["Manager<br/>gui_agents/s2/agents/manager.py"]
        S2Worker["Worker<br/>gui_agents/s2/agents/worker.py"]
        S2ACI["OSWorldACI<br/>gui_agents/s2/agents/grounding.py"]
        S2KB["KnowledgeBase<br/>gui_agents/s2/memory/knowledge_base.py"]
    end
    
    subgraph S2_5["Agent S2.5 (Simplified)"]
        S2_5Agent["AgentS2_5<br/>gui_agents/s2_5/agents/agent_s.py"]
        S2_5Worker["Worker<br/>gui_agents/s2_5/agents/worker.py"]
        S2_5ACI["OSWorldACI<br/>gui_agents/s2_5/agents/grounding.py"]
    end
    
    subgraph S3["Agent S3 (Current SOTA)"]
        S3Agent["AgentS3<br/>gui_agents/s3/agents/agent_s.py"]
        S3Worker["Worker<br/>gui_agents/s3/agents/worker.py"]
        S3ACI["OSWorldACI<br/>gui_agents/s3/agents/grounding.py"]
        S3Code["CodeAgent<br/>gui_agents/s3/agents/code_agent.py"]
        S3LocalEnv["LocalEnv<br/>gui_agents/s3/utils/local_env.py"]
    end
    
    S1Agent -->|"Unified ACI"| S2Agent
    S2Agent -->|"Remove Manager"| S2_5Agent
    S2_5Agent -->|"Add Code Execution"| S3Agent
    
    S1ACI -.->|"Replaced by"| S2ACI
    S2Manager -.->|"Removed in"| S2_5Worker
    S2_5ACI -.->|"Extended with"| S3Code
```

**Entry Points:**
- `agent_s1` → [gui_agents/s1/cli_app.py:main()]()
- `agent_s2` → [gui_agents/s2/cli_app.py:main()]()
- `agent_s` → [gui_agents/s3/cli_app.py:main()]()

**Sources:** [README.md:58-68](), [setup.py:36-40]()

## System Architecture and Code Structure

### High-Level Architecture

Agent-S3 follows a layered architecture with clear separation between planning, grounding, and execution:

```mermaid
graph TB
    subgraph UserInterface["User Interface Layer"]
        CLI["agent_s command<br/>gui_agents/s3/cli_app.py"]
        SDK["Python SDK<br/>AgentS3 class"]
    end
    
    subgraph AgentLayer["Agent Layer"]
        AgentS3["AgentS3<br/>gui_agents/s3/agents/agent_s.py"]
        Worker["Worker<br/>gui_agents/s3/agents/worker.py"]
        Reflection["ReflectionAgent<br/>gui_agents/s3/agents/reflection_agent.py"]
    end
    
    subgraph GroundingLayer["Grounding & Execution Layer"]
        OSWorldACI["OSWorldACI<br/>gui_agents/s3/agents/grounding.py"]
        CodeAgent["CodeAgent<br/>gui_agents/s3/agents/code_agent.py"]
        LocalEnv["LocalEnv<br/>gui_agents/s3/utils/local_env.py"]
    end
    
    subgraph LLMLayer["LLM Infrastructure"]
        LMMAgent["LMMAgent<br/>gui_agents/s2_5/core/mllm.py"]
        LMMEngine["LMMEngine + Providers<br/>gui_agents/core/engine.py"]
    end
    
    subgraph ExecutionTargets["Execution Targets"]
        PyAutoGUI["pyautogui<br/>GUI Automation"]
        Subprocess["subprocess<br/>Code Execution"]
        Desktop["Desktop Environment"]
    end
    
    CLI --> AgentS3
    SDK --> AgentS3
    
    AgentS3 --> Worker
    Worker --> Reflection
    Worker --> OSWorldACI
    
    OSWorldACI --> CodeAgent
    CodeAgent --> LocalEnv
    
    Worker --> LMMAgent
    Reflection --> LMMAgent
    OSWorldACI --> LMMAgent
    
    LMMAgent --> LMMEngine
    
    OSWorldACI --> PyAutoGUI
    LocalEnv --> Subprocess
    PyAutoGUI --> Desktop
    Subprocess --> Desktop
```

### Key Component Locations

| Layer | Component | File Path | Primary Classes/Functions |
|-------|-----------|-----------|---------------------------|
| **Interface** | CLI Entry Point | `gui_agents/s3/cli_app.py` | `main()`, `run_agent()` |
| **Interface** | SDK | `gui_agents/s3/agents/agent_s.py` | `AgentS3` class |
| **Agent** | Main Orchestrator | `gui_agents/s3/agents/agent_s.py` | `AgentS3.predict()`, `worker_step()` |
| **Agent** | Action Generation | `gui_agents/s3/agents/worker.py` | `Worker.generate_next_action()` |
| **Agent** | Self-Correction | `gui_agents/s3/agents/reflection_agent.py` | `ReflectionAgent.generate()` |
| **Grounding** | Visual Grounding | `gui_agents/s3/agents/grounding.py` | `OSWorldACI`, `visual_grounding()`, `text_grounding()` |
| **Grounding** | Code Execution | `gui_agents/s3/agents/code_agent.py` | `CodeAgent.execute_code()` |
| **Grounding** | Local Environment | `gui_agents/s3/utils/local_env.py` | `LocalEnv.execute()` |
| **LLM** | Message Management | `gui_agents/s2_5/core/mllm.py` | `LMMAgent.generate()` |
| **LLM** | Provider Abstraction | `gui_agents/core/engine.py` | `LMMEngine`, `OpenAIEngine`, `AnthropicEngine`, etc. |

**Sources:** [setup.py:36-40](), [README.md:147-320](), [models.md:58-71]()

## Core Components

### Agent Implementations

Each agent version implements the core prediction interface with different internal architectures:

| Class | Location | Key Method | Architecture |
|-------|----------|------------|--------------|
| `GraphSearchAgent` | `gui_agents/s1/agents/agent_s.py` | `predict()` | Graph search with Manager-Worker hierarchy |
| `AgentS2` | `gui_agents/s2/agents/agent_s.py` | `predict()` | DAG planning with Manager-Worker hierarchy |
| `AgentS2_5` | `gui_agents/s2_5/agents/agent_s.py` | `predict()` | Flat architecture, Worker-only |
| `AgentS3` | `gui_agents/s3/agents/agent_s.py` | `predict()` | Flat architecture with CodeAgent |

**Sources:** [README.md:186-271]()

### Grounding Agents

Grounding agents translate high-level actions into executable code:

```mermaid
graph TB
    subgraph GroundingInterface["Grounding Agent Interface"]
        BaseACI["Agent-Computer Interface (ACI)"]
    end
    
    subgraph S1Grounding["S1 Platform-Specific Grounding"]
        MacACI["MacOSACI<br/>s1.agents.aci.mac_aci"]
        WinACI["WindowsACI<br/>s1.agents.aci.windows_aci"]
        LinACI["LinuxACI<br/>s1.agents.aci.linux_aci"]
    end
    
    subgraph UnifiedGrounding["S2/S2.5/S3 Unified Grounding"]
        OSWorldACI["OSWorldACI<br/>s2/s2_5/s3.agents.grounding"]
        
        VisualGround["visual_grounding()<br/>LMM coordinates"]
        TextGround["text_grounding()<br/>OCR + word search"]
        AgentActions["@agent_action decorated<br/>click, type, scroll, etc."]
    end
    
    BaseACI --> MacACI
    BaseACI --> WinACI
    BaseACI --> LinACI
    BaseACI --> OSWorldACI
    
    OSWorldACI --> VisualGround
    OSWorldACI --> TextGround
    OSWorldACI --> AgentActions
    
    VisualGround --> PyAutoCode["pyautogui.click(x, y)"]
    TextGround --> PyAutoCode
    AgentActions --> PyAutoCode
```

**Sources:** [README.md:185-241]()

### LMM Infrastructure

The `LMMAgent` class [gui_agents/s2_5/core/mllm.py:61]() provides a unified interface to multiple LMM providers:

| Component | Purpose | Supported Providers |
|-----------|---------|---------------------|
| `LMMAgent` | Message management, conversation history | All providers |
| `LMMEngine` | Abstract base class for provider implementations | N/A |
| `OpenAIEngine` | OpenAI API integration | GPT-4o, GPT-5, o1, o3 |
| `AnthropicEngine` | Anthropic API integration | Claude 3.5 Sonnet, Claude 4.5 Sonnet |
| `GeminiEngine` | Google Gemini integration | Gemini 2.0 Flash |
| `AzureOpenAIEngine` | Azure OpenAI integration | Azure-hosted models |
| `vLLMEngine` | Local model inference | Any vLLM-compatible model |
| `OpenRouterEngine` | OpenRouter API | Multiple providers |

**Sources:** [models.md:1-72]()

### Configuration Structure

Agent-S uses two primary configuration dictionaries for instantiation:

**`engine_params`** (Main Generation Model):
```python
engine_params = {
    "engine_type": 'openai', # Allowed Values: 'openai', 'anthropic', 'gemini', 'azure_openai', 'vllm', 'open_router'
    "model": 'gpt-5-2025-08-07', # Allowed Values: Any Vision and Language Model from the supported APIs
}
```

**Sources:** [models.md:47-50](), [README.md:199-230]()

## Deployment and Usage Modes

Agent-S3 supports multiple deployment configurations for different use cases:

### Deployment Options

| Mode | Description | Configuration | Use Case |
|------|-------------|---------------|----------|
| **Local Desktop** | Direct control of local machine | Standard CLI/SDK setup | Personal automation, testing |
| **OSWorld Benchmark** | Evaluation in controlled VM | `DesktopEnv` wrapper | Performance benchmarking |
| **WindowsAgentArena** | Windows VM evaluation | Azure deployment scripts | Windows-specific testing |
| **Cloud Deployment** | Remote execution | Simular Cloud platform | Production use, scalability |

### Execution Flow Overview

A typical Agent-S3 execution follows this high-level pattern:

```mermaid
graph LR
    Input["User Instruction"]
    Observe["Screenshot Capture"]
    Plan["Action Planning<br/>Worker + Reflection"]
    Ground["Coordinate Grounding<br/>OSWorldACI"]
    Execute["Execute Action<br/>PyAutoGUI or Code"]
    Update["Update Trajectory"]
    Check{"Task Complete?"}
    
    Input --> Observe
    Observe --> Plan
    Plan --> Ground
    Ground --> Execute
    Execute --> Update
    Update --> Check
    Check -->|No| Observe
    Check -->|Yes| Done["Done"]
```

**Key Execution Steps:**

1. **Observation**: `pyautogui.screenshot()` captures current screen state.
2. **Planning**: `AgentS3.predict()` generates next action via `Worker.generate_next_action()`.
3. **Grounding**: `OSWorldACI.assign_coordinates()` converts action to coordinates or code.
4. **Execution**: `exec()` runs generated PyAutoGUI code or `LocalEnv.execute()` runs code blocks.
5. **Iteration**: Process repeats until `done` action or error.

For detailed execution internals, see [AgentS3 System (Current)](#3) and [Worker and Reflection System](#3.2).

**Sources:** [README.md:140-320](), [gui_agents/s3/cli_app.py]()

## Package Structure and File Organization

### Directory Tree

```
gui-agents/
├── setup.py                          # Package configuration, entry points
├── README.md                         # Main documentation
├── models.md                         # LMM provider configuration
│
├── gui_agents/                       # Main package directory
│   ├── __init__.py
│   │
│   ├── core/                         # Shared LMM infrastructure
│   │   └── engine.py                 # LMMEngine, provider implementations
│   │
│   ├── s1/                           # Agent S1 (ICLR 2025)
│   │   ├── cli_app.py                # Entry: agent_s1
│   │   └── agents/
│   │       ├── agent_s.py            # GraphSearchAgent
│   │       ├── manager.py            # Manager with graph search
│   │       └── worker.py             # Worker with reflection
│   │
│   ├── s2/                           # Agent S2 (COLM 2025)
│   │   ├── cli_app.py                # Entry: agent_s2
│   │   ├── agents/
│   │   │   ├── agent_s.py            # AgentS2
│   │   │   └── grounding.py          # OSWorldACI
│   │   └── memory/
│   │       └── knowledge_base.py     # Episodic/narrative memory
│   │
│   ├── s2_5/                         # Agent S2.5 (Simplified)
│   │   ├── cli_app.py                # Entry: agent_s2_5
│   │   ├── core/
│   │   │   └── mllm.py               # LMMAgent class
│   │   └── agents/
│   │       ├── agent_s.py            # AgentS2_5
│   │       └── worker.py             # Worker (no manager)
│   │
│   └── s3/                           # Agent S3 (Current SOTA)
│       ├── cli_app.py                # Entry: agent_s (main)
│       ├── agents/
│       │   ├── agent_s.py            # AgentS3
│       │   ├── worker.py             # Worker
│       │   ├── reflection_agent.py   # ReflectionAgent
│       │   ├── code_agent.py         # CodeAgent
│       │   └── grounding.py          # OSWorldACI
│       └── utils/
│           └── local_env.py          # LocalEnv for code execution
```

### Console Scripts (setup.py)

The package defines the main CLI entry point via `setup.py:36-40`:

```python
entry_points={
    "console_scripts": [
        "agent_s=gui_agents.s3.cli_app:main",
    ],
}
```

**Sources:** [setup.py:1-56](), [README.md:104-111]()

## Installation and Usage

### PyPI Installation

```bash
pip install gui-agents
```

This installs the `gui_agents` package and registers the `agent_s` console script [setup.py:38]().

**Required System Dependencies:**
- `tesseract` OCR engine: `brew install tesseract` (macOS) [README.md:116]().

### CLI Usage

The `agent_s` command invokes `gui_agents.s3.cli_app:main()`:

```bash
agent_s --provider openai --model gpt-5-2025-08-07
```

For detailed parameter descriptions, see [Configuration Parameters](#5.3).

### SDK Usage

Basic Python SDK usage for AgentS3:

```python
from gui_agents.s3.agents.agent_s import AgentS3
from gui_agents.s3.agents.grounding import OSWorldACI

engine_params = {
    "engine_type": "openai",
    "model": "gpt-5-2025-08-07"
}

# Grounding agent initialization
grounding_agent = OSWorldACI(
    platform="linux",
    engine_params_for_generation=engine_params,
    # engine_params_for_grounding configuration omitted for brevity
)

agent = AgentS3(
    engine_params, 
    grounding_agent,
    platform="linux"
)
```

**Sources:** [README.md:229-323](), [models.md:44-56]()

## Platform Support and Detection

Agent-S supports three operating systems: Linux, Mac, and Windows [README.md:103]().

| Platform | Detection (`platform.system()`) | ACI Implementation |
|----------|--------------------------------|--------------------|
| **Linux** | `"Linux"` | `OSWorldACI` |
| **macOS** | `"Darwin"` | `OSWorldACI` |
| **Windows** | `"Windows"` | `OSWorldACI` |

**Sources:** [README.md:96-100](), [setup.py:27-33]()

## Related Documentation

- **Installation and Setup**: [Installation and Setup](#1.1)
- **Quick Start Guide**: [Quick Start Guide](#1.2)
- **Agent Versions Comparison**: [Agent Versions Comparison](#1.3)

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s1/__init__.py](gui_agents/s1/__init__.py)
- [gui_agents/s1/utils/query_perplexica.py](gui_agents/s1/utils/query_perplexica.py)
- [gui_agents/s2/utils/query_perplexica.py](gui_agents/s2/utils/query_perplexica.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides comprehensive installation and configuration instructions for the Agent-S framework, focusing on Agent S3 as the current production version. This includes package installation, API key configuration, grounding model setup, and optional components. For usage instructions after installation, see page [1.2]() (Quick Start Guide). For system architecture details, see page [3]() (AgentS3 System).

## Prerequisites and Platform Requirements

Agent-S is a cross-platform GUI automation framework with specific system requirements and platform considerations.

### System Requirements

| Requirement | Specification |
|-------------|---------------|
| **Python Version** | 3.9 to 3.12 |
| **Operating Systems** | Linux, macOS, Windows |
| **Display Configuration** | Single monitor (multi-monitor not supported) |
| **OCR Dependencies** | Tesseract OCR (via Homebrew/apt/chocolatey) |
| **Permissions** | Screen recording/accessibility permissions (OS-dependent) |

Sources: [setup.py:55](), [setup.py:45-47]()

### Critical Security Warnings

**Code Execution Risk**: Agent-S generates and executes Python code (via `pyautogui` and optionally via `LocalEnv`) directly on your computer. This includes:
- GUI automation commands (clicks, typing, keyboard shortcuts)
- Optional Python/Bash code execution when enabled
- File system access with the same permissions as the user running the agent

**Recommendation**: Only use Agent-S in trusted environments with trusted inputs. Consider sandboxed execution for untrusted tasks.

Sources: [setup.py:28](), [setup.py:32-33]()

### Platform-Specific Considerations

**macOS**: 
- Requires Xcode command line tools for `pyobjc` installation.
- Requires granting Accessibility and Screen Recording permissions in System Preferences.

**Windows**: 
- Requires Visual C++ build tools for `pywin32` compilation.
- Automatically installs `pywinauto` and `pywin32` for Windows automation APIs.

**Linux**: 
- Ensure `paddleocr` and `paddlepaddle` dependencies are satisfied for text detection.

Sources: [setup.py:27](), [setup.py:32-33](), [setup.py:20-21]()

## Package Installation

### Install via pip

Install the latest version of the `gui-agents` package (v0.3.2):

```bash
pip install gui-agents
```

For development installation from source with editable mode:

```bash
git clone https://github.com/simular-ai/Agent-S
cd Agent-S
pip install -e .
```

Sources: [setup.py:4-5]()

### Install Tesseract OCR

The `pytesseract` package requires the Tesseract OCR engine to be installed separately:

**macOS:**
```bash
brew install tesseract
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:**
Download and install from GitHub releases or use Chocolatey:
```bash
choco install tesseract
```

Sources: [setup.py:30](), [requirements.txt:17]()

### Dependency Overview Diagram

The following diagram maps the package dependencies defined in `setup.py` and `requirements.txt` to their functional roles within the Agent-S ecosystem.

```mermaid
graph TD
    subgraph "Core Package [gui-agents]"
        GUIAgents["gui-agents v0.3.2"]
    end
    
    subgraph "AI/ML Dependencies"
        OpenAI["openai"]
        Anthropic["anthropic"]
        Together["together"]
        GoogleGenAI["google-genai"]
    end
    
    subgraph "GUI Automation"
        PyAutoGUI["pyautogui"]
        Selenium["selenium"]
    end
    
    subgraph "OCR and Vision"
        PaddleOCR["paddleocr"]
        PaddlePaddle["paddlepaddle"]
        Pytesseract["pytesseract"]
    end
    
    subgraph "Platform-Specific"
        PyObjC["pyobjc (Darwin)"]
        PyWinAuto["pywinauto (Windows)"]
        PyWin32["pywin32 (Windows)"]
    end
    
    subgraph "Web Services"
        FastAPI["fastapi"]
        Uvicorn["uvicorn"]
        WebSockets["websockets"]
    end
    
    subgraph "Data Processing"
        NumPy["numpy"]
        Pandas["pandas"]
        ScikitLearn["scikit-learn"]
    end
    
    subgraph "CLI Entry Points"
        AgentSCLI["agent_s"]
    end
    
    GUIAgents --> OpenAI
    GUIAgents --> Anthropic
    GUIAgents --> Together
    GUIAgents --> GoogleGenAI
    
    GUIAgents --> PyAutoGUI
    GUIAgents --> Selenium
    
    GUIAgents --> PaddleOCR
    GUIAgents --> PaddlePaddle
    GUIAgents --> Pytesseract
    
    GUIAgents -.-> PyObjC
    GUIAgents -.-> PyWinAuto
    GUIAgents -.-> PyWin32
    
    GUIAgents --> FastAPI
    GUIAgents --> Uvicorn
    GUIAgents --> WebSockets
    
    GUIAgents --> NumPy
    GUIAgents --> Pandas
    GUIAgents --> ScikitLearn
    
    GUIAgents --> AgentSCLI
```

Sources: [setup.py:12-34](), [setup.py:36-40](), [requirements.txt:1-23]()

## API Key Configuration

### Environment Variables for LLM Providers

Configure API keys for your chosen LLM provider(s). Keys can be set in shell configuration files (`.bashrc`, `.zshrc`) or directly in Python scripts.

**Shell Configuration (Recommended):**
```bash
# OpenAI
export OPENAI_API_KEY=<YOUR_API_KEY>

# Anthropic
export ANTHROPIC_API_KEY=<YOUR_API_KEY>

# Gemini
export GEMINI_API_KEY=<YOUR_API_KEY>

# Perplexica (Optional Web Search)
export PERPLEXICA_URL="http://localhost:3000/api/search"
```

Sources: [gui_agents/s2/utils/query_perplexica.py:7-11](), [gui_agents/s1/utils/query_perplexica.py:8-12]()

## Grounding Model Setup

Agent-S requires a grounding model to translate natural language element descriptions into screen coordinates. The recommended model is UI-TARS.

### Grounding Model Configuration

When initializing agents via the CLI or SDK, you must specify grounding parameters that match your model's output coordinate space. The `grounding_width` and `grounding_height` parameters define the output coordinate resolution from the grounding model, which is then scaled to match your actual screen resolution.

| Parameter | Typical Value (UI-TARS) |
|-----------|-------------------------|
| `grounding_width` | 1920 or 1000 |
| `grounding_height` | 1080 or 1000 |

## Optional: Perplexica Web Knowledge Integration

Agent-S can integrate with Perplexica for web search capabilities. This enables agents to retrieve external knowledge during task execution.

### Perplexica Configuration

The integration relies on the `PERPLEXICA_URL` environment variable. The system expects a POST endpoint that accepts a JSON payload containing the query and history.

**Implementation Details:**
- **Function**: `query_to_perplexica(query)` [gui_agents/s2/utils/query_perplexica.py:5-6]()
- **Data Flow**:
    1. Retrieves URL from `os.getenv("PERPLEXICA_URL")` [gui_agents/s2/utils/query_perplexica.py:7]().
    2. Constructs a message with `focusMode: "webSearch"` [gui_agents/s2/utils/query_perplexica.py:14]().
    3. Sends a POST request via `requests.post(url, json=message)` [gui_agents/s2/utils/query_perplexica.py:16]().
    4. Returns the `message` field from the response JSON [gui_agents/s2/utils/query_perplexica.py:19]().

```mermaid
sequenceDiagram
    participant Agent as "Agent/KnowledgeBase"
    participant Utils as "query_to_perplexica"
    participant Env as "Environment Variables"
    participant Perp as "Perplexica API"

    Agent->>Utils: query_to_perplexica("What is Agent S?")
    Utils->>Env: os.getenv("PERPLEXICA_URL")
    Env-->>Utils: "http://localhost:3000/api/search"
    Utils->>Perp: POST /api/search {query, focusMode}
    Perp-->>Utils: 200 OK {message: "..."}
    Utils-->>Agent: "..."
```

Sources: [gui_agents/s2/utils/query_perplexica.py:5-26](), [gui_agents/s1/utils/query_perplexica.py:6-27]()

## Verification and Test Configuration

### Verify Installation

After successful installation, the `agent_s` CLI command should be available. This entry point is mapped to the `main` function in the S3 CLI application.

**CLI Mapping:**
- **Command**: `agent_s`
- **Target**: `gui_agents.s3.cli_app:main` [setup.py:38]()

### Initialization Flow

The following diagram bridges the Natural Language Space (User Intent) to the Code Entity Space (Classes/Functions) during the startup of an Agent-S session.

```mermaid
graph TB
    subgraph "User Input"
        CLI["agent_s --provider openai --model gpt-4o"]
    end

    subgraph "Entry Point [setup.py]"
        MainEntry["gui_agents.s3.cli_app:main"]
    end

    subgraph "Core Logic [gui_agents/s3/]"
        AgentS3["class AgentS3"]
        Worker["class Worker"]
    end

    subgraph "Interface [gui_agents/aci/]"
        OSWorldACI["class OSWorldACI"]
    end

    CLI --> MainEntry
    MainEntry --> AgentS3
    AgentS3 --> Worker
    AgentS3 --> OSWorldACI
```

Sources: [setup.py:36-40](), [gui_agents/s2/utils/query_perplexica.py:5-6]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gui_agents/s3/cli_app.py](gui_agents/s3/cli_app.py)
- [gui_agents/s3/utils/local_env.py](gui_agents/s3/utils/local_env.py)
- [models.md](models.md)

</details>



This guide provides immediate hands-on examples to get you running AgentS3 with minimal configuration. It covers both command-line interface (CLI) and Python SDK usage patterns with the simplest possible setup.

**Scope:** This page assumes you have already completed installation and API key configuration (see [Installation and Setup](#1.1) for those steps). For detailed configuration options and advanced features, see [Configuration Parameters](#5.3). For understanding the different agent versions available, see [Agent Versions Comparison](#1.3).

## Prerequisites Check

Before starting, verify you have:

| Requirement | Status Check | Notes |
|-------------|--------------|-------|
| Package installed | `pip show gui-agents` | Should show version 0.3.1 or later [[README.md:109-110]]() |
| API keys configured | Environment variables set | See [Installation and Setup](#1.1) [[README.md:120-126]]() |
| Grounding model endpoint | URL accessible | Required for visual grounding [[README.md:137-140]]() |
| Single monitor | Screen setup | Agent designed for single display [[README.md:101-101]]() |
| Tesseract installed | `tesseract --version` | Required by pytesseract for OCR [[README.md:116-116]]() |

**Sources:** [README.md:100-140]()

## CLI Quick Start

The `agent_s` command provides the fastest way to start using AgentS3. The CLI entry point is implemented in [gui_agents/s3/cli_app.py]().

### Minimal Command

```bash
agent_s \
    --provider openai \
    --model gpt-4o \
    --ground_provider huggingface \
    --ground_url http://localhost:8080 \
    --ground_model ui-tars-1.5-7b \
    --grounding_width 1920 \
    --grounding_height 1080
```

### Required Parameters Explained

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `--provider` | Main LLM provider for reasoning | `openai`, `anthropic`, `gemini` [[gui_agents/s3/cli_app.py:230-234]]() |
| `--model` | Main generation model name | `gpt-4o`, `claude-3-7-sonnet` [[gui_agents/s3/cli_app.py:241-245]]() |
| `--ground_provider` | Provider hosting grounding model | `huggingface`, `vllm`, `open_router` [[gui_agents/s3/cli_app.py:252-256]]() |
| `--ground_url` | Endpoint URL for grounding model | `http://localhost:8080` [[gui_agents/s3/cli_app.py:263-267]]() |
| `--ground_model` | Visual grounding model name | `ui-tars-1.5-7b` [[gui_agents/s3/cli_app.py:274-278]]() |
| `--grounding_width` | Output coordinate resolution width | `1920` (for UI-TARS-1.5-7B) [[gui_agents/s3/cli_app.py:285-289]]() |
| `--grounding_height` | Output coordinate resolution height | `1080` (for UI-TARS-1.5-7B) [[gui_agents/s3/cli_app.py:293-297]]() |

The `--grounding_width` and `--grounding_height` parameters must match the output coordinate space of your grounding model. UI-TARS-1.5-7B outputs coordinates in 1920×1080 space.

**Sources:** [gui_agents/s3/cli_app.py:229-297]()

### CLI Execution Flow

```mermaid
graph TB
    CLI["agent_s command"]
    Parser["argparse.ArgumentParser"]
    EngineParams["engine_params dict"]
    GroundParams["engine_params_for_grounding dict"]
    LocalEnv["LocalEnv (optional)"]
    OSWorldACI["OSWorldACI instance"]
    AgentS3["AgentS3 instance"]
    RunAgent["run_agent() loop"]
    Screenshot["pyautogui.screenshot()"]
    Predict["agent.predict()"]
    Exec["exec(code)"]
    
    CLI --> Parser
    Parser --> EngineParams
    Parser --> GroundParams
    Parser --> LocalEnv
    EngineParams --> AgentS3
    GroundParams --> OSWorldACI
    LocalEnv --> OSWorldACI
    OSWorldACI --> AgentS3
    AgentS3 --> RunAgent
    RunAgent --> Screenshot
    Screenshot --> Predict
    Predict --> Exec
    Exec --> RunAgent
    
    style AgentS3 stroke-width:3px
    style OSWorldACI stroke-width:2px
```

**Diagram: CLI Application Execution Flow** - Shows how command-line arguments flow through `main()` to instantiate components and enter the execution loop.

The CLI implementation follows this sequence:

1. **Argument Parsing** [gui_agents/s3/cli_app.py:228-319]() - Parse command-line flags into args namespace.
2. **Parameter Construction** [gui_agents/s3/cli_app.py:328-344]() - Build `engine_params` and `engine_params_for_grounding` dictionaries.
3. **Component Initialization** [gui_agents/s3/cli_app.py:347-369]() - Create `OSWorldACI` and `AgentS3` instances.
4. **Interactive Loop** [gui_agents/s3/cli_app.py:371-381]() - Prompt for queries and call `run_agent()`.
5. **Execution Loop** [gui_agents/s3/cli_app.py:155-226]() - 15-step maximum loop with screenshot capture and action execution via `exec(code[0])` [[gui_agents/s3/cli_app.py:215-215]]().

**Sources:** [gui_agents/s3/cli_app.py:155-386]()

### Interactive Features

The CLI includes pause/resume functionality for debugging:

- **Ctrl+C** - Pause agent execution to inspect state [[gui_agents/s3/cli_app.py:53-61]]().
- **Esc** - Resume agent workflow [[gui_agents/s3/cli_app.py:71-74]]().
- **Ctrl+C twice** - Exit application [[gui_agents/s3/cli_app.py:68-70]]().

This signal handling is implemented in [gui_agents/s3/cli_app.py:49-88]() using the `signal` module to catch `SIGINT`.

**Sources:** [gui_agents/s3/cli_app.py:20-88]()

## SDK Quick Start

The Python SDK provides programmatic control over AgentS3. Import the core classes from `gui_agents.s3.agents` and configure them with engine parameters.

### Basic SDK Example

```python
import pyautogui
import io
from gui_agents.s3.agents.agent_s import AgentS3
from gui_agents.s3.agents.grounding import OSWorldACI

# Configure main generation model
engine_params = {
    "engine_type": "openai",
    "model": "gpt-4o",
}

# Configure grounding model endpoint
engine_params_for_grounding = {
    "engine_type": "huggingface",
    "model": "ui-tars-1.5-7b",
    "base_url": "http://localhost:8080",
    "grounding_width": 1920,
    "grounding_height": 1080
}

# Initialize grounding agent
grounding_agent = OSWorldACI(
    env=None, 
    platform="linux",
    engine_params_for_generation=engine_params,
    engine_params_for_grounding=engine_params_for_grounding,
    width=1920,
    height=1080
)

# Initialize AgentS3
agent = AgentS3(
    engine_params,
    grounding_agent,
    platform="linux"
)

# Execute task step
screenshot = pyautogui.screenshot()
buffered = io.BytesIO()
screenshot.save(buffered, format="PNG")

obs = {"screenshot": buffered.getvalue()}
instruction = "Open terminal"
info, action = agent.predict(instruction=instruction, observation=obs)

# Execute the returned code string
exec(action[0])
```

**Sources:** [gui_agents/s3/cli_app.py:155-215](), [models.md:44-56]()

### SDK Component Architecture

```mermaid
graph TB
    EngineParams["engine_params<br/>{engine_type, model}"]
    GroundParams["engine_params_for_grounding<br/>{grounding_width, grounding_height}"]
    
    OSWorldACI["OSWorldACI<br/>gui_agents.s3.agents.grounding"]
    AgentS3["AgentS3<br/>gui_agents.s3.agents.agent_s"]
    
    LMMAgent["LMMAgent<br/>gui_agents.s2_5.core.mllm"]
    
    PyAutoGUI["pyautogui<br/>GUI automation"]
    Screenshot["screenshot bytes"]
    
    EngineParams --> AgentS3
    GroundParams --> OSWorldACI
    OSWorldACI --> AgentS3
    
    AgentS3 --> LMMAgent
    OSWorldACI --> LMMAgent
    
    Screenshot --> AgentS3
    OSWorldACI --> PyAutoGUI
    
    style AgentS3 stroke-width:3px
    style OSWorldACI stroke-width:2px
```

**Diagram: SDK Component Initialization** - Shows how engine parameters flow into agent components and their relationships. `AgentS3` and `OSWorldACI` both utilize `LMMAgent` for model interactions [[models.md:72-72]]().

**Sources:** [models.md:44-72](), [gui_agents/s3/cli_app.py:347-369]()

### Core Classes and Their Roles

| Class | Import Path | Primary Responsibility |
|-------|-------------|------------------------|
| `AgentS3` | `gui_agents.s3.agents.agent_s` | Main orchestrator, coordinates reasoning and action prediction [[gui_agents/s3/cli_app.py:15]]() |
| `OSWorldACI` | `gui_agents.s3.agents.grounding` | Visual grounding, coordinate generation, and action primitive implementation [[gui_agents/s3/cli_app.py:14]]() |
| `LocalEnv` | `gui_agents.s3.utils.local_env` | Environment for executing bash and python code [[gui_agents/s3/utils/local_env.py:73]]() |
| `LMMAgent` | `gui_agents.s2_5.core.mllm` | Wraps LLMs with message handling and provider-agnostic inference [[models.md:58-61]]() |

The `AgentS3.predict()` method is the main entry point, accepting an `instruction` string and an `observation` dictionary containing screenshot bytes. It returns a tuple of `(info, action)` where `action[0]` contains executable Python code [[gui_agents/s3/cli_app.py:184-184]]().

**Sources:** [gui_agents/s3/cli_app.py:14-16](), [gui_agents/s3/utils/local_env.py:73-78](), [models.md:58-72]()

## Understanding Agent Execution

When you run the agent (via CLI or SDK), it enters a perception-action loop that continues until task completion or the 15-step limit [[gui_agents/s3/cli_app.py:160]]().

### Execution Loop Diagram

```mermaid
graph TB
    Start["Start: run_agent()"]
    Screenshot["Capture screenshot<br/>pyautogui.screenshot()"]
    Resize["Resize screenshot<br/>Image.LANCZOS"]
    BytesIO["Convert to bytes<br/>io.BytesIO()"]
    Obs["Create obs dict<br/>obs['screenshot'] = bytes"]
    
    Predict["agent.predict()<br/>instruction, observation"]
    
    CheckDone{"Check action<br/>done/fail?"}
    CheckNext{"Check action<br/>next?"}
    CheckWait{"Check action<br/>wait?"}
    
    ShowDialog["Show completion dialog<br/>osascript/zenity"]
    Continue["Continue to next step"]
    Wait["time.sleep(5)"]
    Execute["exec(code[0])"]
    
    CheckStep{"Step < 15?"}
    
    Start --> Screenshot
    Screenshot --> Resize
    Resize --> BytesIO
    BytesIO --> Obs
    Obs --> Predict
    
    Predict --> CheckDone
    CheckDone -->|Yes| ShowDialog
    CheckDone -->|No| CheckNext
    CheckNext -->|Yes| Continue
    CheckNext -->|No| CheckWait
    CheckWait -->|Yes| Wait
    CheckWait -->|No| Execute
    
    ShowDialog --> End
    Continue --> CheckStep
    Wait --> CheckStep
    Execute --> CheckStep
    
    CheckStep -->|Yes| Screenshot
    CheckStep -->|No| End
    
    End["End"]
    
    style Predict stroke-width:3px
    style Execute stroke-width:2px
```

**Diagram: Agent Execution Loop** - Shows the 15-step perception-action cycle implemented in `run_agent()`.

**Sources:** [gui_agents/s3/cli_app.py:155-226]()

### Action Types

The agent can return several action types detected in the returned code string:

| Action Type | Detection | Behavior |
|-------------|-----------|----------|
| Task completion | `"done" in code[0].lower()` | Show completion dialog, exit loop [[gui_agents/s3/cli_app.py:186-196]]() |
| Task failure | `"fail" in code[0].lower()` | Show completion dialog, exit loop [[gui_agents/s3/cli_app.py:186-196]]() |
| Skip action | `"next" in code[0].lower()` | Continue to next step without execution [[gui_agents/s3/cli_app.py:198-199]]() |
| Wait for system | `"wait" in code[0].lower()` | Sleep 5 seconds, continue loop [[gui_agents/s3/cli_app.py:201-204]]() |
| GUI action | Otherwise | Execute code via `exec()`, continue loop [[gui_agents/s3/cli_app.py:208-216]]() |

**Sources:** [gui_agents/s3/cli_app.py:186-216]()

## Common Configuration Patterns

### Pattern 1: Local Code Execution Enabled

```bash
agent_s \
    --provider openai \
    --model gpt-4o \
    --ground_provider huggingface \
    --ground_url http://localhost:8080 \
    --ground_model ui-tars-1.5-7b \
    --grounding_width 1920 \
    --grounding_height 1080 \
    --enable_local_env
```

**Use case:** Tasks requiring file manipulation or data processing via `LocalEnv` [[gui_agents/s3/cli_app.py:307-311]]().

⚠️ **Security Warning:** `LocalController` executes arbitrary Python and Bash code locally. Only use in trusted environments [[gui_agents/s3/utils/local_env.py:6-11]]().

### Pattern 2: Custom Grounding Resolution

```bash
agent_s \
    --provider anthropic \
    --model claude-3-5-sonnet-20240620 \
    --ground_provider vllm \
    --ground_url http://your-vllm-endpoint:8000 \
    --ground_model ui-tars-72b \
    --grounding_width 1000 \
    --grounding_height 1000
```

**Use case:** Using models like UI-TARS-72B that expect a 1000x1000 coordinate space.

**Sources:** [gui_agents/s3/cli_app.py:285-297](), [models.md:29-33]()

## Configuration Parameter Flow

```mermaid
graph LR
    CLI["CLI Arguments<br/>--provider --model<br/>--ground_provider --ground_url"]
    
    EngineDict["engine_params dict<br/>line 328-334"]
    GroundDict["engine_params_for_grounding dict<br/>line 337-344"]
    
    LMMAgent1["LMMAgent (generation)<br/>Used by AgentS3"]
    LMMAgent2["LMMAgent (grounding)<br/>Used by OSWorldACI"]
    
    Worker["AgentS3 logic"]
    GroundModel["Grounding model<br/>UI-TARS"]
    
    CLI --> EngineDict
    CLI --> GroundDict
    
    EngineDict --> LMMAgent1
    GroundDict --> LMMAgent2
    
    LMMAgent1 --> Worker
    LMMAgent2 --> GroundModel
    
    style EngineDict stroke-width:2px
    style GroundDict stroke-width:2px
```

**Diagram: Configuration Flow** - Shows how CLI arguments are transformed into `engine_params` dictionaries that configure `LMMAgent` instances.

The configuration flow is:
1. CLI arguments parsed by `argparse` [[gui_agents/s3/cli_app.py:229-319]]().
2. Arguments packaged into `engine_params` dict [[gui_agents/s3/cli_app.py:328-334]]().
3. Separate `engine_params_for_grounding` dict created for the grounding agent [[gui_agents/s3/cli_app.py:337-344]]().
4. Dictionaries passed to `OSWorldACI` and `AgentS3` constructors [[gui_agents/s3/cli_app.py:354-369]]().

**Sources:** [gui_agents/s3/cli_app.py:228-369]()

---

# Page: Agent Versions Comparison

# Agent Versions Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gui_agents/s1/core/AgentS.py](gui_agents/s1/core/AgentS.py)
- [gui_agents/s1/core/Knowledge.py](gui_agents/s1/core/Knowledge.py)
- [gui_agents/s1/core/Manager.py](gui_agents/s1/core/Manager.py)
- [gui_agents/s1/core/Worker.py](gui_agents/s1/core/Worker.py)
- [gui_agents/s2/agents/agent_s.py](gui_agents/s2/agents/agent_s.py)
- [gui_agents/s2_5/agents/agent_s.py](gui_agents/s2_5/agents/agent_s.py)
- [gui_agents/s2_5/core/engine.py](gui_agents/s2_5/core/engine.py)
- [gui_agents/s2_5/core/mllm.py](gui_agents/s2_5/core/mllm.py)
- [gui_agents/s2_5/utils/common_utils.py](gui_agents/s2_5/utils/common_utils.py)
- [models.md](models.md)

</details>



## Purpose and Scope

This page compares the four generations of Agent-S: **S1** (GraphSearchAgent), **S2** (AgentS2), **S2.5** (AgentS2_5), and **S3** (AgentS3). Each version represents a distinct architectural approach to autonomous GUI interaction, evolving from complex hierarchical planning to minimalist flat architectures with advanced reflection and code execution capabilities.

---

## Architectural Evolution Overview

The following diagram illustrates how Agent-S evolved through four distinct architectural paradigms:

```mermaid
graph TB
    subgraph S1["AgentS1 (GraphSearchAgent)"]
        S1_Manager["Manager<br/>Plan Generation"]
        S1_DAG["DAG Creation"]
        S1_Graph["Graph Search Algorithm"]
        S1_Worker["Worker<br/>Action Execution"]
        S1_KB["KnowledgeBase<br/>Episodic + Narrative"]
        
        S1_Manager --> S1_DAG
        S1_DAG --> S1_Graph
        S1_Graph --> S1_Worker
        S1_KB -.-> S1_Manager
        S1_KB -.-> S1_Worker
    end
    
    subgraph S2["AgentS2 (Hierarchical DAG)"]
        S2_Manager["Manager<br/>Plan + DAG + Topo Sort"]
        S2_Worker["Worker<br/>Subtask Execution"]
        S2_Reflection["Reflection Agent"]
        S2_KB["KnowledgeBase<br/>+ Perplexica Search"]
        
        S2_Manager --> S2_Worker
        S2_Reflection -.-> S2_Worker
        S2_KB -.-> S2_Manager
        S2_KB -.-> S2_Worker
    end
    
    subgraph S2_5["AgentS2_5 (Flat)"]
        S25_Worker["Worker<br/>Direct Execution"]
        S25_Reflection["Reflection Agent"]
        
        S25_Worker --> S25_Reflection
    end
    
    subgraph S3["AgentS3 (Minimalist + Code)"]
        S3_Worker["Worker<br/>Direct Execution"]
        S3_Reflection["Reflection Agent"]
        S3_Code["CodeAgent<br/>Python/Bash"]
        S3_BBN["bBoN System<br/>BehaviorNarrator<br/>ComparativeJudge"]
        
        S3_Worker --> S3_Reflection
        S3_Worker -.-> S3_Code
        S3_Worker -.-> S3_BBN
    end
    
    S1 -.->|"Evolved to"| S2
    S2 -.->|"Simplified to"| S2_5
    S2_5 -.->|"Enhanced with"| S3
```

**Sources:** [gui_agents/s1/core/AgentS.py:82-150](), [gui_agents/s2/agents/agent_s.py:87-171](), [gui_agents/s2_5/agents/agent_s.py:48-82](), [README.md:61-71]()

---

## Version Comparison Matrix

| Feature | S1 (GraphSearch) | S2 (Hierarchical) | S2.5 (Flat) | S3 (Minimalist) |
|---------|------------------|-------------------|-------------|-----------------|
| **Main Class** | `GraphSearchAgent` | `AgentS2` | `AgentS2_5` | `AgentS3` |
| **Architecture** | Hierarchical | Hierarchical | Flat | Flat |
| **Planning** | Graph Search | DAG + Topological Sort | None (Direct) | None (Direct) |
| **Manager Component** | ✅ Yes | ✅ Yes | ❌ No | ❌ No |
| **Worker Component** | ✅ Yes | ✅ Yes | ✅ Yes | ✅ Yes |
| **Reflection Agent** | ❌ No | ✅ Yes | ✅ Yes | ✅ Yes |
| **Memory System** | Episodic + Narrative | Episodic + Narrative + Web | Minimal | None (Stateless) |
| **Grounding** | Platform-specific ACI | OSWorldACI | OSWorldACI | OSWorldACI |
| **Code Execution** | ❌ No | ❌ No | ❌ No | ✅ Yes (CodeAgent) |
| **Best-of-N** | ❌ No | ❌ No | ❌ No | ✅ Yes (bBoN) |
| **Knowledge Retrieval** | Optional (Perplexica) | Optional (Perplexica/LLM) | ❌ No | ❌ No |
| **Primary Use Case** | Complex multi-step tasks | General GUI automation | Fast inference tasks | SOTA performance |

**Sources:** [gui_agents/s1/core/AgentS.py:82-117](), [gui_agents/s2/agents/agent_s.py:87-128](), [gui_agents/s2_5/agents/agent_s.py:48-72](), [README.md:61-94]()

---

## Planning Architecture Comparison

The following diagram shows how each version handles planning and task decomposition:

```mermaid
graph LR
    subgraph Input["User Input"]
        Instruction["instruction: str"]
        Observation["observation: Dict"]
    end
    
    subgraph S1_Flow["S1: Graph Search"]
        S1_Plan["Manager.get_action_queue()"]
        S1_DAG_Gen["_generate_dag()"]
        S1_Graph_Search["Graph Search"]
        S1_Subtask["Pop Subtask from Queue"]
        S1_Execute["Worker.generate_next_action()"]
        
        S1_Plan --> S1_DAG_Gen
        S1_DAG_Gen --> S1_Graph_Search
        S1_Graph_Search --> S1_Subtask
        S1_Subtask --> S1_Execute
    end
    
    subgraph S2_Flow["S2: DAG Planning"]
        S2_Plan["Manager.get_action_queue()"]
        S2_DAG_Gen["_generate_dag()"]
        S2_Topo["_topological_sort()"]
        S2_Subtask["Pop Subtask from Queue"]
        S2_Execute["Worker.generate_next_action()"]
        
        S2_Plan --> S2_DAG_Gen
        S2_DAG_Gen --> S2_Topo
        S2_Topo --> S2_Subtask
        S2_Subtask --> S2_Execute
    end
    
    subgraph S2_5_Flow["S2.5/S3: Direct"]
        Direct_Execute["Worker.generate_next_action()"]
    end
    
    Instruction --> S1_Plan
    Instruction --> S2_Plan
    Instruction --> Direct_Execute
    
    Observation --> S1_Execute
    Observation --> S2_Execute
    Observation --> Direct_Execute
```

**Sources:** [gui_agents/s1/core/AgentS.py:187-210](), [gui_agents/s2/agents/agent_s.py:210-250](), [gui_agents/s2_5/agents/agent_s.py:84-93]()

---

## Component Architecture Details

### Manager Component (S1 and S2 Only)

The `Manager` class orchestrates high-level planning and exists only in S1 and S2:

```mermaid
graph TB
    subgraph S1_Manager["S1: Manager"]
        S1_Gen["generator_agent<br/>MANAGER_PROMPT"]
        S1_DAG["dag_translator_agent<br/>DAG_TRANSLATOR_PROMPT"]
        S1_KB_Mgr["KnowledgeBase"]
        
        S1_Gen --> S1_DAG
        S1_KB_Mgr -.-> S1_Gen
    end
    
    subgraph S2_Manager["S2: Manager"]
        S2_Gen["generator_agent<br/>COMBINED_MANAGER_PROMPT"]
        S2_DAG["dag_translator_agent<br/>DAG_TRANSLATOR_PROMPT"]
        S2_KB_Mgr["KnowledgeBase<br/>+ Web Search"]
        S2_Summ["Summarization Agents"]
        
        S2_Gen --> S2_DAG
        S2_KB_Mgr -.-> S2_Gen
        S2_Gen --> S2_Summ
    end
    
    subgraph S2_5_S3["S2.5 & S3: No Manager"]
        NoManager["Manager Removed<br/>Direct Worker Execution"]
    end
```

**Key Differences:**

| Aspect | S1 Manager | S2 Manager |
|--------|-----------|-----------|
| **System Prompt** | `PROCEDURAL_MEMORY.MANAGER_PROMPT` | `PROCEDURAL_MEMORY.COMBINED_MANAGER_PROMPT` |
| **Knowledge Retrieval** | Narrative experience only | Narrative + Web search fusion |
| **DAG Translation** | Basic | Enhanced with re-planning support |
| **Input** | Accessibility tree required | Screenshot-based (optional tree) |
| **Replan Support** | On failure with `failure_feedback` | On failure/completion tracking |

**Sources:** [gui_agents/s1/core/Manager.py:23-60](), [gui_agents/s2/agents/manager.py:25-72]()

### Worker Component (All Versions)

The `Worker` class exists in all versions but with varying complexity:

```mermaid
graph TB
    subgraph S1_Worker["S1: Worker"]
        S1_W_Gen["generator_agent"]
        S1_W_Refl["reflection_agent<br/>(Optional)"]
        S1_W_KB["KnowledgeBase<br/>Episodic retrieval"]
        
        S1_W_KB -.-> S1_W_Gen
        S1_W_Refl -.-> S1_W_Gen
    end
    
    subgraph S2_Worker["S2: Worker"]
        S2_W_Gen["generator_agent"]
        S2_W_Refl["reflection_agent<br/>(Default: On)"]
        S2_W_KB["KnowledgeBase<br/>Episodic retrieval"]
        
        S2_W_KB -.-> S2_W_Gen
        S2_W_Refl -.-> S2_W_Gen
    end
    
    subgraph S2_5_Worker["S2.5: Worker"]
        S25_W_Gen["generator_agent"]
        S25_W_Refl["reflection_agent<br/>(Default: On)"]
        S25_W_Traj["Trajectory Management<br/>max_trajectory_length"]
        
        S25_W_Refl -.-> S25_W_Gen
        S25_W_Traj --> S25_W_Gen
    end
    
    subgraph S3_Worker["S3: Worker"]
        S3_W_Gen["generator_agent"]
        S3_W_Refl["reflection_agent<br/>(Default: On)"]
        S3_W_Traj["Trajectory Management<br/>max_trajectory_length"]
        S3_W_Code["CodeAgent<br/>Python/Bash execution"]
        
        S3_W_Refl -.-> S3_W_Gen
        S3_W_Traj --> S3_W_Gen
        S3_W_Gen -.-> S3_W_Code
    end
```

**Worker Method Comparison:**

| Method | S1 | S2 | S2.5 | S3 |
|--------|----|----|------|-----|
| **`generate_next_action()`** | ✅ | ✅ | ✅ | ✅ |
| **`reset()`** | ✅ | ✅ | ✅ | ✅ |
| **`flush_messages()`** | ✅ | ✅ | ❌ | ❌ |
| **Subtask Context** | Receives `subtask`, `subtask_info` | Receives `subtask`, `subtask_info` | ❌ Not applicable | ❌ Not applicable |
| **Reflection** | Optional via `enable_reflection` | Default enabled | Default enabled | Default enabled |
| **Knowledge Base** | ✅ Episodic retrieval | ✅ Episodic retrieval | ❌ No | ❌ No |

**Sources:** [gui_agents/s1/core/Worker.py:17-60](), [gui_agents/s2/agents/worker.py:23-72](), [gui_agents/s2_5/agents/worker.py:23-82]()

---

## Memory System Evolution

```mermaid
graph TB
    subgraph S1_Memory["S1 & S2: Full Memory System"]
        Episodic["Episodic Memory<br/>episodic_memory.json<br/>Subtask-level experience"]
        Narrative["Narrative Memory<br/>narrative_memory.json<br/>Task-level summaries"]
        Embeddings["Embeddings Cache<br/>embeddings.pkl<br/>Similarity search"]
        WebKnowledge["Web Knowledge (S2 only)<br/>perplexica_rag_knowledge.json"]
        
        Episodic --> Embeddings
        Narrative --> Embeddings
        WebKnowledge -.-> Narrative
    end
    
    subgraph S2_5_Memory["S2.5: Minimal Memory"]
        NoMemory["No Persistent Memory<br/>Stateless execution"]
    end
    
    subgraph S3_Memory["S3: Stateless"]
        S3_NoMemory["No Memory System<br/>Pure stateless inference"]
    end
```

**Memory File Locations:**

| Version | Episodic | Narrative | Web Knowledge | Embeddings |
|---------|----------|-----------|---------------|------------|
| **S1** | `kb_s1/{platform}/episodic_memory.json` | `kb_s1/{platform}/narrative_memory.json` | ❌ | `kb_s1/{platform}/embeddings.pkl` |
| **S2** | `kb_s2/{platform}/episodic_memory.json` | `kb_s2/{platform}/narrative_memory.json` | ✅ `perplexica_rag_knowledge.json` | `kb_s2/{platform}/embeddings.pkl` |
| **S2.5** | ❌ | ❌ | ❌ | ❌ |
| **S3** | ❌ | ❌ | ❌ | ❌ |

**Sources:** [gui_agents/s1/core/Knowledge.py:42-50](), [gui_agents/s2/agents/agent_s.py:135-140](), [gui_agents/s2/core/knowledge.py:34-45]()

---

## Grounding Agent Differences

The grounding layer (ACI) evolved from platform-specific to unified:

```mermaid
graph TB
    subgraph S1_Grounding["S1: Platform-Specific ACIs"]
        S1_Base["ACI Base Class"]
        S1_Mac["MacOSACI"]
        S1_Win["WindowsACI"]
        S1_Linux["LinuxACI"]
        
        S1_Base --> S1_Mac
        S1_Base --> S1_Win
        S1_Base --> S1_Linux
    end
    
    subgraph S2_S3_Grounding["S2/S2.5/S3: Unified OSWorldACI"]
        Unified["OSWorldACI<br/>Cross-platform abstraction"]
        Visual["Visual Grounding<br/>LMM coordinates"]
        Text["Text Grounding<br/>OCR + LMM"]
        Actions["@agent_action decorators<br/>Platform detection at runtime"]
        
        Unified --> Visual
        Unified --> Text
        Unified --> Actions
    end
```

**Key Distinctions:**

| Aspect | S1 | S2/S2.5/S3 |
|--------|-------|------------|
| **Grounding Agent** | Platform-specific (MacOSACI, WindowsACI, LinuxACI) | Unified `OSWorldACI` |
| **Tree Usage** | Heavy reliance on `linearize_and_annotate_tree()` | Minimal (screenshot-first approach) |
| **Observation Type** | `a11y_tree` or `mixed` | `screenshot` primary, tree optional |

**Sources:** [gui_agents/s1/core/AgentS.py:18-26](), [gui_agents/s2/agents/agent_s.py:21-48](), [gui_agents/s2_5/agents/agent_s.py:11-30]()

---

## Prediction Loop Comparison

### Hierarchical Versions (S1 and S2)

```mermaid
graph TD
    Start["predict(instruction, observation)"]
    
    CheckReplan{"requires_replan?"}
    Planning["Manager.get_action_queue()"]
    DAG["Generate DAG + Topological Sort"]
    
    CheckSubtask{"needs_next_subtask?"}
    PopSubtask["Pop subtask from queue"]
    
    WorkerExecute["Worker.generate_next_action()"]
    
    CheckAction{"Action Type?"}
    Done["Return DONE"]
    Fail["Set requires_replan = True"]
    Normal["Return action code"]
    
    Start --> CheckReplan
    CheckReplan -->|Yes| Planning
    Planning --> DAG
    DAG --> CheckSubtask
    CheckReplan -->|No| CheckSubtask
    
    CheckSubtask -->|Yes| PopSubtask
    PopSubtask --> WorkerExecute
    CheckSubtask -->|No| WorkerExecute
    
    WorkerExecute --> CheckAction
    CheckAction -->|DONE| Done
    CheckAction -->|FAIL| Fail
    CheckAction -->|Normal| Normal
    
    Fail -.-> CheckReplan
```

**Sources:** [gui_agents/s1/core/AgentS.py:187-294](), [gui_agents/s2/agents/agent_s.py:210-337]()

### Flat Versions (S2.5 and S3)

```mermaid
graph TD
    Start["predict(instruction, observation)"]
    Direct["Worker.generate_next_action()"]
    Execute["Parse and return action code"]
    
    Start --> Direct
    Direct --> Execute
```

**Sources:** [gui_agents/s2_5/agents/agent_s.py:84-93]()

---

## Knowledge Base Initialization

S1 and S2 download initial knowledge bases from GitHub releases:

```python
# S1 Knowledge Base Download
self.local_kb_path = os.path.join(self.memory_root_path, self.memory_folder_name)
if not os.path.exists(self.local_kb_path):
    download_kb_data(version="s1", release_tag=kb_release_tag, download_dir=self.local_kb_path, platform=self.platform)
```

```python
# S2 Knowledge Base Download
if use_default_kb:
    if not os.path.exists(os.path.join(self.local_kb_path, self.platform)):
        download_kb_data(version="s2", release_tag=kb_release_tag, download_dir=self.local_kb_path, platform=self.platform)
```

**Sources:** [gui_agents/s1/core/AgentS.py:123-148](), [gui_agents/s2/agents/agent_s.py:135-160]()

---

## Embedding Engine Support

S1 and S2 use embedding engines for similarity search in knowledge retrieval:

| Version | Supported Engines | Implementation Class |
|---------|-------------------|----------------------|
| **S1** | OpenAI | `OpenAIEmbeddingEngine` |
| **S2** | OpenAI, Gemini, Azure | `OpenAIEmbeddingEngine`, `GeminiEmbeddingEngine`, `AzureOpenAIEmbeddingEngine` |
| **S2.5** | N/A | N/A |
| **S3** | N/A | N/A |

**Sources:** [gui_agents/s1/core/Knowledge.py:33-39](), [gui_agents/s2/agents/agent_s.py:162-169]()

---

## Performance and Complexity Trade-offs

- **S1 (GraphSearch)**: High complexity due to graph search and hierarchical planning. Best for multi-step tasks requiring explicit logic.
- **S2 (Hierarchical DAG)**: Refined hierarchy with DAG-based planning and extensive knowledge base support.
- **S2.5 (Flat)**: Minimalist architecture optimized for inference speed on benchmarks like OSWorld.
- **S3 (Current SOTA)**: Enhanced flat architecture with **CodeAgent** and **bBoN** (Behavior Best-of-N), achieving **72.6%** on OSWorld, surpassing human performance.

**Sources:** [README.md:6-24](), [README.md:61-71]()

---

## Version-Specific Constructor Parameters

### S1: GraphSearchAgent
```python
GraphSearchAgent(
    engine_params: Dict,
    grounding_agent: ACI,
    platform: str = platform.system().lower(),
    action_space: str = "pyatuogui",
    observation_type: str = "mixed",
    search_engine: Optional[str] = None,
    memory_root_path: str = os.getcwd(),
    memory_folder_name: str = "kb_s1",
    kb_release_tag: str = "v0.2.2"
)
```
**Sources:** [gui_agents/s1/core/AgentS.py:85-109]()

### S2: AgentS2
```python
AgentS2(
    engine_params: Dict,
    grounding_agent: ACI,
    platform: str = platform.system().lower(),
    action_space: str = "pyautogui",
    observation_type: str = "mixed",
    search_engine: Optional[str] = None,
    memory_root_path: str = os.getcwd(),
    use_default_kb: bool = False,
    memory_folder_name: str = "kb_s2",
    kb_release_tag: str = "v0.2.2",
    embedding_engine_type: str = "openai",
    embedding_engine_params: Dict = {}
)
```
**Sources:** [gui_agents/s2/agents/agent_s.py:90-120]()

### S2.5: AgentS2_5
```python
AgentS2_5(
    engine_params: Dict,
    grounding_agent: ACI,
    platform: str = platform.system().lower(),
    max_trajectory_length: int = 8,
    enable_reflection: bool = True
)
```
**Sources:** [gui_agents/s2_5/agents/agent_s.py:51-67]()

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/core/engine.py](gui_agents/s2/core/engine.py)
- [gui_agents/s2/core/mllm.py](gui_agents/s2/core/mllm.py)
- [gui_agents/s3/core/engine.py](gui_agents/s3/core/engine.py)
- [gui_agents/s3/core/mllm.py](gui_agents/s3/core/mllm.py)
- [tests/test_providers.py](tests/test_providers.py)

</details>



The Core Infrastructure consists of shared components used across all Agent-S versions (S1, S2, S2.5, S3). These components provide abstraction layers for Large Multimodal Model (LMM) integration, GUI grounding and action execution, memory management, and external service integration. The infrastructure enables agent implementations to remain independent of specific LMM providers, operating system platforms, and external service implementations.

## Infrastructure Overview

The core infrastructure is organized into four primary subsystems:

| Subsystem | Primary Components | Purpose |
|-----------|-------------------|---------|
| **LMM Infrastructure** | `LMMEngine`, `LMMAgent` | Unified interface for multiple LMM providers with message management |
| **Grounding Infrastructure** | `ACI`, `OSWorldACI` | Platform-agnostic GUI element detection and action execution |
| **Memory Infrastructure** | `KnowledgeBase`, `ProceduralMemory` | Experience storage and retrieval across agent versions |
| **External Services** | Perplexica, OCR, Embeddings | Web search, text extraction, and semantic similarity |

```mermaid
graph TB
    subgraph "Agent Implementations"
        S1["AgentS1"]
        S2["AgentS2"]
        S2_5["AgentS2_5"]
        S3["AgentS3"]
    end
    
    subgraph "Core Infrastructure"
        direction TB
        
        subgraph "LMM Infrastructure"
            LMMAgent["LMMAgent<br/>Message Management"]
            LMMEngine["LMMEngine<br/>Provider Abstraction"]
        end
        
        subgraph "Grounding Infrastructure"
            ACI["ACI Base Class"]
            OSWorldACI["OSWorldACI<br/>Visual + Text Grounding"]
        end
        
        subgraph "Memory Infrastructure"
            KB["KnowledgeBase"]
            ProcMem["PROCEDURAL_MEMORY"]
        end
        
        subgraph "External Services"
            Perplexica["Perplexica Search"]
            OCR["PaddleOCR"]
            Embeddings["Embedding Engines"]
        end
    end
    
    subgraph "Provider APIs"
        OpenAI["OpenAI"]
        Anthropic["Anthropic"]
        Gemini["Gemini"]
        Azure["Azure"]
        vLLM["vLLM"]
        HF["HuggingFace"]
        OR["OpenRouter"]
        Parasail["Parasail"]
        Ollama["Ollama"]
        DeepSeek["DeepSeek"]
        Qwen["Qwen"]
    end
    
    S1 --> LMMAgent
    S2 --> LMMAgent
    S2_5 --> LMMAgent
    S3 --> LMMAgent
    
    S1 --> ACI
    S2 --> OSWorldACI
    S2_5 --> OSWorldACI
    S3 --> OSWorldACI
    
    S2 --> KB
    S2_5 --> ProcMem
    S3 --> ProcMem
    
    LMMAgent --> LMMEngine
    LMMEngine --> OpenAI
    LMMEngine --> Anthropic
    LMMEngine --> Gemini
    LMMEngine --> Azure
    LMMEngine --> vLLM
    LMMEngine --> HF
    LMMEngine --> OR
    LMMEngine --> Parasail
    LMMEngine --> Ollama
    LMMEngine --> DeepSeek
    LMMEngine --> Qwen
    
    OSWorldACI --> LMMAgent
    OSWorldACI --> OCR
    
    KB --> Embeddings
    KB --> Perplexica
```

Sources: [gui_agents/s2/core/engine.py:1-486](), [gui_agents/s3/core/mllm.py:17-102](), [gui_agents/s2/agents/grounding.py:1-601]()

This page provides an overview of the core infrastructure. For detailed documentation on specific subsystems, see:
- **LMM System**: [LMM Engine Architecture](#2.1), [LMM Provider Integration](#2.2), [LMMAgent Message Management](#2.3)
- **Grounding System**: [Agent-Computer Interface (ACI)](#4), [OSWorldACI Implementation](#4.1), [Visual and Text Grounding](#4.2)
- **Memory System**: [Memory Systems and Knowledge Base](#6.4), [Procedural Memory and Prompts](#3.6)
- **External Services**: [Perplexica Search Integration](#10.1), [OCR Services](#10.2), [Embedding Engines](#10.3)

## LMM Infrastructure

The LMM Infrastructure provides a two-layer architecture for Large Multimodal Model integration with provider abstraction and unified conversation management. This enables all agent versions to interact with 10+ LMM providers through a single interface.

### Architecture Layers

```mermaid
graph TB
    subgraph "Application Layer"
        AS25["AgentS2_5"]
        AS2["AgentS2"]  
        AS1["AgentS1"]
        WORKER["Worker"]
        MANAGER["Manager"]
    end
    
    subgraph "Conversation Management Layer"
        LMM_AGENT["LMMAgent<br/>Unified Interface"]
        MESSAGES["messages[]<br/>Conversation History"]
        FACTORY["Engine Factory<br/>engine_type selection"]
    end
    
    subgraph "Engine Abstraction Layer"
        BASE_ENGINE["LMMEngine<br/>Abstract Base Class"]
        
        subgraph "Generation Engines"
            OPENAI_GEN["LMMEngineOpenAI"]
            ANTHROPIC_GEN["LMMEngineAnthropic"]
            AZURE_GEN["LMMEngineAzureOpenAI"]
            GEMINI_GEN["LMMEngineGemini"]
            VLLM_GEN["LMMEnginevLLM"]
            HF_GEN["LMMEngineHuggingFace"]
            OR_GEN["LMMEngineOpenRouter"]
            PARASAIL_GEN["LMMEngineParasail"]
        end
        
        subgraph "Embedding Engines"
            OPENAI_EMB["OpenAIEmbeddingEngine"]
            GEMINI_EMB["GeminiEmbeddingEngine"]
            AZURE_EMB["AzureOpenAIEmbeddingEngine"]
        end
    end
    
    subgraph "Provider APIs"
        OPENAI_API["OpenAI API"]
        ANTHROPIC_API["Anthropic API"]
        GOOGLE_API["Google Gemini API"]
        AZURE_API["Azure OpenAI"]
        VLLM_API["vLLM Server"]
        HF_API["HuggingFace Inference"]
        OR_API["OpenRouter API"]
        PARASAIL_API["Parasail API"]
        OLLAMA_API["Ollama (OpenAI-compatible)"]
        DEEPSEEK_API["DeepSeek (OpenAI-compatible)"]
    end
    
    AS25 --> LMM_AGENT
    AS2 --> LMM_AGENT
    AS1 --> LMM_AGENT
    WORKER --> LMM_AGENT
    MANAGER --> LMM_AGENT
    
    LMM_AGENT --> FACTORY
    LMM_AGENT --> MESSAGES
    FACTORY --> BASE_ENGINE
    
    BASE_ENGINE --> OPENAI_GEN
    BASE_ENGINE --> ANTHROPIC_GEN
    BASE_ENGINE --> AZURE_GEN
    BASE_ENGINE --> GEMINI_GEN
    BASE_ENGINE --> VLLM_GEN
    BASE_ENGINE --> HF_GEN
    BASE_ENGINE --> OR_GEN
    BASE_ENGINE --> PARASAIL_GEN
    
    BASE_ENGINE --> OPENAI_EMB
    BASE_ENGINE --> GEMINI_EMB
    BASE_ENGINE --> AZURE_EMB
    
    OPENAI_GEN --> OPENAI_API
    ANTHROPIC_GEN --> ANTHROPIC_API
    GEMINI_GEN --> GOOGLE_API
    AZURE_GEN --> AZURE_API
    VLLM_GEN --> VLLM_API
    HF_GEN --> HF_API
    OR_GEN --> OR_API
    PARASAIL_GEN --> PARASAIL_API
    
    OPENAI_EMB --> OPENAI_API
    GEMINI_EMB --> GOOGLE_API
    AZURE_EMB --> AZURE_API
```

Sources: [gui_agents/s3/core/engine.py:15-16](), [gui_agents/s3/core/mllm.py:17-106]()

### Engine Class Hierarchy

The `LMMEngine` class serves as the abstract base class for all provider implementations. Each concrete engine implements the `generate()` method for text generation, and specialized embedding engines implement `get_embeddings()`:

```mermaid
classDiagram
    class LMMEngine {
        <<abstract>>
    }
    
    class LMMEngineOpenAI {
        +model: str
        +base_url: str
        +api_key: str
        +llm_client: OpenAI
        +generate(messages, temperature, max_new_tokens) str
    }
    
    class LMMEngineAnthropic {
        +model: str
        +thinking: bool
        +api_key: str
        +llm_client: Anthropic
        +generate(messages, temperature, max_new_tokens) str
        +generate_with_thinking(messages, ...) str
    }
    
    class LMMEngineAzureOpenAI {
        +model: str
        +azure_endpoint: str
        +api_version: str
        +api_key: str
        +generate(messages, temperature, max_new_tokens) str
    }
    
    class OpenAIEmbeddingEngine {
        +model: str
        +api_key: str
        +get_embeddings(text) ndarray
    }
    
    LMMEngine <|-- LMMEngineOpenAI
    LMMEngine <|-- LMMEngineAnthropic
    LMMEngine <|-- LMMEngineAzureOpenAI
    LMMEngine <|-- OpenAIEmbeddingEngine
    LMMEngine <|-- GeminiEmbeddingEngine
    LMMEngine <|-- LMMEngineGemini
    LMMEngine <|-- LMMEnginevLLM
    LMMEngine <|-- LMMEngineHuggingFace
    LMMEngine <|-- LMMEngineOpenRouter
    LMMEngine <|-- LMMEngineParasail
    LMMEngine <|-- AzureOpenAIEmbeddingEngine
```

Sources: [gui_agents/s3/core/engine.py:15-16](), [gui_agents/s2/core/engine.py:22-54](), [gui_agents/s3/core/engine.py:19-68](), [gui_agents/s3/core/engine.py:71-152]()

### Conversation Management with LMMAgent

The `LMMAgent` class provides the unified interface for conversation management and engine selection. It handles provider-specific message formatting and maintains conversation history. Recent updates to `LMMAgent` in S3 include specific logic for **Ollama**, **DeepSeek**, and **Qwen** by wrapping `LMMEngineOpenAI` with custom endpoints [gui_agents/s3/core/mllm.py:38-100]().

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `__init__()` | Initialize with engine and system prompt | `engine_params`, `system_prompt`, `engine` |
| `add_message()` | Add user/assistant message with optional images | `text_content`, `image_content`, `role` |
| `get_response()` | Generate response from current conversation | `temperature`, `max_new_tokens` |
| `reset()` | Clear conversation history except system prompt | None |
| `encode_image()` | Convert image to base64 for API calls | `image_content` |

The engine selection uses a factory pattern based on `engine_type` [gui_agents/s3/core/mllm.py:21-102]().

```mermaid
graph LR
    subgraph "LMMAgent Factory Pattern"
        INIT["LMMAgent.__init__()"]
        ENGINE_PARAMS["engine_params<br/>{'engine_type': str}"]
        
        subgraph "Engine Type Selection"
            OPENAI_TYPE["'openai'"]
            ANTHROPIC_TYPE["'anthropic'"]
            OLLAMA_TYPE["'ollama'"]
            DEEPSEEK_TYPE["'deepseek'"]
            QWEN_TYPE["'qwen'"]
        end
        
        subgraph "Engine Instantiation"
            OPENAI_ENGINE["LMMEngineOpenAI"]
            ANTHROPIC_ENGINE["LMMEngineAnthropic"]
            OLLAMA_WRAP["OpenAI Wrapper (OLLAMA_HOST)"]
            DEEPSEEK_WRAP["OpenAI Wrapper (DEEPSEEK_ENDPOINT)"]
            QWEN_WRAP["OpenAI Wrapper (QWEN_ENDPOINT)"]
        end
    end
    
    INIT --> ENGINE_PARAMS
    ENGINE_PARAMS --> OPENAI_TYPE
    ENGINE_PARAMS --> ANTHROPIC_TYPE
    ENGINE_PARAMS --> OLLAMA_TYPE
    ENGINE_PARAMS --> DEEPSEEK_TYPE
    ENGINE_PARAMS --> QWEN_TYPE
    
    OPENAI_TYPE --> OPENAI_ENGINE
    ANTHROPIC_TYPE --> ANTHROPIC_ENGINE
    OLLAMA_TYPE --> OLLAMA_WRAP
    DEEPSEEK_TYPE --> DEEPSEEK_WRAP
    QWEN_TYPE --> QWEN_WRAP
```

Sources: [gui_agents/s3/core/mllm.py:17-102](), [gui_agents/s3/core/mllm.py:175-276](), [tests/test_providers.py:22-70]()

For detailed information on LMM engines and message formatting, see [LMM Engine Architecture](#2.1), [LMM Provider Integration](#2.2), and [LMMAgent Message Management](#2.3).

## Grounding Infrastructure

The Grounding Infrastructure provides platform-agnostic GUI interaction through the Agent-Computer Interface (ACI). The `OSWorldACI` class implements visual and text grounding strategies to translate natural language descriptions into executable coordinates and actions.

### ACI Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `ACI` base class | [gui_agents/s2/agents/grounding.py:19-22]() | Abstract interface for platform-specific implementations |
| `OSWorldACI` | [gui_agents/s2/agents/grounding.py:159-601]() | Cross-platform grounding with visual and text strategies |
| `@agent_action` decorator | [gui_agents/s2/agents/grounding.py:25-27]() | Marks executable agent actions |
| Visual grounding | [gui_agents/s2/agents/grounding.py:194-210]() | LMM-based coordinate generation from descriptions |
| Text grounding | [gui_agents/s2/agents/grounding.py:250-291]() | OCR-based coordinate generation from text phrases |

### Dual Grounding Strategy

The `OSWorldACI` uses two complementary grounding approaches:

**Visual Grounding** ([gui_agents/s2/agents/grounding.py:194-210]()): Uses an LMM to identify GUI elements from natural language descriptions. The `generate_coords()` method sends the screenshot and description to the grounding model, which returns (x, y) coordinates.

**Text Grounding** ([gui_agents/s2/agents/grounding.py:250-291]()): Uses OCR (pytesseract) to detect word-level bounding boxes, then uses an LMM to identify the target phrase. The `generate_text_coords()` method supports alignment (`start`, `end`, or `center`) for precise text selection.

Sources: [gui_agents/s2/agents/grounding.py:159-174](), [gui_agents/s2/agents/grounding.py:397-408](), [gui_agents/s2/agents/grounding.py:30-47]()

For detailed documentation on the grounding system, see [Agent-Computer Interface (ACI)](#4), [Visual and Text Grounding](#4.2), and [Agent Action Primitives](#4.3).

## Memory Infrastructure

The Memory Infrastructure provides experience storage and retrieval mechanisms. Agent versions S2, S2.5, and S3 use the `PROCEDURAL_MEMORY` class to store prompts for different agent roles, while S2 additionally uses a `KnowledgeBase` for episodic and narrative memory.

### Procedural Memory

The `PROCEDURAL_MEMORY` class contains static prompt templates for:
- **Worker prompts**: Action generation instructions used by Worker agents in all versions.
- **Manager prompts**: Task decomposition and planning used by Manager agents in S2.
- **Reflection prompts**: Self-evaluation and critique used by Reflection agents in S2, S2.5, and S3.
- **Evaluation prompts**: Trajectory scoring used by comparative judges in S3.

### KnowledgeBase (S2 Only)

The `KnowledgeBase` class in S2 maintains two types of memory:
- **Episodic Memory**: Stores successful action sequences with screenshots and outcomes.
- **Narrative Memory**: Stores high-level task summaries and insights.

For detailed documentation on memory systems, see [Memory Systems and Knowledge Base](#6.4) and [Procedural Memory and Prompts](#3.6).

## External Service Integration

The Core Infrastructure integrates with external services for enhanced capabilities:

### OCR Services

- **PaddleOCR Server**: Remote OCR service for text extraction from screenshots.
- **Tesseract (pytesseract)**: Local OCR for word-level bounding box generation [gui_agents/s2/agents/grounding.py:213-247]().

### Embedding Engines

Three embedding engine implementations for semantic similarity search in memory retrieval:

| Engine | Class | Environment Variable |
|--------|-------|---------------------|
| OpenAI | `OpenAIEmbeddingEngine` | `OPENAI_API_KEY` |
| Gemini | `GeminiEmbeddingEngine` | `GEMINI_API_KEY` |
| Azure | `AzureOpenAIEmbeddingEngine` | `AZURE_OPENAI_API_KEY`, `OPENAI_API_VERSION`, `AZURE_OPENAI_ENDPOINT` |

Sources: [gui_agents/s2/core/engine.py:22-148](), [gui_agents/s2/agents/grounding.py:213-247]()

## Message Format Handling

The `LMMAgent` handles provider-specific message formatting within the `add_message()` method. Each provider requires different formats for multimodal content. S3's `LMMAgent` includes specialized handling for Anthropic's `thinking` mode [gui_agents/s3/core/engine.py:100-110]() and OpenAI's role alternation requirements [gui_agents/s3/core/mllm.py:183-228]().

For detailed provider-specific message format handling, see [LMMAgent Message Management](#2.3).

## Error Handling and Resilience

### Retry Mechanisms

All engine implementations use `@backoff.on_exception` decorators for resilient API calls. The retry mechanism handles common API errors such as `APIConnectionError`, `APIError`, and `RateLimitError` [gui_agents/s3/core/engine.py:39-41](), [gui_agents/s3/core/engine.py:88-90]().

Configuration parameters are resolved with fallback to environment variables:

```python
# Pattern used in LMMEngineOpenAI
api_key = self.api_key or os.getenv("OPENAI_API_KEY")
if api_key is None:
    raise ValueError("An API Key needs to be provided...")
```

Sources: [gui_agents/s3/core/engine.py:43-47](), [gui_agents/s3/core/engine.py:92-96]()

For detailed configuration, see [Configuration Parameters](#5.3).

---

# Page: LMM Engine Architecture

# LMM Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/core/engine.py](gui_agents/s2/core/engine.py)
- [gui_agents/s2/core/mllm.py](gui_agents/s2/core/mllm.py)
- [gui_agents/s3/core/engine.py](gui_agents/s3/core/engine.py)
- [gui_agents/s3/core/mllm.py](gui_agents/s3/core/mllm.py)
- [tests/test_providers.py](tests/test_providers.py)

</details>



## Purpose and Scope

This document describes the `LMMEngine` class hierarchy in the Agent-S framework, which provides a provider-agnostic abstraction layer for interacting with Large Multimodal Models (LMMs). The engine architecture separates the concerns of model invocation from agent logic, enabling the framework to support multiple LLM providers including OpenAI, Anthropic, Google Gemini, Azure OpenAI, vLLM, HuggingFace, OpenRouter, Parasail, Ollama, DeepSeek, and Qwen.

The `LMMEngine` handles both **generation tasks** (chat completion) and **embedding tasks** (vector representation). For information about how these engines are utilized by agents for message management and conversation state, see [LMMAgent Message Management [2.3]](gui_agents/s3/core/mllm.py).

**Sources:** [gui_agents/s2/core/engine.py:1-486](), [gui_agents/s3/core/engine.py:1-354]()

## Engine Class Hierarchy

The engine architecture follows an object-oriented design where a base `LMMEngine` class serves as the interface, and provider-specific implementations inherit from it. Each engine encapsulates the API client, authentication, and request formatting logic for its respective provider.

```mermaid
graph TB
    LMMEngine["LMMEngine<br/>(Base Interface)"]
    
    subgraph "Generation Engines"
        LMMEngineOpenAI["LMMEngineOpenAI"]
        LMMEngineAnthropic["LMMEngineAnthropic"]
        LMMEngineGemini["LMMEngineGemini"]
        LMMEngineAzureOpenAI["LMMEngineAzureOpenAI"]
        LMMEnginevLLM["LMMEnginevLLM"]
        LMMEngineHuggingFace["LMMEngineHuggingFace"]
        LMMEngineOpenRouter["LMMEngineOpenRouter"]
        LMMEngineParasail["LMMEngineParasail"]
    end
    
    subgraph "Embedding Engines"
        OpenAIEmbeddingEngine["OpenAIEmbeddingEngine"]
        GeminiEmbeddingEngine["GeminiEmbeddingEngine"]
        AzureOpenAIEmbeddingEngine["AzureOpenAIEmbeddingEngine"]
    end
    
    LMMEngine --> LMMEngineOpenAI
    LMMEngine --> LMMEngineAnthropic
    LMMEngine --> LMMEngineGemini
    LMMEngine --> LMMEngineAzureOpenAI
    LMMEngine --> LMMEnginevLLM
    LMMEngine --> LMMEngineHuggingFace
    LMMEngine --> LMMEngineOpenRouter
    LMMEngine --> LMMEngineParasail
    LMMEngine --> OpenAIEmbeddingEngine
    LMMEngine --> GeminiEmbeddingEngine
    LMMEngine --> AzureOpenAIEmbeddingEngine
```

**Sources:** [gui_agents/s2/core/engine.py:18-19](), [gui_agents/s3/core/engine.py:15-16]()

## Generation Engines

Generation engines implement the `generate()` method to produce text completions from chat messages. Each engine adapts to its provider's specific API format while presenting a unified interface to the agent layer.

### Provider Overview

| Engine Class | Provider | Primary Use Case | Key Features |
|--------------|----------|------------------|--------------|
| `LMMEngineOpenAI` | OpenAI / Ollama / DeepSeek / Qwen | GPT-4o, Llama3, DeepSeek-Coder | Supports custom base URLs, organization IDs |
| `LMMEngineAnthropic` | Anthropic | Claude 3.5/3.7 models | Support for `thinking` mode (Claude 3.7) |
| `LMMEngineGemini` | Google Gemini | Gemini 1.5 Pro/Flash | OpenAI-compatible endpoint integration |
| `LMMEngineAzureOpenAI` | Azure OpenAI | Enterprise deployments | Version management, endpoint URLs |
| `LMMEnginevLLM` | vLLM | Self-hosted models | Repetition penalty and Top-P support |
| `LMMEngineHuggingFace` | HuggingFace TGI | Custom model endpoints | Uses `HF_TOKEN` and fixed `"tgi"` model |
| `LMMEngineOpenRouter` | OpenRouter | Multi-provider aggregation | Unified access via OpenRouter API |
| `LMMEngineParasail` | Parasail | Parasail-hosted models | Fixed base URL for Parasail API |

**Sources:** [gui_agents/s3/core/engine.py:19-354](), [gui_agents/s3/core/mllm.py:18-102]()

### Common Engine Patterns

All generation engines follow consistent patterns for initialization, error handling, and API interaction:

```mermaid
graph LR
    Init["LMMEngine.__init__()<br/>model, api_key, base_url"]
    Generate["LMMEngine.generate()<br/>messages, temperature"]
    EnvVar["os.getenv()<br/>Fallback Logic"]
    Client["self.llm_client<br/>Lazy Initialization"]
    Backoff["@backoff.on_exception<br/>RateLimitError, APIError"]
    Response["Text Response<br/>String"]
    
    Init --> EnvVar
    Generate --> Client
    Generate --> Backoff
    Client --> Backoff
    Backoff --> Response
```

**Sources:** [gui_agents/s3/core/engine.py:42-68](), [gui_agents/s3/core/engine.py:91-122]()

#### Lazy Client Initialization

Engines delay client instantiation until the first `generate()` call to ensure that environment variables are correctly loaded and to avoid unnecessary overhead:

```python
# gui_agents/s3/core/engine.py:49-55
if not self.llm_client:
    if not self.base_url:
        self.llm_client = OpenAI(api_key=api_key, organization=organization)
    else:
        self.llm_client = OpenAI(
            base_url=self.base_url, api_key=api_key, organization=organization
        )
```

#### API Key Resolution

Engines prioritize constructor parameters over environment variables for authentication:

```python
# gui_agents/s3/core/engine.py:43-47
api_key = self.api_key or os.getenv("OPENAI_API_KEY")
if api_key is None:
    raise ValueError(
        "An API Key needs to be provided in either the api_key parameter or as an environment variable named OPENAI_API_KEY"
    )
```

### Provider-Specific Implementation Details

#### LMMEngineOpenAI

This engine is used not only for OpenAI but also for other providers following the OpenAI API specification, such as Ollama, DeepSeek, and Qwen.

- **Ollama Integration:** `LMMAgent` configures `LMMEngineOpenAI` with `OLLAMA_HOST` (defaulting to `/v1` suffix) and `api_key="ollama"` [gui_agents/s3/core/mllm.py:38-55]().
- **DeepSeek Integration:** Configures `base_url="https://api.deepseek.com/v1"` and uses `DEEPSEEK_API_KEY` [gui_agents/s3/core/mllm.py:56-77]().
- **Qwen Integration:** Configures `base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"` and uses `QWEN_API_KEY` [gui_agents/s3/core/mllm.py:78-100]().

#### LMMEngineAnthropic

The Anthropic engine handles system prompts specifically by separating them from the message list and supports the Claude 3.7 "thinking" feature.

- **Thinking Mode:** When `thinking=True`, the engine uses `thinking={"type": "enabled", "budget_tokens": 4096}` and extracts thoughts from the response [gui_agents/s3/core/engine.py:100-110]().
- **Generate with Thinking:** `generate_with_thinking()` returns a formatted string containing both `<thoughts>` and `<answer>` tags [gui_agents/s3/core/engine.py:128-152]().

#### LMMEngineAzureOpenAI

Requires `api_version` and `azure_endpoint`. It tracks cost based on total tokens used during generation [gui_agents/s3/core/engine.py:194-241]().

## Embedding Engines

Embedding engines implement `get_embeddings()` to convert text into vector representations. These are primarily defined in the S2 core for memory retrieval.

### Embedding Provider Comparison

| Engine Class | Provider | Default Model | Output Format |
|--------------|----------|---------------|---------------|
| `OpenAIEmbeddingEngine` | OpenAI | `text-embedding-3-small` | `np.ndarray` |
| `GeminiEmbeddingEngine` | Google Gemini | `text-embedding-004` | `np.ndarray` |
| `AzureOpenAIEmbeddingEngine` | Azure OpenAI | `text-embedding-3-small` | `np.ndarray` |

**Sources:** [gui_agents/s2/core/engine.py:22-147]()

### Embedding Engine Architecture

```mermaid
graph TB
    Input["Text Input<br/>(str)"]
    
    subgraph "gui_agents/s2/core/engine.py"
        OAI["OpenAIEmbeddingEngine"]
        GEM["GeminiEmbeddingEngine"]
        AZ["AzureOpenAIEmbeddingEngine"]
    end
    
    subgraph "SDK Clients"
        OAIClient["OpenAI().embeddings"]
        GEMClient["genai.Client().models.embed_content"]
        AZClient["AzureOpenAI().embeddings"]
    end
    
    Output["np.ndarray"]
    
    Input --> OAI
    Input --> GEM
    Input --> AZ
    
    OAI --> OAIClient
    GEM --> GEMClient
    AZ --> AZClient
    
    OAIClient --> Output
    GEMClient --> Output
    AZClient --> Output
```

## Error Handling and Retry Logic

All engines employ exponential backoff for transient failures using the `@backoff.on_exception` decorator.

| Error Type | Retry Strategy | Max Duration | Use Case |
|------------|----------------|--------------|----------|
| `APIConnectionError` | Exponential backoff | 60 seconds | Network timeouts/disconnects |
| `APIError` | Exponential backoff | 60 seconds | General provider-side errors |
| `RateLimitError` | Exponential backoff | 60 seconds | API Quota exhaustion |

**Sources:** [gui_agents/s3/core/engine.py:39-41](), [gui_agents/s3/core/engine.py:88-90]()

## LMMAgent Integration

The `LMMAgent` class acts as the primary consumer of `LMMEngine`. It manages the selection of the correct engine based on `engine_params` and handles message history formatting.

```mermaid
sequenceDiagram
    participant App as Application Logic
    participant Agent as LMMAgent (s3/core/mllm.py)
    participant Engine as LMMEngine (s3/core/engine.py)
    
    App->>Agent: __init__(engine_params)
    Note over Agent: Selects Engine Class<br/>based on engine_type
    Agent->>Engine: Instantiate specific engine
    App->>Agent: add_message(text, image)
    Agent->>Agent: encode_image()
    App->>Agent: generate()
    Agent->>Engine: generate(self.messages)
    Engine-->>Agent: return string
    Agent-->>App: return string
```

**Sources:** [gui_agents/s3/core/mllm.py:18-106](), [gui_agents/s3/core/mllm.py:115-121](), [gui_agents/s3/core/mllm.py:227-234]()

---

# Page: LMM Provider Integration

# LMM Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/core/engine.py](gui_agents/s2/core/engine.py)
- [gui_agents/s2/core/mllm.py](gui_agents/s2/core/mllm.py)
- [gui_agents/s3/core/engine.py](gui_agents/s3/core/engine.py)
- [gui_agents/s3/core/mllm.py](gui_agents/s3/core/mllm.py)
- [tests/test_providers.py](tests/test_providers.py)

</details>



## Purpose and Scope

This document details the specific Large Multimodal Model (LMM) provider implementations supported by Agent-S. Each provider implementation is a concrete engine class that interfaces with external LMM APIs (OpenAI, Anthropic, Gemini, etc.) or local inference servers (vLLM, HuggingFace).

For information about the abstract `LMMEngine` base class and how providers are selected, see [LMM Engine Architecture](#2.1). For information about how conversation history and messages are managed across providers, see [LMMAgent Message Management](#2.3).

**Sources:** [gui_agents/s3/core/engine.py:1-486](), [gui_agents/s3/core/mllm.py:1-107]()

---

## Supported Providers Overview

Agent-S supports several distinct LMM provider implementations, including specialized configurations for Ollama, DeepSeek, and Qwen via OpenAI-compatible interfaces.

| Provider | Engine Class | API Type | Primary Use Case |
|----------|--------------|----------|-----------------|
| OpenAI | `LMMEngineOpenAI` | Cloud API | GPT-4V, GPT-4o, o-series models |
| Anthropic | `LMMEngineAnthropic` | Cloud API | Claude 3.x series with thinking mode |
| Gemini | `LMMEngineGemini` | Cloud API | Gemini 1.5/2.0 via OpenAI-compatible endpoint |
| Azure OpenAI | `LMMEngineAzureOpenAI` | Cloud API | Enterprise OpenAI deployments |
| vLLM | `LMMEnginevLLM` | Self-hosted | Local inference server for open models |
| HuggingFace | `LMMEngineHuggingFace` | Self-hosted | HuggingFace TGI endpoints |
| OpenRouter | `LMMEngineOpenRouter` | Aggregator API | Multi-provider routing service |
| Parasail | `LMMEngineParasail` | Cloud API | Parasail-hosted models |
| Ollama | `LMMEngineOpenAI` | Local | Local inference via `OLLAMA_HOST` |
| DeepSeek | `LMMEngineOpenAI` | Cloud API | DeepSeek-V3/R1 via compatible API |
| Qwen | `LMMEngineOpenAI` | Cloud API | Qwen models via DashScope |

**Sources:** [gui_agents/s3/core/engine.py:15-486](), [gui_agents/s3/core/mllm.py:17-102]()

---

## Provider Engine Architecture

The following diagram maps provider names to their corresponding engine implementations and shows how they inherit from the `LMMEngine` base class.

### Diagram: Provider Implementation Hierarchy

```mermaid
graph TB
    LMMEngine["LMMEngine<br/>(Base Class)"]
    
    subgraph "Cloud Provider Engines"
        OpenAI["LMMEngineOpenAI<br/>engine.py:19-69"]
        Anthropic["LMMEngineAnthropic<br/>engine.py:71-153"]
        Gemini["LMMEngineGemini<br/>engine.py:155-212"]
        AzureOpenAI["LMMEngineAzureOpenAI<br/>engine.py:254-309"]
        OpenRouter["LMMEngineOpenRouter<br/>engine.py:214-252"]
        Parasail["LMMEngineParasail<br/>engine.py:393-425"]
    end
    
    subgraph "Self-Hosted Engines"
        vLLM["LMMEnginevLLM<br/>engine.py:311-355"]
        HuggingFace["LMMEngineHuggingFace<br/>engine.py:357-391"]
    end
    
    LMMEngine --> OpenAI
    LMMEngine --> Anthropic
    LMMEngine --> Gemini
    LMMEngine --> AzureOpenAI
    LMMEngine --> OpenRouter
    LMMEngine --> Parasail
    LMMEngine --> vLLM
    LMMEngine --> HuggingFace
    
    OpenAI -.->|"Uses"| OpenAIClient["openai.OpenAI"]
    Anthropic -.->|"Uses"| AnthropicClient["anthropic.Anthropic"]
    Gemini -.->|"Uses OpenAI-compatible"| OpenAIClient
    AzureOpenAI -.->|"Uses"| AzureClient["openai.AzureOpenAI"]
    OpenRouter -.->|"Uses OpenAI-compatible"| OpenAIClient
    Parasail -.->|"Uses OpenAI-compatible"| OpenAIClient
    vLLM -.->|"Uses OpenAI-compatible"| OpenAIClient
    HuggingFace -.->|"Uses OpenAI-compatible"| OpenAIClient
```

**Sources:** [gui_agents/s3/core/engine.py:15-425]()

---

## Provider Instantiation Flow

The `LMMAgent` class selects and instantiates the appropriate engine based on the `engine_type` parameter. For providers like Ollama, DeepSeek, and Qwen, it configures the `LMMEngineOpenAI` with specific base URLs.

### Diagram: Engine Selection Logic

```mermaid
graph TB
    Start["LMMAgent.__init__()"]
    
    CheckType{"engine_params<br/>['engine_type']"}
    
    OpenAI["LMMEngineOpenAI"]
    Anthropic["LMMEngineAnthropic"]
    Azure["LMMEngineAzureOpenAI"]
    vLLM["LMMEnginevLLM"]
    HF["LMMEngineHuggingFace"]
    Gemini["LMMEngineGemini"]
    OR["LMMEngineOpenRouter"]
    Parasail["LMMEngineParasail"]
    
    subgraph "OpenAI Compatible Wrappers"
        Ollama["Set OLLAMA_HOST<br/>-> LMMEngineOpenAI"]
        DeepSeek["Set DeepSeek URL<br/>-> LMMEngineOpenAI"]
        Qwen["Set DashScope URL<br/>-> LMMEngineOpenAI"]
    end
    
    Start --> CheckType
    
    CheckType -->|"'openai'"| OpenAI
    CheckType -->|"'anthropic'"| Anthropic
    CheckType -->|"'azure'"| Azure
    CheckType -->|"'vllm'"| vLLM
    CheckType -->|"'huggingface'"| HF
    CheckType -->|"'gemini'"| Gemini
    CheckType -->|"'open_router'"| OR
    CheckType -->|"'parasail'"| Parasail
    CheckType -->|"'ollama'"| Ollama
    CheckType -->|"'deepseek'"| DeepSeek
    CheckType -->|"'qwen'"| Qwen
```

**Sources:** [gui_agents/s3/core/mllm.py:18-102](), [tests/test_providers.py:22-68]()

---

## Authentication and Configuration

Each provider requires specific authentication credentials. All engines support fallback to environment variables.

### Authentication Configuration Table

| Provider | Required `engine_params` Keys | Environment Variables | Notes |
|----------|------------------------------|----------------------|-------|
| **OpenAI** | `model`, optional: `api_key`, `organization` | `OPENAI_API_KEY`, `OPENAI_ORG_ID` | Standard OpenAI API |
| **Anthropic** | `model`, optional: `api_key`, `thinking` | `ANTHROPIC_API_KEY` | `thinking=True` enables Claude 3.7+ thinking mode |
| **Gemini** | `model`, optional: `api_key`, `base_url` | `GEMINI_API_KEY`, `GEMINI_ENDPOINT_URL` | Requires OpenAI-compatible endpoint URL |
| **Azure OpenAI** | `model`, optional: `api_key`, `api_version`, `azure_endpoint` | `AZURE_OPENAI_API_KEY`, `OPENAI_API_VERSION`, `AZURE_OPENAI_ENDPOINT` | All three parameters required |
| **Ollama** | `model`, `base_url` | `OLLAMA_HOST` | Automatically appends `/v1` if missing [gui_agents/s3/core/mllm.py:43-47]() |
| **DeepSeek** | `model`, optional: `api_key` | `DEEPSEEK_API_KEY`, `DEEPSEEK_ENDPOINT_URL` | Defaults to `https://api.deepseek.com/v1` [gui_agents/s3/core/mllm.py:62-65]() |
| **Qwen** | `model`, optional: `api_key` | `QWEN_API_KEY`, `QWEN_ENDPOINT_URL` | Defaults to DashScope endpoint [gui_agents/s3/core/mllm.py:84-86]() |

**Sources:** [gui_agents/s3/core/engine.py:19-425](), [gui_agents/s3/core/mllm.py:18-102]()

---

## Provider-Specific Implementation Details

### OpenAI (`LMMEngineOpenAI`)

The OpenAI engine implements standard OpenAI API calls. It now includes support for `organization` IDs and a `temperature` override for models like `o3` that may require specific values.

**Code Location:** [gui_agents/s3/core/engine.py:19-69]()

**Sources:** [gui_agents/s3/core/engine.py:19-69]()

---

### Anthropic (`LMMEngineAnthropic`)

The Anthropic engine supports Claude 3.7 Sonnet's extended thinking capabilities.

**Key Features:**
- **Thinking Mode:** When `thinking` is enabled, it uses a budget of 4096 tokens [gui_agents/s3/core/engine.py:106]().
- **Generate with Thinking:** `generate_with_thinking` returns a response wrapped in `<thoughts>` and `<answer>` tags [gui_agents/s3/core/engine.py:149-152]().

**Sources:** [gui_agents/s3/core/engine.py:71-153]()

---

### Azure OpenAI (`LMMEngineAzureOpenAI`)

The Azure OpenAI engine tracks token usage and estimates costs.

**Cost Tracking:**
```python
# Lines 306-308
total_tokens = completion.usage.total_tokens
self.cost += 0.02 * ((total_tokens + 500) / 1000)
return completion.choices[0].message.content
```

**Sources:** [gui_agents/s3/core/engine.py:254-309]()

---

### vLLM (`LMMEnginevLLM`)

The vLLM engine is designed for locally hosted models, utilizing a `repetition_penalty` to improve generation quality.

**vLLM-Specific Parameters:**
```python
# Lines 346-353
completion = self.llm_client.chat.completions.create(
    model=self.model,
    messages=messages,
    max_tokens=max_new_tokens if max_new_tokens else 4096,
    temperature=temperature,
    top_p=top_p,
    extra_body={"repetition_penalty": repetition_penalty},
)
```

**Sources:** [gui_agents/s3/core/engine.py:311-355]()

---

## Error Handling and Retry Logic

All provider engines use the `@backoff.on_exception` decorator to handle `APIConnectionError`, `APIError`, and `RateLimitError` with exponential backoff for up to 60 seconds.

**Sources:** [gui_agents/s3/core/engine.py:39-41](), [gui_agents/s3/core/engine.py:88-90]()

---

## Embedding Engines

Agent-S provides specialized embedding engines in `gui_agents/s2/core/engine.py` for semantic similarity tasks.

| Engine Class | Provider | Default Model | Task Type |
|-------------|----------|---------------|-----------|
| `OpenAIEmbeddingEngine` | OpenAI | `text-embedding-3-small` | Standard |
| `GeminiEmbeddingEngine` | Gemini | `text-embedding-004` | `SEMANTIC_SIMILARITY` |
| `AzureOpenAIEmbeddingEngine` | Azure | `text-embedding-3-small` | Standard |

**Sources:** [gui_agents/s2/core/engine.py:22-147]()

---

## Summary

The LMM provider integration layer in Agent-S provides a unified abstraction across a wide range of cloud and local providers. By standardizing on OpenAI-compatible interfaces for most providers (Ollama, DeepSeek, Qwen, vLLM, etc.), the framework ensures that adding support for new models is primarily a configuration task within the `LMMAgent` initialization logic.

**Sources:** [gui_agents/s3/core/engine.py:1-486](), [gui_agents/s3/core/mllm.py:1-107]()

---

# Page: LMMAgent Message Management

# LMMAgent Message Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/core/engine.py](gui_agents/s2/core/engine.py)
- [gui_agents/s2/core/mllm.py](gui_agents/s2/core/mllm.py)
- [gui_agents/s3/core/engine.py](gui_agents/s3/core/engine.py)
- [gui_agents/s3/core/mllm.py](gui_agents/s3/core/mllm.py)
- [tests/test_providers.py](tests/test_providers.py)

</details>



**Purpose**: This document details the `LMMAgent` class, which manages conversation history, image encoding, and provider-specific message formatting for all Large Multimodal Models (LMMs) in Agent-S. For information about the underlying LMM engine implementations, see [LMM Provider Integration](#2.2).

**Scope**: This page covers message list management (`self.messages`), base64 image encoding, role inference, provider-specific message formatting (OpenAI, Anthropic, Gemini, DeepSeek, etc.), and the interface between agents and LMM engines.

---

## Architecture Overview

The `LMMAgent` class serves as a conversation manager that sits between agent components (Worker, Manager, grounding models) and the underlying `LMMEngine` implementations. It maintains stateful message history and abstracts away provider-specific formatting differences.

```mermaid
graph TB
    subgraph "Agent Components"
        Worker["Worker<br/>(action generation)"]
        Manager["Manager<br/>(planning)"]
        GroundingModel["Grounding Model<br/>(coordinate generation)"]
        ReflectionAgent["Reflection Agent"]
    end
    
    subgraph "LMMAgent Layer"
        LMMAgent["LMMAgent<br/>gui_agents/s3/core/mllm.py"]
        Messages["self.messages: List[Dict]<br/>(conversation history)"]
        Encoder["encode_image()<br/>(base64 conversion)"]
        
        LMMAgent --> Messages
        LMMAgent --> Encoder
    end
    
    subgraph "LMMEngine Layer"
        LMMEngine["LMMEngine<br/>(abstract base)"]
        OpenAI["LMMEngineOpenAI"]
        Anthropic["LMMEngineAnthropic"]
        Gemini["LMMEngineGemini"]
        vLLM["LMMEnginevLLM"]
        Others["Other Engines..."]
        
        LMMEngine --> OpenAI
        LMMEngine --> Anthropic
        LMMEngine --> Gemini
        LMMEngine --> vLLM
        LMMEngine --> Others
    end
    
    Worker --> LMMAgent
    Manager --> LMMAgent
    GroundingModel --> LMMAgent
    ReflectionAgent --> LMMAgent
    
    LMMAgent --> LMMEngine
    
    style LMMAgent fill:#f0e1ff
    style Messages fill:#ffe1e1
```

**Diagram: LMMAgent Position in Architecture**

Sources: [gui_agents/s3/core/mllm.py:17-44](), [gui_agents/s2/core/mllm.py:17-44]()

---

## LMMAgent Initialization

The `LMMAgent` class is instantiated with either an `engine_params` dictionary or a pre-configured `engine` object. It selects and instantiates the appropriate `LMMEngine` subclass based on the `engine_type` parameter. In S3, it includes specialized logic for Ollama, DeepSeek, and Qwen, often reusing the `LMMEngineOpenAI` class for compatible endpoints.

```mermaid
graph LR
    Init["LMMAgent.__init__()"]
    
    subgraph "Engine Selection"
        EngineParams["engine_params dict"]
        EngineType{"engine_type?"}
        
        OpenAIEngine["LMMEngineOpenAI"]
        AnthropicEngine["LMMEngineAnthropic"]
        AzureEngine["LMMEngineAzureOpenAI"]
        GeminiEngine["LMMEngineGemini"]
        OllamaLogic["Ollama<br/>(Sets base_url/key)"]
        DeepSeekLogic["DeepSeek<br/>(Sets base_url/key)"]
    end
    
    subgraph "Initialization"
        SetEngine["self.engine = EngineInstance"]
        InitMessages["self.messages = []"]
        SetSystemPrompt["add_system_prompt()"]
    end
    
    Init --> EngineParams
    EngineParams --> EngineType
    
    EngineType -->|"'openai'"| OpenAIEngine
    EngineType -->|"'anthropic'"| AnthropicEngine
    EngineType -->|"'ollama'"| OllamaLogic
    EngineType -->|"'deepseek'"| DeepSeekLogic
    
    OllamaLogic --> OpenAIEngine
    DeepSeekLogic --> OpenAIEngine
    
    OpenAIEngine --> SetEngine
    AnthropicEngine --> SetEngine
    
    SetEngine --> InitMessages
    InitMessages --> SetSystemPrompt
```

**Diagram: LMMAgent Initialization Flow**

Sources: [gui_agents/s3/core/mllm.py:18-114](), [tests/test_providers.py:22-69]()

### Provider Configuration Details (S3)

| Engine Type | Logic | Source |
|-------------|-------|--------|
| **Ollama** | Reuses `LMMEngineOpenAI`. Requires `OLLAMA_HOST` or `base_url`. Appends `/v1` if missing. | [gui_agents/s3/core/mllm.py:38-55]() |
| **DeepSeek** | Reuses `LMMEngineOpenAI`. Defaults to `https://api.deepseek.com/v1`. Requires `DEEPSEEK_API_KEY`. | [gui_agents/s3/core/mllm.py:56-77]() |
| **Qwen** | Reuses `LMMEngineOpenAI`. Defaults to DashScope compatible endpoint. Requires `QWEN_API_KEY`. | [gui_agents/s3/core/mllm.py:78-100]() |

---

## Message Structure and Formatting

The `self.messages` list maintains conversation history. Each message contains a `role` and `content`. Content is a list of dictionaries, allowing for mixed text and image data.

### Message Format by Provider

```mermaid
graph TB
    subgraph "OpenAI/Gemini/DeepSeek Format"
        OAIMsg["Message Structure"]
        OAIRole["role: 'system' | 'user' | 'assistant'"]
        OAIContent["content: List[Dict]"]
        OAIText["{'type': 'text', 'text': '...'}"]
        OAIImage["{'type': 'image_url', 'image_url': {...}}"]
        
        OAIMsg --> OAIRole
        OAIMsg --> OAIContent
        OAIContent --> OAIText
        OAIContent --> OAIImage
    end
    
    subgraph "Anthropic Format"
        AntMsg["Message Structure"]
        AntRole["role: 'user' | 'assistant'"]
        AntContent["content: List[Dict]"]
        AntImage["{'type': 'image', 'source': {...}}"]
        
        AntMsg --> AntRole
        AntMsg --> AntContent
        AntContent --> AntImage
    end
    
    style OAIMsg fill:#e1f5ff
    style AntMsg fill:#ffe1e1
```

**Diagram: Provider-Specific Message Formats**

Sources: [gui_agents/s3/core/mllm.py:123-182](), [gui_agents/s3/core/mllm.py:184-230]()

### Key Formatting Differences

| Provider | Image URL Format | Image Type Field | System Prompt Handling |
|----------|-----------------|------------------|------------------------|
| **OpenAI** | `data:image/png;base64,{data}` | `image_url` | Included in `messages` |
| **Anthropic** | N/A (uses `source` object) | `image` | Passed as separate `system` arg to API |
| **vLLM** | `data:image;base64,{data}` | `image_url` | Included in `messages` |

Sources: [gui_agents/s3/core/mllm.py:123-272](), [gui_agents/s3/core/engine.py:101-122]()

---

## Image Encoding

The `encode_image()` method converts images into base64 strings. It handles both file paths (as strings) and raw image data (as bytes or numpy arrays).

```mermaid
graph LR
    Input["encode_image(image_content)"]
    TypeCheck{"isinstance(image_content, str)?"}
    FilePath["File Path String"]
    BytesData["Bytes/Array"]
    
    Input --> TypeCheck
    TypeCheck -->|"True"| FilePath
    TypeCheck -->|"False"| BytesData
    
    FilePath --> OpenFile["open(path, 'rb')"]
    OpenFile --> ReadFile["read()"]
    ReadFile --> Encode["base64.b64encode()"]
    
    BytesData --> Encode
    Encode --> Decode["decode('utf-8')"]
    Decode --> Return["Base64 String"]
```

**Diagram: Image Encoding Process**

Sources: [gui_agents/s3/core/mllm.py:115-121](), [gui_agents/s2/core/mllm.py:52-58]()

---

## Message Management Methods

`LMMAgent` provides stateful manipulation of the `self.messages` list.

| Method | Description |
|--------|-------------|
| `add_system_prompt()` | Updates or appends the system message at index 0. |
| `add_message()` | Appends a new message with automatic role inference. Supports multi-image lists. |
| `replace_message_at()` | Replaces content at a specific index while preserving role. |
| `remove_message_at()` | Removes a message by index. |
| `reset()` | Clears history, keeping only the system prompt. |
| `get_response()` | Sends the current history to the engine for generation. |

Sources: [gui_agents/s3/core/mllm.py:123-311]()

### Role Inference Logic

If `role` is not provided to `add_message()`, it is inferred from the previous message in the history:
1. If previous is `system` -> `user`.
2. If previous is `user` -> `assistant`.
3. If previous is `assistant` -> `user`.

Sources: [gui_agents/s3/core/mllm.py:135-141](), [gui_agents/s3/core/mllm.py:186-192]()

---

## Response Generation and Thinking Mode

The `get_response()` method in S3 supports a `use_thinking` flag. This is specifically utilized for models like Claude 3.7 Sonnet which support a separate thinking budget.

```mermaid
graph TD
    GetResp["get_response(use_thinking=...)"]
    ThinkCheck{"use_thinking == True?"}
    
    CallThink["engine.generate_with_thinking()"]
    CallNormal["engine.generate()"]
    
    GetResp --> ThinkCheck
    ThinkCheck -->|"Yes"| CallThink
    ThinkCheck -->|"No"| CallNormal
```

**Diagram: Response Generation with Thinking Mode**

Sources: [gui_agents/s3/core/mllm.py:279-311](), [gui_agents/s3/core/engine.py:128-152]()

### Thinking Mode Implementation (Anthropic)
When `thinking` is enabled in `LMMEngineAnthropic`:
1. The `system` prompt is extracted from `messages[0]`.
2. The remaining history is passed as `messages`.
3. The API is called with `thinking={"type": "enabled", "budget_tokens": 4096}`.
4. The output combines `<thoughts>` and `<answer>` tags.

Sources: [gui_agents/s3/core/engine.py:100-110](), [gui_agents/s3/core/engine.py:138-152]()

---

## Multi-Image Support

`LMMAgent.add_message()` natively handles lists of images. It iterates through the list, encodes each image, and appends multiple `image_url` (or `image` for Anthropic) blocks to the single message content array.

Sources: [gui_agents/s3/core/mllm.py:150-174](), [gui_agents/s3/core/mllm.py:202-227]()

---

# Page: AgentS3 System (Current)

# AgentS3 System (Current)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s3/agents/agent_s.py](gui_agents/s3/agents/agent_s.py)
- [gui_agents/s3/agents/worker.py](gui_agents/s3/agents/worker.py)
- [images/s3_results_new.png](images/s3_results_new.png)

</details>



## Purpose and Scope

AgentS3 is the current state-of-the-art agent implementation in the Agent-S framework, achieving 72.60% on OSWorld benchmark (first to surpass human-level performance). It implements a flat architecture without hierarchical planning, designed for faster inference and reduced complexity. The system executes GUI automation tasks through a `Worker` class enhanced with reflection capabilities and a dedicated `CodeAgent` for programmatic task execution. [gui_agents/s3/agents/agent_s.py:48-57]()

For earlier agent versions, see [AgentS2 System (Hierarchical)](#6), [AgentS2.5 System](#7), and [AgentS1 System (Graph Search)](#8). For shared LMM infrastructure, see [Core Infrastructure](#2).

---

## Architecture Overview

AgentS3 eliminates the Manager-Worker hierarchy used in S1 and S2, implementing a **direct execution model** where the Worker component handles all planning and action generation. [gui_agents/s3/agents/agent_s.py:48-57]() This flat architecture reduces inference overhead while maintaining sophisticated capabilities through reflection and code execution features.

### Component Hierarchy

**AgentS3 System Architecture**

```mermaid
graph TB
    subgraph "AgentS3 [gui_agents/s3/agents/agent_s.py]"
        AgentS3Class["AgentS3"]
        executor["self.executor: Worker"]
        predict["predict(instruction, observation)"]
        
        AgentS3Class --> executor
        AgentS3Class --> predict
    end
    
    subgraph "Worker [gui_agents/s3/agents/worker.py]"
        WorkerClass["Worker"]
        generator_agent["self.generator_agent: LMMAgent"]
        reflection_agent["self.reflection_agent: LMMAgent"]
        worker_history["self.worker_history: List[str]"]
        turn_count["self.turn_count: int"]
        generate_next_action["generate_next_action()"]
        flush_messages["flush_messages()"]
        
        WorkerClass --> generator_agent
        WorkerClass --> reflection_agent
        WorkerClass --> generate_next_action
    end
    
    subgraph "OSWorldACI [gui_agents/s3/agents/grounding.py]"
        ACIClass["OSWorldACI"]
        grounding_model["self.grounding_model: LMMAgent"]
        text_span_agent["self.text_span_agent: LMMAgent"]
        code_agent_obj["self.code_agent: CodeAgent"]
        env["self.env: LocalEnv"]
        notes["self.notes: List[str]"]
        
        ACIClass --> grounding_model
        ACIClass --> text_span_agent
        ACIClass --> code_agent_obj
        ACIClass --> env
        
        click["@agent_action click()"]
        type_action["@agent_action type()"]
        scroll["@agent_action scroll()"]
        call_code_agent["@agent_action call_code_agent()"]
        save_to_knowledge["@agent_action save_to_knowledge()"]
        
        ACIClass --> click
        ACIClass --> type_action
        ACIClass --> scroll
        ACIClass --> call_code_agent
        ACIClass --> save_to_knowledge
    end
    
    executor --> WorkerClass
    generate_next_action --> ACIClass
```

**Sources:** [gui_agents/s3/agents/agent_s.py:48-94](), [gui_agents/s3/agents/worker.py:24-88](), [gui_agents/s3/agents/grounding.py:6-28]()

---

## Core Components

### AgentS3 Class

The `AgentS3` class (defined in [gui_agents/s3/agents/agent_s.py:48-94]()) is the top-level orchestrator, implementing a minimal wrapper around the `Worker` component.

**Class Attributes**

| Attribute | Type | Description |
|----------|------|-------------|
| `worker_engine_params` | `Dict` | LMM engine configuration (provider, model, API keys) |
| `grounding_agent` | `ACI` | Instance of `OSWorldACI` for GUI interaction |
| `platform` | `str` | OS platform: `"darwin"`, `"linux"`, or `"windows"` |
| `max_trajectory_length` | `int` | Maximum image turns to retain (default: 8) |
| `enable_reflection` | `bool` | Enable reflection agent (default: `True`) |
| `executor` | `Worker` | Worker instance handling action generation |

**Key Methods**

**`AgentS3.__init__()` Flow**

```mermaid
flowchart TD
    init["__init__(worker_engine_params, grounding_agent, platform, max_trajectory_length, enable_reflection)"]
    store_params["Store parameters as instance variables"]
    create_worker["self.executor = Worker(...)"]
    
    init --> store_params
    store_params --> create_worker
```

**`AgentS3.predict()` Signature**
```python
def predict(self, instruction: str, observation: Dict) -> Tuple[Dict, List[str]]:
    """
    Returns:
        executor_info: Dict containing plan, plan_code, exec_code, reflection, reflection_thoughts
        actions: List[str] containing executable PyAutoGUI command strings
    """
```
The method delegates to `self.executor.generate_next_action()` and returns `(executor_info, actions)`. [gui_agents/s3/agents/agent_s.py:85-94]()

**Sources:** [gui_agents/s3/agents/agent_s.py:48-94]()

---

### Worker Component

The `Worker` class implements the core action generation pipeline, managing LMM interactions, reflection, trajectory history, and code execution integration. [gui_agents/s3/agents/worker.py:24-61]()

#### Worker State and Agents

```mermaid
graph TB
    subgraph "Worker Class Attributes"
        generator["self.generator_agent: LMMAgent<br/>Main action generation"]
        reflector["self.reflection_agent: LMMAgent<br/>Trajectory analysis"]
        turnCount["self.turn_count: int = 0"]
        history["self.worker_history: List[str] = []"]
        reflections["self.reflections: List[str] = []"]
        screenshots["self.screenshot_inputs: List[bytes] = []"]
    end
    
    subgraph "Configuration"
        temperature["self.temperature: float"]
        useThinking["self.use_thinking: bool"]
        maxTraj["self.max_trajectory_length: int"]
        enableRefl["self.enable_reflection: bool"]
    end
```

**Sources:** [gui_agents/s3/agents/worker.py:24-88]()

#### Action Generation Pipeline

The `Worker.generate_next_action()` method orchestrates the action generation cycle, incorporating reflections and task instructions into the generator prompt. [gui_agents/s3/agents/worker.py:178-180]()

**`generate_next_action()` Sequence**

```mermaid
sequenceDiagram
    participant Worker as "Worker"
    participant Grounding as "OSWorldACI"
    participant Reflector as "ReflectionAgent"
    participant Generator as "GeneratorAgent"
    
    Worker->>Grounding: assign_screenshot(obs)
    Worker->>Grounding: set_task_instruction(instruction)
    
    alt "enable_reflection and turn_count > 0"
        Worker->>Worker: _generate_reflection()
        Worker->>Reflector: call_llm_safe()
    end
    
    Worker->>Generator: add_message(content, screenshot)
    Generator->>Worker: plan (action code)
    
    Worker->>Worker: create_pyautogui_code()
    Worker->>Worker: flush_messages()
```

**Sources:** [gui_agents/s3/agents/worker.py:125-176](), [gui_agents/s3/agents/worker.py:178-180]()

#### Message Flushing Strategy

The `flush_messages()` method maintains context window limits by removing old images while retaining text history based on the provider type (e.g., Anthropic, OpenAI, Gemini). [gui_agents/s3/agents/worker.py:90-117]()

**Sources:** [gui_agents/s3/agents/worker.py:90-117]()

---

### OSWorldACI (Grounding Agent)

The `OSWorldACI` class provides the Agent-Computer Interface, translating high-level action descriptions into executable PyAutoGUI commands through visual and text grounding.

**Grounding Methods**

| Method | Description |
|--------|-------------|
| `generate_coords()` | Visual grounding via LMM to find element coordinates. |
| `generate_text_coords()` | Text grounding via OCR + LMM for precise text selection. |
| `resize_coordinates()` | Scales coordinates from grounding resolution to actual screen resolution. |

**Sources:** [gui_agents/s3/agents/grounding.py:6-28]()

---

### CodeAgent

The `CodeAgent` class executes Python and Bash code with a budget-based step limit, enabling programmatic task completion for complex operations like data processing.

**CodeAgent Flow**

```mermaid
flowchart TD
    start["CodeAgent.execute(task)"]
    loop["Step Loop (up to budget)"]
    llm["LLM generates code block"]
    exec["env_controller.run_python/bash()"]
    check{"DONE or FAIL?"}
    
    start --> loop
    loop --> llm
    llm --> exec
    exec --> check
    check -->|"No"| loop
    check -->|"Yes"| finish["Generate Summary"]
```

**Sources:** [gui_agents/s3/agents/worker.py:69-73]()

---

## Advanced Features

### Reflection System

The reflection agent analyzes trajectory history to provide feedback for action generation, identifying errors or stalled progress. [gui_agents/s3/agents/worker.py:125-139]()

**Reflection Generation**
- **Turn 0**: Initializes reflection agent with the task and initial screenshot. [gui_agents/s3/agents/worker.py:144-157]()
- **Turn 1+**: Passes the last action and current screenshot to the LLM to generate a critique. [gui_agents/s3/agents/worker.py:160-176]()

**Sources:** [gui_agents/s3/agents/worker.py:125-176]()

### Thinking Mode Support

AgentS3 detects Claude 3.7 and subsequent "thinking" models to enable extended reasoning capabilities. [gui_agents/s3/agents/worker.py:50-56]()

```python
self.use_thinking = worker_engine_params.get("model", "") in [
    "claude-opus-4-20250514",
    "claude-sonnet-4-20250514",
    "claude-3-7-sonnet-20250219",
    "claude-sonnet-4-5-20250929",
    "claude-opus-4-5-20251101",
]
```

**Sources:** [gui_agents/s3/agents/worker.py:50-56]()

---

## Child Pages

For deep dives into specific subsystems, see the following:
- [AgentS3 Architecture](#3.1) — Detailed orchestration and trajectory management.
- [Worker and Reflection System](#3.2) — Action generation loops and self-correction.
- [CodeAgent for Programmatic Execution](#3.3) — Python/Bash execution for complex tasks.
- [Behavior Best-of-N (bBoN)](#3.4) — Fact captioning and trajectory evaluation.
- [Local Coding Environment](#3.5) — Security and usage of `LocalEnv`.
- [Procedural Memory and Prompts](#3.6) — System prompts and memory templates.

---

# Page: AgentS3 Architecture

# AgentS3 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s3/agents/agent_s.py](gui_agents/s3/agents/agent_s.py)
- [gui_agents/s3/core/module.py](gui_agents/s3/core/module.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of **AgentS3**, the latest and most advanced agent version in the Agent-S framework. AgentS3 represents a simplified yet powerful design that achieves state-of-the-art performance on GUI automation benchmarks, including the first system to surpass human-level performance on OSWorld (72.60%).

AgentS3 is implemented as a minimalist agent that avoids the complex hierarchy of previous versions to reduce inference time and improve reliability [gui_agents/s3/agents/agent_s.py:48-50](). It coordinates a single execution layer with optional reflection for self-correction.

Sources: [gui_agents/s3/agents/agent_s.py:48-50]()

---

## High-Level Architecture

AgentS3 follows a three-layer architecture: orchestration, grounding, and execution. Unlike the hierarchical design of AgentS2, AgentS3 uses a flat, streamlined architecture where a single `Worker` agent generates actions directly.

### System Architecture Diagram

```mermaid
graph TB
    subgraph UserLayer["User Layer"]
        CLI["agent_s CLI"]
        SDK["Python SDK"]
    end
    
    subgraph OrchestrationLayer["Orchestration Layer"]
        AgentS3["AgentS3 Orchestrator<br/>(gui_agents/s3/agents/agent_s.py)"]
        Worker["Worker Agent<br/>(gui_agents/s3/agents/worker.py)"]
        BaseModule["BaseModule<br/>(gui_agents/s3/core/module.py)"]
    end
    
    subgraph GroundingLayer["Grounding Layer"]
        ACI["ACI Base Class<br/>(gui_agents/s3/agents/grounding.py)"]
        GroundingAgent["Grounding Agent Instance"]
    end
    
    subgraph ModelLayer["Model Layer"]
        LMMAgent["LMMAgent<br/>(gui_agents/s3/core/mllm.py)"]
    end
    
    subgraph ExecutionLayer["Execution Layer"]
        Desktop["Desktop Environment"]
    end
    
    CLI --> AgentS3
    SDK --> AgentS3
    
    AgentS3 --> Worker
    Worker -- "inherits" --> BaseModule
    BaseModule -- "creates" --> LMMAgent
    
    Worker --> GroundingAgent
    GroundingAgent -- "inherits" --> ACI
    
    Worker --> Desktop
```

Sources: [gui_agents/s3/agents/agent_s.py:5-11](), [gui_agents/s3/agents/agent_s.py:48-55](), [gui_agents/s3/core/module.py:1-18]()

---

## Core Components

### AgentS3 Orchestrator

The `AgentS3` class serves as the main entry point and orchestrator. It inherits from `UIAgent` [gui_agents/s3/agents/agent_s.py:48]() and coordinates the underlying `Worker` instance.

**Key Responsibilities:**
- **Initialization**: Configures the worker engine parameters, grounding agent, and platform [gui_agents/s3/agents/agent_s.py:51-69]().
- **State Management**: Resets the agent state by re-instantiating the `Worker` [gui_agents/s3/agents/agent_s.py:75-83]().
- **Prediction Loop**: Receives instructions and observations, delegating the action generation to the `Worker.generate_next_action` method [gui_agents/s3/agents/agent_s.py:85-89]().

**Configuration Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `worker_engine_params` | Dict | Required | Configuration for the worker LLM [gui_agents/s3/agents/agent_s.py:62]() |
| `grounding_agent` | ACI | Required | Instance for UI interaction grounding [gui_agents/s3/agents/agent_s.py:63]() |
| `platform` | str | System OS | OS platform (darwin, linux, windows) [gui_agents/s3/agents/agent_s.py:64]() |
| `max_trajectory_length` | int | 8 | Max number of image turns to keep in context [gui_agents/s3/agents/agent_s.py:65]() |
| `enable_reflection` | bool | True | Enables a reflection agent to assist the worker [gui_agents/s3/agents/agent_s.py:66]() |

Sources: [gui_agents/s3/agents/agent_s.py:48-83]()

---

### Worker Agent

The `Worker` class (detailed in [Worker and Reflection System](3.2)) is the functional heart of AgentS3. It is responsible for building the prompt context, managing trajectory history, and calling the LLM to generate code-based actions.

**Base Module Integration:**
The `Worker` (and other agent components) inherits from `BaseModule` [gui_agents/s3/core/module.py:5](). This base class provides the `_create_agent` method [gui_agents/s3/core/module.py:10-17](), which standardizes the creation of `LMMAgent` instances and the application of system prompts.

```mermaid
graph LR
    subgraph CoreLogic["BaseModule (gui_agents/s3/core/module.py)"]
        CreateAgent["_create_agent(system_prompt, engine_params)"]
    end
    
    subgraph AgentS3Impl["AgentS3 (gui_agents/s3/agents/agent_s.py)"]
        Predict["predict(instruction, observation)"]
        Executor["self.executor = Worker(...)"]
    end
    
    Predict --> Executor
    Executor -- "uses" --> CreateAgent
```

Sources: [gui_agents/s3/agents/agent_s.py:77-83](), [gui_agents/s3/core/module.py:5-18]()

---

### Grounding Layer: ACI

AgentS3 relies on an implementation of the `ACI` (Agent-Computer Interface) class [gui_agents/s3/agents/agent_s.py:5]() for visual and text grounding. This layer translates high-level action descriptions into executable screen coordinates and code.

**Interaction Flow:**
1. `AgentS3.predict` is called with a natural language instruction [gui_agents/s3/agents/agent_s.py:85]().
2. `Worker.generate_next_action` uses the `grounding_agent` to determine how to interact with the UI elements described in the instruction [gui_agents/s3/agents/agent_s.py:87-89]().
3. The grounding agent (typically `OSWorldACI`) uses a combination of visual models and OCR to find coordinates.

Sources: [gui_agents/s3/agents/agent_s.py:5-28](), [gui_agents/s3/agents/agent_s.py:85-94]()

---

## Trajectory Management

AgentS3 manages trajectory length to ensure the context window of the underlying LLM is not exceeded while maintaining enough history for effective reasoning.

- **Max Trajectory Length**: Controlled by the `max_trajectory_length` parameter (defaulting to 8) [gui_agents/s3/agents/agent_s.py:56]().
- **History Tracking**: The `Worker` maintains the history of previous screenshots and actions.
- **State Reset**: The `reset()` method clears all internal state, effectively starting a new trajectory [gui_agents/s3/agents/agent_s.py:75-83]().

Sources: [gui_agents/s3/agents/agent_s.py:56-74]()

---

## Execution Flow

The sequence below illustrates how a single prediction step flows through the AgentS3 architecture:

```mermaid
sequenceDiagram
    participant User as User/Environment
    participant S3 as AgentS3 (agent_s.py)
    participant W as Worker (worker.py)
    participant G as GroundingAgent (ACI)
    
    User->>S3: predict(instruction, observation)
    S3->>W: generate_next_action(instruction, obs)
    Note over W: 1. Build context from trajectory
    Note over W: 2. Generate Plan/Action via LLM
    W->>G: Ground action (e.g., "click 'Save'")
    G-->>W: Return executable code (PyAutoGUI)
    W-->>S3: Return executor_info, actions
    S3-->>User: Return info, actions
```

**Return Values:**
The `predict` method returns a tuple containing:
1. **Info Dictionary**: A concatenated dictionary of execution metadata, including plans, reflections, and model thoughts [gui_agents/s3/agents/agent_s.py:91-94]().
2. **Actions List**: A list of executable strings (usually Python code using PyAutoGUI) [gui_agents/s3/agents/agent_s.py:87-94]().

Sources: [gui_agents/s3/agents/agent_s.py:85-94]()

---

# Page: Worker and Reflection System

# Worker and Reflection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s3/agents/worker.py](gui_agents/s3/agents/worker.py)
- [gui_agents/s3/memory/procedural_memory.py](gui_agents/s3/memory/procedural_memory.py)
- [images/s3_results_new.png](images/s3_results_new.png)

</details>



## Purpose and Scope

This document describes the **Worker** and **Reflection System** in AgentS3, which forms the core action generation pipeline for the flat architecture design. The Worker is responsible for generating GUI actions without hierarchical planning, using an optional reflection mechanism to evaluate trajectory progress and self-correct based on visual feedback.

For information about:
- Overall AgentS3 architecture and design principles, see [AgentS3 Architecture]() (3.1)
- CodeAgent capabilities and execution, see [CodeAgent for Programmatic Execution]() (3.3)
- Grounding models and coordinate generation, see [Visual and Text Grounding]() (4.2)

**Sources:** [gui_agents/s3/agents/worker.py:24-46](), [gui_agents/s3/agents/worker.py:178-386]()

---

## Architecture Overview

The Worker system consists of two primary `LMMAgent` instances working in tandem: `self.generator_agent` produces action plans while `self.reflection_agent` evaluates trajectory progress. Both agents interact with the `grounding_agent` (an `OSWorldACI` instance) to execute actions on the GUI.

### Code Entity Mapping
The following diagram bridges the logical Worker components to their implementation classes and variable names within the codebase.

```mermaid
graph TB
    subgraph WorkerClass["Worker (extends BaseModule)"]
        WorkerInit["Worker.__init__()"]
        GenNext["Worker.generate_next_action()"]
        GenRef["Worker._generate_reflection()"]
        Flush["Worker.flush_messages()"]
        Reset["Worker.reset()"]
    end
    
    subgraph AgentInstances["LMMAgent Instances"]
        Generator["self.generator_agent<br/>(LMMAgent)"]
        Reflector["self.reflection_agent<br/>(LMMAgent)"]
    end
    
    subgraph ExternalDeps["External Components"]
        ACI["self.grounding_agent<br/>(OSWorldACI)"]
        CodeAgent["grounding_agent.code_agent<br/>(CodeAgent)"]
        ProcMem["PROCEDURAL_MEMORY"]
    end
    
    subgraph StateVars["Worker State Variables"]
        WorkerHistory["self.worker_history (List)"]
        Reflections["self.reflections (List)"]
        Screenshots["self.screenshot_inputs (List)"]
        TurnCount["self.turn_count (int)"]
    end
    
    Reset --> Generator
    Reset --> Reflector
    GenNext --> GenRef
    GenNext --> Generator
    GenNext --> Reflector
    GenNext --> Flush
    
    WorkerInit --> ACI
    WorkerInit --> ProcMem
    ACI --> CodeAgent
    
    GenNext -.updates.-> WorkerHistory
    GenRef -.updates.-> Reflections
    GenNext -.updates.-> Screenshots
    GenNext -.updates.-> TurnCount
```

**Sources:** [gui_agents/s3/agents/worker.py:24-88](), [gui_agents/s3/agents/worker.py:178-386]()

---

## Worker Class Components

### Initialization and Agent Setup

The `Worker` class extends `BaseModule` [gui_agents/s3/agents/worker.py:24]() and initializes two distinct `LMMAgent` instances during `reset()` [gui_agents/s3/agents/worker.py:63-81]():

1.  **Generator Agent (`self.generator_agent`):** Constructs system prompts using `PROCEDURAL_MEMORY.construct_simple_worker_procedural_memory()` [gui_agents/s3/memory/procedural_memory.py:13-114](). It dynamically includes available actions from the grounding agent's `@agent_action` decorated methods [gui_agents/s3/agents/worker.py:75-79]().
2.  **Reflection Agent (`self.reflection_agent`):** Uses `PROCEDURAL_MEMORY.REFLECTION_ON_TRAJECTORY` as its system prompt, focusing on trajectory evaluation [gui_agents/s3/agents/worker.py:80-82]().

Platform-specific actions are conditionally skipped during initialization:
*   `set_cell_values` is excluded on non-Linux platforms [gui_agents/s3/agents/worker.py:64-65]().
*   `call_code_agent` is excluded if no environment controller is available [gui_agents/s3/agents/worker.py:69-73]().

**Sources:** [gui_agents/s3/agents/worker.py:24-82](), [gui_agents/s3/memory/procedural_memory.py:13-114]()

---

## Reflection System

### Reflection Generation Process

The reflection system provides per-step trajectory evaluation. When `enable_reflection=True`, the Worker generates a reflection after each action execution [gui_agents/s3/agents/worker.py:142]().

```mermaid
flowchart TD
    Start["Worker.generate_next_action()"] --> CheckReflection{"enable_reflection?"}
    
    CheckReflection -->|False| SkipReflection["reflection = None"]
    CheckReflection -->|True| CheckTurn{"turn_count == 0?"}
    
    CheckTurn -->|Yes| InitialMessage["Add task description to<br/>reflection_agent.system_prompt"]
    CheckTurn -->|No| LoadAction["Add latest action from<br/>self.worker_history[-1]"]
    
    InitialMessage --> AddScreenshot1["Add screenshot with<br/>'No action taken yet'"]
    LoadAction --> AddScreenshot2["Add action + screenshot<br/>to reflection_agent"]
    
    AddScreenshot1 --> SkipGeneration["Skip generation<br/>on first turn"]
    AddScreenshot2 --> GenerateReflection["call_llm_safe()"]
    
    GenerateReflection --> SplitResponse["split_thinking_response()"]
    SplitResponse --> StoreReflection["self.reflections.append(reflection)"]
    
    SkipReflection --> UseInGenerator
    SkipGeneration --> UseInGenerator
    StoreReflection --> UseInGenerator["Inject into generator_message"]
```

**Sources:** [gui_agents/s3/agents/worker.py:125-176]()

### Integration with Generator
Generated reflections are incorporated into the generator agent's context to inform the next action [gui_agents/s3/agents/worker.py:195-197]():
```python
if reflection:
    generator_message += f"REFLECTION: You may use this reflection on the previous action and overall trajectory:\n{reflection}\n"
```

---

## Action Generation Pipeline

### Step-by-Step Execution
The `generate_next_action()` method orchestrates the pipeline from observation to executable PyAutoGUI code.

1.  **Grounding Setup:** The `grounding_agent` is assigned the current screenshot and task instruction [gui_agents/s3/agents/worker.py:184-185]().
2.  **Context Building:** The Worker builds a `generator_message` containing:
    *   The latest **Reflection** [gui_agents/s3/agents/worker.py:196]().
    *   Grounding agent **Notes** (knowledge buffer) [gui_agents/s3/agents/worker.py:206-208]().
    *   **Code Agent Results** if a programmatic task was just completed [gui_agents/s3/agents/worker.py:210-303]().
3.  **Formatted LLM Call:** Uses `call_llm_formatted()` with `SINGLE_ACTION_FORMATTER` and `CODE_VALID_FORMATTER` to ensure valid action syntax [gui_agents/s3/agents/worker.py:311-320]().
4.  **Code Translation:**
    *   `parse_code_from_string()` extracts the python snippet from the LLM response [gui_agents/s3/agents/worker.py:326]().
    *   `create_pyautogui_code()` evaluates the action (e.g., `agent.click(...)`) and generates the final OS-level command [gui_agents/s3/agents/worker.py:335]().

**Sources:** [gui_agents/s3/agents/worker.py:178-386](), [gui_agents/s3/utils/common_utils.py:59-128]()

---

## Trajectory Management and Context Flushing

The Worker manages message history via `flush_messages()` to prevent context window overflow while preserving critical task history [gui_agents/s3/agents/worker.py:90-116]().

### Context Strategies
| Strategy | Engine Types | Implementation |
| :--- | :--- | :--- |
| **Long-Context** | `anthropic`, `openai`, `gemini` | Keeps all text; deletes older images exceeding `max_trajectory_length` [gui_agents/s3/agents/worker.py:101-113](). |
| **Short-Context** | Others | Drops full conversation turns (pairs of user/assistant messages) [gui_agents/s3/agents/worker.py:116-123](). |

```mermaid
graph LR
    subgraph MessageHistory["Agent.messages (List)"]
        M0["[0] System Prompt"]
        M1["[1] User Turn 1"]
        M2["[2] Asst Turn 1"]
        M3["[3] User Turn 2"]
        M4["[4] Asst Turn 2"]
    end
    
    subgraph FlushLogic["Worker.flush_messages()"]
        PopLogic["messages.pop(1)<br/>messages.pop(1)"]
        ImgLogic["del message['content'][j]<br/>if type == 'image'"]
    end
    
    M1 -.-> PopLogic
    M2 -.-> PopLogic
    M3 -.-> ImgLogic
```

**Sources:** [gui_agents/s3/agents/worker.py:90-123]()

---

## Thinking Mode Support

For models like `claude-3-7-sonnet`, the Worker utilizes "thinking" mode [gui_agents/s3/agents/worker.py:50-56](). The response is split using `split_thinking_response()` [gui_agents/s3/utils/common_utils.py:130-141](), allowing the system to log the model's internal reasoning separately from the final action.

```python
# From gui_agents/s3/agents/worker.py:170-173
reflection, reflection_thoughts = split_thinking_response(full_reflection)
self.reflections.append(reflection)
logger.info("REFLECTION THOUGHTS: %s", reflection_thoughts)
```

**Sources:** [gui_agents/s3/agents/worker.py:50-56](), [gui_agents/s3/agents/worker.py:170-173](), [gui_agents/s3/utils/common_utils.py:130-141]()

---

# Page: CodeAgent for Programmatic Execution

# CodeAgent for Programmatic Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s3/agents/code_agent.py](gui_agents/s3/agents/code_agent.py)
- [gui_agents/s3/cli_app.py](gui_agents/s3/cli_app.py)
- [gui_agents/s3/utils/local_env.py](gui_agents/s3/utils/local_env.py)

</details>



The **CodeAgent** provides programmatic task execution capabilities within Agent-S (S3), enabling complex tasks to be completed through Python and Bash code execution rather than GUI interactions. This component is particularly effective for tasks involving spreadsheet manipulation, data processing, file operations, and system automation.

For GUI-based action execution and grounding, see [OSWorldACI Implementation](). For the Worker's overall action generation pipeline that integrates CodeAgent, see [Worker and Reflection System]().

## Purpose and Scope

CodeAgent serves as a dedicated execution engine for code-based task completion within the AgentS3 architecture. Unlike GUI-based interactions, CodeAgent can execute multi-step workflows entirely through code, making it ideal for:

- **Spreadsheet applications**: Data processing, calculations, formulas, filtering, sorting.
- **Document editors**: Text processing, content editing, formatting.
- **Code editors**: File processing, text manipulation, configuration.
- **System utilities**: Configuration, setup, automation, file management.

The agent operates with a configurable step budget, maintains execution history, and generates summaries of completed work.

## Architecture Overview

**Diagram: CodeAgent System Architecture**

```mermaid
graph TB
    subgraph "AgentS3 Ecosystem"
        Worker["Worker<br/>worker.py:24-354"]
        OSWorldACI["OSWorldACI<br/>grounding.py:179-667"]
        CodeAgent["CodeAgent<br/>code_agent.py:90-334"]
    end
    
    subgraph "CodeAgent Components"
        LMMAgent["LMMAgent<br/>core/mllm.py"]
        SysPrompt["PROCEDURAL_MEMORY.<br/>CODE_AGENT_PROMPT"]
        Budget["budget: int<br/>default: 20"]
    end
    
    subgraph "Execution Environment"
        LocalEnv["LocalEnv<br/>local_env.py:73-78"]
        LocalController["LocalController<br/>local_env.py:6-71"]
        
        RunBash["run_bash_script()<br/>timeout: 30s"]
        RunPython["run_python_script()"]
    end
    
    subgraph "Execution Flow"
        TaskInstruction["task_instruction: str"]
        Screenshot["screenshot: bytes"]
        
        StepLoop["Step Loop<br/>code_agent.py:138-252"]
        CodeExtract["extract_code_block()<br/>code_agent.py:11-29"]
        CodeExec["execute_code()<br/>code_agent.py:32-50"]
        FormatResult["format_result()<br/>code_agent.py:52-87"]
    end
    
    subgraph "Outputs"
        ExecHistory["execution_history:<br/>List[Dict]"]
        Summary["summary: str<br/>_generate_summary()"]
        CompletionReason["completion_reason:<br/>DONE/FAIL/BUDGET_EXHAUSTED"]
    end
    
    Worker -->|"Worker.generate_next_action()"| OSWorldACI
    OSWorldACI -->|"call_code_agent(task)"| CodeAgent
    CodeAgent -->|"self.agent"| LMMAgent
    CodeAgent -->|"system_prompt"| SysPrompt
    CodeAgent -->|"self.budget"| Budget
    
    CodeAgent --> TaskInstruction
    CodeAgent --> Screenshot
    CodeAgent -->|"env_controller"| LocalController
    
    LocalEnv -->|"self.controller"| LocalController
    LocalController --> RunBash
    LocalController --> RunPython
    
    TaskInstruction --> StepLoop
    Screenshot --> StepLoop
    StepLoop --> CodeExtract
    CodeExtract --> CodeExec
    CodeExec -->|"bash/python"| LocalController
    LocalController --> FormatResult
    FormatResult --> StepLoop
    
    StepLoop --> ExecHistory
    StepLoop --> Summary
    StepLoop --> CompletionReason
    
    ExecHistory --> Worker
    Summary --> Worker
    CompletionReason --> Worker
```

**Sources:** [gui_agents/s3/agents/code_agent.py:90-334](), [gui_agents/s3/agents/grounding.py:179-603](), [gui_agents/s3/agents/worker.py:24-354](), [gui_agents/s3/utils/local_env.py:6-78]()

## Class Structure and Initialization

The `CodeAgent` class is initialized with engine parameters and a step budget:

| Component | Type | Purpose |
|-----------|------|---------|
| `engine_params` | `Dict` | LLM configuration (model, temperature, API keys) |
| `budget` | `int` | Maximum number of execution steps (default: 20) |
| `agent` | `LMMAgent` | LLM interface for generating code actions |

**Diagram: CodeAgent Class Relationships**

```mermaid
classDiagram
    class CodeAgent {
        -engine_params: Dict
        -budget: int
        -agent: LMMAgent
        
        +__init__(engine_params, budget)
        +reset()
        +execute(task_instruction, screenshot, env_controller) Dict
        -_generate_summary(execution_history, task_instruction) str
    }
    
    class LMMAgent {
        -engine_params: Dict
        -system_prompt: str
        -messages: List
        
        +add_message(content, image_content, role)
        +reset()
    }
    
    class OSWorldACI {
        +env: LocalEnv
        +code_agent: CodeAgent
        +code_agent_budget: int
        +current_task_instruction: str
        +last_code_agent_result: Dict
        
        +call_code_agent(task) str
        +set_task_instruction(task_instruction)
    }
    
    class LocalEnv {
        +controller: LocalController
    }
    
    class LocalController {
        +run_bash_script(code, timeout) Dict
        +run_python_script(code) Dict
    }
    
    CodeAgent --> LMMAgent : uses
    OSWorldACI --> CodeAgent : contains
    OSWorldACI --> LocalEnv : optional
    LocalEnv --> LocalController : contains
    CodeAgent ..> LocalController : executes via
```

**Initialization Flow:**

The `CodeAgent` is typically instantiated within `OSWorldACI` [gui_agents/s3/agents/grounding.py:218-222](). The constructor [gui_agents/s3/agents/code_agent.py:93-103]() validates parameters and calls `reset()` to prepare the internal `LMMAgent` [gui_agents/s3/agents/code_agent.py:105-111]().

**Conditional Availability:**

The CodeAgent action is only available when `OSWorldACI` has a valid `env.controller`. During initialization, if no environment controller is available, the `call_code_agent` action is hidden from the agent's action space [gui_agents/s3/agents/worker.py:68-72]().

**Sources:** [gui_agents/s3/agents/code_agent.py:90-112](), [gui_agents/s3/agents/grounding.py:180-223](), [gui_agents/s3/agents/worker.py:62-72](), [gui_agents/s3/utils/local_env.py:6-78]()

## Execution Flow

The `execute()` method [gui_agents/s3/agents/code_agent.py:113-277]() implements the core execution loop with budget control:

**Diagram: CodeAgent Execution State Machine**

```mermaid
stateDiagram-v2
    [*] --> ResetAgent
    ResetAgent --> InitializeContext: "self.reset()"
    InitializeContext --> StepLoop: "step_count = 0"
    
    state StepLoop {
        [*] --> CheckBudget
        CheckBudget --> GenerateResponse: "step < budget"
        GenerateResponse --> ParseResponse: "call_llm_safe()"
        ParseResponse --> CheckCompletion: "split_thinking_response()"
        
        CheckCompletion --> Done: "action.upper() == 'DONE'"
        CheckCompletion --> Fail: "action.upper() == 'FAIL'"
        CheckCompletion --> ExtractCode: "continue"
        
        ExtractCode --> ExecuteCode: "code found"
        ExtractCode --> SkipStep: "no code"
        
        ExecuteCode --> FormatResult: "execute_code()"
        SkipStep --> FormatResult: "status: skipped"
        
        FormatResult --> AddMessages: "format_result()"
        AddMessages --> IncrementStep: "agent.add_message()"
        IncrementStep --> CheckBudget: "step_count += 1"
    }
    
    CheckBudget --> GenerateSummary: "step >= budget"
    Done --> GenerateSummary
    Fail --> GenerateSummary
    
    GenerateSummary --> ReturnResult: "_generate_summary()"
    ReturnResult --> [*]
```

**Key Execution Steps:**

1.  **Reset**: Reset agent state via `self.reset()` [gui_agents/s3/agents/code_agent.py:127]().
2.  **Initialize Context**: Add task instruction and screenshot as initial user message [gui_agents/s3/agents/code_agent.py:129-133]().
3.  **Step Loop**: Iterate up to `budget` steps [gui_agents/s3/agents/code_agent.py:138-252]().
4.  **Generate Response**: Call LLM via `call_llm_safe()` with `temperature=1` [gui_agents/s3/agents/code_agent.py:142]().
5.  **Parse Response**: Extract action and thoughts via `split_thinking_response()` [gui_agents/s3/agents/code_agent.py:162]().
6.  **Check Completion**: Handle `DONE`, `FAIL`, or continue execution [gui_agents/s3/agents/code_agent.py:169-185]().
7.  **Extract Code**: Extract Python or Bash code blocks via `extract_code_block()` [gui_agents/s3/agents/code_agent.py:188]().
8.  **Execute Code**: Run via `execute_code()` which delegates to `env_controller` [gui_agents/s3/agents/code_agent.py:191]().
9.  **Format Result**: Structure execution results via `format_result()` [gui_agents/s3/agents/code_agent.py:248]().
10. **Update Context**: Add assistant response and result to conversation [gui_agents/s3/agents/code_agent.py:245-249]().

**Sources:** [gui_agents/s3/agents/code_agent.py:113-277]()

## Code Extraction and Execution

### Code Block Extraction

The `extract_code_block()` function [gui_agents/s3/agents/code_agent.py:11-29]() identifies and extracts code from LLM responses by looking for markdown code fences (` ```python `, ` ```bash `, or generic ` ``` `).

### Code Execution via LocalController

The `execute_code()` function [gui_agents/s3/agents/code_agent.py:32-50]() routes code to the appropriate execution method in `LocalController`:

**Diagram: Code Execution Flow**

```mermaid
sequenceDiagram
    participant CA as CodeAgent
    participant EC as execute_code()
    participant LC as LocalController
    participant Bash as /bin/bash
    participant Python as sys.executable
    
    CA->>EC: execute_code(code_type, code, env_controller)
    
    alt code_type == "bash"
        EC->>LC: run_bash_script(code, timeout=30)
        LC->>Bash: subprocess.run(["/bin/bash", "-lc", code])
        Bash-->>LC: returncode, stdout, stderr
        LC-->>EC: {"status": "ok/error", "returncode": N, "output": combined, "error": ""}
    else code_type == "python"
        EC->>LC: run_python_script(code)
        LC->>Python: subprocess.run([sys.executable, "-c", code])
        Python-->>LC: return_code, stdout, stderr
        LC-->>EC: {"status": "ok/error", "return_code": N, "output": stdout, "error": stderr}
    else unknown
        EC-->>CA: {"status": "error", "error": "Unknown code type"}
    end
    
    EC-->>CA: result: Dict
```

**LocalController Implementation:**

The `LocalController` class [gui_agents/s3/utils/local_env.py:6-71]() provides the actual code execution using the `subprocess` module. Bash scripts are executed with `/bin/bash -lc` [gui_agents/s3/utils/local_env.py:16](), and Python scripts use the current `sys.executable` [gui_agents/s3/utils/local_env.py:51]().

**Sources:** [gui_agents/s3/agents/code_agent.py:32-50](), [gui_agents/s3/utils/local_env.py:6-71]()

## Result Processing and Formatting

### Result Formatting

The `format_result()` function [gui_agents/s3/agents/code_agent.py:52-87]() converts execution results into a structured string context for the next LLM call. It handles differences in return structures between Bash (which merges stdout/stderr into `output`) and Python (which separates them).

### Execution History

Each step is recorded in the `execution_history` list [gui_agents/s3/agents/code_agent.py:164-167](), capturing the step number, action, and the agent's reasoning.

**Sources:** [gui_agents/s3/agents/code_agent.py:52-87](), [gui_agents/s3/agents/code_agent.py:164-167]()

## Summary Generation

After execution completes, a summary is generated using a dedicated summary agent via `_generate_summary()` [gui_agents/s3/agents/code_agent.py:278-333]().

**Diagram: Summary Generation Pipeline**

```mermaid
graph TB
    ExecHistory["execution_history:<br/>List[Dict] with<br/>step, action, thoughts"]
    TaskInstr["task_instruction:<br/>Original task"]
    
    BuildContext["Build execution_context:<br/>code_agent.py:288-299<br/>Task + All steps with<br/>thoughts and code"]
    
    SummaryPrompt["Summary prompt:<br/>code_agent.py:301-314<br/>1. Code logic at each step<br/>2. Outputs and results<br/>3. Solution progression<br/>Keep under 150 words"]
    
    SummaryAgent["LMMAgent(<br/>engine_params,<br/>PROCEDURAL_MEMORY.<br/>CODE_SUMMARY_AGENT_PROMPT)"]
    
    AddMessage["summary_agent.<br/>add_message(summary_prompt)"]
    
    GenerateSummary["call_llm_safe(<br/>summary_agent,<br/>temperature=1)"]
    
    CheckEmpty{"summary<br/>empty?"}
    
    DefaultSummary["'Summary generation failed -<br/>no response from LLM'"]
    
    ReturnSummary["return summary: str"]
    
    ExecHistory --> BuildContext
    TaskInstr --> BuildContext
    BuildContext --> SummaryPrompt
    SummaryPrompt --> SummaryAgent
    SummaryAgent --> AddMessage
    AddMessage --> GenerateSummary
    GenerateSummary --> CheckEmpty
    CheckEmpty -->|"Yes"| DefaultSummary
    CheckEmpty -->|"No"| ReturnSummary
    DefaultSummary --> ReturnSummary
```

The summary focuses on code logic, execution results, and the progression toward the solution, constrained to under 150 words [gui_agents/s3/agents/code_agent.py:301-314]().

**Sources:** [gui_agents/s3/agents/code_agent.py:278-333]()

## Integration with Worker and ACI

### Call Flow from Worker to CodeAgent

The Worker initiates code execution by generating a plan that calls the `call_code_agent` action [gui_agents/s3/agents/grounding.py:531-591]().

1.  **Worker Action**: The Worker generates a plan string that invokes `self.call_code_agent(task=...)`.
2.  **ACI Execution**: `OSWorldACI` executes this string, triggering `CodeAgent.execute()`.
3.  **Result Storage**: The result dictionary is stored in `self.last_code_agent_result` [gui_agents/s3/agents/grounding.py:587]().
4.  **Worker Retrieval**: In the next loop, the Worker detects the result [gui_agents/s3/agents/worker.py:211](), formats it into the prompt context [gui_agents/s3/agents/worker.py:216-255](), and then clears it [gui_agents/s3/agents/worker.py:303]().

### Result Propagation to Worker

The Worker adds a `CODE AGENT RESULT` section to the LLM generator message [gui_agents/s3/agents/worker.py:216-255](). This section includes the task instruction, steps executed, completion reason, summary, and a formatted execution history.

**Sources:** [gui_agents/s3/agents/worker.py:204-336](), [gui_agents/s3/agents/grounding.py:531-591]()

## Budget Management and Completion Signals

The CodeAgent enforces a strict step budget to prevent infinite loops. Execution ends when:
-   The agent signals `DONE` [gui_agents/s3/agents/code_agent.py:170]().
-   The agent signals `FAIL` [gui_agents/s3/agents/code_agent.py:178]().
-   The `step_count` reaches the `budget` [gui_agents/s3/agents/code_agent.py:138]().

**Sources:** [gui_agents/s3/agents/code_agent.py:138-185](), [gui_agents/s3/agents/code_agent.py:214-216]()

---

# Page: Behavior Best-of-N (bBoN)

# Behavior Best-of-N (bBoN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s3/bbon/behavior_narrator.py](gui_agents/s3/bbon/behavior_narrator.py)
- [gui_agents/s3/bbon/comparative_judge.py](gui_agents/s3/bbon/comparative_judge.py)
- [gui_agents/s3/utils/common_utils.py](gui_agents/s3/utils/common_utils.py)
- [osworld_setup/s3/bbon/generate_facts.py](osworld_setup/s3/bbon/generate_facts.py)

</details>



## Purpose and Scope

Behavior Best-of-N (bBoN) is a sampling and evaluation strategy introduced in Agent-S that improves task completion accuracy by generating multiple independent rollouts and selecting the best one. On OSWorld, bBoN increases performance from 62.6% (single rollout) to 69.9% (selecting from N rollouts).

The bBoN system operates as a post-execution pipeline with two main components:

1.  **`BehaviorNarrator`** ([gui_agents/s3/bbon/behavior_narrator.py]()): Generates "fact captions" for each action step by analyzing before/after screenshots and the executed PyAutoGUI code. These captions describe ground truth about what changed on screen, independent of agent intent.
2.  **`ComparativeJudge`** ([gui_agents/s3/bbon/comparative_judge.py]()): Evaluates multiple trajectories against task requirements using initial/final screenshots and fact captions to select the optimal trajectory.

Unlike the reflection system which operates during execution, bBoN performs trajectory selection after all rollouts are complete.

**Sources:**
- [gui_agents/s3/bbon/behavior_narrator.py:19-21]()
- [gui_agents/s3/bbon/comparative_judge.py:62-64]()

---

## System Architecture

The bBoN system operates as a post-execution evaluation pipeline. After multiple agent trajectories are generated, bBoN analyzes each trajectory to determine which one best accomplishes the task.

### Data Flow and Code Entity Space

The following diagram bridges the high-level logic with the specific classes and utility functions used in the implementation.

```mermaid
graph TB
    subgraph "Trajectory Generation"
        Task["Task Description"]
        Run1["Agent Run 1<br/>(result_dir_1)"]
        Run2["Agent Run 2<br/>(result_dir_2)"]
        
        Task --> Run1
        Task --> Run2
    end
    
    subgraph "BehaviorNarrator (behavior_narrator.py)"
        BN["BehaviorNarrator.judge()"]
        
        subgraph "Per-Step Processing"
            Screenshots["Before/After Screenshots"]
            Action["PyAutoGUI Action Code"]
            Marking["mark_action():<br/>Add visual markers"]
            Zoom["get_zoomed_image():<br/>Create zoomed view"]
            LMM1["LMMAgent.get_response()"]
        end
        
        Screenshots --> Marking
        Action --> Marking
        Marking --> Zoom
        Zoom --> LMM1
        LMM1 --> FactCaptions["fact_captions.jsonl"]
    end
    
    subgraph "ComparativeJudge (comparative_judge.py)"
        CJ["ComparativeJudge.judge()"]
        
        InitialScreenshots["step_0.png"]
        FinalScreenshots["get_final_screenshot_file()"]
        
        BuildMessages["image_to_openai_message_format()"]
        LMM2["call_llm_formatted()"]
        SelectBest["split_thinking_response()"]
        
        InitialScreenshots --> BuildMessages
        FinalScreenshots --> BuildMessages
        FactCaptions --> BuildMessages
        BuildMessages --> LMM2
        LMM2 --> SelectBest
    end
    
    Run1 --> BN
    Run2 --> BN
    
    FactCaptions --> CJ
    
    SelectBest --> BestTrajectory["Selected result_dir index"]
```

**Sources:**
- [gui_agents/s3/bbon/behavior_narrator.py:172-273]()
- [gui_agents/s3/bbon/comparative_judge.py:62-149]()
- [osworld_setup/s3/bbon/generate_facts.py:59-142]()

---

## BehaviorNarrator Component

The `BehaviorNarrator` class generates detailed "fact captions" for each action in a trajectory by analyzing before/after screenshots and the action taken.

### Fact Caption Generation Pipeline

```mermaid
graph TB
    subgraph "Input"
        BeforeImg["before_img_bytes"]
        AfterImg["after_img_bytes"]
        PyAction["pyautogui_action"]
    end
    
    subgraph "Visual Annotation"
        ExtractMouse["extract_mouse_action()"]
        MarkBefore["mark_action()"]
        
        subgraph "Markers"
            ClickMarker["Red: Click"]
            MoveMarker["Blue: MoveTo"]
            DragMarker["Green: DragTo"]
        end
        
        ExtractMouse --> MarkBefore
        MarkBefore --> ClickMarker
        MarkBefore --> MoveMarker
        MarkBefore --> DragMarker
    end
    
    subgraph "Zoomed View Generation"
        ZoomFunc["get_zoomed_image()"]
        Denoise["cv2.fastNlMeansDenoisingColored"]
        
        ZoomFunc --> Denoise
    end
    
    subgraph "LMM Inference"
        CallLLM["call_llm_formatted()"]
        Parse["split_thinking_response()"]
        
        CallLLM --> Parse
    end
    
    BeforeImg --> MarkBefore
    PyAction --> ExtractMouse
    
    MarkBefore --> CallLLM
    AfterImg --> ZoomFunc
    Denoise --> CallLLM
    
    Parse --> FactAnswer["fact_answer"]
```

**Sources:**
- [gui_agents/s3/bbon/behavior_narrator.py:24-34]()
- [gui_agents/s3/bbon/behavior_narrator.py:36-85]()
- [gui_agents/s3/bbon/behavior_narrator.py:108-171]()
- [gui_agents/s3/bbon/behavior_narrator.py:172-273]()

### Visual Marker System

The `BehaviorNarrator.mark_action` method annotates screenshots with visual markers to help the LMM understand where actions occurred:

| Action Type | Marker | Label | Color (RGB) |
| :--- | :--- | :--- | :--- |
| `pyautogui.click` | Circle (radius=3) | "Click" | (255, 0, 0) |
| `pyautogui.moveTo` | Circle (radius=3) | "MoveTo" | (0, 0, 255) |
| `pyautogui.dragTo` | Line + Circle | "DragTo" | (0, 255, 0) |

**Implementation Details:**
- **Coordinate Extraction**: `extract_mouse_action` [gui_agents/s3/bbon/behavior_narrator.py:24-34]() parses action strings to extract `(x, y)` coordinates.
- **Marker Drawing**: `mark_action` [gui_agents/s3/bbon/behavior_narrator.py:36-85]() uses `PIL.ImageDraw` to add circles and text labels.
- **Boundary Clamping**: Coordinates are clamped to `[0, img.width - 1]` and `[0, img.height - 1]` [gui_agents/s3/bbon/behavior_narrator.py:48-49]().

### Zoomed View Enhancement

`BehaviorNarrator.get_zoomed_image()` creates enhanced detail views around the action coordinate [gui_agents/s3/bbon/behavior_narrator.py:108-171]().

**Processing Pipeline:**
1.  **Crop**: Extract a 300x300px region centered on action coordinates [gui_agents/s3/bbon/behavior_narrator.py:142]().
2.  **Upscale**: 4x upscaling using `cv2.INTER_LANCZOS4` [gui_agents/s3/bbon/behavior_narrator.py:158-160]().
3.  **Denoise**: Apply `cv2.fastNlMeansDenoisingColored` to reduce JPEG artifacts [gui_agents/s3/bbon/behavior_narrator.py:161-163]().
4.  **Bounding Box**: Adds a red rectangle on the original image showing the zoom location [gui_agents/s3/bbon/behavior_narrator.py:147]().

**Sources:**
- [gui_agents/s3/bbon/behavior_narrator.py:108-171]()
- [gui_agents/s3/utils/common_utils.py:182-198]()

---

## ComparativeJudge Component

The `ComparativeJudge` class evaluates multiple trajectories against a task description using `PROCEDURAL_MEMORY.VLM_EVALUATOR_PROMPT_COMPARATIVE_BASELINE` [gui_agents/s3/bbon/comparative_judge.py:78-84]().

### Trajectory Selection Logic

The `judge()` method performs the following steps [gui_agents/s3/bbon/comparative_judge.py:66-149]():

1.  **Initialize Messages**: Sets the system prompt with the task description and number of trajectories.
2.  **Load Screenshots**:
    *   Initial: `step_0.png` [gui_agents/s3/bbon/comparative_judge.py:92]().
    *   Final: Uses `get_final_screenshot_file()` to find the highest-numbered `step_*.png` [gui_agents/s3/bbon/comparative_judge.py:93-95]().
3.  **Format Captions**: Appends the list of fact captions for each trajectory to the message history [gui_agents/s3/bbon/comparative_judge.py:108-123]().
4.  **Inference**: Calls `call_llm_formatted()` to get the judge's decision [gui_agents/s3/bbon/comparative_judge.py:137]().
5.  **Parse Result**: Extracts the integer answer via `split_thinking_response()` and validates it against the number of trajectories [gui_agents/s3/bbon/comparative_judge.py:138-149]().

**Sources:**
- [gui_agents/s3/bbon/comparative_judge.py:10-28]()
- [gui_agents/s3/bbon/comparative_judge.py:66-149]()
- [gui_agents/s3/utils/common_utils.py:130-141]()

---

## Parallel Fact Generation Pipeline

The `generate_facts.py` script automates fact caption generation across multiple task directories in parallel using `asyncio` [osworld_setup/s3/bbon/generate_facts.py:1-211]().

### Concurrency Control

The script uses two-level concurrency control via environment variables:

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `DIFFCAP_PER_STEP_CONCURRENCY` | 100 | Total concurrent `BehaviorNarrator` calls [osworld_setup/s3/bbon/generate_facts.py:160](). |
| `DIFFCAP_PER_TASKDIR_CONCURRENCY` | 4 | Concurrent task directories being processed [osworld_setup/s3/bbon/generate_facts.py:161](). |

### Execution Logic

1.  **Identify Tasks**: Uses `get_new_tasks_classification()` to find tasks with high variance [osworld_setup/s3/bbon/generate_facts.py:153-154]().
2.  **Filter Existing**: Skips directories where `fact_captions.jsonl` already exists [osworld_setup/s3/bbon/generate_facts.py:173-175]().
3.  **Parallel Steps**: For each task directory, `generate_fact_captions_parallel` triggers parallel generation for every screenshot pair in the trajectory [osworld_setup/s3/bbon/generate_facts.py:59-142]().
4.  **Storage**: Successful results are written to `fact_captions.jsonl` [osworld_setup/s3/bbon/generate_facts.py:136-139]().

**Sources:**
- [osworld_setup/s3/bbon/generate_facts.py:59-142]()
- [osworld_setup/s3/bbon/generate_facts.py:145-211]()

---

## Utility Functions

| Function | File | Purpose |
| :--- | :--- | :--- |
| `call_llm_formatted` | [gui_agents/s3/utils/common_utils.py:59-127]() | Calls LLM with retries and feedback loops for formatting errors. |
| `split_thinking_response` | [gui_agents/s3/utils/common_utils.py:130-141]() | Parses responses containing `<thoughts>` and `<answer>` tags. |
| `compress_image` | [gui_agents/s3/utils/common_utils.py:182-198]() | Resizes and saves images to WEBP format for efficient transmission. |
| `image_to_openai_message_format` | [gui_agents/s3/bbon/comparative_judge.py:31-59]() | Encodes local image files into Base64 for OpenAI-compatible API payloads. |

**Sources:**
- [gui_agents/s3/utils/common_utils.py:59-198]()
- [gui_agents/s3/bbon/comparative_judge.py:31-59]()

---

# Page: Local Coding Environment

# Local Coding Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s3/cli_app.py](gui_agents/s3/cli_app.py)
- [gui_agents/s3/utils/local_env.py](gui_agents/s3/utils/local_env.py)

</details>



**Purpose**: The Local Coding Environment provides a mechanism for AgentS3 to execute arbitrary Python and Bash code directly on the host machine. This enables the agent to handle tasks that are more efficiently completed through programming (e.g., data processing, file manipulation, spreadsheet operations) rather than GUI automation. This component is **optional** and disabled by default due to security implications.

For information about the CodeAgent that orchestrates code execution decisions, see 3.3 CodeAgent for Programmatic Execution. For the broader AgentS3 architecture, see 3.1 AgentS3 Architecture.

## Overview and Purpose

The Local Coding Environment consists of two main classes defined in `gui_agents/s3/utils/local_env.py`:
- `LocalController`: Executes bash and python scripts with subprocess management [gui_agents/s3/utils/local_env.py:6-71]().
- `LocalEnv`: Wrapper class that provides a controller interface compatible with CodeAgent [gui_agents/s3/utils/local_env.py:73-78]().

When enabled, this environment allows AgentS3 to transition from GUI-based interactions to programmatic task completion for appropriate scenarios such as bulk file operations, data transformations, or system configuration tasks.

**Sources**: [gui_agents/s3/utils/local_env.py:1-78]()

## Architecture

The following diagram bridges the Natural Language task space to the specific code entities responsible for local execution.

### Execution Entity Map
```mermaid
graph TB
    subgraph "Natural Language Space"
        Task["'Process CSV files'"]
        Instruction["'Run bash script to list files'"]
    end
    
    subgraph "Code Entity Space"
        AgentS3["AgentS3<br/>(Main Orchestrator)"]
        CodeAgent["CodeAgent<br/>(Code Generation)"]
        OSWorldACI["OSWorldACI<br/>(Grounding Agent)"]
        LocalEnv["LocalEnv<br/>(Environment Wrapper)"]
        LocalController["LocalController<br/>(Code Executor)"]
    end
    
    subgraph "System Execution"
        Subprocess["subprocess.run"]
        Bash["/bin/bash -lc"]
        Python["sys.executable -c"]
    end
    
    Task --> AgentS3
    Instruction --> AgentS3
    
    AgentS3 --> OSWorldACI
    OSWorldACI --> CodeAgent
    CodeAgent --> LocalEnv
    LocalEnv --> LocalController
    
    LocalController -- "run_bash_script()" --> Bash
    LocalController -- "run_python_script()" --> Python
    Bash --> Subprocess
    Python --> Subprocess
```

**Sources**: [gui_agents/s3/utils/local_env.py:1-78](), [gui_agents/s3/cli_app.py:14-16](), [gui_agents/s3/cli_app.py:346-361]()

## LocalController Implementation

The `LocalController` class provides low-level code execution capabilities with subprocess management.

### Class Structure

```mermaid
classDiagram
    class LocalController {
        +run_bash_script(code: str, timeout: int) Dict
        +run_python_script(code: str) Dict
    }
    
    class ResponseDict {
        +status: str
        +returncode: int
        +output: str
        +error: str
    }
    
    LocalController ..> ResponseDict : returns
```

**Sources**: [gui_agents/s3/utils/local_env.py:6-71]()

### Bash Script Execution

The `run_bash_script` method executes bash commands with the following characteristics [gui_agents/s3/utils/local_env.py:13-46]():

| Feature | Implementation |
|---------|----------------|
| **Execution Method** | `subprocess.run(["/bin/bash", "-lc", code], ...)` [gui_agents/s3/utils/local_env.py:15-20]() |
| **Timeout** | Default 30 seconds (configurable) [gui_agents/s3/utils/local_env.py:13]() |
| **Output Capture** | Both stdout and stderr combined [gui_agents/s3/utils/local_env.py:21]() |
| **Return Format** | Dict with `status`, `returncode`, `output`, `error` keys [gui_agents/s3/utils/local_env.py:27-32]() |
| **Exception Handling** | `TimeoutExpired` and general exceptions caught [gui_agents/s3/utils/local_env.py:33-46]() |

The `-lc` flags ensure the bash script runs as a login shell, loading user profile configurations [gui_agents/s3/utils/local_env.py:16]().

**Sources**: [gui_agents/s3/utils/local_env.py:13-46]()

### Python Script Execution

The `run_python_script` method executes Python code using the same interpreter that runs Agent-S [gui_agents/s3/utils/local_env.py:48-70]():

| Feature | Implementation |
|---------|----------------|
| **Execution Method** | `subprocess.run([sys.executable, "-c", code], ...)` [gui_agents/s3/utils/local_env.py:50-54]() |
| **Interpreter** | Uses `sys.executable` (same as current Python) [gui_agents/s3/utils/local_env.py:51]() |
| **Output Capture** | Separate stdout and stderr [gui_agents/s3/utils/local_env.py:61-62]() |
| **Return Format** | Dict with `status`, `return_code`, `output`, `error` keys [gui_agents/s3/utils/local_env.py:58-63]() |

**Sources**: [gui_agents/s3/utils/local_env.py:48-70]()

### Execution Flow

```mermaid
sequenceDiagram
    participant CA as CodeAgent
    participant LE as LocalEnv
    participant LC as LocalController
    participant SP as subprocess
    
    CA->>LE: Execute code request
    LE->>LC: run_python_script(code) OR run_bash_script(code)
    
    alt Python Execution
        LC->>SP: subprocess.run([sys.executable, "-c", code])
        SP-->>LC: CompletedProcess
    else Bash Execution
        LC->>SP: subprocess.run(["/bin/bash", "-lc", code])
        SP-->>LC: CompletedProcess (or TimeoutExpired)
    end
    
    LC->>LC: Print output to console
    LC-->>LE: Return dict (status, output, error)
    LE-->>CA: Execution result
```

**Sources**: [gui_agents/s3/utils/local_env.py:13-70]()

## LocalEnv Class

The `LocalEnv` class is a simple wrapper that provides a standardized interface compatible with other environment abstractions used by `CodeAgent` [gui_agents/s3/utils/local_env.py:73-78]().

```python
class LocalEnv:
    """Simple environment that provides a controller compatible with CodeAgent."""
    def __init__(self):
        self.controller = LocalController()
```

This design exposes a `controller` attribute that `CodeAgent` interacts with through the `run_bash_script` and `run_python_script` methods.

**Sources**: [gui_agents/s3/utils/local_env.py:73-78]()

## Integration with AgentS3

### CLI Configuration

The local coding environment is enabled via the `--enable_local_env` command-line flag in the CLI application [gui_agents/s3/cli_app.py:313-317]().

### Initialization Flow

```mermaid
graph LR
    subgraph "CLI Entry Point"
        ArgParse["argparse<br/>--enable_local_env"]
    end
    
    subgraph "LocalEnv Logic"
        CheckFlag{args.enable_local_env?}
        CreateEnv["local_env = LocalEnv()"]
        NullEnv["local_env = None"]
    end
    
    subgraph "Agent Initialization"
        InjectACI["OSWorldACI(env=local_env, ...)"]
        InjectS3["AgentS3(..., grounding_agent, ...)"]
    end
    
    ArgParse --> CheckFlag
    CheckFlag -->|True| CreateEnv
    CheckFlag -->|False| NullEnv
    CreateEnv --> InjectACI
    NullEnv --> InjectACI
    InjectACI --> InjectS3
```

**Sources**: [gui_agents/s3/cli_app.py:313-361]()

## Security Considerations

### Warning System

The `cli_app.py` displays an explicit warning when the local environment is enabled [gui_agents/s3/cli_app.py:348-352]():

```python
if args.enable_local_env:
    print("⚠️  WARNING: Local coding environment enabled. "
          "This will execute arbitrary code locally!")
    local_env = LocalEnv()
```

### Security Model

| Aspect | Details |
|--------|---------|
| **Execution Permissions** | Runs with the same permissions as the user executing Agent-S. |
| **Arbitrary Code** | LLM-generated code is executed without sandboxing [gui_agents/s3/utils/local_env.py:9-11](). |
| **Timeout Protection** | Bash scripts timeout after 30 seconds [gui_agents/s3/utils/local_env.py:13](). |
| **No Sandboxing** | Direct subprocess execution on the host machine [gui_agents/s3/utils/local_env.py:15-20](). |

**Sources**: [gui_agents/s3/utils/local_env.py:8-11](), [gui_agents/s3/cli_app.py:348-352]()

## Output Handling

Both execution methods print output directly to the console for debugging [gui_agents/s3/utils/local_env.py:23-25](), [gui_agents/s3/utils/local_env.py:55-57]():

```python
# Bash output in LocalController.run_bash_script
print("BASH OUTPUT =======================================")
print(output)
print("BASH OUTPUT =======================================")

# Python output in LocalController.run_python_script
print("PYTHON OUTPUT =======================================")
print(proc.stdout or "")
print("PYTHON OUTPUT =======================================")
```

This allows developers to monitor code execution in real-time through the terminal logs.

**Sources**: [gui_agents/s3/utils/local_env.py:23-25](), [gui_agents/s3/utils/local_env.py:55-57]()

---

# Page: Procedural Memory and Prompts

# Procedural Memory and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s3/memory/procedural_memory.py](gui_agents/s3/memory/procedural_memory.py)
- [gui_agents/s3/utils/formatters.py](gui_agents/s3/utils/formatters.py)

</details>



This document describes the procedural memory and prompt template system used by AgentS3 components. Procedural memory in Agent-S refers to the structured prompt templates that define how agents reason, act, and communicate. These templates encode task-specific guidelines, action APIs, and reasoning patterns that guide agent behavior.

For information about how these prompts are used during execution, see the Worker and Reflection System ([gui_agents/s3/agents/worker.py:1-450]()), CodeAgent ([gui_agents/s3/agents/code_agent.py:1-350]()), and Behavior Best-of-N ([gui_agents/s3/bbon/behavior_narrator.py:1-273]()) pages.

## Procedural Memory Architecture

The procedural memory system is implemented as a centralized class `PROCEDURAL_MEMORY` in `gui_agents/s3/memory/procedural_memory.py` that stores static prompt templates as class attributes and methods. These templates are used by various AgentS3 components to construct their system prompts and guide LLM behavior.

```mermaid
graph TB
    subgraph "Procedural Memory System [gui_agents/s3/memory/procedural_memory.py]"
        PM["PROCEDURAL_MEMORY<br/>Class"]
        
        WorkerPrompt["construct_simple_worker_<br/>procedural_memory()"]
        ReflectionPrompt["REFLECTION_ON_<br/>TRAJECTORY"]
        CodePrompt["CODE_AGENT_PROMPT"]
        SummaryPrompt["CODE_SUMMARY_<br/>AGENT_PROMPT"]
        TextPrompt["PHRASE_TO_WORD_<br/>COORDS_PROMPT"]
        BehaviorPrompt["BEHAVIOR_NARRATOR_<br/>SYSTEM_PROMPT"]
        JudgePrompt["VLM_EVALUATOR_PROMPT_<br/>COMPARATIVE_BASELINE"]
        FeedbackPrompt["FORMATTING_FEEDBACK_<br/>PROMPT"]
    end
    
    subgraph "AgentS3 Components"
        Worker["WorkerAgent [gui_agents/s3/agents/worker.py]"]
        Reflection["ReflectionAgent [gui_agents/s3/agents/reflection.py]"]
        CodeAgent["CodeAgent [gui_agents/s3/agents/code_agent.py]"]
        CodeSummary["CodeSummarizer [gui_agents/s3/agents/code_agent.py]"]
        TextSpan["OSWorldACI.generate_text_coords()"]
        Narrator["BehaviorNarrator [gui_agents/s3/bbon/behavior_narrator.py]"]
        Judge["ComparativeJudge [gui_agents/s3/bbon/comparative_judge.py]"]
    end
    
    PM --> WorkerPrompt
    PM --> ReflectionPrompt
    PM --> CodePrompt
    PM --> SummaryPrompt
    PM --> TextPrompt
    PM --> BehaviorPrompt
    PM --> JudgePrompt
    PM --> FeedbackPrompt
    
    WorkerPrompt --> Worker
    ReflectionPrompt --> Reflection
    CodePrompt --> CodeAgent
    SummaryPrompt --> CodeSummary
    TextPrompt --> TextSpan
    BehaviorPrompt --> Narrator
    JudgePrompt --> Judge
```

**Sources:** [gui_agents/s3/memory/procedural_memory.py:5-396]()

## Prompt Template Catalog

The following table summarizes all prompt templates in the procedural memory system:

| Template Name | Purpose | Used By | Line Reference |
|---------------|---------|---------|----------------|
| `construct_simple_worker_procedural_memory()` | Main worker agent prompt with API docs and guidelines | Worker Agent | [gui_agents/s3/memory/procedural_memory.py:13-123]() |
| `REFLECTION_ON_TRAJECTORY` | Trajectory analysis and cycle detection | Reflection Agent | [gui_agents/s3/memory/procedural_memory.py:126-151]() |
| `PHRASE_TO_WORD_COORDS_PROMPT` | Text grounding via OCR word selection | Text Span Agent (OSWorldACI) | [gui_agents/s3/memory/procedural_memory.py:153-166]() |
| `CODE_AGENT_PROMPT` | Code execution guidelines and step-by-step approach | CodeAgent | [gui_agents/s3/memory/procedural_memory.py:168-285]() |
| `CODE_SUMMARY_AGENT_PROMPT` | Code execution summarization | Code Summarizer | [gui_agents/s3/memory/procedural_memory.py:287-309]() |
| `BEHAVIOR_NARRATOR_SYSTEM_PROMPT` | Before/after screenshot analysis | BehaviorNarrator (bBoN) | [gui_agents/s3/memory/procedural_memory.py:311-340]() |
| `VLM_EVALUATOR_PROMPT_COMPARATIVE_BASELINE` | Multi-trajectory comparative evaluation | ComparativeJudge (bBoN) | [gui_agents/s3/memory/procedural_memory.py:342-395]() |
| `FORMATTING_FEEDBACK_PROMPT` | Generic formatting error feedback | All agents (error recovery) | [gui_agents/s3/memory/procedural_memory.py:7-10]() |

**Sources:** [gui_agents/s3/memory/procedural_memory.py:5-396]()

## Worker Agent Prompt Construction

The worker agent prompt is dynamically constructed by the `construct_simple_worker_procedural_memory()` method, which takes the agent class and a list of skipped actions as parameters. This method generates a comprehensive prompt that includes:

### Prompt Structure

```mermaid
graph LR
    subgraph "construct_simple_worker_procedural_memory"
        Input1["agent_class [e.g. OSWorldACI]"]
        Input2["skipped_actions [list]"]
        
        Section1["Task Context"]
        Section2["Agent Usage Guidelines"]
        Section3["API Documentation"]
        Section4["Response Format"]
        
        Input1 --> Section3
        Input2 --> Section3
        
        Section1 --> Output["Final Worker Prompt"]
        Section2 --> Output
        Section3 --> Output
        Section4 --> Output
    end
```

### Key Sections

**1. Agent Usage Guidelines** ([gui_agents/s3/memory/procedural_memory.py:20-65]())

This section provides strategic guidance on when to use GUI actions versus code agent execution:

| Agent Type | Use Cases | Examples |
|------------|-----------|----------|
| **GUI Agent** | Clicking, typing, navigation, visual UI interactions | File operations, menu navigation, clicking buttons, application-specific features |
| **Code Agent** | Spreadsheet calculations, data manipulation, bulk operations | Formulas, filtering, sorting, data processing, formatting changes |

Critical guidelines include:
- **Code agent delegation strategy**: Pass full task instruction without rewording to prevent hallucination [gui_agents/s3/memory/procedural_memory.py:36-36]().
- **Code agent result interpretation**: Understanding `DONE`, `FAIL`, and `BUDGET_EXHAUSTED` completion reasons [gui_agents/s3/memory/procedural_memory.py:46-50]().
- **Verification requirement**: Always verify code agent results with GUI actions before calling `agent.done()` [gui_agents/s3/memory/procedural_memory.py:53-53]().
- **Application restart requirement**: Must close and reopen applications after code agent file modifications [gui_agents/s3/memory/procedural_memory.py:54-54]().

**2. API Documentation Auto-Generation** ([gui_agents/s3/memory/procedural_memory.py:74-85]())

The method uses reflection to dynamically document all `@agent_action` decorated methods from the agent class:

```python
for attr_name in dir(agent_class):
    if attr_name in skipped_actions:
        continue
    attr = getattr(agent_class, attr_name)
    if callable(attr) and hasattr(attr, "is_agent_action"):
        signature = inspect.signature(attr)
        procedural_memory += f"""
    def {attr_name}{signature}:
    '''{attr.__doc__}'''
        """
```

This ensures the prompt always reflects the actual available actions from the ACI implementation (e.g., `OSWorldACI`).

**3. Response Format Template** ([gui_agents/s3/memory/procedural_memory.py:88-114]())

Defines the structured output format with four components:
1. **Previous action verification**: Analyze success/failure of last action.
2. **Screenshot Analysis**: Describe current desktop state.
3. **Next Action**: Natural language decision.
4. **Grounded Action**: Single Python code block with one API call (e.g., `agent.click(...)`).

**Sources:** [gui_agents/s3/memory/procedural_memory.py:13-123](), [gui_agents/s3/utils/common_utils.py:1-50]()

## Reflection Agent Prompt

The `REFLECTION_ON_TRAJECTORY` prompt guides the reflection agent in analyzing worker trajectories to detect cycles and provide feedback.

### Reflection Cases

```mermaid
graph TB
    Input["Trajectory:<br/>Images + Actions + CoT"]
    
    Analysis["Reflection Agent<br/>REFLECTION_ON_TRAJECTORY"]
    
    Case1["Case 1: Off Track<br/>Cycles or No Progress"]
    Case2["Case 2: On Track<br/>Continue as Planned"]
    Case3["Case 3: Complete<br/>Task Finished"]
    
    Input --> Analysis
    Analysis --> Case1
    Analysis --> Case2
    Analysis --> Case3
    
    Case1 --> Feedback1["Highlight Issues<br/>Encourage Modification"]
    Case2 --> Feedback2["Affirm Current Plan"]
    Case3 --> Feedback3["Confirm Completion"]
```

### Key Features

1. **Code Agent Awareness** ([gui_agents/s3/memory/procedural_memory.py:131-136]())
   - Recognizes that file modifications and application restarts may be legitimate code agent actions.
   - Prevents false positives when detecting "errors" by considering code agent reports.

2. **Cycle Detection** ([gui_agents/s3/memory/procedural_memory.py:139-146]())
   - Primary focus: Identify repeated action patterns with no progress.
   - Explicitly highlight why trajectory is incorrect.

**Sources:** [gui_agents/s3/memory/procedural_memory.py:126-151]()

## Code Agent Prompts

The code execution system uses two distinct prompts for execution and summarization.

### CODE_AGENT_PROMPT Structure

The `CODE_AGENT_PROMPT` ([gui_agents/s3/memory/procedural_memory.py:168-285]()) emphasizes several critical sections (all prefixed with "CRITICAL:"):

| Guideline | Purpose | Line Reference |
|-----------|---------|----------------|
| **Incremental Step-by-Step** | Break complex tasks into self-contained steps, each with focused code | [gui_agents/s3/memory/procedural_memory.py:179-190]() |
| **Data Format** | Store proper data types, not formatted strings; limit validation ranges | [gui_agents/s3/memory/procedural_memory.py:191-198]() |
| **File Modification Strategy** | Modify existing open files in-place, not create new files | [gui_agents/s3/memory/procedural_memory.py:199-209]() |
| **Verification Instructions** | Provide clear guidance for GUI agent verification | [gui_agents/s3/memory/procedural_memory.py:240-248]() |

### Response Format

The code agent must respond with exactly this structure ([gui_agents/s3/memory/procedural_memory.py:249-275]()):
- `` for reasoning.
- `<answer>...</answer>` containing a single code block (python or bash) or a termination signal (`DONE`/`FAIL`).

### CODE_SUMMARY_AGENT_PROMPT

The summarizer prompt ([gui_agents/s3/memory/procedural_memory.py:287-309]()) focuses on:
- Summarizing code logic and approach at each step.
- Describing outputs and results produced.
- **Critical**: Including verification instructions for the GUI agent to follow.

**Sources:** [gui_agents/s3/memory/procedural_memory.py:168-309]()

## Text Grounding and Evaluation Prompts

### PHRASE_TO_WORD_COORDS_PROMPT

Enables text-based grounding by having the LLM select specific OCR word IDs from a table [gui_agents/s3/memory/procedural_memory.py:153-166](). This is utilized by `OSWorldACI.generate_text_coords()` [gui_agents/s3/agents/grounding.py:285-326]().

### BEHAVIOR_NARRATOR_SYSTEM_PROMPT

This prompt ([gui_agents/s3/memory/procedural_memory.py:311-340]()) guides the narrator in generating fact captions from before/after screenshots. It instructs the narrator to recognize visual markers like:
- **Red circle labeled "Click"**: Click action location.
- **Blue circle labeled "MoveTo"**: Mouse movement.
- **Green circle labeled "DragTo"**: Drag operation path.

### VLM_EVALUATOR_PROMPT_COMPARATIVE_BASELINE

This prompt ([gui_agents/s3/memory/procedural_memory.py:342-395]()) enables comparative evaluation of multiple agent trajectories. It requires the judge to:
- Explicitly list and verify key constraints [gui_agents/s3/memory/procedural_memory.py:370-380]().
- Cite fact captions for accurate changes [gui_agents/s3/memory/procedural_memory.py:382-385]().

**Sources:** [gui_agents/s3/memory/procedural_memory.py:153-395](), [gui_agents/s3/bbon/behavior_narrator.py:19-273](), [gui_agents/s3/bbon/comparative_judge.py:62-149]()

## Formatting Feedback and Validation

The `FORMATTING_FEEDBACK_PROMPT` ([gui_agents/s3/memory/procedural_memory.py:7-10]()) provides a generic template for instructing agents to fix formatting errors. This is supported by utility functions in `gui_agents/s3/utils/formatters.py`:

- `SINGLE_ACTION_FORMATTER`: Ensures exactly one agent action in code [gui_agents/s3/utils/formatters.py:16-19]().
- `CODE_VALID_FORMATTER`: Checks if the code is a valid function call with correct parameters [gui_agents/s3/utils/formatters.py:37-40]().
- `THOUGHTS_ANSWER_TAG_FORMATTER`: Validates presence of `<thoughts>` and `<answer>` tags [gui_agents/s3/utils/formatters.py:44-47]().

**Sources:** [gui_agents/s3/memory/procedural_memory.py:7-10](), [gui_agents/s3/utils/formatters.py:1-59]()

---

# Page: Agent-Computer Interface (ACI)

# Agent-Computer Interface (ACI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/agents/grounding.py](gui_agents/s2/agents/grounding.py)
- [gui_agents/s3/agents/grounding.py](gui_agents/s3/agents/grounding.py)

</details>



The Agent-Computer Interface (ACI) system provides a unified abstraction layer that bridges high-level agent intentions with low-level operating system interactions. The ACI translates natural language descriptions of UI elements (e.g., "the blue submit button in the top-right corner") into precise screen coordinates and executable PyAutoGUI commands, enabling autonomous GUI automation without hardcoded coordinates.

The ACI is a critical component across all Agent-S versions (S1, S2, S2.5, S3), with the primary implementation being `OSWorldACI` for desktop environments. In Agent-S3, the ACI layer also integrates with `CodeAgent` for programmatic execution of Python and Bash code as an alternative to GUI interaction for certain tasks.

## Purpose and Architecture

The ACI system decouples agent planning from low-level execution details, providing:

- **Visual Grounding**: Converts natural language element descriptions to (x, y) coordinates using vision-language models.
- **Text Grounding**: Locates text spans using OCR and text matching for precise text selection.
- **Action Primitives**: Provides a library of decorated `@agent_action` methods (click, type, scroll, etc.).
- **Code Generation**: Translates high-level actions into executable PyAutoGUI commands.
- **Platform Abstraction**: Handles OS-specific differences (macOS, Linux, Windows) transparently.

**ACI System Architecture Diagram**

```mermaid
graph TB
    subgraph "Agent Versions"
        AgentS3["AgentS3<br/>gui_agents.s3.agents.agent_s"]
        AgentS2["AgentS2<br/>gui_agents.s2.agents.agent_s"]
        Worker_S3["Worker<br/>gui_agents.s3.agents.worker"]
        Worker_S2["Worker<br/>gui_agents.s2.agents.worker"]
    end
    
    subgraph "ACI Implementation"
        OSWorldACI_S3["OSWorldACI<br/>gui_agents.s3.agents.grounding"]
        OSWorldACI_S2["OSWorldACI<br/>gui_agents.s2.agents.grounding"]
        ACI_Base["ACI<br/>base class with notes"]
    end
    
    subgraph "Grounding Mechanisms"
        GroundingModel["LMMAgent<br/>grounding_model<br/>UI-TARS-1.5-7B"]
        TextSpanAgent["LMMAgent<br/>text_span_agent<br/>OCR + LLM matching"]
        OCR["pytesseract<br/>get_ocr_elements()"]
    end
    
    subgraph "Optional Components (S3)"
        CodeAgent["CodeAgent<br/>gui_agents.s3.agents.code_agent"]
        LocalEnv["LocalEnv<br/>gui_agents.s3.utils.local_env"]
    end
    
    subgraph "Execution Layer"
        PyAutoGUI_Cmds["PyAutoGUI Commands<br/>click(), type(), scroll()"]
        PlatformCode["Platform-Specific Code<br/>wmctrl, AppleScript, Win32"]
    end
    
    AgentS3 --> Worker_S3
    AgentS2 --> Worker_S2
    Worker_S3 --> OSWorldACI_S3
    Worker_S2 --> OSWorldACI_S2
    
    OSWorldACI_S3 --> GroundingModel
    OSWorldACI_S3 --> TextSpanAgent
    OSWorldACI_S2 --> GroundingModel
    OSWorldACI_S2 --> TextSpanAgent
    
    TextSpanAgent --> OCR
    
    OSWorldACI_S3 -.->|optional| CodeAgent
    CodeAgent -.-> LocalEnv
    
    OSWorldACI_S3 --> PyAutoGUI_Cmds
    OSWorldACI_S2 --> PyAutoGUI_Cmds
    PyAutoGUI_Cmds --> PlatformCode
    
    ACI_Base -.->|inherits| OSWorldACI_S3
    ACI_Base -.->|inherits| OSWorldACI_S2
```

**Sources:** [gui_agents/s2/agents/grounding.py:19-22](), [gui_agents/s2/agents/grounding.py:159-192](), [gui_agents/s3/agents/grounding.py:19-22](), [gui_agents/s3/agents/grounding.py:180-225]()

## Core ACI Components

### Base ACI Class

The `ACI` base class provides minimal state management for storing interaction notes:

```python
class ACI:
    def __init__(self):
        self.notes: List[str] = []  # Text buffer for save_to_knowledge()
```

**Sources:** [gui_agents/s2/agents/grounding.py:19-22](), [gui_agents/s3/agents/grounding.py:19-22]()

### OSWorldACI Class Structure

**OSWorldACI Class Diagram**

```mermaid
classDiagram
    class ACI {
        +List~str~ notes
    }
    
    class OSWorldACI {
        +str platform
        +int width
        +int height
        +List~str~ notes
        +Optional~List~int~~ coords1
        +Optional~List~int~~ coords2
        +Dict engine_params_for_grounding
        +LMMAgent grounding_model
        +LMMAgent text_span_agent
        +Optional~LocalEnv~ env
        +__init__(platform, engine_params_for_generation, engine_params_for_grounding, width, height, env)
        +generate_coords(ref_expr, obs) List~int~
        +get_ocr_elements(b64_image_data) Tuple
        +generate_text_coords(phrase, obs, alignment) List~int~
        +assign_coordinates(plan, obs) void
        +resize_coordinates(coordinates) List~int~
        +click(element_description, num_clicks, button_type, hold_keys) str
        +type(element_description, text, overwrite, enter) str
        +scroll(element_description, clicks, shift) str
        +drag_and_drop(starting_description, ending_description, hold_keys) str
        +highlight_text_span(starting_phrase, ending_phrase) str
        +switch_applications(app_code) str
        +open(app_or_filename) str
        +hotkey(keys) str
        +hold_and_press(hold_keys, press_keys) str
        +set_cell_values(cell_values, app_name, sheet_name) str
        +save_to_knowledge(text) str
        +wait(time) str
        +done(return_value) str
        +fail() str
    }
    
    ACI <|-- OSWorldACI
```

The `OSWorldACI.__init__()` method in [gui_agents/s3/agents/grounding.py:181-225]() initializes the necessary components for visual and text grounding. For details on the initialization and coordinate generation, see [OSWorldACI Implementation](#4.1).

**Sources:** [gui_agents/s3/agents/grounding.py:180-225](), [gui_agents/s2/agents/grounding.py:159-192]()

## Visual and Text Grounding

The ACI employs two complementary grounding mechanisms to translate natural language into screen coordinates.

### Visual Grounding with Vision-Language Models

The `generate_coords()` method uses vision-language models (typically UI-TARS) to locate UI elements. It sends the screenshot and a natural language query to the `grounding_model` and parses the response for coordinates [gui_agents/s3/agents/grounding.py:228-245]().

### Text Grounding with OCR

The `generate_text_coords()` method uses OCR (via `pytesseract`) and a `text_span_agent` to locate specific text on the screen. This is particularly useful for tasks requiring precise text selection or clicking specific labels [gui_agents/s3/agents/grounding.py:284-325]().

For details on these processes, see [Visual and Text Grounding](#4.2).

**Sources:** [gui_agents/s3/agents/grounding.py:228-245](), [gui_agents/s3/agents/grounding.py:284-325](), [gui_agents/s3/agents/grounding.py:247-281]()

## Agent Action Primitives

The ACI provides a library of `@agent_action` decorated methods. These methods do not execute the actions directly; instead, they generate Python code (primarily using `pyautogui`) that is later executed in the target environment.

### Core Interaction Actions

| Action | Method | Description |
|--------|--------|-------------|
| **click** | `click()` | Performs mouse clicks on elements [gui_agents/s3/agents/grounding.py:404-428]() |
| **type** | `type()` | Enters text into input fields [gui_agents/s3/agents/grounding.py:452-499]() |
| **scroll** | `scroll()` | Scrolls the view at a specific location [gui_agents/s3/agents/grounding.py:571-584]() |
| **drag_and_drop**| `drag_and_drop()`| Drags from one element to another [gui_agents/s3/agents/grounding.py:511-535]() |

For a complete list and documentation of all primitives, see [Agent Action Primitives](#4.3).

**Sources:** [gui_agents/s3/agents/grounding.py:404-634](), [gui_agents/s2/agents/grounding.py:370-600]()

## Coordinate Systems and PyAutoGUI Execution

The ACI manages the transformation between different coordinate spaces. Grounding models often operate on a normalized space (e.g., 1000x1000), while the actual execution happens in screen space (e.g., 1920x1080).

### Coordinate Scaling

The `resize_coordinates()` method performs this mapping based on the `engine_params_for_grounding` configuration [gui_agents/s3/agents/grounding.py:359-375]().

**Coordinate Scaling Pipeline**

```mermaid
graph LR
    subgraph "Input Spaces"
        GROUNDING["Grounding Model Output<br/>grounding_width x grounding_height<br/>e.g., 1000x1000"]
        OCR["OCR Element Coords<br/>Image pixel coordinates"]
    end
    
    subgraph "Transformation"
        RESIZE["resize_coordinates()"]
    end
    
    subgraph "Output Space"
        SCREEN["Screen Coordinates<br/>self.width x self.height<br/>e.g., 1920x1080"]
    end
    
    GROUNDING --> RESIZE
    OCR --> RESIZE
    RESIZE --> SCREEN
```

### Execution Flow

The generated code strings are returned to the agent's main loop and executed via `exec()` or passed to a `LocalEnv` for local execution. For details on scaling and execution, see [Coordinate Systems and PyAutoGUI Execution](#4.4).

**Sources:** [gui_agents/s3/agents/grounding.py:359-375](), [gui_agents/s3/agents/grounding.py:329-357](), [gui_agents/s2/cli_app.py:209-217]()

## Platform-Specific Actions

The ACI handles OS-specific logic for actions like switching or opening applications.

| Platform | Strategy | Implementation |
|----------|----------|----------------|
| **Linux** | `wmctrl` | Uses `UBUNTU_APP_SETUP` template [gui_agents/s3/agents/grounding.py:30-48]() |
| **macOS** | Spotlight | `command` + `space` hotkey [gui_agents/s3/agents/grounding.py:431-442]() |
| **Windows**| Start Menu| `win` + `d` hotkey [gui_agents/s3/agents/grounding.py:431-442]() |

### LibreOffice UNO Integration

The `set_cell_values()` method uses a specialized `SET_CELL_VALUES_CMD` template [gui_agents/s3/agents/grounding.py:51-176]() to interact with LibreOffice Calc via the UNO bridge [gui_agents/s3/agents/grounding.py:556-568]().

**Sources:** [gui_agents/s3/agents/grounding.py:30-48](), [gui_agents/s3/agents/grounding.py:51-176](), [gui_agents/s3/agents/grounding.py:431-442](), [gui_agents/s3/agents/grounding.py:556-568]()

---

# Page: OSWorldACI Implementation

# OSWorldACI Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/agents/grounding.py](gui_agents/s2/agents/grounding.py)
- [gui_agents/s3/agents/grounding.py](gui_agents/s3/agents/grounding.py)

</details>



This document covers the implementation of the `OSWorldACI` class, the primary Agent-Computer Interface (ACI) used across Agent-S versions (S2, S2.5, and S3) for translating high-level natural language instructions into executable desktop automation code. The class serves as the grounding layer that bridges agent intentions to low-level GUI actions through visual grounding, OCR-based text detection, and PyAutoGUI code generation.

## Class Hierarchy and Initialization

The `OSWorldACI` class inherits from the base `ACI` class and provides platform-agnostic desktop automation capabilities:

**Base ACI Class Structure**
```mermaid
graph TB
    ACI["ACI base class<br/>gui_agents/s3/agents/grounding.py:19-22"]
    OSWorldACI["OSWorldACI<br/>gui_agents/s3/agents/grounding.py:179"]
    
    ACI -->|inherits| OSWorldACI
    
    ACI -.->|has| notes["notes: List[str]<br/>Knowledge buffer"]
    
    OSWorldACI -.->|has| grounding_model["grounding_model<br/>LMMAgent for visual grounding"]
    OSWorldACI -.->|has| text_span_agent["text_span_agent<br/>LMMAgent for text grounding"]
    OSWorldACI -.->|has| code_agent["code_agent (S3 only)<br/>CodeAgent for programmatic execution"]
    OSWorldACI -.->|has| env["env<br/>Desktop environment controller"]
```

**Sources:** [gui_agents/s3/agents/grounding.py:19-22](), [gui_agents/s3/agents/grounding.py:179-227](), [gui_agents/s2/agents/grounding.py:19-22](), [gui_agents/s2/agents/grounding.py:159-192]()

### OSWorldACI Initialization Parameters

The initialization signature differs between S2 and S3 versions:

| Parameter | Type | S2/S2.5 | S3 | Description |
|-----------|------|------|-----|-------------|
| `env` | Environment | ❌ | ✅ | Desktop environment with `controller` for code execution |
| `platform` | str | ✅ | ✅ | OS platform: `"linux"`, `"darwin"`, `"windows"` |
| `engine_params_for_generation` | Dict | ✅ | ✅ | LLM config for text grounding agent |
| `engine_params_for_grounding` | Dict | ✅ | ✅ | Vision model config for visual grounding |
| `width` | int | ✅ (default 1920) | ✅ (default 1920) | Target screen width |
| `height` | int | ✅ (default 1080) | ✅ (default 1080) | Target screen height |
| `code_agent_budget` | int | ❌ | ✅ (default 20) | Max code execution steps for `CodeAgent` |
| `code_agent_engine_params` | Dict | ❌ | ✅ (optional) | Separate LLM config for code agent |

**Sources:** [gui_agents/s3/agents/grounding.py:180-227](), [gui_agents/s2/agents/grounding.py:160-192]()

## Architecture Overview

OSWorldACI orchestrates multiple components to translate natural language to executable actions:

**OSWorldACI Component Architecture**
```mermaid
graph TB
    Worker["Worker<br/>gui_agents/s3/agents/worker.py"]
    OSWorldACI["OSWorldACI<br/>gui_agents/s3/agents/grounding.py:179"]
    
    subgraph "Grounding Models"
        grounding_model["grounding_model: LMMAgent<br/>Visual UI grounding"]
        text_span_agent["text_span_agent: LMMAgent<br/>OCR-based text grounding"]
    end
    
    subgraph "S3 Code Execution"
        code_agent["code_agent: CodeAgent<br/>Python/Bash execution"]
        env["env.controller<br/>Script execution interface"]
    end
    
    subgraph "State Management"
        obs["obs: Dict<br/>Current screenshot"]
        notes["notes: List[str]<br/>Knowledge buffer"]
        current_task["current_task_instruction: str<br/>Task context"]
        last_result["last_code_agent_result: Dict<br/>Code execution output"]
    end
    
    subgraph "Action Methods"
        agent_actions["@agent_action methods<br/>click, type, scroll, etc."]
    end
    
    Worker -->|calls| OSWorldACI
    OSWorldACI -->|uses| grounding_model
    OSWorldACI -->|uses| text_span_agent
    OSWorldACI -->|uses| code_agent
    code_agent -->|executes via| env
    
    OSWorldACI -->|maintains| obs
    OSWorldACI -->|maintains| notes
    OSWorldACI -->|maintains| current_task
    OSWorldACI -->|maintains| last_result
    
    OSWorldACI -->|generates| agent_actions
```

**Sources:** [gui_agents/s3/agents/grounding.py:179-227](), [gui_agents/s3/agents/worker.py:25-60]()

## Grounding System

OSWorldACI implements a dual-mode coordinate generation system combining visual and text-based grounding.

### Visual Grounding with Vision Models

The `generate_coords` method uses vision-language models (e.g., UI-TARS) to locate UI elements:

**Visual Grounding Pipeline**
```mermaid
graph LR
    ref_expr["ref_expr: str<br/>Element description"]
    grounding_model_reset["grounding_model.reset()<br/>Clear conversation state"]
    prompt["Query:{ref_expr}<br/>Output only coordinate"]
    add_message["grounding_model.add_message()<br/>text + screenshot"]
    call_llm["call_llm_safe()<br/>Generate response"]
    parse["re.findall(r'\\d+', response)<br/>Extract numericals"]
    coords["[int(x), int(y)]<br/>Raw coordinates"]
    resize["resize_coordinates()<br/>Scale to screen dimensions"]
    final["[screen_x, screen_y]<br/>Final coordinates"]
    
    ref_expr --> grounding_model_reset
    grounding_model_reset --> prompt
    prompt --> add_message
    add_message --> call_llm
    call_llm --> parse
    parse --> coords
    coords --> resize
    resize --> final
```

**Method Signature:**
- **Input:** `ref_expr: str` (element description), `obs: Dict` (screenshot data)
- **Output:** `List[int]` containing `[x, y]` coordinates
- **Implementation:** [gui_agents/s3/agents/grounding.py:229-245]()

The `resize_coordinates` method scales from grounding model dimensions to actual screen dimensions:

```python
# Scaling formula
screen_x = round(grounding_x * self.width / grounding_width)
screen_y = round(grounding_y * self.height / grounding_height)
```

**Sources:** [gui_agents/s3/agents/grounding.py:229-245](), [gui_agents/s3/agents/grounding.py:336-343]()

### Text Grounding with OCR

For text-based interactions, `generate_text_coords` combines `pytesseract` OCR with LLM-based element identification:

**Text Grounding Pipeline**
```mermaid
graph TB
    phrase["phrase: str<br/>Text to locate"]
    get_ocr["get_ocr_elements(screenshot)<br/>pytesseract.image_to_data()"]
    ocr_table["ocr_table: str<br/>Word ID\\tText"]
    ocr_elements["ocr_elements: List[Dict]<br/>id, text, left, top, width, height"]
    
    text_span_agent["text_span_agent.reset()<br/>Clear state"]
    add_prompt["add_message(alignment + phrase + ocr_table)<br/>User prompt"]
    add_screenshot["add_message(screenshot)<br/>Image context"]
    call_llm["call_llm_safe(text_span_agent)<br/>Generate word ID"]
    parse_id["re.findall(r'\\d+', response)<br/>Extract text_id"]
    
    elem_lookup["elem = ocr_elements[text_id]<br/>Get bounding box"]
    calc_coords["Calculate coordinates<br/>based on alignment"]
    final_coords["[x, y]<br/>Text coordinates"]
    
    phrase --> get_ocr
    get_ocr --> ocr_table
    get_ocr --> ocr_elements
    
    phrase --> text_span_agent
    text_span_agent --> add_prompt
    ocr_table --> add_prompt
    add_prompt --> add_screenshot
    add_screenshot --> call_llm
    call_llm --> parse_id
    
    parse_id --> elem_lookup
    ocr_elements --> elem_lookup
    elem_lookup --> calc_coords
    calc_coords --> final_coords
```

**Alignment Modes:**

| Mode | Coordinate Calculation | Use Case |
|------|----------------------|----------|
| `"start"` | `[elem["left"], elem["top"] + height//2]` | Beginning of text span |
| `"end"` | `[elem["left"] + elem["width"], elem["top"] + height//2]` | End of text span |
| `""` (default) | `[elem["left"] + width//2, elem["top"] + height//2]` | Center of text |

The `get_ocr_elements` method preprocesses OCR data by cleaning text and organizing elements by block number for the LLM to reason over.

**Sources:** [gui_agents/s3/agents/grounding.py:285-326](), [gui_agents/s3/agents/grounding.py:248-282]()

## Agent Action Methods

OSWorldACI provides `@agent_action` decorated methods that generate PyAutoGUI code. Each method returns a string of Python code to be executed.

### Core GUI Interaction Actions

**Mouse and Click Actions**
```mermaid
graph LR
    click["click(element_description, num_clicks=1,<br/>button_type='left', hold_keys=[])"]
    coords["generate_coords(element_description, obs)<br/>Get [x, y]"]
    resize["resize_coordinates([x, y])<br/>Scale to screen"]
    pycode["'import pyautogui; pyautogui.click(x, y,<br/>clicks=n, button=type)'"]
    
    click --> coords
    coords --> resize
    resize --> pycode
```

| Action Method | Parameters | Generated PyAutoGUI Code Pattern |
|---------------|------------|----------------------------------|
| `click()` | `element_description`, `num_clicks`, `button_type`, `hold_keys` | `pyautogui.click(x, y, clicks=n, button='left')` |
| `scroll()` | `element_description`, `clicks`, `shift` | `pyautogui.moveTo(x, y); pyautogui.vscroll(clicks)` or `pyautogui.hscroll(clicks)` |
| `drag_and_drop()` | `starting_description`, `ending_description`, `hold_keys` | `pyautogui.moveTo(x1, y1); pyautogui.dragTo(x2, y2)` |
| `highlight_text_span()` | `starting_phrase`, `ending_phrase`, `button` | Uses `generate_text_coords()` with alignment for precise text selection |

**Sources:** [gui_agents/s3/agents/grounding.py:345-372](), [gui_agents/s3/agents/grounding.py:605-618](), [gui_agents/s3/agents/grounding.py:474-500](), [gui_agents/s3/agents/grounding.py:502-524]()

### Text Input Actions

The `type()` method handles text entry with special handling for Unicode and overwriting:

**Type Method Flow**
```mermaid
graph TB
    type_call["type(element_description=None,<br/>text='', overwrite=False, enter=False)"]
    check_unicode["Check if text contains<br/>Unicode characters (ord > 127)"]
    
    subgraph "Click Target (if element_description provided)"
        gen_coords["generate_coords(element_description)"]
        click_elem["pyautogui.click(x, y)"]
    end
    
    subgraph "Clear Text (if overwrite=True)"
        select_all["pyautogui.hotkey('ctrl'/'command', 'a')"]
        backspace["pyautogui.press('backspace')"]
    end
    
    subgraph "Input Text"
        ascii_path["ASCII: pyautogui.write(text)"]
        unicode_path["Unicode: pyperclip.copy(text)<br/>pyautogui.hotkey('ctrl'/'command', 'v')"]
    end
    
    subgraph "Press Enter (if enter=True)"
        press_enter["pyautogui.press('enter')"]
    end
    
    type_call --> check_unicode
    type_call --> gen_coords
    gen_coords --> click_elem
    click_elem --> select_all
    select_all --> backspace
    backspace --> check_unicode
    
    check_unicode -->|ASCII| ascii_path
    check_unicode -->|Unicode| unicode_path
    
    ascii_path --> press_enter
    unicode_path --> press_enter
```

**Sources:** [gui_agents/s3/agents/grounding.py:412-462]()

### Application Management Actions

| Action Method | Linux Implementation | macOS Implementation | Windows Implementation |
|---------------|---------------------|----------------------|------------------------|
| `open()` | `pyautogui.hotkey('win'); pyautogui.write(app_name)` | `pyautogui.hotkey('command', 'space'); pyautogui.typewrite(app_name)` | `pyautogui.hotkey('win'); pyautogui.write(app_name)` |
| `switch_applications()` | Uses `UBUNTU_APP_SETUP` with `wmctrl` | Uses Spotlight search | Uses desktop search |

The Linux-specific `UBUNTU_APP_SETUP` code template uses window manager control:

**UBUNTU_APP_SETUP Template**
- Uses `wmctrl -lx` to list windows [gui_agents/s3/agents/grounding.py:36]().
- Uses `difflib.get_close_matches()` for fuzzy app name matching [gui_agents/s3/agents/grounding.py:39]().
- Uses `wmctrl -ia` to focus window [gui_agents/s3/agents/grounding.py:46]().
- Uses `wmctrl -ir` to maximize window [gui_agents/s3/agents/grounding.py:47]().

**Sources:** [gui_agents/s3/agents/grounding.py:390-410](), [gui_agents/s3/agents/grounding.py:373-388](), [gui_agents/s3/agents/grounding.py:30-48]()

### Keyboard Actions

| Action Method | Purpose | Generated Code Pattern |
|---------------|---------|----------------------|
| `hotkey(keys)` | Press key combination | `pyautogui.hotkey('ctrl', 'c')` |
| `hold_and_press(hold_keys, press_keys)` | Hold keys while pressing sequence | `pyautogui.keyDown('shift'); pyautogui.press(['a', 'b']); pyautogui.keyUp('shift')` |
| `wait(time)` | Pause execution | `time.sleep(time)` |

**Sources:** [gui_agents/s3/agents/grounding.py:620-628](), [gui_agents/s3/agents/grounding.py:630-646](), [gui_agents/s3/agents/grounding.py:648-654]()

### Special-Purpose Actions

**Knowledge Management**
```python
# save_to_knowledge(text: List[str])
# Extends self.notes list for information reuse
# Returns "WAIT" to skip action execution
```

**Spreadsheet Manipulation**
```python
# set_cell_values(cell_values: Dict[str, Any], app_name: str, sheet_name: str)
# Uses LibreOffice UNO bridge via Python
# Connects to soffice on port 2002
# Supports formulas, strings, numbers, booleans
```

The `set_cell_values` implementation uses the `SET_CELL_VALUES_CMD` template that:
1. Cleans up TCP connections on port 2002 [gui_agents/s3/agents/grounding.py:107-112]().
2. Starts LibreOffice with socket listening [gui_agents/s3/agents/grounding.py:115-120]().
3. Uses UNO bridge to connect to LibreOffice [gui_agents/s3/agents/grounding.py:122-131]().
4. Identifies target spreadsheet and sheet [gui_agents/s3/agents/grounding.py:141-152]().
5. Sets cell values with type-specific handling [gui_agents/s3/agents/grounding.py:157-170]().

**Task Completion**

| Action Method | Purpose | Behavior |
|---------------|---------|----------|
| `done()` | Signal successful task completion | Returns `"DONE"` string |
| `fail()` | Signal task failure | Returns `"FAIL"` string |

**Sources:** [gui_agents/s3/agents/grounding.py:464-471](), [gui_agents/s3/agents/grounding.py:526-539](), [gui_agents/s3/agents/grounding.py:51-176](), [gui_agents/s3/agents/grounding.py:657-666]()

## CodeAgent Integration (S3 Only)

AgentS3's `OSWorldACI` includes a `CodeAgent` for executing Python and Bash code directly:

**CodeAgent Architecture in OSWorldACI**
```mermaid
graph TB
    Worker["Worker.generate_next_action()<br/>gui_agents/s3/agents/worker.py"]
    plan["Worker generates plan<br/>with call_code_agent() action"]
    
    call_code_agent["OSWorldACI.call_code_agent(task=None)<br/>gui_agents/s3/agents/grounding.py:542-602"]
    
    subgraph "Task Determination"
        check_task["if task is not None:<br/>  task_to_execute = task<br/>else:<br/>  task_to_execute = self.current_task_instruction"]
    end
    
    execute["code_agent.execute(task_to_execute,<br/>screenshot, env.controller)"]
    
    subgraph "CodeAgent Execution"
        CodeAgent["CodeAgent.execute()<br/>gui_agents/s3/agents/code_agent.py:113-276"]
        budget["Budget: code_agent_budget steps<br/>(default 20)"]
        loop["Iterative code generation<br/>and execution loop"]
        controller["env.controller.run_python_script()<br/>env.controller.run_bash_script()"]
    end
    
    result["result: Dict<br/>completion_reason, summary,<br/>execution_history"]
    store["self.last_code_agent_result = result<br/>Store for Worker context"]
    worker_context["Worker adds result to<br/>next generator message"]
    
    Worker --> plan
    plan --> call_code_agent
    call_code_agent --> check_task
    check_task --> execute
    execute --> CodeAgent
    CodeAgent --> budget
    CodeAgent --> loop
    loop --> controller
    
    CodeAgent --> result
    result --> store
    store --> worker_context
    worker_context --> Worker
```

### call_code_agent Method

**Parameters:**
- `task: str = None` - Specific subtask to execute. If `None`, uses `self.current_task_instruction` (the full task) [gui_agents/s3/agents/grounding.py:542-545]().

**Critical Guidelines:**
- Only pass `task` parameter for **specific subtasks** (e.g., "Calculate sum of column B").
- **Never** pass `task` for full tasks - let it default to prevent hallucination [gui_agents/s3/agents/grounding.py:548]().
- **Never** rephrase the original task instruction [gui_agents/s3/agents/grounding.py:551]().

**Execution Flow:**
1. Determines task: subtask (provided) or full task (from `current_task_instruction`) [gui_agents/s3/agents/grounding.py:560-561]().
2. Calls `code_agent.execute()` with task, screenshot, and `env.controller` [gui_agents/s3/agents/grounding.py:575-580]().
3. Stores result in `self.last_code_agent_result` [gui_agents/s3/agents/grounding.py:581]().
4. Returns `"import time; time.sleep(2.222)"` as placeholder code [gui_agents/s3/agents/grounding.py:602]().

**Sources:** [gui_agents/s3/agents/grounding.py:541-602](), [gui_agents/s3/agents/worker.py:210-303]()

### CodeAgent Result Format

The `last_code_agent_result` dictionary contains metadata and execution logs that the Worker adds to its next context window to maintain state across programmatic steps [gui_agents/s3/agents/worker.py:210-303]().

**Sources:** [gui_agents/s3/agents/grounding.py:581](), [gui_agents/s3/agents/worker.py:210-303]()

## Configuration and Usage

### Initialization in Worker

The Worker creates and manages the OSWorldACI instance during its own initialization:

**Worker Integration Pattern**
```mermaid
graph TB
    Worker_init["Worker.__init__()<br/>gui_agents/s3/agents/worker.py:25-60"]
    params["worker_engine_params: Dict<br/>grounding_agent: ACI<br/>platform: str"]
    
    assign_screenshot["Worker.generate_next_action()<br/>grounding_agent.assign_screenshot(obs)"]
    set_task["grounding_agent.set_task_instruction(instruction)"]
    
    generate_plan["Worker calls LLM<br/>generates plan with action code"]
    parse["parse_code_from_string(plan)<br/>Extract action code"]
    create_pyautogui["create_pyautogui_code()<br/>Execute grounding_agent method"]
    
    subgraph "OSWorldACI Execution"
        method_call["Calls @agent_action method<br/>e.g., agent.click()"]
        grounding["generate_coords() or<br/>generate_text_coords()"]
        pyautogui_code["Returns PyAutoGUI code string"]
    end
    
    Worker_init --> params
    params --> assign_screenshot
    assign_screenshot --> set_task
    set_task --> generate_plan
    generate_plan --> parse
    parse --> create_pyautogui
    
    create_pyautogui --> method_call
    method_call --> grounding
    grounding --> pyautogui_code
```

**Sources:** [gui_agents/s3/agents/worker.py:25-60](), [gui_agents/s3/agents/worker.py:179-354]()

### State Management Methods

OSWorldACI maintains state through several setter methods:

| Method | Purpose | Called By |
|--------|---------|-----------|
| `assign_screenshot(obs: Dict)` | Store current screenshot in `self.obs` | Worker at each turn [gui_agents/s3/agents/grounding.py:328-330]() |
| `set_task_instruction(task: str)` | Store task for CodeAgent context | Worker at task start [gui_agents/s3/agents/grounding.py:332-333]() |

The `notes` list serves as a knowledge buffer that persists across actions, populated by `save_to_knowledge()` [gui_agents/s3/agents/grounding.py:464-471]().

**Sources:** [gui_agents/s3/agents/grounding.py:328-333](), [gui_agents/s3/agents/worker.py:184-185]()

---

# Page: Visual and Text Grounding

# Visual and Text Grounding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/agents/grounding.py](gui_agents/s2/agents/grounding.py)
- [gui_agents/s3/agents/grounding.py](gui_agents/s3/agents/grounding.py)

</details>



## Purpose and Scope

This document describes the dual grounding strategy used in Agent-S to convert natural language descriptions and text phrases into precise screen coordinates. Visual grounding uses Large Multimodal Models (LMMs) to locate UI elements from descriptions, while text grounding uses Optical Character Recognition (OCR) to locate specific words or phrases. These grounding methods enable the agent to interact with GUI elements without relying on accessibility trees or hardcoded element identifiers.

For information about how these coordinates are used in action execution, see [Agent Action Primitives](4.3). For details on the grounding agent's role in the overall ACI architecture, see [OSWorldACI Implementation](4.1).

---

## Grounding Strategy Overview

The `OSWorldACI` class implements two distinct grounding approaches selected based on the action type. The system routes descriptions to either a visual model or an OCR-based pipeline.

| Action Type | Grounding Method | Description |
|-------------|-----------------|-------------|
| `click`, `type`, `scroll`, `drag_and_drop` | Visual Grounding | LMM converts element descriptions to coordinates |
| `highlight_text_span` | Text Grounding | OCR + LMM locates specific text phrases |
| `hotkey`, `wait`, `done`, `fail` | No Grounding | No coordinate generation needed |

### Grounding Routing Logic
The following diagram illustrates how `OSWorldACI.assign_coordinates` routes action strings to the appropriate grounding mechanism.

```mermaid
graph TB
    WorkerPlan["Worker generates action string"]
    AssignCoords["OSWorldACI.assign_coordinates()<br/>[s3/agents/grounding.py:321]"]
    ParseAction["Parse function name and args<br/>[s3/agents/grounding.py:330-332]"]
    
    RouteDecision{"Action Type?"}
    
    VisualActions["click, type, scroll,<br/>drag_and_drop"]
    TextActions["highlight_text_span"]
    NoGroundActions["hotkey, wait,<br/>done, fail"]
    
    VisualGround["Visual Grounding<br/>generate_coords()<br/>[s3/agents/grounding.py:221]"]
    TextGround["Text Grounding<br/>generate_text_coords()<br/>[s3/agents/grounding.py:277]"]
    NoGround["No coordinate generation"]
    
    Resize["Resize coordinates<br/>resize_coordinates()<br/>[s3/agents/grounding.py:353]"]
    ActionExec["Execute action with coordinates"]
    
    WorkerPlan --> AssignCoords
    AssignCoords --> ParseAction
    ParseAction --> RouteDecision
    
    RouteDecision -->|"Visual descriptions"| VisualActions
    RouteDecision -->|"Text phrases"| TextActions
    RouteDecision -->|"Non-spatial"| NoGroundActions
    
    VisualActions --> VisualGround
    TextActions --> TextGround
    NoGroundActions --> NoGround
    
    VisualGround --> Resize
    TextGround --> Resize
    NoGround --> ActionExec
    Resize --> ActionExec
```

**Sources:** [gui_agents/s3/agents/grounding.py:321-351](), [gui_agents/s2/agents/grounding.py:293-323]()

---

## Visual Grounding

Visual grounding converts natural language element descriptions (e.g., "the blue submit button in the top right corner") into (x, y) screen coordinates using a vision-language model.

### Visual Grounding Pipeline

```mermaid
graph TB
    Input["Element Description"]
    Screenshot["Current Screenshot"]
    
    Reset["LMMAgent.reset()<br/>[s3/agents/grounding.py:224]"]
    BuildPrompt["Build Prompt:<br/>'Query:{ref_expr} Output only...'<br/>[s3/agents/grounding.py:227]"]
    AddMessage["LMMAgent.add_message()<br/>[s3/agents/grounding.py:228-230]"]
    
    CallLMM["call_llm_safe()<br/>[s3/agents/grounding.py:233]"]
    LMMEngine["LMMAgent.get_response()<br/>[s3/core/mllm.py:274]"]
    
    ParseResponse["Parse Response<br/>re.findall(r'\\d+', response)<br/>[s3/agents/grounding.py:235]"]
    ExtractCoords["Extract coordinates<br/>[s3/agents/grounding.py:237]"]
    
    Input --> BuildPrompt
    Screenshot --> AddMessage
    BuildPrompt --> Reset
    Reset --> AddMessage
    
    AddMessage --> CallLMM
    CallLMM --> LMMEngine
    LMMEngine --> ParseResponse
    ParseResponse --> ExtractCoords
    
    ExtractCoords --> Output["[x, y] in grounding space"]
```

**Sources:** [gui_agents/s3/agents/grounding.py:221-237](), [gui_agents/s3/core/mllm.py:274-295]()

### Implementation Details

The `generate_coords` method in `OSWorldACI` handles visual grounding:

1.  **Grounding Model Initialization**: The `self.grounding_model` is a separate `LMMAgent` instance configured with `engine_params_for_grounding` [gui_agents/s3/agents/grounding.py:210]().
2.  **Stateless Operation**: Each grounding call resets the model's conversation history to ensure clean context [gui_agents/s3/agents/grounding.py:224]().
3.  **Coordinate Extraction**: Parses numerical values from the response. It handles UI-TARS style responses by finding digits and converting them to integers [gui_agents/s3/agents/grounding.py:235-237]().

**Sources:** [gui_agents/s3/agents/grounding.py:221-237]()

---

## Text Grounding

Text grounding locates specific words or phrases in the screenshot using OCR, then uses an LMM to identify the correct word when multiple matches exist. This is primarily used for the `highlight_text_span` action.

### Text Grounding Pipeline

```mermaid
graph TB
    Phrase["Text Phrase"]
    Screenshot["Screenshot"]
    
    GetOCR["get_ocr_elements()<br/>[s3/agents/grounding.py:240]"]
    OCRCall["pytesseract.image_to_data()<br/>[s3/agents/grounding.py:242]"]
    BuildTable["Build OCR Table<br/>[s3/agents/grounding.py:251-272]"]
    
    ResetAgent["text_span_agent.reset()<br/>[s3/agents/grounding.py:290]"]
    AddPrompt["Add: phrase + ocr_table<br/>[s3/agents/grounding.py:291-293]"]
    
    CallLMM["call_llm_safe()<br/>[s3/agents/grounding.py:299]"]
    ParseID["Parse word ID<br/>[s3/agents/grounding.py:301-305]"]
    
    CalcCoords["Calculate alignment coords<br/>[s3/agents/grounding.py:310-317]"]
    
    Phrase --> GetOCR
    Screenshot --> GetOCR
    GetOCR --> OCRCall
    OCRCall --> BuildTable
    BuildTable --> ResetAgent
    ResetAgent --> AddPrompt
    AddPrompt --> CallLMM
    CallLMM --> ParseID
    ParseID --> CalcCoords
    CalcCoords --> Output["[x, y] in screen pixels"]
```

**Sources:** [gui_agents/s3/agents/grounding.py:240-318]()

### OCR Element Extraction

The `get_ocr_elements` method processes screenshots with `pytesseract` to extract word-level bounding boxes:

*   **Data Structure**: Each element contains `id`, `text`, `left`, `top`, `width`, and `height` [gui_agents/s3/agents/grounding.py:263-270]().
*   **Text Cleaning**: Non-alphabetical leading/trailing characters are removed to improve matching accuracy [gui_agents/s3/agents/grounding.py:245-248]().
*   **Table Generation**: A textual representation of detected words is provided to the `text_span_agent` to help it select the correct ID [gui_agents/s3/agents/grounding.py:251-272]().

**Sources:** [gui_agents/s3/agents/grounding.py:240-275]()

### Alignment Modes

The `generate_text_coords` method supports different anchor points within a text span:

| Mode | Purpose | Coordinate Calculation |
|------|---------|----------------------|
| `"start"` | Start of phrase | `[left, top + height//2]` [s3/agents/grounding.py:310-311]() |
| `"end"` | End of phrase | `[left + width, top + height//2]` [s3/agents/grounding.py:312-313]() |
| None | Center of word | `[left + width//2, top + height//2]` [s3/agents/grounding.py:314-317]() |

**Sources:** [gui_agents/s3/agents/grounding.py:310-317]()

---

## Coordinate Resizing

Grounding models often operate at a fixed resolution (e.g., 1000x1000). The `resize_coordinates` method scales these values to the actual environment screen dimensions.

### Resizing Implementation

The scaling factors are determined by the `grounding_width` and `grounding_height` parameters provided in the `engine_params_for_grounding` dictionary.

```python
def resize_coordinates(self, coords: List[int]) -> Tuple[int, int]:
    grounding_width = self.engine_params_for_grounding.get("grounding_width", 1000)
    grounding_height = self.engine_params_for_grounding.get("grounding_height", 1000)
    
    # Scale x and y based on screen width/height vs model resolution
    x = round(coords[0] * self.width / grounding_width)
    y = round(coords[1] * self.height / grounding_height)
    return x, y
```

**Sources:** [gui_agents/s3/agents/grounding.py:353-361](), [gui_agents/s2/agents/grounding.py:324-340]()

---

## Argument Parsing

The `parse_function_args` method uses Python's `ast` module to safely extract arguments from the agent's generated action strings. It specifically looks for "description" keywords to prioritize them for grounding.

1.  **AST Parsing**: Converts the action string into an Abstract Syntax Tree [gui_agents/s3/agents/grounding.py:372]().
2.  **Keyword Priority**: It searches for keyword arguments containing "description" (e.g., `element_description`) and places them first in the argument list [gui_agents/s3/agents/grounding.py:388-391]().
3.  **Positional Fallback**: Appends standard positional arguments after keywords [gui_agents/s3/agents/grounding.py:393-394]().

**Sources:** [gui_agents/s3/agents/grounding.py:371-395]()

---

# Page: Agent Action Primitives

# Agent Action Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/agents/grounding.py](gui_agents/s2/agents/grounding.py)
- [gui_agents/s3/agents/grounding.py](gui_agents/s3/agents/grounding.py)

</details>



This document describes all agent action primitives available in the `OSWorldACI` class. These primitives, marked with the `@agent_action` decorator, provide the fundamental building blocks for GUI automation. Each primitive accepts natural language descriptions or explicit parameters and generates executable PyAutoGUI code.

Agent action primitives are used across all versions of Agent-S (S2, S2.5, S3) that utilize the `OSWorldACI` grounding implementation.

## The @agent_action Decorator

All action primitives in `OSWorldACI` are marked with the `@agent_action` decorator, which identifies methods that can be invoked by the agent through generated code.

**@agent_action Decorator Implementation**
```mermaid
graph TB
    subgraph "Decorator Definition"
        agent_action_def["def agent_action(func)"]
        set_flag["func.is_agent_action = True"]
        return_func["return func"]
    end
    
    subgraph "Decorated Methods"
        click["@agent_action<br/>def click(...)"]
        type["@agent_action<br/>def type(...)"]
        scroll["@agent_action<br/>def scroll(...)"]
        other_actions["13 other action methods"]
    end
    
    subgraph "Method Discovery"
        inspect["inspect.getmembers(OSWorldACI)"]
        filter_flag["Check hasattr(method, 'is_agent_action')"]
        procedural_memory["Add to PROCEDURAL_MEMORY"]
    end
    
    agent_action_def --> set_flag
    set_flag --> return_func
    
    return_func --> click
    return_func --> type
    return_func --> scroll
    return_func --> other_actions
    
    click --> inspect
    type --> inspect
    scroll --> inspect
    other_actions --> inspect
    
    inspect --> filter_flag
    filter_flag --> procedural_memory
```

The decorator sets `is_agent_action = True` on the method, enabling procedural memory construction to automatically discover and document available actions.

Sources: [gui_agents/s2/agents/grounding.py:25-27](), [gui_agents/s3/agents/grounding.py:25-27]()

## Action Primitive Categories

The agent action primitives fall into five categories based on their functionality:

| Category | Actions | Description |
|----------|---------|-------------|
| **Coordinate-Based** | `click()`, `type()`, `scroll()`, `drag_and_drop()`, `highlight_text_span()` | Require visual or text grounding to generate coordinates |
| **Keyboard** | `hotkey()`, `hold_and_press()`, `wait()` | Direct keyboard operations without coordinate grounding |
| **Application Management** | `switch_applications()`, `open()` | Platform-specific commands for managing applications |
| **Task Control** | `done()`, `fail()` | Signal task completion or failure to the orchestration layer |
| **Special Operations** | `save_to_knowledge()`, `set_cell_values()` | Domain-specific functionality (memory, spreadsheets) |

**Action Primitive Execution Flow**
```mermaid
graph TB
    subgraph "Worker Agent"
        generate_action["Worker.generate_next_action()"]
        llm_response["LLM generates: agent.click('submit button')"]
    end
    
    subgraph "Coordinate Assignment"
        parse_function["parse_function_args('agent.click(...)')"]
        check_coords{"Requires coordinates?"}
        assign_coords["assign_coordinates(plan, obs)"]
        generate_coords["generate_coords(ref_expr, obs)"]
        set_coords1["self.coords1 = [x, y]"]
    end
    
    subgraph "Code Generation"
        eval_code["eval('agent.click(...)')"]
        click_method["OSWorldACI.click()"]
        resize_coords["resize_coordinates(self.coords1)"]
        generate_pyautogui["Generate pyautogui command string"]
    end
    
    subgraph "Execution"
        return_code["Return: 'import pyautogui; pyautogui.click(x, y)'"]
        exec_code["exec(code)"]
        pyautogui_execution["PyAutoGUI performs actual click"]
    end
    
    generate_action --> llm_response
    llm_response --> parse_function
    parse_function --> check_coords
    
    check_coords -->|"Yes"| assign_coords
    assign_coords --> generate_coords
    generate_coords --> set_coords1
    
    check_coords -->|"No"| eval_code
    set_coords1 --> eval_code
    
    eval_code --> click_method
    click_method --> resize_coords
    resize_coords --> generate_pyautogui
    
    generate_pyautogui --> return_code
    return_code --> exec_code
    exec_code --> pyautogui_execution
```

Sources: [gui_agents/s3/agents/grounding.py:314-344](), [gui_agents/s3/agents/grounding.py:390-624](), [gui_agents/s3/agents/worker.py:228-245]()

## Coordinate-Based Action Primitives

Coordinate-based primitives accept natural language element descriptions and rely on the grounding subsystem to convert descriptions into screen coordinates.

### click()

Clicks on a GUI element described in natural language.

**click Method Signature and Code Generation**
```mermaid
graph TB
    subgraph "Method Signature"
        click_def["def click(element_description, num_clicks=1, button_type='left', hold_keys=[])"]
        element_desc["element_description: str - detailed element description"]
        num_clicks_param["num_clicks: int - number of clicks (default 1)"]
        button_param["button_type: str - 'left', 'middle', or 'right'"]
        hold_keys_param["hold_keys: List - keys to hold during click"]
    end
    
    subgraph "Coordinate Processing"
        coords1["self.coords1 set by assign_coordinates()"]
        resize["resize_coordinates(self.coords1)"]
        x_y["x, y = resized coordinates"]
    end
    
    subgraph "PyAutoGUI Code Generation"
        init_cmd["command = 'import pyautogui; '"]
        keydown_loop["for k in hold_keys: keyDown(k)"]
        click_cmd["pyautogui.click(x, y, clicks=num_clicks, button=button_type)"]
        keyup_loop["for k in hold_keys: keyUp(k)"]
    end
    
    click_def --> element_desc
    click_def --> num_clicks_param
    click_def --> button_param
    click_def --> hold_keys_param
    
    element_desc --> coords1
    coords1 --> resize
    resize --> x_y
    
    x_y --> init_cmd
    init_cmd --> keydown_loop
    keydown_loop --> click_cmd
    click_cmd --> keyup_loop
```

**Example Usage and Generated Code:**

| Agent Code | Grounded Coordinates | Generated PyAutoGUI Code |
|------------|---------------------|--------------------------|
| `agent.click("the submit button")` | `self.coords1 = [850, 920]` | `import pyautogui; pyautogui.click(1700, 1000, clicks=1, button='left');` |
| `agent.click("icon", num_clicks=2)` | `self.coords1 = [450, 50]` | `import pyautogui; pyautogui.click(900, 50, clicks=2, button='left');` |
| `agent.click("file", hold_keys=["shift"])` | `self.coords1 = [100, 200]` | `import pyautogui; pyautogui.keyDown('shift'); pyautogui.click(200, 200, clicks=1, button='left'); pyautogui.keyUp('shift');` |

Sources: [gui_agents/s3/agents/grounding.py:390-415]()

### type()

Types text into a GUI element. Can optionally click on an element first, overwrite existing text, and press Enter after typing.

**type Method Parameters and Logic**
```mermaid
graph TB
    subgraph "Method Signature"
        type_def["def type(element_description=None, text='', overwrite=False, enter=False)"]
        elem_desc_param["element_description: Optional[str] - where to type"]
        text_param["text: str - text to type"]
        overwrite_param["overwrite: bool - clear existing text"]
        enter_param["enter: bool - press Enter after typing"]
    end
    
    subgraph "Coordinate Handling"
        has_coords{"self.coords1 is not None?"}
        resize_coords["resize_coordinates(self.coords1)"]
        click_element["pyautogui.click(x, y)"]
        no_click["Type at current cursor"]
    end
    
    subgraph "Platform Modifier Selection"
        platform_check{"self.platform == 'darwin'?"}
        cmd_mod["select_mod = 'command'"]
        ctrl_mod["select_mod = 'ctrl'"]
    end
    
    subgraph "Code Generation"
        init["command = 'import pyautogui; '"]
        overwrite_check{"overwrite?"}
        select_all["pyautogui.hotkey(select_mod, 'a')"]
        backspace["pyautogui.press('backspace')"]
        write["pyautogui.write(repr(text))"]
        enter_check{"enter?"}
        press_enter["pyautogui.press('enter')"]
    end
    
    type_def --> has_coords
    
    has_coords -->|"Yes"| resize_coords
    has_coords -->|"No"| no_click
    resize_coords --> click_element
    
    click_element --> platform_check
    no_click --> platform_check
    
    platform_check -->|"Yes"| cmd_mod
    platform_check -->|"No"| ctrl_mod
    
    cmd_mod --> init
    ctrl_mod --> init
    
    init --> overwrite_check
    overwrite_check -->|"Yes"| select_all
    select_all --> backspace
    backspace --> write
    overwrite_check -->|"No"| write
    
    write --> enter_check
    enter_check -->|"Yes"| press_enter
    enter_check -->|"No"| press_enter
```

Sources: [gui_agents/s3/agents/grounding.py:438-487]()

### scroll()

Scrolls an element vertically or horizontally.

**scroll Method Implementation**
```mermaid
graph TB
    subgraph "Method Signature"
        scroll_def["def scroll(element_description, clicks, shift=False)"]
        elem_desc["element_description: str - element to scroll"]
        clicks_param["clicks: int - positive (up) or negative (down)"]
        shift_param["shift: bool - horizontal scroll if True"]
    end
    
    subgraph "Coordinate Processing"
        coords["self.coords1 from assign_coordinates()"]
        resize["resize_coordinates(self.coords1)"]
        xy["x, y = resized coords"]
    end
    
    subgraph "Code Generation"
        moveto["pyautogui.moveTo(x, y)"]
        sleep["time.sleep(0.5)"]
        shift_check{"shift?"}
        hscroll["pyautogui.hscroll(clicks)"]
        vscroll["pyautogui.vscroll(clicks)"]
    end
    
    scroll_def --> elem_desc
    scroll_def --> clicks_param
    scroll_def --> shift_param
    
    elem_desc --> coords
    coords --> resize
    resize --> xy
    
    xy --> moveto
    moveto --> sleep
    sleep --> shift_check
    
    shift_check -->|"True"| hscroll
    shift_check -->|"False"| vscroll
```

Sources: [gui_agents/s3/agents/grounding.py:559-573]()

### drag_and_drop()

Drags from one element to another, optionally holding modifier keys.

**drag_and_drop Method Flow**
```mermaid
graph TB
    subgraph "Method Signature"
        drag_def["def drag_and_drop(starting_description, ending_description, hold_keys=[])"]
        start_desc["starting_description: str - drag start location"]
        end_desc["ending_description: str - drag end location"]
        hold_keys_param["hold_keys: List - keys to hold during drag"]
    end
    
    subgraph "Coordinate Processing"
        coords1["self.coords1 from assign_coordinates()"]
        coords2["self.coords2 from assign_coordinates()"]
        resize1["resize_coordinates(self.coords1)"]
        resize2["resize_coordinates(self.coords2)"]
        x1y1["x1, y1"]
        x2y2["x2, y2"]
    end
    
    subgraph "PyAutoGUI Command Generation"
        init["command = 'import pyautogui; '"]
        moveto["pyautogui.moveTo(x1, y1)"]
        keydown_loop["for k in hold_keys: keyDown(k)"]
        dragto["pyautogui.dragTo(x2, y2, duration=1.)"]
        mouseup["pyautogui.mouseUp()"]
        keyup_loop["for k in hold_keys: keyUp(k)"]
    end
    
    drag_def --> start_desc
    drag_def --> end_desc
    drag_def --> hold_keys_param
    
    start_desc --> coords1
    end_desc --> coords2
    
    coords1 --> resize1
    coords2 --> resize2
    resize1 --> x1y1
    resize2 --> x2y2
    
    x1y1 --> init
    x2y2 --> init
    init --> moveto
    moveto --> keydown_loop
    keydown_loop --> dragto
    dragto --> mouseup
    mouseup --> keyup_loop
```

Sources: [gui_agents/s3/agents/grounding.py:498-523]()

### highlight_text_span()

Highlights a text span between a starting phrase and ending phrase using OCR-based text grounding.

**highlight_text_span Method**
```mermaid
graph TB
    subgraph "Method Signature"
        highlight_def["def highlight_text_span(starting_phrase, ending_phrase, button='left')"]
        start_phrase["starting_phrase: str - start of text span"]
        end_phrase["ending_phrase: str - end of text span"]
        button_param["button: str - mouse button"]
    end
    
    subgraph "Text Coordinate Generation"
        ocr_start["generate_text_coords(starting_phrase, obs, alignment='start')"]
        ocr_end["generate_text_coords(ending_phrase, obs, alignment='end')"]
        coords1["self.coords1 = [x1, y1]"]
        coords2["self.coords2 = [x2, y2]"]
    end
    
    subgraph "Code Generation"
        moveto["pyautogui.moveTo(x1, y1)"]
        dragto["pyautogui.dragTo(x2, y2, duration=1., button='left')"]
        mouseup["pyautogui.mouseUp()"]
    end
    
    highlight_def --> start_phrase
    highlight_def --> end_phrase
    highlight_def --> button_param
    
    start_phrase --> ocr_start
    end_phrase --> ocr_end
    
    ocr_start --> coords1
    ocr_end --> coords2
    
    coords1 --> moveto
    coords2 --> moveto
    moveto --> dragto
    dragto --> mouseup
```

Sources: [gui_agents/s3/agents/grounding.py:525-544]()

## Keyboard Action Primitives

### hotkey()

Presses a hotkey combination.

| Agent Code | Generated PyAutoGUI Code |
|------------|--------------------------|
| `agent.hotkey(['ctrl', 'c'])` | `import pyautogui; pyautogui.hotkey('ctrl', 'c')` |
| `agent.hotkey(['alt', 'f4'])` | `import pyautogui; pyautogui.hotkey('alt', 'f4')` |

Sources: [gui_agents/s3/agents/grounding.py:575-583]()

### hold_and_press()

Holds a list of keys while pressing a sequence of other keys.

```python
# agent.hold_and_press(hold_keys=["shift"], press_keys=["down", "down"])
# Generates:
import pyautogui; pyautogui.keyDown('shift'); pyautogui.press(['down', 'down']); pyautogui.keyUp('shift');
```

Sources: [gui_agents/s3/agents/grounding.py:585-601]()

### wait()

Pauses execution for a specified duration.

| Agent Code | Generated Code |
|------------|----------------|
| `agent.wait(2.0)` | `import time; time.sleep(2.0)` |

Sources: [gui_agents/s3/agents/grounding.py:603-609]()

## Application Management Primitives

### switch_applications()

Switches to a different application using platform-specific mechanisms.

| Platform | Mechanism | Generated Code Example |
|----------|-----------|------------------------|
| macOS | Spotlight | `pyautogui.hotkey('command', 'space'); pyautogui.typewrite('Chrome'); pyautogui.press('enter')` |
| Linux | wmctrl | Uses `UBUNTU_APP_SETUP` template: fuzzy matches app name, activates and maximizes window |
| Windows | Search | `pyautogui.hotkey('win', 'd'); pyautogui.typewrite('Excel'); pyautogui.press('enter')` |

Sources: [gui_agents/s3/agents/grounding.py:30-48](), [gui_agents/s3/agents/grounding.py:417-429]()

### open()

Opens an application or file by name. Available on Linux and macOS only.

Sources: [gui_agents/s3/agents/grounding.py:430-436]()

## Special Operation Primitives

### save_to_knowledge()

Saves information to a temporary knowledge buffer for reuse during the current task.

Sources: [gui_agents/s3/agents/grounding.py:489-496]()

### set_cell_values()

Sets cell values in LibreOffice Calc spreadsheets using the LibreOffice UNO API.

**UNO Bridge Operations**
```mermaid
graph TB
    subgraph "UNO Integration"
        start_soffice["Start soffice --accept=socket..."]
        connect_uno["Connect via UnoUrlResolver"]
        get_desktop["Get StarOffice.frame.Desktop"]
        find_doc["Find spreadsheet matching app_name"]
        set_val["cell.Value / cell.Formula / cell.String"]
    end
    
    start_soffice --> connect_uno
    connect_uno --> get_desktop
    get_desktop --> find_doc
    find_doc --> set_val
```

Sources: [gui_agents/s3/agents/grounding.py:51-176](), [gui_agents/s3/agents/grounding.py:546-557]()

## Task Control Primitives

### done() and fail()

Signals task completion status.

- `done()`: Returns `'DONE'` to signal success.
- `fail()`: Returns `'FAIL'` to signal failure.

Sources: [gui_agents/s3/agents/grounding.py:611-624]()

## Platform Action Availability

The `Worker` class filters available actions based on the target platform.

| Action | Linux | macOS | Windows |
|--------|-------|-------|---------|
| `click()` | ✓ | ✓ | ✓ |
| `type()` | ✓ | ✓ | ✓ |
| `open()` | ✓ | ✓ | ✗ |
| `set_cell_values()` | ✓ | ✗ | ✗ |

Sources: [gui_agents/s3/agents/worker.py:56-65](), [gui_agents/s3/agents/grounding.py:430-436]()

---

# Page: Coordinate Systems and PyAutoGUI Execution

# Coordinate Systems and PyAutoGUI Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/agents/grounding.py](gui_agents/s2/agents/grounding.py)
- [gui_agents/s3/agents/grounding.py](gui_agents/s3/agents/grounding.py)

</details>



## Purpose and Scope

This page explains how the Agent-Computer Interface (ACI) transforms coordinates from grounding model output space to actual screen coordinates, and how these coordinates are used to generate executable PyAutoGUI code. The coordinate transformation system bridges the gap between visual grounding models (which operate on resized images) and the physical screen space where actions must be executed.

For information about the grounding model integration and coordinate generation process, see [Visual and Text Grounding](4.2). For details about the action primitives themselves, see [Agent Action Primitives](4.3).

---

## Coordinate Space Overview

The ACI operates across multiple coordinate spaces that must be carefully managed to ensure accurate GUI interaction:

**Coordinate Transformation Pipeline**
```mermaid
graph LR
    subgraph "Grounding_Model_Space"
        A["Grounding Model<br/>Outputs Coordinates"]
        B["Model-Specific<br/>Dimensions"]
    end
    
    subgraph "Transformation_Layer"
        C["OSWorldACI.resize_coordinates()"]
        D["Scaling Factors"]
    end
    
    subgraph "Screen_Space"
        E["Physical Screen<br/>Coordinates"]
        F["PyAutoGUI<br/>Execution"]
    end
    
    A --> B
    B --> C
    D --> C
    C --> E
    E --> F
    
    B -.example.-> G["UI-TARS-1.5-7B:<br/>1920x1080"]
    B -.example.-> H["UI-TARS-72B:<br/>1000x1000"]
    E -.example.-> I["User Screen:<br/>1920x1080"]
```

**Sources:** [gui_agents/s2/agents/grounding.py:324-340](), [gui_agents/s3/agents/grounding.py:346-362]()

---

## Grounding Model Coordinate Space

Visual grounding models process images at specific resolutions and output coordinates in their internal coordinate system. The dimensions vary by model and are defined in the `engine_params_for_grounding`.

| Grounding Model | Output Width | Output Height | Configuration Keys |
|----------------|--------------|---------------|-------------------|
| UI-TARS-1.5-7B | 1920 | 1080 | `grounding_width`, `grounding_height` |
| UI-TARS-72B | 1000 | 1000 | `grounding_width`, `grounding_height` |
| Default Fallback | 1000 | 1000 | N/A |

### Configuration in OSWorldACI

The grounding model dimensions are specified during `OSWorldACI` initialization through the `engine_params_for_grounding` dictionary:

**ACI Grounding Configuration**
```mermaid
graph TB
    subgraph "Initialization_Parameters"
        A["engine_params_for_grounding"]
        B["grounding_width"]
        C["grounding_height"]
    end
    
    subgraph "OSWorldACI_State"
        D["self.engine_params_for_grounding"]
        E["Used by resize_coordinates()"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
```

**Sources:** [gui_agents/s2/agents/grounding.py:160-186](), [gui_agents/s3/agents/grounding.py:180-212]()

---

## Screen Coordinate Space

The physical screen space represents the actual pixel dimensions of the user's display or the environment's virtual display where PyAutoGUI executes actions.

### Screen Dimensions Configuration

Screen dimensions are configured during `OSWorldACI` initialization:

**Screen Space Mapping**
```mermaid
graph LR
    subgraph "User_Input"
        A["width parameter"]
        B["height parameter"]
    end
    
    subgraph "OSWorldACI_State"
        C["self.width"]
        D["self.height"]
    end
    
    subgraph "Usage"
        E["resize_coordinates()"]
        F["PyAutoGUI execution"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> E
    E --> F
```

Common screen configurations:
- **OSWorld Benchmark:** 1920×1080 [gui_agents/s3/agents/grounding.py:187-188]()
- **WindowsAgentArena:** 1920×1080
- **Standard HD:** 1920×1080

**Sources:** [gui_agents/s2/agents/grounding.py:165-174](), [gui_agents/s3/agents/grounding.py:180-201]()

---

## Coordinate Transformation Process

The `resize_coordinates` method in `OSWorldACI` transforms coordinates from grounding model space to screen space using proportional scaling.

### Transformation Algorithm

**Proportional Scaling Logic**
```mermaid
graph TB
    subgraph "Input_Coordinates"
        A["coordinates: List[int]<br/>[x, y] in grounding space"]
    end
    
    subgraph "Configuration_Lookup"
        B["Check engine_params_for_grounding"]
        C{"Has grounding_width<br/>and grounding_height?"}
        D["Use configured dimensions"]
        E["Default to 1000×1000"]
    end
    
    subgraph "Scaling_Calculation"
        F["x_scale = self.width / grounding_width"]
        G["y_scale = self.height / grounding_height"]
        H["new_x = round(x * x_scale)"]
        I["new_y = round(y * y_scale)"]
    end
    
    subgraph "Final_Output"
        J["[new_x, new_y]<br/>in screen space"]
    end
    
    A --> B
    B --> C
    C -->|Yes| D
    C -->|No| E
    D --> F
    E --> F
    F --> H
    G --> I
    H --> J
    I --> J
```

### Implementation Details

The transformation is performed by the `resize_coordinates` method:

**Key behaviors:**
- Checks for explicit `grounding_width` and `grounding_height` in `self.engine_params_for_grounding` [gui_agents/s3/agents/grounding.py:349-350]().
- Falls back to default dimensions of 1000×1000 if not specified (standard for UI-TARS models) [gui_agents/s3/agents/grounding.py:353-354]().
- Uses `round()` to ensure integer pixel coordinates for PyAutoGUI compatibility [gui_agents/s3/agents/grounding.py:359-360]().

**Sources:** [gui_agents/s2/agents/grounding.py:324-340](), [gui_agents/s3/agents/grounding.py:346-362]()

---

## PyAutoGUI Code Generation

After coordinate transformation, the ACI generates executable PyAutoGUI code strings.

### Coordinate Assignment Flow

Before an `@agent_action` method is called, `assign_coordinates` parses the planned action and populates the appropriate coordinate variables:

| Action Type | `coords1` Source | `coords2` Source |
|-------------|----------------|----------------|
| `click` | `generate_coords(element_description)` | - |
| `type` | `generate_coords(element_description)` | - |
| `drag_and_drop` | `generate_coords(starting_description)` | `generate_coords(ending_description)` |
| `highlight_text_span` | `generate_text_coords(starting_phrase)` | `generate_text_coords(ending_phrase)` |

**Sources:** [gui_agents/s2/agents/grounding.py:294-323](), [gui_agents/s3/agents/grounding.py:316-344]()

---

## Action-Specific Code Generation

Each agent action method generates PyAutoGUI code with transformed coordinates.

### Click Action
The `click` method transforms `self.coords1` and produces a click command.
```python
# Generated code pattern
"import pyautogui; pyautogui.click(x, y, clicks=num_clicks, button=button_type)"
```
**Sources:** [gui_agents/s2/agents/grounding.py:369-394](), [gui_agents/s3/agents/grounding.py:391-416]()

### Type Action
The `type` method can optionally click an element before typing. If `self.coords1` is present, it calls `resize_coordinates` to find the target.
- **With element:** `pyautogui.click(x, y); pyautogui.write(text);`
- **Overwrite mode:** Inserts `pyautogui.hotkey('ctrl', 'a'); pyautogui.press('backspace');` before typing.

**Sources:** [gui_agents/s2/agents/grounding.py:417-465](), [gui_agents/s3/agents/grounding.py:439-487]()

### Drag and Drop Action
Uses both `self.coords1` (start) and `self.coords2` (end). Both are transformed via `resize_coordinates`.
```python
# Generated code pattern
"import pyautogui; pyautogui.moveTo(x1, y1); pyautogui.dragTo(x2, y2, duration=1.); pyautogui.mouseUp();"
```
**Sources:** [gui_agents/s2/agents/grounding.py:477-501](), [gui_agents/s3/agents/grounding.py:499-523]()

### Highlight Text Span Action
**Important:** Coordinates from `generate_text_coords` (which uses Tesseract OCR) are typically already in screen space and do **NOT** need `resize_coordinates()` transformation.
**Sources:** [gui_agents/s2/agents/grounding.py:503-519](), [gui_agents/s3/agents/grounding.py:525-541]()

---

## Execution Flow in Practice

The complete flow from action planning to screen interaction:

**Action Execution Sequence**
```mermaid
sequenceDiagram
    participant W as "Worker/CodeAgent"
    participant ACI as "OSWorldACI"
    participant GM as "Grounding Model"
    participant PG as "PyAutoGUI"
    participant S as "Screen"
    
    W->>ACI: Generate action plan (NL)
    ACI->>ACI: assign_coordinates()
    ACI->>GM: generate_coords(description)
    GM-->>ACI: [x_ground, y_ground]
    ACI->>ACI: Call @agent_action method
    ACI->>ACI: resize_coordinates(coords1)
    ACI->>ACI: Generate PyAutoGUI string
    ACI-->>W: Return code string
    W->>PG: exec(code_string)
    PG->>S: Perform screen action
```

### Application Setup and Switching
For Linux/Ubuntu environments, the ACI uses `UBUNTU_APP_SETUP` which utilizes `wmctrl` to focus and maximize windows before interaction, ensuring coordinates align with the expected application state.

**Sources:** [gui_agents/s2/agents/grounding.py:30-47](), [gui_agents/s3/agents/grounding.py:30-48]()

---

## Scaling Considerations

The coordinate transformation handles various scaling scenarios:

### Scenario: 1000×1000 Model to 1920×1080 Screen
- **Grounding model:** 1000×1000 (1:1 ratio)
- **Screen resolution:** 1920×1080 (16:9 ratio)
- **Scale factors:** `x_scale = 1.92`, `y_scale = 1.08`
- **Transformation:** `[500, 500]` becomes `[round(500*1.92), round(500*1.08)]` = `[960, 540]`.

**Sources:** [gui_agents/s3/agents/grounding.py:346-362]()

---

## Error Handling and Edge Cases

- **Coordinate Bounds:** The transformation does not explicitly clip coordinates to screen bounds. PyAutoGUI handles out-of-bounds coordinates by clamping to screen edges or raising an error depending on the OS configuration.
- **Grounding Failure:** If the grounding model fails to produce coordinates, `generate_coords` raises an `AssertionError` if it cannot find at least two numerical values in the response [gui_agents/s3/agents/grounding.py:230-231]().
- **OCR Fallback:** For text grounding, if OCR fails to find a specific word, it returns the center of the bounding box for the entire phrase [gui_agents/s3/agents/grounding.py:270-285]().

**Sources:** [gui_agents/s2/agents/grounding.py:194-210](), [gui_agents/s3/agents/grounding.py:221-237]()

---

# Page: CLI and SDK Usage

# CLI and SDK Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/cli_app.py](gui_agents/s2/cli_app.py)
- [gui_agents/s3/cli_app.py](gui_agents/s3/cli_app.py)
- [gui_agents/s3/utils/local_env.py](gui_agents/s3/utils/local_env.py)
- [osworld_setup/s2/run.py](osworld_setup/s2/run.py)

</details>



This document provides comprehensive guidance on using Agent-S through its command-line interface (CLI) and Python SDK. It covers the `agent_s` command-line tool and programmatic instantiation of agents for integration into custom applications.

For information about the underlying agent architectures, see [AgentS3 Architecture](#3.1), [AgentS2_5 Architecture](#7.1), and [AgentS2 Hierarchical Architecture](#6.1). For details on evaluation in benchmark environments, see [Evaluation Frameworks](#9).

## Overview of Usage Patterns

Agent-S provides two primary usage patterns:

1. **CLI Mode**: Interactive execution via the CLI application for ad-hoc task automation on local machines.
2. **SDK Mode**: Programmatic control via Python imports for integration into larger systems, custom evaluation frameworks, or production deployments.

Both modes share the same underlying infrastructure but differ in how observations are provided and how the execution loop is managed.

## CLI Execution Flow

The CLI application provides an interactive loop for executing tasks on the local machine using `pyautogui` for screen capture and action execution.

### CLI Architecture Diagram

```mermaid
graph TB
    subgraph "CLI Layer (gui_agents/s3/cli_app.py)"
        CLI["main()"]
        ArgParse["argparse.ArgumentParser"]
        RunAgent["run_agent() loop"]
    end
    
    subgraph "Logic Layer"
        OSWorldACI["OSWorldACI<br/>(gui_agents/s3/agents/grounding.py)"]
        AgentS3["AgentS3<br/>(gui_agents/s3/agents/agent_s.py)"]
        LocalEnv["LocalEnv<br/>(gui_agents/s3/utils/local_env.py)"]
    end
    
    subgraph "Execution Layer"
        PyAutoGUI["pyautogui.screenshot()"]
        PythonExec["exec(code)"]
        BashExec["LocalController.run_bash_script()"]
    end
    
    CLI --> ArgParse
    ArgParse --> AgentS3
    ArgParse --> OSWorldACI
    
    CLI --> RunAgent
    RunAgent --> PyAutoGUI
    RunAgent --> AgentS3
    AgentS3 --> OSWorldACI
    
    RunAgent --> PythonExec
    AgentS3 -.->|via CodeAgent| LocalEnv
    LocalEnv --> BashExec
```
**Sources:** [gui_agents/s3/cli_app.py:1-386](), [gui_agents/s3/utils/local_env.py:73-78]()

### CLI Parameter Categories

The CLI (defined in `gui_agents/s3/cli_app.py`) accepts parameters across several categories to configure the reasoning engine and grounding capabilities.

| Category | Key Parameters | Purpose |
|----------|------------|---------|
| **Main Engine** | `--provider`, `--model`, `--model_url` | Configures the LLM for high-level reasoning and planning [gui_agents/s3/cli_app.py:230-260]() |
| **Grounding** | `--ground_provider`, `--ground_model`, `--grounding_width` | Configures the vision model for UI element localization [gui_agents/s3/cli_app.py:262-297]() |
| **Environment** | `--enable_local_env`, `--max_trajectory_length` | Controls local code execution and agent memory [gui_agents/s3/cli_app.py:304-317]() |

**Sources:** [gui_agents/s3/cli_app.py:230-317]()

### CLI Execution Loop

The main execution loop is implemented in `run_agent()` [gui_agents/s3/cli_app.py:155-226](). It follows a fixed sequence for a maximum of 15 steps [gui_agents/s3/cli_app.py:160]():

1. **Capture**: Uses `pyautogui.screenshot()` to get the current screen [gui_agents/s3/cli_app.py:165]().
2. **Process**: Resizes the image using `scale_screen_dimensions` to fit model constraints [gui_agents/s3/cli_app.py:148-152]().
3. **Predict**: Calls `agent.predict()` to generate the next action [gui_agents/s3/cli_app.py:184]().
4. **Execute**: Runs the returned Python code via `exec()` [gui_agents/s3/cli_app.py:215]().

**Sources:** [gui_agents/s3/cli_app.py:148-226]()

For more details on CLI arguments and debugging, see [Command-Line Interface](#5.1).

## SDK Usage

The Python SDK allows programmatic control of Agent-S for custom applications.

### SDK Component Association

The following diagram maps SDK classes to their functional roles in the code entity space.

```mermaid
graph LR
    subgraph "Code Entity Space"
        AgentS3["class AgentS3<br/>(gui_agents/s3/agents/agent_s.py)"]
        OSWorldACI["class OSWorldACI<br/>(gui_agents/s3/agents/grounding.py)"]
        LocalEnv["class LocalEnv<br/>(gui_agents/s3/utils/local_env.py)"]
        LMMEngine["class LMMEngine<br/>(gui_agents/core/lmm_engine.py)"]
    end
    
    subgraph "Natural Language Space"
        Reasoning["'The Brain'<br/>Reasoning & Planning"]
        Grounding["'The Eyes'<br/>Visual Localization"]
        Execution["'The Hands'<br/>Code/OS Interaction"]
    end
    
    Reasoning --- AgentS3
    Grounding --- OSWorldACI
    Execution --- LocalEnv
    AgentS3 --> LMMEngine
    OSWorldACI --> LMMEngine
```
**Sources:** [gui_agents/s3/agents/agent_s.py:26-31](), [gui_agents/s3/agents/grounding.py:15-20](), [gui_agents/s3/utils/local_env.py:73-78]()

### Basic SDK Pattern

Programmatic usage typically involves configuring engine parameters and instantiating the `AgentS3` class.

```python
# Configuration dictionaries
engine_params = {
    "engine_type": "openai",
    "model": "gpt-4o"
}

# Grounding agent handles coordinate translation
grounding_agent = OSWorldACI(
    platform="linux",
    engine_params_for_generation=engine_params,
    engine_params_for_grounding=grounding_params,
    width=1920,
    height=1080
)

# Main agent orchestration
agent = AgentS3(
    engine_params=engine_params,
    grounding_agent=grounding_agent,
    platform="linux"
)
```

For a complete guide on SDK implementation, see [Python SDK](#5.2).

## Local Coding Environment

When `--enable_local_env` is active, the agent gains the ability to execute arbitrary code via the `LocalEnv` and `LocalController` classes [gui_agents/s3/utils/local_env.py:6-78]().

- **`run_bash_script`**: Executes shell commands using `/bin/bash -lc` with a 30-second timeout [gui_agents/s3/utils/local_env.py:13-20]().
- **`run_python_script`**: Executes Python code using the current interpreter [gui_agents/s3/utils/local_env.py:48-54]().

**Security Warning**: This feature allows the execution of arbitrary code and should only be used in trusted environments [gui_agents/s3/utils/local_env.py:8-11]().

**Sources:** [gui_agents/s3/utils/local_env.py:1-78]()

## Signal Handling and Debugging

The CLI includes a robust signal handling mechanism to allow developers to pause and inspect the agent's workflow.

- **`signal_handler`**: Intercepts `SIGINT` (Ctrl+C). If the workflow is not already paused, it sets a global `paused` flag [gui_agents/s3/cli_app.py:48-60]().
- **Interactive Pause**: While paused, the user can press `Esc` to resume or `Ctrl+C` again to exit [gui_agents/s3/cli_app.py:67-73]().
- **Permission Dialogs**: On macOS (`Darwin`) and Linux, the CLI can show GUI dialogs (using `osascript` or `zenity`) to request permission before executing sensitive actions [gui_agents/s3/cli_app.py:132-144]().

**Sources:** [gui_agents/s3/cli_app.py:48-88](), [gui_agents/s3/cli_app.py:132-144]()

For detailed debugging workflows, see [Signal Handling and Debugging](#5.4).

## Child Pages

- [Command-Line Interface](#5.1) — Document the agent_s CLI command, all command-line arguments, and interactive debugging features.
- [Python SDK](#5.2) — Show how to programmatically instantiate and use AgentS3, OSWorldACI, and related classes in Python scripts.
- [Configuration Parameters](#5.3) — Document all configuration options for agents, models, grounding parameters, and optional features across CLI and SDK.
- [Signal Handling and Debugging](#5.4) — Explain the pause/resume mechanism, signal handlers, permission dialogs, and debugging workflows.

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s1/__init__.py](gui_agents/s1/__init__.py)
- [gui_agents/s3/cli_app.py](gui_agents/s3/cli_app.py)
- [gui_agents/s3/utils/local_env.py](gui_agents/s3/utils/local_env.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document covers the `agent_s` command-line interface, which provides the primary method for running AgentS3 interactively from the terminal. The CLI handles argument parsing, model configuration, agent initialization, and the interactive execution loop. For programmatic usage through Python code, see [Python SDK](#5.2). For detailed explanations of all configuration parameters, see [Configuration Parameters](#5.3). For debugging features including pause/resume mechanisms, see [Signal Handling and Debugging](#5.4).

**Sources:** [gui_agents/s3/cli_app.py:1-386]()

## Installation and Entry Point

The `agent_s` command is installed as a console script entry point when the `gui-agents` package is installed via pip. The entry point is defined in `setup.py` and maps to the `main()` function in the CLI application module.

```bash
pip install gui-agents
```

After installation, the `agent_s` command becomes available system-wide.

**Sources:** [setup.py:3-40]()

## CLI Architecture Overview

The following diagram illustrates the high-level flow from command invocation to agent execution:

**CLI Execution Flow**

```mermaid
graph TD
    CMD["agent_s command"]
    MAIN["main() function"]
    ARGPARSE["argparse.ArgumentParser"]
    ARGS["args object"]
    
    ENGINE["engine_params dict"]
    GROUND["engine_params_for_grounding dict"]
    
    LOCALENV["LocalEnv instance<br/>(if enabled)"]
    OSACI["OSWorldACI instance"]
    AGENTS3["AgentS3 instance"]
    
    QUERY["Interactive query loop"]
    RUNAGENT["run_agent() function"]
    PREDICT["agent.predict()"]
    EXEC["exec() code execution"]
    
    CMD --> MAIN
    MAIN --> ARGPARSE
    ARGPARSE --> ARGS
    
    ARGS --> ENGINE
    ARGS --> GROUND
    ARGS --> LOCALENV
    
    ENGINE --> OSACI
    GROUND --> OSACI
    LOCALENV --> OSACI
    
    ENGINE --> AGENTS3
    OSACI --> AGENTS3
    
    AGENTS3 --> QUERY
    QUERY --> RUNAGENT
    RUNAGENT --> PREDICT
    PREDICT --> EXEC
    EXEC --> RUNAGENT
```

**Sources:** [gui_agents/s3/cli_app.py:228-386]()

## Argument Parser Configuration

The CLI uses Python's `argparse` module to define and parse command-line arguments. Arguments are organized into three categories: main generation model parameters, grounding model parameters, and AgentS3-specific options.

**Argument Processing Flow**

```mermaid
graph LR
    subgraph "CLI Arguments"
        PROVIDER["--provider"]
        MODEL["--model"]
        MODEL_URL["--model_url"]
        MODEL_KEY["--model_api_key"]
        MODEL_TEMP["--model_temperature"]
        
        G_PROVIDER["--ground_provider"]
        G_URL["--ground_url"]
        G_MODEL["--ground_model"]
        G_KEY["--ground_api_key"]
        G_WIDTH["--grounding_width"]
        G_HEIGHT["--grounding_height"]
        
        MAX_TRAJ["--max_trajectory_length"]
        REFLECTION["--enable_reflection"]
        LOCAL["--enable_local_env"]
    end
    
    subgraph "Configuration Dicts"
        ENGINE["engine_params:<br/>engine_type, model,<br/>base_url, api_key,<br/>temperature"]
        GROUND_ENGINE["engine_params_for_grounding:<br/>engine_type, model,<br/>base_url, api_key,<br/>grounding_width,<br/>grounding_height"]
    end
    
    subgraph "Agent Components"
        OSACI_INIT["OSWorldACI.__init__()"]
        AS3_INIT["AgentS3.__init__()"]
    end
    
    PROVIDER --> ENGINE
    MODEL --> ENGINE
    MODEL_URL --> ENGINE
    MODEL_KEY --> ENGINE
    MODEL_TEMP --> ENGINE
    
    G_PROVIDER --> GROUND_ENGINE
    G_URL --> GROUND_ENGINE
    G_MODEL --> GROUND_ENGINE
    G_KEY --> GROUND_ENGINE
    G_WIDTH --> GROUND_ENGINE
    G_HEIGHT --> GROUND_ENGINE
    
    ENGINE --> OSACI_INIT
    ENGINE --> AS3_INIT
    GROUND_ENGINE --> OSACI_INIT
    
    MAX_TRAJ --> AS3_INIT
    REFLECTION --> AS3_INIT
    LOCAL --> OSACI_INIT
```

**Sources:** [gui_agents/s3/cli_app.py:229-319](), [gui_agents/s3/cli_app.py:327-369]()

## Required Arguments

The CLI enforces five required arguments that must be specified for grounding model configuration. These arguments are marked with `required=True` in the argument parser.

| Argument | Type | Purpose |
|----------|------|---------|
| `--ground_provider` | str | Provider for the grounding model (e.g., "huggingface", "vllm") |
| `--ground_url` | str | API endpoint URL for the grounding model service |
| `--ground_model` | str | Model identifier name (e.g., "ui-tars-1.5-7b") |
| `--grounding_width` | int | Width of output coordinate resolution (e.g., 1920) |
| `--grounding_height` | int | Height of output coordinate resolution (e.g., 1080) |

The grounding dimensions must match the coordinate space that the grounding model outputs (e.g., 1920x1080 for UI-TARS-1.5-7B).

**Sources:** [gui_agents/s3/cli_app.py:262-297]()

## Optional Arguments

### Main Generation Model Parameters

These arguments configure the primary LLM used for agent reasoning:

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--provider` | str | "openai" | LLM provider (openai, anthropic, gemini, azure_openai, vllm, open_router, parasail) |
| `--model` | str | "gpt-5-2025-08-07" | Model name/identifier |
| `--model_url` | str | "" | Custom API endpoint URL |
| `--model_api_key` | str | "" | API key for the generation model |
| `--model_temperature` | float | None | Fixed temperature (required for specific models) |

**Sources:** [gui_agents/s3/cli_app.py:230-259]()

### Grounding Model Parameters

Optional grounding configuration:

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--ground_api_key` | str | "" | API key for grounding model endpoint |

**Sources:** [gui_agents/s3/cli_app.py:275-279]()

### AgentS3-Specific Parameters

Agent behavior configuration:

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--max_trajectory_length` | int | 8 | Maximum number of image turns to retain in trajectory history |
| `--enable_reflection` | action | True | Enable the reflection agent for self-correction |
| `--enable_local_env` | action | False | Enable local Python/Bash code execution (WARNING: security risk) |

The `--enable_reflection` flag uses `action="store_true"` with `default=True`, meaning reflection is enabled by default. The `--enable_local_env` flag defaults to `False` for security reasons.

**Sources:** [gui_agents/s3/cli_app.py:300-317]()

## Engine Configuration Construction

After parsing arguments, the CLI constructs two configuration dictionaries that are passed to agent components:

```python
# Main generation model configuration
engine_params = {
    "engine_type": args.provider,
    "model": args.model,
    "base_url": args.model_url,
    "api_key": args.model_api_key,
    "temperature": args.model_temperature,
}

# Grounding model configuration
engine_params_for_grounding = {
    "engine_type": args.ground_provider,
    "model": args.ground_model,
    "base_url": args.ground_url,
    "api_key": args.ground_api_key,
    "grounding_width": args.grounding_width,
    "grounding_height": args.grounding_height,
}
```

These dictionaries follow the `LMMAgent` and `LMMEngine` initialization patterns, where keys like `engine_type`, `model`, `base_url`, and `api_key` are standard across provider implementations.

**Sources:** [gui_agents/s3/cli_app.py:327-344]()

## Agent Initialization Sequence

The CLI initializes components in a specific order to satisfy dependencies:

**Component Initialization Flow**

```mermaid
graph TD
    ARGS["Parsed Arguments"]
    SCREEN["Screen Dimensions:<br/>pyautogui.size()"]
    SCALE["scale_screen_dimensions():<br/>max_dim_size=2400"]
    
    LOCALENV_CHECK{"args.enable_local_env?"}
    LOCALENV_CREATE["LocalEnv instance"]
    LOCALENV_NULL["local_env = None"]
    
    OSACI_CREATE["OSWorldACI<br/>initialization"]
    AS3_CREATE["AgentS3<br/>initialization"]
    
    LOOP["Interactive query loop"]
    
    ARGS --> SCREEN
    SCREEN --> SCALE
    
    ARGS --> LOCALENV_CHECK
    LOCALENV_CHECK -->|True| LOCALENV_CREATE
    LOCALENV_CHECK -->|False| LOCALENV_NULL
    
    LOCALENV_CREATE --> OSACI_CREATE
    LOCALENV_NULL --> OSACI_CREATE
    ARGS --> OSACI_CREATE
    
    OSACI_CREATE --> AS3_CREATE
    ARGS --> AS3_CREATE
    
    AS3_CREATE --> LOOP
```

The initialization sequence follows this pattern:

1. **Screen dimension scaling**: Uses `pyautogui.size()` to get native resolution, then scales to max 2400px to fit context limits.
2. **Local environment**: Conditionally creates `LocalEnv()` instance if `--enable_local_env` is specified.
3. **Grounding agent**: Creates `OSWorldACI` with environment, platform, and both engine parameter sets.
4. **Main agent**: Creates `AgentS3` with engine params, grounding agent, platform, and agent-specific options.

**Sources:** [gui_agents/s3/cli_app.py:322-369]()

## Interactive Query Loop

After initialization, the CLI enters an interactive loop that repeatedly accepts user queries and executes them:

```python
while True:
    query = input("Query: ")
    agent.reset()
    run_agent(agent, query, scaled_width, scaled_height)
    response = input("Would you like to provide another query? (y/n): ")
    if response.lower() != "y":
        break
```

The loop structure:
1. **Query input**: Prompts user with "Query: " and reads instruction.
2. **Agent reset**: Calls `agent.reset()` to clear trajectory and state.
3. **Execution**: Invokes `run_agent()` with query and scaled dimensions.
4. **Continuation prompt**: Asks whether to continue or exit.

**Sources:** [gui_agents/s3/cli_app.py:371-381]()

## Agent Execution Loop

The `run_agent()` function implements the step-by-step execution loop with a maximum of 15 steps:

**Agent Execution Flow**

```mermaid
graph TD
    START["Start: run_agent()"]
    LOOP["for step in range(15)"]
    
    PAUSE_CHECK1{"paused?"}
    WAIT1["time.sleep(0.1)"]
    
    SCREENSHOT["pyautogui.screenshot()"]
    RESIZE["screenshot.resize():<br/>scaled dimensions"]
    BUFFER["BytesIO buffer"]
    OBS["obs dict:<br/>screenshot bytes"]
    
    PAUSE_CHECK2{"paused?"}
    WAIT2["time.sleep(0.1)"]
    
    PREDICT["agent.predict():<br/>instruction, observation"]
    CODE["info, code"]
    
    CHECK_DONE{"done or fail?"}
    DIALOG_DONE["Platform dialog:<br/>Task Completed"]
    EXIT_DONE["break"]
    
    CHECK_NEXT{"next?"}
    CONTINUE["continue"]
    
    CHECK_WAIT{"wait?"}
    WAIT5["time.sleep(5)"]
    
    PAUSE_CHECK3{"paused?"}
    WAIT3["time.sleep(0.1)"]
    
    EXEC["exec(code)"]
    SLEEP["time.sleep(1.0)"]
    
    LOOP --> PAUSE_CHECK1
    PAUSE_CHECK1 -->|Yes| WAIT1
    WAIT1 --> PAUSE_CHECK1
    PAUSE_CHECK1 -->|No| SCREENSHOT
    
    SCREENSHOT --> RESIZE
    RESIZE --> BUFFER
    BUFFER --> OBS
    
    OBS --> PAUSE_CHECK2
    PAUSE_CHECK2 -->|Yes| WAIT2
    WAIT2 --> PAUSE_CHECK2
    PAUSE_CHECK2 -->|No| PREDICT
    
    PREDICT --> CODE
    CODE --> CHECK_DONE
    
    CHECK_DONE -->|Yes| DIALOG_DONE
    DIALOG_DONE --> EXIT_DONE
    EXIT_DONE --> END["End"]
    
    CHECK_DONE -->|No| CHECK_NEXT
    CHECK_NEXT -->|Yes| CONTINUE
    CONTINUE --> LOOP
    
    CHECK_NEXT -->|No| CHECK_WAIT
    CHECK_WAIT -->|Yes| WAIT5
    WAIT5 --> LOOP
    
    CHECK_WAIT -->|No| PAUSE_CHECK3
    PAUSE_CHECK3 -->|Yes| WAIT3
    WAIT3 --> PAUSE_CHECK3
    PAUSE_CHECK3 -->|No| EXEC
    
    EXEC --> SLEEP
    SLEEP --> LOOP
```

Key behaviors in the execution loop:

1. **Pause handling**: Checks global `paused` flag at three points in each iteration.
2. **Screenshot capture**: Uses `pyautogui.screenshot()` to capture screen, resizes to scaled dimensions.
3. **Action generation**: Calls `agent.predict()` with instruction and observation.
4. **Termination detection**: Checks for "done" or "fail" in returned code and shows platform-specific dialogs.
5. **Special commands**: Handles "next" (skip to next step) and "wait" (5-second delay).
6. **Code execution**: Uses `exec()` to execute generated Python code.

**Sources:** [gui_agents/s3/cli_app.py:155-226]()

## Screen Dimension Scaling

The CLI implements dimension scaling to ensure screenshots fit within model limits:

```python
def scale_screen_dimensions(width: int, height: int, max_dim_size: int):
    scale_factor = min(max_dim_size / width, max_dim_size / height, 1)
    safe_width = int(width * scale_factor)
    safe_height = int(height * scale_factor)
    return safe_width, safe_height
```

The function maintains aspect ratio while ensuring neither dimension exceeds `max_dim_size` (default 2400px).

**Sources:** [gui_agents/s3/cli_app.py:148-152](), [gui_agents/s3/cli_app.py:322-325]()

## Platform-Specific Features

The CLI detects the current platform via `platform.system()` and adjusts behavior accordingly.

### Permission Dialogs

The `show_permission_dialog()` function displays native permission prompts before executing actions:

| Platform | Implementation |
|----------|----------------|
| **macOS (Darwin)** | Uses `osascript` with AppleScript to show native dialog |
| **Linux** | Uses `zenity` for GTK-based dialog |
| **Windows** | Returns `False` (no implementation) |

### Task Completion Dialogs

Similar platform-specific dialogs appear when the agent completes or fails a task, using the same native UI mechanisms in the `run_agent` loop.

**Sources:** [gui_agents/s3/cli_app.py:133-145](), [gui_agents/s3/cli_app.py:186-194]()

## Logging Configuration

The CLI sets up comprehensive logging with multiple handlers:

| Handler | File | Level | Filter |
|---------|------|-------|--------|
| `file_handler` | `logs/normal-{timestamp}.log` | INFO | None |
| `debug_handler` | `logs/debug-{timestamp}.log` | DEBUG | None |
| `stdout_handler` | stdout | INFO | desktopenv |
| `sdebug_handler` | `logs/sdebug-{timestamp}.log` | DEBUG | desktopenv |

The logging format includes color codes using ANSI escape sequences for terminal output.

**Sources:** [gui_agents/s3/cli_app.py:90-128]()

## Signal Handler and Debugging

The CLI registers a signal handler for `SIGINT` (Ctrl+C) to enable interactive pause/resume debugging:

```python
signal.signal(signal.SIGINT, signal_handler)
```

The `signal_handler()` function implements a two-stage interrupt system:
1. **First Ctrl+C**: Pauses execution and displays options (Esc to resume, Ctrl+C to quit).
2. **Second Ctrl+C**: Exits the program.

The `get_char()` utility function is used to capture single keystrokes across Darwin, Linux, and Windows platforms for the pause menu.

**Sources:** [gui_agents/s3/cli_app.py:20-88]()

## Local Coding Environment Initialization

When `--enable_local_env` is specified, the CLI creates a `LocalEnv` instance:

```python
local_env = None
if args.enable_local_env:
    print("⚠️  WARNING: Local coding environment enabled. This will execute arbitrary code locally!")
    local_env = LocalEnv()
```

The `LocalEnv` class provides a `LocalController` capable of executing Python and Bash scripts through `subprocess.run`. This is passed to the grounding agent (`OSWorldACI`) to enable the `CodeAgent` subsystem.

**Security Warning**: The local environment executes arbitrary code with the same permissions as the user running the CLI. Only enable this feature in trusted environments.

**Sources:** [gui_agents/s3/cli_app.py:346-352](), [gui_agents/s3/utils/local_env.py:1-78]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gui_agents/s3/agents/agent_s.py](gui_agents/s3/agents/agent_s.py)
- [models.md](models.md)

</details>



## Purpose and Scope

This document covers the programmatic Python SDK (`gui_agents` package) for integrating Agent-S into your applications. The SDK provides direct access to all agent implementations (S1, S2, S2.5, S3), grounding agents, and the underlying LMM infrastructure. 

The SDK allows you to:
- Instantiate agent instances programmatically.
- Configure LMM providers and grounding models.
- Execute predictions on screenshots.
- Access low-level `LMMAgent` for custom integrations.
- Control execution loops and action generation.

## SDK Architecture Overview

The following diagram illustrates the relationship between application code, the `gui_agents` package components, and external services.

```mermaid
graph TB
    subgraph "Application Code"
        App["Your Python Application"]
    end
    
    subgraph "gui_agents Package"
        subgraph "Agent Implementations"
            S1["gui_agents.s1.agents.graph_search<br/>GraphSearchAgent"]
            S2["gui_agents.s2.agents.agent_s<br/>AgentS2"]
            S2_5["gui_agents.s2_5.agents.agent_s<br/>AgentS2_5"]
            S3["gui_agents.s3.agents.agent_s<br/>AgentS3"]
        end
        
        subgraph "Grounding Agents"
            OSWorld["gui_agents.s3.agents.grounding<br/>OSWorldACI"]
            MacACI["gui_agents.s1.aci.macos<br/>MacOSACI"]
            WinACI["gui_agents.s1.aci.windows<br/>WindowsACI"]
            LinuxACI["gui_agents.s1.aci.linux<br/>LinuxACI"]
        end
        
        subgraph "Core Infrastructure"
            LMMAgent["gui_agents.core.mllm<br/>LMMAgent"]
            EngineFactory["gui_agents.core.engine<br/>LMMEngine implementations"]
        end
    end
    
    subgraph "External Services"
        PyAutoGUI["pyautogui<br/>Screenshot capture"]
        OCR["PaddleOCR Server"]
        LLMProviders["OpenAI/Anthropic/Gemini/etc"]
    end
    
    App --> S1
    App --> S2
    App --> S2_5
    App --> S3
    App --> LMMAgent
    
    S1 --> MacACI
    S1 --> WinACI
    S1 --> LinuxACI
    S2 --> OSWorld
    S2_5 --> OSWorld
    S3 --> OSWorld
    
    S1 --> LMMAgent
    S2 --> LMMAgent
    S2_5 --> LMMAgent
    S3 --> LMMAgent
    OSWorld --> LMMAgent
    
    LMMAgent --> EngineFactory
    EngineFactory --> LLMProviders
    OSWorld --> OCR
    
    App --> PyAutoGUI
```

**Sources:** [README.md:183-271](), [models.md:1-72]()

## Agent Instantiation

### AgentS3 (Recommended)

`AgentS3` is the latest agent implementation with a minimalist flat architecture [gui_agents/s3/agents/agent_s.py:48-50](). It requires a grounding agent to translate actions into executable code.

```mermaid
graph LR
    subgraph "Initialization Flow"
        StartS3["Import AgentS3"]
        Grounding["Initialize OSWorldACI"]
        EngineParams["Define engine_params dict"]
        GroundParams["Define engine_params_for_grounding dict"]
        CreateGround["grounding_agent = OSWorldACI(...)"]
        CreateAgent["agent = AgentS3(...)"]
        
        StartS3 --> EngineParams
        StartS3 --> GroundParams
        EngineParams --> CreateAgent
        GroundParams --> CreateGround
        CreateGround --> CreateAgent
    end
    
    subgraph "AgentS3 Constructor Parameters"
        EP["worker_engine_params: dict"]
        GA["grounding_agent: ACI"]
        Platform["platform: str"]
        MaxTraj["max_trajectory_length: int"]
        Reflection["enable_reflection: bool"]
    end
    
    CreateAgent --> EP
    CreateAgent --> GA
    CreateAgent --> Platform
    CreateAgent --> MaxTraj
    CreateAgent --> Reflection
```

**Example instantiation:**

Based on the structure in [gui_agents/s3/agents/agent_s.py:51-83]() and usage in [README.md:186-249]():

```python
from gui_agents.s3.agents.agent_s import AgentS3
from gui_agents.s3.agents.grounding import OSWorldACI

# Define engine parameters for main agent
engine_params = {
    "engine_type": "openai",
    "model": "gpt-5-2025-08-07",
    "temperature": 1.0
}

# Define grounding engine parameters
engine_params_for_grounding = {
    "engine_type": "huggingface",
    "model": "ui-tars-1.5-7b",
    "base_url": "http://localhost:8080",
    "grounding_width": 1920,
    "grounding_height": 1080,
}

# Initialize grounding agent
grounding_agent = OSWorldACI(
    platform="linux",
    engine_params_for_generation=engine_params,
    engine_params_for_grounding=engine_params_for_grounding
)

# Initialize AgentS3
agent = AgentS3(
    worker_engine_params=engine_params,
    grounding_agent=grounding_agent,
    platform="linux",
    max_trajectory_length=8,
    enable_reflection=True
)
```

**Key classes:**
- `AgentS3`: Main agent class at [gui_agents/s3/agents/agent_s.py:48-94]()
- `OSWorldACI`: Grounding agent at [gui_agents/s3/agents/grounding.py]()
- `UIAgent`: Base class for UI automation agents [gui_agents/s3/agents/agent_s.py:11-46]()

**Sources:** [gui_agents/s3/agents/agent_s.py:48-83](), [README.md:183-249]()

### AgentS2_5

`AgentS2_5` uses a flat architecture without hierarchical planning for faster inference.

From [models.md:44-56]():

```python
from gui_agents.s2_5.agents.agent_s import AgentS2_5

engine_params = {
    "engine_type": 'openai',
    "model": 'gpt-5-2025-08-07',
}

agent = AgentS2_5(
    engine_params,
    grounding_agent, # OSWorldACI instance
    platform="linux",
)
```

**Sources:** [models.md:44-56]()

## Configuration Dictionaries

### engine_params Structure

The `engine_params` dictionary configures the `LMMEngine` for agent reasoning. Supported types include `openai`, `anthropic`, `gemini`, `azure_openai`, `vllm`, and `open_router` [models.md:48-49]().

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `engine_type` | str | Provider name: "openai", "anthropic", "gemini", "azure_openai", "vllm", "open_router" | Required |
| `model` | str | Model identifier (e.g., "gpt-5-2025-08-07") | Required |
| `base_url` | str | Custom API endpoint URL | "" |
| `api_key` | str | API key (overrides environment variable) | "" |

**Environment variable fallbacks:**
- `OPENAI_API_KEY` for OpenAI [models.md:6-7]()
- `ANTHROPIC_API_KEY` for Anthropic [models.md:12-13]()
- `GEMINI_API_KEY` and `GEMINI_ENDPOINT_URL` for Gemini [models.md:18-19]()
- `AZURE_OPENAI_API_KEY` and `AZURE_OPENAI_API_BASE` for Azure [models.md:25-26]()
- `vLLM_ENDPOINT_URL` for vLLM [models.md:32-33]()
- `OPENROUTER_API_KEY` and `OPEN_ROUTER_ENDPOINT_URL` for OpenRouter [models.md:40-41]()

**Sources:** [models.md:1-72]()

## Prediction and Execution

### The predict() Method

The `predict()` method is the primary interface for generating actions in `AgentS3` [gui_agents/s3/agents/agent_s.py:85-94]().

```mermaid
graph TB
    subgraph "predict Method Flow"
        Input["instruction, observation"]
        Call["AgentS3.predict()"]
        WorkerCall["Worker.generate_next_action()"]
        Output["info (dict), actions (list[str])"]
    end
    
    Input --> Call
    Call --> WorkerCall
    WorkerCall --> Output
```

**Signature and Returns:**
- **Inputs**: 
    - `instruction` (str): The natural language goal [gui_agents/s3/agents/agent_s.py:39]().
    - `observation` (Dict): The current UI state, typically containing a screenshot [gui_agents/s3/agents/agent_s.py:40]().
- **Outputs**:
    - `info` (Dict): Metadata from the executor [gui_agents/s3/agents/agent_s.py:92]().
    - `actions` (List[str]): Executable action strings [gui_agents/s3/agents/agent_s.py:94]().

**Sources:** [gui_agents/s3/agents/agent_s.py:35-46](), [gui_agents/s3/agents/agent_s.py:85-94]()

### Complete Execution Loop

A typical script follows this pattern:

```python
# 1. Capture screenshot and format as observation
obs = {"screenshot": screenshot_bytes} 

# 2. Get prediction
info, actions = agent.predict(instruction="Open Chrome", observation=obs)

# 3. Execute actions
for action in actions:
    exec(action)
```

**Sources:** [gui_agents/s3/agents/agent_s.py:85-94](), [README.md:255-269]()

## Direct LMM Access

### LMMAgent

For tasks not requiring full UI automation logic, `LMMAgent` provides a wrapper for LLMs with message handling [models.md:58-70]().

```python
from gui_agents.s2_5.core.mllm import LMMAgent

engine_params = {
    "engine_type": 'openai',
    "model": 'gpt-5-2025-08-07',
}
agent = LMMAgent(engine_params=engine_params)
```

`LMMAgent` is utilized internally by `AgentS2_5` and other high-level agents [models.md:72]().

**Sources:** [models.md:58-72]()

---

# Page: Configuration Parameters

# Configuration Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gui_agents/s3/cli_app.py](gui_agents/s3/cli_app.py)
- [gui_agents/s3/utils/local_env.py](gui_agents/s3/utils/local_env.py)
- [models.md](models.md)

</details>



This document details the configuration options for the Agent-S framework, covering LLM engines, grounding agents, environment settings, and CLI/SDK parameters. Agent-S uses a flexible configuration system that allows for provider-agnostic model selection and fine-tuned control over GUI interaction behaviors.

## LLM Engine Configuration

The core of any Agent-S agent is the `LMMAgent`, which is configured via an `engine_params` dictionary. This configuration determines the model provider, specific model version, and authentication credentials.

### Supported Providers and Models
Agent-S supports a wide range of providers through a unified interface defined in `LMMAgent`.

| Provider | `engine_type` | Required Environment Variables |
| :--- | :--- | :--- |
| **OpenAI** | `openai` | `OPENAI_API_KEY` |
| **Anthropic** | `anthropic` | `ANTHROPIC_API_KEY` |
| **Gemini** | `gemini` | `GEMINI_API_KEY`, `GEMINI_ENDPOINT_URL` |
| **Azure OpenAI** | `azure_openai` | `AZURE_OPENAI_API_BASE`, `AZURE_OPENAI_API_KEY` |
| **vLLM** | `vllm` | `vLLM_ENDPOINT_URL` |
| **Open Router** | `open_router` | `OPENROUTER_API_KEY`, `OPEN_ROUTER_ENDPOINT_URL` |

Sources: [models.md:1-42](), [models.md:61-70]()

### Engine Parameter Structure
When instantiating an agent like `AgentS3` or `AgentS2_5`, the `engine_params` dictionary is passed to the constructor.

```python
engine_params = {
    "engine_type": "openai", # Options: 'openai', 'anthropic', 'gemini', 'azure_openai', 'vllm', 'open_router'
    "model": "gpt-4o",       # Any supported model name from the provider
    "api_key": "sk-...",     # Optional: can be passed directly instead of env var
}
```

Sources: [models.md:44-56](), [models.md:63-70]()

## Grounding and ACI Configuration

The Agent-Computer Interface (ACI) manages how the agent perceives and interacts with the OS. The `OSWorldACI` class is the primary implementation for AgentS3, requiring specific grounding parameters.

### OSWorldACI Parameters
The `OSWorldACI` facilitates visual grounding—translating natural language descriptions of UI elements into screen coordinates.

```mermaid
graph TD
    subgraph "OSWorldACI Configuration Space"
        CONFIG["OSWorldACI Initialization"]
        MODEL_PATH["model_path: UI-TARS-1.5-7B"]
        PLATFORM["platform: linux/darwin/windows"]
        DIMENSIONS["max_dim_size: 1000"]
    end

    subgraph "Code Entity Space"
        CLASS_ACI["OSWorldACI Class"]
        FUNC_COORD["get_coordinates()"]
        FUNC_ACTION["@agent_action methods"]
    end

    CONFIG --> CLASS_ACI
    MODEL_PATH --> FUNC_COORD
    PLATFORM --> CLASS_ACI
    DIMENSIONS --> FUNC_COORD
```

**Key Parameters**:
*   **`model_path`**: Path or Hugging Face ID for the grounding model (e.g., `ByteDance-Seed/UI-TARS-1.5-7B`). [README.md:137-140]()
*   **`platform`**: The target operating system (`linux`, `darwin`, or `windows`). [gui_agents/s3/cli_app.py:18-130]()
*   **`max_dim_size`**: The maximum dimension for screenshot scaling (default is often 1000) to ensure the grounding model receives images within its expected resolution. [gui_agents/s3/cli_app.py:148-152]()

Sources: [gui_agents/s3/agents/grounding.py:14-15](), [gui_agents/s3/cli_app.py:14-155](), [README.md:137-140]()

## CLI Application Parameters

The `agent_s` CLI (implemented in `gui_agents/s3/cli_app.py`) provides several runtime configurations and safety features.

### Execution Loop Parameters
The CLI `run_agent` function manages the agent's interaction loop with the following hardcoded and configurable constraints:

*   **Step Limit**: The execution loop is limited to **15 steps** per instruction to prevent infinite loops. [gui_agents/s3/cli_app.py:160]()
*   **Wait Duration**: When the agent issues a `wait` command, the system pauses for **5 seconds**. [gui_agents/s3/cli_app.py:203]()
*   **Execution Delay**: A **1.0 second** sleep is enforced before and after executing generated Python code to allow the GUI to stabilize. [gui_agents/s3/cli_app.py:207-216]()

### Safety and Debugging Controls
*   **Permission Dialogs**: On macOS and Linux, the CLI can trigger native OS dialogs (via `osascript` or `zenity`) to ask for user permission before executing generated code. [gui_agents/s3/cli_app.py:133-145]()
*   **Signal Handling**: The CLI implements a `signal_handler` for `SIGINT` (Ctrl+C).
    *   **First Ctrl+C**: Pauses the agent and enters a debug menu. [gui_agents/s3/cli_app.py:53-61]()
    *   **Second Ctrl+C**: Immediately exits the application. [gui_agents/s3/cli_app.py:68-70]()
    *   **Esc Key**: Resumes the workflow from a paused state. [gui_agents/s3/cli_app.py:71-74]()

Sources: [gui_agents/s3/cli_app.py:49-88](), [gui_agents/s3/cli_app.py:133-145](), [gui_agents/s3/cli_app.py:155-216]()

## Local Execution Environment (LocalEnv)

The `LocalEnv` and `LocalController` classes handle the execution of arbitrary code generated by the agent's `CodeAgent` subsystem.

```mermaid
graph LR
    subgraph "LocalController Config"
        BASH_TIMEOUT["bash_timeout: 30s"]
        PYTHON_EXEC["sys.executable"]
    end

    subgraph "Execution Methods"
        RUN_BASH["run_bash_script()"]
        RUN_PY["run_python_script()"]
    end

    BASH_TIMEOUT --> RUN_BASH
    PYTHON_EXEC --> RUN_PY
```

*   **Bash Timeout**: Shell scripts executed via `run_bash_script` have a default timeout of **30 seconds**. [gui_agents/s3/utils/local_env.py:13]()
*   **Shell Configuration**: Bash scripts are executed using `/bin/bash -lc` to ensure login shell profiles are loaded. [gui_agents/s3/utils/local_env.py:16]()
*   **Python Interpreter**: Python code is executed using the current environment's interpreter (`sys.executable`). [gui_agents/s3/utils/local_env.py:51]()

Sources: [gui_agents/s3/utils/local_env.py:6-78]()

## Logging Configuration

The framework sets up comprehensive logging to track agent reasoning and system events. Logs are stored in a `logs/` directory with the following handlers:

*   **`normal-{timestamp}.log`**: Level `INFO`. General execution flow. [gui_agents/s3/cli_app.py:98-109]()
*   **`debug-{timestamp}.log`**: Level `DEBUG`. Detailed internal state and raw model outputs. [gui_agents/s3/cli_app.py:101-110]()
*   **`sdebug-{timestamp}.log`**: Level `DEBUG`. Specifically filtered for `desktopenv` related logs. [gui_agents/s3/cli_app.py:105-123]()
*   **Console Output**: Level `INFO`. Filtered for `desktopenv` to keep the terminal readable. [gui_agents/s3/cli_app.py:111-122]()

Sources: [gui_agents/s3/cli_app.py:90-128]()

---

# Page: Signal Handling and Debugging

# Signal Handling and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/cli_app.py](gui_agents/s2/cli_app.py)
- [gui_agents/s3/cli_app.py](gui_agents/s3/cli_app.py)
- [gui_agents/s3/utils/local_env.py](gui_agents/s3/utils/local_env.py)
- [osworld_setup/s2/run.py](osworld_setup/s2/run.py)

</details>



## Purpose and Scope

This document covers the interactive debugging capabilities built into Agent-S CLI applications, including signal handling for pause/resume functionality, permission dialogs for action confirmation, and the logging infrastructure for diagnostic output. These features are available in both AgentS2 and AgentS3 CLI implementations.

For information about CLI usage and command-line arguments, see [Command-Line Interface](). For SDK-based debugging approaches, see [Python SDK]().

---

## Signal Handling Architecture

Agent-S CLI applications implement a signal handling system that allows users to pause execution with `Ctrl+C`, inspect the system state, and resume or exit as needed. This is implemented through a global pause mechanism and custom `SIGINT` handler.

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `paused` | Global boolean flag | Tracks whether execution is currently paused [gui_agents/s2/cli_app.py:20](), [gui_agents/s3/cli_app.py:21]() |
| `signal_handler(signum, frame)` | Function | Handles `SIGINT` signal and manages pause state [gui_agents/s2/cli_app.py:48-84](), [gui_agents/s3/cli_app.py:49-85]() |
| `get_char()` | Function | Platform-specific single character input [gui_agents/s2/cli_app.py:23-45](), [gui_agents/s3/cli_app.py:24-46]() |
| `signal.signal(signal.SIGINT, signal_handler)` | Registration | Installs the custom signal handler [gui_agents/s2/cli_app.py:87](), [gui_agents/s3/cli_app.py:88]() |

### Signal Handler State Machine

```mermaid
stateDiagram-v2
    [*] --> Running
    Running --> PausedFirstTime: "Ctrl+C (SIGINT)"
    PausedFirstTime --> WaitingForInput: "Display pause menu"
    WaitingForInput --> Running: "Esc pressed (ord 27)"
    WaitingForInput --> Exiting: "Ctrl+C pressed (ord 3)"
    PausedFirstTime --> Exiting: "Second Ctrl+C"
    Exiting --> [*]: "sys.exit(0)"
    
    note right of PausedFirstTime
        paused = True
        Shows menu with options
    end note
    
    note right of WaitingForInput
        Blocking get_char() call
        Checks ord(char) value
    end note
```

**Sources:** [gui_agents/s2/cli_app.py:48-87](), [gui_agents/s3/cli_app.py:49-88]()

---

## Pause/Resume Mechanism

### Signal Handler Implementation

The signal handler implements a two-stage interrupt pattern:

```mermaid
flowchart TD
    Start["SIGINT received"]
    CheckPaused{"paused == True?"}
    SetPaused["Set paused = True<br/>Display menu"]
    WaitLoop["Enter wait loop:<br/>while paused"]
    GetInput["char = get_char()"]
    CheckChar{"Check ord(char)"}
    CtrlC["ord(char) == 3<br/>(Ctrl+C)"]
    Esc["ord(char) == 27<br/>(Esc)"]
    Unknown["Other character"]
    Exit1["sys.exit(0)<br/>(Second Ctrl+C)"]
    Exit2["sys.exit(0)<br/>(From wait loop)"]
    Resume["paused = False<br/>break from loop"]
    ShowUnknown["Print unknown command"]
    
    Start --> CheckPaused
    CheckPaused -->|No| SetPaused
    CheckPaused -->|Yes| Exit1
    SetPaused --> WaitLoop
    WaitLoop --> GetInput
    GetInput --> CheckChar
    CheckChar --> CtrlC
    CheckChar --> Esc
    CheckChar --> Unknown
    CtrlC --> Exit2
    Esc --> Resume
    Unknown --> ShowUnknown
    ShowUnknown --> WaitLoop
    Resume --> End["Return to signal_handler<br/>Agent continues"]
```

The signal handler displays this menu when first triggered:

```
🔸 Agent-S Workflow Paused 🔸
==================================================
Options:
  • Press Ctrl+C again to quit
  • Press Esc to resume workflow
==================================================
```

**Key Implementation Details:**

- **First Ctrl+C**: Sets `paused = True` and enters a blocking `while paused` loop [gui_agents/s2/cli_app.py:60-62]().
- **Second Ctrl+C** (while paused): Immediately exits with `sys.exit(0)` [gui_agents/s2/cli_app.py:68-69]().
- **Esc key**: Sets `paused = False` and breaks the wait loop to resume execution [gui_agents/s2/cli_app.py:70-73]().

**Sources:** [gui_agents/s2/cli_app.py:48-84](), [gui_agents/s3/cli_app.py:49-84]()

---

### Platform-Specific Character Input

The `get_char()` function provides single-character input without requiring the Enter key, using platform-specific implementations:

| Platform | Implementation Detail |
|----------|-----------------------|
| **macOS/Linux** | Uses `termios` and `tty` to set `sys.stdin` to raw mode and read 1 byte [gui_agents/s2/cli_app.py:27-38](). |
| **Windows** | Uses `msvcrt.getch()` to capture console input directly [gui_agents/s2/cli_app.py:41-43](). |
| **Fallback** | Uses standard `input()` for non-terminal environments [gui_agents/s2/cli_app.py:45](). |

**Sources:** [gui_agents/s2/cli_app.py:23-45](), [gui_agents/s3/cli_app.py:24-46]()

---

### Integration with Agent Execution Loop

The `run_agent()` function checks the `paused` flag at three critical points per execution step:

1.  **Pre-Screenshot**: Before capturing the screen with `pyautogui.screenshot()` [gui_agents/s2/cli_app.py:161-163]().
2.  **Pre-Prediction**: Before calling `agent.predict()` to get the next action [gui_agents/s2/cli_app.py:178-180]().
3.  **Pre-Execution**: Before executing the generated code via `exec()` [gui_agents/s2/cli_app.py:212-214]().

```mermaid
sequenceDiagram
    participant User
    participant SignalHandler as "signal_handler"
    participant RunAgent as "run_agent()"
    participant Agent as "AgentS2/S3"
    participant PyAutoGUI as "pyautogui"
    
    User->>SignalHandler: Press Ctrl+C
    SignalHandler->>SignalHandler: Set paused = True
    SignalHandler->>User: Display pause menu
    
    loop Agent Execution Step
        RunAgent->>RunAgent: while paused: sleep(0.1)
        Note over RunAgent: Wait before screenshot
        RunAgent->>PyAutoGUI: screenshot()
        RunAgent->>RunAgent: while paused: sleep(0.1)
        Note over RunAgent: Wait before prediction
        RunAgent->>Agent: predict()
        RunAgent->>RunAgent: while paused: sleep(0.1)
        Note over RunAgent: Wait before execution
        RunAgent->>PyAutoGUI: exec(code)
    end
```

**Sources:** [gui_agents/s2/cli_app.py:154-227](), [gui_agents/s3/cli_app.py:155-226]()

---

## Permission Dialogs

Agent-S includes a `show_permission_dialog()` function to confirm actions before execution. It uses platform-native tools to prompt the user.

### Implementation Details

| Platform | Command / Tool | Source |
|-----------|----------------|--------|
| **Darwin (macOS)** | `osascript` (AppleScript) | [gui_agents/s2/cli_app.py:134-138]() |
| **Linux** | `zenity` (GTK dialogs) | [gui_agents/s2/cli_app.py:139-143]() |
| **Windows** | Returns `False` (Not implemented) | [gui_agents/s2/cli_app.py:144]() |

### Logic Flow

```mermaid
flowchart TD
    ShowDialog["show_permission_dialog(code, description)"]
    CheckPlatform{"platform.system()"}
    Darwin["Darwin (macOS)"]
    Linux["Linux"]
    Other["Windows/Other"]
    
    OSAScript["osascript -e<br/>'display dialog...'"]
    Zenity["zenity --question<br/>--title=... --text=..."]
    NoDialog["return False"]
    
    CheckResult{"os.system()<br/>result == 0?"}
    Approved["return True"]
    Denied["return False"]
    
    ShowDialog --> CheckPlatform
    CheckPlatform --> Darwin
    CheckPlatform --> Linux
    CheckPlatform --> Other
    
    Darwin --> OSAScript
    Linux --> Zenity
    Other --> NoDialog
    
    OSAScript --> CheckResult
    Zenity --> CheckResult
    
    CheckResult -->|Yes| Approved
    CheckResult -->|No| Denied
```

**Sources:** [gui_agents/s2/cli_app.py:132-144](), [gui_agents/s3/cli_app.py:133-145]()

---

## Logging Infrastructure

The framework uses a multi-handler logging setup to direct output to the console and specific files simultaneously.

### Log Handlers

| Handler | File Path | Level | Filter | Purpose |
|---------|-----------|-------|--------|---------|
| `file_handler` | `logs/normal-{datetime}.log` | `INFO` | None | General workflow logging [gui_agents/s2/cli_app.py:97-99]() |
| `debug_handler` | `logs/debug-{datetime}.log` | `DEBUG` | None | Full diagnostic details [gui_agents/s2/cli_app.py:100-102]() |
| `stdout_handler`| `sys.stdout` | `INFO` | `desktopenv` | Filtered console output [gui_agents/s2/cli_app.py:103, 121]() |
| `sdebug_handler`| `logs/sdebug-{datetime}.log`| `DEBUG` | `desktopenv` | Environment-specific debug logs [gui_agents/s2/cli_app.py:104-106, 122]() |

### Formatting
The `formatter` uses ANSI escape codes to colorize terminal output, highlighting timestamps (yellow), levels (red), and module information (green) [gui_agents/s2/cli_app.py:113-119]().

**Sources:** [gui_agents/s2/cli_app.py:89-127](), [gui_agents/s3/cli_app.py:90-128](), [osworld_setup/s2/run.py:23-59]()

---

## Debugging Workflows

### Trajectory and Execution Analysis
When debugging a task, the system captures screenshots and logs the generated code. In `AgentS2`, the trajectory is updated with narrative memory upon task completion [gui_agents/s2/cli_app.py:196]().

### Local Execution Debugging (S3)
The `LocalEnv` and `LocalController` classes in AgentS3 provide a mechanism for executing and debugging programmatic tasks (Python/Bash) locally. It captures and prints standard output and error for analysis:
- **Bash**: Captures `stdout` and `stderr` via `subprocess.run` [gui_agents/s3/utils/local_env.py:13-32]().
- **Python**: Captures `stdout` and `stderr` using `sys.executable` [gui_agents/s3/utils/local_env.py:48-63]().

### Code-to-System Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Task["'Open the browser and search...'"]
        NL_Pause["'Pause execution'"]
    end

    subgraph "Code Entity Space"
        CLI_App["gui_agents/s3/cli_app.py"]
        SignalH["signal_handler()"]
        RunA["run_agent()"]
        LocalC["LocalController"]
        LogH["logging.FileHandler"]
    end

    NL_Task --> RunA
    NL_Pause --> SignalH
    RunA --> SignalH
    RunA --> CLI_App
    CLI_App --> LogH
    RunA --> LocalC
```

**Sources:** [gui_agents/s2/cli_app.py:1-227](), [gui_agents/s3/cli_app.py:1-226](), [gui_agents/s3/utils/local_env.py:6-80]()

---

# Page: AgentS2 System (Hierarchical)

# AgentS2 System (Hierarchical)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/agents/agent_s.py](gui_agents/s2/agents/agent_s.py)
- [gui_agents/s2/agents/manager.py](gui_agents/s2/agents/manager.py)

</details>



## Purpose and Scope

This document describes the AgentS2 system, a hierarchical GUI automation agent that separates planning from execution through a Manager-Worker architecture. AgentS2 implements task decomposition via DAG (Directed Acyclic Graph) planning and maintains both task-level (narrative) and subtask-level (episodic) memory for experience-based learning.

For the latest Agent-S version with code execution capabilities, see [AgentS3 System (Current)](#3). For the OSWorld-optimized variant, see [AgentS2.5 System](#7). For information on the grounding layer shared across agent versions, see [OSWorldACI Implementation](#4.1) and [Agent Action Primitives](#4.3).

Sources: [gui_agents/s2/agents/agent_s.py:87-426](), [gui_agents/s2/agents/manager.py:1-322](), [gui_agents/s2/agents/worker.py:1-257]()

---

## Architecture Overview

AgentS2 implements a two-tier hierarchical architecture where the `Manager` agent generates high-level plans and converts them into DAG structures, while the `Worker` agent executes individual subtasks. Both components share access to a unified `KnowledgeBase` that provides memory retrieval and external knowledge integration.

```mermaid
graph TB
    subgraph "AgentS2 Core"
        AS2["AgentS2 (agent_s.py)"]
        Manager["Manager (manager.py)"]
        Worker["Worker (worker.py)"]
    end
    
    subgraph "Knowledge System"
        KB["KnowledgeBase (knowledge.py)"]
        NarrativeMem["narrative_memory.json (Task-level)"]
        EpisodicMem["episodic_memory.json (Subtask-level)"]
        Embeddings["embeddings.pkl (Cosine Similarity)"]
    end
    
    subgraph "Grounding Layer"
        ACI["OSWorldACI (grounding.py)"]
        GenModel["Generation LLM (GPT-4/Claude)"]
        GroundModel["Grounding LLM (Coordinate Generation)"]
    end
    
    subgraph "External Services"
        Perplexica["Perplexica (Web Search)"]
        EmbedEngine["Embedding Engine (OpenAI/Gemini/Azure)"]
    end
    
    AS2 -->|"reset()"| Manager
    AS2 -->|"reset()"| Worker
    AS2 -->|"predict()"| Manager
    AS2 -->|"predict()"| Worker
    
    Manager -->|"get_action_queue()"| KB
    Worker -->|"generate_next_action()"| KB
    
    Manager -->|"_generate_step_by_step_plan()"| GenModel
    Manager -->|"_generate_dag()"| GenModel
    
    Worker -->|"generate_next_action()"| ACI
    ACI -->|"generate_coords()"| GroundModel
    
    KB -->|"retrieve_narrative_experience()"| NarrativeMem
    KB -->|"retrieve_episodic_experience()"| EpisodicMem
    KB -->|"cosine_similarity()"| Embeddings
    KB -->|"retrieve_knowledge()"| Perplexica
    
    KB -->|"get_embeddings()"| EmbedEngine
```

**Architecture Diagram: AgentS2 Component Hierarchy**

The diagram shows how `AgentS2` orchestrates the `Manager` and `Worker` agents, both of which access the shared `KnowledgeBase`. The grounding layer (`OSWorldACI`) translates natural language descriptions into executable actions, while external services provide embedding and search capabilities.

Sources: [gui_agents/s2/agents/agent_s.py:87-172](), [gui_agents/s2/agents/manager.py:25-72](), [gui_agents/s2/agents/worker.py:23-88](), [gui_agents/s2/core/knowledge.py:19-67]()

---

## Core Components

### AgentS2 Class

The `AgentS2` class (defined in [gui_agents/s2/agents/agent_s.py:87-426]()) serves as the main orchestrator. It inherits from `UIAgent` and implements the hierarchical planning-execution loop.

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `planner` | `Manager` | Generates high-level plans and DAG structures |
| `executor` | `Worker` | Executes individual subtasks |
| `requires_replan` | `bool` | Triggers replanning after failures or completions |
| `needs_next_subtask` | `bool` | Signals need for next subtask from queue |
| `current_subtask` | `Node` | Active subtask being executed |
| `subtasks` | `List[Node]` | Queue of pending subtasks (topologically sorted) |
| `completed_tasks` | `List[Node]` | List of successfully completed subtasks |
| `failure_subtask` | `Node` | Failed subtask that triggered replanning |

**Initialization Parameters:**

```python
AgentS2(
    engine_params: Dict,              # LLM configuration
    grounding_agent: ACI,             # OSWorldACI instance
    platform: str,                    # OS platform (darwin/linux/windows)
    action_space: str,                # Action type (pyautogui)
    observation_type: str,            # Observation type (mixed)
    search_engine: Optional[str],     # Search engine (perplexica/LLM)
    memory_root_path: str,            # KB storage location
    use_default_kb: bool,             # Download default KB
    memory_folder_name: str,          # KB folder name (kb_s2)
    kb_release_tag: str,              # KB release version
    embedding_engine_type: str,       # openai/gemini/azure
    embedding_engine_params: Dict     # Embedding engine config
)
```

Sources: [gui_agents/s2/agents/agent_s.py:90-172]()

### Predict Loop State Machine

The `predict()` method implements a state machine that coordinates planning and execution:

```mermaid
stateDiagram-v2
    [*] --> CheckReplan
    
    CheckReplan --> GeneratePlan: "requires_replan==True"
    CheckReplan --> GetNextSubtask: "requires_replan==False"
    
    GeneratePlan --> GetNextSubtask: "Plan generated"
    
    GetNextSubtask --> CheckSubtaskQueue: "needs_next_subtask==True"
    GetNextSubtask --> ExecuteAction: "needs_next_subtask==False"
    
    CheckSubtaskQueue --> TaskDone: "subtasks.empty()"
    CheckSubtaskQueue --> PopSubtask: "subtasks not empty"
    
    PopSubtask --> ExecuteAction
    
    ExecuteAction --> CheckActionResult
    
    CheckActionResult --> HandleFail: "action==FAIL"
    CheckActionResult --> HandleDone: "action==DONE"
    CheckActionResult --> SendAction: "normal action"
    
    HandleFail --> SetReplanFlags: "Failure detected"
    HandleDone --> SetReplanFlags: "Subtask complete"
    
    SetReplanFlags --> CheckRemainingSubtasks
    
    CheckRemainingSubtasks --> CheckReplan: "subtasks remaining"
    CheckRemainingSubtasks --> SendAction: "no subtasks"
    
    SendAction --> [*]
    TaskDone --> [*]
```

**Predict Loop State Machine**

This state machine shows how `AgentS2.predict()` navigates between planning, subtask selection, and action execution. The loop continues internally (`should_send_action=False`) when switching between subtasks, only returning to the environment when an executable action is ready.

Sources: [gui_agents/s2/agents/agent_s.py:210-337]()

---

## Manager Agent (Planning System)

The `Manager` class ([gui_agents/s2/agents/manager.py:25-322]()) is responsible for high-level task decomposition. It generates natural language plans, translates them into DAG structures, and performs topological sorting to create an action queue.

For details, see [Manager and Planning System](#6.2).

```mermaid
graph LR
    subgraph "Manager Internal Agents"
        GenAgent["generator_agent (COMBINED_MANAGER_PROMPT)"]
        DAGAgent["dag_translator_agent (DAG_TRANSLATOR_PROMPT)"]
        NarrAgent["narrative_summarization_agent (TASK_SUMMARIZATION_PROMPT)"]
        EpisAgent["episode_summarization_agent (SUBTASK_SUMMARIZATION_PROMPT)"]
    end
    
    subgraph "Manager Methods"
        GetQueue["get_action_queue"]
        GenPlan["_generate_step_by_step_plan"]
        GenDAG["_generate_dag"]
        TopoSort["_topological_sort"]
    end
    
    subgraph "Knowledge Integration"
        KB["KnowledgeBase"]
        FormQuery["formulate_query"]
        RetrieveNarr["retrieve_narrative_experience"]
        RetrieveKnow["retrieve_knowledge"]
        FuseKnow["knowledge_fusion"]
    end
    
    GetQueue --> GenPlan
    GetQueue --> GenDAG
    GetQueue --> TopoSort
    
    GenPlan --> GenAgent
    GenPlan --> KB
    GenDAG --> DAGAgent
    
    KB --> FormQuery
    KB --> RetrieveNarr
    KB --> RetrieveKnow
    KB --> FuseKnow
    
    TopoSort --> ActionQueue["List of Node objects"]
```

**Manager Component Diagram**

Sources: [gui_agents/s2/agents/manager.py:25-322]()

---

## Worker Agent (Execution System)

The `Worker` class ([gui_agents/s2/agents/worker.py:23-257]()) executes individual subtasks by generating actions through interaction with the grounding agent.

For details, see [Worker and Subtask Execution](#6.3).

```mermaid
graph TB
    subgraph "Worker Internal Agents"
        GenAgent2["generator_agent (construct_worker_procedural_memory)"]
        RefAgent["reflection_agent (REFLECTION_ON_TRAJECTORY)"]
    end
    
    subgraph "Worker Core Methods"
        GenNext["generate_next_action"]
        Flush["flush_messages"]
        CleanGen["clean_worker_generation_for_reflection"]
    end
    
    subgraph "Retrieval at t=0"
        KB2["KnowledgeBase"]
        RetrieveEpi["retrieve_episodic_experience"]
    end
    
    subgraph "Action Generation Pipeline"
        Reflect["Generate Reflection (Optional)"]
        GenMsg["Build Generator Message"]
        CallLLM["call_llm_safe"]
        Parse["parse_single_code_from_string"]
        Assign["assign_coordinates"]
        Eval["eval and exec"]
    end
    
    GenNext --> Reflect
    GenNext --> RetrieveEpi
    
    Reflect --> RefAgent
    Reflect --> GenMsg
    
    RetrieveEpi --> KB2
    KB2 --> GenMsg
    
    GenMsg --> GenAgent2
    GenAgent2 --> CallLLM
    CallLLM --> Parse
    Parse --> Assign
    Assign --> Eval
    
    Eval --> FlushCheck{"max_trajectory_length exceeded?"}
    FlushCheck -->|Yes| Flush
    FlushCheck -->|No| Return["Return executor_info, actions"]
    Flush --> Return
```

**Worker Action Generation Pipeline**

Sources: [gui_agents/s2/agents/worker.py:98-246]()

---

## Memory Systems and Knowledge Base

The `KnowledgeBase` class ([gui_agents/s2/core/knowledge.py:19-421]()) provides a unified interface for memory storage, retrieval, and knowledge fusion. It maintains two types of memory: **Narrative Memory** (task-level) and **Episodic Memory** (subtask-level).

For details, see [Memory Systems and Knowledge Base](#6.4).

```mermaid
graph TB
    subgraph "KnowledgeBase Class"
        KB3["KnowledgeBase (knowledge.py)"]
        
        FormQ["formulate_query"]
        RetrieveNarr2["retrieve_narrative_experience"]
        RetrieveEpi2["retrieve_episodic_experience"]
        RetrieveKnow2["retrieve_knowledge"]
        KnowFuse2["knowledge_fusion"]
        SaveNarr["save_narrative_memory"]
        SaveEpi["save_episodic_memory"]
    end
    
    subgraph "Storage Files"
        NarrFile["narrative_memory.json"]
        EpiFile["episodic_memory.json"]
        EmbedFile["embeddings.pkl"]
    end
    
    KB3 --> FormQ
    KB3 --> RetrieveNarr2
    KB3 --> RetrieveEpi2
    KB3 --> RetrieveKnow2
    KB3 --> KnowFuse2
    KB3 --> SaveNarr
    KB3 --> SaveEpi
    
    RetrieveNarr2 --> NarrFile
    RetrieveNarr2 --> EmbedFile
    
    RetrieveEpi2 --> EpiFile
    RetrieveEpi2 --> EmbedFile
```

**KnowledgeBase Component Structure**

Sources: [gui_agents/s2/core/knowledge.py:19-421]()

---

## Procedural Memory and Prompts

AgentS2 relies on a structured set of prompt templates stored in `PROCEDURAL_MEMORY` to guide its internal agents (Manager, Worker, DAG Translator, etc.).

For details, see [Procedural Memory and Prompts](#6.5).

Sources: [gui_agents/s2/memory/procedural_memory.py]()

---

## CLI and Evaluation Framework

AgentS2 can be run locally via a CLI application or benchmarked using the OSWorld evaluation framework.

For details, see [CLI and Evaluation Framework](#6.6).

Sources: [gui_agents/s2/cli_app.py:1-383](), [osworld_setup/s2/run.py:1-408]()

---

# Page: AgentS2 Hierarchical Architecture

# AgentS2 Hierarchical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/agents/agent_s.py](gui_agents/s2/agents/agent_s.py)

</details>



## Purpose and Scope

This document describes the hierarchical architecture of AgentS2, which uses a Manager-Worker decomposition for GUI automation tasks. The Manager generates high-level plans and translates them into Directed Acyclic Graphs (DAGs), while the Worker executes individual subtasks. This page provides an architectural overview of how these components interact and the data flow between them.

For detailed information about specific components:
- Manager planning and DAG generation: see [6.2 Manager and Planning System]()
- Worker execution and reflection: see [6.3 Worker and Subtask Execution]()
- Memory retrieval mechanisms: see [6.4 Memory Systems and Knowledge Base]()
- Prompt templates: see [6.5 Procedural Memory and Prompts]()
- CLI usage: see [6.6 CLI and Evaluation Framework]()

## Class Hierarchy

AgentS2 implements a hierarchical architecture through the `UIAgent` base class and specialized Manager-Worker components.

### UIAgent Base Class

```mermaid
classDiagram
    class UIAgent {
        +engine_params: Dict
        +grounding_agent: ACI
        +platform: str
        +action_space: str
        +observation_type: str
        +engine: str
        +reset() None
        +predict(instruction, observation) Tuple
        +update_narrative_memory(trajectory) None
        +update_episodic_memory(meta_data, subtask_trajectory) str
    }
    
    class AgentS2 {
        +planner: Manager
        +executor: Worker
        +requires_replan: bool
        +needs_next_subtask: bool
        +current_subtask: Node
        +subtasks: List[Node]
        +completed_tasks: List[Node]
        +failure_subtask: Node
        +local_kb_path: str
        +embedding_engine: EmbeddingEngine
        +reset() None
        +reset_executor_state() None
        +predict(instruction, observation) Tuple
    }
    
    class Manager {
        +generator_agent: LMMAgent
        +dag_translator_agent: LMMAgent
        +knowledge_base: KnowledgeBase
        +planner_history: List
        +_generate_step_by_step_plan() Tuple
        +_generate_dag() Tuple
        +_topological_sort() List
        +get_action_queue() Tuple
        +summarize_episode() str
        +summarize_narrative() str
    }
    
    class Worker {
        +generator_agent: LMMAgent
        +reflection_agent: LMMAgent
        +knowledge_base: KnowledgeBase
        +worker_history: List
        +reflections: List
        +generate_next_action() Tuple
        +reset() None
    }
    
    class KnowledgeBase {
        +embedding_engine: EmbeddingEngine
        +episodic_memory_path: str
        +narrative_memory_path: str
        +retrieve_narrative_experience() Tuple
        +retrieve_episodic_experience() Tuple
        +formulate_query() str
        +knowledge_fusion() str
    }
    
    UIAgent <|-- AgentS2
    AgentS2 *-- Manager
    AgentS2 *-- Worker
    Manager *-- KnowledgeBase
    Worker *-- KnowledgeBase
```

**Sources:** [gui_agents/s2/agents/agent_s.py:21-104](), [gui_agents/s2/agents/agent_s.py:176-191](), [gui_agents/s2/agents/manager.py:25-72](), [gui_agents/s2/agents/worker.py:23-88](), [gui_agents/s2/core/knowledge.py:19-50]()

## Hierarchical Architecture Components

### Manager Component

The Manager is responsible for high-level planning and task decomposition. It maintains specialized LMM agents and a `KnowledgeBase` instance to handle long-term memory and external search results.

| Component | Type | Purpose |
|-----------|------|---------|
| `generator_agent` | `LMMAgent` | Generates high-level step-by-step plans based on instructions and knowledge |
| `dag_translator_agent` | `LMMAgent` | Translates natural language plans into DAG representations |
| `narrative_summarization_agent` | `LMMAgent` | Summarizes task-level trajectories for narrative memory |
| `episode_summarization_agent` | `LMMAgent` | Summarizes subtask-level trajectories for episodic memory |
| `knowledge_base` | `KnowledgeBase` | Retrieves episodic and narrative experiences from local storage |

**Sources:** [gui_agents/s2/agents/manager.py:43-72]()

### Worker Component

The Worker executes individual subtasks from the Manager's plan. It uses reflection to improve action quality and retrieves relevant episodic experiences to guide GUI interaction.

| Component | Type | Purpose |
|-----------|------|---------|
| `generator_agent` | `LMMAgent` | Generates grounded actions (PyAutoGUI code) for subtasks |
| `reflection_agent` | `LMMAgent` | Reflects on trajectory progress to detect errors or stagnation |
| `knowledge_base` | `KnowledgeBase` | Retrieves similar subtask experiences to improve execution |
| `worker_history` | `List[str]` | Tracks the sequence of generated plans and observations |
| `reflections` | `List[str]` | Stores reflection outputs used for self-correction |

**Sources:** [gui_agents/s2/agents/worker.py:61-88]()

## DAG Planning Workflow

AgentS2 uses a multi-stage planning process: step-by-step plan generation, DAG translation, and topological sorting to handle task dependencies.

### Planning Pipeline

```mermaid
flowchart TD
    Start["User Instruction + Screenshot"] --> QueryForm["KnowledgeBase.formulate_query()"]
    
    QueryForm --> Retrieve["Retrieve Knowledge"]
    
    Retrieve --> RetrieveNarr["retrieve_narrative_experience()"]
    Retrieve --> RetrieveWeb["retrieve_knowledge()"]
    
    RetrieveNarr --> Fusion["knowledge_fusion()"]
    RetrieveWeb --> Fusion
    
    Fusion --> GenPlan["Manager._generate_step_by_step_plan()"]
    
    GenPlan --> CheckFirst{First Planning?}
    
    CheckFirst -->|Yes| AddKnowledge["Add integrated_knowledge to instruction"]
    CheckFirst -->|No| CheckFail{Failed Subtask?}
    
    AddKnowledge --> CallLLM["generator_agent generates plan"]
    
    CheckFail -->|Yes| ReplanMsg["Generate new plan for remainder"]
    CheckFail -->|No| ReviseMsg["Revise plan for trajectory"]
    
    ReplanMsg --> CallLLM
    ReviseMsg --> CallLLM
    
    CallLLM --> PlanOut["Step-by-step plan (natural language)"]
    
    PlanOut --> TranslateDAG["Manager._generate_dag()"]
    
    TranslateDAG --> DAGAgent["dag_translator_agent translates to DAG"]
    
    DAGAgent --> ParseDAG["parse_dag() creates Dag object"]
    
    ParseDAG --> TopoSort["Manager._topological_sort()"]
    
    TopoSort --> DFS["DFS-based topological sort"]
    
    DFS --> ActionQueue["List[Node] action queue"]
    
    ActionQueue --> Return["Return planner_info, action_queue"]
```

**Sources:** [gui_agents/s2/agents/manager.py:100-143](), [gui_agents/s2/agents/manager.py:195-261](), [gui_agents/s2/agents/manager.py:263-291](), [gui_agents/s2/core/knowledge.py:83-118]()

### DAG Node Structure

Each subtask in the DAG is represented as a `Node` object with dependencies. The `Dag` object manages the relationship between these nodes.

```mermaid
classDiagram
    class Node {
        +name: str
        +info: str
        +dependencies: List~Node~
    }
    
    class Dag {
        +nodes: List~Node~
        +edges: List~Tuple~
    }
    
    Dag *-- Node
```

The `_topological_sort` method converts the DAG into a linear execution order using depth-first search to ensure all dependencies are met before a subtask starts.

**Sources:** [gui_agents/s2/utils/common_utils.py:10-23](), [gui_agents/s2/agents/manager.py:263-291]()

## Execution State Machine

AgentS2 maintains execution state through boolean flags and counters that control the planning and execution loop in `predict`.

### State Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `requires_replan` | `bool` | Triggers Manager replanning (True at start, after failure, or after subtask completion) |
| `needs_next_subtask` | `bool` | Indicates whether to pop the next subtask from the `subtasks` queue |
| `should_send_action` | `bool` | Controls whether to return action to environment or continue internal loop |
| `step_count` | `int` | Tracks execution steps within the current subtask |
| `turn_count` | `int` | Tracks total `predict` calls for the entire task |
| `current_subtask` | `Node` | The subtask currently being executed by the Worker |
| `subtasks` | `List[Node]` | Remaining subtasks ordered by topological sort |
| `completed_tasks` | `List[Node]` | Successfully completed subtasks |
| `failure_subtask` | `Node` | The subtask that failed, used for context during replanning |

**Sources:** [gui_agents/s2/agents/agent_s.py:193-203]()

### Predict Loop State Transitions

```mermaid
stateDiagram-v2
    [*] --> CheckSendAction: predict() called
    
    CheckSendAction --> CheckReplan: should_send_action = False
    
    CheckReplan --> Planning: requires_replan = True
    CheckReplan --> CheckNextSubtask: requires_replan = False
    
    Planning --> GetActionQueue: planner.get_action_queue()
    GetActionQueue --> SetReplanFalse: receives subtasks
    SetReplanFalse --> CheckNextSubtask: requires_replan = False
    
    CheckNextSubtask --> GetNextSubtask: needs_next_subtask = True
    CheckNextSubtask --> ExecuteSubtask: needs_next_subtask = False
    
    GetNextSubtask --> CheckEmpty{subtasks empty?}
    
    CheckEmpty -->|Yes| SetDone: all complete
    CheckEmpty -->|No| PopSubtask: pop subtasks[0]
    
    SetDone --> ReturnDone: actions = ["DONE"]
    
    PopSubtask --> SetCurrent: current_subtask = node
    SetCurrent --> ExecuteSubtask: needs_next_subtask = False
    
    ExecuteSubtask --> WorkerGenerate: executor.generate_next_action()
    
    WorkerGenerate --> CheckAction{action type?}
    
    CheckAction -->|FAIL| SetReplanTrue: failure detected
    CheckAction -->|DONE| SetReplanTrueDone: subtask complete
    CheckAction -->|normal| SetSendTrue: continue execution
    
    SetReplanTrue --> AddFailure: failure_subtask = current
    AddFailure --> ResetExecutor: reset_executor_state()
    ResetExecutor --> CheckRemaining{subtasks remaining?}
    
    SetReplanTrueDone --> AddCompleted: completed_tasks.append()
    AddCompleted --> ResetExecutor2: reset_executor_state()
    ResetExecutor2 --> CheckRemaining2{subtasks remaining?}
    
    CheckRemaining -->|Yes| KeepLooping: should_send_action = False
    CheckRemaining -->|No| AllowSend: should_send_action = True
    
    CheckRemaining2 -->|Yes| KeepLooping2: should_send_action = False
    CheckRemaining2 -->|No| AllowSend2: should_send_action = True
    
    SetSendTrue --> AllowSend3: should_send_action = True
    
    KeepLooping --> CheckSendAction: loop again
    KeepLooping2 --> CheckSendAction
    
    AllowSend --> ReturnAction: return info, actions
    AllowSend2 --> ReturnAction
    AllowSend3 --> ReturnAction
    ReturnDone --> [*]
    ReturnAction --> [*]
```

**Sources:** [gui_agents/s2/agents/agent_s.py:210-337]()

## Component Interaction Flow

The following diagram shows how AgentS2's components interact during a typical prediction cycle.

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant AS2 as "AgentS2.predict()"
    participant Mgr as "Manager"
    participant KB as "KnowledgeBase"
    participant Wkr as "Worker"
    participant ACI as "OSWorldACI"
    
    Env->>AS2: instruction, observation
    
    alt requires_replan = True
        AS2->>Mgr: get_action_queue()
        
        alt turn_count = 0
            Mgr->>KB: formulate_query()
            KB-->>Mgr: search_query
            Mgr->>KB: retrieve_narrative_experience()
            KB-->>Mgr: similar_task, experience
            
            opt search_engine provided
                Mgr->>KB: retrieve_knowledge()
                KB-->>Mgr: web_knowledge
                Mgr->>KB: knowledge_fusion()
                KB-->>Mgr: integrated_knowledge
            end
        end
        
        Mgr->>Mgr: _generate_step_by_step_plan()
        Note over Mgr: generator_agent generates plan
        
        Mgr->>Mgr: _generate_dag()
        Note over Mgr: dag_translator_agent creates DAG
        
        Mgr->>Mgr: _topological_sort()
        Note over Mgr: DFS to create action_queue
        
        Mgr-->>AS2: planner_info, subtasks
        AS2->>AS2: requires_replan = False
    end
    
    alt needs_next_subtask = True
        AS2->>AS2: current_subtask = subtasks.pop(0)
        AS2->>AS2: needs_next_subtask = False
    end
    
    AS2->>Wkr: generate_next_action()
    
    alt turn_count = 0 and use_subtask_experience
        Wkr->>KB: retrieve_episodic_experience()
        KB-->>Wkr: similar_subtask, experience
    end
    
    alt enable_reflection and turn_count > 0
        Wkr->>Wkr: reflection_agent generates reflection
    end
    
    Wkr->>Wkr: generator_agent generates plan
    
    Wkr->>ACI: assign_coordinates()
    ACI-->>Wkr: grounded plan
    
    Wkr->>Wkr: parse and eval plan_code
    
    Wkr-->>AS2: executor_info, [exec_code]
    
    alt "FAIL" in actions
        AS2->>AS2: requires_replan = True
        AS2->>AS2: failure_subtask = current_subtask
        AS2->>AS2: reset_executor_state()
    else "DONE" in actions
        AS2->>AS2: requires_replan = True
        AS2->>AS2: completed_tasks.append(current_subtask)
        AS2->>AS2: reset_executor_state()
    end
    
    AS2-->>Env: info, actions
```

**Sources:** [gui_agents/s2/agents/agent_s.py:210-337](), [gui_agents/s2/agents/manager.py:293-321](), [gui_agents/s2/agents/worker.py:98-246]()

## Initialization and Configuration

AgentS2 requires several configuration parameters and initializes Manager and Worker components during `reset()`.

### AgentS2 Constructor Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `engine_params` | `Dict` | required | LMM engine configuration |
| `grounding_agent` | `ACI` | required | Grounding agent instance (typically `OSWorldACI`) |
| `platform` | `str` | system detection | Operating system (darwin, linux, windows) |
| `action_space` | `str` | "pyautogui" | Action space type |
| `observation_type` | `str` | "mixed" | Observation type (screenshot + accessibility tree) |
| `search_engine` | `str` | `None` | Search engine for knowledge retrieval ("perplexica", "LLM") |
| `memory_root_path` | `str` | `os.getcwd()` | Root directory for knowledge base |
| `memory_folder_name` | `str` | "kb_s2" | Folder name for knowledge base |
| `use_default_kb` | `bool` | `False` | Whether to download default knowledge base |
| `kb_release_tag` | `str` | "v0.2.2" | Release tag for knowledge base download |
| `embedding_engine_type` | `str` | "openai" | Embedding engine ("openai", "gemini", "azure") |
| `embedding_engine_params` | `Dict` | `{}` | Parameters for embedding engine |

**Sources:** [gui_agents/s2/agents/agent_s.py:90-172]()

### Reset Workflow

The `reset` method re-instantiates the Manager and Worker and resets all state machine flags.

```mermaid
flowchart TD
    Reset["AgentS2.reset()"] --> InitManager["Initialize Manager"]
    
    InitManager --> MgrParams["Manager(engine_params, grounding_agent, local_kb_path, embedding_engine, search_engine, platform)"]
    
    MgrParams --> InitWorker["Initialize Worker"]
    
    InitWorker --> WkrParams["Worker(engine_params, grounding_agent, local_kb_path, embedding_engine, platform)"]
    
    WkrParams --> InitState["Initialize State Variables"]
    
    InitState --> SetReplan["requires_replan = True"]
    InitState --> SetNext["needs_next_subtask = True"]
    InitState --> SetStep["step_count = 0"]
    InitState --> SetTurn["turn_count = 0"]
    InitState --> SetFail["failure_subtask = None"]
    InitState --> SetSend["should_send_action = False"]
    InitState --> SetComp["completed_tasks = []"]
    InitState --> SetCurr["current_subtask = None"]
    InitState --> SetSubs["subtasks = []"]
    InitState --> SetQuery["search_query = ''"]
    InitState --> SetStatus["subtask_status = 'Start'"]
```

**Sources:** [gui_agents/s2/agents/agent_s.py:173-204]()

## Memory Integration

Both Manager and Worker components use the shared `KnowledgeBase` class for memory retrieval.

### Memory Types and Retrieval

| Memory Type | Stored In | Retrieval Method | Used By | Purpose |
|-------------|-----------|------------------|---------|---------|
| Narrative | `narrative_memory.json` | `retrieve_narrative_experience()` | Manager | Task-level experience retrieval during planning |
| Episodic | `episodic_memory.json` | `retrieve_episodic_experience()` | Worker | Subtask-level experience retrieval during execution |
| Web Knowledge | `{engine}_rag_knowledge.json` | `retrieve_knowledge()` | Manager | External knowledge from search engines |
| Query Formulation | `formulate_query.json` | `formulate_query()` | Manager | Cached search queries for tasks |
| Embeddings | `embeddings.pkl` | `load_embeddings()` | `KnowledgeBase` | Cached embeddings for similarity search |

**Sources:** [gui_agents/s2/core/knowledge.py:36-44](), [gui_agents/s2/core/knowledge.py:161-261]()

## Procedural Memory Prompts

AgentS2 uses prompts from `PROCEDURAL_MEMORY` class for all LMM agents.

| Agent | Prompt Constant | Purpose |
|-------|----------------|---------|
| Manager generator | `COMBINED_MANAGER_PROMPT` | Generates high-level step-by-step plans |
| Manager DAG translator | `DAG_TRANSLATOR_PROMPT` | Translates plans to DAG format |
| Manager narrative summarizer | `TASK_SUMMARIZATION_PROMPT` | Summarizes task-level trajectories |
| Manager episode summarizer | `SUBTASK_SUMMARIZATION_PROMPT` | Summarizes subtask-level trajectories |
| Worker generator | `construct_worker_procedural_memory()` | Generates grounded actions (platform-specific) |
| Worker reflection | `REFLECTION_ON_TRAJECTORY` | Reflects on action trajectory |
| KnowledgeBase RAG | `RAG_AGENT` | Formulates queries and fuses knowledge |

**Sources:** [gui_agents/s2/agents/manager.py:43-56](), [gui_agents/s2/agents/worker.py:65-72](), [gui_agents/s2/core/knowledge.py:51-65]()

---

# Page: Manager and Planning System

# Manager and Planning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/agents/manager.py](gui_agents/s2/agents/manager.py)

</details>



## Purpose and Scope

The Manager and Planning System is the high-level reasoning component of AgentS2 that handles task decomposition and strategic planning. The Manager generates step-by-step plans from natural language instructions, converts them into directed acyclic graph (DAG) structures representing subtask dependencies, and produces topologically sorted action queues for execution. It integrates with the `KnowledgeBase` to retrieve relevant experiences and web knowledge, and maintains memory summarization for lifelong learning.

This document covers the planning and task decomposition system. For subtask execution, see [Worker and Subtask Execution](#6.3). For memory systems, see [Memory Systems and Knowledge Base](#6.4). For the overall AgentS2 architecture, see [AgentS2 Hierarchical Architecture](#6.1).

---

## Architecture Overview

### Manager Class Structure

```mermaid
graph TB
    subgraph "Manager Class (gui_agents/s2/agents/manager.py)"
        Manager["Manager<br/>(BaseModule)"]
        GenAgent["generator_agent<br/>(LMMAgent)"]
        DAGAgent["dag_translator_agent<br/>(LMMAgent)"]
        NarrSumm["narrative_summarization_agent<br/>(LMMAgent)"]
        EpisSumm["episode_summarization_agent<br/>(LMMAgent)"]
        KB["knowledge_base<br/>(KnowledgeBase)"]
        History["planner_history<br/>(List[str])"]
    end
    
    subgraph "Prompts (gui_agents/s2/memory/procedural_memory.py)"
        CombinedPrompt["COMBINED_MANAGER_PROMPT"]
        DAGPrompt["DAG_TRANSLATOR_PROMPT"]
        TaskSummPrompt["TASK_SUMMARIZATION_PROMPT"]
        SubtaskSummPrompt["SUBTASK_SUMMARIZATION_PROMPT"]
    end
    
    subgraph "External Dependencies"
        ACI["ACI<br/>(Grounding Agent)"]
        EmbedEngine["embedding_engine<br/>(OpenAI/Gemini/Azure)"]
        SearchEngine["search_engine<br/>(perplexica/LLM)"]
    end
    
    Manager --> GenAgent
    Manager --> DAGAgent
    Manager --> NarrSumm
    Manager --> EpisSumm
    Manager --> KB
    Manager --> History
    
    GenAgent -.uses.-> CombinedPrompt
    DAGAgent -.uses.-> DAGPrompt
    NarrSumm -.uses.-> TaskSummPrompt
    EpisSumm -.uses.-> SubtaskSummPrompt
    
    Manager --> ACI
    KB --> EmbedEngine
    KB --> SearchEngine
```

**Sources:** [gui_agents/s2/agents/manager.py:25-72]()

The `Manager` class inherits from `BaseModule` [gui_agents/s2/agents/manager.py:25-25]() and orchestrates the planning process using four specialized LLM agents, each with distinct prompts from `PROCEDURAL_MEMORY` [gui_agents/s2/agents/manager.py:43-56](). The `generator_agent` creates natural language plans, `dag_translator_agent` converts plans to DAG structures, and the two summarization agents handle task-level and subtask-level memory consolidation.

---

## Planning Pipeline

### End-to-End Flow

```mermaid
graph TB
    Start["get_action_queue()<br/>entry point"]
    StepPlan["_generate_step_by_step_plan()<br/>Natural language plan"]
    GenDAG["_generate_dag()<br/>DAG structure"]
    TopoSort["_topological_sort()<br/>Action queue"]
    Return["Return: planner_info, action_queue"]
    
    subgraph "Step-by-Step Plan Generation"
        CheckTurn{"turn_count == 0?"}
        FormQuery["knowledge_base.formulate_query()<br/>Create search query"]
        RetrieveNarr["knowledge_base.retrieve_narrative_experience()<br/>Get similar task"]
        RetrieveWeb["knowledge_base.retrieve_knowledge()<br/>Search engine query"]
        Fusion["knowledge_base.knowledge_fusion()<br/>Integrate knowledge"]
        GenPlan["generator_agent.get_response()<br/>LLM generates plan"]
    end
    
    subgraph "DAG Translation"
        ResetDAG["dag_translator_agent.reset()"]
        SendPlan["Send instruction + plan"]
        ParseDAG["parse_dag(dag_raw)<br/>Parse to Dag object"]
    end
    
    subgraph "Topological Sort"
        BuildAdj["Build adjacency list<br/>from edges"]
        DFS["DFS traversal"]
        RevStack["Reverse stack<br/>for sort order"]
    end
    
    Start --> StepPlan
    StepPlan --> CheckTurn
    CheckTurn -->|Yes| FormQuery
    CheckTurn -->|No| GenPlan
    FormQuery --> RetrieveNarr
    RetrieveNarr --> RetrieveWeb
    RetrieveWeb --> Fusion
    Fusion --> GenPlan
    GenPlan --> GenDAG
    
    GenDAG --> ResetDAG
    ResetDAG --> SendPlan
    SendPlan --> ParseDAG
    ParseDAG --> TopoSort
    
    TopoSort --> BuildAdj
    BuildAdj --> DFS
    DFS --> RevStack
    RevStack --> Return
```

**Sources:** [gui_agents/s2/agents/manager.py:293-321](), [gui_agents/s2/agents/manager.py:100-223](), [gui_agents/s2/agents/manager.py:225-261](), [gui_agents/s2/agents/manager.py:263-291]()

The planning pipeline consists of three main stages executed sequentially by `get_action_queue()` [gui_agents/s2/agents/manager.py:293-321]():

1. **Step-by-Step Plan Generation**: Retrieves relevant knowledge (first turn only) and generates a natural language plan [gui_agents/s2/agents/manager.py:100-223]().
2. **DAG Translation**: Converts the natural language plan into a structured DAG with nodes and edges [gui_agents/s2/agents/manager.py:225-261]().
3. **Topological Sort**: Orders the DAG nodes into an executable sequence respecting dependencies [gui_agents/s2/agents/manager.py:263-291]().

---

## Knowledge Retrieval and Integration

### Retrieval System Architecture

```mermaid
graph TB
    subgraph "Knowledge Retrieval (turn_count == 0)"
        FormQuery["formulate_query()<br/>Create search query"]
        RetrieveNarr["retrieve_narrative_experience()<br/>Task-level memory"]
        RetrieveWeb["retrieve_knowledge()<br/>Web search"]
        Fusion["knowledge_fusion()<br/>Integrate sources"]
    end
    
    subgraph "Knowledge Sources"
        NarrMem["narrative_memory.json<br/>Task experiences"]
        WebSearch["Perplexica/LLM<br/>External knowledge"]
        Embeddings["embeddings.pkl<br/>Cosine similarity"]
    end
    
    subgraph "Integration Output"
        IntKnowledge["integrated_knowledge<br/>Added to instruction"]
        SysPrompt["generator_agent<br/>system_prompt update"]
    end
    
    FormQuery --> RetrieveNarr
    FormQuery --> RetrieveWeb
    RetrieveNarr --> NarrMem
    RetrieveNarr --> Embeddings
    RetrieveWeb --> WebSearch
    
    RetrieveNarr --> Fusion
    RetrieveWeb --> Fusion
    Fusion --> IntKnowledge
    IntKnowledge --> SysPrompt
```

**Sources:** [gui_agents/s2/agents/manager.py:122-170]()

| Retrieval Phase | Method | Purpose | Storage Location |
|-----------------|--------|---------|------------------|
| Query Formulation | `knowledge_base.formulate_query()` | Convert instruction to search query | `formulate_query.json` |
| Narrative Retrieval | `knowledge_base.retrieve_narrative_experience()` | Find similar completed tasks | `narrative_memory.json` |
| Web Search | `knowledge_base.retrieve_knowledge()` | Get external information | `{engine}_rag_knowledge.json` |
| Knowledge Fusion | `knowledge_base.knowledge_fusion()` | Integrate experience + web knowledge | In-memory |

**Sources:** [gui_agents/s2/agents/manager.py:124-158]()

Knowledge retrieval occurs only on the first planning turn (`turn_count == 0`) [gui_agents/s2/agents/manager.py:122-122]() to avoid redundant API calls. The system:

1. **Formulates** a search query from the instruction and current observation [gui_agents/s2/agents/manager.py:124-126]().
2. **Retrieves** the most similar task experience using embedding-based cosine similarity [gui_agents/s2/agents/manager.py:132-134]().
3. **Searches** for web knowledge if `search_engine` is provided (perplexica or LLM) [gui_agents/s2/agents/manager.py:141-146]().
4. **Fuses** the retrieved knowledge with task experience into integrated knowledge [gui_agents/s2/agents/manager.py:151-157]().
5. **Augments** the instruction with the integrated knowledge before plan generation [gui_agents/s2/agents/manager.py:163-170]().

---

## Step-by-Step Plan Generation

### Plan Generation Process

The `_generate_step_by_step_plan()` method generates natural language plans with context-aware messaging based on the current planning state.

**Planning Scenarios:**

| Scenario | Condition | Generator Message Content |
|----------|-----------|---------------------------|
| Initial Plan | No completed/remaining subtasks | "Please generate the initial plan for the task." [gui_agents/s2/agents/manager.py:186-188]() |
| Replan on Failure | `failed_subtask` provided | "The subtask {failed_subtask} cannot be completed. Please generate a new plan..." [gui_agents/s2/agents/manager.py:173-177]() |
| Replan on Completion | Completed + remaining subtasks exist | "Please revise the plan for the following trajectory..." with completed and future subtasks [gui_agents/s2/agents/manager.py:179-184]() |

**Sources:** [gui_agents/s2/agents/manager.py:172-188]()

### Message Construction

```mermaid
graph LR
    subgraph "Generator Message Components"
        Scenario["Scenario-specific<br/>message"]
        Screenshot["observation['screenshot']<br/>Visual context"]
        FormattedSubs["format_subtask_list()<br/>Completed/Remaining"]
    end
    
    subgraph "System Prompt Updates"
        InitPrompt["COMBINED_MANAGER_PROMPT"]
        TaskReplace["Replace TASK_DESCRIPTION<br/>with instruction"]
        KnowAug["+ integrated_knowledge<br/>(if available)"]
    end
    
    Scenario --> GenMessage["generator_agent.add_message()"]
    Screenshot --> GenMessage
    FormattedSubs --> Scenario
    
    InitPrompt --> TaskReplace
    TaskReplace --> KnowAug
    KnowAug --> SysPrompt["generator_agent.add_system_prompt()"]
```

**Sources:** [gui_agents/s2/agents/manager.py:110-206]()

The `generator_agent` receives:
- **System Prompt**: `COMBINED_MANAGER_PROMPT` with task instruction and knowledge inserted [gui_agents/s2/agents/manager.py:166-170]().
- **User Message**: Scenario-specific guidance with screenshot and formatted subtask lists [gui_agents/s2/agents/manager.py:190-202]().
- **Visual Context**: Screenshot from `observation["screenshot"]` for state awareness [gui_agents/s2/agents/manager.py:202-202]().

The LLM response is stored in `planner_history` [gui_agents/s2/agents/manager.py:206-206]() and token costs are calculated [gui_agents/s2/agents/manager.py:210-219]().

---

## DAG Generation and Translation

### DAG Structure

```mermaid
graph TB
    subgraph "DAG Components (gui_agents/s2/utils/common_utils.py)"
        Dag["Dag<br/>nodes: List[Node]<br/>edges: List[Tuple[Node, Node]]"]
        Node["Node<br/>name: str<br/>info: str"]
    end
    
    subgraph "Translation Process"
        Reset["dag_translator_agent.reset()"]
        SendMsg["Send: 'Instruction: {instruction}<br/>Plan: {plan}'"]
        GetResp["call_llm_safe()<br/>Get raw DAG string"]
        Parse["parse_dag(dag_raw)<br/>Convert to Dag object"]
    end
    
    subgraph "DAG Example Structure"
        N1["Node: 'Open Browser'<br/>info: 'Launch Chrome'"]
        N2["Node: 'Navigate'<br/>info: 'Go to URL'"]
        N3["Node: 'Search'<br/>info: 'Enter query'"]
        E1["Edge: Open → Navigate"]
        E2["Edge: Navigate → Search"]
    end
    
    Reset --> SendMsg
    SendMsg --> GetResp
    GetResp --> Parse
    Parse --> Dag
    
    Dag --> N1
    Dag --> N2
    Dag --> N3
    Dag -.contains.-> E1
    Dag -.contains.-> E2
```

**Sources:** [gui_agents/s2/agents/manager.py:225-261](), [gui_agents/s2/utils/common_utils.py]()

The `_generate_dag()` method:
1. **Resets** the `dag_translator_agent` to clear prior context [gui_agents/s2/agents/manager.py:234-234]().
2. **Sends** the instruction and natural language plan to the LLM [gui_agents/s2/agents/manager.py:236-241]().
3. **Receives** a raw DAG string representation from the LLM [gui_agents/s2/agents/manager.py:242-242]().
4. **Parses** the string into a structured `Dag` object using `parse_dag()` [gui_agents/s2/agents/manager.py:259-259]().

The `Dag` object contains:
- **nodes**: List of `Node` objects, each with `name` and `info` fields [gui_agents/s2/utils/common_utils.py:13-14]().
- **edges**: List of `(source_node, target_node)` tuples representing dependencies [gui_agents/s2/utils/common_utils.py:13-14]().

---

## Topological Sort Implementation

### DFS-Based Sorting Algorithm

```mermaid
graph TB
    subgraph "Topological Sort (_topological_sort)"
        Input["Input: Dag<br/>nodes + edges"]
        BuildAdj["Build adjacency list<br/>adj_list[u.name] → [v.name, ...]"]
        InitState["visited = {node.name: False}<br/>stack = []"]
        IterNodes["For each node in dag.nodes"]
        CheckVis{"visited[node.name]?"}
        CallDFS["dfs(node.name, visited, stack)"]
        RevStack["Reverse stack<br/>sorted_nodes"]
        Output["Output: List[Node]<br/>Topologically sorted"]
    end
    
    subgraph "DFS Function"
        MarkVis["visited[node_name] = True"]
        IterNeigh["For neighbor in adj_list[node_name]"]
        RecurDFS["Recursively call dfs(neighbor)"]
        AppendStack["stack.append(node_name)"]
    end
    
    Input --> BuildAdj
    BuildAdj --> InitState
    InitState --> IterNodes
    IterNodes --> CheckVis
    CheckVis -->|False| CallDFS
    CheckVis -->|True| IterNodes
    CallDFS --> RevStack
    RevStack --> Output
    
    CallDFS -.calls.-> MarkVis
    MarkVis --> IterNeigh
    IterNeigh --> RecurDFS
    RecurDFS --> AppendStack
```

**Sources:** [gui_agents/s2/agents/manager.py:263-291]()

The topological sort implementation uses depth-first search (DFS):

1. **Build Adjacency List**: Convert edges to `defaultdict(list)` mapping node names to neighbor names [gui_agents/s2/agents/manager.py:264-266]().
2. **Initialize State**: Create `visited` dictionary (all False) and empty `stack` [gui_agents/s2/agents/manager.py:268-269]().
3. **DFS Traversal**: For each unvisited node, perform DFS [gui_agents/s2/agents/manager.py:280-282]():
   - Mark current node as visited [gui_agents/s2/agents/manager.py:272-272]().
   - Recursively visit all unvisited neighbors [gui_agents/s2/agents/manager.py:273-275]().
   - Append node to stack after exploring all neighbors [gui_agents/s2/agents/manager.py:277-277]().
4. **Reverse Stack**: The stack in reverse order gives topological sort [gui_agents/s2/agents/manager.py:284-291]().

---

## Replanning Mechanisms

### Replanning Triggers

AgentS2 triggers replanning in three scenarios, managed by the `requires_replan` flag in the main loop:

| Trigger | `failed_subtask` | `completed_subtasks_list` | `remaining_subtasks_list` | Behavior |
|---------|------------------|---------------------------|---------------------------|----------|
| Initial | `None` | `[]` | `[]` | Generate fresh plan |
| Failure | Current failed subtask | Previously completed | Remaining from queue | Replan around failure |
| Completion | `None` | All completed including latest | Remaining from queue | Revise plan for remaining work |

**Sources:** [gui_agents/s2/agents/manager.py:172-188]()

The `format_subtask_list()` helper function formats `Node` lists into numbered bullet points for the LLM prompt, breaking `node.info` into individual sentences [gui_agents/s2/agents/manager.py:111-119]().

---

## Memory Summarization

### Summarization Methods

The Manager provides two summarization methods for lifelong learning:

### summarize_episode()

Summarizes subtask-level trajectories for episodic memory:
- **Input**: Subtask trajectory string containing action history.
- **Agent**: `episode_summarization_agent` with `SUBTASK_SUMMARIZATION_PROMPT` [gui_agents/s2/agents/manager.py:54-56]().
- **Output**: Concise subtask summary [gui_agents/s2/agents/manager.py:87-87]().

**Sources:** [gui_agents/s2/agents/manager.py:74-87]()

### summarize_narrative()

Summarizes task-level trajectories for narrative memory:
- **Input**: Complete task trajectory string.
- **Agent**: `narrative_summarization_agent` with `TASK_SUMMARIZATION_PROMPT` [gui_agents/s2/agents/manager.py:51-53]().
- **Output**: Task-level reflection and summary [gui_agents/s2/agents/manager.py:98-98]().

**Sources:** [gui_agents/s2/agents/manager.py:89-98]()

Both methods use `call_llm_safe()` for robust LLM invocation [gui_agents/s2/agents/manager.py:82-82](), [gui_agents/s2/agents/manager.py:96-96]().

---

## Configuration Parameters

### Manager Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `engine_params` | `Dict` | Required | LLM engine configuration (model, API key, etc.) |
| `grounding_agent` | `ACI` | Required | Agent-Computer Interface instance |
| `local_kb_path` | `str` | Required | Path to knowledge base directory |
| `embedding_engine` | `Engine` | Required | Engine for computing embeddings |
| `search_engine` | `Optional[str]` | `None` | Search engine type: `"perplexica"` or `"LLM"` |
| `multi_round` | `bool` | `False` | Enable multi-round planning |
| `platform` | `str` | System platform | Operating system identifier |

**Sources:** [gui_agents/s2/agents/manager.py:26-35]()

### Internal State Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `generator_agent` | `LMMAgent` | LLM agent for plan generation |
| `dag_translator_agent` | `LMMAgent` | LLM agent for DAG conversion |
| `narrative_summarization_agent` | `LMMAgent` | LLM agent for task summarization |
| `episode_summarization_agent` | `LMMAgent` | LLM agent for subtask summarization |
| `knowledge_base` | `KnowledgeBase` | Knowledge retrieval system |
| `planner_history` | `List[str]` | History of generated plans |
| `turn_count` | `int` | Number of planning turns executed |

**Sources:** [gui_agents/s2/agents/manager.py:43-72]()

---

## Token Cost Tracking

The Manager tracks token usage and estimated costs for plan generation and DAG translation:

**Plan Generation Costs:**
```python
input_tokens, output_tokens = calculate_tokens(self.generator_agent.messages)
cost = input_tokens * (0.0050 / 1000) + output_tokens * (0.0150 / 1000)
```
**Sources:** [gui_agents/s2/agents/manager.py:210-219]()

**DAG Translation Costs:**
```python
input_tokens, output_tokens = calculate_tokens(self.dag_translator_agent.messages)
cost = input_tokens * (0.0050 / 1000) + output_tokens * (0.0150 / 1000)
```
**Sources:** [gui_agents/s2/agents/manager.py:245-257]()

Both cost calculations assume specific GPT-4o pricing rates. These costs are included in the returned `planner_info` dictionary as `goal_plan_cost` and `dag_cost` [gui_agents/s2/agents/manager.py:317-318]().

---

# Page: Worker and Subtask Execution

# Worker and Subtask Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/agents/worker.py](gui_agents/s2/agents/worker.py)

</details>



This document describes the Worker component in AgentS2's hierarchical architecture and how it executes individual subtasks. The Worker is responsible for generating low-level actions to complete subtasks assigned by the Manager. For information about high-level planning and DAG generation, see [Manager and Planning System](6.2). For details on memory storage and retrieval mechanisms, see [Memory Systems and Knowledge Base](6.4).

## Overview

The Worker is AgentS2's execution engine that translates subtasks into concrete UI actions. It operates within a loop orchestrated by `AgentS2.predict()`, receiving subtask assignments from the Manager and generating grounded actions until the subtask completes or fails.

**Key Responsibilities:**
- Retrieve relevant episodic experience for the current subtask.
- Generate reflections on trajectory progress for self-correction.
- Produce action plans using LMM reasoning and observation analysis.
- Coordinate with the grounding agent to assign coordinates to natural language descriptions.
- Execute actions through the ACI (Agent-Computer Interface) layer.

Sources: [gui_agents/s2/agents/worker.py:23-57](), [gui_agents/s2/agents/agent_s.py:184-190]()

## Worker Architecture

The `Worker` class inherits from `BaseModule` and encapsulates the logic for single-subtask execution.

```mermaid
graph TB
    subgraph Worker["Worker Class (gui_agents/s2/agents/worker.py)"]
        direction TB
        
        Init["__init__()<br/>engine_params, grounding_agent,<br/>local_kb_path, embedding_engine"]
        
        subgraph Components["Internal Components"]
            GeneratorAgent["generator_agent<br/>(LMMAgent)"]
            ReflectionAgent["reflection_agent<br/>(LMMAgent)"]
            KB["knowledge_base<br/>(KnowledgeBase)"]
            GroundingAgent["grounding_agent<br/>(ACI)"]
        end
        
        subgraph State["State Variables"]
            TurnCount["turn_count: int"]
            WorkerHistory["worker_history: List"]
            Reflections["reflections: List"]
            Screenshots["screenshot_inputs: List"]
        end
        
        subgraph Methods["Core Methods"]
            GenerateAction["generate_next_action()<br/>Returns: executor_info, actions"]
            FlushMsg["flush_messages()<br/>Manages trajectory length"]
            CleanGen["clean_worker_generation_for_reflection()<br/>Formats for reflection"]
        end
    end
    
    Init --> Components
    Init --> State
    Components --> Methods
    State --> Methods
    
    subgraph External["External Dependencies"]
        EngineParams["engine_params<br/>Dict"]
        EmbeddingEngine["embedding_engine<br/>OpenAI/Gemini/Azure"]
        LocalKBPath["local_kb_path<br/>str"]
    end
    
    External --> Init
```

**Component Initialization:**

| Component | Type | Source | Purpose |
|-----------|------|--------|---------|
| `generator_agent` | `LMMAgent` | [gui_agents/s2/agents/worker.py:69]() | Generates action plans based on subtask and observations. |
| `reflection_agent` | `LMMAgent` | [gui_agents/s2/agents/worker.py:70]() | Produces reflections on trajectory for self-improvement. |
| `knowledge_base` | `KnowledgeBase` | [gui_agents/s2/agents/worker.py:74]() | Retrieves episodic experiences from similar subtasks. |
| `grounding_agent` | `ACI` | [gui_agents/s2/agents/worker.py:52]() | Assigns coordinates to action descriptions. |

The Worker is initialized with platform-specific procedural memory via `PROCEDURAL_MEMORY.construct_worker_procedural_memory()`, which includes action schemas and examples tailored to the operating system (Darwin, Linux, or Windows).

Sources: [gui_agents/s2/agents/worker.py:24-57](), [gui_agents/s2/agents/worker.py:59-87]()

## Subtask Execution Flow in AgentS2

The execution loop in `AgentS2` coordinates the interaction between the Manager (planning) and the Worker (execution).

```mermaid
sequenceDiagram
    participant AgentS2 as AgentS2 (agent_s.py)
    participant Manager as Manager (manager.py)
    participant Worker as Worker (worker.py)
    participant ACI as ACI (grounding.py)
    participant Env as DesktopEnv
    
    AgentS2->>AgentS2: Check requires_replan
    
    alt Replan Required
        AgentS2->>Manager: get_action_queue()
        Manager-->>AgentS2: planner_info, subtasks
    end
    
    AgentS2->>AgentS2: Check needs_next_subtask
    
    alt Next Subtask Needed
        AgentS2->>AgentS2: current_subtask = subtasks.pop(0)
    end
    
    AgentS2->>Worker: generate_next_action()<br/>(instruction, subtask, obs)
    
    Worker->>Worker: Retrieve episodic experience (t=0)
    Worker->>Worker: Generate reflection (t>0)
    Worker->>Worker: Generate action plan
    Worker->>ACI: assign_coordinates(plan, obs)
    ACI-->>Worker: Grounded coordinates
    
    Worker-->>AgentS2: executor_info, [exec_code]
    
    alt Action is DONE
        AgentS2->>AgentS2: Mark requires_replan = True
        AgentS2->>AgentS2: Add to completed_tasks
        AgentS2->>AgentS2: Reset executor state
        
        alt More Subtasks Remaining
            AgentS2->>AgentS2: should_send_action = False<br/>(continue loop)
        else All Subtasks Complete
            AgentS2->>Env: Send DONE action
        end
    else Action is FAIL
        AgentS2->>AgentS2: Mark requires_replan = True
        AgentS2->>AgentS2: Set failure_subtask
        AgentS2->>AgentS2: Reset executor state
        
        alt More Subtasks Remaining
            AgentS2->>AgentS2: should_send_action = False<br/>(continue loop)
        else No Subtasks
            AgentS2->>Env: Send FAIL action
        end
    else Normal Action
        AgentS2->>Env: Send exec_code
    end
```

**Loop Control Flow:**
1. **Replan Phase**: When `requires_replan=True`, the Manager generates a new subtask queue.
2. **Subtask Selection**: Pop the next subtask from the queue when `needs_next_subtask=True`.
3. **Worker Execution**: Call `Worker.generate_next_action()` with the current subtask and observation.
4. **Action Handling**: Process `DONE` or `FAIL` signals. If `DONE` is received for a subtask but the queue is not empty, the loop continues to the next subtask without sending an action to the environment.

Sources: [gui_agents/s2/agents/agent_s.py:210-337]()

## Episodic Memory Retrieval

On the first turn of a subtask (`turn_count == 0`), the Worker retrieves similar subtask experiences from episodic memory to guide its execution.

```mermaid
graph LR
    subgraph Retrieval["Episodic Memory Retrieval (worker.py:115)"]
        direction TB
        
        FormKey["Formulate subtask_query_key<br/>Task + Subtask + Subtask Info"]
        
        Retrieve["knowledge_base.retrieve_episodic_experience()<br/>(knowledge.py)"]
        
        Process["Process retrieved experience<br/>Replace IDs with descriptions"]
        
        Augment["Augment instruction<br/>with retrieved experience"]
        
        UpdateSys["Update generator_agent<br/>system prompt"]
    end
    
    FormKey --> Retrieve
    Retrieve --> Process
    Process --> Augment
    Augment --> UpdateSys
```

The subtask query key is constructed using the main task, current subtask name, and subtask instruction. The retrieved experience undergoes pattern replacement (e.g., replacing numeric IDs with `element_description`) to ensure the experience is generalized across different UI states.

Sources: [gui_agents/s2/agents/worker.py:115-155](), [gui_agents/s2/core/knowledge.py:141-168]()

## Reflection System

If `enable_reflection` is set to `True`, the Worker uses a separate `reflection_agent` to evaluate its progress.

**Reflection Logic:**
- **Turn 0**: The reflection agent is initialized with the subtask description and the initial screenshot.
- **Turn > 0**: The previous action (cleaned via `clean_worker_generation_for_reflection`) and the current screenshot are added to the reflection agent's history.
- **Generation**: The agent generates a reflection which is then prepended to the `generator_agent`'s next prompt.

```mermaid
graph TB
    subgraph ReflectionPipeline["Reflection Generation (worker.py:159)"]
        direction TB
        
        CheckTurn{"turn_count?"}
        
        InitRefl["Initialize reflection_agent<br/>Add system prompt + subtask info<br/>Add initial screenshot"]
        
        AddAction["Add previous action<br/>(cleaned via clean_worker_generation_for_reflection)"]
        
        AddScreen["Add current screenshot"]
        
        GenRefl["Generate reflection<br/>call_llm_safe(reflection_agent)"]
        
        UseRefl["Include in next generator_message"]
    end
    
    CheckTurn -->|"t=0"| InitRefl
    CheckTurn -->|"t>0"| AddAction
    
    AddAction --> AddScreen
    AddScreen --> GenRefl
    GenRefl --> UseRefl
```

Sources: [gui_agents/s2/agents/worker.py:159-190](), [gui_agents/s2/agents/worker.py:249-256]()

## Action Generation Pipeline

The `generate_next_action` method implements the following sequence:

1.  **Context Building**: Combines task description, future tasks, completed tasks, and reflections.
2.  **Observation Processing**: Encodes the current screenshot and accessibility tree (if provided).
3.  **LMM Call**: Invokes the `generator_agent` to produce a textual plan and action description.
4.  **Grounding**: The `grounding_agent.assign_coordinates` method translates descriptions like "Click the search button" into `agent.click(x, y)`.
5.  **Code Extraction**: Uses `extract_first_agent_function` and `sanitize_code` to isolate the executable Python command.
6.  **Evaluation**: The string command is converted to an executable object via `eval()`.

Sources: [gui_agents/s2/agents/worker.py:98-246]()

## Message Management

To maintain context window efficiency, the Worker implements a sliding window for conversation history.

- **Generator Agent**: Maintains a maximum of `2 * max_trajector_length + 1` messages (alternating user/assistant).
- **Reflection Agent**: Maintains a maximum of `max_trajector_length + 1` messages.
- **Default Length**: The trajectory length is capped at 8 turns.

When the threshold is exceeded, `flush_messages()` removes the oldest messages (excluding the system prompt at index 0).

Sources: [gui_agents/s2/agents/worker.py:87-96]()

---

# Page: Memory Systems and Knowledge Base

# Memory Systems and Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/agents/agent_s.py](gui_agents/s2/agents/agent_s.py)
- [gui_agents/s2/core/knowledge.py](gui_agents/s2/core/knowledge.py)
- [gui_agents/utils.py](gui_agents/utils.py)

</details>



## Purpose and Scope

This document describes the memory systems and knowledge base implementation in AgentS2, which enables lifelong learning through experience accumulation and retrieval. AgentS2 maintains a two-level memory hierarchy: **episodic memory** for subtask-level experiences and **narrative memory** for task-level experiences. Both memory types use embedding-based similarity search for retrieval and can be augmented with external knowledge sources.

For information about how the Manager and Worker use these memory systems during execution, see [6.2 Manager and Planning System]() and [6.3 Worker and Subtask Execution](). For details on the procedural memory (prompts), see [6.5 Procedural Memory and Prompts]().

## Two-Level Memory Architecture

AgentS2 implements a hierarchical memory system that captures experiences at two distinct granularities:

Title: Memory Hierarchy Data Flow
```mermaid
graph TB
    subgraph "Memory_Hierarchy"
        [Task_Execution]
        
        subgraph "Narrative_Memory"
            [NM_File] -- "narrative_memory.json<br/>Task-level experiences"
            [NMSum] -- "Task summarization<br/>via LLM"
        end
        
        subgraph "Episodic_Memory"
            [EM_File] -- "episodic_memory.json<br/>Subtask-level experiences"
            [EMSum] -- "Subtask summarization<br/>via LLM"
        end
        
        subgraph "Embedding_Index"
            [Emb_File] -- "embeddings.pkl<br/>Cached embeddings for retrieval"
        end
    end
    
    [Task_Execution] -->|"Full trajectory"| [NMSum]
    [NMSum] -->|"Store"| [NM_File]
    
    [Task_Execution] -->|"Subtask trajectory"| [EMSum]
    [EMSum] -->|"Store"| [EM_File]
    
    [NM_File] -->|"Keys indexed"| [Emb_File]
    [EM_File] -->|"Keys indexed"| [Emb_File]
    
    [Emb_File] -->|"Similarity search"| [Retrieval]
    [NM_File] -->|"Value lookup"| [Retrieval]
    [EM_File] -->|"Value lookup"| [Retrieval]
    
    [Retrieval] -->|"Manager: Task-level"| [NM_File]
    [Retrieval] -->|"Worker: Subtask-level"| [EM_File]
```

**Sources:** [gui_agents/s2/core/knowledge.py:1-421](), [gui_agents/s2/agents/agent_s.py:339-425]()

| Memory Type | Granularity | Stored In | Retrieved By | Purpose |
|-------------|-------------|-----------|--------------|---------|
| Narrative Memory | Task-level | `narrative_memory.json` | `Manager` | High-level planning guidance from similar tasks |
| Episodic Memory | Subtask-level | `episodic_memory.json` | `Worker` | Action-level guidance from similar subtasks |
| Embeddings | Both | `embeddings.pkl` | `KnowledgeBase` | Fast similarity-based retrieval |

**Sources:** [gui_agents/s2/core/knowledge.py:36-44](), [gui_agents/s2/agents/agent_s.py:339-425]()

## Knowledge Base Implementation

### Class Structure and Initialization

The `KnowledgeBase` class in [gui_agents/s2/core/knowledge.py:19-67]() centralizes all memory operations. It initializes several sub-agents for specific RAG tasks, such as `query_formulator`, `llm_search_agent`, and `knowledge_fusion_agent` [gui_agents/s2/core/knowledge.py:56-58]().

Title: KnowledgeBase Class Components
```mermaid
graph LR
    subgraph "KnowledgeBase_Initialization"
        [KB_Init] -- "KnowledgeBase.__init__"
        
        [KB_Init] --> [EmbEngine] -- "embedding_engine<br/>(OpenAI/Gemini/Azure)"
        [KB_Init] --> [Paths] -- "Memory file paths"
        [KB_Init] --> [Agents] -- "LLM agents"
        
        [Paths] --> [EPPath] -- "episodic_memory_path"
        [Paths] --> [NMPath] -- "narrative_memory_path"
        [Paths] --> [EmbPath] -- "embeddings_path"
        
        [Agents] --> [QueryForm] -- "query_formulator"
        [Agents] --> [LLMSearch] -- "llm_search_agent"
        [Agents] --> [KFusion] -- "knowledge_fusion_agent"
        [Agents] --> [NSum] -- "narrative_summarization_agent"
        [Agents] --> [ESum] -- "episode_summarization_agent"
    end
```

The `KnowledgeBase` is instantiated by both `Manager` and `Worker` with platform-specific paths [gui_agents/s2/agents/manager.py:58-66](), [gui_agents/s2/agents/worker.py:74-79]().

### Embedding Engine Configuration

AgentS2 supports three embedding providers, configured via `embedding_engine_type` and `embedding_engine_params` in `AgentS2.__init__` [gui_agents/s2/agents/agent_s.py:162-169]():

*   **OpenAI**: `OpenAIEmbeddingEngine` [gui_agents/s2/agents/agent_s.py:163]()
*   **Gemini**: `GeminiEmbeddingEngine` [gui_agents/s2/agents/agent_s.py:165]()
*   **Azure**: `AzureOpenAIEmbeddingEngine` [gui_agents/s2/agents/agent_s.py:167]()

**Sources:** [gui_agents/s2/agents/agent_s.py:162-169](), [gui_agents/s2/core/engine.py]()

## Episodic Memory (Subtask-Level)

### Storage Format and Content

Episodic memory stores summarized trajectories of individual subtasks. Each entry is keyed by a composite identifier containing task, subtask name, and subtask instruction [gui_agents/s2/core/knowledge.py:262-285]().

The trajectory includes:
- Initial plan for the subtask
- All intermediate actions and reflections
- Final outcome (completion or failure)

**Sources:** [gui_agents/s2/agents/agent_s.py:364-425](), [gui_agents/s2/core/knowledge.py:262-285]()

### Retrieval Mechanism

The `Worker` retrieves episodic memory at the start of each subtask [gui_agents/s2/agents/worker.py:115-146](). The retrieval process in `retrieve_episodic_experience` [gui_agents/s2/core/knowledge.py:198-233]() performs cosine similarity search between the current subtask query and stored entries.

Title: Episodic Retrieval Sequence
```mermaid
sequenceDiagram
    participant Worker
    participant KB as KnowledgeBase
    participant EmbEngine as EmbeddingEngine
    participant EM as episodic_memory.json
    participant Cache as embeddings.pkl
    
    Worker->>KB: retrieve_episodic_experience(subtask_query_key)
    KB->>Cache: load_embeddings()
    KB->>EmbEngine: get_embeddings(subtask_query_key)
    EmbEngine-->>KB: query_embedding
    
    KB->>EM: load_knowledge_base()
    EM-->>KB: all_episodic_entries
    
    loop For each entry
        KB->>Cache: Check if embedding exists
        alt Not cached
            KB->>EmbEngine: get_embeddings(entry_key)
            EmbEngine-->>KB: entry_embedding
            KB->>Cache: save embedding
        end
    end
    
    KB->>KB: cosine_similarity(query, all_entries)
    KB->>KB: Sort by similarity
    KB-->>Worker: (most_similar_key, experience_text)
```

**Sources:** [gui_agents/s2/agents/worker.py:115-146](), [gui_agents/s2/core/knowledge.py:198-233]()

## Narrative Memory (Task-Level)

### Storage Format and Content

Narrative memory stores high-level summaries of complete task executions. Each entry is keyed by the search query formulated from the task [gui_agents/s2/core/knowledge.py:287-310]().

**Sources:** [gui_agents/s2/agents/agent_s.py:339-362](), [gui_agents/s2/core/knowledge.py:287-310]()

### Retrieval Mechanism

The `Manager` retrieves narrative memory during the initial planning phase in `_generate_step_by_step_plan` [gui_agents/s2/agents/manager.py:100-170](). It uses `retrieve_narrative_experience` [gui_agents/s2/core/knowledge.py:161-196]() to find similar tasks.

Title: Narrative Retrieval Sequence
```mermaid
sequenceDiagram
    participant Manager
    participant KB as KnowledgeBase
    participant EmbEngine as EmbeddingEngine
    participant NM as narrative_memory.json
    participant Cache as embeddings.pkl
    
    Manager->>Manager: _generate_step_by_step_plan()
    
    alt turn_count == 0
        Manager->>KB: formulate_query(instruction, obs)
        KB->>KB: Query LLM to formulate search query
        KB-->>Manager: search_query
        
        Manager->>KB: retrieve_narrative_experience(instruction)
        KB->>Cache: load_embeddings()
        KB->>EmbEngine: get_embeddings(instruction)
        EmbEngine-->>KB: query_embedding
        
        KB->>NM: load_knowledge_base()
        NM-->>KB: all_narrative_entries
        
        KB->>KB: Compute/retrieve embeddings for all entries
        KB->>KB: cosine_similarity(query, entries)
        KB->>KB: Sort and select most similar
        
        KB-->>Manager: (similar_task, experience_text)
    end
```

**Sources:** [gui_agents/s2/agents/manager.py:100-170](), [gui_agents/s2/core/knowledge.py:161-196]()

## Knowledge Retrieval and Fusion

### External Knowledge Sources

AgentS2 can augment memory with external knowledge through two search engines: `llm` (internal knowledge) or `perplexica` (web search) [gui_agents/s2/core/knowledge.py:137-146]().

Title: External Knowledge Pipeline
```mermaid
graph LR
    subgraph "External_Knowledge_Pipeline"
        [Instr] -- "Task Instruction"
        
        [Instr] --> [FormQ] -- "KB.formulate_query()<br/>LLM generates search query"
        
        [FormQ] --> [SearchQ] -- "search_query"
        
        [SearchQ] --> [Engine] -- "search_engine"
        
        [Engine] -->|"'llm'"| [LLMSearch] -- "KB.llm_search_agent<br/>Query LLM's internal knowledge"
        
        [Engine] -->|"'perplexica'"| [Perp] -- "query_to_perplexica()<br/>Query Perplexica search API"
        
        [LLMSearch] --> [Cache1] -- "Cache in llm_rag_knowledge.json"
        [Perp] --> [Cache2] -- "Cache in perplexica_rag_knowledge.json"
        
        [Cache1] --> [Results] -- "search_results"
        [Cache2] --> [Results]
    end
```

**Sources:** [gui_agents/s2/core/knowledge.py:69-159](), [gui_agents/s2/utils/query_perplexica.py]()

### Knowledge Fusion

When both web knowledge and narrative experience are available, the `knowledge_fusion_agent` integrates them into a single list of insights [gui_agents/s2/core/knowledge.py:235-260]().

**Sources:** [gui_agents/s2/core/knowledge.py:235-260](), [gui_agents/s2/agents/manager.py:141-164]()

## Embedding-Based Similarity Search

### Embedding Generation and Caching

The system uses `load_embeddings` and `save_embeddings` from [gui_agents/s2/utils/common_utils.py]() to maintain a persistent cache of vectors in `embeddings.pkl` [gui_agents/s2/core/knowledge.py:42-44]().

Title: Embedding Cache Logic
```mermaid
graph TB
    subgraph "Embedding_Management"
        [Query] -- "Text query"
        
        [Query] --> [Load] -- "load_embeddings(embeddings.pkl)"
        
        [Load] --> [Cache] -- "embeddings<br/>(dict: text -> vector)"
        
        [Cache] --> [Check] -- "Embedding<br/>exists?"
        
        [Check] -->|"Yes"| [Return] -- "Return cached<br/>embedding"
        
        [Check] -->|"No"| [Generate] -- "embedding_engine.get_embeddings(text)"
        
        [Generate] --> [Vector] -- "768-dim numpy array"
        
        [Vector] --> [Save] -- "save_embeddings(embeddings.pkl)<br/>Add to cache"
        
        [Save] --> [Return]
    end
```

**Sources:** [gui_agents/s2/core/knowledge.py:168-187](), [gui_agents/s2/core/knowledge.py:205-223](), [gui_agents/s2/utils/common_utils.py]()

## Memory Update Flow

Memories are updated through two primary methods in `AgentS2`: `update_narrative_memory` [gui_agents/s2/agents/agent_s.py:339-362]() and `update_episodic_memory` [gui_agents/s2/agents/agent_s.py:364-425]().

Title: Summarization and Storage Flow
```mermaid
graph LR
    subgraph "Memory_Persistence_Flow"
        [SubComp] -- "Subtask completed"
        [TaskComp] -- "Task completed"
        
        [SubComp] --> [BuildKey1] -- "Build subtask_key<br/>from trajectory header"
        
        [BuildKey1] --> [CheckE] -- "Key in<br/>episodic_memory.json?"
        
        [CheckE] -->|"No"| [SumE] -- "Summarize subtask trajectory"
        [CheckE] -->|"Yes"| [Skip1] -- "Skip (already stored)"
        
        [SumE] --> [WriteE] -- "Write to episodic_memory.json"
        
        [TaskComp] --> [UseQuery] -- "Use search_query as key"
        
        [UseQuery] --> [CheckN] -- "Key in<br/>narrative_memory.json?"
        
        [CheckN] -->|"No"| [SumN] -- "Summarize task trajectory"
        [CheckN] -->|"Yes"| [Skip2] -- "Skip (already stored)"
        
        [SumN] --> [WriteN] -- "Write to narrative_memory.json"
    end
```

**Sources:** [gui_agents/s2/core/knowledge.py:262-310](), [gui_agents/s2/agents/agent_s.py:339-425]()

---

# Page: Procedural Memory and Prompts

# Procedural Memory and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/memory/procedural_memory.py](gui_agents/s2/memory/procedural_memory.py)

</details>



This document describes the procedural memory and prompt template system used by Agent-S components. Procedural memory in Agent-S refers to the structured prompt templates that define how agents reason, act, and communicate. These templates encode task-specific guidelines, action APIs, and reasoning patterns that guide agent behavior across different versions of the system (S2 and S3).

For information about how these prompts are used during execution, see the Worker and Reflection System ([gui_agents/s3/agents/worker.py:1-432]()), CodeAgent ([gui_agents/s3/agents/code_agent.py:1-176]()), and Behavior Best-of-N ([gui_agents/s3/bbon/bbon.py:1-244]()) pages.

## Procedural Memory Architecture

The procedural memory system is implemented as a centralized class `PROCEDURAL_MEMORY` that stores static prompt templates as class attributes and methods. These templates are used by various agent components to construct their system prompts and guide LLM behavior.

### AgentS2 vs AgentS3 Memory
The `PROCEDURAL_MEMORY` class contains templates for both the hierarchical S2 architecture (Manager/Worker) and the consolidated S3 architecture.

```mermaid
graph TB
    subgraph "Procedural Memory System [gui_agents/s2/memory/procedural_memory.py]"
        PM["PROCEDURAL_MEMORY<br/>Class"]
        
        S2_Manager["COMBINED_MANAGER_PROMPT"]
        S2_Worker["construct_worker_procedural_memory()"]
        S2_Reflection["REFLECTION_ON_TRAJECTORY"]
        S2_DAG["DAG_TRANSLATOR_PROMPT"]
        S2_RAG["RAG_AGENT"]
        
        S3_Worker["construct_simple_worker_<br/>procedural_memory()"]
        S3_Code["CODE_AGENT_PROMPT"]
        S3_Narrator["BEHAVIOR_NARRATOR_<br/>SYSTEM_PROMPT"]
    end
    
    subgraph "AgentS2 Components"
        ManagerS2["Manager Agent"]
        WorkerS2["Worker Agent"]
        DAGTrans["DAG Translator"]
    end
    
    subgraph "AgentS3 Components"
        WorkerS3["Worker Agent"]
        CodeAgent["CodeAgent"]
        Narrator["BehaviorNarrator"]
    end
    
    S2_Manager --> ManagerS2
    S2_Worker --> WorkerS2
    S2_DAG --> DAGTrans
    
    S3_Worker --> WorkerS3
    S3_Code --> CodeAgent
    S3_Narrator --> Narrator
```

**Sources:** [gui_agents/s2/memory/procedural_memory.py:5-104](), [gui_agents/s3/memory/procedural_memory.py:5-396]()

## AgentS2 Prompt Catalog

The S2 system relies on a hierarchical structure where a Manager plans and a Worker executes subtasks.

| Template Name | Purpose | Used By | Line Reference |
|---------------|---------|---------|----------------|
| `construct_worker_procedural_memory()` | Worker agent prompt including API methods and subtask context | AgentS2 Worker | [gui_agents/s2/memory/procedural_memory.py:8-62]() |
| `COMBINED_MANAGER_PROMPT` | High-level planning and re-planning | AgentS2 Manager | [gui_agents/s2/memory/procedural_memory.py:65-89]() |
| `DAG_TRANSLATOR_PROMPT` | Translates natural language plans into JSON DAGs | Manager (DAG Module) | [gui_agents/s2/memory/procedural_memory.py:111-133]() |
| `RAG_AGENT` | Information retrieval for specific OS domains | Knowledge Base | [gui_agents/s2/memory/procedural_memory.py:92-101]() |

### AgentS2 Worker Prompt Construction
The `construct_worker_procedural_memory` method dynamically generates the system prompt for the S2 Worker. It includes:
1.  **Subtask Context**: Explicitly lists `DONE_TASKS` and `FUTURE_TASKS` to prevent the worker from overstepping its current assignment [gui_agents/s2/memory/procedural_memory.py:10-12]().
2.  **Dynamic API Injection**: Iterates through the `agent_class` and appends all methods marked with `is_agent_action` [gui_agents/s2/memory/procedural_memory.py:20-31]().
3.  **Strict Formatting**: Enforces a four-part response: Previous action verification, Screenshot Analysis, Next Action (NL), and Grounded Action (Python code) [gui_agents/s2/memory/procedural_memory.py:34-48]().

**Sources:** [gui_agents/s2/memory/procedural_memory.py:8-62]()

## AgentS3 Prompt Catalog

The S3 system uses a more specialized set of prompts for code execution and visual evaluation.

| Template Name | Purpose | Used By | Line Reference |
|---------------|---------|---------|----------------|
| `construct_simple_worker_procedural_memory()` | Main worker agent prompt with CodeAgent delegation logic | AgentS3 Worker | [gui_agents/s3/memory/procedural_memory.py:15-123]() |
| `CODE_AGENT_PROMPT` | Detailed instructions for Python/Bash code execution | CodeAgent | [gui_agents/s3/memory/procedural_memory.py:168-285]() |
| `BEHAVIOR_NARRATOR_SYSTEM_PROMPT` | Analyzing before/after screenshots for fact extraction | BehaviorNarrator | [gui_agents/s3/memory/procedural_memory.py:311-340]() |
| `VLM_EVALUATOR_PROMPT_COMPARATIVE_BASELINE` | Comparing multiple trajectories to find the best result | ComparativeJudge | [gui_agents/s3/memory/procedural_memory.py:342-395]() |

**Sources:** [gui_agents/s3/memory/procedural_memory.py:5-396]()

## Code Agent Prompts (S3)

The code execution system uses two distinct prompts for execution and summarization.

### CODE_AGENT_PROMPT Structure
The prompt emphasizes several critical sections (all prefixed with "CRITICAL:"):

| Guideline | Purpose | Line Reference |
|-----------|---------|----------------|
| **Incremental Step-by-Step** | Break complex tasks into self-contained steps, each with focused code | [gui_agents/s3/memory/procedural_memory.py:179-190]() |
| **Data Format** | Store proper data types, not formatted strings; limit validation ranges | [gui_agents/s3/memory/procedural_memory.py:191-198]() |
| **File Modification Strategy** | Modify existing open files in-place, not create new files | [gui_agents/s3/memory/procedural_memory.py:199-209]() |
| **Thorough Inspection** | Always inspect file contents and data types before/after modifications | [gui_agents/s3/memory/procedural_memory.py:210-217]() |
| **Preserve Document Structure** | Maintain headers, formatting, and visual presentation | [gui_agents/s3/memory/procedural_memory.py:222-230]() |
| **Final Step Requirement** | Print modified file contents before completion | [gui_agents/s3/memory/procedural_memory.py:231-239]() |

**Sources:** [gui_agents/s3/memory/procedural_memory.py:168-285]()

## Behavior Evaluation Prompts (bBoN)

The bBoN (Behavior Best-of-N) system uses prompts for trajectory evaluation.

### BEHAVIOR_NARRATOR_SYSTEM_PROMPT
This prompt [gui_agents/s3/memory/procedural_memory.py:311-340]() guides the narrator in generating fact captions from before/after screenshots. It instructs the narrator to recognize visual markers:
- **Red circle labeled "Click"**: Click action location.
- **Blue circle labeled "MoveTo"**: Mouse movement without clicking.
- **Green circle labeled "DragTo" with green line**: Drag operation endpoint and path.

### VLM_EVALUATOR_PROMPT_COMPARATIVE_BASELINE
This prompt [gui_agents/s3/memory/procedural_memory.py:342-395]() enables comparative evaluation. It mandates that the judge:
- Explicitly list EACH AND EVERY guideline.
- Verify whether met, partially met, or not met for ALL trajectories.
- Cite fact captions for accurate changes (not assumptions).
- Enclose reasoning in `<thoughts>` tags and answer in `<answer>` tags [gui_agents/s3/memory/procedural_memory.py:370-385]().

**Sources:** [gui_agents/s3/memory/procedural_memory.py:311-395](), [gui_agents/s3/bbon/behavior_narrator.py:19-273](), [gui_agents/s3/bbon/comparative_judge.py:62-149]()

## Formatting Feedback Prompt

The `FORMATTING_FEEDBACK_PROMPT` [gui_agents/s3/memory/procedural_memory.py:7-12]() provides a template for instructing agents to fix formatting errors:

```python
FORMATTING_FEEDBACK_PROMPT = textwrap.dedent(
    """
Your previous response was not formatted correctly. You must respond again to replace your previous response. Do not make reference to this message while fixing the response. Please address the following issues below to improve the previous response:
FORMATTING_FEEDBACK
"""
)
```

This is used across components when agent outputs fail to match expected formats (e.g., missing code blocks).

**Sources:** [gui_agents/s3/memory/procedural_memory.py:7-12]()

---

# Page: CLI and Evaluation Framework

# CLI and Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/cli_app.py](gui_agents/s2/cli_app.py)
- [osworld_setup/s2/run.py](osworld_setup/s2/run.py)

</details>



This document describes the command-line interface and evaluation infrastructure specifically for AgentS2. It covers the local CLI application for interactive testing (`cli_app.py`), the agent execution loop (`run_agent`), signal-based debugging features, and integration with the OSWorld benchmark environment.

For general Agent-S3 CLI usage, see [Command-Line Interface](#5.1). For comprehensive evaluation framework documentation including WindowsAgentArena and parallel execution, see [Evaluation Frameworks](#9).

## Overview

AgentS2 provides two primary interfaces for execution:

1.  **Local CLI Application** (`cli_app.py`): Interactive command-line tool for running AgentS2 on the user's desktop with real-time debugging and permission controls. [gui_agents/s2/cli_app.py:1-383]()
2.  **OSWorld Evaluation Script** (`run.py`): Batch evaluation infrastructure for benchmarking AgentS2 against the OSWorld dataset using virtualized environments. [osworld_setup/s2/run.py:1-408]()

Both interfaces share the same core agent architecture but differ in their execution context, observation handling, and result management.

---

## CLI Application Architecture

The AgentS2 CLI application provides an interactive interface for running the agent on the local desktop. The architecture integrates signal handling, permission dialogs, and a continuous agent loop.

### CLI System and Code Entity Mapping

The following diagram bridges the logical CLI components to their implementation in the codebase.

```mermaid
graph TB
    subgraph "Entry Point"
        Main["main()<br/>gui_agents/s2/cli_app.py:229-382"]
        ArgParser["argparse.ArgumentParser<br/>gui_agents/s2/cli_app.py:230-313"]
    end
    
    subgraph "Agent Initialization"
        EngineParams["engine_params dict<br/>gui_agents/s2/cli_app.py:321-326"]
        GroundingParams["engine_params_for_grounding dict<br/>gui_agents/s2/cli_app.py:328-348"]
        OSACI["OSWorldACI<br/>gui_agents/s2/cli_app.py:350-356"]
        AgentS2["AgentS2<br/>gui_agents/s2/cli_app.py:358-366"]
    end
    
    subgraph "Execution Loop"
        QueryInput["input('Query: ')<br/>gui_agents/s2/cli_app.py:369"]
        RunAgent["run_agent()<br/>gui_agents/s2/cli_app.py:154-227"]
        AgentReset["agent.reset()<br/>gui_agents/s2/cli_app.py:371"]
    end
    
    subgraph "Agent Loop Components"
        Screenshot["pyautogui.screenshot()<br/>gui_agents/s2/cli_app.py:165"]
        Scale["scale_screen_dimensions()<br/>gui_agents/s2/cli_app.py:147-151"]
        Predict["agent.predict()<br/>gui_agents/s2/cli_app.py:184"]
        Execute["exec(code[0])<br/>gui_agents/s2/cli_app.py:216"]
        UpdateMemory["agent.update_narrative_memory()<br/>agent.update_episodic_memory()"]
    end
    
    subgraph "Signal Handling"
        SignalHandler["signal_handler()<br/>gui_agents/s2/cli_app.py:48-83"]
        GetChar["get_char()<br/>gui_agents/s2/cli_app.py:23-45"]
        PausedFlag["global paused flag<br/>gui_agents/s2/cli_app.py:20"]
    end
    
    Main --> ArgParser
    ArgParser --> EngineParams
    ArgParser --> GroundingParams
    EngineParams --> OSACI
    GroundingParams --> OSACI
    OSACI --> AgentS2
    EngineParams --> AgentS2
    
    Main --> QueryInput
    QueryInput --> AgentReset
    AgentReset --> RunAgent
    
    RunAgent --> Screenshot
    Screenshot --> Scale
    Scale --> Predict
    Predict --> Execute
    Execute --> UpdateMemory
    
    SignalHandler -.monitors.-> PausedFlag
    GetChar -.handles input.-> SignalHandler
    PausedFlag -.pauses.-> RunAgent
```

**Sources:** [gui_agents/s2/cli_app.py:1-383]()

---

## Command Line Arguments

The CLI application accepts configuration parameters for both the generation model and grounding model.

### Generation Model Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--provider` | str | `"anthropic"` | LLM provider (openai, anthropic, etc.) |
| `--model` | str | `"claude-3-7-sonnet-20250219"` | Generation model identifier |
| `--model_url` | str | `""` | Custom API endpoint URL |
| `--model_api_key` | str | `""` | API key for generation model |

### Grounding Model Configuration

The CLI supports two grounding model configurations:

**Option 1: API-based grounding model**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--grounding_model_provider` | str | `"anthropic"` | Grounding model provider |
| `--grounding_model` | str | `"claude-3-7-sonnet-20250219"` | Grounding model identifier |
| `--grounding_model_resize_width` | int | `1366` | Screenshot resize width for grounding |
| `--grounding_model_resize_height` | int | `None` | Screenshot resize height (auto if None) |

**Option 2: Self-hosted endpoint**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--endpoint_provider` | str | `""` | Endpoint provider (e.g., "huggingface") |
| `--endpoint_url` | str | `""` | Grounding model endpoint URL |
| `--endpoint_api_key` | str | `""` | API key for endpoint |

### Memory Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--embedding_engine_type` | str | `"openai"` | Embedding engine for knowledge base |

**Sources:** [gui_agents/s2/cli_app.py:230-313]()

---

## Interactive Agent Loop

The `run_agent` function implements the core execution loop for AgentS2 in the CLI application. It orchestrates screenshot capture, agent prediction, action execution, and memory updates.

```mermaid
graph TB
    Start["run_agent(agent, instruction, scaled_width, scaled_height)<br/>gui_agents/s2/cli_app.py:154"]
    
    subgraph "Step Loop (max 15 steps)"
        CheckPause1["while paused: time.sleep(0.1)<br/>gui_agents/s2/cli_app.py:161-162"]
        CaptureScreen["pyautogui.screenshot()<br/>gui_agents/s2/cli_app.py:165"]
        ResizeScreen["screenshot.resize((scaled_width, scaled_height))<br/>gui_agents/s2/cli_app.py:166"]
        ToBytes["buffered.getvalue()<br/>obs['screenshot'] = bytes<br/>gui_agents/s2/cli_app.py:173-175"]
        
        CheckPause2["while paused: time.sleep(0.1)<br/>gui_agents/s2/cli_app.py:178-179"]
        AgentPredict["agent.predict(instruction, observation)<br/>gui_agents/s2/cli_app.py:184<br/>Returns: (info, code)"]
        
        CheckDone{"'done' or 'fail'<br/>in code?<br/>gui_agents/s2/cli_app.py:186"}
        ShowDialog["Platform-specific dialog<br/>gui_agents/s2/cli_app.py:187-194"]
        UpdateNarrative["agent.update_narrative_memory(traj)<br/>gui_agents/s2/cli_app.py:196"]
        
        CheckNext{"'next' in code?<br/>gui_agents/s2/cli_app.py:199"}
        Continue1["continue"]
        
        CheckWait{"'wait' in code?<br/>gui_agents/s2/cli_app.py:202"}
        Sleep["time.sleep(5)<br/>gui_agents/s2/cli_app.py:204"]
        Continue2["continue"]
        
        CheckPause3["while paused: time.sleep(0.1)<br/>gui_agents/s2/cli_app.py:212-213"]
        ExecCode["exec(code[0])<br/>gui_agents/s2/cli_app.py:216"]
        
        BuildTraj["traj += reflection + plan<br/>gui_agents/s2/cli_app.py:220-226"]
        UpdateEpisodic["agent.update_episodic_memory(info, subtask_traj)<br/>gui_agents/s2/cli_app.py:226"]
    end
    
    End["Return"]
    
    Start --> CheckPause1
    CheckPause1 --> CaptureScreen
    CaptureScreen --> ResizeScreen
    ResizeScreen --> ToBytes
    ToBytes --> CheckPause2
    CheckPause2 --> AgentPredict
    
    AgentPredict --> CheckDone
    CheckDone -->|Yes| ShowDialog
    ShowDialog --> UpdateNarrative
    UpdateNarrative --> End
    
    CheckDone -->|No| CheckNext
    CheckNext -->|Yes| Continue1
    Continue1 --> CheckPause1
    
    CheckNext -->|No| CheckWait
    CheckWait -->|Yes| Sleep
    Sleep --> Continue2
    Continue2 --> CheckPause1
    
    CheckWait -->|No| CheckPause3
    CheckPause3 --> ExecCode
    ExecCode --> BuildTraj
    BuildTraj --> UpdateEpisodic
    UpdateEpisodic --> CheckPause1
```

**Sources:** [gui_agents/s2/cli_app.py:154-227]()

### Screenshot Scaling

The CLI application scales screenshots to ensure they fit within model context limits while preserving aspect ratio:

```python
screen_width, screen_height = pyautogui.size()
scaled_width, scaled_height = scale_screen_dimensions(
    screen_width, screen_height, max_dim_size=2400
)
```

The `scale_screen_dimensions` function [gui_agents/s2/cli_app.py:147-151]() ensures that neither dimension exceeds 2400 pixels while maintaining the original aspect ratio.

**Sources:** [gui_agents/s2/cli_app.py:147-151](), [gui_agents/s2/cli_app.py:315-318]()

### Trajectory and Memory Management

The agent loop maintains two types of trajectory information:

1.  **Task-level trajectory (`traj`)**: Accumulates reflection and planning information across all steps. [gui_agents/s2/cli_app.py:157]()
2.  **Subtask-level trajectory (`subtask_traj`)**: Tracks individual subtask executions for episodic memory. [gui_agents/s2/cli_app.py:158]()

After each action execution, the loop updates both trajectories:

```python
traj += "\n\nReflection:\n" + str(info["reflection"]) + \
        "\n\n----------------------\n\nPlan:\n" + info["executor_plan"]
subtask_traj = agent.update_episodic_memory(info, subtask_traj)
```

At task completion, the full trajectory is stored in narrative memory [gui_agents/s2/cli_app.py:196]().

**Sources:** [gui_agents/s2/cli_app.py:157-158](), [gui_agents/s2/cli_app.py:220-226]()

---

## Signal Handling and Debugging

The CLI application implements a sophisticated pause/resume mechanism using Unix signals, allowing users to interrupt agent execution for inspection without terminating the process.

### Signal Handler State Machine

```mermaid
stateDiagram-v2
    [*] --> Running: Agent starts
    
    Running --> PausePrompt: Ctrl+C (SIGINT)
    
    PausePrompt --> WaitingForInput: Display options
    
    WaitingForInput --> WaitingForInput: Unknown key
    WaitingForInput --> Running: Esc key (ord=27)
    WaitingForInput --> Terminated: Ctrl+C again (ord=3)
    
    Running --> Running: Normal execution
    Running --> [*]: Task completes
    
    note right of PausePrompt
        Display:
        • Press Ctrl+C again to quit
        • Press Esc to resume
    end note
    
    note right of WaitingForInput
        get_char() implementation:
        • termios/tty (Unix) [gui_agents/s2/cli_app.py:27-38]
        • msvcrt (Windows) [gui_agents/s2/cli_app.py:41-43]
    end note
```

### Signal Handler Implementation

The signal handler [gui_agents/s2/cli_app.py:48-83]() intercepts `SIGINT` (Ctrl+C) and sets a global `paused` flag:

```python
signal.signal(signal.SIGINT, signal_handler)
```

When triggered, the handler displays an options prompt and enters a tight loop waiting for user input via `get_char()` [gui_agents/s2/cli_app.py:23-45]().

### Platform-Specific Input Handling

The `get_char()` function provides non-blocking character input across platforms:

*   **Unix (macOS, Linux)**: Uses `termios` and `tty` to set raw mode. [gui_agents/s2/cli_app.py:27-38]()
*   **Windows**: Uses `msvcrt.getch()` for single character input. [gui_agents/s2/cli_app.py:41-43]()
*   **Fallback**: Uses standard `input()` for non-terminal environments. [gui_agents/s2/cli_app.py:45]()

**Sources:** [gui_agents/s2/cli_app.py:23-45](), [gui_agents/s2/cli_app.py:48-87]()

### Pause Points in Agent Loop

The `run_agent` function checks the `paused` flag at three critical points:

1.  **Before screenshot capture** [gui_agents/s2/cli_app.py:161-162]()
2.  **Before agent prediction** [gui_agents/s2/cli_app.py:178-179]()
3.  **Before action execution** [gui_agents/s2/cli_app.py:212-213]()

This ensures the agent can be paused at any stage without data corruption.

**Sources:** [gui_agents/s2/cli_app.py:161-162](), [gui_agents/s2/cli_app.py:178-179](), [gui_agents/s2/cli_app.py:212-213]()

---

## Permission Dialog System

The CLI application includes platform-specific permission dialogs for action confirmation.

### Dialog Implementation

The `show_permission_dialog()` function [gui_agents/s2/cli_app.py:132-144]() uses native dialog systems:

| Platform | Command | Return Value |
|----------|---------|--------------|
| macOS | `osascript -e 'display dialog ...'` | 0 if approved |
| Linux | `zenity --question --title="..."` | 0 if approved |
| Windows | Not implemented | False |

**Sources:** [gui_agents/s2/cli_app.py:132-144]()

---

## OSWorld Evaluation Integration

The OSWorld evaluation script [osworld_setup/s2/run.py]() provides batch execution capabilities for benchmarking AgentS2 against the OSWorld dataset.

### Evaluation Workflow Mapping

```mermaid
graph TB
    subgraph "Initialization"
        Config["config()<br/>osworld_setup/s2/run.py:64-157"]
        LoadMeta["Load test_all.json<br/>osworld_setup/s2/run.py:382-383"]
        CreateAgent["Create AgentS2 + OSWorldACI<br/>osworld_setup/s2/run.py:216-236"]
        CreateEnv["Create DesktopEnv<br/>osworld_setup/s2/run.py:238-245"]
    end
    
    subgraph "Example Selection"
        GetUnfinished["get_unfinished()<br/>osworld_setup/s2/run.py:305-339"]
        FilterDomain["Filter by --domain<br/>osworld_setup/s2/run.py:385-386"]
    end
    
    subgraph "Execution Loop"
        DomainLoop["for domain in test_all_meta<br/>osworld_setup/s2/run.py:247"]
        ExampleLoop["for example_id in domain<br/>osworld_setup/s2/run.py:248"]
        RunSingle["lib_run_single.run_single_example()<br/>osworld_setup/s2/run.py:278-287"]
    end
    
    subgraph "lib_run_single"
        ResetEnv["env.reset(config)<br/>Sets up VM state"]
        StepLoop["for step in range(max_steps)<br/>Agent observation loop"]
        Evaluate["Evaluate result<br/>Save result.txt"]
    end
    
    Config --> LoadMeta
    LoadMeta --> CreateAgent
    CreateAgent --> CreateEnv
    
    LoadMeta --> GetUnfinished
    GetUnfinished --> FilterDomain
    
    FilterDomain --> DomainLoop
    DomainLoop --> ExampleLoop
    ExampleLoop --> RunSingle
    
    RunSingle --> Evaluate
```

**Sources:** [osworld_setup/s2/run.py:1-408]()

### Agent Initialization for Evaluation

The evaluation script constructs AgentS2 with specific parameters for the OSWorld benchmark:

```python
grounding_agent = OSWorldACI(
    platform="linux",
    engine_params_for_generation=engine_params,
    engine_params_for_grounding=engine_params_for_grounding,
    width=args.screen_width,
    height=args.screen_height,
)

agent = AgentS2(
    engine_params,
    grounding_agent,
    platform="linux",
    action_space="pyautogui",
    observation_type="mixed",
    search_engine="Perplexica",
    memory_root_path=os.getcwd(),
    memory_folder_name=args.kb_name,
    kb_release_tag="v0.2.2",
    embedding_engine_type="openai",
)
```

**Sources:** [osworld_setup/s2/run.py:216-236]()

### DesktopEnv Integration

The evaluation script creates a `DesktopEnv` instance that manages the virtualized desktop environment:

```python
env = DesktopEnv(
    path_to_vm=args.path_to_vm,
    action_space=agent.action_space,
    screen_size=(args.screen_width, args.screen_height),
    headless=args.headless,
    require_a11y_tree=args.observation_type in ["a11y_tree", "screenshot_a11y_tree", "som"],
)
```

**Sources:** [osworld_setup/s2/run.py:238-245]()

---

## Result Management

The evaluation framework tracks execution results and supports resumption of interrupted runs.

### Resumption Logic

The `get_unfinished()` function [osworld_setup/s2/run.py:305-339]() identifies incomplete evaluations by:

1.  Scanning the result directory for existing examples.
2.  Checking for presence of `result.txt` in each example directory. [osworld_setup/s2/run.py:323]()
3.  Removing examples with missing `result.txt` from the total task list.
4.  Cleaning up partial results (removing incomplete example directories). [osworld_setup/s2/run.py:330-333]()

**Sources:** [osworld_setup/s2/run.py:305-339]()

### Result Aggregation

The `get_result()` function [osworld_setup/s2/run.py:342-374]() computes aggregate metrics by collecting all `result.txt` files and parsing the success scores.

**Sources:** [osworld_setup/s2/run.py:342-374](), [osworld_setup/s2/run.py:302]()

---

## Logging Configuration

Both CLI and evaluation scripts use consistent logging configuration with multiple handlers for different verbosity levels.

### Log File Structure

| Log File | Level | Purpose |
|----------|-------|---------|
| `normal-{timestamp}.log` | INFO | High-level execution flow |
| `debug-{timestamp}.log` | DEBUG | Detailed debugging information |
| `sdebug-{timestamp}.log` | DEBUG | Desktop environment specific logs |

The logger configuration [gui_agents/s2/cli_app.py:89-127](), [osworld_setup/s2/run.py:22-59]() includes file handlers with color-coded formatters and stdout monitoring.

**Sources:** [gui_agents/s2/cli_app.py:89-127](), [osworld_setup/s2/run.py:22-59]()

---

# Page: AgentS2.5 System

# AgentS2.5 System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s1/cli_app.py](gui_agents/s1/cli_app.py)
- [gui_agents/s2_5/agents/agent_s.py](gui_agents/s2_5/agents/agent_s.py)
- [gui_agents/s2_5/cli_app.py](gui_agents/s2_5/cli_app.py)
- [gui_agents/s2_5/core/engine.py](gui_agents/s2_5/core/engine.py)
- [gui_agents/s2_5/core/mllm.py](gui_agents/s2_5/core/mllm.py)
- [gui_agents/s2_5/utils/common_utils.py](gui_agents/s2_5/utils/common_utils.py)

</details>



## Purpose and Scope

This document describes **AgentS2.5**, a streamlined version of the Agent-S framework optimized for performance on the OSWorld benchmark. It replaces the hierarchical Manager-Worker architecture found in AgentS2 with a flat, single-agent design. AgentS2.5 achieved state-of-the-art results on OSWorld-Verified by reducing architectural complexity and inference overhead.

For details on the hierarchical architecture, see [AgentS2 System (Hierarchical)](#6). For the latest iteration featuring code execution and fact captioning, see [AgentS3 System (Current)](#3).

## System Overview

AgentS2.5 shifts from task decomposition to direct execution. By eliminating the Manager component and its associated Directed Acyclic Graph (DAG) planning, the system relies on a single `Worker` agent to handle both reasoning and action generation. This version also removes the complex Knowledge Base and memory systems (Episodic/Narrative) in favor of a fixed-length trajectory buffer.

### Key Simplifications from AgentS2

| Feature | AgentS2 | AgentS2.5 |
|---------|---------|-----------|
| **Architecture** | Manager-Worker Hierarchy | Flat Single Agent [gui_agents/s2_5/agents/agent_s.py:48-49]() |
| **Planning** | DAG-based decomposition | Direct action planning [gui_agents/s2_5/agents/agent_s.py:86-88]() |
| **Memory** | Episodic + Narrative Memory | Removed |
| **Trajectory** | Variable length | Fixed max length (`max_trajectory_length`) [gui_agents/s2_5/agents/agent_s.py:56]() |
| **Reflection** | Integrated in Worker | Optional via flag [gui_agents/s2_5/agents/agent_s.py:57]() |

Sources: [gui_agents/s2_5/agents/agent_s.py:48-82]()

## Architecture Overview

The following diagram illustrates the relationship between the CLI entry point, the main agent class, and the underlying worker and grounding components.

```mermaid
graph TB
    subgraph "AgentS2_5 System Space"
        CLI["cli_app.py<br/>(run_agent loop)"]
        Agent["AgentS2_5<br/>(Main Class)"]
        WorkerObj["Worker<br/>(Executor)"]
        Grounding["OSWorldACI<br/>(Grounding Agent)"]
    end
    
    subgraph "Code Entity Space"
        LMMAgent["LMMAgent<br/>(mllm.py)"]
        Engine["LMMEngine<br/>(engine.py)"]
        PyAuto["PyAutoGUI<br/>(Execution)"]
    end
    
    CLI -- "calls predict()" --> Agent
    Agent -- "delegates to" --> WorkerObj
    WorkerObj -- "uses" --> Grounding
    WorkerObj -- "calls get_response()" --> LMMAgent
    LMMAgent -- "wraps" --> Engine
    CLI -- "exec(code)" --> PyAuto
```

**Diagram: AgentS2.5 System Architecture**

Sources: [gui_agents/s2_5/cli_app.py:154-214](), [gui_agents/s2_5/agents/agent_s.py:74-82](), [gui_agents/s2_5/core/mllm.py:17-45]()

## Core Components

### AgentS2_5 Class
The `AgentS2_5` class, defined in `gui_agents/s2_5/agents/agent_s.py`, serves as the primary interface. It inherits from `UIAgent` [gui_agents/s2_5/agents/agent_s.py:11]() and manages a single `Worker` instance [gui_agents/s2_5/agents/agent_s.py:76]().

**Initialization Parameters:**
- `engine_params`: Configuration for the LLM [gui_agents/s2_5/agents/agent_s.py:62]().
- `grounding_agent`: Instance of `ACI` (typically `OSWorldACI`) [gui_agents/s2_5/agents/agent_s.py:63]().
- `max_trajectory_length`: Limits the number of previous steps/images sent to the LLM (default 8) [gui_agents/s2_5/agents/agent_s.py:70]().
- `enable_reflection`: Toggles the reflection mechanism within the worker [gui_agents/s2_5/agents/agent_s.py:71]().

For details, see [AgentS2_5 Architecture](#7.1).

### Worker and Reflection
The `Worker` class handles the actual generation of next actions [gui_agents/s2_5/agents/agent_s.py:86](). It maintains the visual trajectory and can optionally trigger a reflection step to evaluate past failures before proposing a new action.

For details, see [Worker Implementation in S2.5](#7.2).

### Grounding and ACI
AgentS2.5 uses `OSWorldACI` [gui_agents/s2_5/cli_app.py:14]() to translate high-level action descriptions into specific screen coordinates. This grounding agent is passed into the `AgentS2_5` constructor and utilized by the `Worker` to produce executable code.

Sources: [gui_agents/s2_5/agents/agent_s.py:51-82](), [gui_agents/s2_5/cli_app.py:339-353]()

## Execution Flow

The system operates in a loop within `cli_app.py`'s `run_agent` function [gui_agents/s2_5/cli_app.py:154]().

```mermaid
sequenceDiagram
    participant CLI as cli_app.py
    participant Agent as AgentS2_5
    participant Worker as Worker
    participant LLM as LMMAgent
    
    CLI->>CLI: pyautogui.screenshot()
    CLI->>Agent: predict(instruction, observation)
    Agent->>Worker: generate_next_action(instruction, obs)
    Worker->>LLM: get_response()
    LLM-->>Worker: Raw Action Text
    Worker-->>Agent: Action Code + Info
    Agent-->>CLI: (info, code)
    CLI->>CLI: exec(code[0])
```

**Diagram: S2.5 Prediction and Execution Flow**

Sources: [gui_agents/s2_5/cli_app.py:164-214](), [gui_agents/s2_5/agents/agent_s.py:84-94]()

### Code Execution and Utilities
- **Code Parsing**: The system uses `parse_single_code_from_string` to extract executable snippets from LLM responses [gui_agents/s2_5/utils/common_utils.py:44]().
- **Safety**: `call_llm_safe` provides a retry mechanism (up to 3 attempts) for LLM API calls [gui_agents/s2_5/utils/common_utils.py:7-26]().
- **Signal Handling**: A `signal_handler` allows users to pause the agent mid-execution using `Ctrl+C` and resume with `Esc` [gui_agents/s2_5/cli_app.py:48-87]().

Sources: [gui_agents/s2_5/utils/common_utils.py:1-107](), [gui_agents/s2_5/cli_app.py:48-87]()

## LLM Engine Abstraction
AgentS2.5 leverages a multi-provider engine architecture. The `LMMAgent` [gui_agents/s2_5/core/mllm.py:17]() dynamically instantiates specific engines based on `engine_type` (e.g., `openai`, `anthropic`, `gemini`, `vllm`) [gui_agents/s2_5/core/mllm.py:21-39]().

**Supported Engines:**
- `LMMEngineOpenAI` [gui_agents/s2_5/core/engine.py:19]()
- `LMMEngineAnthropic` [gui_agents/s2_5/core/engine.py:71]()
- `LMMEngineGemini` [gui_agents/s2_5/core/engine.py:151]()
- `LMMEnginevLLM` [gui_agents/s2_5/core/engine.py:255]()

Sources: [gui_agents/s2_5/core/mllm.py:17-45](), [gui_agents/s2_5/core/engine.py:1-300]()

---

# Page: AgentS2_5 Architecture

# AgentS2_5 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2_5/__init__.py](gui_agents/s2_5/__init__.py)
- [gui_agents/s2_5/agents/agent_s.py](gui_agents/s2_5/agents/agent_s.py)
- [gui_agents/s2_5/core/engine.py](gui_agents/s2_5/core/engine.py)
- [gui_agents/s2_5/core/mllm.py](gui_agents/s2_5/core/mllm.py)
- [gui_agents/s2_5/utils/common_utils.py](gui_agents/s2_5/utils/common_utils.py)

</details>



## Purpose and Scope

This document describes the architecture of AgentS2.5, a simplified version of AgentS2 that removes hierarchical planning in favor of a flat, single-agent architecture. AgentS2.5 maintains the core capabilities of visual grounding and reflection while improving execution speed and reducing complexity by eliminating the Manager-Worker separation.

## Architecture Overview

### Simplification Philosophy

AgentS2.5 represents a strategic simplification of AgentS2's hierarchical architecture. The key architectural change is the elimination of the Manager component, resulting in a direct execution model where the `AgentS2_5` orchestrator coordinates with a single `Worker` component for immediate action generation.

```mermaid
graph TB
    subgraph "AgentS2 (Hierarchical)"
        S2["AgentS2"]
        Manager["Manager"]
        GeneratorAgent["Generator Agent"]
        DAGTranslator["DAG Translator"]
        S2Worker["Worker"]
        ExecutorAgent["Executor Agent"]
        S2Reflection["Reflection Agent"]
        
        S2 --> Manager
        S2 --> S2Worker
        Manager --> GeneratorAgent
        Manager --> DAGTranslator
        S2Worker --> ExecutorAgent
        S2Worker --> S2Reflection
    end
    
    subgraph "AgentS2.5 (Flat)"
        S25["AgentS2_5"]
        S25Worker["Worker"]
        S25Reflection["Reflection Agent"]
        
        S25 --> S25Worker
        S25Worker --> S25Reflection
    end
```

**Sources:** [gui_agents/s2_5/agents/agent_s.py:48-59]()

### Core Components

AgentS2.5 consists of three primary components:

| Component | Module Path | Role |
|-----------|-------------|------|
| `AgentS2_5` | `gui_agents.s2_5.agents.agent_s.AgentS2_5` | Main orchestrator managing execution state and components |
| `Worker` | `gui_agents.s2_5.agents.worker.Worker` | Action generation loop with optional reflection and planning |
| `ACI` | `gui_agents.s2_5.agents.grounding.ACI` | Visual grounding and action-to-coordinate translation |

**Sources:** [gui_agents/s2_5/agents/agent_s.py:5-6](), [gui_agents/s2_5/agents/agent_s.py:48-82]()

## Component Hierarchy and Data Flow

The following diagram bridges the Natural Language Space (Instructions) to the Code Entity Space (Classes and Methods).

```mermaid
graph TB
    subgraph "Natural Language Space"
        Instruction["User Instruction"]
        Obs["UI Observation (Screenshot)"]
    end

    subgraph "Code Entity Space"
        AgentS25["AgentS2_5 (agent_s.py)"]
        Worker["Worker (worker.py)"]
        ACI["ACI (grounding.py)"]
        LMMAgent["LMMAgent (core/mllm.py)"]
        LMMEngine["LMMEngine (core/engine.py)"]
        
        AgentS25 -->|"predict()"| Worker
        Worker -->|"generate_next_action()"| ACI
        Worker -->|"add_message()"| LMMAgent
        LMMAgent -->|"generate()"| LMMEngine
        ACI -->|"assign_coordinates()"| LMMAgent
    end

    Instruction --> AgentS25
    Obs --> AgentS25
```

**Sources:** [gui_agents/s2_5/agents/agent_s.py:84-93](), [gui_agents/s2_5/core/mllm.py:17-181](), [gui_agents/s2_5/core/engine.py:15-68]()

## AgentS2_5 Orchestrator

The `AgentS2_5` class serves as the main entry point. It inherits from `UIAgent` and initializes the `Worker` which acts as the primary executor.

**Initialization Parameters [gui_agents/s2_5/agents/agent_s.py:51-67]():**
- `engine_params`: Configuration for the LLM engine (OpenAI, Anthropic, etc.).
- `grounding_agent`: Instance of `ACI` class for UI interaction.
- `platform`: OS platform (darwin, linux, windows).
- `max_trajectory_length`: Maximum number of image turns to keep in history.
- `enable_reflection`: Boolean to enable the reflection agent within the worker.

### Prediction Logic
The `predict` method delegates the core logic to the `Worker.generate_next_action` method:

```python
def predict(self, instruction: str, observation: Dict) -> Tuple[Dict, List[str]]:
    # Initialize the info dictionaries
    executor_info, actions = self.executor.generate_next_action(
        instruction=instruction, obs=observation
    )
    # Concatenate info dictionaries
    info = {**{k: v for d in [executor_info or {}] for k, v in d.items()}}
    return info, actions
```

**Sources:** [gui_agents/s2_5/agents/agent_s.py:84-93]()

## LMM Abstraction Layer

AgentS2.5 utilizes a robust abstraction layer for Large Multimodal Models (LMMs), allowing it to swap providers seamlessly.

### LMMAgent
The `LMMAgent` class manages conversation history, system prompts, and image encoding (base64). It handles different message formatting requirements for various providers (e.g., Anthropic vs. OpenAI).

- `add_message()`: Appends text and images to the message list [gui_agents/s2_5/core/mllm.py:112-181]().
- `encode_image()`: Converts image paths or bytes to base64 [gui_agents/s2_5/core/mllm.py:52-58]().
- `reset()`: Clears history and re-applies the system prompt [gui_agents/s2_5/core/mllm.py:60-69]().

### LMMEngine
The `LMMEngine` and its subclasses (e.g., `LMMEngineOpenAI`, `LMMEngineAnthropic`, `LMMEngineGemini`) handle the actual API communication and retry logic using `backoff`.

```mermaid
graph TD
    subgraph "Engine Implementations"
        OAI["LMMEngineOpenAI"]
        ANT["LMMEngineAnthropic"]
        GEM["LMMEngineGemini"]
        VLLM["LMMEnginevLLM"]
    end
    
    LMMAgent["LMMAgent"] --> OAI
    LMMAgent --> ANT
    LMMAgent --> GEM
    LMMAgent --> VLLM
```

**Sources:** [gui_agents/s2_5/core/engine.py:19-198](), [gui_agents/s2_5/core/mllm.py:17-45]()

## Utility Functions

AgentS2.5 includes several utility functions for parsing and cleaning model outputs:

| Function | File | Purpose |
|----------|------|---------|
| `call_llm_safe` | `common_utils.py` | Implements a retry loop (max 3) for LLM calls [gui_agents/s2_5/utils/common_utils.py:7-26](). |
| `split_thinking_response` | `common_utils.py` | Extracts `<thoughts>` and `<answer>` tags from Claude-3.7 responses [gui_agents/s2_5/utils/common_utils.py:29-41](). |
| `parse_single_code_from_string` | `common_utils.py` | Extracts Python code blocks or terminal commands (WAIT, DONE, FAIL) [gui_agents/s2_5/utils/common_utils.py:44-82](). |
| `sanitize_code` | `common_utils.py` | Converts single-quoted multiline strings to triple-quotes [gui_agents/s2_5/utils/common_utils.py:85-95](). |
| `extract_first_agent_function` | `common_utils.py` | Uses regex to find the first `agent.*()` call in a string [gui_agents/s2_5/utils/common_utils.py:98-106](). |

**Sources:** [gui_agents/s2_5/utils/common_utils.py:1-107]()

## Differences from AgentS2

1.  **Hierarchy Removal**: AgentS2 used a `Manager` to create high-level plans and a `Worker` to execute them. AgentS2.5 collapses this into a single `Worker` loop managed by `AgentS2_5` [gui_agents/s2_5/agents/agent_s.py:49-59]().
2.  **Inference Optimization**: By removing the Manager's planning step, AgentS2.5 reduces the number of LLM calls per action, leading to faster response times [gui_agents/s2_5/agents/agent_s.py:49]().
3.  **Simplified State**: The `AgentS2_5.reset()` method only needs to reset the `Worker` component, whereas AgentS2 had to manage multiple sub-agents and a shared knowledge base [gui_agents/s2_5/agents/agent_s.py:74-82]().

**Sources:** [gui_agents/s2_5/agents/agent_s.py:48-93]()

---

# Page: Worker Implementation in S2.5

# Worker Implementation in S2.5

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/WAA_setup.md](gui_agents/s2/WAA_setup.md)
- [gui_agents/s2_5/agents/__init__.py](gui_agents/s2_5/agents/__init__.py)
- [gui_agents/s2_5/agents/grounding.py](gui_agents/s2_5/agents/grounding.py)
- [gui_agents/s2_5/agents/worker.py](gui_agents/s2_5/agents/worker.py)
- [gui_agents/s2_5/core/__init__.py](gui_agents/s2_5/core/__init__.py)
- [gui_agents/s2_5/memory/procedural_memory.py](gui_agents/s2_5/memory/procedural_memory.py)

</details>



## Purpose and Scope

This document details the Worker agent implementation in AgentS2.5, which serves as the core action generation and execution component for the S2.5 system. Unlike AgentS2 which separates Manager and Worker responsibilities, AgentS2.5 consolidates these into a single streamlined Worker that directly generates actions from task instructions without hierarchical planning [gui_agents/s2_5/agents/worker.py:29-30]().

The Worker integrates a multimodal reasoning engine with a specialized grounding agent to translate natural language intentions into executable desktop actions [gui_agents/s2_5/agents/worker.py:109-114]().

## Worker Class Structure

The Worker in AgentS2.5 is implemented by the `Worker` class (inheriting from `BaseModule`). It manages the lifecycle of two internal agents: a generator agent for action prediction and a reflection agent for trajectory analysis [gui_agents/s2_5/agents/worker.py:19-66]().

```mermaid
graph TB
    subgraph "Worker Class [gui_agents/s2_5/agents/worker.py]"
        WorkerInit["Worker.__init__()"]
        
        subgraph "Internal Components"
            GenAgent["generator_agent<br/>(LMMAgent)"]
            ReflAgent["reflection_agent<br/>(LMMAgent)"]
            Grounding["grounding_agent<br/>(OSWorldACI)"]
        end
        
        WorkerInit --> GenAgent
        WorkerInit --> ReflAgent
        WorkerInit --> Grounding
    end
    
    subgraph "Logic Flow"
        Predict["generate_next_action()"]
        Predict --> ReflLogic["Reflection Logic"]
        Predict --> GenLogic["Action Generation"]
        GenLogic --> GroundingCall["Grounding Call"]
    end
```

**Sources:** [gui_agents/s2_5/agents/worker.py:19-51](), [gui_agents/s2_5/agents/worker.py:63-66]()

## Worker Initialization and Reset

Upon initialization or calling `reset()`, the Worker constructs its system prompts using templates from `PROCEDURAL_MEMORY` [gui_agents/s2_5/agents/worker.py:53-61]().

### Procedural Memory Construction
The system prompt for the generator agent is dynamically built by inspecting the `grounding_agent` class to identify available `@agent_action` methods [gui_agents/s2_5/memory/procedural_memory.py:18-29]().

| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **Action Discovery** | `inspect.signature` on callable attributes with `is_agent_action` | [gui_agents/s2_5/memory/procedural_memory.py:23-27]() |
| **Platform Adaptation** | Replaces `CURRENT_OS` in prompt with `self.platform` | [gui_agents/s2_5/agents/worker.py:61]() |
| **Action Filtering** | Skips `set_cell_values` if platform is not Linux | [gui_agents/s2_5/agents/worker.py:54-57]() |

**Sources:** [gui_agents/s2_5/agents/worker.py:53-66](), [gui_agents/s2_5/memory/procedural_memory.py:5-60]()

## Action Generation Loop

The core execution logic resides in `generate_next_action()`. This method follows a sequential flow: reflection (optional), prompt assembly, LLM reasoning, and grounding [gui_agents/s2_5/agents/worker.py:101-185]().

### Prediction Sequence

```mermaid
sequenceDiagram
    participant W as Worker
    participant R as Reflection Agent
    participant G as Generator Agent
    participant ACI as OSWorldACI
    
    W->>W: Update task instruction (Turn 0)
    
    opt Reflection Enabled
        W->>R: Send Trajectory + Screenshot
        R-->>W: Case-based Reflection
    end
    
    W->>G: Send Screenshot + Reflection + Text Buffer
    G-->>W: Plan + Natural Language Action
    
    W->>ACI: generate_coords(action_description)
    ACI-->>W: Python Code (e.g., agent.click)
    
    W-->>W: Append to worker_history
```

**Sources:** [gui_agents/s2_5/agents/worker.py:117-122](), [gui_agents/s2_5/agents/worker.py:127-161](), [gui_agents/s2_5/agents/worker.py:168-185]()

## Grounding Agent Integration

The `Worker` utilizes an `OSWorldACI` instance to bridge the gap between "Natural Language Action Space" and "Coordinate Code Space" [gui_agents/s2_5/agents/grounding.py:159-194]().

### Coordinate Generation Flow
When the Worker generates a natural language action like `agent.click("the search bar")`, it calls the grounding agent to resolve coordinates [gui_agents/s2_5/agents/worker.py:181-185]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Action["'Click the menu button'"]
    end
    
    subgraph "Grounding Logic [gui_agents/s2_5/agents/grounding.py]"
        ACI_Gen["OSWorldACI.generate_coords()"]
        G_Model["grounding_model (UI-TARS)"]
    end
    
    subgraph "Code Entity Space"
        PyAutoGUI["agent.click(description, x, y)"]
    end
    
    NL_Action --> ACI_Gen
    ACI_Gen --> G_Model
    G_Model --> PyAutoGUI
```

**Sources:** [gui_agents/s2_5/agents/grounding.py:194-206](), [gui_agents/s2_5/agents/worker.py:181-185]()

## Trajectory and Memory Management

To prevent context overflow while maintaining long-term task awareness, the Worker implements a flushing strategy based on the model's engine type [gui_agents/s2_5/agents/worker.py:75-100]().

### Flushing Strategies
- **Long-context Models (Anthropic, OpenAI, Gemini):** Keeps all text history but truncates images to the latest `max_trajectory_length` (default 8) [gui_agents/s2_5/agents/worker.py:79-90]().
- **Standard Models:** Drops full turns (alternating user/assistant pairs) once the message count exceeds the trajectory limit [gui_agents/s2_5/agents/worker.py:91-99]().

**Sources:** [gui_agents/s2_5/agents/worker.py:25](), [gui_agents/s2_5/agents/worker.py:75-99]()

## Reflection System

The reflection system analyzes the trajectory to detect cycles or progress stalls [gui_agents/s2_5/memory/procedural_memory.py:63-77](). It categorizes the state into three cases:
1. **Case 1 (Cycle/Error):** Highlights incorrect trajectory and encourages modification [gui_agents/s2_5/memory/procedural_memory.py:68]().
2. **Case 2 (Success Path):** Concise affirmation to continue [gui_agents/s2_5/memory/procedural_memory.py:69]().
3. **Case 3 (Completion):** Signals task success [gui_agents/s2_5/memory/procedural_memory.py:70]().

The resulting reflection is injected into the generator agent's next prompt as a `REFLECTION:` block [gui_agents/s2_5/agents/worker.py:159]().

**Sources:** [gui_agents/s2_5/agents/worker.py:127-161](), [gui_agents/s2_5/memory/procedural_memory.py:63-77]()

## Special Grounding Functions

AgentS2.5 includes complex grounding logic for specific applications, notably LibreOffice Calc [gui_agents/s2_5/agents/grounding.py:50-155]().

### `set_cell_values` Implementation
This function allows the agent to manipulate spreadsheets programmatically using the UNO (Universal Network Objects) interface [gui_agents/s2_5/agents/grounding.py:101-109]().

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Connection** | `uno.getComponentContext()` | Establishes bridge to LibreOffice |
| **Targeting** | `identify_document_type()` | Ensures the document is "Calc" |
| **Execution** | `cell.Formula` / `cell.Value` | Updates cell content based on type |
| **Cleanup** | `subprocess.run(['ss', '--kill'])` | Cleans up TCP port 2002 |

**Sources:** [gui_agents/s2_5/agents/grounding.py:53-63](), [gui_agents/s2_5/agents/grounding.py:84-91](), [gui_agents/s2_5/agents/grounding.py:133-149]()

---

# Page: AgentS1 System (Graph Search)

# AgentS1 System (Graph Search)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s1/aci/LinuxOSACI.py](gui_agents/s1/aci/LinuxOSACI.py)
- [gui_agents/s1/core/AgentS.py](gui_agents/s1/core/AgentS.py)
- [gui_agents/s1/core/Knowledge.py](gui_agents/s1/core/Knowledge.py)
- [gui_agents/s1/core/Manager.py](gui_agents/s1/core/Manager.py)
- [gui_agents/s1/core/Worker.py](gui_agents/s1/core/Worker.py)

</details>



## Purpose and Scope

This document describes the AgentS1 implementation, which uses hierarchical planning with graph search and platform-specific Agent-Computer Interfaces (ACIs) for GUI automation. AgentS1 employs a Manager-Worker architecture where the Manager generates high-level plans translated into directed acyclic graphs (DAGs), and the Worker executes individual subtasks with support from episodic and narrative memory systems.

For the current minimalist architecture without hierarchical planning, see [AgentS3 System (Current)](#3). For DAG planning with unified OSWorld ACI, see [AgentS2 System (Hierarchical)](#6). For flat architecture without hierarchical planning, see [AgentS2.5 System](#7).

**Sources:** [gui_agents/s1/README.md:1-242](), [gui_agents/s1/core/AgentS.py:1-383]()

---

## Architecture Overview

AgentS1 implements a hierarchical planning system where tasks are decomposed into subtasks through DAG modeling and executed using graph search algorithms. The system uses platform-specific ACIs to interact with different operating systems.

### System Architecture

```mermaid
graph TB
    subgraph "AgentS1 Core"
        GraphSearchAgent["GraphSearchAgent"]
        UIAgent["UIAgent<br/>(Base Class)"]
        
        GraphSearchAgent --> UIAgent
    end
    
    subgraph "Planning Layer"
        Manager["Manager"]
        
        subgraph "Manager Components"
            GeneratorAgent["generator_agent<br/>(Plan Generation)"]
            DAGTranslator["dag_translator_agent<br/>(DAG Translation)"]
            NarrativeSumm["narrative_summarization_agent"]
            EpisodeSumm["episode_summarization_agent"]
        end
        
        Manager --> GeneratorAgent
        Manager --> DAGTranslator
        Manager --> NarrativeSumm
        Manager --> EpisodeSumm
    end
    
    subgraph "Execution Layer"
        Worker["Worker"]
        
        subgraph "Worker Components"
            WorkerGen["generator_agent<br/>(Action Generation)"]
            Reflection["reflection_agent<br/>(Trajectory Reflection)"]
        end
        
        Worker --> WorkerGen
        Worker --> Reflection
    end
    
    subgraph "Memory System"
        KnowledgeBase["KnowledgeBase"]
        
        subgraph "Memory Types"
            Episodic["episodic_memory.json<br/>(Subtask Experience)"]
            Narrative["narrative_memory.json<br/>(Task Experience)"]
            Embeddings["embeddings.pkl<br/>(Similarity Search)"]
        end
        
        KnowledgeBase --> Episodic
        KnowledgeBase --> Narrative
        KnowledgeBase --> Embeddings
    end
    
    subgraph "Platform ACIs"
        MacOSACI["MacOSACI"]
        WindowsACI["WindowsACI"]
        LinuxACI["LinuxACI"]
    end
    
    GraphSearchAgent --> Manager
    GraphSearchAgent --> Worker
    
    Manager --> KnowledgeBase
    Worker --> KnowledgeBase
    
    GraphSearchAgent -.-> MacOSACI
    GraphSearchAgent -.-> WindowsACI
    GraphSearchAgent -.-> LinuxACI
    
    Manager -.-> MacOSACI
    Manager -.-> WindowsACI
    Manager -.-> LinuxACI
    
    Worker -.-> MacOSACI
    Worker -.-> WindowsACI
    Worker -.-> LinuxACI
```

**Sources:** [gui_agents/s1/core/AgentS.py:16-81](), [gui_agents/s1/core/Manager.py:23-60](), [gui_agents/s1/core/Worker.py:17-51](), [gui_agents/s1/core/Knowledge.py:19-61]()

---

## GraphSearchAgent

The `GraphSearchAgent` class is the main entry point for AgentS1, coordinating hierarchical planning and execution. For details, see [GraphSearchAgent Architecture](#8.1).

### Class Structure

| Component | Type | Purpose |
|-----------|------|---------|
| `planner` | `Manager` | Generates high-level plans and DAGs |
| `executor` | `Worker` | Executes individual subtasks |
| `grounding_agent` | `ACI` | Platform-specific UI interaction |
| `local_kb_path` | `str` | Path to knowledge base directory |
| `subtasks` | `List[Node]` | Queue of subtasks from topological sort |
| `completed_tasks` | `List[Node]` | List of completed subtasks |
| `current_subtask` | `Node` | Currently executing subtask |

### Initialization

```mermaid
graph TD
    Init["GraphSearchAgent.__init__"]
    
    Init --> CheckKB{"Knowledge Base<br/>Exists?"}
    
    CheckKB -->|No| DownloadKB["download_kb_data()<br/>version=s1"]
    CheckKB -->|Yes| SkipDownload["Skip Download"]
    
    DownloadKB --> CreateManager
    SkipDownload --> CreateManager
    
    CreateManager["Create Manager<br/>planner = Manager()"]
    CreateWorker["Create Worker<br/>executor = Worker()"]
    InitState["Initialize State Variables<br/>requires_replan=True<br/>needs_next_subtask=True"]
    
    CreateManager --> CreateWorker
    CreateWorker --> InitState
```

The initialization downloads the knowledge base if it doesn't exist at `local_kb_path`. Knowledge base assets are stored under GitHub Releases and are platform-specific (darwin, windows, linux).

**Sources:** [gui_agents/s1/core/AgentS.py:85-150](), [gui_agents/utils/__init__.py:10-49]()

---

## Hierarchical Planning with Manager

The `Manager` class generates high-level plans and translates them into DAGs for graph search execution.

### Manager Components

```mermaid
graph LR
    subgraph "Manager Agents"
        GenAgent["generator_agent<br/>MANAGER_PROMPT"]
        DAGAgent["dag_translator_agent<br/>DAG_TRANSLATOR_PROMPT"]
        NarrAgent["narrative_summarization_agent<br/>TASK_SUMMARIZATION_PROMPT"]
        EpisAgent["episode_summarization_agent<br/>SUBTASK_SUMMARIZATION_PROMPT"]
    end
    
    subgraph "Knowledge Retrieval"
        KB["KnowledgeBase"]
        FormQuery["formulate_query()"]
        RetrieveNarr["retrieve_narrative_experience()"]
        RetrieveKnow["retrieve_knowledge()<br/>via Perplexica or LLM"]
        FuseKnow["knowledge_fusion()"]
    end
    
    GenAgent --> KB
    KB --> FormQuery
    KB --> RetrieveNarr
    KB --> RetrieveKnow
    KB --> FuseKnow
```

### Planning Flow

```mermaid
sequenceDiagram
    participant GS as GraphSearchAgent
    participant M as Manager
    participant KB as KnowledgeBase
    participant GA as generator_agent
    participant DA as dag_translator_agent
    
    GS->>M: get_action_queue(instruction, obs)
    
    M->>M: _generate_step_by_step_plan()
    
    alt turn_count == 0
        M->>KB: formulate_query(instruction, obs)
        KB-->>M: search_query
        
        M->>KB: retrieve_narrative_experience(instruction)
        KB-->>M: similar_task, experience
        
        opt search_engine provided
            M->>KB: retrieve_knowledge(search_query)
            KB-->>M: retrieved_knowledge
            
            M->>KB: knowledge_fusion(obs, instruction, knowledge, experience)
            KB-->>M: integrated_knowledge
        end
        
        M->>GA: add_system_prompt(with integrated_knowledge)
    end
    
    M->>GA: add_message(accessibility_tree, screenshot)
    GA-->>M: high_level_plan
    
    M->>M: _generate_dag(instruction, plan)
    M->>DA: add_message(instruction, plan)
    DA-->>M: dag_raw
    
    M->>M: parse_dag(dag_raw)
    M->>M: _topological_sort(dag)
    
    M-->>GS: planner_info, action_queue
```

**Sources:** [gui_agents/s1/core/Manager.py:86-280](), [gui_agents/s1/core/Knowledge.py:63-153]()

---

## DAG Generation and Graph Search

AgentS1 translates natural language plans into directed acyclic graphs (DAGs) and performs topological sorting to determine execution order.

### DAG Data Structures

| Class | Location | Purpose |
|-------|----------|---------|
| `Node` | [gui_agents/s1/utils/common_utils.py]() | Represents a subtask with name and info |
| `Dag` | [gui_agents/s1/utils/common_utils.py]() | Contains nodes and edges |
| `parse_dag()` | [gui_agents/s1/utils/common_utils.py]() | Parses DAG from LLM output |

### Topological Sort Algorithm

```mermaid
graph TD
    Start["_topological_sort(dag)"]
    
    Start --> BuildAdj["Build Adjacency List<br/>adj_list = defaultdict(list)"]
    BuildAdj --> InitVisited["Initialize Visited<br/>visited = {node: False}"]
    InitVisited --> DFSLoop["For each unvisited node"]
    
    DFSLoop --> DFS["DFS(node)"]
    
    subgraph "DFS Function"
        MarkVisited["Mark node as visited"]
        VisitNeighbors["Visit all neighbors"]
        AppendStack["Append to stack"]
        
        MarkVisited --> VisitNeighbors
        VisitNeighbors --> AppendStack
    end
    
    DFS --> MarkVisited
    
    DFSLoop --> CheckComplete{"All nodes<br/>visited?"}
    CheckComplete -->|No| DFSLoop
    CheckComplete -->|Yes| Reverse["Reverse stack<br/>to get topological order"]
    
    Reverse --> Return["Return sorted_nodes"]
```

The topological sort ensures dependencies between subtasks are respected during execution.

**Sources:** [gui_agents/s1/core/Manager.py:228-256](), [gui_agents/s1/utils/common_utils.py]()

---

## Worker Execution

The `Worker` class executes individual subtasks from the topologically sorted queue, generating concrete actions using accessibility trees and screenshots.

### Worker Architecture

| Component | Purpose |
|-----------|---------|
| `generator_agent` | Generates action plans from observations |
| `reflection_agent` | Creates reflections on trajectory |
| `knowledge_base` | Retrieves episodic experience |
| `grounding_agent` | Platform-specific UI interaction |

### Action Generation Flow

```mermaid
graph TB
    Start["generate_next_action()"]
    
    Start --> CheckFirst{"turn_count == 0?"}
    
    CheckFirst -->|Yes| RetrieveExp["Retrieve Episodic Experience<br/>retrieve_episodic_experience()"]
    CheckFirst -->|No| SkipExp["Skip Experience Retrieval"]
    
    RetrieveExp --> UpdateSysPrompt["Update System Prompt<br/>with experience"]
    SkipExp --> CheckRefl
    UpdateSysPrompt --> CheckRefl
    
    CheckRefl{"enable_reflection<br/>and turn_count > 0?"}
    
    CheckRefl -->|Yes| GenRefl["Generate Reflection<br/>reflection_agent"]
    CheckRefl -->|No| SkipRefl["Skip Reflection"]
    
    GenRefl --> Linearize
    SkipRefl --> Linearize
    
    Linearize["Linearize Accessibility Tree<br/>linearize_and_annotate_tree()"]
    
    Linearize --> RemoveIDs["remove_ids_from_history()"]
    RemoveIDs --> BuildMsg["Build Generator Message<br/>tree + reflection + buffer"]
    
    BuildMsg --> AddMsg["generator_agent.add_message()<br/>with screenshot"]
    AddMsg --> GetPlan["generator_agent.get_response()"]
    
    GetPlan --> ParseCode["parse_single_code_from_string()"]
    ParseCode --> SanitizeCode["sanitize_code()"]
    SanitizeCode --> ExtractFunc["extract_first_agent_function()"]
    
    ExtractFunc --> EvalCode["eval(plan_code)"]
    
    EvalCode --> CheckOOR{"index_out_of_range_flag?"}
    
    CheckOOR -->|Yes| WaitAction["Set plan_code = agent.wait(1.0)"]
    CheckOOR -->|No| ReturnCode
    
    WaitAction --> ReturnCode["Return executor_info, exec_code"]
```

**Sources:** [gui_agents/s1/core/Worker.py:107-256]()

---

## Knowledge Base System

The `KnowledgeBase` class manages episodic memory (subtask experiences), narrative memory (task experiences), and web knowledge retrieval via `OpenAIEmbeddingEngine` and `query_to_perplexica`.

### Memory Storage Structure

```
kb_s1/
├── {platform}/
│   ├── episodic_memory.json       # Subtask experiences
│   ├── narrative_memory.json      # Task summaries
│   ├── embeddings.pkl             # Cached embeddings
│   ├── formulate_query.json       # Cached search queries
│   ├── perplexica_rag_knowledge.json  # Web search results
│   └── llm_rag_knowledge.json     # LLM internal knowledge
```

### Knowledge Retrieval Pipeline

```mermaid
sequenceDiagram
    participant M as Manager/Worker
    participant KB as KnowledgeBase
    participant Embed as OpenAIEmbeddingEngine
    participant Perp as Perplexica
    
    M->>KB: retrieve_knowledge(instruction, search_query)
    
    KB->>KB: Check cache in {engine}_rag_knowledge.json
    
    alt Cache hit
        KB-->>M: cached_results
    else Cache miss
        alt search_engine == "perplexica"
            KB->>Perp: query_to_perplexica(search_query)
            Perp-->>KB: search_results
        else search_engine == "llm"
            KB->>KB: llm_search_agent.get_response()
        end
        
        KB->>KB: Save to cache
        KB-->>M: search_results
    end
    
    M->>KB: retrieve_narrative_experience(instruction)
    
    KB->>Embed: get_embeddings(instruction)
    Embed-->>KB: instruction_embedding
    
    loop For each experience in narrative_memory.json
        KB->>Embed: get_embeddings(experience_key)
        Embed-->>KB: experience_embedding
    end
    
    KB->>KB: cosine_similarity(instruction_embedding, all_embeddings)
    KB->>KB: Find most similar (not exact match)
    
    KB-->>M: similar_task, experience
```

**Sources:** [gui_agents/s1/core/Knowledge.py:19-251](), [gui_agents/s1/utils/query_perplexica.py:1-42]()

---

## Prediction Loop

The main prediction loop coordinates Manager planning and Worker execution with graph search control flow.

### Control Flow States

| State Variable | Type | Purpose |
|----------------|------|---------|
| `requires_replan` | `bool` | Triggers Manager replanning |
| `needs_next_subtask` | `bool` | Pops next subtask from queue |
| `should_send_action` | `bool` | Controls action return to environment |
| `current_subtask` | `Node` | Active subtask being executed |
| `subtasks` | `List[Node]` | Remaining subtasks (queue) |
| `completed_tasks` | `List[Node]` | Finished subtasks |

### Prediction Loop Flow

```mermaid
graph TB
    Start["predict(instruction, observation)"]
    
    Start --> InitLoop["should_send_action = False"]
    InitLoop --> LoopStart{"should_send_action<br/>== False?"}
    
    LoopStart -->|Yes| CheckReplan{"requires_replan<br/>== True?"}
    LoopStart -->|No| ResetFlag
    
    CheckReplan -->|Yes| CallManager["Manager.get_action_queue()<br/>Generate plan and DAG"]
    CheckReplan -->|No| CheckNext
    
    CallManager --> SetReplan["requires_replan = False"]
    SetReplan --> CheckNext
    
    CheckNext{"needs_next_subtask<br/>== True?"}
    
    CheckNext -->|Yes| PopSubtask["current_subtask = subtasks.pop(0)"]
    CheckNext -->|No| CallWorker
    
    PopSubtask --> SetNext["needs_next_subtask = False<br/>subtask_status = 'Start'"]
    SetNext --> CallWorker
    
    CallWorker["Worker.generate_next_action()<br/>Execute current subtask"]
    
    CallWorker --> SetSend["should_send_action = True"]
    SetSend --> CheckAction{"Action type?"}
    
    CheckAction -->|FAIL| HandleFail["requires_replan = True<br/>needs_next_subtask = True<br/>reset_executor_state()"]
    CheckAction -->|DONE| HandleDone["completed_tasks.append()<br/>needs_next_subtask = True<br/>reset_executor_state()"]
    CheckAction -->|Normal| LoopStart
    
    HandleFail --> CheckMoreTasks{"More subtasks<br/>in queue?"}
    HandleDone --> CheckMoreTasks
    
    CheckMoreTasks -->|Yes| ContinueLoop["should_send_action = False"]
    CheckMoreTasks -->|No| LoopStart
    
    ContinueLoop --> LoopStart
    
    ResetFlag["should_send_action = False"]
    ResetFlag --> ReturnAction["Return info, actions"]
```

The loop continues executing subtasks internally until an action needs to be sent to the environment. FAIL triggers replanning, DONE moves to next subtask, and normal actions are returned for execution.

**Sources:** [gui_agents/s1/core/AgentS.py:187-294]()

---

## Memory Updates

AgentS1 maintains two types of memory that are updated after task execution.

### Narrative Memory Update

Narrative memory stores task-level summaries for high-level experience retrieval.

```mermaid
graph LR
    UpdateNarr["update_narrative_memory(trajectory)"]
    
    UpdateNarr --> LoadNarr["Load narrative_memory.json"]
    LoadNarr --> CheckExists{"search_query<br/>in reflections?"}
    
    CheckExists -->|No| Summarize["planner.summarize_narrative(trajectory)"]
    CheckExists -->|Yes| Skip["Skip Summarization"]
    
    Summarize --> AddRefl["reflections[search_query] = reflection"]
    Skip --> Save
    AddRefl --> Save["Save to narrative_memory.json"]
```

### Episodic Memory Update

Episodic memory stores subtask-level trajectories for fine-grained experience retrieval.

```mermaid
graph TB
    UpdateEpi["update_episodic_memory(meta_data, subtask_trajectory)"]
    
    UpdateEpi --> CheckStatus{"subtask_status?"}
    
    CheckStatus -->|Start or Done| CheckExists{"Existing<br/>trajectory?"}
    CheckStatus -->|In| AppendTraj["Append to trajectory"]
    
    CheckExists -->|Yes| Finalize["Add 'Subtask Completed'"]
    CheckExists -->|No| StartNew
    
    Finalize --> BuildKey["subtask_key = trajectory.split()"]
    BuildKey --> LoadEpi["Load episodic_memory.json"]
    
    LoadEpi --> CheckKB{"subtask_key<br/>in kb?"}
    
    CheckKB -->|No| SummarizeEpi["planner.summarize_episode(trajectory)"]
    CheckKB -->|Yes| UseExisting["Use existing summarization"]
    
    SummarizeEpi --> SaveEpi["Save to episodic_memory.json"]
    UseExisting --> SaveEpi
    
    SaveEpi --> StartNew["Start new trajectory<br/>with Task, Subtask, Plan"]
    
    AppendTraj --> ReturnTraj["Return updated trajectory"]
    StartNew --> ReturnTraj
```

**Sources:** [gui_agents/s1/core/AgentS.py:296-383](), [gui_agents/s1/core/Manager.py:62-84]()

---

## Platform-Specific ACIs

AgentS1 uses platform-specific ACI implementations rather than the unified OSWorldACI used in later versions. For details, see [Platform-Specific ACI Implementations](#8.2).

### ACI Selection

| Platform | Class | Location |
|----------|-------|----------|
| macOS | `MacOSACI` | [gui_agents/s1/aci/MacOSACI.py]() |
| Windows | `WindowsACI` | [gui_agents/s1/aci/WindowsOSACI.py]() |
| Linux | `LinuxACI` | [gui_agents/s1/aci/LinuxOSACI.py]() |

### SDK Usage Example

```mermaid
graph LR
    Import["Import platform module"]
    
    Import --> Detect["Detect platform.system()"]
    
    Detect --> CreateACI{"Platform?"}
    
    CreateACI -->|Darwin| MacACI["MacOSACI()"]
    CreateACI -->|Windows| WinACI["WindowsACI()"]
    CreateACI -->|Linux| LinuxACI["LinuxACI()"]
    
    MacACI --> InitAgent
    WinACI --> InitAgent
    LinuxACI --> InitAgent
    
    InitAgent["GraphSearchAgent(<br/>engine_params,<br/>grounding_agent,<br/>platform<br/>)"]
```

Each ACI provides platform-specific implementations of:
- `linearize_and_annotate_tree()` - Accessibility tree processing
- `get_active_apps()` - Application enumeration
- `get_top_app()` - Active application detection
- Action execution methods (click, type, etc.)

**Sources:** [gui_agents/s1/README.md:147-166](), [gui_agents/s1/aci/LinuxOSACI.py:53-109]()

---

## CLI Usage

The `agent_s1` command provides an interactive interface for AgentS1.

### Command Structure

```bash
agent_s1 --model <model_name> [options]
```

### Execution Flow

```mermaid
graph TB
    CLI["agent_s1 CLI Entry Point"]
    
    CLI --> LoadEnv["Load Environment Variables<br/>OPENAI_API_KEY<br/>PERPLEXICA_URL<br/>OCR_SERVER_ADDRESS"]
    
    LoadEnv --> InitEngine["Initialize engine_params<br/>{engine_type, model, ...}"]
    
    InitEngine --> DetectPlatform["Detect Platform<br/>platform.system()"]
    
    DetectPlatform --> CreateACI["Create Platform-Specific ACI<br/>MacOSACI/WindowsACI/LinuxACI"]
    
    CreateACI --> CreateAgent["GraphSearchAgent(<br/>engine_params,<br/>grounding_agent,<br/>platform,<br/>observation_type='mixed',<br/>search_engine='Perplexica'<br/>)"]
    
    CreateAgent --> QueryLoop["Interactive Query Loop"]
    
    QueryLoop --> GetScreenshot["pyautogui.screenshot()"]
    GetScreenshot --> GetA11yTree["UIElement.systemWideElement()"]
    
    GetA11yTree --> BuildObs["observation = {<br/>'screenshot': bytes,<br/>'accessibility_tree': tree<br/>}"]
    
    BuildObs --> Predict["agent.predict(instruction, observation)"]
    
    Predict --> ExecAction["exec(action[0])"]
    
    ExecAction --> CheckDone{"Action == 'DONE'?"}
    
    CheckDone -->|No| GetScreenshot
    CheckDone -->|Yes| UpdateMemory["Update Memories<br/>update_narrative_memory()<br/>update_episodic_memory()"]
    
    UpdateMemory --> QueryLoop
```

**Sources:** [gui_agents/s1/README.md:135-202]()

---

## Key Differences from Later Versions

AgentS1 has several architectural differences compared to AgentS2, S2.5, and S3:

| Feature | AgentS1 | AgentS2+ |
|---------|---------|----------|
| ACI | Platform-specific (MacOSACI, WindowsACI, LinuxACI) | Unified OSWorldACI |
| Planning | DAG + Graph Search | S2: DAG + Topo Sort<br/>S2.5/S3: Flat (no hierarchy) |
| Memory | Episodic + Narrative | S2: ProceduralMemory class<br/>S2.5/S3: Same |
| Observation | Screenshot + Accessibility Tree | Screenshot only |
| CLI Command | `agent_s1` | `agent_s2`, `agent_s2_5`, `agent_s` |

**Sources:** [gui_agents/s1/core/AgentS.py:1-383](), [gui_agents/s1/README.md:1-242]()

---

# Page: GraphSearchAgent Architecture

# GraphSearchAgent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s1/core/AgentS.py](gui_agents/s1/core/AgentS.py)
- [gui_agents/s1/core/Knowledge.py](gui_agents/s1/core/Knowledge.py)
- [gui_agents/s1/core/Manager.py](gui_agents/s1/core/Manager.py)
- [gui_agents/s1/core/ProceduralMemory.py](gui_agents/s1/core/ProceduralMemory.py)
- [gui_agents/s1/core/Worker.py](gui_agents/s1/core/Worker.py)

</details>



## Purpose and Scope

This document describes the architecture of **GraphSearchAgent**, the original Agent S1 system that enables autonomous GUI interaction through platform-native accessibility APIs. GraphSearchAgent uses accessibility trees as its primary grounding mechanism, differentiating it from later versions that rely on visual grounding models. It employs a hierarchical planning approach using a `Manager` for task decomposition and a `Worker` for step-by-step execution.

For information about the platform-specific ACI implementations (MacOSACI, WindowsACI, LinuxACI), see [Platform-Specific ACI Implementations](#8.2). For comparison with later agent versions (S2, S2.5, S3), see [Agent Versions Comparison](#1.3).

Sources: [gui_agents/s1/core/AgentS.py:82-109](), [gui_agents/s1/core/Manager.py:23-60](), [gui_agents/s1/core/Worker.py:17-51]()

---

## Overview

GraphSearchAgent is the foundational agent architecture in the Agent-S framework. It performs GUI automation by:

1.  **Observing** the desktop environment through screenshots and linearized accessibility trees.
2.  **Planning** high-level steps using a `Manager` class that generates a Directed Acyclic Graph (DAG) of subtasks.
3.  **Executing** subtasks via a `Worker` class that interacts with the `grounding_agent` (ACI).
4.  **Grounding** natural language element descriptions to specific UI elements via accessibility APIs.
5.  **Retrieving** external knowledge and past experiences via a `KnowledgeBase` module.

Sources: [gui_agents/s1/core/AgentS.py:152-180](), [gui_agents/s1/core/Manager.py:86-191](), [gui_agents/s1/core/Worker.py:107-198]()

---

## System Architecture

### Component Interaction Diagram

```mermaid
graph TB
    subgraph "Orchestration Layer [gui_agents.s1.core.AgentS]"
        AgentS["GraphSearchAgent"]
        Predict["predict()"]
    end
    
    subgraph "Planning [gui_agents.s1.core.Manager]"
        Manager["Manager"]
        GenPlan["_generate_step_by_step_plan()"]
        GenDAG["_generate_dag()"]
    end
    
    subgraph "Execution [gui_agents.s1.core.Worker]"
        Worker["Worker"]
        NextAction["generate_next_action()"]
        Reflect["reflection_agent"]
    end
    
    subgraph "Memory & Knowledge [gui_agents.s1.core.Knowledge]"
        KB["KnowledgeBase"]
        Embed["OpenAIEmbeddingEngine"]
        Search["_search (LLM/Perplexica)"]
    end
    
    subgraph "Platform Abstraction [gui_agents.s1.aci.ACI]"
        ACI["ACI Interface"]
        Ground["linearize_and_annotate_tree()"]
    end

    Predict --> GenPlan
    GenPlan --> GenDAG
    GenDAG --> Worker
    Worker --> NextAction
    NextAction --> ACI
    NextAction --> Reflect
    GenPlan --> KB
    NextAction --> KB
    KB --> Embed
    KB --> Search
```

**Figure 1: GraphSearchAgent Internal Component Architecture**

This diagram illustrates the separation of concerns between the `Manager` (planning) and `Worker` (execution) within the S1 architecture. The `KnowledgeBase` provides shared context to both.

Sources: [gui_agents/s1/core/AgentS.py:152-180](), [gui_agents/s1/core/Manager.py:53-55](), [gui_agents/s1/core/Worker.py:71-75]()

---

## Core Components

### GraphSearchAgent Class

The `GraphSearchAgent` class (in `gui_agents/s1/core/AgentS.py`) orchestrates the lifecycle of a task. It maintains state variables such as `completed_tasks`, `current_subtask`, and `failure_feedback`.

**Key Initialization Logic:**
The agent automatically downloads the version-specific knowledge base if it doesn't exist locally using `download_kb_data(version="s1", ...)`.

Sources: [gui_agents/s1/core/AgentS.py:82-150]()

### Manager (Planner)

The `Manager` (in `gui_agents/s1/core/Manager.py`) is responsible for high-level strategy.
-   **Plan Generation**: Uses `PROCEDURAL_MEMORY.MANAGER_PROMPT` to turn a task into a natural language plan.
-   **DAG Translation**: Uses `PROCEDURAL_MEMORY.DAG_TRANSLATOR_PROMPT` to convert the plan into a structured `Dag` of `Node` objects.
-   **Knowledge Fusion**: Combines web search results (via `Perplexica`) and narrative memory into the task instruction.

Sources: [gui_agents/s1/core/Manager.py:40-55](), [gui_agents/s1/core/Manager.py:125-139]()

### Worker (Executor)

The `Worker` (in `gui_agents/s1/core/Worker.py`) executes individual subtasks.
-   **Action Loop**: Generates a single Python code block per step.
-   **Procedural Memory**: Dynamically constructs the worker prompt by inspecting the `grounding_agent` for methods decorated with `is_agent_action`.
-   **Reflection**: If `enable_reflection` is True, it uses a `reflection_agent` to analyze the trajectory and provide feedback on failures.

Sources: [gui_agents/s1/core/Worker.py:62-69](), [gui_agents/s1/core/Worker.py:163-181](), [gui_agents/s1/core/ProceduralMemory.py:20-28]()

---

## Knowledge and Memory Systems

### KnowledgeBase Module

The `KnowledgeBase` (in `gui_agents/s1/core/Knowledge.py`) manages three types of data:
1.  **Narrative Memory**: Long-term task-level experiences stored in `narrative_memory.json`.
2.  **Episodic Memory**: Subtask-level execution details in `episodic_memory.json`.
3.  **Embeddings**: Vector representations of tasks for similarity search, managed by `OpenAIEmbeddingEngine`.

Sources: [gui_agents/s1/core/Knowledge.py:42-50](), [gui_agents/s1/core/Knowledge.py:154-184]()

### Data Flow: Knowledge Retrieval

```mermaid
graph LR
    subgraph "Query Input"
        Task["Task Instruction"]
        Obs["UI Observation"]
    end
    
    subgraph "Processing [gui_agents.s1.core.Knowledge]"
        Formulate["formulate_query()"]
        Embed["get_embeddings()"]
        Sim["cosine_similarity()"]
    end
    
    subgraph "Sources"
        Narrative["Narrative Memory"]
        Episodic["Episodic Memory"]
        Web["Perplexica / LLM Search"]
    end
    
    Task --> Formulate
    Obs --> Formulate
    Formulate --> Web
    Task --> Embed
    Embed --> Sim
    Sim --> Narrative
    Sim --> Episodic
```

**Figure 2: Knowledge Retrieval Data Flow**

Sources: [gui_agents/s1/core/Knowledge.py:63-113](), [gui_agents/s1/core/Knowledge.py:181-184]()

---

## Grounding and Execution

### Accessibility Tree Processing

GraphSearchAgent relies on a "simplified accessibility tree". The ACI (Agent-Computer Interface) performs the following:
-   **Linearization**: Converts the complex `UIElement` tree into a text format the LLM can process.
-   **Annotation**: Maps UI elements to specific IDs used in generated code.

Sources: [gui_agents/s1/core/Manager.py:93-94](), [gui_agents/s1/core/Worker.py:183]()

### Procedural Memory Construction

The system uses `PROCEDURAL_MEMORY.construct_worker_procedural_memory` to build the LLM's system prompt. It uses Python's `inspect` module to find available actions on the ACI class, ensuring the agent only uses valid API methods.

Sources: [gui_agents/s1/core/ProceduralMemory.py:7-29]()

### Action Format

The `Worker` is instructed to return a single line of Python code inside a markdown block:
```python
agent.click(123, 456, "left")
```
The agent also supports `agent.done()` to signal completion and `agent.fail()` if a task is impossible.

Sources: [gui_agents/s1/core/ProceduralMemory.py:41-54]()

---

## Configuration Reference

### Key Parameters in AgentS.py

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `engine_params` | Dict | - | Configuration for LLM (API keys, model name) |
| `platform` | str | `platform.system()` | Target OS (macos, linux, windows) |
| `observation_type` | str | "mixed" | Input modality (a11y_tree, screenshot) |
| `search_engine` | str | "perplexica" | External search provider |
| `kb_release_tag` | str | "v0.2.2" | GitHub release version for initial KB |

Sources: [gui_agents/s1/core/AgentS.py:85-108]()

---

# Page: Platform-Specific ACI Implementations

# Platform-Specific ACI Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s1/aci/LinuxOSACI.py](gui_agents/s1/aci/LinuxOSACI.py)
- [gui_agents/s1/aci/MacOSACI.py](gui_agents/s1/aci/MacOSACI.py)
- [gui_agents/s1/aci/WindowsOSACI.py](gui_agents/s1/aci/WindowsOSACI.py)

</details>



## Purpose and Scope

This document describes the platform-specific Agent-Computer Interface (ACI) implementations used by AgentS1 (GraphSearchAgent). These implementations provide native accessibility tree access for macOS, Windows, and Linux systems through platform-specific APIs. Unlike the `OSWorldACI` used in later agent versions (see [4.1]()), these ACIs directly interact with operating system accessibility frameworks to extract UI element hierarchies and metadata.

For information about the GraphSearchAgent architecture that uses these ACIs, see [8.1](). For general ACI concepts and action primitives, see [4]().

---

## Architecture Overview

### Platform-Specific ACI Class Hierarchy

```mermaid
graph TB
    subgraph "Platform Detection Layer"
        PlatformSys["platform.system()"]
        DetectMac["'Darwin'"]
        DetectWin["'Windows'"]
        DetectLin["'Linux'"]
    end
    
    subgraph "ACI Implementations"
        MacOSACI["MacOSACI<br/>gui_agents.s1.aci.MacOSACI"]
        WindowsACI["WindowsACI<br/>gui_agents.s1.aci.WindowsOSACI"]
        LinuxACI["LinuxACI<br/>gui_agents.s1.aci.LinuxOSACI"]
    end
    
    subgraph "Native Accessibility Bridges"
        AppKit["AppKit / ApplicationServices<br/>(macOS)"]
        PyWinAuto["pywinauto / win32gui<br/>(Windows)"]
        PyATSPI["pyatspi<br/>(Linux)"]
    end
    
    subgraph "Common ACI Base"
        ACIBase["ACI Base Class<br/>gui_agents.s1.aci.ACI"]
    end
    
    PlatformSys --> DetectMac
    PlatformSys --> DetectWin
    PlatformSys --> DetectLin
    
    DetectMac --> MacOSACI
    DetectWin --> WindowsACI
    DetectLin --> LinuxACI
    
    MacOSACI -- "inherits" --> ACIBase
    WindowsACI -- "inherits" --> ACIBase
    LinuxACI -- "inherits" --> ACIBase
    
    MacOSACI --> AppKit
    WindowsACI --> PyWinAuto
    LinuxACI --> PyATSPI
```

**Sources:** [gui_agents/s1/aci/MacOSACI.py:10-18](), [gui_agents/s1/aci/WindowsOSACI.py:11-17](), [gui_agents/s1/aci/LinuxOSACI.py:10-21]()

---

## LinuxACI Implementation

### Overview
The `LinuxACI` class provides accessibility tree access for Linux systems (specifically Ubuntu) through AT-SPI (Assistive Technology Service Provider Interface), accessed via the `pyatspi` library [gui_agents/s1/aci/LinuxOSACI.py:15-16]().

### Key Functions and Logic
*   **Initialization**: Configures namespace URIs for accessibility attributes based on the `vm_version` ("old" vs "new") [gui_agents/s1/aci/LinuxOSACI.py:87-95]().
*   **Active App Detection**: Uses `wmctrl` to find and maximize the target application window via `app_setup_code` [gui_agents/s1/aci/LinuxOSACI.py:62-79]().
*   **Tree Filtering**: The `filter_nodes` method traverses the XML-based accessibility tree and excludes non-interactive tags like `panel`, `window`, and `filler` [gui_agents/s1/aci/LinuxOSACI.py:140-144]().
*   **Coordinate Extraction**: Extracts screen coordinates from the `screencoord` attribute within the `component_ns` namespace [gui_agents/s1/aci/LinuxOSACI.py:150-153]().

### Data Flow: Linux AT-SPI to Linearized Tree
```mermaid
graph LR
    subgraph "Native Linux Space"
        AT["pyatspi.Accessible"]
        XML["XML String (obs['accessibility_tree'])"]
    end

    subgraph "LinuxACI Processing"
        ETree["ET.fromstring()"]
        Filter["filter_nodes()"]
        Linear["linearize_tree()"]
    end

    subgraph "Output"
        TreeStr["Linearized Tree String"]
    end

    XML --> ETree
    ETree --> Filter
    Filter --> Linear
    Linear --> TreeStr
```

**Sources:** [gui_agents/s1/aci/LinuxOSACI.py:98-109](), [gui_agents/s1/aci/LinuxOSACI.py:140-169]()

---

## MacOSACI Implementation

### Overview
The `MacOSACI` class interfaces with macOS via `AppKit` and `ApplicationServices` [gui_agents/s1/aci/MacOSACI.py:11-16](). It relies on the `AXUIElement` API to query UI hierarchies.

### Implementation Details
*   **Application Search**: Scans `/System/Applications` and `/Applications` to build a list of available apps [gui_agents/s1/aci/MacOSACI.py:40-42]().
*   **Node Preservation**: The `preserve_nodes` method recursively traverses the accessibility tree, extracting `AXPosition`, `AXSize`, `AXTitle`, and `AXDescription` attributes [gui_agents/s1/aci/MacOSACI.py:57-97]().
*   **OCR Integration**: If OCR is enabled, it calls `extract_elements_from_screenshot` which sends the image to an external server defined in `OCR_SERVER_ADDRESS` [gui_agents/s1/aci/MacOSACI.py:110-123]().
*   **Element Merging**: Uses `box_iou` to compare OCR-detected elements with native accessibility nodes, adding OCR elements only if they don't significantly overlap (IOU < 0.1) [gui_agents/s1/aci/MacOSACI.py:135-185]().

**Sources:** [gui_agents/s1/aci/MacOSACI.py:38-50](), [gui_agents/s1/aci/MacOSACI.py:130-151]()

---

## WindowsACI Implementation

### Overview
The `WindowsACI` class provides accessibility tree access for Windows systems through Microsoft UI Automation or MSAA APIs, utilizing `pywinauto`, `win32gui`, and `win32process` [gui_agents/s1/aci/WindowsOSACI.py:11-15]().

### Implementation Details
*   **Active Window Retrieval**: Uses `win32gui.GetForegroundWindow()` to identify the currently active window and wraps it as a `pywinauto` object [gui_agents/s1/aci/WindowsOSACI.py:191-193]().
*   **Tree Linearization**: The `linearize_and_annotate_tree` method converts the `pywinauto` element hierarchy into a tab-separated string format containing IDs, tags, names, and text [gui_agents/s1/aci/WindowsOSACI.py:186-215]().
*   **OCR Fallback**: Similar to MacOS, it uses `add_ocr_elements` to supplement the native tree with text detected via OCR for elements that lack proper accessibility metadata [gui_agents/s1/aci/WindowsOSACI.py:104-123]().

**Sources:** [gui_agents/s1/aci/WindowsOSACI.py:42-52](), [gui_agents/s1/aci/WindowsOSACI.py:186-200]()

---

## Common Features Across Implementations

### UIElement Integration
While each platform uses different native objects, they are often wrapped in a consistent `UIElement` interface to provide:
1.  `get_current_applications(obs)`: Static method to list apps [gui_agents/s1/aci/MacOSACI.py:45]().
2.  `get_top_app(obs)`: Static method to identify the foreground application [gui_agents/s1/aci/WindowsOSACI.py:52]().

### Agent Action Primitives
All classes utilize the `@agent_action` decorator to mark methods that the agent can invoke [gui_agents/s1/aci/LinuxOSACI.py:48-50](). These methods typically generate `pyautogui` code for execution.

### Coordinate Mapping
The ACIs handle the transformation from native coordinate systems to screen-space coordinates. For example, in `MacOSACI`, native `AXPosition` and `AXSize` objects are parsed into standard `(x, y, w, h)` tuples [gui_agents/s1/aci/MacOSACI.py:65-86]().

### OCR-Accessibility Fusion Logic
The system uses an IOU-based algorithm to merge native accessibility nodes with OCR results:

```mermaid
graph TD
    Start["Start Merge"] --> GetNative["Get Native Nodes (preserved_nodes)"]
    GetNative --> GetOCR["Call extract_elements_from_screenshot()"]
    GetOCR --> CalcIOU["Calculate box_iou(tree_bboxes, ocr_bboxes)"]
    CalcIOU --> CheckOverlap{"Max IOU < 0.1?"}
    CheckOverlap -- "Yes" --> AddNode["Add OCR element to linearized_tree"]
    CheckOverlap -- "No" --> SkipNode["Discard OCR element (redundant)"]
    AddNode --> Finish["Return Augmented Tree"]
    SkipNode --> Finish
```

**Sources:** [gui_agents/s1/aci/MacOSACI.py:130-185](), [gui_agents/s1/aci/WindowsOSACI.py:104-184]()

---

# Page: Evaluation Frameworks

# Evaluation Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/cli_app.py](gui_agents/s2/cli_app.py)
- [osworld_setup/s2/run.py](osworld_setup/s2/run.py)
- [osworld_setup/s3/run.py](osworld_setup/s3/run.py)

</details>



## Purpose and Scope

This document describes the evaluation infrastructure used to test Agent-S systems against benchmark environments like OSWorld and WindowsAgentArena. It covers the evaluation scripts, execution flow, parallel evaluation capabilities, result logging, and configuration parameters. For specific benchmark setup instructions, see [OSWorld Benchmark Integration](#9.1) and [WindowsAgentArena Setup](#9.2). For information about Azure deployment for parallel evaluation, see [Parallel Evaluation and Azure Deployment](#9.3).

## Evaluation Architecture Overview

The evaluation framework consists of three main components:

1. **Evaluation orchestration scripts** - Manage test execution, process distribution, and result collection.
2. **Single example execution functions** - Handle the core evaluation loop for individual tasks.
3. **Environment integration** - Interface with benchmark platforms (OSWorld, WindowsAgentArena).

The framework supports both single-environment and parallel multi-environment evaluation modes, with automatic task distribution and result aggregation.

**Evaluation Script Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        run["run.py<br/>Parallel Evaluation"]
        run_local["run_local.py<br/>Single Environment"]
        cli_app_s3["cli_app.py<br/>S3 Interactive CLI"]
        cli_app_s2["cli_app.py<br/>S2 Interactive CLI"]
    end
    
    subgraph "Execution Logic"
        lib_run_single["lib_run_single.py<br/>run_single_example"]
        run_agent_s3["run_agent<br/>S3 CLI loop"]
        run_agent_s2["run_agent<br/>S2 CLI loop"]
    end
    
    subgraph "Agent System"
        agent_s3["AgentS3<br/>predict"]
        agent_s2["AgentS2<br/>predict"]
        grounding_os["OSWorldACI<br/>Grounding"]
    end
    
    subgraph "Environment"
        desktop_env["DesktopEnv<br/>step, reset, evaluate"]
        controller["Controller<br/>start_recording, end_recording"]
        pyautogui["PyAutoGUI<br/>Direct execution"]
    end
    
    subgraph "Outputs"
        traj["traj.jsonl<br/>Action Trajectory"]
        result["result.txt<br/>Success Score"]
        screenshots["step_N.png<br/>Screenshots"]
        recording["recording.mp4<br/>Video"]
        logs["logs/<br/>Debug Logs"]
    end
    
    run --> lib_run_single
    run_local --> lib_run_single
    cli_app_s3 --> run_agent_s3
    cli_app_s2 --> run_agent_s2
    
    lib_run_single --> agent_s3
    lib_run_single --> agent_s2
    run_agent_s3 --> agent_s3
    run_agent_s2 --> agent_s2
    
    agent_s3 --> grounding_os
    agent_s2 --> grounding_os
    
    lib_run_single --> desktop_env
    run_agent_s3 --> pyautogui
    run_agent_s2 --> pyautogui
    
    desktop_env --> controller
    
    lib_run_single --> traj
    lib_run_single --> result
    lib_run_single --> screenshots
    
    run_agent_s3 --> logs
    run_agent_s2 --> logs
    
    controller --> recording
```

Sources: [osworld_setup/s2/run.py:1-218](), [osworld_setup/s3/run.py:1-133](), [gui_agents/s2/cli_app.py:1-216]()

## Interactive CLI Applications

In addition to benchmark evaluation scripts, the framework provides interactive CLI applications for testing agents locally on real desktop environments.

### CLI App Architecture

**CLI Application Flow**

```mermaid
graph TB
    subgraph "User Interface"
        main["main"]
        input["User Input Query"]
        permission["show_permission_dialog"]
        signal_h["signal_handler"]
    end
    
    subgraph "Agent Execution"
        run_agent_func["run_agent"]
        agent_predict["agent.predict"]
        exec_code["exec code"]
    end
    
    subgraph "Screen Capture"
        pyautogui_screenshot["pyautogui.screenshot"]
        scale["scale_screen_dimensions"]
    end
    
    subgraph "State Management"
        paused["Global paused flag"]
        get_char["get_char"]
    end
    
    subgraph "Logging"
        logger_setup["Logger Setup"]
        log_files["logs/normal, debug, sdebug"]
    end
    
    main --> input
    input --> run_agent_func
    
    run_agent_func --> paused
    paused -->|Check| pyautogui_screenshot
    pyautogui_screenshot --> scale
    scale --> agent_predict
    agent_predict --> permission
    permission --> exec_code
    exec_code --> run_agent_func
    
    signal_h --> paused
    paused --> get_char
    
    logger_setup --> log_files
    run_agent_func --> log_files
```

Sources: [gui_agents/s2/cli_app.py:20-216]()

### Pause/Resume Mechanism

The CLI apps implement a pause/resume mechanism via signal handlers to allow interactive debugging:

| Component | File Location | Description |
|-----------|---------------|-------------|
| `signal_handler()` | [gui_agents/s2/cli_app.py:48-83]() | Handles Ctrl+C for pause/resume |
| `paused` flag | [gui_agents/s2/cli_app.py:20]() | Global state for pause status |
| `get_char()` | [gui_agents/s2/cli_app.py:23-45]() | Platform-specific single char input |
| Check loops | [gui_agents/s2/cli_app.py:161, 178, 212]() | Pauses before action/observation |

The signal handler allows users to:
- Press Ctrl+C once to pause execution.
- Press Ctrl+C again to quit.
- Press Esc to resume execution.

Sources: [gui_agents/s2/cli_app.py:48-83, 161-213]()

### CLI Execution Loop

The `run_agent()` function implements the core execution loop using `pyautogui` for local interaction:

```python
def run_agent(agent, instruction: str, scaled_width: int, scaled_height: int):
    global paused
    obs = {}
    for step in range(15):
        while paused: time.sleep(0.1) # Check pause state
        
        screenshot = pyautogui.screenshot()
        screenshot = screenshot.resize((scaled_width, scaled_height), Image.LANCZOS)
        # ... process screenshot bytes ...
        
        info, code = agent.predict(instruction=instruction, observation=obs)
        
        if "done" in code[0].lower(): break
        
        while paused: time.sleep(0.1)
        exec(code[0]) # Execute action directly on host
```

Sources: [gui_agents/s2/cli_app.py:154-216]()

## Parallel Evaluation with Multiprocessing

The `osworld_setup/s3/run.py` script implements parallel evaluation across multiple environments using Python's `multiprocessing` module.

### Parallel Execution Flow

The system distributes tasks across multiple worker processes:

1. **Task Distribution**: `distribute_tasks()` converts test metadata into a list of `(domain, example_id)` tuples [osworld_setup/s3/run.py:56-61]().
2. **Queue Population**: Tasks are added to a `multiprocessing.Queue()` [osworld_setup/s3/run.py:139]().
3. **Worker Creation**: Worker processes are spawned, each running `run_env_tasks()` [osworld_setup/s3/run.py:80]().
4. **Environment Isolation**: Each worker instantiates its own `DesktopEnv`, `OSWorldACI`, and `AgentS3` [osworld_setup/s3/run.py:107-133]().
5. **Result Aggregation**: Workers append results to a shared `Manager().list()` for final reporting [osworld_setup/s3/run.py:172]().

Sources: [osworld_setup/s3/run.py:56-172]()

## Child Pages

For detailed information on specific evaluation components, refer to the following pages:

*   **[OSWorld Benchmark Integration](#9.1)**: Details on `DesktopEnv` setup and cross-platform task evaluation.
*   **[WindowsAgentArena Setup](#9.2)**: Comprehensive guide for VM configuration and Windows golden images.
*   **[Parallel Evaluation and Azure Deployment](#9.3)**: Infrastructure for scalable benchmarking using Azure and multi-process execution.
*   **[Evaluation Scripts and Result Processing](#9.4)**: Deep dive into `lib_run_single.py`, `traj.jsonl` logging, and result aggregation.

## Configuration Parameters

The evaluation scripts accept various configuration arguments for models and environments:

| Parameter | Type | Purpose | File Location |
|-----------|------|---------|---------------|
| `--model` | str | Main generation model (e.g., gpt-4o) | [osworld_setup/s2/run.py:96]() |
| `--grounding_model` | str | Model used for visual grounding | [osworld_setup/s2/run.py:128]() |
| `--path_to_vm` | str | Path to the VM image or identifier | [osworld_setup/s2/run.py:70]() |
| `--max_steps` | int | Maximum steps per task (default 15) | [osworld_setup/s2/run.py:86]() |
| `--action_space` | str | Type of action space (e.g., pyautogui) | [osworld_setup/s2/run.py:75]() |

Sources: [osworld_setup/s2/run.py:64-157]()

---

# Page: OSWorld Benchmark Integration

# OSWorld Benchmark Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osworld_setup/s1/OSWorld.md](osworld_setup/s1/OSWorld.md)
- [osworld_setup/s1/run.py](osworld_setup/s1/run.py)
- [osworld_setup/s2/OSWorld.md](osworld_setup/s2/OSWorld.md)
- [osworld_setup/s3/lib_run_single.py](osworld_setup/s3/lib_run_single.py)
- [osworld_setup/s3/run.py](osworld_setup/s3/run.py)

</details>



## Purpose and Scope

This document describes how Agent-S integrates with the OSWorld benchmark for evaluating agent performance on cross-platform desktop automation tasks. OSWorld is a comprehensive benchmark environment that provides virtualized desktop environments (Ubuntu VMs) with pre-configured applications and standardized evaluation tasks.

This page covers the evaluation infrastructure, scripts, and workflows specific to OSWorld integration across different agent versions (S1, S2, S3). For information about Agent-S architecture itself, see [AgentS3 System](3) and [AgentS2.5 System](7). For Windows-specific evaluation, see [WindowsAgentArena Setup](9.2). For parallel deployment infrastructure, see [Parallel Evaluation and Azure Deployment](9.3).

Sources: [osworld_setup/s1/run.py:1-20](), [osworld_setup/s3/run.py:1-25]()

---

## OSWorld Benchmark Overview

OSWorld is a standardized benchmark for evaluating GUI automation agents on realistic desktop tasks. It provides:

- **Virtualized Desktop Environments**: Ubuntu VMs with pre-installed applications.
- **Standardized Task Configurations**: JSON-based task definitions with setup/evaluation scripts.
- **Multi-Domain Coverage**: Tasks spanning OS operations, web browsing, office applications, multimedia, and development tools.
- **Automated Evaluation**: Programmatic success/failure assessment for each task using a `DesktopEnv` abstraction [osworld_setup/s1/run.py:172-180]().
- **Trajectory Recording**: Visual evidence and action capture in `traj.jsonl` [osworld_setup/s3/lib_run_single.py:65-69]().

Agent-S3 achieves significant success rates on OSWorld, often utilizing `OSWorldACI` for visual grounding [osworld_setup/s3/run.py:105-128]().

Sources: [osworld_setup/s1/OSWorld.md:20-58](), [osworld_setup/s3/run.py:90-120](), [osworld_setup/s3/lib_run_single.py:45-73]()

---

## Integration Architecture

The integration bridges the Agent-S framework with the OSWorld `DesktopEnv` through specific runner scripts and grounding agents.

```mermaid
graph TB
    subgraph "Evaluation Scripts"
        RunS1["osworld_setup/s1/run.py<br/>Agent-S1 Runner"]
        RunS3["osworld_setup/s3/run.py<br/>Agent-S3 Parallel Runner"]
        LibRun["osworld_setup/s3/lib_run_single.py<br/>Core Execution Logic"]
    end
    
    subgraph "Agent-S Components"
        AgentS3["AgentS3<br/>gui_agents.s3.agents.agent_s"]
        GraphSearch["GraphSearchAgent<br/>gui_agents.s1.core.AgentS"]
        OSWorldACI["OSWorldACI<br/>gui_agents.s3.agents.grounding"]
        LinuxACI["LinuxACI<br/>gui_agents.s1.aci.LinuxOSACI"]
    end
    
    subgraph "OSWorld Infrastructure"
        DesktopEnv["DesktopEnv<br/>desktop_env.desktop_env"]
        VM["Ubuntu VM<br/>VMWare Workstation Pro"]
    end
    
    RunS1 --> GraphSearch
    RunS1 --> LinuxACI
    RunS3 --> AgentS3
    RunS3 --> OSWorldACI
    
    RunS1 --> LibRun
    RunS3 --> LibRun
    
    LibRun --> DesktopEnv
    DesktopEnv --> VM
```

**Integration Flow:**
1. The runner script (e.g., `run.py`) initializes the agent and the environment [osworld_setup/s3/run.py:107-133]().
2. Tasks are distributed from `test_all.json` metadata [osworld_setup/s3/run.py:56-61]().
3. `lib_run_single.py` manages the loop of observation, prediction, and execution [osworld_setup/s3/lib_run_single.py:36-73]().
4. Observations are pulled from the VM via `env._get_obs()` [osworld_setup/s3/lib_run_single.py:23]().
5. Actions are executed via `env.step(action)` which typically uses `pyautogui` primitives [osworld_setup/s3/lib_run_single.py:41]().

Sources: [osworld_setup/s1/run.py:160-180](), [osworld_setup/s3/run.py:80-136](), [osworld_setup/s3/lib_run_single.py:12-41]()

---

## DesktopEnv Abstraction Layer

The `DesktopEnv` class provides a unified interface for interacting with virtualized desktop environments.

### DesktopEnv Initialization

**Key Parameters in Integration:**

| Parameter | Source | Description |
|-----------|--------|-------------|
| `path_to_vm` | `args.path_to_vm` | Path to the `.vmx` file for VMWare [osworld_setup/s2/OSWorld.md:83-94](). |
| `action_space` | `args.action_space` | Usually `"pyautogui"` for OSWorld [osworld_setup/s1/run.py:77-78](). |
| `require_a11y_tree`| `args.observation_type` | Boolean flag to enable accessibility tree parsing [osworld_setup/s3/run.py:116-117](). |
| `snapshot_name` | `DesktopEnv` param | The specific VM state to restore before each task [osworld_setup/s2/OSWorld.md:113](). |

### Observation and Action Flow

```mermaid
graph LR
    subgraph "Agent-S (Code Entity Space)"
        Agent["AgentS3.predict()"]
        ACI["OSWorldACI.generate_action()"]
    end
    
    subgraph "OSWorld (Code Entity Space)"
        Env["DesktopEnv.step()"]
        Obs["DesktopEnv._get_obs()"]
    end
    
    Obs -- "screenshot / a11y_tree" --> Agent
    Agent -- "Natural Language Intent" --> ACI
    ACI -- "pyautogui code string" --> Env
    Env -- "reward / done" --> Agent
```

Sources: [osworld_setup/s3/run.py:107-128](), [osworld_setup/s3/lib_run_single.py:23-41](), [osworld_setup/s2/OSWorld.md:51-57]()

---

## Evaluation Scripts

### S1/S2 Evaluation (Sequential)

The S1 and S2 setup typically uses a sequential runner that iterates through domains and example IDs defined in `test_all.json` [osworld_setup/s1/run.py:182-183]().

**Key logic in `osworld_setup/s1/run.py`:**
- **Agent Setup**: Uses `GraphSearchAgent` with `LinuxACI` [osworld_setup/s1/run.py:157-170]().
- **Task Loop**: Iterates through `test_all_meta` and calls `lib_run_single.run_single_example` [osworld_setup/s1/run.py:182-214]().

### S3 Parallel Evaluation

The S3 implementation uses `multiprocessing` to run multiple `DesktopEnv` instances simultaneously [osworld_setup/s3/run.py:15]().

**Parallel Features:**
- **Task Queue**: `distribute_tasks` flattens the domain/ID structure into a `Queue` [osworld_setup/s3/run.py:56-61]().
- **Signal Handling**: `process_signal_handler` ensures environments are closed gracefully on interrupt [osworld_setup/s3/run.py:64-77]().
- **Shared Scores**: Uses `multiprocessing.Manager` to collect results across processes [osworld_setup/s3/run.py:83]().

Sources: [osworld_setup/s1/run.py:157-214](), [osworld_setup/s3/run.py:15-136]()

---

## Single Example Execution Flow

The `run_single_example` function in `lib_run_single.py` encapsulates the interaction loop for a single task.

1. **Reset**: Restores the VM to the snapshot and clears agent state [osworld_setup/s3/lib_run_single.py:17-21]().
2. **Wait**: Sleeps for 60 seconds to allow the OS to stabilize after snapshot restoration [osworld_setup/s3/lib_run_single.py:22]().
3. **Observation**: Captures the initial `step_0.png` [osworld_setup/s3/lib_run_single.py:25-26]().
4. **Predict-Step Loop**:
    - Agent generates `actions` (list of strings) based on the `instruction` and current `obs` [osworld_setup/s3/lib_run_single.py:37]().
    - Each action is executed via `env.step(action)` [osworld_setup/s3/lib_run_single.py:41]().
    - Success is checked via the `done` flag [osworld_setup/s3/lib_run_single.py:70-72]().
5. **Evaluation**: Calls `env.evaluate()` to trigger the OSWorld internal success check [osworld_setup/s3/lib_run_single.py:74]().

Sources: [osworld_setup/s3/lib_run_single.py:12-81]()

---

## Best Practices and Troubleshooting

### Environment Management
- **Lock Files**: VMWare creates `.lck` folders that must be deleted if the VM process crashes, or `DesktopEnv` will fail to power on the VM [osworld_setup/s2/OSWorld.md:72-73]().
- **Snapshot Usage**: `DesktopEnv` restores the `snapshot_name` on every `reset()`. Users must ensure the snapshot exists in VMWare [osworld_setup/s2/OSWorld.md:113-115]().

### PyAutoGUI Issues
- **Shift Characters**: There is a known issue in OSWorld's Ubuntu environment where `pyautogui` fails to type certain characters like `<`. A manual patch to `pyautogui/__init__.py` inside the VM is recommended to remove these characters from the `isShiftCharacter` set [osworld_setup/s2/OSWorld.md:99-109]().

### Result Outputs
The evaluation generates a result directory structure:
- `traj.jsonl`: Step-by-step logs of agent thoughts, actions, and rewards [osworld_setup/s3/lib_run_single.py:65-69]().
- `step_N.png`: Screenshots for every action taken [osworld_setup/s3/lib_run_single.py:46-52]().
- `result.txt`: The final float score from `env.evaluate()` [osworld_setup/s3/lib_run_single.py:77-80]().

Sources: [osworld_setup/s2/OSWorld.md:72-118](), [osworld_setup/s3/lib_run_single.py:45-81]()

---

# Page: WindowsAgentArena Setup

# WindowsAgentArena Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WAA_setup.md](WAA_setup.md)
- [gui_agents/s1/WindowsAgentArena.md](gui_agents/s1/WindowsAgentArena.md)
- [images/waa_setup/fig1.png](images/waa_setup/fig1.png)
- [images/waa_setup/fig2.png](images/waa_setup/fig2.png)

</details>



## Purpose and Scope

This document provides detailed instructions for setting up the WindowsAgentArena (WAA) evaluation environment to run Agent-S agents. WindowsAgentArena is a benchmark environment that provides Windows desktop VMs for evaluating GUI automation agents. This page covers the complete setup process including initial environment configuration, fixing common issues, creating golden VM images, and integrating Agent-S code.

For general evaluation framework concepts, see [Evaluation Frameworks](#9). For parallel Azure deployment, see [Parallel Evaluation and Azure Deployment](#9.3). For running evaluations and processing results, see [Evaluation Scripts and Result Processing](#9.4).

---

## Overview of WindowsAgentArena

WindowsAgentArena provides a containerized Windows VM environment accessed through a web VNC interface on port 8006. The environment runs on Proxmox VE and uses Docker containers to orchestrate evaluation runs.

### System Architecture and File Locations

```mermaid
graph TB
    subgraph "Host System"
        Docker["Docker Runtime"]
        Proxmox["Proxmox VE<br/>VM Manager"]
    end
    
    subgraph "WAA Docker Containers"
        WinArena["winarena Container<br/>src/win-arena-container/"]
        Perplexica["perplexica Container<br/>Port 3001"]
    end
    
    subgraph "WAA Client Code"
        RunPy["run.py<br/>Orchestration"]
        LibRunSingle["lib_run_single.py<br/>Task Executor"]
        MMAgents["mm_agents/<br/>Agent Directory"]
        DesktopEnv["desktop_env/<br/>Environment Interface"]
    end
    
    subgraph "Proxmox VM (Port 8006)"
        WindowsVM["Windows 11 VM"]
        LibreOffice["LibreOffice<br/>C:/Program Files/LibreOffice/"]
        Chrome["Google Chrome"]
        VSCode["VS Code"]
        FlaskServer["Flask Server<br/>desktop_env.server"]
    end
    
    subgraph "Agent-S Integration"
        S1["mm_agents/agent_s/<br/>Agent S1"]
        AgentFile["agent.py<br/>WAA Interface"]
        OCRServer["ocr_server.py"]
    end
    
    Docker --> WinArena
    Docker --> Perplexica
    Proxmox --> WindowsVM
    WinArena --> RunPy
    RunPy --> LibRunSingle
    LibRunSingle --> MMAgents
    MMAgents --> S1
    S1 --> AgentFile
    WinArena --> Perplexica
    DesktopEnv --> FlaskServer
    FlaskServer --> WindowsVM
    WindowsVM --> LibreOffice
    WindowsVM --> Chrome
    WindowsVM --> VSCode
```

**Sources:** [WAA_setup.md:1-23](), [gui_agents/s1/WindowsAgentArena.md:1-11]()

### Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant RunLocal["run-local.sh"]
    participant RunPy["run.py"]
    participant LibRunSingle["lib_run_single.py"]
    participant AgentS["agent.py<br/>GraphSearchAgent"]
    participant OCR["ocr_server.py"]
    participant FlaskServer["desktop_env.server<br/>Flask API"]
    participant WindowsVM["Windows 11 VM"]
    
    User->>RunLocal: "Execute ./run-local.sh --agent agent_s"
    RunLocal->>RunPy: "python run.py"
    RunPy->>LibRunSingle: "Initialize environment"
    LibRunSingle->>AgentS: "Instantiate GraphSearchAgent"
    
    loop "For each step"
        LibRunSingle->>FlaskServer: "GET /screenshot"
        FlaskServer->>WindowsVM: "Capture screen"
        WindowsVM-->>LibRunSingle: "screenshot.png"
        LibRunSingle->>AgentS: "predict(observation)"
        AgentS->>OCR: "Request OCR processing"
        OCR-->>AgentS: "Text & Bounding Boxes"
        AgentS-->>LibRunSingle: "action"
        LibRunSingle->>FlaskServer: "POST /execute with action"
        FlaskServer->>WindowsVM: "Execute via PyAutoGUI"
    end
```

**Sources:** [WAA_setup.md:9-22](), [gui_agents/s1/WindowsAgentArena.md:17-26]()

---

## Initial WAA Setup

### Prerequisites

Follow the official [WindowsAgentArena README](https://github.com/microsoft/WindowsAgentArena) to complete the base setup. **Note:** Use development mode while preparing the image as instructed in their documentation [gui_agents/s1/WindowsAgentArena.md:4-4]().

1. Install Docker and Docker Compose
2. Install Proxmox VE
3. Set up the Windows 11 VM template
4. Configure networking and port forwarding
5. Run initial setup scripts

### Script Chain and File Structure

| File Path | Purpose | Key Responsibilities |
|-----------|---------|---------------------|
| `run-local.sh` | Entry point | Sets `agent=`, `model=`, `task_id=` parameters [WAA_setup.md:13-17]() |
| `run.py` | Agent instantiation | Imports agent from `mm_agents/` [WAA_setup.md:19-20]() |
| `lib_run_single.py` | Task execution loop | Calls `agent.predict()`, captures screenshots [WAA_setup.md:46-46]() |
| `tools_config.json` | App download URLs | Contains links for LibreOffice, Chrome, etc. [WAA_setup.md:37-37]() |

---

## Fixing Environment Issues

### Issue 1: LibreOffice Installation Failure
**Problem:** Links in `tools_config.json` often fail [WAA_setup.md:37-37]().
**Solution:** Access VM via `https://localhost:8006`, manually download LibreOffice, complete setup, and delete `.msi` files [WAA_setup.md:46-48]().

### Issue 2: Browser & IDE Pop-ups
**Solution:** Open Google Chrome, close welcome pop-ups, and set it as the default browser [WAA_setup.md:52-58](). Similarly, dismiss initial VSCode dialogs [WAA_setup.md:60-62]().

### Issue 3: Python UNO Configuration
For agents using `set_cell_values`, the VM must use LibreOffice's Python 3.10+ instead of the default GIMP Python 2.x [WAA_setup.md:68-74]().
1. Add LibreOffice's `python.exe` path to the Windows System "Path" variable [WAA_setup.md:80-84]().
2. Install `pip` using `get-pip.py` for that specific Python version [WAA_setup.md:88-88]().
3. Modify `src/win-arena-container/client/desktop_env/controllers/python.py` line 193 to use the absolute path to LibreOffice's Python [WAA_setup.md:90-97]().

---

## Integrating Agent-S with WAA

### Step-by-Step Integration

#### 1. Deployment Location
Copy the `agent_s` folder from the repository to `WindowsAgentArena/src/win-arena-container/client/mm_agents` [gui_agents/s1/WindowsAgentArena.md:6-7]().

#### 2. File Renaming
Change `GraphSearchAgent.py` to `agent.py` to conform to WAA naming conventions [gui_agents/s1/WindowsAgentArena.md:8-9]().

#### 3. OCR Server Setup
Copy `ocr_server.py` to the `client/` folder and update `start_client.sh` to launch it [gui_agents/s1/WindowsAgentArena.md:10-21]():
```bash
# In WindowsAgentArena/src/win-arena-container/start_client.sh
python ocr_server.py &
```

#### 4. Update Orchestration (`run.py`)
Import `GraphSearchAgent` and add the instantiation logic [gui_agents/s1/WindowsAgentArena.md:23-63]():

```python
elif cfg_args["agent_name"] == "agent_s":
  # Define SOM and Engine parameters
  if args.model.startswith("claude"):
    engine_type = "anthropic"
  elif args.model.startswith("gpt"):
    engine_type = "openai"
  
  agent = GraphSearchAgent(
    engine_params={"engine_type": engine_type, "model": args.model},
    experiment_type='windowsAgentArena',
    temperature=args.temperature
  )
```

#### 5. Execution
Modify `scripts/run-local.sh` to use the new agent [gui_agents/s1/WindowsAgentArena.md:65-70]():
```bash
agent="agent_s"
model="gpt-4o"
```

---

## Perplexica and Networking

Perplexica provides web search capabilities. The `PERPLEXICA_URL` must be accessible from the `winarena` container. On Linux, use the `--add-host=host.docker.internal:host-gateway` flag in `docker run` to allow the container to reach the host service [WAA_setup.md:122-124]().

**Sources:** [WAA_setup.md:1-136](), [gui_agents/s1/WindowsAgentArena.md:1-70]()

---

# Page: Parallel Evaluation and Azure Deployment

# Parallel Evaluation and Azure Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osworld_setup/s2_5/lib_run_single.py](osworld_setup/s2_5/lib_run_single.py)
- [osworld_setup/s2_5/lib_run_single_local.py](osworld_setup/s2_5/lib_run_single_local.py)
- [osworld_setup/s2_5/run.py](osworld_setup/s2_5/run.py)
- [osworld_setup/s2_5/run_local.py](osworld_setup/s2_5/run_local.py)
- [osworld_setup/s3/run.py](osworld_setup/s3/run.py)

</details>



## Purpose and Scope

This document describes the parallel evaluation infrastructure for running Agent-S benchmarks at scale across multiple virtual machine environments simultaneously. The system supports cloud providers (AWS, Azure, GCP) and local virtualization platforms (VMware, VirtualBox, Docker) for distributed execution of OSWorld tasks. 

The infrastructure leverages multi-process execution to manage independent agent-environment pairs, allowing for scalable benchmarking of `AgentS3` and `AgentS2_5` variants.

---

## Parallel Evaluation Architecture

The parallel evaluation system uses Python's `multiprocessing` module to spawn multiple independent worker processes. Each process manages its own `DesktopEnv` instance and agent instance (`AgentS3` or `AgentS2_5`). Tasks are distributed through a shared queue, enabling efficient utilization of multiple VM instances simultaneously.

### System Entity Mapping

The following diagram maps high-level evaluation concepts to specific code entities within the parallel infrastructure.

```mermaid
graph TB
    subgraph "Control Plane"
        Main["Main Process<br/>run.py"]
        Queue["multiprocessing.Queue<br/>task_queue"]
        Dist["distribute_tasks()"]
    end
    
    subgraph "Execution Worker (multiprocessing.Process)"
        Worker["run_env_tasks()"]
        Agent["AgentS3 / AgentS2_5"]
        ACI["OSWorldACI"]
        Env["DesktopEnv"]
    end
    
    subgraph "Data & Persistence"
        SharedScores["multiprocessing.Manager.list<br/>shared_scores"]
        SingleRun["lib_run_single.run_single_example()"]
        Traj["traj.jsonl"]
    end

    Main --> Dist
    Dist --> Queue
    Queue --> Worker
    Worker --> Agent
    Worker --> ACI
    Worker --> Env
    Worker --> SingleRun
    SingleRun --> SharedScores
    SingleRun --> Traj
```

**Sources:** [osworld_setup/s3/run.py:15-133](), [osworld_setup/s2_5/run.py:11-129]()

---

## Main Parallel Execution Entry Point

The `test()` function orchestrates parallel evaluation by creating worker processes and managing task distribution.

```mermaid
graph LR
    Start["test() Entry"]
    DistTasks["distribute_tasks()<br/>Flatten test_all.json"]
    CreateQueue["Manager.Queue()<br/>Populate tasks"]
    SpawnProcs["Spawn num_envs<br/>worker processes"]
    Monitor["Monitor loop<br/>Check p.is_alive()"]
    WaitComplete["Wait for completion<br/>Join processes"]
    Aggregate["Aggregate scores<br/>from shared_scores"]
    
    Start --> DistTasks
    DistTasks --> CreateQueue
    CreateQueue --> SpawnProcs
    SpawnProcs --> Monitor
    Monitor --> WaitComplete
    WaitComplete --> Aggregate
```

| Function | Location | Purpose |
|----------|----------|---------|
| `distribute_tasks()` | [osworld_setup/s3/run.py:56-61]() | Flattens task metadata into (domain, example_id) tuples |
| `test()` | [osworld_setup/s3/run.py:356-454]() | Main orchestration: creates queue, spawns workers, monitors health |
| `run_env_tasks()` | [osworld_setup/s3/run.py:80-136]() | Worker process function that pulls tasks from queue and executes |

**Sources:** [osworld_setup/s3/run.py:56-454](), [osworld_setup/s2_5/run.py:52-454]()

---

## Worker Process Implementation

Each worker process runs `run_env_tasks()`, which initializes an agent and environment, then continuously pulls tasks from the shared queue. The logic is identical for both S3 and S2.5 versions, differing only in the imported agent class.

### Task Execution Flow

```mermaid
sequenceDiagram
    participant Queue as "task_queue"
    participant Worker as "run_env_tasks()"
    participant Agent as "AgentS3 / AgentS2_5"
    participant Env as "DesktopEnv"
    participant LibRun as "lib_run_single"
    
    Worker->>Worker: Initialize OSWorldACI
    Worker->>Agent: Instantiate Agent
    Worker->>Env: Instantiate DesktopEnv
    
    loop Until Queue Empty
        Worker->>Queue: task_queue.get(timeout=5)
        Queue-->>Worker: (domain, example_id)
        Worker->>LibRun: run_single_example(...)
        LibRun->>Agent: agent.predict(instruction, obs)
        LibRun->>Env: env.step(action)
        LibRun->>LibRun: Save traj.jsonl & screenshots
        LibRun-->>Worker: Update shared_scores
    end
    
    Worker->>Env: env.close()
```

The worker initializes the agent and environment once, then reuses them across multiple tasks for efficiency. If an exception occurs during task execution, the worker catches it, records the error in `traj.jsonl`, and continues with the next task [osworld_setup/s3/run.py:173-188]().

**Sources:** [osworld_setup/s3/run.py:80-203](), [osworld_setup/s2_5/run.py:76-203](), [osworld_setup/s2_5/lib_run_single.py:12-80]()

---

## Cloud Provider and Azure Configuration

The system supports multiple cloud and local virtualization providers through the `--provider_name` argument.

| Provider | Value | Configuration Parameters | Notes |
|----------|-------|--------------------------|-------|
| Azure VMs | `azure` | `--provider_name azure` | Cloud-hosted Windows/Linux VMs |
| AWS EC2 | `aws` | `--region`, `IMAGE_ID_MAP` | Uses AMI snapshot based on region and screen size |
| GCP Compute | `gcp` | `--provider_name gcp` | Cloud-hosted VMs |
| VMware | `vmware` | `--path_to_vm` | Local .vmx file path |

### Azure and Cloud Initialization

When deploying to Azure or other providers, `DesktopEnv` is configured with specific parameters:

[osworld_setup/s3/run.py:107-120]()

Key parameters:
- `provider_name`: Selects the virtualization backend (e.g., "azure").
- `snapshot_name`: Pre-configured VM image to clone/start.
- `screen_size`: Resolution (width, height) for display.
- `headless`: Boolean for running without a GUI window on the host.
- `client_password`: SSH/RDP password for VM access, essential for cloud instances [osworld_setup/s3/run.py:119]().

### AWS-Specific Snapshot Resolution
For AWS, the system automatically resolves the `snapshot_name` using `IMAGE_ID_MAP` based on the requested region and screen size [osworld_setup/s3/run.py:91-103]().

**Sources:** [osworld_setup/s3/run.py:80-133](), [osworld_setup/s2_5/run.py:76-129]()

---

## Signal Handling and Graceful Shutdown

The parallel evaluation system implements signal handling to ensure VM resources are released when the main process is interrupted.

### Shutdown Logic

```mermaid
graph TB
    Sig["SIGINT / SIGTERM"]
    Handler["process_signal_handler()"]
    ActiveEnvs["active_environments list"]
    Close["env.close()"]
    Exit["sys.exit(0)"]

    Sig --> Handler
    Handler --> ActiveEnvs
    ActiveEnvs --> Close
    Close --> Exit
```

The `process_signal_handler` iterates through `active_environments` to ensure every `DesktopEnv` is closed properly, preventing "zombie" VM instances in cloud environments like Azure or AWS [osworld_setup/s3/run.py:64-77]().

### Main Process Monitoring
The main process monitors worker health and restarts dead processes to ensure evaluation completes even if a VM connection fails:
[osworld_setup/s3/run.py:402-432]()

**Sources:** [osworld_setup/s3/run.py:64-77](), [osworld_setup/s3/run.py:402-432]()

---

## Result Processing and Resumption

Each task execution creates a dedicated directory with comprehensive output files, including `traj.jsonl`, `result.txt`, and screenshots [osworld_setup/s2_5/lib_run_single.py:46-79]().

### Resumable Evaluation with `get_unfinished()`

The evaluation system supports resuming interrupted runs by skipping tasks that already have a `result.txt` file:

[osworld_setup/s3/run.py:456-490]()

1. Scans the `result_dir` for existing domain/example folders.
2. Checks for the existence of `result.txt`.
3. If missing, it cleans up partial files and marks the task as unfinished.
4. Returns the filtered list to the main loop.

**Sources:** [osworld_setup/s3/run.py:456-490](), [osworld_setup/s2_5/lib_run_single.py:75-79]()

---

## Comparison: Parallel vs. Local Execution

| Feature | Parallel (`run.py`) | Local (`run_local.py`) |
|---------|---------------------|------------------------|
| **Execution Model** | `multiprocessing.Process` | Sequential loop |
| **Concurrency** | Multiple VMs via `--num_envs` | Single VM instance |
| **Task Queue** | Dynamic distribution | Static iteration with `tqdm` |
| **Error Handling** | Process monitoring & restart | Simple try-except |
| **Use Case** | Scalable Benchmarking (Azure/AWS) | Development & Debugging |

The local execution script ([osworld_setup/s2_5/run_local.py:1-421]()) is intended for rapid iteration on single tasks, while the parallel version is the primary tool for generating benchmark results.

**Sources:** [osworld_setup/s3/run.py:1-573](), [osworld_setup/s2_5/run_local.py:1-421]()

---

# Page: Evaluation Scripts and Result Processing

# Evaluation Scripts and Result Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_sets/test_all.json](evaluation_sets/test_all.json)
- [evaluation_sets/test_small_new.json](evaluation_sets/test_small_new.json)
- [osworld_setup/s1/lib_run_single.py](osworld_setup/s1/lib_run_single.py)
- [osworld_setup/s2/lib_run_single.py](osworld_setup/s2/lib_run_single.py)
- [osworld_setup/s3/lib_run_single.py](osworld_setup/s3/lib_run_single.py)

</details>



This document describes the evaluation scripts used to run Agent-S systems against benchmark environments (OSWorld, WindowsAgentArena) and the utilities for processing evaluation results. This covers the orchestration scripts that execute multiple test cases, track progress, and aggregate success metrics across different agent versions (S1, S2, S3).

For information about the OSWorld benchmark environment setup, see [OSWorld Benchmark Integration](#9.1). For WindowsAgentArena configuration, see [WindowsAgentArena Setup](#9.2). For parallel evaluation deployment on Azure, see [Parallel Evaluation and Azure Deployment](#9.3).

## Overview

The evaluation infrastructure consists of two main components:
1. **Orchestration Scripts** (`run.py`) - Manage test execution across multiple examples, handle environment setup, and coordinate result collection.
2. **Execution Libraries** (`lib_run_single.py`) - Execute individual test cases and record detailed trajectories.

The framework supports multiple agent versions, each with a corresponding `lib_run_single.py` implementation tailored to its specific output requirements and logging capabilities.

## Evaluation Script Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        RunS1["run.py (S1)<br/>osworld_setup/s1/"]
        RunS2["run.py (S2)<br/>osworld_setup/s2/"]
        RunS3["run.py (S3)<br/>osworld_setup/s3/"]
    end
    
    subgraph "Configuration"
        TestMeta["test_all.json<br/>{domain: [example_ids]}"]
        SmallMeta["test_small_new.json"]
    end
    
    subgraph "Execution Layer"
        LibRunS1["osworld_setup/s1/lib_run_single.py"]
        LibRunS2["osworld_setup/s2/lib_run_single.py"]
        LibRunS3["osworld_setup/s3/lib_run_single.py"]
    end
    
    subgraph "Output Files"
        TrajJSON["traj.jsonl<br/>Step-by-step actions"]
        ResultTXT["result.txt<br/>Final score"]
        Screenshots["step_N_timestamp.png"]
        Recording["recording.mp4"]
        RuntimeLog["runtime.log"]
    end
    
    RunS1 --> LibRunS1
    RunS2 --> LibRunS2
    RunS3 --> LibRunS3
    
    TestMeta --> RunS1
    SmallMeta --> RunS3
    
    LibRunS1 --> TrajJSON
    LibRunS2 --> TrajJSON
    LibRunS3 --> TrajJSON
    
    LibRunS1 --> Screenshots
    LibRunS2 --> Screenshots
    LibRunS3 --> Screenshots
```

**Sources:** [osworld_setup/s1/lib_run_single.py:1-76](), [osworld_setup/s2/lib_run_single.py:1-76](), [osworld_setup/s3/lib_run_single.py:1-91]()

## run_single_example() - Core Execution Loop

The `run_single_example` function is the standardized interface used by the orchestration layer to execute a specific task. While implementations vary slightly between S1, S2, and S3, they share a common logic flow.

### Execution Workflow

```mermaid
sequenceDiagram
    participant Orch as "Orchestrator"
    participant LibRun as "lib_run_single.py"
    participant Agent as "Agent Object"
    participant Env as "DesktopEnv"
    participant Files as "Filesystem"
    
    Orch->>LibRun: run_single_example(agent, env, example, ...)
    LibRun->>Agent: agent.reset()
    LibRun->>Env: env.reset(task_config=example)
    Note over LibRun, Env: time.sleep(60) for OS boot
    LibRun->>Env: obs = env._get_obs()
    LibRun->>Files: Save step_0.png (S3 only)
    
    loop While not done and step < max_steps
        LibRun->>Agent: response, actions = predict(instruction, obs)
        loop For each action in actions
            LibRun->>Env: obs, reward, done, info = env.step(action)
            LibRun->>Files: Save step_{N}_{timestamp}.png
            LibRun->>Files: Append JSON to traj.jsonl
            alt done == True
                LibRun->>LibRun: break
            end
        end
    end
    
    LibRun->>Env: result = env.evaluate()
    LibRun->>Files: Save result.txt
    LibRun->>Orch: Return result
```

**Sources:** [osworld_setup/s1/lib_run_single.py:11-66](), [osworld_setup/s3/lib_run_single.py:12-81]()

### Key Differences Between Versions

| Feature | S1 / S2 Implementation | S3 Implementation |
|:---|:---|:---|
| **Initial Capture** | Starts at Step 1 | Captures `step_0.png` before first action [osworld_setup/s3/lib_run_single.py:25-26]() |
| **Instruction Log** | Not explicitly saved | Saves `instruction.txt` [osworld_setup/s3/lib_run_single.py:28-31]() |
| **Trajectory Data** | Writes basic step/action info [osworld_setup/s1/lib_run_single.py:40-54]() | Updates and writes full `response` object [osworld_setup/s3/lib_run_single.py:54-69]() |
| **Video Recording** | `env.controller.start_recording()` used [osworld_setup/s1/lib_run_single.py:21]() | Video recording often commented out for performance [osworld_setup/s3/lib_run_single.py:35]() |

## Result Processing and Data Formats

### Trajectory Recording (traj.jsonl)

The `traj.jsonl` file is the primary record of agent behavior. Each line is a JSON object representing one step in the environment.

**Agent S1/S2 Format:**
The record includes the `step_num`, `action_timestamp`, the `action` string, `reward`, `done` status, and the associated `screenshot_file` name [osworld_setup/s1/lib_run_single.py:43-51]().

**Agent S3 Format:**
The S3 version captures a richer `response` object from the agent's `predict` method, which is then updated with environment feedback (`reward`, `done`, `info`) before being written to the file [osworld_setup/s3/lib_run_single.py:54-64]().

### Screenshot Capture
Screenshots are captured at every step using the observation returned by `env.step(action)`.
- Files are named using the pattern: `step_{step_idx}_{timestamp}.png` [osworld_setup/s1/lib_run_single.py:35-36]().
- The screenshot data is extracted from the `obs["screenshot"]` dictionary key [osworld_setup/s1/lib_run_single.py:39]().

### Success Metrics (result.txt)
After the execution loop finishes (either via `done=True` or reaching `max_steps`), the environment's `evaluate()` method is called [osworld_setup/s1/lib_run_single.py:59]().
- The numerical result (usually 0.0 or 1.0) is logged [osworld_setup/s1/lib_run_single.py:60]().
- The result is written to a `result.txt` file within the example's result directory [osworld_setup/s1/lib_run_single.py:62-65]().

## Evaluation Sets

The evaluation framework utilizes JSON files to define the scope of testing. These files map application domains to specific task UUIDs.

- **`test_all.json`**: A comprehensive set containing hundreds of tasks across domains like `chrome`, `gimp`, `libreoffice_calc`, and `libreoffice_impress` [evaluation_sets/test_all.json:1-127]().
- **`test_small_new.json`**: A curated subset for faster iteration, including domains such as `os`, `thunderbird`, `vs_code`, `vlc`, and `multi_apps` [evaluation_sets/test_small_new.json:1-87]().

## Logger Setup

Each evaluation run creates a specific logger to track execution details in `runtime.log`. The `setup_logger` function configures a logger named `desktopenv.example.{id}` with `DEBUG` level and a `FileHandler` pointing to the example's result directory [osworld_setup/s1/lib_run_single.py:69-75]().

**Sources:** [osworld_setup/s1/lib_run_single.py:69-75](), [osworld_setup/s3/lib_run_single.py:84-90]()

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s1/utils/query_perplexica.py](gui_agents/s1/utils/query_perplexica.py)
- [gui_agents/s2/utils/query_perplexica.py](gui_agents/s2/utils/query_perplexica.py)
- [integrations/openclaw/README.md](integrations/openclaw/README.md)
- [integrations/openclaw/SKILL.md](integrations/openclaw/SKILL.md)
- [integrations/openclaw/agent_s_task](integrations/openclaw/agent_s_task)
- [integrations/openclaw/agent_s_wrapper.py](integrations/openclaw/agent_s_wrapper.py)
- [requirements.txt](requirements.txt)

</details>



This document covers the external service integrations used by the Agent-S framework. These integrations extend the agents' capabilities beyond local desktop automation by providing access to web-based knowledge retrieval, optical character recognition, search capabilities, and third-party agent frameworks.

For information about LLM provider integrations (OpenAI, Anthropic, Gemini, etc.), see page 2.2. For details about the knowledge systems that utilize these external integrations, see page 6.4.

## Overview

The Agent-S framework integrates with external services to enhance agent capabilities across multiple domains:

| Integration Type | Service | Purpose | Key Dependencies |
|------------------|---------|---------|------------------|
| Web Search & Knowledge | Perplexica | Real-time web search and information retrieval | `requests` |
| Optical Character Recognition | PaddleOCR | Advanced OCR with support for multiple languages | `paddleocr`, `paddlepaddle` |
| Optical Character Recognition | Tesseract OCR | Traditional OCR engine via pytesseract | `pytesseract` |
| Embedding Engines | OpenAI/Gemini/Azure | Semantic similarity search in knowledge bases | `openai`, `google-genai` |
| Third-party Frameworks | OpenClaw | Integration for the OpenClaw agent framework | `gui-agents` |

Sources: [requirements.txt:4-18](), [integrations/openclaw/README.md:1-25]()

## Perplexica Web Search Integration

Perplexica is an external web search service that provides real-time knowledge retrieval capabilities to both AgentS1 and AgentS2. The integration allows agents to query web information when local knowledge is insufficient for task completion.

### Integration Architecture

```mermaid
graph TB
    subgraph "Agent-S Framework"
        MGR["Manager Agent"]
        GS["GraphSearchAgent"]
    end
    
    subgraph "Perplexica Integration Layer"
        S1_QUERY["gui_agents/s1/utils/query_perplexica.py"]
        S2_QUERY["gui_agents/s2/utils/query_perplexica.py"]
        FUNC["query_to_perplexica()"]
        
        S1_QUERY --> FUNC
        S2_QUERY --> FUNC
    end
    
    subgraph "External Service"
        PERPLEXICA_API["Perplexica API"]
        ENDPOINT["/api/search"]
        
        PERPLEXICA_API --> ENDPOINT
    end
    
    subgraph "Environment Configuration"
        ENV_VAR["os.getenv('PERPLEXICA_URL')"]
        URL_FORMAT["http://localhost:{port}/api/search"]
        
        ENV_VAR --> URL_FORMAT
    end
    
    MGR --> S2_QUERY
    GS --> S1_QUERY
    
    FUNC --> PERPLEXICA_API
    FUNC --> ENV_VAR
```

Sources: [gui_agents/s1/utils/query_perplexica.py:5-11](), [gui_agents/s2/utils/query_perplexica.py:5-11]()

### Configuration and Implementation
The integration relies on the `PERPLEXICA_URL` environment variable [gui_agents/s2/utils/query_perplexica.py:7-11](). The implementation uses a POST request to the `webSearch` focus mode, passing the query and history as a JSON payload [gui_agents/s2/utils/query_perplexica.py:14-16]().

For details, see [Perplexica Search Integration](#10.1).

## OCR Services

Agent-S supports multiple OCR engines for text detection and grounding. These services are essential for identifying UI elements that lack accessibility metadata.

- **PaddleOCR**: Used for advanced multi-language support and high-accuracy text detection [requirements.txt:8-9]().
- **Tesseract**: Provided via `pytesseract`, used as a standard OCR engine for text extraction [requirements.txt:17]().

For details, see [OCR Services](#10.2).

## Embedding Engines

Embedding engines are utilized for semantic similarity search within the Knowledge Base systems of AgentS2 and AgentS3. The framework supports several providers:
- **OpenAI**: Standard embedding models via the `openai` package.
- **Gemini**: Google's generative AI embeddings via `google-genai`.
- **Azure**: Enterprise-grade embedding services via Azure OpenAI integrations.

For details, see [Embedding Engines](#10.3).

## OpenClaw Integration

The OpenClaw integration enables the [OpenClaw](https://github.com/openclaw/openclaw) agent framework to use Agent-S as a specialized skill for autonomous GUI automation tasks [integrations/openclaw/README.md:3-7]().

### Integration Components

```mermaid
graph LR
    subgraph "OpenClaw Environment"
        OC_AGENT["OpenClaw Agent"]
        BASH_TOOL["Bash Tool"]
    end

    subgraph "Integration Wrapper"
        TASK_SH["agent_s_task (bash script)"]
        WRAPPER_PY["agent_s_wrapper.py"]
    end

    subgraph "Agent-S Core"
        CLI["agent_s CLI"]
        WORKER["AgentS3 Worker"]
    end

    OC_AGENT --> BASH_TOOL
    BASH_TOOL --> TASK_SH
    TASK_SH --> WRAPPER_PY
    WRAPPER_PY --> CLI
    CLI --> WORKER
```

Sources: [integrations/openclaw/agent_s_task:1-15](), [integrations/openclaw/agent_s_wrapper.py:17-48]()

### Key Features
- **Skill Interface**: Defined in `SKILL.md`, allowing OpenClaw agents to understand when and how to invoke Agent-S [integrations/openclaw/SKILL.md:1-45]().
- **Wrapper Script**: `agent_s_wrapper.py` handles the translation of natural language tasks into Agent-S CLI commands, including model selection (defaulting to Claude 3.5 Sonnet) and grounding configuration [integrations/openclaw/agent_s_wrapper.py:41-67]().
- **Execution**: The `agent_s_task` bash script serves as the entry point for OpenClaw's bash tool [integrations/openclaw/agent_s_task:5-15]().

For details, see [OpenClaw Integration](#10.4).

Sources: [integrations/openclaw/README.md:1-125](), [integrations/openclaw/agent_s_wrapper.py:1-181](), [integrations/openclaw/SKILL.md:1-103]()

---

# Page: Perplexica Search Integration

# Perplexica Search Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s1/utils/query_perplexica.py](gui_agents/s1/utils/query_perplexica.py)
- [gui_agents/s2/utils/query_perplexica.py](gui_agents/s2/utils/query_perplexica.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the integration of Perplexica, an open-source AI-powered search engine, into the Agent-S framework. Perplexica provides web knowledge retrieval capabilities that enhance the agent's planning by supplementing task instructions with relevant information from the internet.

This page covers the configuration, API integration, and knowledge retrieval workflow specific to Perplexica. The integration is implemented via the `query_to_perplexica` utility and is utilized primarily within the **AgentS2** hierarchical architecture to inform the `Manager` agent's planning process.

Sources: [gui_agents/s2/utils/query_perplexica.py:5-26](), [gui_agents/s1/utils/query_perplexica.py:6-27]()

## Overview

Perplexica is an open-source alternative to Perplexity AI that provides AI-powered web search capabilities. Agent-S integrates with Perplexica to retrieve web knowledge during the planning phase, allowing the agent to access up-to-date information that can assist in complex task execution.

The integration provides:
- **Web knowledge retrieval** via a REST API.
- **Environment-based configuration** for endpoint management.
- **Focus-mode searching** specifically targeting web search capabilities.

Sources: [gui_agents/s2/utils/query_perplexica.py:7-16](), [gui_agents/s1/utils/query_perplexica.py:8-15]()

## Implementation Architecture

The following diagram illustrates how the `query_to_perplexica` function bridges the Natural Language Space (the user's query) to the Code Entity Space (the API communication logic).

### System Integration Diagram

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["User Task / Search Query"]
    end

    subgraph "Code Entity Space: query_perplexica.py"
        QFunc["query_to_perplexica(query)"]
        EnvVar["os.getenv('PERPLEXICA_URL')"]
        ReqMsg["message dict: focusMode='webSearch'"]
        PostReq["requests.post(url, json=message)"]
    end

    subgraph "External Service"
        PerplexicaAPI["Perplexica API Server"]
    end

    UserQuery --> QFunc
    QFunc --> EnvVar
    QFunc --> ReqMsg
    ReqMsg --> PostReq
    PostReq --> PerplexicaAPI
    PerplexicaAPI -- "JSON Response" --> PostReq
    PostReq -- "response.json()['message']" --> QFunc
```

Sources: [gui_agents/s2/utils/query_perplexica.py:5-26](), [gui_agents/s1/utils/query_perplexica.py:6-27]()

## Configuration

### Environment Variable Setup

The Perplexica API endpoint must be configured via the `PERPLEXICA_URL` environment variable. The system looks for this variable during the execution of the search utility.

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `PERPLEXICA_URL` | Yes | The full API endpoint for the Perplexica search service. | `http://localhost:3001/api/search` |

If the variable is missing, the system raises a `ValueError` detailing the expected format and where to find the port configuration in the Perplexica directory.

Sources: [gui_agents/s2/utils/query_perplexica.py:7-12](), [gui_agents/s1/utils/query_perplexica.py:8-12]()

## API Communication Logic

The integration utilizes the `requests` library to communicate with the Perplexica backend.

### Request Flow and Data Transformation

The following diagram details the internal data flow within the `query_to_perplexica` function, showing how the query is encapsulated into the expected JSON schema.

```mermaid
sequenceDiagram
    participant App as Agent-S Component
    participant QFunc as query_to_perplexica()
    participant Env as Environment Variables
    participant API as Perplexica API

    App->>QFunc: query (string)
    QFunc->>Env: os.getenv("PERPLEXICA_URL")
    Env-->>QFunc: url
    
    Note over QFunc: Construct message: {"focusMode": "webSearch", "query": query, "history": [["human", query]]}
    
    QFunc->>API: requests.post(url, json=message)
    
    alt Status 200
        API-->>QFunc: {"message": "result text"}
        QFunc-->>App: "result text"
    else Status 400
        API-->>QFunc: Error 400
        QFunc-->>App: raise ValueError("Malformed request")
    else Other Error
        API-->>QFunc: Error 500
        QFunc-->>App: raise ValueError("Internal Server Error")
    end
```

Sources: [gui_agents/s2/utils/query_perplexica.py:14-26](), [gui_agents/s1/utils/query_perplexica.py:15-26]()

### API Request Structure

The `query_to_perplexica()` function in `gui_agents/s2/utils/query_perplexica.py` [5-26]() and `gui_agents/s1/utils/query_perplexica.py` [6-27]() sends HTTP POST requests with a specific payload:

- **focusMode**: Hardcoded to `"webSearch"` to ensure the AI uses the search engine tool.
- **query**: The natural language string passed to the function.
- **history**: A list representing the conversation context, initialized with the current query as a "human" message.

### HTTP Status Code Handling

The implementation includes specific error handling based on the response status:

| Status Code | Outcome | Exception Message |
|-------------|---------|-------------------|
| `200` | Success | Returns the content of `response.json()["message"]` |
| `400` | Failure | `ValueError: The request is malformed or missing required fields...` |
| `Other` | Failure | `ValueError: Internal Server Error` |

Sources: [gui_agents/s2/utils/query_perplexica.py:18-25](), [gui_agents/s1/utils/query_perplexica.py:19-26]()

## Code Locations

The search integration is duplicated across agent versions to maintain modularity within the `s1` and `s2` packages.

- **AgentS1 Utility**: `gui_agents/s1/utils/query_perplexica.py` [1-34]()
- **AgentS2 Utility**: `gui_agents/s2/utils/query_perplexica.py` [1-33]()

Both files contain a `if __name__ == "__main__":` block for standalone testing of the search integration.

Sources: [gui_agents/s2/utils/query_perplexica.py:29-33](), [gui_agents/s1/utils/query_perplexica.py:30-34]()

---

# Page: OCR Services

# OCR Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s1/utils/ocr_server.py](gui_agents/s1/utils/ocr_server.py)
- [gui_agents/s1/utils/query_perplexica.py](gui_agents/s1/utils/query_perplexica.py)
- [gui_agents/s2/utils/query_perplexica.py](gui_agents/s2/utils/query_perplexica.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the OCR (Optical Character Recognition) integration in Agent-S, which enables text detection and localization in screenshots for text-based grounding. OCR services extract text and their bounding boxes from screen captures, allowing agents to interact with UI elements through text descriptions.

The primary implementation focuses on a standalone OCR server architecture that leverages PaddleOCR for high-accuracy detection and Tesseract as a secondary option.

Sources: [gui_agents/s1/utils/ocr_server.py:7-12](), [requirements.txt:8-9,17]()

## OCR Integration Architecture

Agent-S utilizes a decoupled architecture where OCR services can run as a standalone FastAPI server. This allows the heavy deep-learning models (like PaddleOCR) to be isolated from the main agent logic.

```mermaid
graph TB
    subgraph "Agent Layer (OSWorldACI)"
        ActionReq["Action Generation"]
        Grounding["Text Grounding Logic"]
    end
    
    subgraph "OCR Server (ocr_server.py)"
        FastAPI["FastAPI Endpoint (/ocr/)"]
        Paddle["PaddleOCR Engine"]
        Cvt["text_cvt_orc_format_paddle"]
    end
    
    subgraph "External Dependencies"
        Pytesseract["Pytesseract (Alternative)"]
    end
    
    ActionReq --> Grounding
    Grounding -- "POST img_bytes" --> FastAPI
    FastAPI --> Paddle
    Paddle --> Cvt
    Cvt -- "List[ID, Content, Location]" --> FastAPI
    FastAPI -- "JSON Response" --> Grounding
```

Sources: [gui_agents/s1/utils/ocr_server.py:11-52](), [requirements.txt:6-9]()

## PaddleOCR Implementation

PaddleOCR is the primary engine used in the Agent-S environment. It is initialized with English language support and angle classification enabled to handle rotated text.

### Server Implementation (`ocr_server.py`)

The OCR service is implemented as a FastAPI application [gui_agents/s1/utils/ocr_server.py:11]().

1.  **Initialization**: The `ocr_module` is instantiated using `PaddleOCR(use_angle_cls=True, lang="en")` [gui_agents/s1/utils/ocr_server.py:12]().
2.  **Data Processing**: The server accepts `ImageData` containing base64 encoded bytes [gui_agents/s1/utils/ocr_server.py:15-16]().
3.  **Inference**: The `ocr_results` function opens the image via PIL and passes the numpy array to `ocr_module.ocr()` [gui_agents/s1/utils/ocr_server.py:37-40]().
4.  **Format Conversion**: The raw PaddleOCR output is converted into a standardized format by `text_cvt_orc_format_paddle` [gui_agents/s1/utils/ocr_server.py:19-34]().

### Data Transformation Logic

The function `text_cvt_orc_format_paddle` extracts bounding box points and maps them to a dictionary containing `left`, `top`, `right`, and `bottom` coordinates.

| Field | Extraction Logic |
| :--- | :--- |
| **left** | `int(min(points[:, 0]))` |
| **top** | `int(min(points[:, 1]))` |
| **right** | `int(max(points[:, 0]))` |
| **bottom** | `int(max(points[:, 1]))` |
| **content** | `line[1][0]` |

Sources: [gui_agents/s1/utils/ocr_server.py:19-34](), [requirements.txt:8-9]()

## Tesseract Integration

Tesseract is supported via the `pytesseract` wrapper [requirements.txt:17](). While PaddleOCR is the default for the standalone server, Tesseract serves as a lightweight alternative for environments where the PaddlePaddle framework cannot be deployed.

### Comparison of Engines

| Feature | PaddleOCR | Tesseract |
| :--- | :--- | :--- |
| **Primary File** | `gui_agents/s1/utils/ocr_server.py` | Supported via `requirements.txt` |
| **Library** | `paddleocr`, `paddlepaddle` | `pytesseract` |
| **Accuracy** | High (Deep Learning based) | Moderate (Legacy/LSTM) |
| **Output** | Precise polygons/bboxes | Bounding boxes |

Sources: [requirements.txt:8-9,17](), [gui_agents/s1/utils/ocr_server.py:7-12]()

## Text Grounding Workflow

When the agent needs to "ground" a natural language command (e.g., "Click the Login button"), it follows this flow:

```mermaid
sequenceDiagram
    participant A as OSWorldACI
    participant S as ocr_server.py
    participant P as PaddleOCR
    
    A->>S: POST /ocr/ (base64 screenshot)
    S->>S: base64.b64decode()
    S->>P: ocr_module.ocr(img_array)
    P-->>S: Raw points and text
    S->>S: text_cvt_orc_format_paddle()
    S-->>A: JSON: {results: [(id, text, {left, top, right, bottom})]}
    A->>A: Fuzzy match "Login" in results
    A->>A: Calculate center (x, y)
```

Sources: [gui_agents/s1/utils/ocr_server.py:19-52]()

## Performance and Resource Management

The OCR server includes explicit memory management to handle large screenshot processing:
*   **Garbage Collection**: After processing an image, the server explicitly deletes the `image_bytes` variable and triggers `gc.collect()` to free memory [gui_agents/s1/utils/ocr_server.py:49-50]().
*   **Deployment**: The server runs on `127.0.0.1:8000` using `uvicorn` [gui_agents/s1/utils/ocr_server.py:58]().

## Integration with External Search (Perplexica)

While not direct OCR, the OCR services are often used in tandem with external knowledge retrieval like Perplexica to understand UI elements. The `query_to_perplexica` utility retrieves information using a web search focus mode, which can help the agent interpret text found by OCR that may be unfamiliar (e.g., specialized software icons or technical terms).

Sources: [gui_agents/s2/utils/query_perplexica.py:5-19](), [gui_agents/s1/utils/query_perplexica.py:6-20]()

---

# Page: Embedding Engines

# Embedding Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/core/engine.py](gui_agents/s2/core/engine.py)
- [gui_agents/s2/core/mllm.py](gui_agents/s2/core/mllm.py)

</details>



## Purpose and Scope

Embedding engines provide text-to-vector conversion capabilities for semantic similarity search within Agent-S's knowledge base system. These engines transform natural language text into numerical embeddings that enable cosine similarity-based retrieval of relevant experiences from narrative memory (task-level) and episodic memory (subtask-level). This document covers the supported embedding engine implementations and their integration with the knowledge retrieval system.

For information about the broader knowledge base architecture and memory systems, see [Memory Systems and Knowledge Base](#6.4). For details on the LLM abstraction layer used for text generation, see [LMM Engine Architecture](#2.1).

---

## Embedding Engine Architecture

Agent-S supports three embedding engine implementations, all inheriting from the base `LMMEngine` class [gui_agents/s2/core/engine.py:18-19]() and providing a uniform interface for generating embeddings.

### Embedding Engine Class Structure

```mermaid
graph TB
    subgraph "Base Class"
        LMMEngine["LMMEngine"]
    end
    
    subgraph "Embedding Engine Implementations"
        OpenAIEngine["OpenAIEmbeddingEngine<br/>Model: text-embedding-3-small"]
        GeminiEngine["GeminiEmbeddingEngine<br/>Model: text-embedding-004"]
        AzureEngine["AzureOpenAIEmbeddingEngine<br/>Model: text-embedding-3-small"]
    end
    
    subgraph "Consumer: AgentS2 Knowledge System"
        AgentS2["AgentS2<br/>(agent_s.py)"]
        KnowledgeBase["KnowledgeBase<br/>(knowledge.py)"]
        EpisodicRetrieval["retrieve_episodic_experience()"]
        NarrativeRetrieval["retrieve_narrative_experience()"]
    end
    
    subgraph "Storage"
        EmbeddingsFile["embeddings.pkl<br/>(Cache)"]
        EpisodicMemory["episodic_memory.json"]
        NarrativeMemory["narrative_memory.json"]
    end
    
    LMMEngine -.inherits.-> OpenAIEngine
    LMMEngine -.inherits.-> GeminiEngine
    LMMEngine -.inherits.-> AzureEngine
    
    AgentS2 --> KnowledgeBase
    KnowledgeBase --> OpenAIEngine
    KnowledgeBase --> GeminiEngine
    KnowledgeBase --> AzureEngine
    
    KnowledgeBase --> EpisodicRetrieval
    KnowledgeBase --> NarrativeRetrieval
    
    EpisodicRetrieval --> EmbeddingsFile
    NarrativeRetrieval --> EmbeddingsFile
    EpisodicRetrieval --> EpisodicMemory
    NarrativeRetrieval --> NarrativeMemory
```

**Sources:** [gui_agents/s2/core/engine.py:18-147](), [gui_agents/s2/core/knowledge.py:19-33]()

---

## Common Interface

All embedding engines implement a common `get_embeddings()` method that takes text input and returns a `numpy` array of embedding vectors. All implementations use the `@backoff.on_exception` decorator to automatically retry on transient API errors like rate limits or connection issues [gui_agents/s2/core/engine.py:37-44](), [gui_agents/s2/core/engine.py:71-78](), [gui_agents/s2/core/engine.py:117-124]().

### OpenAI Embedding Engine

The `OpenAIEmbeddingEngine` class uses OpenAI's embedding API with the default model `text-embedding-3-small` [gui_agents/s2/core/engine.py:22-27]().

| Property | Value |
|----------|-------|
| Class Name | `OpenAIEmbeddingEngine` |
| Default Model | `text-embedding-3-small` |
| API Client | `openai.OpenAI` |
| Env Var | `OPENAI_API_KEY` |

**Implementation:**
The engine calls `client.embeddings.create` and returns a `np.array` containing the extracted embedding values [gui_agents/s2/core/engine.py:51-53]().

### Gemini Embedding Engine

The `GeminiEmbeddingEngine` class uses Google's Gemini API with the default model `text-embedding-004` [gui_agents/s2/core/engine.py:56-61]().

| Property | Value |
|----------|-------|
| Class Name | `GeminiEmbeddingEngine` |
| Default Model | `text-embedding-004` |
| API Client | `google.genai.Client` |
| Env Var | `GEMINI_API_KEY` |

**Implementation:**
The engine uses `client.models.embed_content` with a specific configuration `task_type="SEMANTIC_SIMILARITY"` to optimize retrieval accuracy [gui_agents/s2/core/engine.py:87-93]().

### Azure OpenAI Embedding Engine

The `AzureOpenAIEmbeddingEngine` class requires enterprise-specific configuration including an endpoint URL and API version [gui_agents/s2/core/engine.py:96-103]().

| Property | Value |
|----------|-------|
| Class Name | `AzureOpenAIEmbeddingEngine` |
| API Client | `openai.AzureOpenAI` |
| Env Vars | `AZURE_OPENAI_API_KEY`, `OPENAI_API_VERSION`, `AZURE_OPENAI_ENDPOINT` |

**Implementation:**
It validates that all three Azure parameters are provided via the constructor or environment variables before initializing the `AzureOpenAI` client [gui_agents/s2/core/engine.py:126-145]().

---

## Integration with Agent-S Knowledge Base

The `KnowledgeBase` class uses these engines to perform semantic search during the agent's decision-making process.

### Similarity Search Sequence

```mermaid
sequenceDiagram
    participant KB as KnowledgeBase
    participant Engine as EmbeddingEngine
    participant Cache as embeddings.pkl
    participant API as Provider API
    
    KB->>Cache: Check if instruction exists
    alt Not in Cache
        KB->>Engine: get_embeddings(instruction)
        Engine->>API: API Request
        API-->>Engine: Embedding Vector
        Engine-->>KB: np.ndarray
        KB->>Cache: Save new embedding
    else Found in Cache
        Cache-->>KB: Cached Vector
    end
    
    KB->>KB: Calculate cosine_similarity()
    KB-->>KB: Return best match
```

**Sources:** [gui_agents/s2/core/knowledge.py:161-233](), [gui_agents/s2/core/engine.py:45-53]()

### Knowledge Base Embedding Operations

The `KnowledgeBase` class implements two primary retrieval methods that utilize the embedding engines:

1.  **`retrieve_narrative_experience(instruction)`**: Searches task-level narrative memory to find previous similar tasks and their successful strategies [gui_agents/s2/core/knowledge.py:161]().
2.  **`retrieve_episodic_experience(subtask_key)`**: Searches subtask-level episodic memory to find fine-grained trajectories for specific UI interactions [gui_agents/s2/core/knowledge.py:202]().

Both methods utilize `cosine_similarity` to rank candidates based on the vectors generated by the selected `LMMEngine` implementation [gui_agents/s2/core/knowledge.py:190-196]().

---

## Configuration Summary

### Environment Variables by Engine

| Engine Type | Required Environment Variables |
|-------------|-------------------------------|
| `openai` | `OPENAI_API_KEY` |
| `gemini` | `GEMINI_API_KEY` |
| `azure` | `AZURE_OPENAI_API_KEY`, `OPENAI_API_VERSION`, `AZURE_OPENAI_ENDPOINT` |

**Sources:** [gui_agents/s2/core/engine.py:46](), [gui_agents/s2/core/engine.py:80](), [gui_agents/s2/core/engine.py:126-139]()

---

# Page: OpenClaw Integration

# OpenClaw Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/openclaw/README.md](integrations/openclaw/README.md)
- [integrations/openclaw/SKILL.md](integrations/openclaw/SKILL.md)
- [integrations/openclaw/agent_s_task](integrations/openclaw/agent_s_task)
- [integrations/openclaw/agent_s_wrapper.py](integrations/openclaw/agent_s_wrapper.py)

</details>



The OpenClaw integration enables the [OpenClaw](https://github.com/openclaw/openclaw) agent framework to utilize Agent-S as a specialized skill for autonomous GUI automation tasks [integrations/openclaw/README.md:1-7](). This integration bridges high-level agent reasoning with low-level pixel-based control, allowing OpenClaw agents to perform desktop actions that lack CLI or API alternatives [integrations/openclaw/SKILL.md:14-22]().

## Integration Architecture

The integration consists of a wrapper layer that translates natural language tasks from OpenClaw into structured CLI commands for the Agent-S framework.

### Data Flow and Component Mapping

The following diagram illustrates how a natural language request from an OpenClaw agent flows through the integration scripts into the core Agent-S execution engine.

**OpenClaw to Agent-S Data Flow**

```mermaid
graph TD
    subgraph "OpenClaw Space"
        "OpenClaw_Agent"["OpenClaw Agent"] -- "Reads" --> "SKILL_md"["SKILL.md"]
        "OpenClaw_Agent" -- "Executes Bash" --> "agent_s_task"["agent_s_task (Shell Script)"]
    end

    subgraph "Integration Wrapper"
        "agent_s_task" -- "Delegates to" --> "run_agent_s"["agent_s_wrapper.py:run_agent_s()"]
        "run_agent_s" -- "Builds Command" --> "Subprocess_Call"["subprocess.run()"]
    end

    subgraph "Agent-S Core"
        "Subprocess_Call" -- "Invokes" --> "agent_s_CLI"["agent_s (CLI Entrypoint)"]
        "agent_s_CLI" -- "Initializes" --> "AgentS3"["AgentS3 Engine"]
    end

    style "SKILL_md" stroke-dasharray: 5 5
```

**Sources:** [integrations/openclaw/agent_s_task:1-15](), [integrations/openclaw/agent_s_wrapper.py:17-84](), [integrations/openclaw/SKILL.md:23-35]()

## Wrapper Implementation

The integration is primarily managed by two files that facilitate the execution of Agent-S within the OpenClaw skill environment.

### agent_s_task (Shell Script)
This is the primary entry point called by OpenClaw. It serves as a simple bash bridge that resolves the script directory and passes the task description to the Python wrapper [integrations/openclaw/agent_s_task:1-15]().

### agent_s_wrapper.py (Python Wrapper)
The `run_agent_s` function encapsulates the logic for configuring and launching the Agent-S process. It performs the following key actions:

1.  **Executable Detection**: Locates the `agent_s` binary using the `AGENT_S_PATH` environment variable or `shutil.which("agent_s")` [integrations/openclaw/agent_s_wrapper.py:31-38]().
2.  **Command Assembly**: Constructs a CLI command with default parameters:
    *   **Provider**: `anthropic` [integrations/openclaw/agent_s_wrapper.py:43]().
    *   **Model**: `claude-sonnet-4-5` [integrations/openclaw/agent_s_wrapper.py:44]().
    *   **Max Steps**: Default 15 [integrations/openclaw/agent_s_wrapper.py:46]().
3.  **Grounding Configuration**: Injects environment-specific grounding parameters (`AGENT_S_GROUND_URL`, `AGENT_S_GROUND_MODEL`, etc.) into the command arguments [integrations/openclaw/agent_s_wrapper.py:50-64]().
4.  **Execution**: Uses `subprocess.run` with a 10-minute (600s) timeout to execute the task while allowing output to stream to the terminal for real-time monitoring [integrations/openclaw/agent_s_wrapper.py:72-84]().

**Sources:** [integrations/openclaw/agent_s_wrapper.py:17-113](), [integrations/openclaw/agent_s_task:1-15]()

## Environment Configuration

The integration relies heavily on environment variables to define the behavior of the underlying Agent-S engine without modifying the OpenClaw skill files.

| Variable | Description | Default |
| :--- | :--- | :--- |
| `ANTHROPIC_API_KEY` | API key for the primary reasoning model | Required |
| `AGENT_S_GROUND_URL` | Endpoint for the visual grounding model | Required |
| `AGENT_S_GROUND_MODEL` | Model name for grounding | `ui-tars-1.5-7b` |
| `AGENT_S_GROUNDING_WIDTH` | Target coordinate width | `1920` |
| `AGENT_S_GROUNDING_HEIGHT` | Target coordinate height | `1080` |
| `AGENT_S_PATH` | Path to the `agent_s` executable | Auto-detected |

**Sources:** [integrations/openclaw/README.md:27-65](), [integrations/openclaw/agent_s_wrapper.py:50-65]()

## Skill Interface (SKILL.md)

OpenClaw agents discover capabilities by reading the `SKILL.md` file. This file provides the "Natural Language Space" definition that the agent uses to decide when and how to invoke Agent-S.

### Capabilities Defined for OpenClaw
The skill defines Agent-S as capable of:
*   Navigating desktop applications and filling forms [integrations/openclaw/SKILL.md:8-9]().
*   Completing multi-step workflows across different applications [integrations/openclaw/SKILL.md:10]().
*   Understanding visual interfaces via screenshots [integrations/openclaw/SKILL.md:11]().

### Invocation Pattern
The agent is instructed to use the bash tool to execute:
`~/.openclaw/workspace/skills/agent-s/agent_s_task "task description"` [integrations/openclaw/SKILL.md:31-35]().

**OpenClaw Skill Logic Mapping**

```mermaid
graph LR
    subgraph "Agent Reasoning"
        "Task_Request"["User: 'Open Safari'"] --> "Skill_Matching"["Match to SKILL.md"]
    end

    subgraph "Code Execution"
        "Skill_Matching" --> "Bash_Command"["Execute: ./agent_s_task"]
        "Bash_Command" --> "Wrapper_Logic"["agent_s_wrapper.py"]
    end

    subgraph "Agent-S Primitives"
        "Wrapper_Logic" --> "Click_Action"["OSWorldACI.click()"]
        "Wrapper_Logic" --> "Type_Action"["OSWorldACI.type()"]
    end
```

**Sources:** [integrations/openclaw/SKILL.md:1-59](), [integrations/openclaw/agent_s_wrapper.py:116-181]()

## Safety and Operational Constraints

*   **Timeouts**: Tasks are capped at 10 minutes by the wrapper [integrations/openclaw/agent_s_wrapper.py:83]().
*   **Step Limits**: Default execution is limited to 15 steps per task [integrations/openclaw/agent_s_wrapper.py:128]().
*   **Logging**: All Agent-S execution logs are stored in `~/workspace/Agent-S/logs/` for post-mortem analysis [integrations/openclaw/agent_s_wrapper.py:90]().
*   **Local Execution**: The `--enable-local-env` flag allows Agent-S to execute arbitrary Python/Bash code locally, which is disabled by default for security [integrations/openclaw/agent_s_wrapper.py:144-148]().

**Sources:** [integrations/openclaw/agent_s_wrapper.py:83-99](), [integrations/openclaw/README.md:205-212]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gui_agents/s2/agents/agent_s.py](gui_agents/s2/agents/agent_s.py)
- [gui_agents/s2/agents/grounding.py](gui_agents/s2/agents/grounding.py)
- [gui_agents/s2/core/engine.py](gui_agents/s2/core/engine.py)
- [gui_agents/s2/core/mllm.py](gui_agents/s2/core/mllm.py)
- [gui_agents/s3/agents/worker.py](gui_agents/s3/agents/worker.py)
- [images/s3_results_new.png](images/s3_results_new.png)
- [models.md](models.md)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts essential for an onboarding engineer working with the Agent-S framework.

## Core Concepts

### Agent-Computer Interface (ACI)
The ACI is the abstraction layer that translates high-level agent intents into low-level OS interactions. Unlike a standard API, the ACI provides primitives that mimic human interaction (e.g., "click the 'Save' button") rather than programmatic function calls.
*   **Implementation**: Defined in the `ACI` base class [gui_agents/s2/agents/grounding.py:19-22]() and specialized in `OSWorldACI` [gui_agents/s2/agents/grounding.py:159-167]().
*   **Action Primitives**: Methods decorated with `@agent_action` [gui_agents/s2/agents/grounding.py:25-27]() such as `click`, `type`, and `scroll`.

### Grounding
The process of mapping a natural language description of a UI element (a "referring expression") to specific pixel coordinates on the screen.
*   **Visual Grounding**: Uses models like UI-TARS to find coordinates [gui_agents/s2/agents/grounding.py:194-209]().
*   **Text Grounding**: Uses OCR (Tesseract) and LLMs to locate specific text spans [gui_agents/s2/agents/grounding.py:188-192]().

### LMM Engine
The `LMMEngine` is a provider-agnostic abstraction for Multimodal Large Language Models. It handles the nuances of different API providers (OpenAI, Anthropic, Gemini, etc.).
*   **Base Class**: `LMMEngine` [gui_agents/s2/core/engine.py:18-19]().
*   **Specializations**: `LMMEngineOpenAI` [gui_agents/s2/core/engine.py:150-153](), `LMMEngineAnthropic` [gui_agents/s2/core/engine.py:188-191](), and others.

---

## Architectural Entities

### Worker
In both AgentS2 and AgentS3, the Worker is the execution unit. It observes the current state, receives an instruction, and generates the next action.
*   **AgentS3 Worker**: Uses a simplified loop with optional reflection [gui_agents/s3/agents/worker.py:24-32]().
*   **AgentS2 Worker**: Acts as a subtask executor managed by a hierarchical planner [gui_agents/s2/agents/agent_s.py:184-189]().

### Manager (Planner)
Exclusive to the AgentS2 architecture, the Manager decomposes a complex task into a Directed Acyclic Graph (DAG) of subtasks.
*   **Implementation**: `Manager` class [gui_agents/s2/agents/agent_s.py:176-183]().

### Trajectory
A sequence of observations (screenshots), thoughts, and actions taken by the agent during a task.
*   **Management**: Handled via `worker_history` and `screenshot_inputs` in the Worker [gui_agents/s3/agents/worker.py:85-88]().

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **bBoN** | Behavior Best-of-N. A technique for evaluating multiple trajectories and selecting the best outcome. | [README.md:94-96]() |
| **Accessibility Tree** | A structural representation of the UI elements provided by the OS, used primarily by AgentS1. | [gui_agents/s2/agents/agent_s.py:30-31]() |
| **Procedural Memory** | Pre-defined prompt templates and "best practice" instructions for the agent. | [gui_agents/s2/memory/procedural_memory.py:11-11]() |
| **Thinking Response** | LLM outputs that include internal reasoning (e.g., Claude's `<thought>` tags). | [gui_agents/s3/utils/common_utils.py:13-13]() |
| **Embedding Engine** | Used to convert text into vectors for semantic search in the Knowledge Base. | [gui_agents/s2/core/engine.py:22-27]() |

---

## Data Flow Diagrams

### From Natural Language to Action Execution
This diagram bridges the gap between a user's natural language request and the final code executed on the system.

Title: Agent Action Generation Flow
```mermaid
graph TD
    User["User Instruction"] --> Worker["Worker.generate_next_action()"]
    Worker --> Generator["generator_agent (LMMAgent)"]
    Generator --> RefExpr["Referring Expression (e.g., 'click the search bar')"]
    RefExpr --> Grounding["OSWorldACI.generate_coords()"]
    Grounding --> GroundingModel["UI-TARS / LMMEngine"]
    GroundingModel --> Coords["Screen Coordinates (x, y)"]
    Coords --> PyAutoGUI["create_pyautogui_code()"]
    PyAutoGUI --> OS["OS Execution (PyAutoGUI)"]
```
Sources: [gui_agents/s3/agents/worker.py:178-180](), [gui_agents/s2/agents/grounding.py:194-206](), [gui_agents/s3/utils/common_utils.py:14-15]()

### Knowledge Base Retrieval Flow
This diagram shows how natural language tasks interact with the semantic memory system.

Title: Knowledge Base Semantic Search
```mermaid
graph TD
    Subtask["Current Subtask (Text)"] --> Embedder["EmbeddingEngine.get_embeddings()"]
    Embedder --> QueryVec["Query Vector"]
    QueryVec --> KB["Local Knowledge Base (JSON/Vector)"]
    KB --> Retrieval["OpenAI/Gemini/Azure Embedding Engine"]
    Retrieval --> Context["Relevant Past Experiences"]
    Context --> Planner["Manager / Worker Prompt"]
```
Sources: [gui_agents/s2/agents/agent_s.py:162-170](), [gui_agents/s2/core/engine.py:45-53](), [gui_agents/s2/agents/agent_s.py:134-137]()

---

## Abbreviations

*   **LMM**: Large Multimodal Model (an LLM that can process images).
*   **SOTA**: State of the Art.
*   **KB**: Knowledge Base.
*   **DAG**: Directed Acyclic Graph (used for planning in S2).
*   **OCR**: Optical Character Recognition (used in text grounding).

Sources: [README.md:1-118](), [gui_agents/s2/core/engine.py:18-201](), [gui_agents/s2/core/mllm.py:17-184](), [gui_agents/s2/agents/agent_s.py:21-189](), [gui_agents/s2/agents/grounding.py:19-209](), [gui_agents/s3/agents/worker.py:24-176](), [models.md:1-72]()