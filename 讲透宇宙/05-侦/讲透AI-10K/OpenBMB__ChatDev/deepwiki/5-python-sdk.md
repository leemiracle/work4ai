<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · page 5 Python SDK · fetched 2026-11-19 -->

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



The Python SDK provides programmatic access to ChatDev 2.0's workflow execution capabilities. It enables developers to run multi-agent workflows directly from Python code, bypassing the Web Console and FastAPI server. This module is designed for automation, batch processing, CI/CD integration, and production deployments where workflows need to be triggered programmatically.

For interactive workflow design and execution, see [Web Console Interface](#4). For creating custom tools that extend workflow capabilities, see [Custom Tools](#7.3).

---

## Overview

The Python SDK is implemented in the `runtime.sdk` module and exposes the `run_workflow()` function as its primary interface. Unlike the Web Console path which communicates through HTTP endpoints ([Backend API Layer](#3.2)), the SDK provides direct access to the Runtime Layer ([Runtime Layer](#3.3)), resulting in lower latency and simplified deployment architecture for automated workflows.

**Sources:** [README.md:161-177]()

---

## Architecture Position

The following diagram shows how the Python SDK fits into the overall system architecture and how it differs from the Web Console path:

```mermaid
graph TB
    subgraph "User Interfaces"
        WEB["Web Console<br/>(Vue 3 Frontend)"]
        SDK["Python SDK<br/>runtime.sdk.run_workflow()"]
    end
    
    subgraph "Backend Services"
        API["FastAPI Server<br/>server_main.py<br/>Port 6400"]
    end
    
    subgraph "Core Runtime"
        RUNTIME["Runtime Layer<br/>Agent Execution<br/>Tool Orchestration<br/>Memory Management"]
        WORKFLOW["Workflow Engine<br/>YAML Parser<br/>Node Orchestration<br/>Context Flow"]
    end
    
    subgraph "Configuration"
        YAML["YAML Workflows<br/>yaml_instance/*.yaml"]
        ENV[".env File<br/>Environment Variables"]
    end
    
    subgraph "External"
        LLM["LLM Providers<br/>OpenAI, etc."]
    end
    
    WEB -->|"HTTP POST<br/>/execute_workflow"| API
    SDK -->|"Direct Python Import"| RUNTIME
    
    API --> WORKFLOW
    SDK --> WORKFLOW
    
    WORKFLOW --> RUNTIME
    RUNTIME --> LLM
    
    WORKFLOW -.->|"Loads"| YAML
    WORKFLOW -.->|"Reads"| ENV
    SDK -.->|"Reads"| ENV
    
    classDef sdkPath fill:#ffe1e1,stroke:#333,stroke-width:3px
    classDef webPath fill:#e1f5ff,stroke:#333,stroke-width:2px
    
    class SDK sdkPath
    class WEB webPath
```

**Key Architectural Characteristics:**

| Aspect | Web Console Path | Python SDK Path |
|--------|------------------|-----------------|
| **Entry Point** | HTTP endpoint `/execute_workflow` | Direct function call `run_workflow()` |
| **Communication** | HTTP/WebSocket | In-process Python calls |
| **Latency** | Network overhead | Direct function invocation |
| **Use Case** | Interactive design, monitoring | Automation, batch processing |
| **Deployment** | Requires FastAPI server running | Standalone Python script |
| **Real-time Logs** | Streamed via WebSocket | Returned in result object |

**Sources:** [README.md:161-177]()

---

## Basic Usage Pattern

The SDK follows a simple invocation pattern centered around the `run_workflow()` function:

```python
from runtime.sdk import run_workflow

result = run_workflow(
    yaml_file="yaml_instance/demo.yaml",
    task_prompt="Summarize the attached document in one sentence.",
    attachments=["/path/to/document.pdf"],
    variables={"API_KEY": "sk-xxxx"}
)

if result.final_message:
    print(f"Output: {result.final_message.text_content()}")
```

**Core Components:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `yaml_file` | `str` | Path to workflow configuration file ([Workflow System](#6)) |
| `task_prompt` | `str` | Natural language task description |
| `attachments` | `List[str]` | Optional file paths to attach to workflow |
| `variables` | `Dict[str, str]` | Override environment variables from `.env` |

The function returns a result object containing:
- `final_message`: The output message from the last workflow node
- Intermediate node outputs
- Execution logs and artifacts

For detailed parameter documentation, see [API Reference](#5.2). For advanced patterns like batch processing and CI/CD integration, see [Batch Processing and Automation](#5.3).

**Sources:** [README.md:164-176]()

---

## Execution Flow

The following diagram illustrates the internal execution flow when `run_workflow()` is called:

```mermaid
sequenceDiagram
    participant User as "Python Script"
    participant SDK as "runtime.sdk.run_workflow()"
    participant Parser as "YAML Parser"
    participant VarResolver as "Variable Resolver"
    participant Orchestrator as "Workflow Orchestrator"
    participant Runtime as "Runtime Layer"
    participant Agent as "Agent Instance"
    participant LLM as "LLM Provider"
    
    User->>SDK: "run_workflow(yaml_file, task_prompt, ...)"
    
    SDK->>Parser: "Parse YAML workflow definition"
    Parser->>Parser: "Load yaml_instance/*.yaml"
    Parser-->>SDK: "Workflow structure (nodes, context_flow)"
    
    SDK->>VarResolver: "Resolve ${VAR} placeholders"
    VarResolver->>VarResolver: "Merge .env + variables param"
    VarResolver-->>SDK: "Resolved configuration"
    
    SDK->>Orchestrator: "Initialize workflow with task_prompt"
    Orchestrator->>Orchestrator: "Build execution DAG"
    
    loop For each workflow node
        Orchestrator->>Runtime: "Execute node N"
        Runtime->>Agent: "Instantiate agent with role"
        Agent->>LLM: "Generate response"
        LLM-->>Agent: "Model output"
        
        opt Tool call required
            Agent->>Runtime: "Invoke tool"
            Runtime-->>Agent: "Tool result"
        end
        
        Agent-->>Runtime: "Node output + memory"
        Runtime-->>Orchestrator: "Update context"
    end
    
    Orchestrator-->>SDK: "Execution complete"
    SDK-->>User: "Result object (final_message, logs, artifacts)"
```

**Execution Phases:**

1. **Configuration Loading**: YAML workflow file is parsed into node definitions and context flows
2. **Variable Resolution**: Environment variables from `.env` are merged with `variables` parameter, with the latter taking precedence
3. **DAG Construction**: Workflow nodes are organized into a directed acyclic graph based on `context_flow` definitions
4. **Sequential Execution**: Each node is executed in topological order, passing outputs through context
5. **Result Aggregation**: Final node message and intermediate artifacts are collected into result object

**Sources:** [README.md:164-176]()

---

## SDK vs. Web Console

The following table summarizes when to use each interface:

| Scenario | Recommended Interface | Rationale |
|----------|----------------------|-----------|
| **Workflow Design** | Web Console | Visual canvas, drag-and-drop node configuration |
| **Interactive Testing** | Web Console | Real-time log streaming, human-in-the-loop feedback |
| **Production Deployment** | Python SDK | Lower latency, no server dependency, easier CI/CD integration |
| **Batch Processing** | Python SDK | Loop over multiple tasks, parallel execution control |
| **Monitoring & Debugging** | Web Console | Visual inspection of intermediate artifacts |
| **Automation Scripts** | Python SDK | Direct integration with existing Python codebases |
| **API Integration** | Python SDK | Called from other services, no HTTP overhead |
| **One-off Experiments** | Web Console | Faster setup, no code required |

**Sources:** [README.md:161-177]()

---

## Configuration and Environment

The SDK respects the same configuration system as the rest of ChatDev 2.0:

```mermaid
graph LR
    subgraph "Configuration Sources"
        ENV[".env File<br/>Base Configuration"]
        YAML["YAML Workflow<br/>Placeholders: ${VAR}"]
        PARAM["run_workflow()<br/>variables Parameter"]
    end
    
    subgraph "Resolution Process"
        RESOLVER["Variable Resolver"]
    end
    
    subgraph "Runtime"
        CONFIG["Resolved Configuration<br/>Used by Agents & Tools"]
    end
    
    ENV -->|"Loaded by SDK"| RESOLVER
    PARAM -->|"Overrides .env"| RESOLVER
    YAML -.->|"Contains placeholders"| RESOLVER
    
    RESOLVER --> CONFIG
    CONFIG --> AGENTS["Agent Instances"]
    CONFIG --> PROVIDERS["LLM Providers"]
```

**Variable Precedence (Highest to Lowest):**

1. `variables` parameter passed to `run_workflow()`
2. Environment variables in `.env` file
3. System environment variables

**Common Variables:**

| Variable | Purpose | Example |
|----------|---------|---------|
| `API_KEY` | LLM provider authentication | `sk-xxxx...` |
| `BASE_URL` | LLM API endpoint | `https://api.openai.com/v1` |
| `SERPER_DEV_API_KEY` | Web search tool | `abcd1234...` |
| `JINA_API_KEY` | Embedding service | `jina_...` |

For complete environment variable reference, see [Environment Variables](#9.1). For YAML placeholder syntax, see [Variables and Environment Injection](#6.4).

**Sources:** [README.md:137-142]()

---

## Import and Module Location

The SDK is exposed through the `runtime.sdk` module:

```python
from runtime.sdk import run_workflow
```

**Module Structure:**

```
runtime/
├── sdk/
│   ├── __init__.py       # Exposes run_workflow()
│   └── ...               # SDK implementation
├── agents/               # Agent abstraction layer
├── tools/                # Tool execution engine
└── memory/               # Memory management
```

The `run_workflow()` function is the primary SDK entry point. Additional SDK utilities may be available in the `runtime.sdk` namespace for advanced use cases.

**Sources:** [README.md:165]()

---

## Related Pages

This page provides an overview of the Python SDK. For specific topics:

- **[Basic Usage](#5.1)**: Detailed examples with task prompts, attachments, and variable overrides
- **[API Reference](#5.2)**: Complete function signature, parameters, return types, and error handling
- **[Batch Processing and Automation](#5.3)**: Patterns for processing multiple tasks, CI/CD integration, parallel execution

For workflow configuration that the SDK executes:

- **[Workflow System](#6)**: Complete guide to YAML workflow format
- **[YAML Configuration Format](#6.1)**: Structure of workflow files
- **[Variables and Environment Injection](#6.4)**: How `${VAR}` placeholders work

For extending the runtime that the SDK invokes:

- **[Custom Tools](#7.3)**: Creating domain-specific Python tools
- **[Runtime Layer](#3.3)**: Deep dive into agent abstraction and tool execution

**Sources:** Table of Contents JSON

---

