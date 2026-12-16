<!-- source: DeepWiki mcp.deepwiki.com · repo simular-ai/Agent-S · page 1 Overview · fetched 2026-11-19 -->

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

