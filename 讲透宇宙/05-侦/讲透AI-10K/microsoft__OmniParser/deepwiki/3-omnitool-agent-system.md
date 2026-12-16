<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/OmniParser · page 3 OmniTool Agent System · fetched 2026-11-19 -->

# OmniTool Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnitool/readme.md](omnitool/readme.md)

</details>



## Purpose and Scope

This document provides a technical overview of the OmniTool Agent System, an autonomous agent framework that enables Vision-Language Models (VLMs) to control a Windows 11 environment through natural language commands [omnitool/readme.md:3-5](). OmniTool combines the OmniParser Core system (documented in [OmniParser Core System](#2)) with VLM-powered reasoning, action execution, and a containerized Windows VM to create a complete autonomous agent platform.

The system architecture and components are detailed across the following child pages:
- [System Architecture](#3.1) — Explain the three-tier architecture: Gradio UI, OmniParser Server, and OmniBox VM, and how they communicate
- [OmniBox Windows VM](#3.2) — Document the Docker-based Windows 11 VM, its Flask server API, lifecycle management, container build scripts and VM setup scripts
- [Gradio UI Applications](#3.3) — Document app.py, app_new.py and app_streamlit.py, their features, state management, UI components, and file management
- [Vision-Language Model Agents](#3.4) — Explain the VLMAgent, VLMOrchestratedAgent and AnthropicActor classes, their decision-making process, and multi-provider LLM clients
- [Agent Orchestration and Execution](#3.5) — Document sampling_loop_sync control flow, AnthropicExecutor, the tools package (computer, screen_capture, collection), and trajectory logging

Sources: [omnitool/readme.md:3-33]()

## System Overview

OmniTool is an autonomous agent system that enables VLMs to control a Windows 11 environment through a perception-reasoning-action loop [omnitool/readme.md:3-5](). The system captures screenshots, uses OmniParser to identify UI elements, sends the parsed screen to a VLM for decision-making, and executes actions on the Windows VM. This cycle repeats until the task is completed.

### High-Level Architecture

```mermaid
flowchart TB
    subgraph "User_Layer"
        User["User"]
        Browser["Web Browser"]
    end
    
    subgraph "Gradio_Layer"
        GradioUI["app.py / app_new.py<br/>:7888"]
        StateManagement["State Management<br/>messages, responses, tools"]
    end
    
    subgraph "Agent_Layer"
        SamplingLoop["sampling_loop_sync()"]
        VLMAgent["VLMAgent /<br/>VLMOrchestratedAgent"]
        AnthropicExecutor["AnthropicExecutor"]
    end
    
    subgraph "Vision_Service"
        OmniParserAPI["omniparserserver.py<br/>FastAPI :8000"]
        OmniparserClass["Omniparser class"]
    end
    
    subgraph "Execution_Environment"
        OmniBoxVM["OmniBox VM<br/>Windows 11 Docker<br/>:8006 VNC"]
        FlaskServer["Flask Server :5000<br/>/execute /screenshot"]
        ComputerTool["ComputerTool<br/>mouse/keyboard"]
    end
    
    User --> Browser
    Browser --> GradioUI
    GradioUI --> StateManagement
    GradioUI --> SamplingLoop
    SamplingLoop --> OmniParserAPI
    OmniParserAPI --> OmniparserClass
    SamplingLoop --> VLMAgent
    VLMAgent --> AnthropicExecutor
    AnthropicExecutor --> ComputerTool
    ComputerTool --> FlaskServer
    FlaskServer --> OmniBoxVM
    GradioUI --> OmniBoxVM
```

Sources: [omnitool/readme.md:13-33](), [omnitool/gradio/loop.py:40-127](), [omnitool/gradio/app.py:1-426]()

## Core Components

OmniTool consists of three primary layers that form an autonomous agent system [omnitool/readme.md:13-33](). Detailed documentation for each component is provided in the child pages.

### 1. OmniParser Server (FastAPI :8000)

A FastAPI service that wraps OmniParser V2 functionality, exposing `/parse/` and `/probe/` endpoints [omnitool/readme.md:20-22](). The server processes base64-encoded screenshots and returns structured UI element information. For details, see [System Architecture](#3.1).

Sources: [omnitool/readme.md:20-22](), [omnitool/omniparserserver/omniparserserver.py:1-51]()

### 2. OmniBox Windows VM (Docker :8006)

A Docker-containerized Windows 11 VM that serves as the execution environment [omnitool/readme.md:24-27](). It exposes a Flask server on port 5000 for programmatic control (`/execute`, `/screenshot`, `/probe`) and a NoVNC viewer on port 8006 for visual monitoring. For details, see [OmniBox Windows VM](#3.2).

Sources: [omnitool/readme.md:24-27](), [omnitool/readme.md:76-90]()

### 3. Gradio UI (app.py / app_new.py :7888)

The orchestration hub that manages user interaction, agent state, and coordinates the perception-reasoning-action loop [omnitool/readme.md:29-32](). Two main versions are available (`app.py` and `app_new.py`). For details, see [Gradio UI Applications](#3.3).

Sources: [omnitool/readme.md:29-32](), [omnitool/gradio/app.py:1-426](), [omnitool/gradio/app_new.py:1-760]()

## Supported Vision-Language Models

OmniTool supports multiple VLM providers through a unified agent interface [omnitool/readme.md:11](). The system automatically routes to the appropriate agent class based on model selection [omnitool/gradio/loop.py:59-91]().

### Model Options and Agent Mapping

| Model Option | API Provider | Agent Class | Notes |
|--------------|--------------|-------------|-------|
| `omniparser + gpt-4o` | OpenAI | `VLMAgent` | Standard agent with GPT-4o [omnitool/readme.md:11]() |
| `omniparser + o1` | OpenAI | `VLMAgent` | Standard agent with o1 [omnitool/readme.md:11]() |
| `omniparser + o3-mini` | OpenAI | `VLMAgent` | Standard agent with o3-mini [omnitool/readme.md:11]() |
| `omniparser + R1` | Groq | `VLMAgent` | DeepSeek R1 via Groq [omnitool/readme.md:11]() |
| `omniparser + qwen2.5vl` | Dashscope | `VLMAgent` | Qwen 2.5VL model [omnitool/readme.md:11]() |
| `claude-3-5-sonnet-20241022` | Anthropic | `AnthropicActor` | Uses native Anthropic Computer Use [omnitool/readme.md:11]() |
| `*-orchestrated` variants | Various | `VLMOrchestratedAgent` | Enhanced planning and progress tracking |

### Agent Class Routing

```mermaid
flowchart TD
    ModelSelection["Model Selection<br/>in Gradio UI"]
    
    ModelSelection -->|"claude-3-5-sonnet"| AnthropicActor["AnthropicActor<br/>anthropic_agent.py"]
    ModelSelection -->|"omniparser + X"| VLMAgent["VLMAgent<br/>vlm_agent.py"]
    ModelSelection -->|"omniparser + X-orchestrated"| VLMOrchestrated["VLMOrchestratedAgent<br/>vlm_agent_with_orchestrator.py"]
    
    AnthropicActor --> AnthropicExecutor["AnthropicExecutor"]
    VLMAgent --> AnthropicExecutor
    VLMOrchestrated --> AnthropicExecutor
    
    VLMOrchestrated --> PlanningLayer["Planning & Ledger<br/>Task decomposition<br/>Progress tracking"]
```

For detailed agent implementations and multi-provider clients, see [Vision-Language Model Agents](#3.4).

Sources: [omnitool/readme.md:11](), [omnitool/gradio/loop.py:59-91](), [omnitool/gradio/app.py:303-306](), [omnitool/gradio/app_new.py:528-531]()

## Perception-Reasoning-Action Loop

The OmniTool agent operates through a continuous sampling loop that alternates between perception (screen parsing), reasoning (VLM decision-making), and action (executing on the VM) [omnitool/gradio/loop.py:40-127]().

### Main Control Flow: sampling_loop_sync()

```mermaid
sequenceDiagram
    participant "process_input()" as ProcessInput
    participant "sampling_loop_sync()" as Loop
    participant "OmniParserClient" as Parser
    participant "VLMAgent /<br/>VLMOrchestratedAgent" as Agent
    participant "AnthropicExecutor" as Executor
    participant "ComputerTool" as Tool
    participant "Flask Server<br/>(in VM)" as Flask
    
    ProcessInput->>Loop: Initiate with user command
    
    loop "Until task complete"
        Loop->>Parser: omniparser_client()
        Parser-->>Loop: parsed_screen dict<br/>(som_image, screen_info, etc.)
        
        Loop->>Agent: __call__(messages, parsed_screen)
        Note over Agent: VLM analyzes screen<br/>and generates tool calls
        Agent-->>Loop: BetaMessage with tool_use blocks
        
        Loop->>Executor: Process tool_use blocks
        Executor->>Tool: execute_action()
        Tool->>Flask: HTTP POST /execute
        Flask-->>Tool: execution result
        Tool-->>Executor: ToolResult
        Executor-->>Loop: tool_result_content
        
        Loop->>Loop: Append results to messages
    end
    
    Loop-->>ProcessInput: Complete (None returned)
```

For complete implementation details on execution logic, tools, and trajectory logging, see [Agent Orchestration and Execution](#3.5).

Sources: [omnitool/gradio/loop.py:40-127](), [omnitool/gradio/app.py:226-252]()

## Running the System

OmniTool requires three components to be running simultaneously [omnitool/readme.md:15-33](). Each component can run on separate machines (e.g., a GPU server for OmniParser, and a CPU machine for the VM and UI) [omnitool/readme.md:41-46]().

### Quick Start Commands

```bash
# 1. Start OmniParser Server (GPU recommended)
cd omnitool/omniparserserver
python -m omniparserserver

# 2. Start OmniBox VM (CPU with Docker)
cd omnitool/omnibox/scripts
./manage_vm.sh start

# 3. Start Gradio UI (CPU)
cd omnitool/gradio
python app.py --windows_host_url localhost:8006 --omniparser_server_url localhost:8000
# Or use enhanced version:
python app_new.py --windows_host_url localhost:8006 --omniparser_server_url localhost:8000
```

Sources: [omnitool/readme.md:47-99]()

## Summary of Child Pages

To explore specific areas of the OmniTool Agent System in depth, please refer to the following pages:
- [System Architecture](#3.1)
- [OmniBox Windows VM](#3.2)
- [Gradio UI Applications](#3.3)
- [Vision-Language Model Agents](#3.4)
- [Agent Orchestration and Execution](#3.5)

Sources: [omnitool/readme.md:1-128]()

---

