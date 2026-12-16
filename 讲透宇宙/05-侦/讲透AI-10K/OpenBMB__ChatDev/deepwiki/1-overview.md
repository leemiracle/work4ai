<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



This document provides a high-level introduction to **ChatDev 2.0 (DevAll)**, a zero-code multi-agent orchestration platform for developing complex automated workflows across diverse domains. This overview covers the platform's purpose, architectural design, and core capabilities. For detailed installation and configuration instructions, see [Getting Started](#2). For in-depth architectural details, see [Core Architecture](#3).

## Purpose and Scope

ChatDev 2.0 is a **multi-agent orchestration platform** that enables users to build and execute customized agent workflows without writing code. Unlike its predecessor (ChatDev 1.0), which was specialized for software development, ChatDev 2.0 supports multiple domains including data visualization, 3D generation, game development, research synthesis, and video creation.

This platform serves two primary use cases:
- **Interactive Development**: Visual workflow design through a browser-based interface for rapid prototyping and experimentation
- **Production Automation**: Programmatic workflow execution via Python SDK for batch processing and CI/CD integration

**Sources:** [README.md:19-23](), [README-zh.md:19-23]()

---

## What is ChatDev 2.0

ChatDev 2.0 transforms the single-purpose ChatDev 1.0 system into a general-purpose multi-agent platform. The system operates on three core principles:

1. **Configuration-Driven Architecture**: Workflows are defined in YAML files located in [yaml_instance/](), eliminating the need for programming
2. **Dual-Interface Design**: Access via Web Console (port 5173) or Python SDK for different usage patterns
3. **Domain-Agnostic Runtime**: The same orchestration engine executes workflows across fundamentally different domains

For details, see [What is ChatDev 2.0](#1.1).

### Architecture at a Glance

```mermaid
graph TB
    subgraph "User Access Layer"
        WEB["Web Console<br/>(Vue 3 + Vite)<br/>localhost:5173"]
        SDK["Python SDK<br/>runtime.sdk.run_workflow()"]
    end
    
    subgraph "Service Layer"
        API["FastAPI Backend<br/>server_main.py<br/>localhost:6400"]
    end
    
    subgraph "Core Engine"
        WORKFLOW["Workflow Orchestrator<br/>workflow/"]
        RUNTIME["Agent Runtime<br/>runtime/"]
    end
    
    subgraph "Configuration"
        YAML["YAML Workflows<br/>yaml_instance/*.yaml"]
        ENV[".env Configuration<br/>API Keys & URLs"]
    end
    
    subgraph "Extensions"
        FUNCS["Custom Tools<br/>functions/*.py"]
        PROVIDERS["LLM Providers"]
    end
    
    WEB -->|"HTTP REST"| API
    SDK -->|"Direct Import"| WORKFLOW
    API --> WORKFLOW
    WORKFLOW --> RUNTIME
    RUNTIME --> FUNCS
    RUNTIME --> PROVIDERS
    WORKFLOW -.->|"Loads"| YAML
    RUNTIME -.->|"Reads"| ENV
```

The system follows a layered architecture where user interfaces invoke the workflow orchestrator, which coordinates agent execution through the runtime layer. Workflows are defined declaratively in YAML, and the runtime dynamically loads tools and LLM providers based on workflow requirements.

**Sources:** [README.md:102-142](), [README-zh.md:100-141]()

---

## Evolution from ChatDev 1.0

ChatDev 2.0 represents a **paradigm shift** from specialized tool to general platform. The key architectural transformations are:

| Aspect | ChatDev 1.0 (Legacy) | ChatDev 2.0 (DevAll) |
|--------|---------------------|---------------------|
| **Agent Definition** | Hardcoded roles (CEO, CTO, Programmer, Designer, Tester) | User-defined agents via YAML configuration |
| **Workflow Topology** | Sequential chain (Design → Coding → Testing → Documenting) | Arbitrary DAG supporting parallel execution and loops |
| **Domain Scope** | Software development only | Multi-domain (data viz, 3D, games, research, video, software) |
| **User Interface** | Command-line only, code required | Web Console (no-code) + Python SDK (code-optional) |
| **Configuration** | Fixed phases in code | YAML-based workflow templates in [yaml_instance/]() |
| **Extensibility** | Modify source code | Plugin architecture via [functions/]() |

### Architectural Transformation Diagram

```mermaid
graph LR
    subgraph "ChatDev 1.0 (chatdev1.0 branch)"
        V1_CODE["Hardcoded Agents<br/>Fixed Phases<br/>Python Code Required"]
        V1_DOMAIN["Single Domain:<br/>Software Development"]
    end
    
    subgraph "Research Innovations"
        ECL["Experiential Co-Learning<br/>2023<br/>arXiv:2312.17025"]
        MACNET["MacNet<br/>2024<br/>DAG Topology<br/>arXiv:2406.07155"]
        IER["Iterative Experience<br/>Refinement 2024<br/>arXiv:2405.04219"]
        PUPPET["Puppeteer<br/>2025<br/>RL Orchestration<br/>arXiv:2505.19591"]
    end
    
    subgraph "ChatDev 2.0 (main branch)"
        V2_CONFIG["YAML Configuration<br/>Visual Designer<br/>Zero-Code Platform"]
        V2_DOMAIN["Multi-Domain:<br/>Data, 3D, Games,<br/>Research, Video, Software"]
    end
    
    V1_CODE --> ECL
    ECL --> MACNET
    MACNET --> IER
    IER --> PUPPET
    PUPPET --> V2_CONFIG
    
    V1_DOMAIN --> V2_DOMAIN
    MACNET -.->|"Enables DAG<br/>Topology"| V2_CONFIG
    PUPPET -.->|"Informs Dynamic<br/>Orchestration"| V2_CONFIG
```

The evolution was informed by four research innovations that validated new approaches to multi-agent orchestration. **MacNet** introduced DAG topology supporting 1000+ agents, while **Puppeteer** demonstrated RL-based dynamic agent sequencing. These techniques are reflected in ChatDev 2.0's flexible workflow engine.

**ChatDev 1.0** code remains available in the [`chatdev1.0` branch](https://github.com/OpenBMB/ChatDev/tree/chatdev1.0) for legacy support. For migration guidance, see [Legacy: ChatDev 1.0](#11). For more details on the evolution and research innovations, see [Evolution from ChatDev 1.0](#1.2).

**Sources:** [README.md:19-37](), [README-zh.md:19-58]()

---

## Key Features and Capabilities

ChatDev 2.0 provides six primary capabilities organized into three layers:

### User Interface Capabilities

| Interface | File/Location | Port | Purpose |
|-----------|--------------|------|---------|
| **Web Console** | [frontend/]() | 5173 | Visual workflow design, real-time monitoring, artifact inspection |
| **Python SDK** | [runtime/sdk.py]() | N/A | Programmatic execution for automation and batch processing |

### Workflow Capabilities

```mermaid
graph TB
    subgraph "Workflow Definition"
        YAML_FORMAT["YAML Format<br/>nodes + context_flow + variables"]
        TEMPLATES["Pre-built Templates<br/>yaml_instance/"]
    end
    
    subgraph "Execution Features"
        DAG["DAG Orchestration<br/>Parallel & Sequential"]
        CONTEXT["Context Flow<br/>Data Passing Between Nodes"]
        MEMORY["Memory Management<br/>Agent State Persistence"]
    end
    
    subgraph "Multi-Domain Support"
        DATA["Data Visualization<br/>data_visualization_*.yaml"]
        THREED["3D Generation<br/>blender_*.yaml"]
        GAME["Game Development<br/>GameDev_v1.yaml"]
        RESEARCH["Deep Research<br/>deep_research_v1.yaml"]
        VIDEO["Video Generation<br/>teach_video.yaml"]
        SOFTWARE["Software Dev<br/>ChatDev_v1.yaml"]
    end
    
    YAML_FORMAT --> DAG
    TEMPLATES --> DAG
    DAG --> CONTEXT
    CONTEXT --> MEMORY
    
    MEMORY --> DATA
    MEMORY --> THREED
    MEMORY --> GAME
    MEMORY --> RESEARCH
    MEMORY --> VIDEO
    MEMORY --> SOFTWARE
```

### Extension Capabilities

The platform supports four extension points:

1. **Custom Tools**: Python functions in [functions/]() decorated with `@tool` for domain-specific logic
2. **Custom Providers**: LLM integrations implementing the provider interface
3. **Custom Nodes**: New workflow component types for specialized operations
4. **Custom Memory**: Alternative storage backends for agent state persistence

For detailed extension development, see [Extension System](#7). For a comprehensive list of features, see [Key Features and Capabilities](#1.3).

**Sources:** [README.md:144-178](), [README-zh.md:143-176](), [README.md:199-212](), [README-zh.md:198-211]()

---

## System Architecture Overview

ChatDev 2.0 follows a **three-tier architecture** with clear separation between presentation, orchestration, and execution layers.

### Directory Structure Mapping

```mermaid
graph TB
    subgraph "Frontend Tier"
        FE_DIR["frontend/<br/>Vue 3 Application"]
        FE_TUTORIAL["src/views/Tutorial.vue"]
        FE_WORKFLOW["src/views/Workflow.vue"]
        FE_LAUNCH["src/views/Launch.vue"]
    end
    
    subgraph "Backend Tier"
        BE_MAIN["server_main.py<br/>FastAPI Entry Point"]
        BE_SERVER["server/<br/>HTTP Handlers"]
    end
    
    subgraph "Orchestration Tier"
        WORK_DIR["workflow/<br/>Multi-Agent Logic"]
        ENTITY_DIR["entity/<br/>Configuration Schemas"]
    end
    
    subgraph "Runtime Tier"
        RT_DIR["runtime/<br/>Agent Abstraction"]
        RT_SDK["runtime/sdk.py<br/>run_workflow()"]
    end
    
    subgraph "Configuration Tier"
        YAML_DIR["yaml_instance/<br/>Workflow Templates"]
        ENV_FILE[".env<br/>API Keys & URLs"]
    end
    
    subgraph "Extension Tier"
        FUNC_DIR["functions/<br/>Custom Python Tools"]
    end
    
    FE_DIR --> BE_MAIN
    BE_MAIN --> BE_SERVER
    BE_SERVER --> WORK_DIR
    RT_SDK --> WORK_DIR
    WORK_DIR --> RT_DIR
    WORK_DIR -.->|"Validates"| ENTITY_DIR
    RT_DIR --> FUNC_DIR
    WORK_DIR -.->|"Loads"| YAML_DIR
    RT_DIR -.->|"Reads"| ENV_FILE
```

### Key File Responsibilities

| Component | File Path | Responsibility |
|-----------|-----------|----------------|
| **API Entry** | [server_main.py]() | FastAPI application initialization, starts on port 6400 |
| **HTTP Routes** | [server/]() | REST endpoints for workflow execution, artifact retrieval |
| **SDK Entry** | [runtime/sdk.py]() | `run_workflow()` function for programmatic access |
| **Workflow Engine** | [workflow/]() | DAG construction, node sequencing, context management |
| **Agent Runtime** | [runtime/]() | Agent instantiation, tool execution, memory management |
| **Schema Validation** | [entity/]() | Pydantic models for YAML workflow validation |
| **Tool Registry** | [functions/]() | Custom Python tools discovered at runtime |
| **Workflow Configs** | [yaml_instance/]() | YAML templates for pre-built workflows |

### Execution Flow

```mermaid
sequenceDiagram
    participant USER as "User"
    participant WEB as "Web Console<br/>or SDK"
    participant API as "server_main.py<br/>or runtime/sdk.py"
    participant WF as "workflow/<br/>Orchestrator"
    participant RT as "runtime/<br/>Agent Runtime"
    participant LLM as "LLM Provider"
    participant TOOLS as "functions/<br/>Custom Tools"
    
    USER->>WEB: "1. Submit task + YAML workflow"
    WEB->>API: "2. Load workflow config"
    API->>WF: "3. Parse YAML, build DAG"
    
    loop "For each node in execution order"
        WF->>RT: "4. Execute node(role, parameters)"
        RT->>LLM: "5. Generate response"
        LLM-->>RT: "6. Model output"
        
        opt "If tool invocation needed"
            RT->>TOOLS: "7. Call tool function"
            TOOLS-->>RT: "8. Tool result"
        end
        
        RT-->>WF: "9. Node output + memory update"
        WF->>WF: "10. Update context for next node"
    end
    
    WF-->>API: "11. Final results + artifacts"
    API-->>WEB: "12. Return to user"
```

This execution flow is identical whether initiated via the Web Console (HTTP path) or Python SDK (direct import path). The Web Console path includes additional real-time log streaming via WebSocket connections. For a detailed architectural breakdown, see [System Architecture Overview](#1.4).

**Sources:** [README.md:186-195](), [README-zh.md:183-193]()

---

## Technology Stack

ChatDev 2.0 uses modern development tools optimized for rapid iteration:

| Layer | Technology | Version | File/Config |
|-------|-----------|---------|-------------|
| **Frontend** | Vue 3 | 3.x | [frontend/package.json]() |
| **Build Tool** | Vite | Latest | [frontend/vite.config.js]() |
| **Backend** | FastAPI | Latest | [server_main.py]() |
| **ASGI Server** | Uvicorn | Latest | Launched by [server_main.py]() |
| **Python Runtime** | Python | 3.12+ | Required by [pyproject.toml]() |
| **Package Manager** | uv | Latest | [pyproject.toml]() for dependencies |
| **Node Package Manager** | npm | 18+ | [frontend/package.json]() |
| **LLM Integration** | Provider-agnostic | N/A | Configured via `.env` |

### Development Workflow

```mermaid
graph LR
    subgraph "Backend Development"
        UV["uv sync<br/>Install dependencies"]
        BACKEND["uv run python server_main.py<br/>--port 6400 --reload"]
    end
    
    subgraph "Frontend Development"
        NPM["cd frontend && npm install"]
        FRONTEND["VITE_API_BASE_URL=http://localhost:6400<br/>npm run dev"]
    end
    
    subgraph "Configuration"
        ENV_SETUP["Create .env file<br/>Set API_KEY, BASE_URL"]
    end
    
    UV --> BACKEND
    NPM --> FRONTEND
    ENV_SETUP --> BACKEND
    
    BACKEND -.->|"Port 6400"| FRONTEND
    FRONTEND -.->|"Port 5173"| USER["Browser Access"]
```

The `--reload` flag on the backend and Vite's hot module replacement (HMR) enable rapid development iteration without manual restarts.

**Sources:** [README.md:102-142](), [README-zh.md:100-141]()

---

## Configuration Philosophy

ChatDev 2.0 follows the **12-factor app** principle of externalizing configuration:

### Environment Variables

All secrets and deployment-specific settings reside in `.env`:

```bash
# .env file (not committed to version control)
API_KEY=sk-your-llm-api-key
BASE_URL=https://api.your-llm-provider.com
SERPER_DEV_API_KEY=your-search-api-key  # Optional: for web search tools
JINA_API_KEY=your-jina-key              # Optional: for embeddings
```

**Sources:** [README.md:138-142](), [README-zh.md:136-141]()

### YAML Variable Substitution

Workflows reference environment variables using `${VARIABLE_NAME}` syntax:

```yaml
# Example from yaml_instance/demo.yaml
nodes:
  - id: "agent1"
    type: "agent"
    parameters:
      model_config:
        api_key: "${API_KEY}"        # Substituted at runtime
        base_url: "${BASE_URL}"      # From .env file
```

This pattern enables the same workflow YAML to be deployed across development, staging, and production environments by changing only the `.env` file. For complete configuration reference, see [Configuration Reference](#9).

---

## Multi-Domain Capability

Unlike ChatDev 1.0's software-only focus, ChatDev 2.0 is **domain-agnostic**. The same orchestration engine executes workflows across fundamentally different domains:

| Domain | Workflow File | Specialized Tools | Input Format | Output Format |
|--------|--------------|-------------------|--------------|---------------|
| **Data Visualization** | [yaml_instance/data_visualization_enhanced.yaml]() | Pandas, Matplotlib, Seaborn | CSV files | PNG charts, analysis reports |
| **3D Generation** | [yaml_instance/blender_3d_builder_hub.yaml]() | Blender MCP, material libraries | Text descriptions | 3D models, rendered scenes |
| **Game Development** | [yaml_instance/GameDev_v1.yaml]() | Code execution, testing frameworks | Requirements, user stories | Working game code |
| **Deep Research** | [yaml_instance/deep_research_v1.yaml]() | Web search, paper databases | Research questions | Literature reviews, summaries |
| **Video Generation** | [yaml_instance/teach_video.yaml]() | Video editing, voice synthesis | Educational topics | Video content, tutorials |
| **Software Development** | [yaml_instance/ChatDev_v1.yaml]() | Git, code testing | Feature descriptions | Source code, documentation |

Each domain is enabled by:
1. **Domain-specific YAML workflow** defining agent roles and interaction patterns
2. **Specialized tools in [functions/]()** providing domain capabilities
3. **Context flow configuration** tailored to domain data structures

For detailed guides on each domain, see [Domain-Specific Workflows](#8).

**Sources:** [README.md:199-221](), [README-zh.md:198-221]()

---

## Getting Started

To begin using ChatDev 2.0:

1. **Installation**: Follow the setup instructions in [Installation](#2.1)
2. **Configuration**: Set up your `.env` file as described in [Configuration](#2.2)
3. **First Workflow**: Run a demo workflow via the [Quick Start Guide](#2.3)
4. **Web Console**: Explore the visual interface documented in [Web Console Interface](#4)
5. **Python SDK**: For automation, see [Python SDK](#5)
6. **Custom Workflows**: Learn to author workflows in [Workflow System](#6)

### Quick Example: Python SDK

```python
from runtime.sdk import run_workflow

# Execute a data visualization workflow
result = run_workflow(
    yaml_file="yaml_instance/data_visualization_basic.yaml",
    task_prompt="Create 4-6 charts for the sales data in the attached CSV.",
    attachments=["./data/sales_2024.csv"],
    variables={"API_KEY": "sk-xxxx"}  # Override .env if needed
)

# Access results
if result.final_message:
    print(result.final_message.text_content())
    
# Inspect artifacts (generated charts)
for artifact in result.artifacts:
    print(f"Generated: {artifact.filename}")
```

**Sources:** [README.md:162-177](), [README-zh.md:160-175]()

---

## Related Documentation

- **[Getting Started](#2)**: Installation, configuration, and quick start guide
- **[Core Architecture](#3)**: Deep dive into each architectural layer
- **[Web Console Interface](#4)**: Using the visual workflow designer
- **[Python SDK](#5)**: Programmatic workflow execution
- **[Workflow System](#6)**: YAML configuration format and examples
- **[Extension System](#7)**: Creating custom nodes, tools, and providers
- **[Domain-Specific Workflows](#8)**: Guides for data viz, 3D, games, research, video, software
- **[Research Background](#10)**: ECL, MacNet, IER, and Puppeteer innovations
- **[Legacy: ChatDev 1.0](#11)**: Documentation for the original ChatDev system

---

**Sources:** [README.md:1-308](), [README-zh.md:1-306]()

---

